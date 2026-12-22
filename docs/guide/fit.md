# Fit

## Settings that matter

They are in `[networkmodel]` of `config.toml`. The study decides the input files, so setting one of those here is an error.

| key | in the example | meaning |
|---|---|---|
| `observation_model` | `log_fc_gaussian` | errors are relative; needed for AIC and for uncertainty |
| `n_starts` | 4 | independent searches from different starting values. Use 20 or more for real work |
| `cores` | 2 | processes used at the same time |
| `seed` | 1 | makes the search repeatable |
| `prior_file` | `priors_likelihood.toml` | what you believe before seeing the data |
| `exports` | `none` | extra files written after each fit; you can write them later |

Every start can end in another place. If only one of twenty reaches the best value, you may not have found the best fit. The run's
`multistart` table lists where each start ended:

```python
from phoskintime.networkmodel.run import api

print(api.read_results("results/inhibits_KINA")["multistart"].to_string(index=False)[:900])
```

A run that ends with "budget exhausted, not converged" is not a result. Give it more iterations.

## Bounds

The template derives bounds from your sampling times: a process much faster than your first interval, or slower than the whole experiment, cannot
be seen. You can narrow one parameter in `mechanism.toml`, with a reason:

```python
import shutil
from pathlib import Path
import tomlkit
from phoskintime import study

folder = Path(shutil.copytree("studies/inhibits_KINA", "scratch/bounds"))
with open(folder / "mechanism.toml", "a") as file:
    file.write('''
[[bounds]]
symbol = "D"
select = { protein = ["P00001"] }
upper = "0.02"
reason = "invented: a pulse-chase says the half-life is above 35 min"
''')
print("bounds:", study.check(folder)["ok"])
```

A start value outside its bounds is moved to the nearest edge, and the run says so. An estimate *on* a bound was chosen by the bound.

## Priors

A prior is a soft bound: it pulls a parameter towards a value the data do not contradict. The shipped file centres each rate in its
allowed range. To use your own, copy it into the study folder and name it with `folder/` in front:

```python
from phoskintime.config_loader import shipped_file

folder = Path(shutil.copytree("studies/inhibits_KINA", "scratch/pooling"))
priors = tomlkit.parse(Path(shipped_file("priors_likelihood.toml")).read_text())
priors["group"]["Dp_i"]["pooling"] = "empirical_bayes"
(folder / "my_priors.toml").write_text(tomlkit.dumps(priors))

config = tomlkit.parse((folder / "config.toml").read_text())
config["networkmodel"].update({"prior_file": "folder/my_priors.toml", "n_starts": 2, "empirical_bayes_max_iter": 15})
(folder / "config.toml").write_text(tomlkit.dumps(config))
print("pooling:", study.check(folder)["ok"])
```

!!! warning
    Give the file a name of your own. With phoskintime 0.7.2, a file called `priors_likelihood.toml` in the study folder is
    ignored without a message, and the shipped one is used ([gap P-23](../GAPS.md)).

**Pooling.** With `pooling = "empirical_bayes"`, similar parameters (here the decay rates of all phosphorylated forms) share one
distribution that is estimated from the data. Sites with poor data then borrow from the others. It needs many members to work: the
example has two, which shows the setting and nothing else. A pooled value is not independent evidence for that site.

## Unmeasured transcription factors

A factor without data is left out by default. `data_drive_fallback = "latent"` instead fits a smooth activity curve for it from its
targets:

```python
import pandas as pd

folder = Path(shutil.copytree("studies/no_effect", "scratch/latent"))
sheets = pd.read_excel(folder / "data.xlsx", sheet_name=None)
for name in ("protein", "mrna"):
    sheets[name] = sheets[name][sheets[name].protein != "P00005"]           # as if TFA had not been measured
with pd.ExcelWriter(folder / "data.xlsx") as out:
    for name, table in sheets.items():
        table.to_excel(out, sheet_name=name, index=False)
study.map_ids(folder, mapping_table="studies/invented_mapping.csv", offline=True)    # real data: study.map_ids(folder)

config = tomlkit.parse((folder / "config.toml").read_text())
config["networkmodel"].update({"data_drive_fallback": "latent", "latent_tf_max_knots": 4})
(folder / "config.toml").write_text(tomlkit.dumps(config))
print("latent:", study.check(folder)["ok"])
```

The curve is labelled "unobserved (latent)" everywhere. It is what the factor *would have to do* to explain its targets. With one
target it only repeats that target's mRNA; it becomes informative with several. Such a fit is larger and slower.

More: [configuration reference](https://bibymaths.github.io/phoskintime/Documentation/configuration.html),
[validate and fit](https://bibymaths.github.io/phoskintime/Learn/validate_and_fit.html).
