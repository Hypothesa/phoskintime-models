# Predict and plan

## Experiments on the fitted model

```python
from pathlib import Path
import analysis
from phoskintime.networkmodel.run import api

run = Path("results/inhibits_KINA")
model = api.load_model(run)
for preset, options in {"timecourse": {}, "knockout": {"target": "P00002"}, "dose_response": {"target": "P00002"}}.items():
    result = api.simulate(model, preset=preset, times=(0, 20, 80), **options)
    print(preset, len(result.trajectories))
```

A knockout here removes the kinase from the model's equations. Real cells compensate, other kinases take over, and none of that is in
the model unless you put it there. Treat the result as a prediction to test. A run with several conditions is simulated in its
first one.

If the run has a posterior ([Results](results.md#how-well-is-a-parameter-determined)), pass draws to get bands:
`api.simulate(model, preset="knockout", target="P00002", draws=api.load_draws(run, n=50))`.

More: [experiments](https://bibymaths.github.io/phoskintime/Learn/experiments.html).

## A model without data

You can simulate a mechanism before anyone measures anything. You supply the edges and the kinase's activity, and the unknown
rates are drawn from their priors:

```python
import pandas as pd

folder = Path("scratch/no_data")
folder.mkdir(parents=True)
drive = '''
[[inputs]]
id = "kinase_drive"
kind = "expr"
value = "1 + 2 * exp(-0.1 * t)"
grid = [0, 5, 10, 30, 60]
source = "user"
'''
(folder / "mechanism.toml").write_text(Path(api.presets()["distributive"]).read_text() + drive)
edges = pd.DataFrame({"protein": ["GENEA", "GENEA"], "psite": ["Y_10", "S_20"], "kinase": "KINA", "alpha": 1.0})
planned = {"protein": [0, 5, 10, 30, 60], "rna": [0, 5, 10, 30, 60], "phospho": [0, 5, 10, 30, 60]}   # minutes
plan = api.build_model(folder / "mechanism.toml", edges, kinase_source="user", draw_from_prior=True, seed=1,
                       time_points=planned, parameters={"tf_scale": 1.0}, provenance={"tf_scale": "placeholder"},
                       out=folder / "model")         # the rates' priors: phoskintime's priors_lognormal.toml
curves = api.simulate(api.load_model(folder / "model"), preset="timecourse", times=(0, 10, 30)).trajectories
print("without data:", curves.variable.nunique())
```

The prior draw is truncated to rate bounds that come from the observation time grids you plan to measure on:
`time_points=` gives them, in minutes, for each layer. Give the times you would sample at; the bounds change with
them. Without them, and with no config that has grids, the build stops and says which grids it needs.

The curves show what the mechanism *can* do with plausible rates. One draw is one possibility, not a forecast. Repeat it with
several seeds.

## Which experiment tells you most?

A design file lists what you would measure, when, and with what noise. PhosKinTime computes how much such data would say
about the parameters, before you do the experiment. Here: are early times better than late ones for the kinase gain?

```python
from phoskintime.networkmodel.uncertainty import design_file

def plan_score(name, times):
    where = folder / name
    where.mkdir()
    sites = ["obs_phospho_GENEA_Y_10", "obs_phospho_GENEA_S_20"]
    pd.DataFrame([{"observableId": s, "simulationConditionId": "c", "time": float(t), "noiseParameters": "0.1;0.0", "replicates": 3}
                  for s in sites for t in times]).to_csv(where / "measurements.tsv", sep="\t", index=False)
    pd.DataFrame([{"observableId": s, "observableTransformation": "log",
                   "noiseFormula": f"noiseParameter1_{s} + noiseParameter2_{s} * abs({s})"} for s in sites]
                 ).to_csv(where / "observables.tsv", sep="\t", index=False)
    (where / "design.toml").write_text('format = "phoskintime-design/1"\nobservation_model = "log_fc_gaussian"\n'
                                       'measurements = "measurements.tsv"\nobservables = "observables.tsv"\ninterest = ["c_k"]\n')
    return design_file.score(where / "design.toml", plan)

for name, times in {"early": (1, 2, 5, 10), "late": (30, 60, 120, 240)}.items():
    score = plan_score(name, times)
    print(name, "parameters that could be determined:", score["rank"], "of", len(score["parameters"]))
```

If fewer parameters can be determined than the model has, no amount of repeats of the same measurement will fix it: measure something
else, or another condition. The answer holds near the parameter values you assumed, so try several.

## Other tools

`analysis.export` writes SBML and PEtab. SBML opens in COPASI, Tellurium and many others; PEtab carries the whole estimation problem.
A COMBINE archive bundles the model, its diagrams and the simulations. For a run with several conditions, write it from a study of one
condition.

```python
analysis.use(run)
print(sorted(analysis.export(run, Path("report"))))
```

## Look at it

| viewer | for |
|---|---|
| [phoskintime-vis](https://github.com/BioVisForge/phoskintime-vis) | open a `.pkt.zip` in the browser, offline; figures of one run ([how](../VIEWING_A_RUN.md)) |
| `phoskintime app RUN` | try experiments on a fitted run, on your own computer |
| `phoskintime export webapp` | a run as a web page to put on a server |

```bash
phoskintime export webapp --run results/inhibits_KINA --condition ligand --out report/webapp
```

A web page made from a run shows its data. Check the licence before you publish one.
