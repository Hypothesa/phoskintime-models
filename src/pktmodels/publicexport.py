"""Numeric-only export of a curated series, for a public repository, gated by the study's licence record.

Keeps: identifiers of where a value came from, units, time, value, error and digitization uncertainty.
Drops: every prose column (protocols, definitions, notes, labels from the figure), original files, images.
Writes DATA_LICENSE.md next to it with the attribution."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from . import licence
from .util import ROOT

KEEP = ["source_doi", "source_figure", "source_panel", "series_label", "readout", "units", "time_h", "value", "error",
        "error_type", "digitization_uncertainty_abs", "data_origin"]


def export(long_csv, out_dir, study_key, root=ROOT) -> Path:
    rec = licence.load(study_key, root)
    if not licence.may_publish_values(rec):
        raise licence.LicenceError(
            f"{study_key}: licence {rec['license']!r}, redistribute_data=false, numeric_values_ok=false: refusing. "
            "Get permission or set numeric_values_ok=true yourself after deciding (docs/LICENSING.md).")
    df = pd.read_csv(long_csv)
    cols = [c for c in KEEP if c in df.columns]
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    df[cols].to_csv(out / f"{study_key}_values.csv", index=False)
    (out / "DATA_LICENSE.md").write_text(
        f"# Data attribution: {study_key}\n\n{rec['attribution']}\n\nSource article: https://doi.org/{rec['doi']} "
        f"(licence: {rec['license']}).\n\nThis folder holds numerical values only"
        + (", digitized from published figures where `data_origin` says so; digitized values are approximate."
           if "digitized" in set(df.get("data_origin", [])) else ".")
        + " The article, its figures and supplementary files are not included.\n")
    return out
