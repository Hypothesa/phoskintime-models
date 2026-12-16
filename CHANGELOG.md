# Changelog
All notable changes are listed here, newest first.

## [Unreleased]
- Private runs are registered under `private/models/`, public ones under `models/`; `verify` covers both.
- Run card (version 2): data source, assumed drive, observation model, starting-fraction policy.
- Run spec: `observation_model`, `initial_condition_policy`, `grid_min`.
- Emulated records are labelled and cannot be registered as public.
- CI installs from `uv.lock`.
- Repository created with community-standards files.
