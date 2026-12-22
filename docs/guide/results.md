# Results

Read a run in this order: did it converge, does the curve follow the data, which parameters did the data decide, and only then
what the values are.

```python
from pathlib import Path
import analysis
from phoskintime.networkmodel.run import api

run = Path("results/inhibits_KINA")
tables = api.read_results(run)
print({name: len(table) for name, table in tables.items() if hasattr(table, "columns")})
```

## The curves

`report/fit.png` shows data and model for each site. Look for a miss that repeats: a peak that is always too low, or a late rise the
model does not have. A small average error with such a miss is still a wrong model. The parts it misses can be explored with
[phoskintime-ude](https://github.com/bibymaths/phoskintime-ude), which freezes the fitted parameters.

## The parameters

```python
print(analysis.parameters(run).to_string(index=False))
```

| `status` | what to do with the value |
|---|---|
| `interior` | the search ended inside the bounds. It may still be poorly determined |
| `at_bound` | the bound decided it. Do not report it as an estimate |
| `fixed_no_data_influence` | the data say nothing about it; it was held at its start value |

`not assessed` in the last column means that nobody has checked whether the data determine the value. That is the normal state after a
fit. A profile is the check.

## How well is a parameter determined?

A **profile likelihood** moves one parameter away from its best value and fits all others again. If the fit hardly gets
worse, the data do not determine the parameter.

```bash
phoskintime analyze profiles --runs results/inhibits_KINA --out report/profiles --cores 4
```

This command needs `PHOSKINTIME_NETWORKMODEL_CONFIG` set to the run's own `study/config.toml` ([gap P-21](../GAPS.md)).
`analysis.use` does that:

```python
analysis.use(run)
code = api.analyze("profiles", ["--runs", str(run), "--out", "report/profiles", "--indices", "10", "--cores", "2", "--restarts", "2"])
print("profiles:", code)
```

Profile the parameters your conclusion rests on, not all of them: each one is a series of new fits.

**A posterior approximation** gives bands for predictions. Set it before the fit, in `config.toml`:

```toml
[networkmodel.posterior]
method = "laplace"
laplace_draws = 200
```

Laplace assumes that the uncertainty is shaped like a bell around the best fit. It is wrong near a bound and for a parameter whose
profile is flat. The bands contain neither the uncertainty of the network nor that of the mechanism.

## Which hypothesis?

`analysis.compare` ranks runs by AIC, which charges for every fitted parameter:

```python
print(analysis.compare({n: Path("results") / n for n in ("inhibits_KINA", "no_effect")}).round(1).to_string(index=False))
```

- Compare only runs on the **same data**. The function refuses runs with different numbers of values.
- A difference below about 2 means nothing; above about 10 the worse one has little support **among the models you compared**.
- The best of several wrong models is still wrong.
- Values within one time course are not independent, so differences look larger than they are.

For runs with a single condition, `phoskintime compare` prints the same with AICc and BIC. It cannot read runs with several
conditions yet ([gap P-22](../GAPS.md)).

## The bundle

```python
print(analysis.bundle(run))
```

The one file `<name>.pkt.zip` holds, each part with its hash:

| part | content |
|---|---|
| tables | observations and predictions, parameters, metrics, starts, kinase activities |
| model | the fitted model as SBML |
| `provenance/study/` | the study folder as it was read, with the hash of every file |
| `provenance/` | settings, versions, the log |
| manifest | versions, network label, warnings, parameters that were removed, latent factors |

Two people with the same bundle have the same run. `verify` means that the file is complete and unchanged. It says nothing about whether
the model is right.

More: [read the results](https://bibymaths.github.io/phoskintime/Learn/results.html),
[the bundle](https://bibymaths.github.io/phoskintime/Documentation/bundle.html).
