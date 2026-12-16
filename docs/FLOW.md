# Flow

**1. Curate** (the paper is the source). Keep the paper and supplement outside git (record DOI + sha256), read values from tables, or digitize figures, writing the long-format CSV (`tests/fixtures/synthetic_series.csv` shows the columns). Record for every value: figure/panel/series, units, error type, and whether the value is `exact`, `table` or `digitized` (with its uncertainty).

**2. Pack** (`pkt-models pack`). One measured series -> one ChronosPTM study folder: `data.csv` (UniProt, Gene, PTM + one column per time) and `metadata.json` (what ingest.py reads **plus** doi, baseline_time, units, data origin, source figure; ingest ignores the extras today, see GAPS G1). Only measured values go in. Prescribed model inputs (a drive, a conserved pool) never do.

**3. Ingest into ChronosPTM** (owner action; the kit never touches the DB). Copy the pack to the chronosptm assets folder (DVC-tracked per its `docs/curating_studies.md`), run its ingest. Today `ingest.py` cannot be imported (chronosptm KNOWN_ISSUES C-02); until that is fixed, call `ETLProcessor.process_file` directly, as `tests/test_chronos_live.py` does on SQLite. Only the pack's `data.csv` and `metadata.json` go in; the paper never does.

**4. Fetch** (`pkt-models fetch`). Read records back from `/api/v1/visualize` (or a saved JSON of them) and convert to PhosKinTime's `ms.csv` rows under `docs/CONTRACTS.md`: FC = 2^log2fc, a baseline column added at the pack's `baseline_time`, hours -> minutes, `S473` -> `S_473`, imputed values refused. `data_ref.json` records a hash of the records used and their source: `--emulate` writes `"source": "emulated-chronosptm-etl"` and `"emulated": true`, never `"chronosptm"`.

**5. Build** (`pkt-models build`). `runs/<id>.toml` + fetched rows -> a PhosKinTime project (config, inputs, mechanism copy). Every library call goes through `phoskintime.networkmodel.api`.

**6. Fit** with the library (`api.problem`, `api.run`, `api.make_bundle`) or `phoskintime run`. The fit is the owner's decision (phoskintime hard rule: no full workflows on real data in automated sessions).

**7. Register** (private by default; `--public` needs a licence that allows it, docs/LICENSING.md) (`pkt-models register`). `api.check_bundle` must pass; synthetic bundles are refused; `--public` also refuses emulated records; the bundle, run spec and mechanism are copied to `models/<study>/<run>/` with `RUN_CARD.json` (hashes, data_ref, prescribed inputs, producer commit). Registered runs are immutable. `pkt-models verify` re-checks all hashes.

**8. View.** Open the `.pkt.zip` in phoskintime-vis. For the explorer, unzip the project and `phoskintime app --workspace <folder>`.

Why no phoskintime-data: ChronosPTM stores the series with study/gene/site/time and serves them over an API, and the pack + `data_ref.json` hash make a fit reproducible from it. The one thing it cannot hold today is the baseline time and the measurement units, which is why the pack metadata carries them (G1, G2).
