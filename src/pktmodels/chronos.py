"""What ChronosPTM does to a pack, and how to read it back.

`emulate_etl` re-implements data_pipeline/etl_processor.py's documented steps (median over replicates, log2, subtract the
baseline column, drop it, flag interpolated gaps) so the pipeline can be tested offline. tests/test_etl_parity.py
checks it against the real ETLProcessor when a chronosptm checkout is available. Prefer the real API when you can:
`fetch_visualize` reads /api/v1/visualize."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd


def emulate_etl(pack_dir) -> list[dict]:
    pack_dir = Path(pack_dir)
    meta = json.loads((pack_dir / "metadata.json").read_text())
    raw = pd.read_csv(pack_dir / "data.csv")
    by_t: dict[float, list[str]] = {}
    for col, t in meta["column_mapping"].items():
        by_t.setdefault(float(t), []).append(col)
    times = sorted(by_t)
    agg = pd.DataFrame({t: raw[by_t[t]].apply(pd.to_numeric, errors="coerce").median(axis=1) for t in times})
    logd = np.log2(agg.where(agg > 0))
    fc = logd.sub(logd[times[0]], axis=0).drop(columns=[times[0]]).dropna(how="all")
    out = []
    for idx, r in fc.iterrows():
        flags = r.isna()
        r2 = r.interpolate(limit_direction="both") if flags.any() else r
        res = raw.loc[idx, "PTM"]
        import re
        m = re.search(r"([A-Z])(\d+)", str(res))
        for t in fc.columns:
            if pd.isna(r2[t]):
                continue
            out.append({"protein_ptm": f"{raw.loc[idx,'Gene']}_{m.group(0)}", "uniprot_id": raw.loc[idx, "UniProt"],
                        "gene_name": raw.loc[idx, "Gene"], "modification_type": "Phosphorylation",
                        "residue": m.group(0), "time_value": float(t), "time_unit": "hours",
                        "log2fc": float(r2[t]), "is_imputed": bool(flags[t])})
    return out


def fetch_visualize(api_url: str, study_id: int, gene: str | None = None, timeout=30) -> list[dict]:
    import urllib.parse, urllib.request
    q = {"study_id": study_id, **({"gene": gene} if gene else {})}
    url = f"{api_url.rstrip('/')}/api/v1/visualize?{urllib.parse.urlencode(q)}"
    with urllib.request.urlopen(url, timeout=timeout) as r:   # noqa: S310 (user-supplied API URL)
        return json.load(r)
