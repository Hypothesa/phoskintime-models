"""The one list of what a Study offers: part, name, the question it answers, slow or not, and the tool call.

It is the single source of the parts' round-2 attributes (`facade.Registered`), of `study.help()` and
`study.<part>.help()`, and of `examples/gallery.py` (`tools/build_gallery.py` writes it from here).

An entry's `kind` says how the tool's answer is given back:

=========  ===========================================================================================================
own        a method of the part's class itself (round 1); listed here for help() and the gallery
table      an attribute: a View of the DataFrame the tool's method returns; `.table(site=...)` passes the keyword
of         a method taking one name (`components("JAK1")`): a View of the DataFrame
tables     an attribute: a View of the tool's dict of DataFrames; `.table(name)` picks one (default the first),
           `.tables()` gives the dict
figure     an attribute: a View of the Figure the tool's method draws
call       a method: the tool's answer as it is (a Path, a dict of Paths, a report, a graph), or a View of a DataFrame
=========  ===========================================================================================================

`arg` names how a name is given to the tool: "site" (a canonical site id), "protein" (an accession), or None.
`plot` is how phoskintime-models draws a table that has no drawing code of its own: ("lines", id column, x, [y...])
or ("bars", label column, value column). Nothing else is computed.
"""
from __future__ import annotations

from dataclasses import dataclass

QUESTIONS = {"moves": "what moves?", "could": "who could cause it?", "does": "who does cause it?",
             "works": "how does it work?", "whatif": "what if?", "next": "what to measure next, and what does the "
             "model miss?", "share": "show it, share it"}


@dataclass(frozen=True)
class Entry:
    part: str           # study, data, curves, network, kinases, tfs, model, lab, gaps
    name: str
    question: str       # a key of QUESTIONS
    kind: str           # own, table, of, tables, figure, call
    call: str           # the tool call, for help()
    line: str           # the gallery's line
    method: str = ""    # the tool's attribute (default: name)
    arg: str | None = None
    keyword: str | None = None      # the keyword of a `table` whose filter is a name (site=, target=, tf=)
    slow: bool = False
    plot: tuple | None = None
    source: str = "obj"             # where the method lives: obj (the tool object), module (the tool module)
    needs: str = ""                 # what the tool needs for it beyond the script's steps; the gallery shows why not


def _e(*args, **kw) -> Entry:
    return Entry(*args, **kw)


ENTRIES: list[Entry] = [
    # ---- data and curves: what moves? ---------------------------------------------------------------------------
    _e("data", "add", "moves", "own", "writes data.xlsx's sheet and meta row (ptmcurve.convert with design=)",
       'study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")'),
    _e("data", "add", "moves", "own", 'baseline, your choice: 0 (against t = 0) or "first" (against the earliest '
       'time, for data that start later); intensities need one', 'study.data.add("phospho", "raw/sites.txt", '
       'design="raw/design.tsv", baseline=0)  # or baseline="first"'),
    _e("data", "add", "moves", "own", "the conditions sheet, as you describe them; PhosKinTime refuses undeclared ones",
       'study.data.add("conditions", "raw/conditions.csv")'),
    _e("data", "inspect", "moves", "call", "ptmcurve.inspect(file, design=None)", 'study.data.inspect("raw/sites.txt")',
       source="ptmcurve"),
    _e("data", "plot", "moves", "own", "the coverage of every layer (data.xlsx)", "study.data.plot()"),
    _e("data", "from_chronosptm", "moves", "own", "pkt-models fetch (chronos.fetch_records, fetch.to_study)",
       'study.data.from_chronosptm("Synthetic2026_demo", records="records.json")', slow=True),
    _e("curves", "fit", "moves", "own", "ptmcurve.smooth(...)", "study.curves.fit()"),
    _e("curves", "plot", "moves", "own", "Bundle.curves: posterior mean and sd, with the observations",
       "study.curves.plot(SITE)"),
    _e("curves", "velocity", "moves", "own", "Bundle.curves velocity_mean, velocity_sd", "study.curves.velocity.plot(SITE)"),
    _e("curves", "changing", "moves", "own", "Bundle.stats with q_mod_f <= q", "study.curves.changing(q=0.05).table(top=20)"),
    _e("curves", "shapes", "moves", "table", "Bundle.shapes (smooth(shapes=True))", "study.curves.shapes.table()",
       source="bundle"),
    _e("curves", "samples", "moves", "table", "Bundle.samples (smooth(samples=N))", "study.curves.samples.plot(SITE)",
       source="bundle", plot=("lines", "site_id", "time", ["value"], "sample")),
    _e("curves", "covariance", "moves", "table", "Bundle.covariance (smooth(covariance=True))",
       "study.curves.covariance.table()", source="bundle"),
    _e("curves", "page", "moves", "call", "Bundle.page(): figures/curves.html", "study.curves.page()", source="bundle"),
    _e("curves", "figures", "moves", "call", "ptmcurve.plot(bundle, ...): svg, pdf, html", "study.curves.figures(top=12)",
       method="plot", source="ptmcurve_bundle"),
    # ---- network: who could cause it? ---------------------------------------------------------------------------
    _e("network", "build", "could", "own", "ptmweave.build(entities, sources=...)", "study.network.build(predicted=True)"),
    _e("network", "summary", "could", "own", "Network.summary()", "study.network.summary()"),
    _e("network", "regulators", "could", "own", "Network.regulators(id)", "study.network.regulators(SITE).table()"),
    _e("network", "around", "could", "own", "Network.around(id, depth=1)", "study.network.around(KINASE).plot()"),
    _e("network", "unmapped", "could", "table", "Network.unmapped()", "study.network.unmapped.table()", source="net"),
    _e("network", "licences", "could", "table", "Network.licences()", "study.network.licences.table()", source="net"),
    _e("network", "reported", "could", "table", "Network.reported()", "study.network.reported.table()", source="net",
       needs="dbptm among the build's sources"),
    _e("network", "cytoscape", "share", "call", "Network.cytoscape(path)", 'study.network.cytoscape("il2.cyjs")',
       source="net"),
    _e("network", "graph", "could", "call", "Network.graph(): a networkx MultiDiGraph", "g = study.network.graph()",
       source="net"),
    _e("network", "sources", "could", "table", "ptmweave.connectors.sources()", "study.network.sources.table()",
       method="connectors.sources", source="ptmweave"),
    # ---- kinases and TFs: who does cause it? --------------------------------------------------------------------
    _e("kinases", "fit", "does", "own", "kinopt.KinOpt(folder).fit()", "study.kinases.fit()"),
    _e("kinases", "activity", "does", "own", "KinOpt.activity(), plot_activity(top)", "study.kinases.activity.plot(top=10)"),
    _e("kinases", "contributions", "does", "own", "KinOpt.contributions(site), plot_contributions(site)",
       "study.kinases.contributions.plot(SITE)"),
    _e("kinases", "knockouts", "does", "own", "KinOpt.knockouts(), plot_knockouts()", "study.kinases.knockouts.plot()"),
    _e("kinases", "fragile", "does", "own", "KinOpt.fragile()", "study.kinases.fragile.table(top=10)"),
    _e("kinases", "load", "does", "table", "KinOpt.load()", "study.kinases.load.table(top=10)",
       plot=("bars", "kinase", "total_load_auc_abs")),
    _e("kinases", "edge_load", "does", "table", "KinOpt.edge_load(site=None)", "study.kinases.edge_load.table()",
       keyword="site", arg="site"),
    _e("kinases", "dominant", "does", "table", "KinOpt.dominant(site=None)", "study.kinases.dominant.table()",
       keyword="site", arg="site"),
    _e("kinases", "windows", "does", "table", "KinOpt.windows()", "study.kinases.windows.table()"),
    _e("kinases", "effects", "does", "table", "KinOpt.effects()", "study.kinases.effects.table()"),
    _e("kinases", "components", "does", "of", "KinOpt.components(kinase)", 'study.kinases.components(KINASE).table()',
       arg="protein"),
    _e("kinases", "bounds", "does", "table", "KinOpt.bounds()", "study.kinases.bounds.table()"),
    _e("kinases", "quality", "does", "table", "KinOpt.quality()", "study.kinases.quality.table()"),
    _e("kinases", "similarity", "does", "table", "KinOpt.similarity()", "study.kinases.similarity.table()"),
    _e("kinases", "curves", "does", "table", "KinOpt.curves(site=None)", "study.kinases.curves.plot(SITE)",
       keyword="site", arg="site", plot=("lines", "site_id", "time", ["observed", "fitted"])),
    _e("kinases", "edges", "does", "table", "KinOpt.edges(min_alpha=None)", "study.kinases.edges.table()"),
    _e("kinases", "dag", "does", "of", "KinOpt.dag(protein)", 'study.kinases.dag("STAT5A").table()', arg="protein"),
    _e("kinases", "weights", "does", "tables", "KinOpt.weights(): alpha, beta", "study.kinases.weights.table()"),
    _e("kinases", "starts", "does", "table", "KinOpt.starts()", "study.kinases.starts.table()"),
    _e("kinases", "checks", "does", "tables", "KinOpt.checks(): constraint, KKT and prediction checks",
       "study.kinases.checks.table()"),
    _e("kinases", "dropped", "does", "table", "KinOpt.dropped()", "study.kinases.dropped.table()"),
    _e("kinases", "check", "does", "call", "KinOpt.check(): api.validate_study", "study.kinases.check()"),
    _e("kinases", "verify", "share", "call", "KinOpt.verify(): check_bundle(.bundle)", "study.kinases.verify()"),
    _e("kinases", "write_tables", "share", "call", "KinOpt.write_tables(folder)", 'study.kinases.write_tables("tables/kinopt")'),
    _e("kinases", "page", "share", "call", "KinOpt.page(): sankey.html", "study.kinases.page()"),
    _e("kinases", "figures", "share", "call", "KinOpt.figures(): the run's figure files", "study.kinases.figures()"),
    _e("kinases", "report_page", "share", "call", "KinOpt.report_page(): report.html", "study.kinases.report_page()"),
    _e("tfs", "fit", "does", "own", "tfopt.TFOpt(folder).fit()", "study.tfs.fit()"),
    _e("tfs", "load", "does", "own", "TFOpt.load(), plot_load(top)", "study.tfs.load.plot(top=10)"),
    _e("tfs", "contributions", "does", "own", "TFOpt.contributions(target=None)", "study.tfs.contributions.table()"),
    _e("tfs", "knockouts", "does", "own", "TFOpt.knockouts(): long knockout_effects (KinOpt's is the grid)",
       "study.tfs.knockouts.table()"),
    _e("tfs", "diagram", "does", "own", "TFOpt.plot_diagram() (needs Graphviz)", "study.tfs.diagram.plot()"),
    _e("tfs", "activity", "does", "table", "TFOpt.activity()", "study.tfs.activity.plot(top=10)",
       plot=("lines", "tf", "time", ["activity"])),
    _e("tfs", "dominant", "does", "table", "TFOpt.dominant(target=None)", "study.tfs.dominant.table()",
       keyword="target", arg="protein"),
    _e("tfs", "effects", "does", "table", "TFOpt.effects()", "study.tfs.effects.table()"),
    _e("tfs", "components", "does", "table", "TFOpt.components(tf=None)", "study.tfs.components.table()",
       keyword="tf", arg="protein"),
    _e("tfs", "bounds", "does", "table", "TFOpt.bounds()", "study.tfs.bounds.table()"),
    _e("tfs", "quality", "does", "table", "TFOpt.quality()", "study.tfs.quality.table()"),
    _e("tfs", "similarity", "does", "table", "TFOpt.similarity()", "study.tfs.similarity.table()"),
    _e("tfs", "curves", "does", "table", "TFOpt.curves(target=None)", 'study.tfs.curves.plot("CISH")',
       keyword="target", arg="protein", plot=("lines", "mRNA", "time", ["observed", "fitted"])),
    _e("tfs", "edges", "does", "table", "TFOpt.edges(target=None)", "study.tfs.edges.table()",
       keyword="target", arg="protein"),
    _e("tfs", "weights", "does", "tables", "TFOpt.weights(): alpha, beta", "study.tfs.weights.table()"),
    _e("tfs", "starts", "does", "table", "TFOpt.starts()", "study.tfs.starts.table()"),
    _e("tfs", "checks", "does", "tables", "TFOpt.checks()", "study.tfs.checks.table()"),
    _e("tfs", "warnings", "does", "table", "TFOpt.warnings()", "study.tfs.warnings.table()"),
    _e("tfs", "constraints", "does", "figure", "TFOpt.plot_constraints() (needs Graphviz)", "study.tfs.constraints.plot()",
       method="plot_constraints"),
    _e("tfs", "check", "does", "call", "TFOpt.check(): api.validate", "study.tfs.check()"),
    _e("tfs", "verify", "share", "call", "TFOpt.verify(): check_bundle(.bundle)", "study.tfs.verify()"),
    _e("tfs", "write_tables", "share", "call", "TFOpt.write_tables(folder)", 'study.tfs.write_tables("tables/tfopt")'),
    _e("tfs", "page", "share", "call", "TFOpt.page(mode='contribution') (needs gravis)", "study.tfs.page()"),
    _e("tfs", "figures", "share", "call", "TFOpt.figures(): the run's figure files", "study.tfs.figures()"),
    _e("tfs", "report_page", "share", "call", "TFOpt.report_page(): report.html", "study.tfs.report_page()"),
    # ---- the model: how does it work? ---------------------------------------------------------------------------
    _e("model", "explain", "works", "own", "api.explain_mechanism", "study.model.explain()"),
    _e("model", "fit", "works", "own", "phoskintime.Model(folder).fit(likelihood=...)",
       'study.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml", '
       'fit_evaluations_per_parameter=500, sensitivity=True, sensitivity_by_observable=True)', slow=True),
    _e("model", "plot", "works", "own", "Model.plot_fit(layer, site)", "study.model.plot()"),
    _e("model", "equations", "works", "own", "Model.equations()", 'study.model.equations.save("il2_equations.md")'),
    _e("model", "parameters", "works", "own", "Model.parameters()", "study.model.parameters.table()"),
    _e("model", "sensitivity", "works", "own", "Model.sensitivity(observable), plot_sensitivity",
       "study.model.sensitivity.plot(SITE)"),
    _e("model", "steady_state", "works", "own", "Model.steady_state()", "study.model.steady_state.table()"),
    _e("study", "rivals", "works", "own", "one folder per api.presets() family; phoskintime.compare",
       'rivals = study.rivals("sequential", "saturation")', slow=True),
    _e("rivals", "overview", "works", "own", "phoskintime.overview({family: model})", "rivals.overview().table()",
       slow=True),
    _e("model", "check", "works", "call", "Model.check(): phoskintime.study.check", "study.model.check()"),
    _e("model", "activity", "works", "table", "Model.activity(): table kinase_activity", "study.model.activity.table()"),
    _e("model", "quality", "works", "table", "Model.quality(): table metrics", "study.model.quality.table()"),
    _e("model", "starts", "works", "table", "Model.starts(): table multistart", "study.model.starts.table()"),
    _e("model", "bounds", "works", "table", "Model.bounds(): parameters near their bounds (insights)",
       "study.model.bounds.table()"),
    _e("model", "coverage", "works", "tables", "Model.coverage(): insights/network tables", "study.model.coverage.table()"),
    _e("model", "insights", "works", "tables", 'Model.insights(): api.analyze("insights")', "study.model.insights.table()"),
    _e("model", "dense", "works", "table", "Model.dense(): table trajectories_dense", "study.model.dense.table()",
       needs="dense_trajectory_points > 0 in the config"),
    _e("model", "forms", "works", "table", "Model.forms(): table forms", "study.model.forms.table()",
       needs="a family with generated forms"),
    _e("model", "rates", "works", "table", "Model.rates(): S_rates_picked.csv", "study.model.rates.table()"),
    _e("model", "motifs", "works", "table", "Model.motifs(): networkpruning preprocess_network", "study.model.motifs.table()"),
    _e("model", "accumulators", "works", "call", 'Model.accumulators(threshold=100.0): api.analyze("accumulators")',
       "print(study.model.accumulators())"),
    _e("model", "subnetworks", "works", "call", 'Model.subnetworks(folder, hops=1): api.analyze("subnetworks")',
       'study.model.subnetworks("sub/")'),
    _e("model", "posterior", "works", "table", 'Model.posterior(source="laplace"): api.load_draws',
       "study.model.posterior.table()", needs='study.model.fit(posterior="laplace")'),
    _e("model", "profiles", "works", "table", 'Model.profiles(): profile likelihoods (api.analyze("profiles"))',
       "study.model.profiles.table()", slow=True),
    _e("model", "ensemble", "works", "table", 'Model.ensemble(**settings): api.analyze("ensemble")',
       'study.model.ensemble.table(source="laplace")', slow=True),
    _e("model", "phase", "works", "table", "Model.phase(): the ensemble's phase trajectories",
       "study.model.phase.table()", slow=True),
    _e("model", "flux", "works", "table", "Model.flux(): the ensemble's flux.csv", "study.model.flux.table()", slow=True),
    _e("model", "temporal", "works", "table", 'Model.temporal(samples=128, seed=0): api.analyze("temporal")',
       "study.model.temporal.table()", slow=True),
    # ---- what if? -------------------------------------------------------------------------------------------------
    _e("lab", "knockout", "whatif", "own", "Model.lab.knockout(target)", "lab.knockout(KINASE).plot(SITE)"),
    _e("lab", "inhibit", "whatif", "own", "Model.lab.inhibit(target, fraction)", "lab.inhibit(KINASE, 0.8).plot(SITE)"),
    _e("lab", "knockdown", "whatif", "own", "Model.lab.knockdown(target, fraction)", 'lab.knockdown("STAT5A", 0.5).plot(SITE)'),
    _e("lab", "dose_response", "whatif", "own", "Model.lab.dose_response(target)", "lab.dose_response(KINASE).plot(SITE)"),
    _e("lab", "pulse", "whatif", "own", "Model.lab.pulse(target, off, tau)", "lab.pulse(KINASE, off=30, tau=5).plot(SITE)"),
    _e("lab", "cut", "whatif", "own", "Model.lab.cut(kinase, site)", "lab.cut(KINASE, SITE).plot(SITE)"),
    _e("lab", "timecourse", "whatif", "call", "Model.lab.timecourse(times=None): preset timecourse",
       "lab.timecourse().plot(SITE)"),
    _e("lab", "interventions", "whatif", "call", "Model.lab.interventions(): preset d5", "lab.interventions().plot(SITE)",
       slow=True),
    _e("lab", "run", "whatif", "call", "Model.lab.run(file): api.read_experiments, api.simulate",
       'lab.run("experiments.json").plot(SITE)', needs="an experiments file (api.write_experiments)"),
    _e("lab", "write", "share", "call", "Model.lab.write(result, path): sim.bundle.write_bundle",
       'lab.write(lab.knockout(KINASE), "ko.pke.zip")'),
    # ---- what next, what is missed ----------------------------------------------------------------------------------
    _e("lab", "next_experiment", "next", "own", 'api.analyze("design")', "lab.next_experiment().table()"),
    _e("gaps", "fit", "next", "own", "UDE.from_run(run).fit()", "study.gaps.fit()", slow=True),
    _e("gaps", "plot", "next", "own", "Result.figure(top)", "study.gaps.plot(top=10)"),
    _e("gaps", "corrected", "next", "table", "Result.corrected()", "study.gaps.corrected.table()", source="result",
       plot=("lines", "observableId", "time", ["measurement", "mechanistic", "corrected"])),
    _e("gaps", "improvement", "next", "table", "Result.improvement()", "study.gaps.improvement.table()", source="result"),
    _e("gaps", "history", "next", "table", "Result.history (an attribute)", "study.gaps.history.plot()",
       source="result_attr", plot=("lines", None, "step", ["loss"])),
    _e("gaps", "heldout", "next", "table", "Result.heldout()", "study.gaps.heldout.table()", source="result",
       needs="study.gaps.fit(holdout_times=[...])"),
    _e("gaps", "parity", "next", "call", "UDE.parity(tolerance=1e-4)", "study.gaps.parity()", source="ude"),
    # ---- share ------------------------------------------------------------------------------------------------------
    _e("kinases", "show", "share", "own", "Study(show=True), or .show() on any result: a rich table, the IDE, the results "
       "page, a notebook (show.py); pkt-models page saves after the script", "study.kinases.activity.show()"),
    _e("study", "report", "share", "own", "one HTML of the session (report.write)", 'study.report("il2.html")'),
    _e("study", "export", "share", "own", "api.export_standards + the session's tables and figures", 'study.export("il2/")'),
    _e("study", "bundle", "share", "own", "api.make_bundle", "study.bundle()"),
    _e("model", "figures", "share", "call", "Model.figures(): the run's PNG and PDF files", "study.model.figures()"),
    _e("model", "verify", "share", "call", "Model.verify(): api.check_bundle on the run's bundle", "study.model.verify()"),
    _e("model", "sbml", "share", "call", "Model.sbml(folder): api.export_sbml", 'study.model.sbml("model/")'),
    _e("model", "sbgn", "share", "call", "Model.sbgn(folder): SBGN PD and AF maps", 'study.model.sbgn("maps/")'),
    _e("model", "petab", "share", "call", "Model.petab(folder): api.export_petab", 'study.model.petab("petab/")'),
    _e("model", "webapp", "share", "call", 'Model.webapp(folder): api.export("webapp")', 'study.model.webapp("app/")',
       slow=True),
    _e("study", "explore", "share", "own", "networkmodel.app.server.serve (until Ctrl+C)", "study.explore()", slow=True),
]

#: part -> {name: Entry}
BY_PART: dict[str, dict[str, Entry]] = {}
for _entry in ENTRIES:
    BY_PART.setdefault(_entry.part, {})[_entry.name] = _entry


def lines(part: str | None = None) -> str:
    """help(): every entry (of one part), grouped by question, one line each; slow ones say so."""
    out = []
    for key, question in QUESTIONS.items():
        rows = [e for e in ENTRIES if e.question == key and (part is None or e.part == part)]
        if not rows:
            continue
        out.append(question)
        width = max(len(e.line) for e in rows)
        out += [f"  {e.line:<{width}}  {'slow  ' if e.slow else ''}{e.call}{f' (needs {e.needs})' if e.needs else ''}"
                for e in rows]
    return "\n".join(out)
