"""Run spec (runs/<id>.toml) + ChronosPTM data -> a PhosKinTime project folder. All model work goes through
`phoskintime.networkmodel.api`; prescribed (unmeasured) inputs are declared in the spec and written to the inputs."""
from __future__ import annotations
import re, shutil, tomllib
from pathlib import Path
import numpy as np
import pandas as pd
from .util import ROOT


# [fit] observation_model -> the priors file shipped with phoskintime whose units match it (the library refuses other pairs)
PRIORS = {"linear_fc_mse": "priors_lognormal.toml", "log_fc_gaussian": "priors_likelihood.toml"}
IC_POLICIES = ("data", "model_defaults")


def fit_options(spec: dict) -> dict:
    """The optional [fit] keys as config.toml settings; missing keys give the library defaults."""
    fit = spec.get("fit", {})
    obs, ic = fit.get("observation_model", "linear_fc_mse"), fit.get("initial_condition_policy", "data")
    for key, value, allowed in (("observation_model", obs, tuple(PRIORS)), ("initial_condition_policy", ic, IC_POLICIES)):
        if value not in allowed:
            raise ValueError(f"[fit] {key} must be one of {allowed}, got {value!r}")
    return {"observation_model": obs, "prior_file": PRIORS[obs], "initial_condition_policy": ic}


def load_run(path) -> dict:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def build_project(spec: dict, site_rows: pd.DataFrame, times_min, out, root=ROOT) -> Path:
    from phoskintime.config_loader import shipped_file
    from phoskintime.networkmodel import api
    from phoskintime.networkmodel.example import config_text
    run = spec["run"]; options = fit_options(spec)
    out = Path(out); data = out / "data"; data.mkdir(parents=True, exist_ok=True)
    n = len(times_min); cols = [f"x{i + 1}" for i in range(n)]
    t = np.asarray(times_min, float)
    pres = spec["prescribed"]
    rows = []
    if pres["protein_pool"] == "conserved":
        rows.append({"GeneID": run["gene"], "Psite": "", **dict(zip(cols, np.ones(n)))})
    d = pres["drive"]
    if d["kind"] == "exp_decay":
        rows.append({"GeneID": run["kinase"], "Psite": "", **dict(zip(cols, np.exp(-float(d["k_per_min"]) * (t - t[0]))))})
    else:
        raise ValueError(f"drive kind {d['kind']!r} not implemented")
    pd.concat([pd.DataFrame(rows), site_rows], ignore_index=True).to_csv(data / "ms.csv", index=False)
    pd.DataFrame({"GeneID": [run["gene"]], "Psite": [site_rows.Psite.iloc[0]],
                  "Kinase": ["{%s}" % run["kinase"]]}).to_csv(data / "kinase_net.csv", index=False)
    (data / "tf_net.csv").write_text("Source,Target\n")
    mech = root / spec["model"]["mechanism"]
    shutil.copy(mech, out / mech.name)
    tmp = out / "_tpl"; conf0 = api.write_example(tmp)
    text = config_text(Path(conf0).read_text(), {
        "kinase_net": str(data / "kinase_net.csv"), "tf_net": str(data / "tf_net.csv"), "ms": str(data / "ms.csv"),
        "rna": "", "kinopt": "", "tfopt": "", "mechanism": str(out / mech.name), "output_dir": str(out / "results"),
        "lambda_protein": 0.0, "lambda_rna": 0.0, "lambda_phospho": 1.0, **options,
        "seed": int(spec.get("fit", {}).get("seed", 42)), "n_starts": int(spec.get("fit", {}).get("n_starts", 4))})
    for key in ("protein", "phospho_protein"):
        text = re.sub(rf"(?m)^{key}\s*=.*$", f"{key} = {list(map(float, t))}", text, count=1)
    (out / "config.toml").write_text(text)
    shutil.copy(shipped_file(options["prior_file"]), out / options["prior_file"])
    shutil.rmtree(tmp)
    return out / "config.toml"
