"""Curated long-format series -> a ChronosPTM study pack (the folder data_pipeline/ingest.py reads from assets/).

ingest.py needs, per folder: metadata.json (study_name, disease_doid, condition, column_mapping) and one data file with
columns UniProt, Gene, PTM and one intensity column per sample. Since ChronosPTM API 1.1 it also reads the options
time_unit, baseline_time, impute, redistribute, error_mapping, error_type and n_mapping (chronosptm
docs/ingesting_a_study_pack.md); the other keys (doi, units, data origin, source, caveats) are stored as provenance.
A pack says "impute": false, so a gap stays a gap. Only measured values go into the pack; prescribed model inputs never do."""
from __future__ import annotations
import json, shutil
from pathlib import Path
import pandas as pd
from .util import sha256_file


def pack(long_csv, out_root, key, figure, panel, series_label, *, uniprot, gene, ptm, doi,
         disease_doid="Unknown", condition=None, readout=None, time_scale_to_hours=1.0, study_name=None,
         license_id="unknown", redistribute=False, value_type=None) -> Path:
    df = pd.read_csv(long_csv)
    s = df[(df.source_figure == figure) & (df.source_panel == panel) & (df.series_label == series_label)].sort_values("time_h")
    if s.empty:
        raise ValueError(f"no rows for {figure} {panel} {series_label!r}")
    times = [round(float(t) * time_scale_to_hours, 6) for t in s.time_h]
    names = [f"{s.readout.iloc[0].split()[0]}_{t:g}h" for t in times]
    if clash := sorted({t for t, n in zip(times, names) if names.count(n) > 1}):
        raise ValueError(f"repeated times in {figure} {panel} {series_label!r}: {', '.join(str(int(t) if t == int(t) else t) for t in clash)} h. "
                         "A pack holds one value per time: choose or average the replicates in the curated CSV and record how")
    cols = dict(zip(names, times))
    extra, options = _errors(s, names)
    out = Path(out_root) / key
    (out / "curation").mkdir(parents=True, exist_ok=True)
    row = {"UniProt": uniprot, "Gene": gene, "PTM": ptm, **dict(zip(cols, s.value.astype(float))), **extra}
    pd.DataFrame([row]).to_csv(out / "data.csv", index=False)
    s.to_csv(out / "curation" / "source_long.csv", index=False)
    meta = {
        "study_name": study_name or f"{key}: {series_label}",
        "disease_doid": disease_doid, "condition": condition or series_label,
        "column_mapping": cols,
        # extra, not read by ingest.py today:
        "doi": doi, "author_year": key, "baseline_time": min(times), "time_unit": "hours",
        "impute": False, **options, **({"value_type": value_type} if value_type else {}),
        "readout": readout or str(s.readout.iloc[0]), "units": str(s.units.iloc[0]),
        "data_origin": str(s.data_origin.iloc[0]),
        "digitization_uncertainty_abs": [float(x) for x in s.digitization_uncertainty_abs],
        "source": {"figure": figure, "panel": panel, "series_label": series_label, "csv_sha256": sha256_file(long_csv)},
        "license": license_id, "redistribute": redistribute,
        "baseline_note": "the t0 value is the unlabelled origin point of the figure" if
                         "no" in str(s.get("time_zero_labelled_in_figure", pd.Series([""])).iloc[0]).lower() else "",
    }
    (out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    return out


ERROR_TYPES = ("SD", "SEM")


def _errors(s: pd.DataFrame, names: list[str]) -> tuple[dict, dict]:
    """(extra data.csv columns, metadata options) for the curated `error` (with `error_type`) and an optional `n` column.

    ChronosPTM stores one error and one count per value, on the original scale. A value without an error gets none."""
    extra, options = {}, {}
    err = pd.to_numeric(s["error"], errors="coerce") if "error" in s else pd.Series(float("nan"), index=s.index)
    if err.notna().any():
        types = sorted({str(t).strip() for t in s.loc[err.notna(), "error_type"]} if "error_type" in s else {""})
        if len(types) != 1 or types[0] not in ERROR_TYPES:
            raise ValueError(f"error_type must be one of {ERROR_TYPES} and the same for every error of the series, got {types}")
        given = [(n, e) for n, e in zip(names, err) if pd.notna(e)]
        extra.update({f"{n}_error": float(e) for n, e in given})
        options.update({"error_type": types[0], "error_mapping": {n: f"{n}_error" for n, _ in given}})
    if "n" in s:
        count = pd.to_numeric(s["n"], errors="coerce")
        if count.notna().any():
            given = [(n, c) for n, c in zip(names, count) if pd.notna(c)]
            if any(c != int(c) or c < 1 for _, c in given):
                raise ValueError(f"n must be a whole number of at least 1, got {[c for _, c in given]}")
            extra.update({f"{n}_n": int(c) for n, c in given})
            options["n_mapping"] = {n: f"{n}_n" for n, _ in given}
    return extra, options
