# Contracts (the points where the repos must agree)

| item | ChronosPTM | PhosKinTime | rule in this kit |
|---|---|---|---|
| study id | `author_year` folder, `studies.name` | run `study_key` | **same string**; one pack folder per measured series, key `Author2026_<figure>_<what>` |
| site | `residue` `"S473"` | `Psite` `"S_473"` | `S473 <-> S_473`; letter + digits only; no `pS`, no isoform suffix; enforced in `fetch.residue_to_psite` |
| gene | `gene_name` + `uniprot_id` | `GeneID` | gene symbol must equal the mechanism's protein name; uniprot kept in the pack |
| time | `time_value` + `time_unit` (ingest hard-codes "hours") | minutes | hours -> minutes (x60); any other unit is refused until handled on purpose |
| value | `log2fc` vs the minimum time; **baseline column dropped** | linear FC columns `x1..xn`; first column is the baseline | FC = 2^log2fc; add a baseline column = 1 at `baseline_time` (kept in pack metadata) |
| imputation | linear interpolation, flagged `is_imputed` | fits observations only | refuse imputed rows (override must be recorded in `data_ref`) |
| non-PTM readouts | `ptm_targets` required | protein rows have empty `Psite` | MFI or % readouts of a phospho-epitope are stored as the site's series with units in the metadata; total-protein series are not stored in ChronosPTM until it has a non-PTM readout type |
| prescribed inputs | not data | `ms.csv` rows for a drive/pool | declared in `runs/<id>.toml [prescribed]`, copied to the run card; never uploaded as data |
| measured drive | a study of its own | drive row of `ms.csv` | `[prescribed.drive] kind = "measured"` names its study key and site; fetched, never typed into a spec; no interpolation; its licence counts as well |
| provenance | none (G1) | bundle `manifest.producer`, `provenance/` | run card ties bundle sha256 + records sha256 + spec sha256 + mechanism sha256 |

Reconstruction caveat: log2 of a ratio of medians is not invertible to a *raw* value; the round trip returns the same FC, not the original MFI. The pack's `curation/source_long.csv` keeps the originals.

| licence | none (proposed: `license`, `redistribute` in study metadata) | run card `licence` block | `licences/<key>.toml`; gates `export-public` and `register --public`; the attribution goes on the card and into `DATA_LICENSE.md` |
