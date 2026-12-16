# Changelog
All notable changes are listed here, newest first.

## [Unreleased]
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
