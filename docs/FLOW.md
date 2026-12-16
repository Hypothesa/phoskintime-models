# Flow

**1. Curate** (the paper is the source). Keep the paper and supplement outside git (record DOI + sha256), read values from tables, or digitize figures, writing the long-format CSV (`tests/fixtures/synthetic_series.csv` shows the columns). Record for every value: figure/panel/series, units, error type, and whether the value is `exact`, `table` or `digitized` (with its uncertainty).

**2. Pack** (`pkt-models pack`). One measured series -> one ChronosPTM study folder: `data.csv` (UniProt, Gene, PTM + one column per time) and `metadata.json` (what ingest.py reads **plus** doi, baseline_time, units, data origin, source figure; ingest ignores the extras today, see GAPS G1). One value per time: repeated times (replicates) are refused, so average or choose them in the curated CSV and record how. Only measured values go in. Prescribed model inputs (a drive, a conserved pool) never do.

**3. Ingest into ChronosPTM** (owner action; the kit never touches the DB). Copy the pack to the chronosptm assets folder (DVC-tracked per its `docs/curating_studies.md`), run its ingest. Its KNOWN_ISSUES marks the problems that stopped `ingest.py` as fixed (see GAPS). `ingest.py` takes **every** new folder under its assets, so never put a scenario pack there. Only the pack's `data.csv` and `metadata.json` go in; the paper never does.

**4. Fetch** (`pkt-models fetch`). Read records back from `/api/v1/visualize` (or a saved JSON of them) and convert to PhosKinTime's `ms.csv` rows under `docs/CONTRACTS.md`: FC = 2^log2fc, a baseline column added at the pack's `baseline_time`, hours -> minutes, `S473` -> `S_473`, imputed values refused. `data_ref.json` records a hash of the records used and their source: `--emulate` writes `"source": "emulated-chronosptm-etl"` and `"emulated": true`, never `"chronosptm"`.

Real records: `pkt-models fetch --pack PACK --api URL --out DIR`. The study is found by the pack's study key through `/api/v1/studies?key=`, which returns only studies stored as `<KEY>` or `<KEY>: description`; there is no numeric id to type. The fetch is refused, and nothing is written, unless exactly one study comes back, its name, `disease_doid`, `condition`, licence, DOI, source, baseline time and units equal the pack's (a missing one counts as a mismatch), and its records have the pack's proteins, sites and times. It needs a ChronosPTM with that endpoint (commit `3e218a9` or later). Values are not compared, so compare the fetched series with the pack's emulated one before building. Emulated records are for local checks and method work; a run meant to last should be refitted from real ones.

**5. Build** (`pkt-models build`). `runs/<id>.toml` + fetched rows -> a PhosKinTime project (config, inputs, mechanism copy). Every library call goes through `phoskintime.networkmodel.api`. Give `--out` as an absolute path (GAPS P-5). Optional keys of the run spec:

| key | values | note |
|---|---|---|
| `[fit] observation_model` | `linear_fc_mse` (default), `log_fc_gaussian` | the matching priors file is chosen with it |
| `[fit] initial_condition_policy` | `data` (default), `model_defaults` | `data` caps the fold change at about 3.3 for one site (GAPS P-1); either start is an assumption |
| `[prescribed.drive] grid_min` | extra drive times in minutes, e.g. `[0, 5, 10, 30]` | the drive only; data rows stay blank there. A blank *drive* value would silently become 1 (GAPS P-3) |

**6. Fit** with the library (`api.problem`, `api.run`, `api.make_bundle`) or `phoskintime run`, from a script file with a `__main__` guard and with the `GLIBC_TUNABLES` setting from the README. The fit is the owner's decision (phoskintime hard rule: no full workflows on real data in automated sessions).

**7. Register** (private by default; `--public` needs a licence that allows it, docs/LICENSING.md) (`pkt-models register`). `api.check_bundle` must pass; the bundle's run id, the study key and the input series must match the spec and the fetched folder; synthetic bundles are refused; `--public` also refuses emulated records; the bundle, run spec and mechanism are copied with `RUN_CARD.json` to `private/models/<study>/<run>/` (gitignored, because a bundle embeds its input series) or, with `--public`, to `models/<study>/<run>/`. The card holds the hashes, the data source (real ChronosPTM or emulated), the drive and the starting fraction marked "assumed, not measured", and the observation model. Each place has its own index (`private/models/index.json`, `index.json`). Registered runs are immutable, and a run id cannot be used in both places. `pkt-models verify` re-checks both.

**8. View.** Open the `.pkt.zip` in phoskintime-vis, which re-checks every file's hash and the table schemas first. `api.check_bundle` is not a substitute for opening it. For the explorer, unzip the project and `phoskintime app --workspace <folder>`.

Why no phoskintime-data: ChronosPTM stores the series with study/gene/site/time and serves them over an API, and the pack + `data_ref.json` hash make a fit reproducible from it. The one thing it cannot hold today is the baseline time and the measurement units, which is why the pack metadata carries them (G1, G2).
