"""Run spec (runs/<id>.toml) + ChronosPTM data -> a PhosKinTime project folder. All model work goes through
`pktmodels.pkt` (phoskintime's `networkmodel.run.api`); prescribed (unmeasured) inputs are declared in the spec and written to the inputs."""
from __future__ import annotations
import json, re, shutil, tomllib
from pathlib import Path
import numpy as np
import pandas as pd
from .util import ROOT


# [fit] observation_model -> the priors file shipped with phoskintime whose units match it (the library refuses other pairs)
PRIORS = {"linear_fc_mse": "priors_lognormal.toml", "log_fc_gaussian": "priors_likelihood.toml"}
IC_POLICIES = ("data", "model_defaults")
# [fit] exports: what a finished run writes after its bundle (phoskintime 0.7.1 run option `exports`, library default
# "all"). The kit writes "none" unless the spec says otherwise: the COMBINE archive and the web app carry the data, the
# archive computes a global sensitivity of its own and asks UniProt and EBI OLS over the network.
EXPORTS = ("standards", "webapp")


def exports_setting(spec: dict) -> str:
    """[fit] exports as the run option: "none" (default), "all", or a comma-separated subset of EXPORTS."""
    value = str(spec.get("fit", {}).get("exports", "none")).strip().lower()
    parts = [x.strip() for x in value.split(",")]
    if value in ("none", "all") or (parts and all(x in EXPORTS for x in parts)):
        return value
    raise ValueError(f"[fit] exports must be none, all or a comma-separated subset of {EXPORTS}, got {value!r}")


def fit_options(spec: dict) -> dict:
    """The optional [fit] keys as config.toml settings; missing keys give the library defaults."""
    fit = spec.get("fit", {})
    obs, ic = fit.get("observation_model", "linear_fc_mse"), fit.get("initial_condition_policy", "data")
    for key, value, allowed in (("observation_model", obs, tuple(PRIORS)), ("initial_condition_policy", ic, IC_POLICIES)):
        if value not in allowed:
            raise ValueError(f"[fit] {key} must be one of {allowed}, got {value!r}")
    return {"observation_model": obs, "prior_file": PRIORS[obs], "initial_condition_policy": ic}


def load_drive(spec: dict, folder) -> tuple[pd.DataFrame, dict] | None:
    """(site rows, data_ref) of the fetched study that holds a measured drive; None for a drive declared in the spec."""
    d = spec["prescribed"]["drive"]
    if (d["kind"] == "measured") != (folder is not None):
        raise ValueError("a measured drive needs its own fetched folder (--drive DIR)" if folder is None else
                         f"--drive is only for [prescribed.drive] kind = \"measured\", the spec has {d['kind']!r}")
    if folder is None:
        return None
    ref = json.loads((Path(folder) / "data_ref.json").read_text())
    if ref.get("author_year") != d["study_key"]:
        raise ValueError(f"[prescribed.drive] study_key is {d['study_key']!r}, the fetched drive is from {ref.get('author_year')!r}")
    return pd.read_csv(Path(folder) / "site_rows.csv"), ref


def _measured_series(d: dict, t: np.ndarray, drive_data) -> tuple[np.ndarray, np.ndarray]:
    """The fetched fold changes of the drive's site, at its own times up to the last data time. Nothing is interpolated here."""
    if drive_data is None:
        raise ValueError("a measured drive needs the fetched drive study")
    if "grid_min" in d or "k_per_min" in d:
        raise ValueError("[prescribed.drive] a measured drive takes no k_per_min or grid_min: its times are the measured ones")
    rows, ref = drive_data
    row = rows[(rows.GeneID == d["gene"]) & (rows.Psite == d["site"])]
    if len(row) != 1:
        raise ValueError(f"[prescribed.drive] the fetched drive has {len(row)} rows for {d['gene']} {d['site']}, expected 1")
    dt = np.asarray(ref["times_min"], float)
    v = row.iloc[0][[f"x{i + 1}" for i in range(len(dt))]].to_numpy(float)
    if not (np.isfinite(v).all() and (v > 0).all()):
        raise ValueError("[prescribed.drive] every value of a measured drive must be above 0")
    if dt[0] != t[0]:
        raise ValueError(f"[prescribed.drive] the drive starts at {dt[0]:g} min, the data at {t[0]:g} min; both are relative to their first time")
    if len(missing := t[~np.isin(t, dt)]):
        raise ValueError(f"[prescribed.drive] the drive was not measured at {missing.tolist()} min, where there are data; it is not interpolated")
    keep = dt <= t[-1]
    return dt[keep], v[keep]


def drive_series(d: dict, times_min, drive_data=None) -> tuple[np.ndarray, np.ndarray]:
    """(times, values) of the drive. exp_decay: the measured times plus the optional `grid_min`. measured: `_measured_series`."""
    t = np.asarray(times_min, float)
    if d["kind"] == "measured":
        return _measured_series(d, t, drive_data)
    if d["kind"] != "exp_decay":
        raise ValueError(f"drive kind {d['kind']!r} not implemented")
    k, extra = float(d["k_per_min"]), np.asarray(d.get("grid_min", []), float)
    if not (np.isfinite(k) and k > 0):
        raise ValueError(f"[prescribed.drive] k_per_min must be > 0, got {k}")
    if not np.all((extra >= t[0]) & (extra <= t[-1])):      # also refuses nan
        raise ValueError(f"[prescribed.drive] grid_min must lie within the measured times {t[0]:g} to {t[-1]:g} min, got {extra.tolist()}")
    grid = np.union1d(t, extra)
    return grid, np.exp(-k * (grid - t[0]))


def load_run(path) -> dict:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def input_table(spec: dict, site_rows: pd.DataFrame, times_min, drive_data=None) -> tuple[pd.DataFrame, np.ndarray]:
    """(the ms.csv table, its time grid): prescribed rows plus the fetched series. `register` rebuilds it to check a bundle."""
    if "Condition" in site_rows.columns:
        raise ValueError(f"the fetched study has conditions ({sorted(site_rows.Condition.unique())}): the run spec has no drive "
                         "per condition yet, so build does not make a multi-condition project")
    run, pres = spec["run"], spec["prescribed"]
    grid, drive = drive_series(pres["drive"], times_min, drive_data)
    # The library reads every ms.csv column on the protein time grid, which is also the drive's. At added drive times the
    # data rows stay blank (dropped by the library); the drive row must have none (it would be read as 1).
    t = np.asarray(times_min, float); cols = [f"x{i + 1}" for i in range(len(grid))]
    at = {f"x{i + 1}": cols[int(np.flatnonzero(grid == v)[0])] for i, v in enumerate(t)}
    rows = []
    if pres["protein_pool"] == "conserved":
        rows.append({"GeneID": run["gene"], "Psite": "", **dict(zip(cols, np.where(np.isin(grid, t), 1.0, np.nan)))})
    rows.append({"GeneID": run["kinase"], "Psite": "", **dict(zip(cols, drive))})
    sites = site_rows.rename(columns=at).reindex(columns=["GeneID", "Psite", *cols])
    return pd.concat([pd.DataFrame(rows), sites], ignore_index=True), grid


def build_project(spec: dict, site_rows: pd.DataFrame, times_min, out, root=ROOT, drive_data=None) -> Path:
    from pktmodels.pkt import api as _api, config_text, shipped_file
    api = _api()
    run = spec["run"]; options = fit_options(spec); exports = exports_setting(spec)
    ms, grid = input_table(spec, site_rows, times_min, drive_data)
    out = Path(out); data = out / "data"; data.mkdir(parents=True, exist_ok=True)
    ms.to_csv(data / "ms.csv", index=False)
    t = np.asarray(times_min, float)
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
    line = f'exports = "{exports}"'      # the template has no exports line today: add one to [networkmodel]
    if re.search(r"(?m)^exports\s*=", text):
        text = re.sub(r"(?m)^exports\s*=.*$", line, text, count=1)
    else:
        text = re.sub(r"(?m)^(initial_condition_policy\s*=.*)$", lambda m: f"{m.group(1)}\n{line}", text, count=1)
    for key, times in (("protein", grid), ("phospho_protein", t)):
        text = re.sub(rf"(?m)^{key}\s*=.*$", f"{key} = {list(map(float, times))}", text, count=1)
    (out / "config.toml").write_text(text)
    shutil.copy(shipped_file(options["prior_file"]), out / options["prior_file"])
    shutil.rmtree(tmp)
    return out / "config.toml"
