# Worked example: Vujanac et al. 2026 (Sci. Signal. 19, eaeb3869, DOI 10.1126/scisignal.aeb3869)

Series used: Fig. 1, panel D-right, "IL-2 pulse Tregs": pSTAT5 (Y694 of STAT5A) MFI at 0, 0.25, 1, 2, 3 h. Values are digitized by eye from the figure (the reading error is recorded with the private data) unless the CSV says `exact`.

## Run by this kit
- Curated CSV -> ChronosPTM study pack; pack -> records with the emulated ETL; records -> `ms.csv` rows; run spec -> a project that
  passes `api.validate_inputs` (phoskintime 0.7.0, and 0.7.1 since the kit's port). The round trip recovers the curated fold changes (rel. 1e-9).
- The real chronosptm ETL and `/api/v1/visualize` on SQLite with an invented series (`tests/test_chronos_live.py`, an optional test
  that CI skips).
- `fetch --api` against a fake local server with invented records (`tests/test_fetch_api.py`).
- SBML compile, fits, `make_bundle` and `check_bundle`, on the owner's machine, from **emulated** records. These runs are private and
  are not in this repository.
- Opening invented bundles in phoskintime-vis and the phoskintime app ([VIEWING_A_RUN](VIEWING_A_RUN.md)).

## NOT run
- Ingest into a real ChronosPTM, and a fit from records that a real ChronosPTM served.
- `register` on a real bundle. **No model is registered; `models/` holds only a mechanism file.**

## Modelling caveats that carry into the run card
- The receptor drive `IL2R` is a placeholder (`exp(-0.02 t)`), not data. A single-site series with a prescribed drive and a conserved pool is weakly identifiable; do not read parameter values as findings.
- With `fc_start` and the t=0 origin point (unlabelled in the figure), the series reaches a large fold change, which dominates a linear-FC MSE; consider `log_fc_gaussian`.
- Digitized, not exact; `redistribute` is false and the licence record forbids publishing: keep the paper and supplement out of git.

## Licence
The CI tests use an invented series (`tests/fixtures/synthetic_series.csv`). The real Vujanac series is in `private/` (gitignored) and its licence record forbids publishing until you decide (docs/LICENSING.md).
