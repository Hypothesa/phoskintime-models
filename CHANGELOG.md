# Changelog
All notable changes are listed here, newest first.

## [Unreleased]

Works with phoskintime 0.7.2 and ptmweave 0.3.0, both from PyPI.

### Changed
- `build` writes one study folder for `phoskintime.study` (config, mechanism, `data.xlsx`, `network/`) from the run spec,
  and checks it. The text edits of the project template are gone.
- `fetch` writes `data.xlsx` (named time columns, `meta`, `conditions`) with canonical ptmweave ids, and `long.csv` for
  ptmcurve. `site_rows.csv` and `--allow-imputed` are gone; imputed points are always left out and counted.
- `register` takes the study folder, checks it against bundle, spec and data, and writes run card version 4.
- Run specs need `[network]`; the specs in `runs/` are records of earlier runs and are not built any more.

### Added
- A guide to the whole ecosystem (`docs/guide/`): from a paper to results with one script or notebook (`examples/guide/`). Its fits,
  notebook and examples are run by the tests.
- `fetch` reads protein and mRNA series and replicates (ChronosPTM API 1.2), and writes `ids_input.csv` and `ids.csv`.
- Bundle schema 1.7; the run card lists latent TFs, declared-drive sites and start values that were moved into their bounds.
- `tools/check_guide_tools.py` in CI: the released KinOpt and TFOpt on the guide's study.
- A note on scaling out with Nextflow (`docs/SCALING.md`); nothing is built.
- Several kinases and conditions in one study.
- Network from `ptmweave build` or a folder; its licences and hashes on the card; `--public` follows its terms.
- `register --allow-unconverged` and `--unfitted`.
- A `no_redistribution` network is stored by reference; public registration needs a bundle without its edges.
- Kinases phoskintime leaves out for lack of data are printed by `build` and listed on the run card.
- `examples/study_demo/` (invented).
- KinOpt and TFOpt results as study inputs (`[tools]`); one fitted on another network needs `--allow-network-mismatch`.
- The run card lists TFs without data and whether R(0) was fitted.
- `fetch` writes one `sd` per series when ChronosPTM serves `sigma` for every value.
- `build --legacy`: the 0.7.1 builder, for one release.
- The printed fit command is `phoskintime study run`, without `GLIBC_TUNABLES` (phoskintime 0.7.2 does not need it).
- `tools/study_smoke.py` in CI: `study init`, `map`, `check`, failing on any warning.

### Fixed
- A second value for one site and time was silently dropped by the old conversion; it is now refused.

## [0.1.0] - 2026-12-19

First release. No model is registered publicly: `models/` holds no run, and the one fitted run (Vujanac et al. 2026,
fitted under an assumed drive) is registered privately and stays out of git. Works with phoskintime 0.7.1, ChronosPTM
API 1.1 and phoskintime-vis 0.4.0 (see the release notes for what was run against each).

### Added
- `pkt-models pack`: a curated long-format CSV becomes a ChronosPTM study pack. One value per time (repeated times are
  refused); writes ChronosPTM's API 1.1 options: `time_unit`, `baseline_time`, `"impute": false`, `redistribute`, and
  `error_type`, `error_mapping`, `n_mapping` from the curated `error`, `error_type` and `n`.
- `pkt-models fetch --api`: needs ChronosPTM API 1.1 (`/health`); finds the study by key (`/api/v1/studies?key=`),
  compares name, disease, condition, licence, DOI, source, baseline time, units, `key`, `time_unit`, `impute`,
  `redistribute` and `conditions` with the pack, reads `/visualize?key=` and refuses records of another study or other
  sites, conditions or times. Converts seconds, minutes, hours and days to minutes; refuses imputed values. Writes
  `errors.csv` and, for a study with conditions, a `Condition` column and `conditions.csv` with PhosKinTime's names.
  `--emulate` runs the documented ETL offline and labels the result as emulated.
- `pkt-models build`: run spec and fetched series become a PhosKinTime project; prescribed inputs (drive, pool) are
  declared in the spec. Run-spec keys `[fit] observation_model`, `initial_condition_policy`, `exports` (default `none`)
  and `[prescribed.drive] grid_min`; a measured drive (`kind = "measured"`, `--drive`) fetched as its own study.
- `pkt-models register`: a bundle that passes `check_bundle` and belongs to the spec and the data is registered with a
  run card (version 3), privately under `private/models/` or, with `--public`, under `models/`. `--public` needs a
  licence record that allows redistribution, an attribution, records read from the API and a bundle without home-folder
  paths, and writes `DATA_LICENSE.md`. Synthetic and emulated bundles are refused for public use.
- `pkt-models export-public`, `index`, `verify` (CI checks every registered run and licence record).
- Licence records (`licences/<key>.toml`), a public-safety check and pre-commit hooks that keep papers, data and
  `private/` out of git.
- The kit works on the registry it is run in: `PKT_MODELS_ROOT`, else the nearest folder with `runs/` and `licences/`
  at or above the working folder, else the clone. So it can be installed from PyPI.
- Release workflow on a `v*` tag: `tools/check_release.py`, tests, build, a smoke test of the installed wheel, the GitHub
  release, and PyPI by trusted publishing. `.zenodo.json` for Zenodo; ORCID in `CITATION.cff`.
- Documentation site: flow, contracts, licensing, open-licence study checklist, model repositories (design), gaps,
  worked example, viewing a run.

### Changed
- phoskintime 0.7.1: every import goes through `pktmodels.pkt` (0.7.1 moved `networkmodel.api` to
  `networkmodel.run.api` without aliases). Fits on 0.7.1 end at other values than on 0.7.0 (new sbmlsim solver).
- `fetch --api` no longer takes `--study-id`.

### Known limits
- `build` refuses a study with conditions: the run spec has no drive per condition yet.
- phoskintime limits worked around and listed in `docs/GAPS.md` (P-1 to P-10). phoskintime 0.7.1 adds config keys for
  the starting fraction (`max_pho_frac`) and for relative paths in a bundle (`portable_paths`); the kit sets neither yet.
