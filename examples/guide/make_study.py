"""Writes the guide's INVENTED project: no protein, number or edge here is real.

    python examples/guide/make_study.py [project folder]        # default: work/guide

The story: cells get a ligand at t = 0, with or without an inhibitor said to block the kinase KINA. Two replicates measured
two phosphosites of GENEA, the proteins and two mRNAs. The project has one study folder per hypothesis, on the same data:

    studies/inhibits_KINA    the inhibitor lowers KINA's activity by 80 %
    studies/no_effect        the inhibitor does nothing

A real study gets `data.xlsx`, `ids_input.csv` and `ids.csv` from `pkt-models fetch`, or you write `data.xlsx` from the paper's
supplement and run `phoskintime study map`; its network comes from `ptmweave build`."""
import json, shutil, sys
from pathlib import Path
import numpy as np
import pandas as pd
import tomlkit
from phoskintime import study

HERE = Path(__file__).resolve().parent
GENES = {"P00001": "GENEA", "P00002": "KINA", "P00003": "KINB", "P00004": "KINC", "P00005": "TFA"}    # invented, accession-shaped
TARGET, KINA, KINB, KINC, TFA = GENES
TIMES = [0, 2, 5, 10, 20, 40, 80]                                        # min
FIT = {"observation_model": "log_fc_gaussian", "prior_file": "priors_likelihood.toml", "n_starts": 4, "cores": 2, "seed": 1,
       "exports": "none", "portable_paths": True, "dense_trajectory_points": 60}
HYPOTHESES = {"inhibits_KINA": f"inhibit:{KINA}@0.8", "no_effect": ""}


def curves(inhibited: bool) -> dict:
    """Noise-free invented log2 fold changes at TIMES. The sites follow a small phosphorylation model."""
    fine = np.arange(0, TIMES[-1] + 0.01, 0.01)
    kina, kinb = 1.9 * (np.exp(-fine / 60) - np.exp(-fine / 3)), 0.5 * fine / (fine + 30)
    a, b = 2**kina * (0.2 if inhibited else 1.0), 2**kinb
    y, s = np.full(len(fine), 0.15), np.full(len(fine), 0.15)
    for i in range(1, len(fine)):
        free = 1 - y[i - 1] - s[i - 1]
        y[i] = y[i - 1] + 0.01 * (0.022 * a[i - 1] * free - 0.1 * y[i - 1])
        s[i] = s[i - 1] + 0.01 * ((0.022 * a[i - 1] + 0.012 * b[i - 1]) * free - 0.1 * s[i - 1])
    at = [round(t / 0.01) for t in TIMES]
    t = np.array(TIMES, float)
    return {"Y10": np.log2(y / y[0])[at], "S20": np.log2(s / s[0])[at], KINA: kina[at], KINB: kinb[at], TARGET: 0.1 * t / 80,
            TFA: 0.8 * t / (t + 20), "mrna": 0.4 * t / (t + 40), "mrna_tf": 0.8 * t / (t + 15)}


def data_sheets(perturbation: str) -> dict[str, pd.DataFrame]:
    noise, phospho, protein, mrna = np.random.default_rng(7), [], [], []
    for condition in ("ligand", "ligand_inhibitor"):
        c = curves(condition == "ligand_inhibitor")
        for replicate in (1, 2):
            def row(curve, acc, **site):
                values = np.r_[0.0, (curve + noise.normal(0, 0.06, len(TIMES)))[1:]].round(4)
                return {"protein": acc, "gene": GENES[acc], **site, "condition": condition, "replicate": replicate, **dict(zip(map(str, TIMES), values))}
            phospho += [row(c["Y10"], TARGET, residue="Y", position=10, ptm="phospho"),
                        row(c["S20"], TARGET, residue="S", position=20, ptm="phospho")]
            protein += [row(c[acc], acc) for acc in (TARGET, KINA, KINB, TFA)]
            mrna += [row(c["mrna"], TARGET), row(c["mrna_tf"], TFA)]
    return {"phospho": pd.DataFrame(phospho), "protein": pd.DataFrame(protein), "mrna": pd.DataFrame(mrna),
            "meta": pd.DataFrame([{"sheet": s, "time_unit": "min", "value_type": "log2_fc"} for s in ("phospho", "protein", "mrna")]),
            "conditions": pd.DataFrame([{"condition": "ligand", "stimulus": "invented ligand", "perturbation": ""},
                                        {"condition": "ligand_inhibitor", "stimulus": "invented ligand", "perturbation": perturbation}])}


def write_data(folder: Path, sheets: dict[str, pd.DataFrame]) -> None:
    with pd.ExcelWriter(folder / "data.xlsx") as xw:
        for name, table in sheets.items():
            table.to_excel(xw, sheet_name=name, index=False)


def write_network(folder: Path) -> None:
    """A hand-written ptmweave-network/1: KINA is curated on both sites, KINB is predicted on S20, KINC has no data."""
    folder.mkdir(parents=True, exist_ok=True)
    y, s = f"{TARGET}-Y-10-phospho", f"{TARGET}-S-20-phospho"
    rows = [{"id": a, "kind": "protein", "uniprot": a, "gene": g, "residue": None, "position": None, "ptm": None, "in_input": a != KINC}
            for a, g in GENES.items()]
    rows += [{"id": i, "kind": "site", "uniprot": TARGET, "gene": "GENEA", "residue": r, "position": p, "ptm": "phospho", "in_input": True}
             for i, r, p in ((y, "Y", 10), (s, "S", 20))]
    pd.DataFrame(rows).to_csv(folder / "nodes.csv", index=False)
    edges = [(KINA, y, "enzyme->site", "curated", "invented"), (KINA, s, "enzyme->site", "curated", "invented"),
             (KINB, s, "enzyme->site", "predicted", "invented_motif"), (KINC, s, "enzyme->site", "curated", "invented"),
             (TFA, TARGET, "tf->gene", "curated", "invented")]
    pd.DataFrame([{"source_id": a, "target_id": b, "edge_type": kind, "sign": 1, "score": 97.0 if db == "invented_motif" else None,
                   "evidence_class": ev, "source_db": db, "db_version": None, "reference": None, "licence": "CC0"}
                  for a, b, kind, ev, db in edges]).to_csv(folder / "edges.csv", index=False)
    source = lambda kind, scale: {"title": "invented", "status": "on", "version": "0", "licence": "CC0", "licence_url": "", "non_commercial": False,
                                  "redistribution": "yes", "files": [], "score_kind": kind, "score_range": scale}
    (folder / "manifest.json").write_text(json.dumps({
        "format": "ptmweave-network/1", "ptmweave_version": "none: written by the example", "created": "2026-01-01T00:00:00+00:00",
        "input": {"file": "invented", "sha256": "0" * 64, "rows": 1},
        "sources": {"invented": source("none", None), "invented_motif": source("percentile", [0, 100])}, "filters": {}, "unmapped": [],
        "counts": {"nodes": len(rows), "edges": len(edges)},
        "licences": {"licences": ["CC0"], "non_commercial": False, "no_redistribution": False}}, indent=2) + "\n")


def settings(folder: Path, **values) -> None:
    """Set keys of [networkmodel] in a study's config.toml; comments stay."""
    config = tomlkit.parse((folder / "config.toml").read_text())
    config["networkmodel"].update(values)
    (folder / "config.toml").write_text(tomlkit.dumps(config))


def make_study(folder, perturbation=HYPOTHESES["inhibits_KINA"], sheets=None, **values) -> Path:
    """One invented study folder, ready for `phoskintime study check`. `values` go to [networkmodel]."""
    folder = Path(folder)
    study.init(folder)
    write_data(folder, sheets or data_sheets(perturbation))
    write_network(folder / "network")
    settings(folder, **{**FIT, **values})
    mapping = folder.parent / "invented_mapping.csv"         # a real study leaves this out: ptmweave then uses UniProt
    pd.DataFrame({"uniprot": list(GENES), "gene": list(GENES.values())}).to_csv(mapping, index=False)
    study.map_ids(folder, mapping_table=str(mapping), offline=True)
    return folder


def make_project(project) -> Path:
    project = Path(project)
    (project / "studies").mkdir(parents=True)
    for name, perturbation in HYPOTHESES.items():
        make_study(project / "studies" / name, perturbation)
    for name in ("analysis.py", "analysis.ipynb"):
        shutil.copy(HERE / name, project)
    shutil.copytree(HERE / "mechanisms", project / "mechanisms")
    return project


if __name__ == "__main__":
    print(make_project(sys.argv[1] if len(sys.argv) > 1 else HERE.parents[1] / "work" / "guide"))
