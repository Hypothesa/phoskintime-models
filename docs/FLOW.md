# Flow

**1. Curate** (the paper is the source). Keep the paper and supplement outside git (record DOI + sha256), read values from tables, or digitize figures, writing the long-format CSV (`tests/fixtures/synthetic_series.csv` shows the columns). Record for every value: figure/panel/series, units, error type, and whether the value is `exact`, `table` or `digitized` (with its uncertainty).

**2. Pack** (`pkt-models pack`). One measured series -> one ChronosPTM study folder: `data.csv` (UniProt, Gene, PTM + one column per time) and `metadata.json`: what ingest.py reads, including the API 1.1 options `time_unit`, `baseline_time`, `"impute": false`, `redistribute`, and `error_type`, `error_mapping`, `n_mapping` when the curated CSV has `error`, `error_type` and `n`; the rest (doi, units, data origin, source figure) is stored as provenance. One value per time: repeated times (replicates) are refused, so average or choose them in the curated CSV and record how. Only measured values go in. Prescribed model inputs (a drive, a conserved pool) never do.

**3. Ingest into ChronosPTM** (owner action; the kit never touches the DB). Copy the pack to the chronosptm assets folder (DVC-tracked per its `docs/curating_studies.md`), run its ingest. Its KNOWN_ISSUES marks the problems that stopped `ingest.py` as fixed (see GAPS). `ingest.py` takes **every** new folder under its assets, so never put a scenario pack there. Only the pack's `data.csv` and `metadata.json` go in; the paper never does.

**4. Fetch** (`pkt-models fetch`). Read records back from `/api/v1/visualize?key=` (or a saved JSON of them) and convert to PhosKinTime's `ms.csv` rows under `docs/CONTRACTS.md`: FC = 2^log2fc, a baseline column added at the pack's `baseline_time`, times to minutes, `S473` -> `S_473`, imputed values refused. Errors go to `errors.csv`, conditions to a `Condition` column and `conditions.csv`. `data_ref.json` records a hash of the records used and their source: `--emulate` writes `"source": "emulated-chronosptm-etl"` and `"emulated": true`, never `"chronosptm"`.

Real records: `pkt-models fetch --pack PACK --api URL --out DIR`. The study is found by the pack's study key through `/api/v1/studies?key=`, which returns only studies stored as `<KEY>` or `<KEY>: description`; there is no numeric id to type. The fetch is refused, and nothing is written, unless `/health` reports API 1.1 (or a later 1.x), exactly one study comes back, its name, `disease_doid`, `condition`, licence, DOI, source, baseline time and units, and its 1.1 fields `key`, `baseline_time`, `time_unit`, `impute`, `redistribute` and `conditions`, equal the pack's (a missing one counts as a mismatch; `redistribute` may be null only if the pack does not state it), every record names that study, and the records have the pack's proteins, sites, conditions and times. It needs ChronosPTM API 1.1 (chronosptm `da033c8` or later). `data_ref.json` records `api_version` and `api_mode`. Values are not compared, so compare the fetched series with the pack's emulated one before building. Emulated records are for local checks and method work; a run meant to last should be refitted from real ones.

**5. Build** (`pkt-models build`). `runs/<id>.toml` + fetched rows -> a PhosKinTime project (config, inputs, mechanism copy). Every library call goes through `pktmodels.pkt`, the one module that imports phoskintime (its `networkmodel.run.api` since 0.7.1). Give `--out` as an absolute path (GAPS P-5). Optional keys of the run spec:

| key | values | note |
|---|---|---|
| `[fit] observation_model` | `linear_fc_mse` (default), `log_fc_gaussian` | the matching priors file is chosen with it |
| `[fit] initial_condition_policy` | `data` (default), `model_defaults` | `data` caps the fold change at about 3.3 for one site (GAPS P-1); either start is an assumption |
| `[fit] exports` | `none` (default), `all`, or a comma list of `standards`, `webapp` | what a run writes after its bundle; the library's own default is `all` (GAPS P-10) |
| `[prescribed.drive] grid_min` | extra drive times in minutes, e.g. `[0, 5, 10, 30]` | the drive only; data rows stay blank there. A blank *drive* value would silently become 1 (GAPS P-3) |

A drive that was **measured** is data, so it comes from ChronosPTM as a study of its own, with its own key, pack and licence record:

```toml
[prescribed.drive]
kind = "measured"
study_key = "Author2026_Fig2_pKINASE"
gene = "JAK1"
site = "Y_1034"
note = "why this site stands for the kinase activity"
```

Fetch it like any study and pass its folder: `pkt-models build SPEC FETCHED --drive DRIVE_FETCHED --out DIR`, and the same `--drive` for `register`. Its fold changes are used as they are. The build is refused if the drive has no value at one of the data times, starts at another time, or has a value that is not above 0; nothing is interpolated. Drive times after the last data point are left out. That the site is proportional to the kinase activity stays an assumption, and the run card says so.

**6. Fit** with the library (`api.problem`, `api.run`, `api.make_bundle`) or `phoskintime run`, from a script file with a `__main__` guard and with the `GLIBC_TUNABLES` setting from the README. The fit is the owner's decision (phoskintime hard rule: no full workflows on real data in automated sessions).

**7. Register** (private by default; `--public` needs a licence that allows it, docs/LICENSING.md) (`pkt-models register`). `api.check_bundle` must pass; the bundle's run id, the study key and the input series must match the spec and the fetched folder; synthetic bundles are refused; `--public` also refuses emulated records, records from a file, a missing attribution, and a bundle that names a home folder (docs/LICENSING.md), and writes `DATA_LICENSE.md` beside the bundle; the bundle, run spec and mechanism are copied with `RUN_CARD.json` to `private/models/<study>/<run>/` (gitignored, because a bundle embeds its input series) or, with `--public`, to `models/<study>/<run>/`. The card holds the hashes, the data source (real ChronosPTM or emulated), the drive and the starting fraction marked "assumed, not measured", and the observation model. Each place has its own index (`private/models/index.json`, `index.json`). Registered runs are immutable, and a run id cannot be used in both places. `pkt-models verify` re-checks both.

**8. View.** Open the `.pkt.zip` in phoskintime-vis, which re-checks every file's hash and the table schemas first. `api.check_bundle` is not a substitute for opening it. For the explorer, unzip the project and `phoskintime app --workspace <folder>`.

Why no phoskintime-data: ChronosPTM stores the series with study/gene/site/time and serves them over an API, and the pack + `data_ref.json` hash make a fit reproducible from it. Since API 1.1 it also stores the baseline time, the time unit, errors and conditions; the pack metadata still carries the units of the readout, and the kit compares both.
