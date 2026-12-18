"""ChronosPTM records -> PhosKinTime's ms.csv rows (the library's input contract). Rules are in docs/CONTRACTS.md."""
from __future__ import annotations
import re
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from .util import sha256_json

RES = re.compile(r"^([A-Z])(\d+)$")
MINUTES_PER = {"seconds": 1 / 60, "minutes": 1.0, "hours": 60.0, "days": 1440.0}     # ChronosPTM's time units (API 1.1)
CONDITION_COLUMNS = {"condition_id": "condition", "stimulus": "stimulus", "perturbation": "perturbation", "dose": "dose",
                     "description": "description"}       # ChronosPTM condition field -> PhosKinTime conditions column
SOURCE_REAL = "chronosptm"
SOURCE_EMULATED = "emulated-chronosptm-etl"
EMULATION_NOTE = "Records emulated by pktmodels.chronos.emulate_etl; NOT served by ChronosPTM"


def is_emulated(data_ref: dict) -> bool:
    """Also recognises data_ref files written before the `emulated` field existed (they only say so in `via`)."""
    return bool(data_ref.get("emulated")) or any(str(data_ref.get(k) or "").startswith("emulated") for k in ("source", "via"))


def residue_to_psite(residue: str) -> str:
    m = RES.match(residue)
    if not m:
        raise ValueError(f"residue {residue!r} is not <letter><number>")
    return f"{m.group(1)}_{m.group(2)}"


def _condition(records: list[dict]) -> bool:
    """Whether the records carry conditions: all of them or none, never a mix."""
    named = {r.get("condition_id") is not None for r in records}
    if named == {True, False}:
        raise ValueError("some records name a condition and others do not")
    return named == {True}


def to_ms(records: list[dict], baseline_time: float, *, time_unit="hours", allow_imputed=False, emulated=False):
    """Returns (ms_site_rows DataFrame with GeneID, Psite, x1..xn[, Condition]; times_min list; data_ref dict).

    - baseline_time and time_unit are the pack's. Every record must have that unit, and its own baseline_time (API 1.1),
      where given, must equal the pack's.
    - fold change = 2**log2fc; ChronosPTM drops the baseline column, so a baseline column (fold change 1) is added at
      baseline_time.
    - imputed values are refused unless allow_imputed (PhosKinTime fits observations, not interpolations).
    - times -> minutes (seconds, minutes, hours or days).
    - records with a condition_id give one row per site and condition, with PhosKinTime's `Condition` column last.
    - emulated=True (records from chronos.emulate_etl) is written to data_ref: such records are not ChronosPTM output."""
    if not records:
        raise ValueError("no records")
    if time_unit not in MINUTES_PER:
        raise ValueError(f"time_unit {time_unit!r} of the pack: one of {list(MINUTES_PER)}")
    units = {r["time_unit"] for r in records}
    if units != {time_unit}:
        raise ValueError(f"time_unit {sorted(map(str, units))} in the records, {time_unit!r} in the pack")
    if bad := sorted({r["baseline_time"] for r in records if r.get("baseline_time") is not None} - {float(baseline_time)}):
        raise ValueError(f"baseline_time {bad} in the records, {baseline_time} in the pack")
    n_imp = sum(bool(r["is_imputed"]) for r in records)
    if n_imp and not allow_imputed:
        raise ValueError(f"{n_imp} imputed observations; refuse (pass allow_imputed=True to keep them and record it)")
    conditions = _condition(records)
    df = pd.DataFrame(records)
    times = sorted({float(baseline_time), *df.time_value.astype(float)})
    rows = []
    keys = ["gene_name", "residue"] + (["condition_id"] if conditions else [])
    for k, g in df.groupby(keys, sort=True):
        gene, res = k[0], k[1]
        by_t = dict(zip(g.time_value.astype(float), 2.0 ** g.log2fc.astype(float)))
        by_t[float(baseline_time)] = 1.0
        missing = [t for t in times if t not in by_t]
        if missing:
            raise ValueError(f"{gene}_{res}{f' ({k[2]})' if conditions else ''}: no value at {missing} {time_unit}")
        rows.append({"GeneID": gene, "Psite": residue_to_psite(res),
                     **{f"x{i + 1}": by_t[t] for i, t in enumerate(times)}, **({"Condition": k[2]} if conditions else {})})
    t_min = [round(t * MINUTES_PER[time_unit], 6) for t in times]
    with_error = [r for r in records if r.get("error") is not None]
    data_ref = {"source": SOURCE_EMULATED if emulated else SOURCE_REAL, "emulated": bool(emulated),
                **({"emulation_note": EMULATION_NOTE} if emulated else {}),
                "records_sha256": sha256_json(records), "n_records": len(records),
                "n_imputed": n_imp, "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "fold_change": "2**log2fc, baseline column added at baseline_time (value 1)",
                "baseline_time": float(baseline_time), "time_unit": time_unit,
                "conditions": sorted({r["condition_id"] for r in records}) if conditions else [],
                "errors": {"n_values": len(with_error), "error_type": sorted({r.get("error_type") for r in with_error}),
                           "n_given": sum(r.get("n") is not None for r in records),
                           "scale": "original units of the readout, not fold change"}}
    return pd.DataFrame(rows), t_min, data_ref


def errors_table(records: list[dict], time_unit="hours") -> pd.DataFrame | None:
    """Error and count per value as ChronosPTM serves them (original units, not fold change); None if none is given.

    Kept beside the fit inputs; PhosKinTime's ms.csv has no place for them."""
    rows = [{"GeneID": r["gene_name"], "Psite": residue_to_psite(r["residue"]),
             **({"Condition": r["condition_id"]} if r.get("condition_id") is not None else {}),
             "time_min": round(float(r["time_value"]) * MINUTES_PER[time_unit], 6),
             "error": r.get("error"), "error_type": r.get("error_type"), "n": r.get("n")}
            for r in records if r.get("error") is not None or r.get("n") is not None]
    return pd.DataFrame(rows).sort_values([c for c in ("GeneID", "Psite", "Condition", "time_min") if c in rows[0]],
                                          ignore_index=True) if rows else None


def conditions_table(study_conditions: list[dict]) -> pd.DataFrame | None:
    """ChronosPTM's study conditions as PhosKinTime's conditions table (DATA_SCHEMA v1.1); None without conditions."""
    if not study_conditions:
        return None
    return pd.DataFrame([{CONDITION_COLUMNS[k]: c.get(k) for k in CONDITION_COLUMNS} for c in study_conditions])
