# Changelog
All notable changes are listed here, newest first.

## [0.2.0] - 2026-12-24

Works with phoskintime 0.8.0, ptmweave 0.5.0, ptmcurve 0.6.0, phoskintime-ude 0.2.0, KinOpt 0.14.0 and TFOpt 0.4.0, all
from PyPI and all dependencies.

### Added
- `Study(..., show=True)`: every table and figure is shown where the code runs: rich tables in the terminal, VS Code's
  image tab, PyCharm's Plots pane (no pyplot), a live results page with save buttons, inline in a notebook (once).
  Targets by name, `PKTMODELS_SHOW`; `CI` turns it off. `.show()` on any result. Views draw themselves as a notebook
  cell's last line. `pkt-models page` serves a finished run's page again.
- `examples/my_study.py` has `# %%` cells and `show=True`.
- A session cache: a step's tables and figures are computed once until a step finishes or the data change.
- Docs, "A full run" (`docs/run/`): `examples/my_study.py` line by line on the current releases: what each line
  printed, returned and wrote; every figure and table each tool wrote; the report; the app; every file. Built by
  `tools/build_run_page.py`; `tests/test_run_page.py` fails when the installed versions are not the page's.
- The run card shows phoskintime 0.8.0's new records: a ptmcurve kinase drive (`labels.kinase_drive_input`, an input,
  not observed; ids and origin only), the measured site chosen to drive a TF (`labels.tf_drive_sites`), assignment
  delays (`mechanism.delays`), and an estimated `n_tf` under the parameters that were not fitted.

### Changed
- Everything a Study saves goes to `.run/pktmodels/<run id>/` beside the script (ignored by git by itself; `latest`
  points at the newest); a relative path of `.save`, `report`, `export` and `bundle` is in it, an absolute one is kept.
- Figures are saved at 1200 dpi (`dpi=` changes it); `Study.export` writes PDF (`figures="png"` or `"svg"`); the report
  embeds 300 dpi. `rich` is a dependency.
- Every tool is a dependency: ptmweave, ptmcurve, phoskintime-ude, KinOpt and TFOpt, and pydot for TFOpt's diagram
  (Graphviz's `dot` is a system package; not `tfopt[viz]`, which caps setuptools below 81). pip installs them together;
  no uv override is needed.
- phoskintime 0.8.0 (0.1.0 had 0.7.1), pinned exactly. Since 0.7.6 a mechanism of a family of its own needs a start value
  per parameter: the guide's `primed_site.toml` takes those of phoskintime's own example (GAPS P-25). The guide's
  model without data gives its planned grids as `build_model(..., time_points=)` and no priors file (P-24, P-26).
- `register` reads phoskintime 0.8.0's counts-only records of left-out edges in a by-reference bundle
  (`{n_edges, regulators}`, P-16): the card counts `n_edges`, and only a list of edges blocks publishing.
- `study.data.plot()`: measured values in teal, missing in light grey, a legend, one cell per value, replicates named.
- `build` writes one study folder for `phoskintime.study` (config, mechanism, `data.xlsx`, `network/`) from the run spec,
  and checks it. The text edits of the project template are gone.
- `fetch` writes `data.xlsx` (named time columns, `meta`, `conditions`) with canonical ptmweave ids, and `long.csv` for
  ptmcurve. `site_rows.csv` and `--allow-imputed` are gone; imputed points are always left out and counted.
- `register` takes the study folder, checks it against bundle, spec and data, and writes run card version 4.
- Run specs need `[network]`; the specs in `runs/` are records of earlier runs and are not built any more.
- CI runs its jobs side by side: the suite on every runner core (pytest-xdist, also in the release check), the quick
  checks, and the example on the released tools only when what it runs changed (and on main, weekly and by hand). That
  run writes each line's seconds and result to the job summary and keeps what the tools wrote as an artifact for 7 days
  (`tools/run_my_study.py --summary`). It runs on Ubuntu 24.04 for the CellML export (GAPS P-28).

### Added
- `pktmodels.Study(folder, title=None)`: one class over a study folder, from raw files to a tested model
  (`docs/python.md`, `examples/my_study.py`). It calls the tools' own functions (ptmcurve, ptmweave, KinOpt, TFOpt,
  PhosKinTime, phoskintime-ude) and adds no science. Every result is a `View` with `.table()`, `.plot()`, `.save()`,
  `.summary()`; names such as "STAT5A Y694" are resolved through the study's `ids.csv`; a finished step is skipped
  when the sha256 of what it read and its settings are unchanged. `tools/run_my_study.py --real` (in CI) runs the example
  top to bottom on the released tools: ptmcurve smooths, KinOpt, TFOpt and PhosKinTime fit the invented data and
  phoskintime-ude trains on it. It keeps a stand-in for ptmweave's `build`, which downloads its sources, and it does
  not serve `study.explore()` (it serves until Ctrl+C). The tests and
  `run_my_study.py` without `--real` use stand-ins (`tests/standins.py`). The CLI is unchanged.
- `study.model.fit(priors="priors_likelihood.toml")`: a file name is the study folder's file, else the one PhosKinTime
  ships; one that is both is refused (GAPS P-23). Other keywords are runner options, checked against the runner's own
  parser (`pkt.runner_args`: `fit_evaluations_per_parameter=500`, `sensitivity=True`); the rivals reuse the study
  model's settings, so that only the reactions differ.
- `study.data.add("conditions", file)`: the study's conditions sheet, columns checked against `study init`'s.
  `data.add` of an instrument file keeps it (`sources/<layer>.instrument.*`), and `study.curves` reads it with its
  design, as ptmcurve's `entities` and `smooth` need.
- The example's raw files: `sites.txt` has MaxQuant's columns (values unchanged), `protein.csv` a 5 min point (the
  kinase's drive is needed at every phospho time), `rna.csv` times inside the phospho grid (0–1 h; TFOpt does not
  extrapolate, GAPS W-10), `conditions.csv` the IL2 condition (all invented).
- One list of every name a study offers (`src/pktmodels/registry.py`): the parts' attributes beyond round 1
  (`study.kinases.load`, `study.tfs.dominant`, `study.network.unmapped`, `study.curves.samples`, `study.gaps.corrected`,
  `study.model.ensemble`, `study.model.lab.timecourse`, `rivals.overview()`, ...), `study.help()` and
  `study.<part>.help()` (grouped by question, slow lines marked) and `examples/gallery.py` (written by
  `tools/build_gallery.py`, checked and run in CI) all come from it. A name means the same thing in every part.
- `study.data.add(..., baseline=0 | "first")`: the baseline is the user's choice of PhosKinTime's two forms; the meta
  row is read by `phoskintime.study.convert.resolve` before anything is written, so intensities without a baseline are
  refused with PhosKinTime's own message.
- A guide to the whole ecosystem (`docs/guide/`): from a paper to results with one script or notebook (`examples/guide/`). Its fits,
  notebook and examples are run by the tests.
- `fetch` reads protein and mRNA series and replicates (ChronosPTM API 1.2), and writes `ids_input.csv` and `ids.csv`.
- Bundle schema 1.7; the run card lists latent TFs, declared-drive sites and start values that were moved into their bounds.
- `tools/check_guide_tools.py` in CI: the released KinOpt (0.14.0) and TFOpt (0.4.0) on the guide's study.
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
