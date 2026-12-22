"""One project, from its study folders to results. The same steps are in analysis.ipynb.

    python analysis.py [project folder]        # default: the folder of this file

    project/
      analysis.py, analysis.ipynb
      studies/<hypothesis>/     config.toml, mechanism.toml, data.xlsx, ids.csv, network/   <- the only part you change
      results/<hypothesis>/     the run and its bundle (written)
      report/                   tables and figures (written)

Each study folder is one hypothesis on the same data. A finished run is reused; delete its results folder to fit again.
The script and the notebook lie beside the study folders, not in them: every file of a study folder is part of the run's record."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from phoskintime import study
from phoskintime.networkmodel.run import api


def studies(project: Path) -> dict[str, Path]:
    found = {p.parent.name: p.parent for p in sorted((project / "studies").glob("*/config.toml"))}
    if not found:
        raise SystemExit(f"{project}/studies holds no study folder")
    return found


def check(folder: Path) -> list[str]:
    """What a run would read, without fitting. Raises on an error; returns the warnings: read them."""
    report = study.check(folder)
    if not report["ok"]:
        raise SystemExit(f"{folder.name}: " + "\n".join(report["validation"]["errors"]))
    return report["validation"]["warnings"]


def fit(project: Path, folders: dict[str, Path]) -> dict[str, Path]:
    """The run folder of each study. Two fits at a time; each uses the `cores` of its config.toml."""
    def one(name):
        out = project / "results" / name
        return out if list(out.glob("*.pkt.zip")) else Path(study.run(folders[name], out))
    with ThreadPoolExecutor(2) as pool:
        return dict(zip(folders, pool.map(one, folders)))


def use(run: Path) -> None:
    """Exports and profiles of a finished run read the solver settings of a config.toml: the one the run itself used."""
    os.environ["PHOSKINTIME_NETWORKMODEL_CONFIG"] = str((run / "study" / "config.toml").resolve())


def parameters(run: Path) -> pd.DataFrame:
    """The fitted values. `status` says whether a value sits on a bound: then the bound, not the data, chose it."""
    p = api.read_results(run)["parameters"]
    return p[(p.scenario == "fit") & (p.sample_id == "best")][["name", "value", "lower", "upper", "status", "identifiability_label"]]


def likelihood(run: Path) -> tuple[float, int]:
    """(negative log likelihood of the fit, number of values behind it), over all conditions."""
    fitted = json.loads((run / "model_spec" / "fit.json").read_text())
    parts = (fitted.get("per_condition") or {"all": fitted["breakdown"]}).values()
    return float(fitted["data_term"]), int(sum(v for part in parts for k, v in part.items() if k.startswith("n_")))


def compare(runs: dict[str, Path]) -> pd.DataFrame:
    """AIC of runs on the same data, lowest first. A difference below about 2 says nothing, above about 10 a lot."""
    rows = []
    for name, run in runs.items():
        nll, n = likelihood(run)
        k = int((~parameters(run).status.astype(str).str.startswith("fixed")).sum())
        rows.append({"hypothesis": name, "observations": n, "parameters": k, "neg_log_likelihood": nll, "AIC": 2 * k + 2 * nll})
    table = pd.DataFrame(rows).sort_values("AIC", ignore_index=True)
    if table.observations.nunique() > 1:
        raise SystemExit("the runs have different data: their likelihoods cannot be compared")
    return table.assign(delta_AIC=table.AIC - table.AIC.min())


def plot_fit(run: Path, out: Path) -> Path:
    """Data (points) and model (lines) of every phosphosite, one panel per site, one colour per condition."""
    import matplotlib
    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt
    tables = api.read_results(run)
    seen, dense = (t[t.layer == "phospho"] for t in (tables["trajectories"], tables["trajectories_dense"]))
    sites = sorted(set(zip(seen.protein, seen.psite)))
    fig, axes = plt.subplots(1, len(sites), figsize=(4.2 * len(sites), 3.2), squeeze=False, layout="constrained")
    for ax, (protein, site) in zip(axes[0], sites):
        pick = lambda t: t[(t.protein == protein) & (t.psite == site)]
        for colour, (condition, line) in zip(("#1f4e79", "#c4692f", "#4a7c59", "#7a4e8a"), pick(dense).groupby("condition", dropna=False)):
            points = pick(seen)
            points = points[points.condition.eq(condition)] if pd.notna(condition) else points
            ax.plot(line.time, line.value_pred, color=colour, label=str(condition))
            ax.plot(points.time, points.value_obs, "o", ms=4, color=colour)
        ax.set(title=f"{protein} {site}", xlabel="time (min)", ylabel="fold change")
    axes[0][0].legend(frameon=False)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def predict(run: Path, kinase: str, out: Path) -> pd.DataFrame:
    """In-silico knockout of a kinase in the fitted model: a prediction, not a measurement. Site fold changes at each time.
    A run with several conditions is simulated in its first one."""
    out.unlink(missing_ok=True)          # written again below; phoskintime does not replace a file
    model = api.load_model(run)
    parts = [api.simulate(model, preset="timecourse", times=(0, 10, 20, 40, 80)).trajectories,
             api.simulate(model, preset="knockout", target=kinase, times=(0, 10, 20, 40, 80), out=out).trajectories]
    table = pd.concat(parts)
    sites = table[table.variable.str.startswith(("X_", "Xsite_"))]          # one form per site, or the sum of a site's forms
    return sites.pivot(index=["variable", "time"], columns="scenario", values="fold_change")


def export(run: Path, out: Path) -> dict:
    """The model as SBML and the estimation problem as PEtab, for other tools."""
    return {"sbml": api.export_sbml(run, out / "sbml", overwrite=True), "petab": api.export_petab(run, out / "petab", overwrite=True)}


def bundle(run: Path) -> dict:
    """Checks the bundle, the one file that holds the run: register or share this."""
    path = api.bundle_path(run)
    result = api.check_bundle(path)
    if not result.ok:
        raise SystemExit(f"{path}: {result.errors}")
    return {"bundle": str(path), **{k: v for k, v in api.inspect_bundle(path).items() if k in ("schema", "fitted", "observations")}}


def main(project: Path) -> None:
    folders, report = studies(project), project / "report"
    report.mkdir(exist_ok=True)
    for name, folder in folders.items():
        print(f"== {name}", *check(folder), sep="\n   ")
    runs = fit(project, folders)
    table = compare(runs)
    table.to_csv(report / "hypotheses.csv", index=False)
    print(table.to_string(index=False))
    best = table.hypothesis[0]
    use(runs[best])
    fitted = parameters(runs[best])
    fitted.to_csv(report / "parameters.csv", index=False)
    print(fitted.to_string(index=False))
    kinase = fitted.name[fitted.name.str.startswith("c_k[")].iloc[0][4:-1]
    predict(runs[best], kinase, report / f"knockout_{kinase}.pke.zip").to_csv(report / f"knockout_{kinase}.csv")
    print(plot_fit(runs[best], report / "fit.png"), export(runs[best], report)["sbml"], bundle(runs[best]), sep="\n")


if __name__ == "__main__":          # needed: phoskintime starts worker processes that import this file
    main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent)
