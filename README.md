<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bibymaths/phoskintime-models/main/docs/assets/brand/wordmark-dark.svg">
    <img alt="PhosKinTime Models" src="https://raw.githubusercontent.com/bibymaths/phoskintime-models/main/docs/assets/brand/wordmark-light.svg" width="620">
  </picture>
</p>

[![ci](https://github.com/bibymaths/phoskintime-models/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/bibymaths/phoskintime-models/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25401334.svg)](https://doi.org/10.5281/zenodo.25401334)
[![licence: BSD-3-Clause](https://img.shields.io/badge/licence-BSD--3--Clause-1f2a44)](https://github.com/bibymaths/phoskintime-models/blob/main/LICENSE)

<!-- --8<-- [start:body] -->
Fitted [PhosKinTime](https://github.com/bibymaths/phoskintime) models, and nothing else. Each model is a run bundle
(`.pkt.zip`) with a run card that ties it to the data it was fitted to, the run spec, the mechanism file and the licence.

**Status: functional, and tried on one real study.**

- *Tested automatically, with invented data:* packing, the emulated ChronosPTM processing, building a study folder, the checks that
  refuse bad input, registration with stand-in bundles, and fetching from a fake local server.
- *Tried by hand, with invented data:* opening a bundle in the viewer and the app.
- *Run once by the owner on a real study,* with release 0.1.0 and phoskintime 0.7.1: fetching from a running ChronosPTM, fitting, and private
  registration.
- *Tested automatically with phoskintime 0.7.2 and invented data:* the [guide](https://bibymaths.github.io/phoskintime-models/guide/), with its
  fits, its notebook and every Python example on its pages.
- **No model is published here yet**, and nothing has been registered publicly. Passing tests and a finished run say nothing about
  whether a model is right.

**Data statement.** This repository redistributes no study data; curated data stay under their publishers' licences. A bundle
contains its input series, so one is published only where `licences/<study>.toml` allows it. See
[licensing](https://github.com/bibymaths/phoskintime-models/blob/main/docs/LICENSING.md) (not legal advice).

## Start here

The [guide](https://bibymaths.github.io/phoskintime-models/guide/) goes from a published time course and a question to a fitted model, with one
script or one notebook:

```bash
uv sync --locked --extra dev
uv run python examples/guide/make_study.py work/guide     # an invented project
uv run python work/guide/analysis.py                      # check, fit, compare, export: about a minute
```

## Ecosystem

These repositories take a published time course to a fitted model that can be opened and checked:

| repository | role |
|---|---|
| [chronosptm](https://github.com/bibymaths/chronosptm) | data service: stores curated PTM time series with their source and licence, and serves them over an API |
| [phoskintime](https://github.com/bibymaths/phoskintime) | modelling library: builds a model, fits it and writes a run bundle |
| [ptmweave](https://github.com/bibymaths/ptmweave) | builds PTM and regulatory networks for the measured sites, with the licence of every edge |
| [ptmlink](https://github.com/bibymaths/ptmlink) | predicts which kinases fit a site's sequence; ptmweave adds its edges to a network |
| [ptmcurve](https://github.com/bibymaths/ptmcurve) | fits curves with uncertainty to sparse PTM time series (a command-line program, not on PyPI) |
| [kinopt](https://github.com/bibymaths/kinopt), [tfopt](https://github.com/bibymaths/tfopt) | estimate how much each kinase or transcription factor contributes to a target |
| [phoskintime-ude](https://github.com/bibymaths/phoskintime-ude) ([doi](https://doi.org/10.5281/zenodo.25448816)) | finds what a fitted model misses, with its parameters frozen |
| [phoskintime-models](https://github.com/bibymaths/phoskintime-models) | the `pkt-models` kit that connects the others, and the register of fitted models |
| [phoskintime-vis](https://github.com/BioVisForge/phoskintime-vis) | offline viewer for run bundles |

The order of work: curated series → study pack → chronosptm → fetch → study folder (data, mechanism, network) → phoskintime fit → run bundle → registration and viewer.
Study data stay under their publishers' licences; the code licence of a repository does not cover them.

From Python, one class over a study folder connects all the tools ([Use it from Python](docs/python.md)):

```python
from pktmodels import Study
study = Study("studies/il2", title="IL-2 signalling")
study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")
study.kinases.fit(); study.kinases.activity.plot(top=10)
```

With `Study(..., show=True)` every table prints as a rich table and every figure opens beside the code (VS Code's image
tab, PyCharm's Plots pane, a live results page, or inline in a notebook); `CI` turns it off. Everything a Study saves
goes to `.run/pktmodels/<run id>/` beside the script, which git ignores by itself; figures at 1200 dpi.
`pkt-models page` serves a finished run's results page again, to save from it.

## Layout

| path | content |
|---|---|
| `models/<study>/<run>/` | public registered runs: bundle, `RUN_CARD.json`, `DATA_LICENSE.md`, run spec, mechanism (immutable) |
| `private/` | never in git: see below |
| `runs/` | run specs (`<id>.toml`) |
| `licences/` | per-study licence records |
| `src/pktmodels/` | `pkt-models` CLI: pack, fetch, build, register, export-public, verify; `pktmodels.Study` (`facade.py`) |
| `docs/` | flow, contracts, licensing, gaps, worked example, viewing a run |
| `tools/` | brand generator, public-safety check |
| `CLAUDE.md`, `.claude/` | rules and skills for working with Claude Code |

## Use

From a clone (the registry is the clone itself):

```bash
uv sync --locked --extra dev      # Python 3.14, versions from uv.lock
uv run pytest -q
uv run pkt-models verify
```

The tools are dependencies of the kit: phoskintime 0.8.0, ptmweave, ptmcurve, phoskintime-ude, KinOpt, TFOpt and pydot
install together, with pip or uv. TFOpt's diagram (`study.tfs.diagram`) also needs Graphviz's `dot`.

Installed from PyPI (from release 0.1.0), the kit works on the registry it is run in: the nearest folder at or above the
working folder that has `runs/` and `licences/`, or the folder named by `PKT_MODELS_ROOT`:

```bash
pip install phoskintime-models    # Python 3.14
cd my-registry && pkt-models verify
```

To register models of your own, read [the flow](https://github.com/bibymaths/phoskintime-models/blob/main/docs/FLOW.md). Fits are run by the owner, not by the
tooling here.

## What stays in `private/`

`private/` and `work/` are gitignored. Papers, digitized values and anything built from them stay there:

| path | content |
|---|---|
| `private/*.csv`, `private/*.pdf` | digitized series, papers and supplements |
| `private/packs/<study>/` | ChronosPTM study packs |
| `private/fetched*/` | fetched records and `data_ref.json` |
| `private/scenarios/` | altered copies for sensitivity runs: **not measurements**, never for ChronosPTM |
| `private/models/` | private registered runs and their `index.json` |
| `private/run_notes/`, `private/scripts/` | notes, fit scripts |
| `work/<project>/` | built projects and runs |

## Emulated and real records

`pkt-models fetch --emulate` imitates ChronosPTM's processing on a pack; `fetch --api URL` reads what ChronosPTM serves
for the pack's study key and refuses a study that does not match the pack. `data_ref.json` and the run card say which one was used, and `register --public` refuses emulated records.

## Contributing, security, citation

Read [CONTRIBUTING](https://github.com/bibymaths/phoskintime-models/blob/main/CONTRIBUTING.md) before opening a pull request: no real
or paper-derived data, ever. Report vulnerabilities privately as described in
[SECURITY](https://github.com/bibymaths/phoskintime-models/blob/main/SECURITY.md). To cite the software, use
[CITATION.cff](https://github.com/bibymaths/phoskintime-models/blob/main/CITATION.cff) or the Zenodo DOI
[10.5281/zenodo.25401334](https://doi.org/10.5281/zenodo.25401334) (all versions; version 0.1.0 is
[10.5281/zenodo.25401335](https://doi.org/10.5281/zenodo.25401335)).
<!-- --8<-- [end:body] -->
