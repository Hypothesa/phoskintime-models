# Flow

How a study becomes a registered model. To learn the modelling itself, start with [the guide](guide/index.md).

**1. Curate** (the paper is the source). Keep the paper and supplement outside git (record DOI + sha256), read values from tables, or digitize figures, writing the long-format CSV (`tests/fixtures/synthetic_series.csv` shows the columns). Record for every value: figure/panel/series, units, error type, and whether the value is `exact`, `table` or `digitized` (with its uncertainty).

**2. Pack** (`pkt-models pack`). One measured series -> one ChronosPTM study folder: `data.csv` (UniProt, Gene, PTM + one column per time) and `metadata.json`: what ingest.py reads, including the API 1.1 options `time_unit`, `baseline_time`, `"impute": false`, `redistribute`, and `error_type`, `error_mapping`, `n_mapping` when the curated CSV has `error`, `error_type` and `n`; the rest (doi, units, data origin, source figure) is stored as provenance. One value per time: repeated times (replicates) are refused, so average or choose them in the curated CSV and record how. Only measured values go in. Prescribed model inputs (a drive, a conserved pool) never do.

**3. Ingest into ChronosPTM** (owner action; the kit never touches the DB). Copy the pack to the chronosptm assets folder (DVC-tracked per its `docs/curating_studies.md`), run its ingest. Its KNOWN_ISSUES marks the problems that stopped `ingest.py` as fixed (see GAPS). `ingest.py` takes **every** new folder under its assets, so never put a scenario pack there. Only the pack's `data.csv` and `metadata.json` go in; the paper never does.

**4. Fetch** (`pkt-models fetch`). Read records back from `/api/v1/records?key=` (ChronosPTM API 1.2 or later), `/api/v1/visualize?key=` (1.1), or a saved JSON of them, and write them as the data of a study folder, under `docs/CONTRACTS.md`:

- `data.xlsx`: one sheet per measured layer (`phospho`, `protein`, `mrna`), one row per entity, condition and replicate, with `protein`, `gene`, `residue`, `position`, `ptm` beside it and one column per time **named by its value**; sheet `meta` declaring `time_unit` and `value_type` (`log2_fc`, as served); sheet `conditions` when the study names them.
- `ids_input.csv`, `ids.csv`: the canonical ids, as `phoskintime study map` writes them.
- `long.csv`: the same observations as ptmcurve's long table, for a study that uses ptmcurve bundles as its data.
- `errors.csv`, `data_ref.json` (hash of the records, their source, what was left out).

Ids come from `ptmweave map` (`--mapping TABLE` with `uniprot`, `gene` for an offline run). Rows that do not map stay in `data.xlsx`, are counted by ptmweave's status and are not fitted (numbered isoforms, `-1` included, are among them); imputed points are left out and counted; the baseline observation (log2 fold change 0) is added. `--emulate` writes `"source": "emulated-chronosptm-etl"`, never `"chronosptm"`.

Real records: `pkt-models fetch --pack PACK --api URL --out DIR`. The study is found by the pack's study key through `/api/v1/studies?key=`; the fetch is refused, and nothing written, unless `/health` reports API 1.1 (or a later 1.x), exactly one study comes back and its fields equal the pack's, every record names that study, and the records have the pack's proteins, sites, conditions and times. Values are not compared, so compare the fetched series with the pack's emulated one before building.

**5. Build** (`pkt-models build runs/<id>.toml FETCHED --out work/<id>`). Writes one study folder for `phoskintime.study`: `config.toml`, `mechanism.toml`, `data.xlsx`, `network/` (ptmweave-network/1), then runs `study check`. Every setting is written from the run spec; no text is patched. The folder lives under `work/` or `private/`, never in the tracked registry. Needs phoskintime 0.7.2.

| run spec | content |
|---|---|
| `[run]` | `id`, `study_key`, `kinase` (the default drive node) |
| `[model] mechanism` | a mechanism file, format `phoskintime-mechanism/2` |
| `[network]` | exactly one of `path = "..."`, `sources = [...]` + `min_evidence` (+ `expand`) for `ptmweave build` (fetch them first with `ptmweave fetch`; `kinase_library` needs `ptmweave[kinase]`), a path network stored by reference also needs `build = "ptmweave build ... -o network"`; `storage = "reference"` asks for it), or `none = true` (the mechanism states the basal terms; the run card says "no network") |
| `[prescribed]` | `protein_pool = "conserved"` |
| `[prescribed.drive]` | one table, or `[[prescribed.drive]]` with `node` and `condition` for several kinases and conditions. `kind = "exp_decay"` (`k_per_min`, `grid_min`, `note`) or `"measured"` (`study_key`, `ptm_id`) |
| `[fit]` | `seed`, `n_starts`, `observation_model`, `initial_condition_policy` (default: the study template's, `per_layer`; GAPS P-1), `exports` (default `none`) |
| `[config.<table>]` | any other PhosKinTime config key, written as TOML |

`[tools]` (optional) names KinOpt and TFOpt results, from the repository root: `kinopt`, `tfopt`, `kinopt_run_dir`. They are copied into the study folder. phoskintime refuses a result fitted on another network unless `--allow-network-mismatch` is given to `build` and `register`; the card then says so. Noise from the data is opt-in (`[config.networkmodel] noise = "data"`): `fetch` writes one `sd` per series from ChronosPTM's `sigma`, but a study with prescribed rows cannot use it yet (GAPS P-18). `build --legacy` writes the old 0.7.1 project for one more release (one site, one drive, a format-1 mechanism; needs phoskintime 0.7.1; `register` does not take it).

A drive that was **measured** is data: it comes from ChronosPTM as a study of its own, with its own key, pack and licence record, and is passed with `--drive DRIVE_FETCHED` to `build` and `register`. It is used at its own values; a data time without a drive value is refused, nothing is interpolated. That the site is proportional to the kinase activity stays an assumption.

**6. Fit.** The owner's step. `build` prints the command (`phoskintime.study.run(folder, runs/<id>)`); the run folder is named after the run id. A real study is not fitted in an automated session.

**7. Register** (`pkt-models register runs/<id>.toml BUNDLE FETCHED STUDY_DIR`; private by default). Refused unless `check_bundle` passes, the bundle schema is a known one (1.2 to 1.7), and bundle, spec, study folder and fetched folder belong together. Synthetic bundles are refused. A run that stopped with "budget exhausted, not converged" needs `--allow-unconverged`, and its card says so first. A run with nothing fitted needs `--unfitted`; it is kept under `private/unfitted/` (or `unfitted/`) and never listed as a model. `--public` also refuses emulated records, records from a file, a missing attribution, a `no_redistribution` network unless it is stored by reference and the bundle holds none of its edges (GAPS P-16), a `non_commercial` network the licence record does not accept, and a bundle that names a home folder, and writes `DATA_LICENSE.md`. The card holds the hashes, the data source, the network's licences and sha256, the assumed drive and starting state, the parameters that were not fitted, TFs without data, latent TFs ("unobserved (latent)"), sites with a declared drive, start values that were moved into their bounds, and left-out edges. Registered runs are immutable. `pkt-models verify` re-checks them.

**8. View.** Open the `.pkt.zip` in phoskintime-vis, which re-checks every file's hash and the table schemas first. `api.check_bundle` is not a substitute for opening it. 

Why no phoskintime-data: ChronosPTM stores the series with study/gene/site/time and serves them over an API, and the pack + `data_ref.json` hash make a fit reproducible from it. Since API 1.1 it also stores the baseline time, the time unit, errors and conditions; the pack metadata still carries the units of the readout, and the kit compares both.
