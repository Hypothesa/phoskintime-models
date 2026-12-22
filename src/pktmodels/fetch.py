"""ChronosPTM records -> the data of a PhosKinTime study folder (phoskintime.study). Every conversion is here and tested;
the rules are in docs/CONTRACTS.md.

Written per fetch: `data.xlsx` (one sheet per layer: `phospho`, `protein`, `mrna`; one row per entity, condition and
replicate; one column per time, named by the time; sheet `meta` declaring time_unit and value_type; sheet `conditions` when
the records name conditions), `ids_input.csv` and `ids.csv` as `phoskintime study map` writes them, and `long.csv`, the
sites as the long table ptmcurve reads."""
from __future__ import annotations
import json, re
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from .util import sha256_json

RES = re.compile(r"^([A-Z])(\d+)$")
# ChronosPTM's time units (API 1.1) -> (the study folder's unit, factor). A study folder knows s, min and h: days become hours.
STUDY_TIME = {"seconds": ("s", 1.0), "minutes": ("min", 1.0), "hours": ("h", 1.0), "days": ("h", 24.0)}
MINUTES_PER_UNIT = {"s": 1 / 60, "min": 1.0, "h": 60.0}
VALUE_TYPE = "log2_fc"      # what ChronosPTM serves: log2 of the value over the value at the baseline time
CONDITION_COLUMNS = {"condition_id": "condition", "stimulus": "stimulus", "perturbation": "perturbation", "dose": "dose",
                     "description": "description"}       # ChronosPTM condition field -> study conditions sheet column
ENTITY = ["protein", "gene", "residue", "position", "ptm"]      # the readable columns, and those of ids_input.csv
ID_COLUMNS = [*ENTITY, "ptm_id"]
ID_FILES = ("ids_input.csv", "ids.csv")
LAYERS = {"ptm_site": "phospho", "protein": "protein", "transcript": "mrna"}      # ChronosPTM entity_kind -> sheet
SOURCE_REAL = "chronosptm"
SOURCE_EMULATED = "emulated-chronosptm-etl"
EMULATION_NOTE = "Records emulated by pktmodels.chronos.emulate_etl; NOT served by ChronosPTM"


def is_emulated(data_ref: dict) -> bool:
    """Also recognises data_ref files written before the `emulated` field existed (they only say so in `via`)."""
    return bool(data_ref.get("emulated")) or any(str(data_ref.get(k) or "").startswith("emulated") for k in ("source", "via"))


def time_label(t: float) -> str:
    """A time as a column name: 0, 0.25, 4, 960."""
    return f"{round(float(t), 6):g}"


def _all_or_none(records: list[dict], field: str) -> bool:
    named = {r.get(field) is not None for r in records}
    if named == {True, False}:
        raise ValueError(f"some records name a {field.removesuffix('_id')} and others do not")
    return named == {True}


def _entity(r: dict, layer: str) -> dict:
    """The readable columns of a record. The accession and the site are taken as served; nothing is guessed."""
    out = {"protein": str(r.get("uniprot_id") or ""), "gene": str(r.get("gene_name") or ""), "residue": "", "position": "", "ptm": ""}
    if layer == "phospho":
        from .pkt import study_ids
        m = RES.match(str(r["residue"]))
        out.update(residue=m.group(1) if m else str(r["residue"]).upper(), position=m.group(2) if m else "",
                   ptm=study_ids().ptm_name(r["modification_type"]))
    return out


def map_ids(obs: pd.DataFrame, mapper) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(ids_input.csv, ids.csv) of the observations' entities: the tables of `phoskintime study map`."""
    from .pkt import study_mapping
    m = study_mapping()
    entities = sorted({m.key(r, site=r["layer"] == "phospho") for r in obs[[*ENTITY, "layer"]].drop_duplicates().to_dict("records")})
    ask = pd.DataFrame(entities, columns=m.INPUT_COLUMNS)
    got = mapper(ask)
    if len(got) != len(ask):
        raise ValueError(f"the id mapping returned {len(got)} rows for {len(ask)} entities")
    got = got.fillna("")
    m.check_statuses(got["status"], "ptmweave map")
    return ask, got


def attach_ids(table: pd.DataFrame, ids_input: pd.DataFrame, ids: pd.DataFrame) -> pd.DataFrame:
    """The table with `ptm_id` and `status` from ids.csv, joined on the readable columns (ids_input.csv's rows)."""
    known = {tuple(k): (r.id, r.status) for k, r in zip(ids_input[ENTITY].astype(str).itertuples(index=False, name=None),
                                                        ids.fillna("").itertuples(index=False))}
    clean = lambda v: "" if pd.isna(v) else (f"{v:g}" if isinstance(v, float) else str(v))
    keys = [tuple(clean(r.get(c, "")) for c in ENTITY) for r in table.to_dict("records")]
    return table.assign(ptm_id=[known[k][0] or None for k in keys], status=[known[k][1] for k in keys])


SD_NOTE = ("one per series: root mean square of ChronosPTM's sigma (SD of the log2 value) over its time points; used only "
           "with noise = \"data\"")


def series_sd(obs: pd.DataFrame, series: list[str]) -> pd.Series | None:
    """The study sheet holds one sd per row, not one per time. None for a layer unless every observation has a positive
    sigma: no error is filled in for a series that lacks one."""
    parts = [g.groupby(series, dropna=False).sigma.apply(lambda s: float(np.sqrt(np.mean(s**2))))
             for _, g in obs.groupby("layer") if (g.sigma > 0).all()]
    return pd.concat(parts) if parts else None


def to_study(records: list[dict], baseline_time: float, *, mapper, time_unit="hours", emulated=False):
    """Returns (observations, data_ref, (ids_input, ids)). `observations` is a long table: layer, protein, gene, residue,
    position, ptm, ptm_id, status, condition, replicate, time (in data_ref['study_time_unit']) and value (log2).

    - baseline_time and time_unit are the pack's. Every record must have that unit and, where given, that baseline_time.
    - ids come from `mapper` (ids_input.csv's table -> `ptmweave map`'s). An entity that does not map keeps its rows, without
      an id: ids.csv gives ptmweave's status and reason, phoskintime leaves the rows out and lists them. None is guessed.
    - a series of fold changes without a value at the baseline time gets the 0 it has there by definition; counted.
      Ratios to another reference (value_type log2_ratio) get none.
    - imputed points are left out: PhosKinTime fits observations. They are counted.
    - a second value for one entity, condition, replicate and time is refused.
    - emulated=True (records from chronos.emulate_etl) is written to data_ref: such records are not ChronosPTM output."""
    if not records:
        raise ValueError("no records")
    if time_unit not in STUDY_TIME:
        raise ValueError(f"time_unit {time_unit!r} of the pack: one of {list(STUDY_TIME)}")
    units = {r["time_unit"] for r in records}
    if units != {time_unit}:
        raise ValueError(f"time_unit {sorted(map(str, units))} in the records, {time_unit!r} in the pack")
    if bad := sorted({r["baseline_time"] for r in records if r.get("baseline_time") is not None} - {float(baseline_time)}):
        raise ValueError(f"baseline_time {bad} in the records, {baseline_time} in the pack")
    if other := sorted({str(r.get("value_type") or VALUE_TYPE) for r in records} - {VALUE_TYPE, "log2_ratio"}):
        raise ValueError(f"value_type {other} in the records; the kit reads log2_fc and log2_ratio")
    conditions, replicates = _all_or_none(records, "condition_id"), _all_or_none(records, "replicate")
    unit, factor = STUDY_TIME[time_unit]
    n_imputed = sum(bool(r["is_imputed"]) for r in records)
    rows = []
    for r in records:
        if r["is_imputed"]:
            continue
        layer = LAYERS[r.get("entity_kind") or "ptm_site"]
        rows.append({"layer": layer, **_entity(r, layer), "condition": str(r["condition_id"]) if conditions else "",
                     "replicate": str(r["replicate"]) if replicates else "", "ratio": r.get("value_type") == "log2_ratio",
                     "time": round(float(r["time_value"]) * factor, 6), "value": float(r["log2fc"]),
                     "sigma": np.nan if r.get("sigma") is None else float(r["sigma"])})
    if not rows:
        raise ValueError(f"no observation left: {n_imputed} imputed")
    obs = pd.DataFrame(rows)
    ids_input, ids = map_ids(obs, mapper)
    obs = attach_ids(obs, ids_input, ids)
    left_out = obs[obs.status != "ok"]
    if len(left_out) == len(obs):
        raise ValueError(f"no observation left: {len(left_out)} of entities that do not map, {n_imputed} imputed")
    series = ["layer", *ENTITY, "condition", "replicate"]
    if (dup := obs.duplicated([*series, "time"], keep=False)).any():
        first = obs.loc[dup].iloc[0]
        raise ValueError(f"{int(dup.sum())} records share an entity, condition, replicate and time (e.g. {first.protein} "
                         f"{first.residue}{first.position} at {first.time:g} {unit}); one value is expected, none is picked")
    names = obs[obs.status == "ok"].drop_duplicates(["layer", *ENTITY]).groupby(["layer", "ptm_id"]).size()
    if (names > 1).any():
        raise ValueError(f"several names in the records reach one id: {[i for _, i in names[names > 1].index]}; correct them in "
                         "ChronosPTM")
    t0 = round(float(baseline_time) * factor, 6)
    sd = series_sd(obs[obs.time != t0], series)
    first = obs.drop_duplicates(series)
    has_base = obs[obs.time == t0].set_index(series).index
    base = first[~first.set_index(series).index.isin(has_base) & ~first.ratio].assign(time=t0, value=0.0)
    obs = pd.concat([base, obs], ignore_index=True).sort_values([*series, "time"], ignore_index=True)
    if sd is not None:
        obs = obs.merge(sd.rename("sd").reset_index(), on=series, how="left")
    obs = obs.drop(columns=["sigma", "ratio"])
    good = obs[obs.status == "ok"]
    times = sorted(good.time.unique())
    have = good.groupby(series).time.nunique()
    with_error = [r for r in records if r.get("error") is not None]
    why = {tuple(k): r.reason for k, r in zip(ids_input[ENTITY].itertuples(index=False, name=None), ids.itertuples(index=False))}
    unmapped = [{"uniprot": k[0], "gene": k[1], "residue": f"{k[2]}{k[3]}", "status": s, "reason": f"{s}: {why.get(k, '')}",
                 "records": int(n)} for (*k, s), n in left_out.groupby([*ENTITY, "status"]).size().items() for k in [tuple(k)]]
    data_ref = {"source": SOURCE_EMULATED if emulated else SOURCE_REAL, "emulated": bool(emulated),
                "records_sha256": sha256_json(sorted(records, key=lambda r: json.dumps(r, sort_keys=True, default=str))),
                "n_records": len(records), "n_sites": int(good[good.layer == "phospho"].ptm_id.nunique()),
                "layers": {k: int(g.ptm_id.nunique()) for k, g in good.groupby("layer")},
                "n_imputed_left_out": n_imputed, "n_unmapped_records": len(left_out),
                "unmapped_by_status": {s: int(n) for s, n in left_out.drop_duplicates(["layer", *ENTITY]).status.value_counts().sort_index().items()},
                "unmapped": unmapped, "n_baseline_added": int((base.status == "ok").sum()),
                "n_blank_cells": int(len(have) * len(times) - have.sum()),
                "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "time_unit": time_unit, "study_time_unit": unit, "baseline_time": float(baseline_time),
                "value_type": VALUE_TYPE, "times": times,
                "conditions": sorted(good.condition.unique()) if conditions else [],
                "replicates": sorted(good.replicate.unique()) if replicates else [],
                "errors": {"n_values": len(with_error), "error_type": sorted({r.get("error_type") for r in with_error}),
                           "n_given": sum(r.get("n") is not None for r in records),
                           "used_in_fit": False,        # original scale: kept in errors.csv
                           "sd": None if sd is None else SD_NOTE}}
    if emulated:
        data_ref["note"] = EMULATION_NOTE
    return obs, data_ref, (ids_input, ids)


def sheet(obs: pd.DataFrame) -> pd.DataFrame:
    """One layer's sheet of data.xlsx: readable columns, then one column per time named by its value. A missing value is
    blank. The canonical ids are in ids.csv, which phoskintime joins on the readable columns."""
    named = ENTITY if (obs.layer == "phospho").all() else ENTITY[:2]
    keys = [*named, *(c for c in ("condition", "replicate") if obs[c].ne("").any()),
            *(c for c in ("sd",) if c in obs and obs[c].notna().all())]
    wide = obs.pivot(index=keys, columns="time", values="value").sort_index(axis=1)
    wide.columns = [time_label(t) for t in wide.columns]
    wide = wide.reset_index()
    if "position" in wide:
        wide["position"] = [int(p) if str(p).isdigit() else None for p in wide.position]
    return wide


def long_table(obs: pd.DataFrame) -> pd.DataFrame:
    """ptmcurve's long table of the sites: site_id, condition, replicate, time, value. Imputed points are absent (missing),
    the baseline observation is kept. Time unit and value type are given to `ptmcurve smooth` on its command line."""
    out = obs[(obs.layer == "phospho") & (obs.status == "ok")]
    out = out.rename(columns={"ptm_id": "site_id"})[["site_id", "condition", "replicate", "time", "value"]].copy()
    out["condition"] = out.condition.replace("", "default")
    out["replicate"] = out.replicate.replace("", "1")
    return out


def write_fetched(out, obs: pd.DataFrame, data_ref: dict, ids: tuple, conditions: pd.DataFrame | None = None) -> Path:
    """data.xlsx, ids_input.csv, ids.csv and long.csv of a fetch."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    layers = [x for x in LAYERS.values() if (obs.layer == x).any()]
    with pd.ExcelWriter(out / "data.xlsx") as xw:
        for layer in layers:
            sheet(obs[obs.layer == layer]).to_excel(xw, sheet_name=layer, index=False)
        pd.DataFrame([{"sheet": x, "time_unit": data_ref["study_time_unit"], "value_type": data_ref["value_type"], "baseline": ""}
                      for x in layers]).to_excel(xw, sheet_name="meta", index=False)
        if conditions is not None:
            conditions.to_excel(xw, sheet_name="conditions", index=False)
    for name, table in zip(ID_FILES, ids):
        table.to_csv(out / name, index=False)
    long_table(obs).to_csv(out / "long.csv", index=False)
    return out / "data.xlsx"


def read_sheets(path) -> dict[str, pd.DataFrame]:
    """Every sheet of a data.xlsx."""
    return {name: df for name, df in pd.read_excel(path, sheet_name=None).items()}


def errors_table(records: list[dict], time_unit="hours") -> pd.DataFrame | None:
    """Error and count per value as ChronosPTM serves them (original units, not fold change), the baseline value's too
    when /records has it; None if none is given.

    Kept beside the fit inputs; the study folder has no column for them."""
    factor = STUDY_TIME[time_unit][1] * MINUTES_PER_UNIT[STUDY_TIME[time_unit][0]]
    rows = [{"uniprot": r.get("uniprot_id"), "gene": r["gene_name"], "residue": r["residue"],
             **({"condition": r["condition_id"]} if r.get("condition_id") is not None else {}),
             **({"replicate": str(r["replicate"])} if r.get("replicate") is not None else {}),
             "time_min": round(float(r["time_value"]) * factor, 6),
             "error": r.get("error"), "error_type": r.get("error_type"), "n": r.get("n")}
            for r in records if r.get("error") is not None or r.get("n") is not None]
    return pd.DataFrame(rows).sort_values([c for c in ("uniprot", "residue", "condition", "replicate", "time_min") if c in rows[0]],
                                          ignore_index=True) if rows else None


def conditions_table(study_conditions: list[dict]) -> pd.DataFrame | None:
    """ChronosPTM's study conditions as the study folder's conditions sheet; None without conditions."""
    if not study_conditions:
        return None
    return pd.DataFrame([{CONDITION_COLUMNS[k]: c.get(k) for k in CONDITION_COLUMNS} for c in study_conditions])
