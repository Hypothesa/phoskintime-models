# Contracts (the points where the repos must agree)

ChronosPTM side: API 1.1 (chronosptm `da033c8` or later; `/health` reports `api_version`). Its own page on what this kit
reads is `docs/fetch_contract.md` in the chronosptm repository.

| item | ChronosPTM | PhosKinTime | rule in this kit |
|---|---|---|---|
| study id | `author_year` folder, `studies.name`, `key` (1.1); records carry `study_id`, `study_key` | run `study_key` | **same string**; one pack folder per measured series, key `Author2026_<figure>_<what>`; records of another study are refused |
| site | `residue` `"S473"` | `Psite` `"S_473"` | `S473 <-> S_473`; letter + digits only; no `pS`, no isoform suffix; enforced in `fetch.residue_to_psite` |
| gene | `gene_name` + `uniprot_id` | `GeneID` | gene symbol must equal the mechanism's protein name; uniprot kept in the pack |
| time | `time_value` + `time_unit`: seconds, minutes, hours or days, from the pack's `time_unit` | minutes | converted to minutes; the records' unit must be the pack's |
| value | `log2fc` vs the minimum time; **baseline column dropped**; `baseline_time` on the study and each record (1.1) | linear FC columns `x1..xn`; first column is the baseline | FC = 2^log2fc; add a baseline column = 1 at the pack's `baseline_time`, which must equal ChronosPTM's |
| imputation | linear interpolation, flagged `is_imputed`, unless the pack says `"impute": false` (1.1) | fits observations only | `pack` writes `"impute": false`; imputed rows are refused (override recorded in `data_ref`); a missing value is left out, never invented |
| errors | `error`, `error_type` (SD, SEM), `n` per value, on the original scale (1.1; pack `error_mapping`, `n_mapping`) | no place in `ms.csv` | `pack` maps the curated `error`, `error_type` and `n`; `fetch` writes them to `errors.csv` beside the fit inputs and counts them in `data_ref`. The baseline's error is not stored by ChronosPTM |
| conditions | `conditions` of the study, `condition_id` per record (1.1) | `Condition` column in the observations, conditions table with `condition` (DATA_SCHEMA v1.1) | `fetch` writes the `Condition` column and `conditions.csv` (`condition_id` -> `condition`); `build` refuses them until the run spec has a drive per condition |
| licence mode | `CHRONOSPTM_MODE` local or public; `redistribute` per study (1.1) | none | `fetch` records `api_mode`; the pack's `redistribute` must equal the stored one |
| non-PTM readouts | `ptm_targets` required | protein rows have empty `Psite` | MFI or % readouts of a phospho-epitope are stored as the site's series with units in the metadata; total-protein series are not stored in ChronosPTM until it has a non-PTM readout type |
| prescribed inputs | not data | `ms.csv` rows for a drive/pool | declared in `runs/<id>.toml [prescribed]`, copied to the run card; never uploaded as data |
| measured drive | a study of its own | drive row of `ms.csv` | `[prescribed.drive] kind = "measured"` names its study key and site; fetched, never typed into a spec; no interpolation; its licence counts as well |
| provenance | none (G1) | bundle `manifest.producer`, `provenance/` | run card ties bundle sha256 + records sha256 + spec sha256 + mechanism sha256 |

Reconstruction caveat: log2 of a ratio of medians is not invertible to a *raw* value; the round trip returns the same FC, not the original MFI. The pack's `curation/source_long.csv` keeps the originals.

| licence | none (proposed: `license`, `redistribute` in study metadata) | run card `licence` block | `licences/<key>.toml`; gates `export-public` and `register --public`; the attribution goes on the card and into `DATA_LICENSE.md` |
