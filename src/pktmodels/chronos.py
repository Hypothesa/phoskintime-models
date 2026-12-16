"""What ChronosPTM does to a pack, and how to read it back.

`emulate_etl` re-implements data_pipeline/etl_processor.py's documented steps (median over replicates, log2, subtract the
baseline column, drop it, flag interpolated gaps) so the pipeline can be tested offline. tests/test_etl_parity.py
checks it against the real ETLProcessor when a chronosptm checkout is available. Prefer the real API when you can:
`fetch_study` finds the pack's study by its key and reads /api/v1/visualize."""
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


class StudyMismatch(ValueError):
    """ChronosPTM does not hold exactly one study that matches the pack, or served records of something else."""


def _get(api_url: str, path: str, query: dict, timeout) -> list[dict]:
    import urllib.parse, urllib.request
    url = f"{api_url.rstrip('/')}/api/v1/{path}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=timeout) as r:   # noqa: S310 (user-supplied API URL)
        return json.load(r)


def has_key(name, key: str) -> bool:
    """Whether a stored study name belongs to exactly this key: "<KEY>" or "<KEY>: description", never a bare prefix."""
    return name == key or str(name).startswith(f"{key}:")


STUDY_FIELDS = ("disease_doid", "condition")                                   # columns of the study
METADATA_FIELDS = ("license", "doi", "source", "baseline_time", "units")       # its stored metadata; all must be there


def find_study(api_url: str, meta: dict, timeout=30) -> dict:
    """The one study of ChronosPTM that the pack metadata describes, looked up by study key; StudyMismatch otherwise.

    /studies?key= returns the studies with exactly this key. The reply is checked all the same: one entry, the key in its
    name, and name, disease, condition, licence, DOI, source, baseline time and units equal to the pack's."""
    key = meta["author_year"]
    if not has_key(meta["study_name"], key):
        raise StudyMismatch(f"the pack's study_name {meta['study_name']!r} does not start with its study key {key!r}")
    hits = _get(api_url, "studies", {"key": key}, timeout)
    names = [h.get("name") for h in hits]
    if len(hits) != 1 or not has_key(names[0], key):
        raise StudyMismatch(f"expected one study with key {key!r}, ChronosPTM returned {len(hits)}: {names}")
    study, stored = hits[0], hits[0].get("metadata") or {}
    have = {"name": study["name"], **{k: study.get(k) for k in STUDY_FIELDS}, **{k: stored.get(k) for k in METADATA_FIELDS}}
    want = {"name": key if study["name"] == key else meta["study_name"], **{k: meta.get(k) for k in STUDY_FIELDS + METADATA_FIELDS}}
    wrong = [f"{k}: ChronosPTM has {have[k]!r}, the pack {want[k]!r}" for k in want if have[k] is None or have[k] != want[k]]
    if wrong:
        raise StudyMismatch(f"study {key!r} differs from the pack: " + "; ".join(wrong))
    return study


def check_records(records: list[dict], pack_dir) -> None:
    """Refuse records whose proteins, sites or times are not the pack's. Values are not compared here."""
    def identity(recs):
        return sorted((r["uniprot_id"], r["gene_name"], r["modification_type"], r["residue"], float(r["time_value"])) for r in recs)
    have, want = identity(records), identity(emulate_etl(pack_dir))
    if have != want:
        raise StudyMismatch(f"the records are not those of the pack: only served {sorted(set(have) - set(want))}, only in the "
                            f"pack {sorted(set(want) - set(have))}, {len(have)} records for {len(want)} expected")


def fetch_visualize(api_url: str, study_id: int, gene: str | None = None, timeout=30) -> list[dict]:
    return _get(api_url, "visualize", {"study_id": study_id, **({"gene": gene} if gene else {})}, timeout)


def fetch_study(api_url: str, pack_dir, timeout=30) -> tuple[list[dict], dict]:
    """(records, study) of the pack's study, read from ChronosPTM; StudyMismatch if the study or its records differ."""
    study = find_study(api_url, json.loads((Path(pack_dir) / "metadata.json").read_text()), timeout)
    records = fetch_visualize(api_url, study["id"], timeout=timeout)
    check_records(records, pack_dir)
    return records, study
