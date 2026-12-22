"""What ChronosPTM does to a pack, and how to read it back.

`emulate_etl` re-implements data_pipeline/etl_processor.py's documented steps (median over replicates, log2, subtract the
baseline column, drop it, interpolate and flag gaps unless the pack says "impute": false) and answers with the fields of
an API 1.1 record, so the pipeline can be tested offline. tests/test_etl_parity.py checks it against the real
ETLProcessor when a chronosptm checkout is available. Prefer the real API when you can: `fetch_study` checks that the
server speaks API 1.1 or later, finds the pack's study by its key and reads /api/v1/records (1.2: every replicate, protein
and mRNA too) or /api/v1/visualize (1.1: medians of sites)."""
from __future__ import annotations
import json, re
from pathlib import Path
import numpy as np
import pandas as pd


def _per_time(raw: pd.DataFrame, mapping: dict, column_mapping: dict) -> dict[float, pd.Series]:
    """{time: column} of an error_mapping or n_mapping (value column -> column of data.csv)."""
    return {float(column_mapping[v]): pd.to_numeric(raw[c], errors="coerce") for v, c in (mapping or {}).items()}


def emulate_etl(pack_dir) -> list[dict]:
    pack_dir = Path(pack_dir)
    meta = json.loads((pack_dir / "metadata.json").read_text())
    raw = pd.read_csv(pack_dir / "data.csv")
    by_t: dict[float, list[str]] = {}
    for col, t in meta["column_mapping"].items():
        by_t.setdefault(float(t), []).append(col)
    times = sorted(by_t)
    impute = meta.get("impute", True)
    errors, counts = (_per_time(raw, meta.get(k), meta["column_mapping"]) for k in ("error_mapping", "n_mapping"))
    agg = pd.DataFrame({t: raw[by_t[t]].apply(pd.to_numeric, errors="coerce").median(axis=1) for t in times})
    logd = np.log2(agg.where(agg > 0))
    fc = logd.sub(logd[times[0]], axis=0).drop(columns=[times[0]]).dropna(how="all")
    out = []
    for idx, r in fc.iterrows():
        flags = r.isna() if impute else pd.Series(False, index=r.index)
        r2 = r.interpolate(limit_direction="both") if impute and flags.any() else r
        m = re.search(r"([A-Z])(\d+)", str(raw.loc[idx, "PTM"]))
        for t in fc.columns:
            if pd.isna(r2[t]):
                continue
            err, n = (x[t][idx] if t in x and pd.notna(x[t][idx]) else None for x in (errors, counts))
            out.append({"protein_ptm": f"{raw.loc[idx,'Gene']}_{m.group(0)}", "uniprot_id": raw.loc[idx, "UniProt"],
                        "gene_name": raw.loc[idx, "Gene"], "modification_type": "Phosphorylation",
                        "residue": m.group(0), "time_value": float(t), "time_unit": meta.get("time_unit", "hours"),
                        "log2fc": float(r2[t]), "is_imputed": bool(flags[t]),
                        "study_id": None, "study_key": meta.get("author_year"), "baseline_time": float(times[0]),
                        "condition_id": str(raw.loc[idx, "Condition"]).strip() if "Condition" in raw.columns else None,
                        "error": None if err is None else float(err), "error_type": None if err is None else meta.get("error_type"),
                        "n": None if n is None else int(n)})
    return out


class StudyMismatch(ValueError):
    """ChronosPTM does not hold exactly one study that matches the pack, or served records of something else."""


API_VERSION = (1, 1)          # the ChronosPTM API this kit reads (chronosptm da033c8 or later)


def _get(api_url: str, path: str, query: dict, timeout) -> list[dict]:
    """GET <api_url>/api/v1/<path>, or <api_url>/<path> for a path that starts with "/" (such as "/health")."""
    import urllib.parse, urllib.request
    base = api_url.rstrip("/") + (path if path.startswith("/") else f"/api/v1/{path}")
    url = f"{base}?{urllib.parse.urlencode(query)}" if query else base
    with urllib.request.urlopen(url, timeout=timeout) as r:   # noqa: S310 (user-supplied API URL)
        return json.load(r)


def health(api_url: str, timeout=30) -> dict:
    """/health of ChronosPTM; StudyMismatch unless it reports API 1.1 or a later 1.x."""
    h = _get(api_url, "/health", {}, timeout)
    version = str(h.get("api_version") or "")
    try:
        parts = tuple(int(x) for x in version.split("."))
    except ValueError:
        parts = ()
    if len(parts) != 2 or parts[0] != API_VERSION[0] or parts < API_VERSION:
        raise StudyMismatch(f"ChronosPTM reports API version {version or 'none'}; the kit needs "
                            f"{'.'.join(map(str, API_VERSION))} (chronosptm da033c8 or later)")
    return h


def has_key(name, key: str) -> bool:
    """Whether a stored study name belongs to exactly this key: "<KEY>" or "<KEY>: description", never a bare prefix."""
    return name == key or str(name).startswith(f"{key}:")


STUDY_FIELDS = ("disease_doid", "condition")                                   # columns of the study
METADATA_FIELDS = ("license", "doi", "source", "baseline_time", "units")       # its stored metadata; all must be there
CONDITION_FIELDS = ("condition_id", "stimulus", "perturbation", "dose", "description")


def options_of(meta: dict) -> dict:
    """The API 1.1 study fields that ChronosPTM stores from this pack metadata (its ingest.study_options and conditions)."""
    times = [float(t) for t in meta["column_mapping"].values()]
    redistribute = meta.get("redistribute")
    return {"key": meta["author_year"], "baseline_time": min(times), "time_unit": meta.get("time_unit", "hours"),
            "impute": meta.get("impute", True), "redistribute": redistribute if isinstance(redistribute, bool) else None,
            "conditions": [{f: c.get(f) for f in CONDITION_FIELDS} for c in meta.get("conditions") or []]}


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
    options = options_of(meta)
    have = {"name": study["name"], **{k: study.get(k) for k in STUDY_FIELDS}, **{k: stored.get(k) for k in METADATA_FIELDS},
            **{f"study {k}": study.get(k) for k in options}}
    want = {"name": key if study["name"] == key else meta["study_name"], **{k: meta.get(k) for k in STUDY_FIELDS + METADATA_FIELDS},
            **{f"study {k}": v for k, v in options.items()}}
    may_be_null = {"study redistribute"}                   # not stated in the pack: null in ChronosPTM too
    wrong = [f"{k}: ChronosPTM has {have[k]!r}, the pack {want[k]!r}" for k in want
             if (have[k] is None and k not in may_be_null) or have[k] != want[k]]
    if wrong:
        raise StudyMismatch(f"study {key!r} differs from the pack: " + "; ".join(wrong))
    return study


def check_records(records: list[dict], pack_dir) -> None:
    """Refuse site records whose proteins, sites or times are not the pack's. Values are not compared here. A pack holds
    sites only: protein and transcript records are not compared. Replicates and baseline values, which only /records
    serves, are not counted."""
    def identity(recs):
        out = [(r["uniprot_id"], r["gene_name"], r["modification_type"].lower()[:7], r["residue"], str(r.get("condition_id")),
                float(r["time_value"])) for r in recs if (r.get("entity_kind") or "ptm_site") == "ptm_site"
               and float(r["time_value"]) != r.get("baseline_time")]
        return sorted(set(out)) if any(r.get("replicate") is not None for r in records) else sorted(out)
    want = emulate_etl(pack_dir)
    if any(r.get("replicate") is not None for r in records):        # /records lists measured values only
        want = [r for r in want if not r["is_imputed"]]
    have, want = identity(records), identity(want)
    if have != want:
        raise StudyMismatch(f"the records are not those of the pack: only served {sorted(set(have) - set(want))}, only in the "
                            f"pack {sorted(set(want) - set(have))}, {len(have)} records for {len(want)} expected")


def fetch_records(api_url: str, key: str, timeout=30) -> list[dict]:
    """Every measured value of the study (/records?entity=all, API 1.2): sites, proteins and transcripts, each replicate and
    condition on its own, with the field names of /visualize."""
    out = []
    for r in _get(api_url, "records", {"key": key, "entity": "all"}, timeout):
        site = f"{r['residue']}{r['position']}" if r.get("residue") else None
        out.append({**{k: r.get(k) for k in ("study_id", "study_key", "entity_kind", "replicate", "time_unit", "baseline_time",
                                             "value_type", "sigma", "error", "error_type", "n", "is_imputed", "id_status")},
                    "protein_ptm": f"{r.get('gene')}_{site}", "uniprot_id": r.get("uniprot_id") or r.get("protein"), "gene_name": r.get("gene"),
                    "modification_type": r.get("ptm") or "", "residue": site or "", "time_value": float(r["time"]),
                    "log2fc": float(r["value"]), "condition_id": r.get("condition")})
    return out


def fetch_visualize(api_url: str, key: str, gene: str | None = None, timeout=30) -> list[dict]:
    """The records of the study with this key (/visualize?key=, API 1.1)."""
    return _get(api_url, "visualize", {"key": key, **({"gene": gene} if gene else {})}, timeout)


def fetch_study(api_url: str, pack_dir, timeout=30) -> tuple[list[dict], dict]:
    """(records, study) of the pack's study, read from ChronosPTM; StudyMismatch if the API, the study or its records differ.

    The study gets `api_version` and `api_mode` from /health."""
    meta = json.loads((Path(pack_dir) / "metadata.json").read_text())
    if not has_key(meta["study_name"], meta["author_year"]):         # before any request
        raise StudyMismatch(f"the pack's study_name {meta['study_name']!r} does not start with its study key {meta['author_year']!r}")
    h = health(api_url, timeout)
    study = find_study(api_url, meta, timeout)
    new = tuple(int(x) for x in h["api_version"].split(".")) >= (1, 2)
    records = (fetch_records if new else fetch_visualize)(api_url, study["key"], timeout=timeout)
    if wrong := sorted({(r.get("study_id"), r.get("study_key")) for r in records} - {(study["id"], study["key"])}, key=str):
        raise StudyMismatch(f"records of another study were served (study_id, study_key): {wrong}; expected "
                            f"{(study['id'], study['key'])}")
    check_records(records, pack_dir)
    return records, {**study, "api_version": h.get("api_version"), "api_mode": h.get("mode")}
