# Worked example (invented)

Everything in `examples/study_demo/` is invented: the protein, the site, the numbers, the network. It shows the registry's path, from a
curated series to a private registration. To learn modelling with the ecosystem, start with [the guide](guide/index.md).

```bash
python examples/study_demo/example.py                      # 1. pack, emulated fetch, build, `study check`
phoskintime study run FOLDER --output-dir RUN              # 2. the fit: the command step 1 prints
python examples/study_demo/example.py register BUNDLE      # 3. private registration of the run's .pkt.zip
```

It writes under `work/example/` (gitignored), which is its own registry, so nothing reaches the real one.

| file | what it is |
|---|---|
| `series.csv` | the curated series, long format |
| `spec.toml` | the run spec: network, assumed drive, fit settings |
| `mechanism.toml` | the mechanism, format `phoskintime-mechanism/2` |
| `example.py` | the steps, through the same functions the CLI uses |

The network has a second kinase with no data and no drive: `build` prints that phoskintime leaves it out, and the run card lists it.

## What was run (2026-12-23, invented data, phoskintime 0.7.2 and ptmweave 0.3.0 from PyPI)

Build and `study check`; the fit (4 of 4 starts converged); private registration.

## Old builder against study folder (invented data, 2026-12-23)

Same series, drive and seed; the format-1 distributive file on 0.7.1 (`build --legacy`), format 2 on 0.7.2.

| | 0.7.1, `--legacy` | 0.7.2 study |
|---|---|---|
| starting state | `data` | `per_layer` |
| converged starts | 2 of 4 | 4 of 4 |
| objective (not comparable between versions) | 0.0062 | 0.0124 |
| phospho RMSE, 4 points after t = 0 | 0.058 | 0.088 |

The fitted rates differ by up to about tenfold on these few points. The versions differ in starting state and priors, so this does not
say that one is right. `--legacy` goes away with the next release.

## Not run

A fit on a network from real databases beyond a probe with invented values, anything public, and any real study.

## Real runs

One study has been fitted by the owner with phoskintime 0.7.1 and registered privately (`private/models/`, not in git). It is a record of that run, not an example. No model is registered publicly.
