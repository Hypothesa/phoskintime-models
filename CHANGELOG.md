# Changelog
All notable changes are listed here, newest first.

## [Unreleased]
- Docs: design for publishing a registered model as a repository of its own (`docs/MODEL_REPOS.md`).
- In agreement with ChronosPTM API 1.1 (chronosptm `da033c8`): `fetch --api` checks `/health` for 1.1, compares the study's `key`, `baseline_time`, `time_unit`, `impute`, `redistribute` and `conditions` with the pack, reads `/visualize?key=` and refuses records of another study; converts seconds, minutes, hours and days; writes `errors.csv` and, for a study with conditions, a `Condition` column and `conditions.csv` (PhosKinTime's names). `pack` writes `"impute": false` and maps `error`, `error_type` and `n`. `build` refuses a study with conditions until the run spec has a drive per condition.
- Ported to phoskintime 0.7.1 (pinned to develop commit `cb8e9b9` until the release is on PyPI): every import goes through `pktmodels.pkt`, since 0.7.1 moved `networkmodel.api` to `networkmodel.run.api` without aliases. Fits on 0.7.1 end at other values than on 0.7.0 (new sbmlsim solver); runs registered with 0.7.0 are not refitted.
- `[fit] exports` (default `none`): `build` writes the run option, because 0.7.1 writes every export by default.
- `register --public` needs an attribution, records read from the API and a bundle without home-folder paths, and writes `DATA_LICENSE.md`. Run card version 3.
- A measured drive can be used: `[prescribed.drive] kind = "measured"`, fetched as its own study and passed with `--drive`.
- Docs: design and checklist for taking an open-licence study to public registration; README ecosystem section.
- `fetch --api` uses ChronosPTM's exact lookup `/api/v1/studies?key=` and compares licence, DOI, source, baseline time and units with the pack.
- `fetch --api` finds the study by its key and refuses one that does not match the pack; `--study-id` is removed.
- Public-repository hardening: public-safety check, pre-commit hooks, CodeQL, dependency review, rulesets, community files.
- Documentation site and brand marks.
- `pack` refuses repeated times.
- Private runs are registered under `private/models/`, public ones under `models/`; `verify` covers both.
- Run card (version 2): data source, assumed drive, observation model, starting-fraction policy.
- Run spec: `observation_model`, `initial_condition_policy`, `grid_min`.
- Emulated records are labelled and cannot be registered as public.
- CI installs from `uv.lock`.
- Repository created with community-standards files.
