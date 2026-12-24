# Gaps

Proposals only: this kit never changes the other repositories. Numbers in examples are invented.

## chronosptm

The audited list is `KNOWN_ISSUES.md` in the chronosptm repository (ids C-01 to C-21). API 1.1 (its commit `da033c8`)
answers the kit's requests: a public mode that serves values only where `redistribute` is true (C-21), the baseline time
and time unit stored and returned (C-09, C-11), `"impute": false` (C-10), errors and counts per value, conditions
(C-13 in part), and `study_id`, `study_key` in every record with `/visualize?key=`. Effect on this kit, and what stays open:

| kit rule | ChronosPTM |
|---|---|
| refuse imputed rows; `pack` writes `"impute": false` | C-10 fixed in 1.1; a study stored before 1.1 was imputed (`impute: true`) |
| the pack's `baseline_time` and `time_unit` must equal ChronosPTM's | C-09, C-11 fixed in 1.1 |
| provenance and licence compared with the pack's `metadata.json` before any record is read | C-12: units of the readout, data origin and uncertainty still only in the stored metadata |
| non-PTM series stay out of chronosptm | C-13: conditions added in 1.1; total protein still has no place |
| errors kept beside the data (`errors.csv`), not used by the fit | the baseline's own error is not stored (its values are not) |
| a study with conditions is built; the run spec gives a drive per condition where it differs | none |

Run by this kit: the fetch against a fake API 1.1 server (`tests/test_fetch_api.py`, `tests/test_chronos_v11.py`), and,
against a chronosptm checkout at `da033c8` with invented data on SQLite, its real `ingest.py`, ETL, `/health`, `/studies`
and `/visualize` (`tests/test_chronos_live.py`, `tests/test_etl_parity.py`; optional, skipped in CI). Not run by this kit:
PostgreSQL, docker, the 1.1 migration, public mode on a real server, the frontend.

## phoskintime 0.8.0, KinOpt 0.14.0, TFOpt 0.4.0, phoskintime-ude 0.2.0, ptmcurve 0.6.0, ptmweave 0.5.0

The kit moved to these releases on 2026-12-24. All of them are dependencies now: the `kits` group and the
`[tool.uv] override-dependencies` are gone, and pip installs them together. The kit's workarounds were removed:

| id | fixed in | removed from the kit |
|---|---|---|
| P-21 | phoskintime 0.8.0: `api.run_config_of(run)`, applied by the exports and the app | `pkt.use_run_config` |
| P-24 | phoskintime 0.8.0: `build_model(..., time_points={...})` | `pkt.plan_grids`; the guide's "A model without data" gives `time_points=` |
| P-26 | phoskintime 0.8.0: the default priors file of a prior draw is found | the guide's `priors=shipped_file(...)` |
| P-27 | phoskintime 0.8.0: `Model.sensitivity(site, reduction=None)` matches `<site>__<reduction>` | `pkt.sensitivity_name` |
| W-8 | KinOpt 0.14.0 and TFOpt 0.4.0 declare bounds that admit pandas 3 and pyarrow 26 | the `kits` group and the uv overrides |
| W-9 | TFOpt 0.4.0 hides the main script from its spawn workers itself | `tools.workers_without_the_script` |
| W-11 | TFOpt 0.4.0's `viz` extra declares pydot | the kit depends on pydot itself (the extra caps setuptools below 81); Graphviz's `dot` is still a system package |
| U-1 | phoskintime-ude 0.2.0 | the phoskintime-ude stand-in of `run_my_study.py --real` |

P-16 changed shape: in a by-reference bundle, phoskintime 0.8.0 records left-out edges as `{"n_edges", "regulators"}`
only. `register` counts `n_edges`, and only an edge list blocks publishing. The run card also shows 0.8.0's new
records: a ptmcurve kinase drive (an input, not observed; ids and origin only), the measured site chosen to drive a TF
(#85), assignment delays, and an estimated `n_tf` under the parameters that were not fitted.

Not rechecked on 0.8.0: P-8, P-9/P-13, P-10, P-12, P-15, P-22 and W-10 below.

**P-28 (packaging, not phoskintime's code): the CellML export needs `libxml2.so.2`, which Ubuntu 26.04 no longer
ships.** libcellml's wheel links that soname; a newer distribution has only a higher one. phoskintime's error says so
and names the pixi activation that links it. On GitHub's `ubuntu-latest` (26.04 since December 2026) `study.export`
stops there, so the CI job that runs `examples/my_study.py` on the released tools runs on `ubuntu-24.04`. Proposed for
phoskintime: say in the install docs which systems lack the soname, or make CellML optional in `export_standards`. Every
other export works without it.

## phoskintime 0.7.6

Checked on 2026-12-24 when the kit moved from 0.7.2 to 0.7.6 (PyPI), by running the guide's examples and
`examples/my_study.py` on invented data.

**P-27 (0.7.6, [phoskintime#118](https://github.com/bibymaths/phoskintime/issues/118#issuecomment-8027371015)): `Model.sensitivity(site)` cannot find a site in the run's own per-observable table.**
`sensitivity_indices_by_observable.csv` names its observables `<state>__<reduction>` (`X_P42229_Y_694__mean`,
`sim.sensitivity.scalar_observables`), but `Model.sensitivity(site)` (and `plot_sensitivity`) matches only the id
itself or an id ending in `_<site>`, so every site raises KeyError (found by `examples/my_study.py` on the released
tools, `sensitivity_by_observable = true`). Proposed: also match `<site>__<reduction>` for a reduction of
`REDUCTIONS`. Workaround until then: `pktmodels.pkt.sensitivity_name`, used by `study.model.sensitivity`.

The open 0.7.2 findings below, checked again on 0.7.6 the same day. P-8, P-9/P-13, P-10, P-15, P-16, P-19, P-21, P-22 and P-23 are reported in
[phoskintime#119](https://github.com/bibymaths/phoskintime/issues/119), with two API requests: `Model.fit` taking runner settings as
keywords (this kit's `pkt.runner_args`) and a non-blocking `Model.explore`.

| id | on 0.7.6 | how |
|---|---|---|
| P-8 | still open | `study.check` from a script on stdin: "the network cannot be built: [Errno 104] Connection reset by peer" |
| P-9, P-13 | still open | the guide's bundle with `portable_paths = true`: 8 files name the study's absolute folder (`command.txt`, `config_resolved.yaml`, `console.log`, `metadata.json`, `provenance/study/config.toml`, `study.json`, the study README, `petab/v1/phoskintime_reference.json`) |
| P-10 | still open | a new study's `config.toml` (`study init`) has no `exports` line |
| P-12 | still open | `phoskintime mechanism convert models/stat5_pulse.toml`: the same `synth` / `{A}` error |
| P-15 | still open | `study check` on the guide's study warns `kinopt:` and `tfopt:` (no workbook) |
| P-21 | exports still open | `api.export_sbml` of a finished run, no `PHOSKINTIME_NETWORKMODEL_CONFIG`: "networkmodel config not found: config.toml". phoskintime's CHANGELOG says `analyze` now takes the run's own config (not run here: profiles take minutes per parameter) |
| P-22 | still open | `api.compare_runs` on the guide's two-condition run: "fit.json records no likelihood rows" |
| P-23 | not rechecked | `pktmodels.Study` now resolves a priors file name itself: the study's file, else the shipped one, both refused |
| P-1, P-2, P-16, P-18, P-19, P-20 | not rechecked | |

| id | finding | effect on this kit | proposal |
|---|---|---|---|
| P-24 | ([phoskintime#118](https://github.com/bibymaths/phoskintime/issues/118)) **A model without data cannot draw its rates from the prior.** `api.build_model(..., draw_from_prior=True)` takes the rate bounds from a config's observation grids. With no config selected it uses phoskintime's own `config.toml`, whose grids are empty, and stops: "time grid 'protein' needs at least two distinct points for the design bounds". Its docstring says such a build reads no config.toml. | Until a release fixes it, `pktmodels.pkt.plan_grids(folder, protein=...)` writes phoskintime's own config.toml next to the mechanism with only `[networkmodel.timepoints]` set to the planned grids, and selects it; the guide's "A model without data" uses it. A study folder's config.toml has no grids either (a run takes them from data.xlsx). | Take the grids as an argument of `build_model` (the planned sampling), or refuse with a message that names the missing grids. |
| P-26 | ([phoskintime#118](https://github.com/bibymaths/phoskintime/issues/118)) The default priors file of a prior draw is looked up at `share/phoskintime/configs/priors_lognormal.toml`, the source-tree layout; a wheel installs it at `share/phoskintime/priors_lognormal.toml`, so a draw without `priors=` stops with "Priors file ... not found". | The guide passes `priors=shipped_file("priors_lognormal.toml")`. | Look the default up with `config_loader.shipped_file`. |
| P-25 | ([phoskintime#118](https://github.com/bibymaths/phoskintime/issues/118)) A mechanism file of a family of its own (not one of the four shipped) must give every `[[parameters]]` a start `value`; 0.7.2 took the starts elsewhere. phoskintime's `models/examples/primed_site.toml` has them since 0.7.6. | The guide's `primed_site.toml` takes the start values of that file. | none (a documented change) |

## phoskintime 0.7.2

Checked on 2026-12-23 against the released phoskintime 0.7.2 and ptmweave 0.3.0 from PyPI, on invented data (P-16 and P-19: a
real public network with invented data). "Read" means read in its code or documentation only; everything else was run.

### Open

| id | finding | effect on this kit | proposal |
|---|---|---|---|
| P-1 | With phospho data at t = 0 the starting state gives each site a fixed fraction (`max_pho_frac`). A one-site model then cannot exceed a fold change of about 3.3. | The starting state is an assumption; the run card says so. `[fit] initial_condition_policy` changes it. | none |
| P-2 | `[[inputs]] kinase_drive` is one input for all kinases and conditions (read). | The kit writes drives into the protein sheet, on a time grid (`grid_min`); the PCHIP curve through them (P-4) is within 0.01 of the formula in the tests. | One drive per kinase and condition. |
| P-8 | A script piped to Python through stdin fails: `study check` returns "Connection reset by peer". | The guide says to use a file with `if __name__ == "__main__":`, or a notebook. | Say so in the message. |
| P-9, P-13 | With `portable_paths = true`, two files of a study bundle still name the home folder (seven before): `provenance/study/config.toml` and `study.json`. The study's README names its own absolute path. | `register --public` refuses a bundle that names a home folder: fit a public run from outside one. | Paths relative to the study folder. |
| P-10 | A run writes every export unless told otherwise; the template has no `exports` line. | The kit writes `exports = "none"`. | Put the key in the template. |
| P-12 | `phoskintime mechanism convert` fails on a format-1 file without synthesis (`models/stat5_pulse.toml`): the built-in `synth` reads `{A}`, which the file does not declare. | Specs naming that file cannot be built on 0.7.2. | Add `synth` only when the file has a synthesis reaction. |
| P-15 | `study check` warns on every study without KinOpt and TFOpt inputs, though they are optional, and calls a kinase without data "constant drive" although its edges are dropped. | A CI job that fails on any warning needs invented workbooks (`tools/study_smoke.py`). | No warning when no input is named; say "dropped". |
| P-16 | **Changed, still open.** A network by reference no longer leaves edge tables in the bundle, but `provenance/metadata.json` lists the dropped edges (40 in the probe). | `register --public` refuses such a bundle, naming the file. | Record counts or kinase ids there. |
| P-18 | `noise = "data"` asks for an sd in every protein row, prescribed ones included. | A study with a prescribed drive cannot use it; the kit invents no sd. | No sd needed for rows that are not fitted. |
| P-19 | `--rebuild-network` compares the hash of the whole `manifest.json`, which holds the time of the build. An identical rebuild is refused. | A study by reference cannot be rebuilt from its bundle. | Leave `created` out of the comparison. |
| P-20 | The workbook takes one `sd` per row, not one per time (read). | `fetch` writes one pooled sd per series. | A sheet for errors. |
| P-21 | Exports and `analyze profiles` of a finished run stop with "networkmodel config not found" unless `PHOSKINTIME_NETWORKMODEL_CONFIG` names a config. With the study folder's own `config.toml`, profiles stop with an `IndexError`; the run's `study/config.toml` works. | `use()` in the guide's `analysis.py` sets it. | Read the config from the run folder. |
| P-22 | `compare` and `api.compare_runs` refuse a run with several conditions ("records no likelihood rows"): the counts are only under `per_condition`. | The guide computes the AIC itself; a test compares it with `compare_runs` on a run with one condition. | Sum over the conditions. |
| P-23 | **A priors file in the study folder is not found by its name**, because the run reads a config written elsewhere. If it is called like a shipped file (`priors_likelihood.toml`), the shipped one is used **without a message**. `folder/<name>` works. | A user can believe that their priors were used. The guide warns, and uses `folder/`. | Resolve `prior_file` against the study folder; refuse a name that exists in both. |

### Closed

| id | finding on 0.7.1 | on 0.7.2 |
|---|---|---|
| P-3 | a blank drive value became 1 | refused with `kinase_value_missing` |
| P-4 | the drive is a PCHIP curve | `kind = "expr"` is exact, within the limits of P-2 (read) |
| P-5 | relative paths were not found | found; the kit asks for no absolute path |
| P-6 | the commit of the surrounding repository was recorded | null, with a `code_fingerprint` |
| P-7 | `cannot allocate memory in static TLS block` | not seen: on one machine a 0.7.1 fit failed without `GLIBC_TUNABLES` and a 0.7.2 fit ran. The kit's command no longer sets it |
| P-11 | a study could not take KinOpt or TFOpt results | it can, workbooks or bundles; phoskintime compares the network, so the kit's own comparison is gone |
| P-14 | no `docs/ecosystem/CONTRACTS.md` | there; the kit was checked against it section by section |
| P-17 | study bundles had schema 1.3 | 1.7 |

## KinOpt 0.13.0, TFOpt 0.3.3, phoskintime-ude 0.1.1 with phoskintime 0.7.6

Found on 2026-12-24 by running `examples/my_study.py` on the released tools (`tools/run_my_study.py --real`).

| id | finding | effect |
|---|---|---|
| W-8 | KinOpt 0.13.0 declares pyarrow < 25 ([KinOpt#30](https://github.com/bibymaths/KinOpt/issues/30)), TFOpt 0.3.3 pandas < 3 ([TFOpt#28](https://github.com/bibymaths/TFOpt/issues/28)); phoskintime 0.7.6 needs pyarrow 26 and pandas 3. | The `kits` group with `[tool.uv] override-dependencies` installs all three in one environment (uv only). There, both CLIs pass `tools/check_guide_tools.py`, both classes fit the example in-process, and their own suites at v0.13.0 / v0.3.3 fail no test that does not also fail in their declared environments, except TFOpt's `fill_gaps` path (pandas 3 read-only array; on TFOpt#28) and the dependency-bound tests. |
| W-9 | ([TFOpt#29](https://github.com/bibymaths/TFOpt/issues/29)) TFOpt fits its starts in a `spawn` pool, which runs the main script again in every worker: a plain script (no `if __name__ == "__main__":`) ran again from the top in each one. | `tools.workers_without_the_script()` around the KinOpt and TFOpt fits: the workers start as from a notebook. |
| W-10 | ([TFOpt#29](https://github.com/bibymaths/TFOpt/issues/29), the message) TFOpt puts each TF's protein series on the mRNA times and does not extrapolate ("RNA times outside the MS grid cannot be interpolated"). | TFOpt's rule. The example's invented mRNA times were moved inside its phospho grid (0–1 h). |
| W-11 | ([TFOpt#29](https://github.com/bibymaths/TFOpt/issues/29)) TFOpt's diagram needs pydot and Graphviz's `dot`; TFOpt declares neither. | pydot is in the `kits` group; CI installs Graphviz. |
| U-1 | ([phoskintime-ude#72](https://github.com/bibymaths/phoskintime-ude/issues/72)) phoskintime-ude 0.1.1 cannot compile a run fitted with an estimated-noise likelihood: phoskintime writes `noiseFormula = sigma_<layer>` (`exchange/petab.py` `noise_columns`), a PEtab parameter, and phoskintime-ude assigns the noise formula in the SBML, where `sigma_<layer>` has no symbol (sbmlode: "The identifier 'sigma_protein' has no symbol"). It does build on a `linear_fc_mse` run (numeric noise). | `study.gaps` fails on the example's `log_fc_gaussian` run; `run_my_study.py --real` keeps a stand-in for phoskintime-ude. Proposed: take a noise parameter's value from the PEtab parameters table (the fitted value, as the other parameters). |

## ptmweave 0.3.0, ptmlink 0.2.0, KinOpt 0.12.1, TFOpt 0.3.2, ptmcurve 0.5.0

| id | finding | effect |
|---|---|---|
| W-2 | An OmniPath network is flagged `no_redistribution`, even when no edge comes from the resource that causes it (DIP, 0 edges). | It is stored by reference; publishing waits for P-16. |
| W-3 | A network with upstream regulators holds many kinases without data. | phoskintime drops them; `build` prints them and the run card lists them. |
| W-4 | KinOpt and TFOpt recorded no network. | **Fixed** in both: `network_provenance.edges_sha256`. Their bundles are accepted without an override (`tools/check_guide_tools.py`, in CI; also run with 0.12.0 and 0.3.1). |
| W-5 | KinOpt and TFOpt cannot be installed together: one needs pandas 3, the other pandas below 3. | The guide gives each its own environment. |
| W-7 | TFOpt 0.3.2 fits a TF that has phosphosites only; phoskintime 0.7.2 drops such a TF by default (from the ecosystem log; not run here). | Such a TF has a TFOpt weight and no part in the model. |
| W-6 | ptmcurve is not on PyPI, and `cargo install` builds no program without `--features cli`. | The guide gives the full command. It is not in CI. |

A network with predicted edges (`kinase_library`, through ptmlink) was built from public ids: 43 predicted edges for two sites at
percentile 95 or more. It was not fitted.

## This kit

- A bundle records the hashes of its study folder but no study key. `register` compares the run id with the bundle, the study
  key with the fetched folder, the bundle's hashes with the study folder, and the folder's data and settings with what the run
  spec and the fetched folder give. It does not rebuild the network from the spec's sources.
- `fetch --records FILE` cannot tell whether the file came from ChronosPTM. The run card then says "records file stated to be
  ChronosPTM output".
- The run specs in `runs/` were written for 0.7.1: they have no `[network]` and name a format-1 mechanism. `build` refuses
  them. Their registered runs are unchanged. A new run of such a study needs a new spec and a format-2 mechanism written by
  the owner (P-12).
