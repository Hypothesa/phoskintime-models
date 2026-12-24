"""Every line a Study offers, grouped by question (written from src/pktmodels/registry.py by tools/build_gallery.py).

Run it after examples/my_study.py, in the same folder: the steps that finished there are skipped here. Lines marked
slow fit, sample or serve; they run only with PKTMODELS_SLOW=1. `study.help()` prints the same list.
"""
# %% setup
import os

from pktmodels import Study

SLOW = os.environ.get("PKTMODELS_SLOW") == "1"
SITE, KINASE = "STAT5A Y694", "JAK1"
study = Study("studies/il2", title="IL-2 signalling")
lab = study.model.lab
study.help()


# %% what moves?
study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")
study.data.add("phospho", "raw/sites.txt", design="raw/design.tsv", baseline=0)  # or baseline="first"
study.data.add("conditions", "raw/conditions.csv")
study.data.inspect("raw/sites.txt")
study.data.plot()
if SLOW:  # slow: pkt-models fetch (chronos.fetch_records, fetch.to_study)
    study.data.from_chronosptm("Synthetic2026_demo", records="records.json")
study.curves.fit()
study.curves.plot(SITE)
study.curves.velocity.plot(SITE)
study.curves.changing(q=0.05).table(top=20)
study.curves.shapes.table()
study.curves.samples.plot(SITE)
study.curves.covariance.table()
study.curves.page()
study.curves.figures(top=12)

# %% who could cause it?
study.network.build(predicted=True)
study.network.summary()
study.network.regulators(SITE).table()
study.network.around(KINASE).plot()
study.network.unmapped.table()
study.network.licences.table()
try:  # needs dbptm among the build's sources
    study.network.reported.table()
except Exception as err:
    print("study.network.reported.table: not available here:", err)
g = study.network.graph()
study.network.sources.table()

# %% who does cause it?
study.kinases.fit()
study.kinases.activity.plot(top=10)
study.kinases.contributions.plot(SITE)
study.kinases.knockouts.plot()
study.kinases.fragile.table(top=10)
study.kinases.load.table(top=10)
study.kinases.edge_load.table()
study.kinases.dominant.table()
study.kinases.windows.table()
study.kinases.effects.table()
study.kinases.components(KINASE).table()
study.kinases.bounds.table()
study.kinases.quality.table()
study.kinases.similarity.table()
study.kinases.curves.plot(SITE)
study.kinases.edges.table()
study.kinases.dag("STAT5A").table()
study.kinases.weights.table()
study.kinases.starts.table()
study.kinases.checks.table()
study.kinases.dropped.table()
study.kinases.check()
study.tfs.fit()
study.tfs.load.plot(top=10)
study.tfs.contributions.table()
study.tfs.knockouts.table()
study.tfs.diagram.plot()
study.tfs.activity.plot(top=10)
study.tfs.dominant.table()
study.tfs.effects.table()
study.tfs.components.table()
study.tfs.bounds.table()
study.tfs.quality.table()
study.tfs.similarity.table()
study.tfs.curves.plot("CISH")
study.tfs.edges.table()
study.tfs.weights.table()
study.tfs.starts.table()
study.tfs.checks.table()
study.tfs.warnings.table()
study.tfs.constraints.plot()
study.tfs.check()

# %% how does it work?
study.model.explain()
if SLOW:  # slow: phoskintime.Model(folder).fit(likelihood=...)
    study.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml", fit_evaluations_per_parameter=500, sensitivity=True, sensitivity_by_observable=True)
study.model.plot()
study.model.equations.save("il2_equations.md")
study.model.parameters.table()
study.model.sensitivity.plot(SITE)
study.model.steady_state.table()
if SLOW:  # slow: one folder per api.presets() family; phoskintime.compare
    rivals = study.rivals("sequential", "saturation")
if SLOW:  # slow: phoskintime.overview({family: model})
    rivals.overview().table()
study.model.check()
study.model.activity.table()
study.model.quality.table()
study.model.starts.table()
study.model.bounds.table()
study.model.coverage.table()
study.model.insights.table()
try:  # needs dense_trajectory_points > 0 in the config
    study.model.dense.table()
except Exception as err:
    print("study.model.dense.table: not available here:", err)
try:  # needs a family with generated forms
    study.model.forms.table()
except Exception as err:
    print("study.model.forms.table: not available here:", err)
study.model.rates.table()
study.model.motifs.table()
print(study.model.accumulators())
study.model.subnetworks("sub/")
try:  # needs study.model.fit(posterior="laplace")
    study.model.posterior.table()
except Exception as err:
    print("study.model.posterior.table: not available here:", err)
if SLOW:  # slow: Model.profiles(): profile likelihoods (api.analyze("profiles"))
    study.model.profiles.table()
if SLOW:  # slow: Model.ensemble(**settings): api.analyze("ensemble")
    study.model.ensemble.table(source="laplace")
if SLOW:  # slow: Model.phase(): the ensemble's phase trajectories
    study.model.phase.table()
if SLOW:  # slow: Model.flux(): the ensemble's flux.csv
    study.model.flux.table()
if SLOW:  # slow: Model.temporal(samples=128, seed=0): api.analyze("temporal")
    study.model.temporal.table()

# %% what if?
lab.knockout(KINASE).plot(SITE)
lab.inhibit(KINASE, 0.8).plot(SITE)
lab.knockdown("STAT5A", 0.5).plot(SITE)
lab.dose_response(KINASE).plot(SITE)
lab.pulse(KINASE, off=30, tau=5).plot(SITE)
lab.cut(KINASE, SITE).plot(SITE)
lab.timecourse().plot(SITE)
if SLOW:  # slow: Model.lab.interventions(): preset d5
    lab.interventions().plot(SITE)
try:  # needs an experiments file (api.write_experiments)
    lab.run("experiments.json").plot(SITE)
except Exception as err:
    print("lab.run: not available here:", err)

# %% what to measure next, and what does the model miss?
lab.next_experiment().table()
if SLOW:  # slow: UDE.from_run(run).fit()
    study.gaps.fit()
study.gaps.plot(top=10)
study.gaps.corrected.table()
study.gaps.improvement.table()
study.gaps.history.plot()
try:  # needs study.gaps.fit(holdout_times=[...])
    study.gaps.heldout.table()
except Exception as err:
    print("study.gaps.heldout.table: not available here:", err)
study.gaps.parity()

# %% show it, share it
study.network.cytoscape("il2.cyjs")
study.kinases.verify()
study.kinases.write_tables("tables/kinopt")
study.kinases.page()
study.kinases.figures()
study.kinases.report_page()
study.tfs.verify()
study.tfs.write_tables("tables/tfopt")
study.tfs.page()
study.tfs.figures()
study.tfs.report_page()
lab.write(lab.knockout(KINASE), "ko.pke.zip")
study.kinases.activity.show()
study.report("il2.html")
study.export("il2/")
study.bundle()
study.model.figures()
study.model.verify()
study.model.sbml("model/")
study.model.sbgn("maps/")
study.model.petab("petab/")
if SLOW:  # slow: Model.webapp(folder): api.export("webapp")
    study.model.webapp("app/")
if SLOW:  # slow: networkmodel.app.server.serve (until Ctrl+C)
    study.explore()
