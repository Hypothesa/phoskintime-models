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

- *Tested automatically, with invented data:* packing, the emulated ChronosPTM processing, building a project, the checks that
  refuse bad input, registration with stand-in bundles, and fetching from a fake local server.
- *Tried by hand, with invented data:* opening a bundle in the viewer and the app.
- *Run once by the owner on a real study:* fetching from a running ChronosPTM, fitting, and private registration.
- **No model is published here yet**, and nothing has been registered publicly. Passing tests and a finished run say nothing about
  whether a model is right.

**Data statement.** This repository redistributes no study data; curated data stay under their publishers' licences. A bundle
contains its input series, so one is published only where `licences/<study>.toml` allows it. See
[licensing](https://github.com/bibymaths/phoskintime-models/blob/main/docs/LICENSING.md) (not legal advice).

## Ecosystem

These repositories take a published time course to a fitted model that can be opened and checked:

| repository | role |
|---|---|
| [chronosptm](https://github.com/bibymaths/chronosptm) | data service: stores curated PTM time series with their source and licence, and serves them over an API |
| [phoskintime](https://github.com/bibymaths/phoskintime) | modelling library: builds a model, fits it and writes a run bundle |
| [phoskintime-ude](https://github.com/bibymaths/phoskintime-ude) ([doi](https://doi.org/10.5281/zenodo.25448816)) | finds what a fitted model misses, with its parameters frozen |
| [phoskintime-models](https://github.com/bibymaths/phoskintime-models) | the `pkt-models` kit that connects the others, and the register of fitted models |
| [phoskintime-vis](https://github.com/BioVisForge/phoskintime-vis) | offline viewer for run bundles |

The order of work: curated series → study pack → chronosptm → fetch → phoskintime fit → run bundle → registration and viewer.
Study data stay under their publishers' licences; the code licence of a repository does not cover them.

## Layout

| path | content |
|---|---|
| `models/<study>/<run>/` | public registered runs: bundle, `RUN_CARD.json`, `DATA_LICENSE.md`, run spec, mechanism (immutable) |
| `private/` | never in git: see below |
| `runs/` | run specs (`<id>.toml`) |
| `licences/` | per-study licence records |
| `src/pktmodels/` | `pkt-models` CLI: pack, fetch, build, register, export-public, verify |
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

Installed from PyPI (from release 0.1.0), the kit works on the registry it is run in: the nearest folder at or above the
working folder that has `runs/` and `licences/`, or the folder named by `PKT_MODELS_ROOT`:

```bash
pip install phoskintime-models    # Python 3.14
cd my-registry && pkt-models verify
```

If a fit stops with `cannot allocate memory in static TLS block`, start it with this setting (glibc, Linux):

```bash
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=1000000 uv run python my_fit_script.py
```

Start with [the flow](https://github.com/bibymaths/phoskintime-models/blob/main/docs/FLOW.md). Fits are run by the owner, not by the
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
