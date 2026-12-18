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
| errors kept beside the fit inputs (`errors.csv`), not used by the fit | the baseline's own error is not stored (its values are not) |
| a study with conditions is fetched but not built | none: the run spec needs a drive per condition (kit) |

Run by this kit: the fetch against a fake API 1.1 server (`tests/test_fetch_api.py`, `tests/test_chronos_v11.py`), and,
against a chronosptm checkout at `da033c8` with invented data on SQLite, its real `ingest.py`, ETL, `/health`, `/studies`
and `/visualize` (`tests/test_chronos_live.py`, `tests/test_etl_parity.py`; optional, skipped in CI). Not run by this kit:
PostgreSQL, docker, the 1.1 migration, public mode on a real server, the frontend.

## phoskintime 0.7.1

Paths are inside the `phoskintime` package. Checked on the develop commit `cb8e9b9`, then on the v0.7.1 release (tag commit
`d2d8ba4`, bundle schema 1.2); the status lines marked "v0.7.1" are from the release. P-7 and P-8 were seen on 0.7.0 and not re-checked.

| id | finding | effect | what the kit does |
|---|---|---|---|
| P-1 | With `initial_condition_policy = "data"` the phosphorylated fraction at t = 0 is set to 0.3 of the protein (`max_pho_frac` in `networkmodel/model/initial_conditions.py`; no config key). | One site, conserved protein: the model fold change cannot exceed 1 / 0.3, about 3.3, whatever the parameters. The fit still runs and just misfits. | `[fit] initial_condition_policy = "model_defaults"` (starts at 0.01, ceiling about 100). Either start is an assumption. **v0.7.1: `[networkmodel] max_pho_frac` (default 0.3) is now a config key; the manifest records it in `initial_state`.** The kit does not set it yet. |
| P-2 | The kinase drive has no time grid of its own: its knots are the protein time points, and every `ms.csv` column is read on that grid (`networkmodel/fit/posterior_objective.py`, `networkmodel/data/io.py`). | A fast drive sampled only at the measured times is badly interpolated. | `[prescribed.drive] grid_min` adds drive times; data rows stay blank there and `phospho_protein` keeps the measured times. |
| P-3 | **A blank value in the drive row becomes 1** (`KinaseInput` in `networkmodel/model/network.py`; since 0.7.1 it is logged, still not an error). A series that starts at or near 0 is skipped, and a skipped drive is 1 throughout. `validate_inputs` reports `ok = True` in the first case. | A wrong drive with no error. | `build` writes every drive value, and a test checks it. Never edit `ms.csv` by hand. **v0.7.1: a validation rule `kinase_value_missing` (error) is reported in the release notes; not tested here.** |
| P-4 | The drive is a PCHIP curve through its knots, so between knots it can decay faster than the prescribed rate. | Rate limits derived from the exponential hold only approximately. | Scenario tests keep the curve within 0.01 of the exponential. |
| P-5 | `api.run` starts the runner in the folder that holds the package (`cwd = ROOT`). | Relative input paths in `config.toml` are not found. | Build with an absolute `--out`. |
| P-6 | `producer.git_commit` is the HEAD of whatever git repository contains the installed package. Installed in this repo's `.venv`, it is this repo's commit. | The commit in a bundle is not phoskintime's. | Rely on `producer.phoskintime_version` and `code_fingerprint`. **v0.7.1: fixed. An invented-data run with the package installed from the tag gave `git_commit` null and a `code_fingerprint`.** |
| P-7 | The fit engine can fail to import: `cannot allocate memory in static TLS block`. | The fit stops at once. | Set `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=1000000` for fits (README). |
| P-8 | Worker processes re-import the calling script. | A script piped through stdin fails, and `validate_inputs` then returns `ok = False` with a misleading message. | Use a script file with a `__main__` guard. |
| P-9 | A bundle records absolute paths: project, config, run folder, installed package, and on 0.7.1 also the Python executable (`provenance/metadata.json`, `provenance/command.txt`). | Publishing it shows the folder names of the computer, usually with the user name. | `register --public` refuses a bundle that names a home folder; make public runs in a neutral folder, with the environment there too (LICENSING). **v0.7.1: `[networkmodel] portable_paths = true` writes relative paths; it is off by default, and with the default the run above still named the home folder in `provenance/`.** The kit does not set it yet. |
| P-10 | Since 0.7.1 a finished run writes every export by default (`exports = "all"`): the COMBINE archive, which computes a global sensitivity of its own and asks UniProt and EBI OLS over the network, and a web app. The config template has no `exports` line. | A slow run, network requests, and more files that carry the data. | `build` writes `exports = "none"` unless the spec sets `[fit] exports`. **v0.7.1: the template still has no `exports` line.** |

Proposals for phoskintime still open after v0.7.1: a separate drive grid (P-2), runs started in the project folder (P-5),
an `exports` line in the config template (P-10). P-1, P-3, P-6 and P-9 have answers in v0.7.1 (above). The messages to the phoskintime and phoskintime-vis sessions are kept locally,
not in this repository.

## phoskintime-vis 0.4.0

Seen with invented bundles; details in [VIEWING_A_RUN](VIEWING_A_RUN.md).

| id | finding | effect |
|---|---|---|
| V-1 | Prescribed rows (a conserved pool) are counted and drawn as observations: the bundle does not mark them. | The headline R² of a one-site run is inflated. |
| V-2 | Trajectories hold only the observation times, joined by straight lines. | A peak between measured times is not visible. |
| V-3 | An unused mRNA state is drawn. | A flat line that means nothing. |

Proposals: a flag for prescribed rows in the bundle schema (V-1) and a dense model trajectory in the bundle (V-2).

## This kit

- A bundle records its run folder name and the hash of its `ms.csv`, but no study key. `register` therefore compares the run id
  with the bundle, the study key with the fetched folder, and the bundle's `ms.csv` with the one rebuilt from spec and fetched
  folder. It does not compare the fit settings (seed, starts, observation model) with the bundle's config.
- `fetch --records FILE` cannot tell whether the file came from ChronosPTM. The run card then says "records file stated to be
  ChronosPTM output".
