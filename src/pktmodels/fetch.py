"""ChronosPTM records -> PhosKinTime's ms.csv rows (the library's input contract). Rules are in docs/CONTRACTS.md."""
from __future__ import annotations
import re
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from .util import sha256_json

RES = re.compile(r"^([A-Z])(\d+)$")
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


def to_ms(records: list[dict], baseline_time_h: float, *, allow_imputed=False, emulated=False):
    """Returns (ms_site_rows DataFrame with GeneID, Psite, x1..xn; times_min list; data_ref dict).

    - fold change = 2**log2fc; ChronosPTM drops the baseline column, so a baseline column (fold change 1) is added at
      baseline_time_h, which ChronosPTM does not store (docs/GAPS.md G2): it must come from the study pack metadata.
    - imputed values are refused unless allow_imputed (PhosKinTime fits observations, not interpolations).
    - hours -> minutes.
    - emulated=True (records from chronos.emulate_etl) is written to data_ref: such records are not ChronosPTM output."""
    if not records:
        raise ValueError("no records")
    units = {r["time_unit"] for r in records}
    if units != {"hours"}:
        raise ValueError(f"time_unit {units}: only 'hours' handled; extend deliberately")
    n_imp = sum(bool(r["is_imputed"]) for r in records)
    if n_imp and not allow_imputed:
        raise ValueError(f"{n_imp} imputed observations; refuse (pass allow_imputed=True to keep them and record it)")
    df = pd.DataFrame(records)
    times = sorted({baseline_time_h, *df.time_value.astype(float)})
    rows = []
    for (gene, res), g in df.groupby(["gene_name", "residue"]):
        by_t = dict(zip(g.time_value.astype(float), 2.0 ** g.log2fc.astype(float)))
        by_t[baseline_time_h] = 1.0
        missing = [t for t in times if t not in by_t]
        if missing:
            raise ValueError(f"{gene}_{res}: no value at {missing}")
        rows.append({"GeneID": gene, "Psite": residue_to_psite(res),
                     **{f"x{i + 1}": by_t[t] for i, t in enumerate(times)}})
    t_min = [round(t * 60.0, 6) for t in times]
    data_ref = {"source": SOURCE_EMULATED if emulated else SOURCE_REAL, "emulated": bool(emulated),
                **({"emulation_note": EMULATION_NOTE} if emulated else {}),
                "records_sha256": sha256_json(records), "n_records": len(records),
                "n_imputed": n_imp, "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "fold_change": "2**log2fc, baseline column added at baseline_time_h (value 1)",
                "baseline_time_h": baseline_time_h}
    return pd.DataFrame(rows), t_min, data_ref
