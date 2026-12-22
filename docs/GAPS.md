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
