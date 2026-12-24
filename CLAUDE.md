# CLAUDE.md: phoskintime ecosystem

Repos: **phoskintime** (library) and **phoskintime-vis** (viewer) are published and working: read-only for you. **chronosptm** is the only data store. **phoskintime-models** holds only fitted models. There is no phoskintime-data.

## Hard rules
1. Never push, open PRs, tag, deploy, or change phoskintime, phoskintime-vis or chronosptm. Propose changes as text (`docs/GAPS.md`). Repo edits happen after the owner confirms.
2. Never fabricate data, fits or bundles. A model enters `models/` only through `pkt-models register` from a real bundle that passes `api.check_bundle`. Synthetic bundles are refused.
3. Do not run full fits on real data in an automated session; prepare the project and give the exact commands. (phoskintime's own rule.)
4. Measured values live in ChronosPTM; prescribed inputs live in `runs/<id>.toml [prescribed]` and the run card. Never mix them.
5. No silent imputation, unit change or site renaming. All conversions are in `src/pktmodels/fetch.py` and tested.
6. Registered runs are immutable (new run = new id). `pkt-models verify` must pass before you say a state is consistent.
7. Licence first: every study has `licences/<key>.toml`. Papers, supplements, figure images and `private/` never go to git. Publish values only via `pkt-models export-public`; publish a bundle (`register --public`) only if `redistribute_data=true`. Never set `numeric_values_ok` yourself: it is the owner's decision. This is not legal advice.
8. Say what was not run. "Tests pass" is not validation of a model.
9. No PINNs; keep numerical ODE integration through the library.
10. Do not call anything validated because it ran; digitized values carry uncertainty.

## Commands
`pkt-models pack | fetch | build | register [--public] | export-public | index | verify`; `pytest`.
`build` writes a `phoskintime.study` folder (under `work/` or `private/`).
Python 3.14 only (phoskintime==0.8.0 and ptmweave>=0.5.0 from PyPI; import it only through `src/pktmodels/pkt.py`). The optional ETL parity test needs a chronosptm checkout.

## Where things are
`docs/guide/` (the user guide; its examples are run by `tests/test_guide.py`), `examples/guide/`, `docs/FLOW.md` (the flow), `docs/CONTRACTS.md` (agreement rules), `docs/GAPS.md` (chronosptm issues), `.claude/skills/` (procedures).
