"""Stand-ins for the tools' Python classes, with the shapes their facade branches give them (FACADE_LOG.md), until
they are released: `ptmcurve` (convert, entities, smooth, Bundle), ptmweave's `Network.regulators` and `.around`,
`kinopt.KinOpt`, `tfopt.TFOpt`, `phoskintime.Model` and `compare`, and `phoskintime_ude` (UDE.from_run, Result).

NOTHING HERE IS A FIT. The numbers are simple invented functions of the invented data (means, differences,
constants), made only so that every table and figure of the facade has the right columns. Every file a stand-in
writes says "stand-in". `install()` puts them in place (`pktmodels.tools.use`); `remove()` takes them away.
"""
from __future__ import annotations

import json
import types
from collections import namedtuple
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

STAND_IN = {"stand_in": True, "note": "pktmodels test stand-in: not a fit"}
#: ptmweave stand-in edges (source accession, target canonical id, edge_type); `build` keeps those whose ends are
#: input entities. The example's invented network.
EDGES = [("P23458", "P42229-Y-694-phospho", "enzyme->site"), ("P23458", "P51692-Y-699-phospho", "enzyme->site"),
         ("P42229", "Q9NSE2", "tf->gene"), ("P51692", "Q9NSE2", "tf->gene")]
CALLS: list = []          # (tool, method, args, kwargs) of every stand-in call, for the tests


def _record(tool, method, *args, **kwargs):
    CALLS.append((tool, method, args, kwargs))


def _figure(title):
    from matplotlib.figure import Figure
    fig = Figure(figsize=(4, 3))
    ax = fig.subplots()
    ax.set_title(f"{title} (stand-in)")
    return fig


def _bar(df, label, value, title, top=10):
    from matplotlib.figure import Figure
    df = df.sort_values(value, ascending=False).head(top)
    fig = Figure(figsize=(5, 0.3 * len(df) + 1.2), layout="constrained")
    fig.subplots().barh(df[label].astype(str)[::-1], df[value][::-1])
    fig.suptitle(f"{title} (stand-in)")
    return fig


# ==== ptmcurve =======================================================================================================
Converted = namedtuple("Converted", "path dropped notes design")


def _design(path):
    d = pd.read_csv(path, sep=None, engine="python", dtype=str)
    units = set(d["time_unit"]) if "time_unit" in d else {"min"}
    return {"samples": [{"sample": r["sample"], "condition": r["condition"], "replicate": r["replicate"],
                         "time": float(r["time"])} for r in d.to_dict("records")],
            "time_unit": units.pop(), "notes": [], "source": {"kind": "table", "path": str(path)}}


def convert(file, out, design=None):
    """A MaxQuant-like sites table -> ptmcurve's canonical long table (log2 of the intensities, as ptmcurve does)."""
    _record("ptmcurve", "convert", file, out, design=design)
    raw = pd.read_csv(file, sep="\t", dtype=str)
    samples = [c[len("Intensity "):] for c in raw.columns if c.startswith("Intensity ")]
    rows = []
    for r in raw.to_dict("records"):
        for s in samples:
            v = float(r[f"Intensity {s}"])
            rows.append({"site_id": f"{r['Proteins']}_{r['Amino acid']}{r['Positions within proteins']}",
                         "protein": r["Proteins"], "gene": r.get("Gene names", ""), "residue": r["Amino acid"],
                         "position": r["Positions within proteins"], "sample": s,
                         "value": np.log2(v) if v > 0 else np.nan, "value_type": "log2_intensity", "ptm": "phospho"})
    pd.DataFrame(rows).to_csv(out, index=False)
    return Converted(Path(out), {}, ["stand-in convert: values log2-transformed"], _design(design) if design else None)


def _readable(input, out_dir):  # noqa: A002
    """An instrument file goes through the stand-in convert first, as ptmcurve reads one itself."""
    head = pd.read_csv(input, sep=None, engine="python", nrows=0)
    if "site_id" in head.columns:
        return Path(input)
    tmp = Path(out_dir) / ".standin_canonical.csv"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(input, sep="\t", dtype=str)
    samples = [c[len("Intensity "):] for c in raw.columns if c.startswith("Intensity ")]
    rows = [{"site_id": f"{r['Proteins']}_{r['Amino acid']}{r['Positions within proteins']}", "protein": r["Proteins"],
             "gene": r.get("Gene names", ""), "residue": r["Amino acid"], "position": r["Positions within proteins"],
             "sample": smp, "value": np.log2(float(r[f"Intensity {smp}"])), "ptm": "phospho"}
            for r in raw.to_dict("records") for smp in samples]
    pd.DataFrame(rows).to_csv(tmp, index=False)
    return tmp


def entities(input, out, entity_kind="ptm_site"):  # noqa: A002 - ptmcurve's name
    _record("ptmcurve", "entities", input, out)
    t = pd.read_csv(_readable(input, Path(out).parent), dtype=str)
    if "protein" not in t:          # a long table keyed by canonical ids
        parts = t["site_id"].str.split("-", expand=True)
        t = t.assign(protein=parts[0], residue=parts[1], position=parts[2], ptm=parts[3])
    t.drop_duplicates("site_id")[["site_id", "protein", "residue", "position", "ptm"]].to_csv(out, index=False)
    return Path(out)


def smooth(input, out, value_type=None, time_unit=None, id_map=None, *, design=None, **options):  # noqa: A002
    """Invented curves: the per-time mean of the observations, sd 0.1, velocity their differences."""
    _record("ptmcurve", "smooth", input, out, value_type=value_type, time_unit=time_unit, id_map=id_map,
            design=design, **options)
    obs = pd.read_csv(_readable(input, Path(out).parent), dtype={"site_id": str, "condition": str, "replicate": str})
    if "sample" in obs:
        d = pd.DataFrame(_design(design)["samples"])
        obs = obs.drop(columns=[c for c in ("condition", "replicate", "time") if c in obs]).merge(d, on="sample")
    ids = pd.read_csv(id_map, dtype=str, keep_default_na=False)[["site_id", "id"]] if id_map else None
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    curves = obs.groupby(["site_id", "condition", "time"], as_index=False)["value"].mean().rename(columns={"value": "mean"})
    curves["sd"] = 0.1
    curves["velocity_mean"] = curves.groupby(["site_id", "condition"])["mean"].diff().fillna(0.0)
    curves["velocity_sd"] = 0.05
    curves["interpolated"], curves["extrapolated"] = False, False
    series = curves.groupby(["site_id", "condition"], as_index=False).agg(t_first=("time", "min"), t_last=("time", "max"),
                                                                          spread=("mean", lambda v: v.max() - v.min()))
    if ids is not None:
        series = series.merge(ids.rename(columns={"id": "ptm_id"}), on="site_id", how="left")
    else:
        series["ptm_id"] = ""
    stats = series[["site_id", "condition"]].assign(q_mod_f=np.where(series["spread"] > 0.5, 0.01, 0.5))
    curves.to_csv(out / "curves.csv", index=False)
    series.drop(columns="spread").to_csv(out / "series.csv", index=False)
    obs.assign(used=True, noise_sd=0.1).to_csv(out / "observations.csv", index=False)
    stats.to_csv(out / "stats.csv", index=False)
    (out / "metadata.json").write_text(json.dumps({**STAND_IN, "dataset": {"time_unit": "min"}}))
    return Bundle(out)


class Bundle:
    def __init__(self, folder):
        self.folder = Path(folder)
        if not (self.folder / "metadata.json").is_file():
            raise RuntimeError(f"{self.folder}: not a ptmcurve bundle (no metadata.json)")

    def _t(self, name):
        p = self.folder / f"{name}.csv"
        return pd.read_csv(p, dtype={"site_id": str, "condition": str, "ptm_id": str}) if p.is_file() else None

    curves = property(lambda self: self._t("curves"))
    series = property(lambda self: self._t("series"))
    observations = property(lambda self: self._t("observations"))
    stats = property(lambda self: self._t("stats"))
    contrasts = property(lambda self: self._t("contrasts"))
    metadata = property(lambda self: json.loads((self.folder / "metadata.json").read_text()))


ptmcurve = types.SimpleNamespace(convert=convert, entities=entities, smooth=smooth, Bundle=Bundle, Converted=Converted,
                                 __version__="stand-in")


# ==== ptmweave: the released build/read/Network, with W1 regulators and W2 around ===================================
EVIDENCE = ["curated", "high-throughput", "predicted", "co-evolution"]


def _ptmweave():
    import ptmweave as pw

    class Network(pw.Network):
        def _known(self, id):
            if id not in set(self.nodes["id"]):
                raise KeyError(f"{id!r} is not in the network")

        def regulators(self, id):
            _record("ptmweave", "regulators", id)
            self._known(id)
            e = self.edges[(self.edges["target_id"] == id) & self.edges["edge_type"].isin(["enzyme->site", "tf->gene"])]
            order = e["evidence_class"].map({k: i for i, k in enumerate(EVIDENCE)})
            return e.assign(_o=order).sort_values(["_o", "source_db", "score"], ascending=[True, True, False]) \
                .drop(columns="_o").reset_index(drop=True)

        def around(self, id, depth=1):
            _record("ptmweave", "around", id, depth=depth)
            self._known(id)
            keep = {id}
            for _ in range(depth):
                hit = self.edges["source_id"].isin(keep) | self.edges["target_id"].isin(keep)
                keep |= set(self.edges.loc[hit, "source_id"]) | set(self.edges.loc[hit, "target_id"])
            edges = self.edges[self.edges["source_id"].isin(keep) & self.edges["target_id"].isin(keep)]
            manifest = json.loads(json.dumps(self.manifest))
            manifest.setdefault("filters", {}).setdefault("after_build", []).append({"around": id, "depth": depth})
            return Network(self.nodes[self.nodes["id"].isin(keep)], edges, manifest)

    def build(entities, sources=None, **options):
        _record("ptmweave", "build", entities, sources=sources, **options)
        t = pd.read_csv(entities, dtype=str, keep_default_na=False)
        nodes, ids = [], set()
        for r in t.to_dict("records"):
            site = bool(r["residue"])
            i = f"{r['uniprot']}-{r['residue']}-{r['position']}-{r['ptm']}" if site else r["uniprot"]
            ids.add(i)
            nodes.append({"id": i, "kind": "site" if site else "protein", "uniprot": r["uniprot"], "gene": r["gene"],
                          "residue": r["residue"] or None, "position": r["position"] or None, "ptm": r["ptm"] or None,
                          "in_input": True})
        edges = [{"source_id": s, "target_id": d, "edge_type": k, "sign": 1, "score": 1.0,
                  "evidence_class": "predicted" if sources and "kinase_library" in sources else "curated",
                  "source_db": "stand-in", "db_version": "0", "reference": "", "licence": "CC0-1.0"}
                 for s, d, k in EDGES if s in ids and d in ids]
        manifest = {"format": pw.FORMAT, **STAND_IN, "sources": {"stand-in": {"title": "stand-in", "status": "on", "version": "0", "licence": "CC0-1.0",
                                                         "licence_url": "", "non_commercial": False, "redistribution": "yes",
                                                         "files": [], "score_kind": "none", "score_range": None}},
                    "licences": {"licences": ["CC0-1.0"], "non_commercial": False}, "unmapped": [],
                    "filters": {"after_build": []}}
        return Network(pd.DataFrame(nodes), pd.DataFrame(edges), manifest)

    def read(directory):
        n = pw.read(directory)
        return Network(n.nodes, n.edges, n.manifest)

    return types.SimpleNamespace(build=build, read=read, Network=Network, __version__=f"{pw.__version__}+stand-in")


# ==== KinOpt and TFOpt ===============================================================================================
def _sheet(folder, layer):
    try:
        return pd.read_excel(Path(folder) / "data.xlsx", sheet_name=layer)
    except ValueError:
        return pd.DataFrame()


def _edges(folder, kind):
    p = Path(folder) / "network" / "edges.parquet"
    e = pd.read_parquet(p) if p.is_file() else pd.DataFrame(columns=["source_id", "target_id", "edge_type"])
    return e[e["edge_type"] == kind]


class KinOpt:
    """kinopt.KinOpt(study_folder, condition=None) as on its feat/facade branch (FACADE_LOG K1-K3)."""

    def __init__(self, study_folder, condition=None):
        self.folder, self.condition = Path(study_folder), condition
        self.results_dir = self.folder / "results_kinopt"
        self.bundle = None
        _record("kinopt", "KinOpt", study_folder, condition=condition)

    def fit(self, **settings):
        _record("kinopt", "fit", **settings)
        self.results_dir.mkdir(exist_ok=True)
        (self.results_dir / "run_config.json").write_text(json.dumps({**STAND_IN, "condition": self.condition, **settings}))
        e = _edges(self.folder, "enzyme->site")
        pd.DataFrame({"kinase": e["source_id"], "site": e["target_id"], "contribution": 1.0 / max(len(e), 1)}) \
            .to_csv(self.results_dir / "contributions.csv", index=False)
        return self

    def _c(self):
        p = self.results_dir / "contributions.csv"
        if not p.is_file():
            raise RuntimeError(f"{self.folder} has no KinOpt result yet (results_kinopt/run_config.json); call .fit() first")
        return pd.read_csv(p)

    def activity(self):
        return self._c().groupby("kinase", as_index=False)["contribution"].sum().rename(columns={"contribution": "activity_auc"})

    def contributions(self, site=None):
        c = self._c()
        if site is not None and site not in set(c["site"]):
            raise KeyError(f"no site {site!r}")
        return c if site is None else c[c["site"] == site].reset_index(drop=True)

    def knockouts(self):
        return self._c().assign(effect=-1.0, selected=True)

    def fragile(self):
        return self._c().groupby("site", as_index=False).size().rename(columns={"size": "n_kinases"})

    def tables(self):
        return {"kinase_activity": self.activity(), "contributions": self.contributions(),
                "knockout_matrix": self.knockouts(), "target_fragility": self.fragile()}

    def plot_activity(self, top=10):
        return _bar(self.activity(), "kinase", "activity_auc", "kinase activity", top)

    def plot_contributions(self, site):
        return _bar(self.contributions(site), "kinase", "contribution", f"contributions to {site}")

    def plot_knockouts(self):
        return _figure("knockouts")


class TFOpt:
    """tfopt.TFOpt(study_folder, condition=None) as on its feat/facade branch (FACADE_LOG T1-T3)."""

    def __init__(self, study_folder, condition=None):
        self.folder, self.condition = Path(study_folder), condition
        self.results_dir = self.folder / "results_tfopt"
        self.bundle = None
        _record("tfopt", "TFOpt", study_folder, condition=condition)

    def fit(self, progress=None, quiet=False, **settings):
        _record("tfopt", "fit", **settings)
        self.results_dir.mkdir(exist_ok=True)
        (self.results_dir / "run_config.json").write_text(json.dumps({**STAND_IN, **settings}))
        e = _edges(self.folder, "tf->gene")
        pd.DataFrame({"TF": e["source_id"], "mRNA": e["target_id"], "contribution": 0.5}) \
            .to_csv(self.results_dir / "edge_contributions.csv", index=False)
        return self

    def _c(self):
        p = self.results_dir / "edge_contributions.csv"
        if not p.is_file():
            raise RuntimeError("no TFOpt result yet; call .fit() first")
        return pd.read_csv(p)

    def load(self):
        return self._c().groupby("TF", as_index=False)["contribution"].sum().rename(columns={"contribution": "total_load_auc_abs"})

    def contributions(self, target=None):
        c = self._c()
        return c if target is None else c[c["mRNA"] == target].reset_index(drop=True)

    def knockouts(self):
        return self._c().assign(effect=-0.5)

    def tables(self):
        return {"regulatory_load": self.load(), "edge_contributions": self.contributions(), "knockout_effects": self.knockouts()}

    def plot_load(self, top=10):
        return _bar(self.load(), "TF", "total_load_auc_abs", "TF load", top)

    def plot_diagram(self, **options):
        return _figure("TF diagram")


# ==== phoskintime ====================================================================================================
def _newest(results: Path):
    runs = [p for p in results.glob("*") if (p / "metadata.json").is_file()] if results.is_dir() else []
    return max(runs, key=lambda p: p.name) if runs else None


class Model:
    """phoskintime.Model(study_folder) as on its feat/facade branch (P1-P8). Ids: accession, psite "Y_694"."""

    def __init__(self, study_folder):
        self.root = Path(study_folder)
        if not (self.root / "config.toml").is_file():
            raise FileNotFoundError(f"{self.root}: not a study folder")
        self.run_dir = _newest(self.root / "results")

    def fit(self, *, likelihood=None, posterior=None, priors=None, extra_args=(), output_dir=None, log=None):
        _record("phoskintime", "fit", self.root, likelihood=likelihood, posterior=posterior, priors=priors,
                **({"extra_args": list(extra_args)} if extra_args else {}))
        n = len([p for p in (self.root / "results").glob("run_*") if p.is_dir()]) if (self.root / "results").is_dir() else 0
        run = self.root / "results" / f"run_{n + 1:03d}"
        run.mkdir(parents=True)
        (run / "metadata.json").write_text(json.dumps({**STAND_IN, "multistart": {"status": "complete"},
                                                       "likelihood": likelihood}))
        rows = []
        for layer in ("protein", "mrna", "phospho"):
            df = _sheet(self.root, layer)
            times = [c for c in df.columns if str(c).replace(".", "").isdigit()]
            for r in df.to_dict("records"):
                psite = f"{r['residue']}_{int(r['position'])}" if layer == "phospho" else ""
                for t in times:
                    if pd.notna(r[t]):
                        rows.append({"layer": layer, "protein": r["protein"], "psite": psite, "time": float(t),
                                     "value_obs": float(r[t]), "value_pred": 0.9 * float(r[t])})
        pd.DataFrame(rows).to_csv(run / "trajectories.csv", index=False)
        self.run_dir = run
        return self

    def _run(self):
        if self.run_dir is None:
            raise RuntimeError(f"{self.root}: no finished run in results/; call .fit() first")
        return self.run_dir

    def explain(self):
        text = (self.root / "mechanism.toml").read_text()
        return f"stand-in explanation: {text.count('[[reactions]]')} reactions"

    def equations(self):
        self._run()
        return "# Equations (stand-in)\n\nd[X]/dt = k_in - k_out X\n"

    def trajectories(self):
        return pd.read_csv(self._run() / "trajectories.csv", dtype={"psite": str})

    def parameters(self):
        self._run()
        return pd.DataFrame({"name": ["k_in", "k_out"], "value": [1.0, 0.5], "source": ["stand-in"] * 2})

    def sensitivity(self, observable=None):
        self._run()
        return pd.DataFrame({"parameter": ["k_in", "k_out"], "mu_star": [0.3, 0.7],
                             **({"observable": [observable] * 2} if observable else {})})

    def steady_state(self):
        self._run()
        return pd.DataFrame({"protein": ["P42229"], "steady_state": [1.0]})

    def tables(self):
        return {"trajectories": self.trajectories(), "parameters": self.parameters(), "missing": {}}

    def plot_fit(self, layer=None, site=None):
        _record("phoskintime", "plot_fit", layer=layer, site=site)
        return _figure(f"fit {layer} {site}")

    def plot_sensitivity(self, observable=None, top=15):
        _record("phoskintime", "plot_sensitivity", observable, top=top)
        return _figure(f"sensitivity {observable}")

    @property
    def lab(self):
        return Lab(self)

    def export(self, folder, **options):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "STAND_IN.txt").write_text("stand-in export: not a model\n")
        return {"folder": str(folder)}

    def make_bundle(self, out=None, **options):
        p = Path(out or self._run().with_suffix(".standin.json"))
        p.write_text(json.dumps(STAND_IN))
        return p

    def explore(self, **options):
        print("stand-in explore: nothing is served")
        return 0


class Lab:
    def __init__(self, model):
        self.model = model

    def _result(self, scenario, **record):
        _record("phoskintime", "lab." + scenario, **record)
        t = self.model.trajectories()
        rows = []
        for (p, s), g in t.groupby(["protein", t["psite"].fillna("")]):
            var = f"X_{p}_{s}" if s else f"Ptotal_{p}"
            for _, r in g.iterrows():
                rows += [{"scenario": "timecourse", "time": r["time"], "variable": var, "value": r["value_pred"],
                          "fold_change": r["value_pred"]},
                         {"scenario": scenario, "time": r["time"], "variable": var, "value": 0.5 * r["value_pred"],
                          "fold_change": 0.5 * r["value_pred"]}]
        return types.SimpleNamespace(trajectories=pd.DataFrame(rows).drop_duplicates(), bands=pd.DataFrame(),
                                     draws={}, experiments=[scenario])

    def knockout(self, target):
        return self._result("knockout", target=target)

    def inhibit(self, target, fraction):
        return self._result("inhibit", target=target, fraction=fraction)

    def knockdown(self, target, fraction):
        return self._result("knockdown", target=target, fraction=fraction)

    def dose_response(self, target):
        return self._result("dose_response", target=target)

    def pulse(self, target, off, tau):
        return self._result("pulse", target=target, off=off, tau=tau)

    def cut(self, kinase, site):
        return self._result("cut", kinase=kinase, site=site)

    def next_experiment(self, **options):
        _record("phoskintime", "lab.next_experiment", **options)
        return pd.DataFrame({"design": ["D1", "D2"], "description": ["stand-in", "stand-in"], "rank": [1, 2],
                             "status": ["ok", "ok"]})


def compare(models):
    _record("phoskintime", "compare", [str(m.run_dir) for m in models])
    return pd.DataFrame({"run": [m.run_dir.name for m in models], "folder": [m.root.name for m in models],
                         "AIC": [10.0 + i for i in range(len(models))]}).assign(dAIC=lambda d: d.AIC - d.AIC.min())


phoskintime = types.SimpleNamespace(Model=Model, compare=compare, __version__="stand-in")


# ==== phoskintime-ude ================================================================================================
@dataclass(frozen=True)
class Result:
    correction: object
    history: pd.DataFrame
    predictions: pd.DataFrame
    reactions: pd.DataFrame
    summary: dict
    settings: dict

    def save(self, directory):
        out = Path(directory)
        out.mkdir(parents=True, exist_ok=True)
        for n in ("history", "predictions", "reactions"):
            getattr(self, n).to_csv(out / f"{n}.tsv", sep="\t", index=False)
        (out / "settings.json").write_text(json.dumps(self.settings))
        (out / "summary.json").write_text(json.dumps(self.summary))
        return out

    def figure(self, top=10):
        return _bar(self.reactions, "name", "rms_g", "reactions the mechanism gets wrong", top)


class UDE:
    def __init__(self, run_dir):
        self.run_dir = run_dir

    @classmethod
    def from_run(cls, run_dir, out, *, project_dir=None, **options):
        _record("phoskintime_ude", "from_run", run_dir, out, project_dir=project_dir)
        if (Path(out) / "problem.yaml").is_file():
            raise RuntimeError("phoskintime export failed")            # as phoskintime-ude (FACADE_LOG U1)
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "problem.yaml").write_text("# stand-in\n")
        return cls(run_dir)

    @classmethod
    def from_petab(cls, path, **options):
        _record("phoskintime_ude", "from_petab", path)
        return cls(None)

    def fit(self, reactions="*", **options):
        _record("phoskintime_ude", "fit", reactions, **options)
        return Result(None, pd.DataFrame({"step": [0], "loss": [1.0]}), pd.DataFrame({"time": [0.0]}),
                      pd.DataFrame({"name": ["r1", "r2"], "rms_g": [0.4, 0.1]}), {**STAND_IN, "nll": 1.0},
                      {"reactions": reactions, **options})


phoskintime_ude = types.SimpleNamespace(UDE=UDE, Result=Result, __version__="stand-in")
kinopt = types.SimpleNamespace(KinOpt=KinOpt, __version__="stand-in")
tfopt = types.SimpleNamespace(TFOpt=TFOpt, __version__="stand-in")


def install():
    from pktmodels import tools
    CALLS.clear()
    for name, mod in (("ptmcurve", ptmcurve), ("ptmweave", _ptmweave()), ("kinopt", kinopt), ("tfopt", tfopt),
                      ("phoskintime", phoskintime), ("phoskintime_ude", phoskintime_ude)):
        tools.use(name, mod)


def remove():
    from pktmodels import tools
    for name in tools.TOOLS:
        tools.use(name, None)


# ==== round 2: every registry name of a part, served with invented tables of the logged shapes ========================
def _study_ids(folder):
    """(sites, proteins) of a study folder's ids.csv, canonical ids."""
    p = Path(folder) / "ids.csv"
    if not p.is_file():
        return [], []
    t = pd.read_csv(p, dtype=str, keep_default_na=False)
    t = t[t["status"] == "ok"]
    return sorted(t.loc[t["residue"] != "", "id"]), sorted(t.loc[t["residue"] == "", "id"])


def _serve(owner, e):
    """The stand-in's answer to registry entry `e`: deterministic invented values, never a fit."""
    sites, proteins = owner._ids_known()
    if e.kind == "table" and e.plot and e.plot[0] == "lines":
        _, idcol, x, ys = e.plot[:4]
        ids = {"site_id": sites, "mRNA": proteins, "tf": proteins, "kinase": proteins,
               "observableId": ["X_{}_{}_{}".format(*s.split("-")[:3]) for s in sites if s.count("-") >= 3]}.get(idcol, [""])
        rows = [{**({idcol: i} if idcol else {}), x: t, **{y: 1.0 + 0.1 * t * (k + 1) + 0.01 * j for k, y in enumerate(ys)},
                 **({e.plot[4]: s} if len(e.plot) > 4 else {})}
                for j, i in enumerate(ids) for t in range(4) for s in ((0, 1) if len(e.plot) > 4 else (0,))]
        df = pd.DataFrame(rows)
    elif e.kind == "table" and e.plot:
        df = pd.DataFrame({e.plot[1]: proteins or ["a"], e.plot[2]: [1.0 + i for i in range(len(proteins or ["a"]))]})
    else:
        df = pd.DataFrame({"name": [f"{e.name}_1", f"{e.name}_2"], "value": [1.0, 2.0]})
    if e.kind == "table":
        if not owner._callable_tables:
            return df
        def table(**kw):
            _record(e.part, e.name, **kw)
            want = kw.get(e.keyword) if e.keyword else None
            return df if want is None else df[df[e.plot[1]] == want].reset_index(drop=True) if e.plot else \
                df.assign(of=want)
        return table
    if e.kind == "of":
        return lambda who: (_record(e.part, e.name, who), df.assign(of=who))[1]
    if e.kind == "tables":
        return lambda: {"alpha": df, "beta": df.assign(value=df["value"] * 2)}
    if e.kind == "figure":
        return lambda **kw: _figure(e.name)
    folder = owner._out()

    def call(*args, **kw):
        _record(e.part, e.name, *args, **kw)
        folder.mkdir(parents=True, exist_ok=True)
        if e.name in ("check",):
            return pd.DataFrame({"check": ["inputs"], "ok": [True]})
        if e.name == "accumulators":
            return "stand-in: no accumulators above the threshold"
        if e.name in ("sbgn", "petab"):
            out = Path(args[0])
            out.mkdir(parents=True, exist_ok=True)
            keys = ("pd", "af") if e.name == "sbgn" else ("problem",)
            for k in keys:
                (out / f"stand_in_{k}").write_text("stand-in\n")
            return {k: out / f"stand_in_{k}" for k in keys}
        if e.name == "verify":
            return types.SimpleNamespace(ok=True, errors=[], warnings=["stand-in"])
        if e.name == "parity":
            return pd.DataFrame([{"max_relative_difference": 0.0, "n_compared": 1, "tolerance": kw.get("tolerance", 1e-4),
                                  "ok": True}])
        if e.name == "graph":
            import networkx as nx
            return nx.MultiDiGraph()
        if e.name == "write_tables":
            out = Path(args[0])
            out.mkdir(parents=True, exist_ok=True)
            df.to_csv(out / "stand_in.csv", index=False)
            return out
        if e.name == "figures":
            (folder / "fit.png").write_bytes(b"stand-in")
            return {"fit": folder / "fit.png"}
        path = Path(args[0]) if args else folder / f"{e.name}.html"
        path.write_text(f"stand-in {e.name}\n")
        return path
    return call


class _Serves:
    part, _callable_tables = "", True

    def _ids_known(self):
        return _study_ids(self.folder)

    def _out(self):
        return Path(self.results_dir)

    def __getattr__(self, name):
        from pktmodels import registry
        e = next((e for e in registry.BY_PART.get(type(self).part, {}).values()
                  if (e.method or e.name) == name and e.kind != "own"), None)
        if name.startswith("_") or e is None:
            raise AttributeError(name)
        return _serve(self, e)


class KinOpt2(_Serves, KinOpt):
    part = "kinases"


class TFOpt2(_Serves, TFOpt):
    part = "tfs"


class Bundle2(_Serves, Bundle):
    part, _callable_tables = "curves", False

    def _ids_known(self):
        return sorted(set(self.series["site_id"])), []

    def _out(self):
        return self.folder / "figures"

    def page(self):
        (self.folder / "figures").mkdir(exist_ok=True)
        (self.folder / "figures" / "curves.html").write_text("stand-in\n")
        return self.folder / "figures" / "curves.html"


def _plot(bundle, out=None, **options):
    _record("ptmcurve", "plot", bundle, out=out, **options)
    stem = Path(out) if out else Path(getattr(bundle, "folder", bundle)) / "figures" / "curves"
    stem.parent.mkdir(parents=True, exist_ok=True)
    got = {}
    for fmt in ("svg", "pdf", "html"):
        got[fmt] = stem.with_suffix(f".{fmt}")
        got[fmt].write_text("stand-in\n")
    return got


def _inspect(file, design=None):
    _record("ptmcurve", "inspect", file, design=design)
    return {"detected": "stand-in", "n_sites": 3, "rows_dropped": {}, "design": None if design is None else str(design)}


_smooth1 = smooth


def smooth2(*args, **kwargs):
    return Bundle2(_smooth1(*args, **kwargs).folder)


ptmcurve2 = types.SimpleNamespace(**{**vars(ptmcurve), "Bundle": Bundle2, "smooth": smooth2, "plot": _plot,
                                     "inspect": _inspect})


@dataclass(frozen=True)
class Result2(Result):
    def __getattr__(self, name):
        return _Serves.__getattr__(self, name) if name in ("corrected", "improvement", "heldout") else \
            object.__getattribute__(self, name)

    part, _callable_tables = "gaps", True

    def _ids_known(self):
        return ["P42229-Y-694-phospho"], []

    def gaps(self):
        return self.reactions

    @classmethod
    def open(cls, folder):
        _record("phoskintime_ude", "open", folder)
        out = Path(folder)
        tsv = lambda n: pd.read_csv(out / f"{n}.tsv", sep="\t")   # noqa: E731
        return cls(None, tsv("history"), tsv("predictions"), tsv("reactions"),
                   json.loads((out / "summary.json").read_text()), json.loads((out / "settings.json").read_text()))


class UDE2(UDE):
    def fit(self, reactions="*", **options):
        r = super().fit(reactions, **options)
        return Result2(*(getattr(r, f) for f in ("correction", "history", "predictions", "reactions", "summary", "settings")))

    def parity(self, tolerance=1e-4, reference=None):
        _record("phoskintime_ude", "parity", tolerance=tolerance)
        return pd.DataFrame([{"max_relative_difference": 0.0, "n_compared": 1, "tolerance": tolerance, "ok": True}])


def _ptmweave2():
    """ptmweave 0.3.1 itself (read, Network and all its methods, connectors); only `build` is a stand-in, because a
    real build downloads its sources: it makes a real `ptmweave.Network` of the invented EDGES."""
    import ptmweave as pw
    standin_build = _ptmweave().build

    import importlib
    pw_build = importlib.import_module("ptmweave.build")       # the module (ptmweave.build is also the function)

    def build(entities, sources=None, **options):
        n = standin_build(entities, sources, **options)
        edges = pd.DataFrame(n.edges)
        manifest = {**n.manifest, "input": pw_build._read_entities(entities)[1], "counts": {},      # as a real build
                    "licences": {"licences": ["stand-in: CC0-1.0"], "non_commercial": False,             # writes them
                                 "no_redistribution": False, "notes": []}}
        return pw.Network(n.nodes, edges, manifest)

    return types.SimpleNamespace(build=build, read=pw.read, check=pw.check, Network=pw.Network,
                                 connectors=pw.connectors, __version__=f"{pw.__version__} (build: stand-in)")


class Model2(_Serves, Model):
    """phoskintime.Model with the round-2 names (P14-P38), answered with invented tables."""
    part = "model"

    @property
    def folder(self):
        return self.root

    def _out(self):
        return Path(self.run_dir or self.root / "results")

    @property
    def lab(self):
        return Lab2(self)


class Lab2(_Serves, Lab):
    part = "lab"

    @property
    def folder(self):
        return self.model.root

    def _out(self):
        return Path(self.model.run_dir)

    def timecourse(self, times=None):
        return self._result("timecourse", times=times)

    def interventions(self):
        return self._result("interventions")

    def run(self, file):
        return self._result("run", file=str(file))

    def write(self, result, path):
        _record("phoskintime", "lab.write", path)
        Path(path).write_text("stand-in bundle\n")
        return Path(path)


def overview(models):
    models = models if isinstance(models, dict) else {m.run_dir.name: m for m in models}
    _record("phoskintime", "overview", list(models))
    return pd.DataFrame({"label": list(models), "run": [m.run_dir.name for m in models.values()],
                         "AIC": [10.0 + i for i in range(len(models))]})


phoskintime2 = types.SimpleNamespace(Model=Model2, compare=compare, overview=overview, __version__="stand-in")

import tempfile  # noqa: E402

kinopt2 = types.SimpleNamespace(KinOpt=KinOpt2, __version__="stand-in")
tfopt2 = types.SimpleNamespace(TFOpt=TFOpt2, __version__="stand-in")
phoskintime_ude2 = types.SimpleNamespace(UDE=UDE2, Result=Result2, __version__="stand-in")


#: what `run_my_study.py --real` still stands in for: ptmweave's build, which downloads its sources (its Network is
#: the released one).
NOT_RELEASED_HERE = ("ptmweave",)


def install(only=None):          # noqa: F811 - round 2 replaces round 1's: the same classes with the round-2 names
    """Stand-ins for every tool, or for the tools named in `only` (the others are the released ones)."""
    from pktmodels import tools
    CALLS.clear()
    for name, mod in (("ptmcurve", lambda: ptmcurve2), ("ptmweave", _ptmweave2), ("kinopt", lambda: kinopt2),
                      ("tfopt", lambda: tfopt2), ("phoskintime", lambda: phoskintime2),
                      ("phoskintime_ude", lambda: phoskintime_ude2)):
        tools.use(name, mod() if only is None or name in only else None)
