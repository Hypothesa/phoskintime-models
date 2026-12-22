"""The 0.7.1 project builder (`pkt-models build --legacy`), kept for one release to compare with the study folder.

It writes positional x1..xN tables and edits phoskintime 0.7.1's config template, so it runs with phoskintime 0.7.1 only.
One site, one condition, one exp_decay drive: the limits it had. The mechanism must be a format-1 file. `register` takes study folders, not these projects.
"""
from __future__ import annotations
import re, shutil
from pathlib import Path
import numpy as np
import pandas as pd
from . import build as B
from . import pkt
from .util import ROOT


def site_series(sheets: dict, data_ref: dict) -> tuple[pd.DataFrame, np.ndarray]:
    """(GeneID, Psite, x1..xN linear fold change; times in minutes) of a fetched folder's one site."""
    phospho = sheets["phospho"]
    if len(phospho) != 1:
        raise ValueError(f"--legacy takes one site in one condition, the fetched folder has {len(phospho)} rows")
    row, times = phospho.iloc[0], B._times(phospho)
    t = np.array([B._minutes(c, data_ref["study_time_unit"]) for c in times])
    values = {f"x{i + 1}": float(2.0 ** row[c]) for i, c in enumerate(times)}
    return pd.DataFrame([{"GeneID": row.protein, "Psite": f"{row.residue}_{int(row.position)}", **values}]), t


def input_table(spec: dict, site: pd.DataFrame, t: np.ndarray) -> tuple[pd.DataFrame, np.ndarray]:
    """(the ms.csv table, its time grid): the prescribed rows and the site."""
    drives = B.drives(spec)
    if len(drives) != 1 or drives[0]["kind"] != "exp_decay":
        raise ValueError("--legacy takes one exp_decay drive")
    d, protein = drives[0], site.GeneID.iloc[0]
    grid = np.union1d(t, np.asarray(d.get("grid_min", []), float))
    cols = [f"x{i + 1}" for i in range(len(grid))]
    at = {f"x{i + 1}": cols[int(np.flatnonzero(grid == v)[0])] for i, v in enumerate(t)}
    rows = []
    if spec["prescribed"].get("protein_pool") == "conserved":
        rows.append({"GeneID": protein, "Psite": "", **dict(zip(cols, np.where(np.isin(grid, t), 1.0, np.nan)))})
    rows.append({"GeneID": d["node"], "Psite": "", **dict(zip(cols, np.exp(-float(d["k_per_min"]) * (grid - t[0]))))})
    return pd.concat([pd.DataFrame(rows), site.rename(columns=at).reindex(columns=["GeneID", "Psite", *cols])],
                     ignore_index=True), grid


def build_project(spec: dict, fetched, out, root=ROOT) -> Path:
    if pkt.has_study():
        raise RuntimeError("--legacy writes a phoskintime 0.7.1 project; run it where phoskintime==0.7.1 is installed")
    api = pkt.api()
    root, out = Path(root), Path(out)
    B._safe_place(out.resolve(), root)
    site, t = site_series(*B.fetched_data(fetched))
    ms, grid = input_table(spec, site, t)
    data = out / "data"; data.mkdir(parents=True, exist_ok=True)
    ms.to_csv(data / "ms.csv", index=False)
    node = B.drives(spec)[0]["node"]
    pd.DataFrame({"GeneID": [site.GeneID.iloc[0]], "Psite": [site.Psite.iloc[0]],
                  "Kinase": ["{%s}" % node]}).to_csv(data / "kinase_net.csv", index=False)
    (data / "tf_net.csv").write_text("Source,Target\n")
    mech = root / spec["model"]["mechanism"]
    shutil.copy(mech, out / mech.name)
    nm = B.settings(spec, [])["networkmodel"]            # 0.7.1 has no `prescribed` key: lambda_protein = 0 does it
    nm.setdefault("observation_model", "linear_fc_mse")
    nm.setdefault("prior_file", B.PRIORS[nm["observation_model"]])
    nm.setdefault("initial_condition_policy", "data")
    exports, prior = nm.pop("exports"), nm["prior_file"]
    nm.pop("portable_paths", None)
    conf0 = api.write_example(out / "_tpl")
    text = pkt.config_text(Path(conf0).read_text(), {
        "kinase_net": str(data / "kinase_net.csv"), "tf_net": str(data / "tf_net.csv"), "ms": str(data / "ms.csv"),
        "rna": "", "kinopt": "", "tfopt": "", "mechanism": str(out / mech.name), "output_dir": str(out / "results"), **nm})
    line = f'exports = "{exports}"'
    pattern = r"(?m)^exports\s*=.*$"
    text = (re.sub(pattern, line, text, count=1) if re.search(pattern, text) else
            re.sub(r"(?m)^(initial_condition_policy\s*=.*)$", lambda m: f"{m.group(1)}\n{line}", text, count=1))
    for key, times in (("protein", grid), ("phospho_protein", t)):
        text = re.sub(rf"(?m)^{key}\s*=.*$", f"{key} = {list(map(float, times))}", text, count=1)
    (out / "config.toml").write_text(text)
    shutil.copy(pkt.shipped_file(prior), out / prior)
    shutil.rmtree(out / "_tpl")
    return out / "config.toml"
