"""From raw files to a tested model, one plain line per step (docs/python.md).

Run it in a folder that has `raw/` (examples/raw holds invented files). CI runs it top to bottom twice
(tools/run_my_study.py): on stand-ins of the tools' Python classes, whose numbers are not fits, and on the released
tools, fitting the invented data (a stand-in only for ptmweave's build, which downloads its sources).
"""
from pktmodels import Study

SITE, KINASE = "STAT5A Y694", "JAK1"
study = Study("studies/il2", title="IL-2 signalling", show=True)  # show every result where this runs

# %% data
study.data.add("phospho", "raw/sites.txt", design="raw/design.tsv",
               baseline=0)  # intensities: against t = 0; data that start later: baseline="first"
study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")
study.data.add("mrna", "raw/rna.csv", unit="h", values="linear_fc")
study.data.add("conditions", "raw/conditions.csv")
study.data.plot()

# %% what moves?
study.curves.fit()
study.curves.plot(SITE)
study.curves.velocity.plot(SITE)
study.curves.changing(q=0.05).table(top=20)

# %% who could cause it?
study.network.build(predicted=True)
study.network.summary()
study.network.regulators(SITE).table()
study.network.around(KINASE).plot()

# %% who does cause it?
study.kinases.fit()
study.kinases.activity.plot(top=10)
study.kinases.contributions.plot(SITE)
study.kinases.knockouts.plot()
study.kinases.fragile.table(top=10)
study.tfs.fit()
study.tfs.load.plot(top=10)
study.tfs.diagram.plot()

# %% how does it work?
study.model.explain()
study.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml",
                fit_evaluations_per_parameter=500,  # runner options; the rivals reuse these settings
                sensitivity=True, sensitivity_by_observable=True)
study.model.plot()
study.model.equations.save("il2_equations.md")
study.model.parameters.table()
study.model.sensitivity.plot(SITE)
study.model.steady_state.table()

# %% is there a better mechanism?
rivals = study.rivals("sequential", "combinatorial", "saturation")
rivals.fit()
rivals.table()
rivals.plot(SITE)

# %% what if?
lab = study.model.lab
lab.knockout(KINASE).plot(SITE)
lab.inhibit(KINASE, 0.8).plot(SITE)
lab.dose_response(KINASE).plot(SITE)
lab.pulse(KINASE, off=30, tau=5).plot(SITE)
lab.cut(KINASE, SITE).plot(SITE)

# %% what to measure next, and what does the model miss?
lab.next_experiment().table()
study.gaps.fit()
study.gaps.plot(top=10)

# %% show it, share it
study.report("il2.html")
study.export("il2/")
study.bundle()
study.explore()
