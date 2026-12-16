# Worked example: Vujanac et al. 2026 (Sci. Signal. 19, eaeb3869, DOI 10.1126/scisignal.aeb3869)

Series used: Fig. 1, panel D-right, "IL-2 pulse Tregs": pSTAT5 (Y694 of STAT5A) MFI at 0, 0.25, 1, 2, 3 h. Values are digitized by eye from the figure (uncertainty about 1.5% of axis range) unless the CSV says `exact`.

## Run here (all executed; `pytest` in `phoskintime-models`: 11 passed; parity test 1 passed)
- Curated CSV -> ChronosPTM study pack (`pktmodels.pack`).
- The real chronosptm `ETLProcessor.process_file` into a SQLite database and the real `GET /api/v1/visualize` and `/export` endpoints (FastAPI TestClient): pack in, records out, fold changes recovered to 1e-9 (`tests/test_chronos_live.py`, uses an invented series; the real series gives the same path).
- The documented ChronosPTM ETL steps, emulated (`pktmodels.chronos.emulate_etl`), **equal the real `ETLProcessor` steps** to 1e-12 on this series (tests/test_etl_parity.py, pandas 2). Baseline dropped, no imputation.
- Records -> `ms.csv` rows (FC = 2^log2fc, baseline column re-added, hours -> minutes, `Y694 -> Y_694`); round trip recovers the curated FC (rel. 1e-9).
- Run spec + rows -> PhosKinTime project that passes `phoskintime.networkmodel.api.validate_inputs` (0.7.0 from PyPI).
- Refusals tested: imputed rows, non-hour units, malformed residues, a non-bundle given to `register`.

## NOT run here
- ChronosPTM on PostgreSQL, Alembic, `ingest.py` (it cannot be imported, C-02), docker, DVC, `/search`, `/upload`, the frontend.
- SBML compile (`api.problem`), the fit, `make_bundle`, `check_bundle` on a real bundle, `register` on a real bundle, loading in phoskintime-vis, the explorer. Reason: SBML annotation needs `registry.api.identifiers.org`, blocked in the sandbox. **So no fitted model exists yet; `models/` is empty on purpose.** First real fit: run steps 4-7 of `docs/FLOW.md` on your machine, then `pkt-models register`.

## Modelling caveats that carry into the run card
- The receptor drive `IL2R` is a placeholder (`exp(-0.02 t)`), not data. A single-site series with a prescribed drive and a conserved pool is weakly identifiable; do not read parameter values as findings.
- With `fc_start` and the t=0 origin point (unlabelled in the figure), later fold changes are large (about 40 in an invented example), which dominates a linear-FC MSE; consider `log_fc_gaussian`.
- Digitized, not exact; `redistribute` is false and the licence is unchecked: keep the paper and supplement out of git.

## Licence
The CI tests use an invented series (`tests/fixtures/synthetic_series.csv`). The real Vujanac series is in `private/` (gitignored) and its licence record forbids publishing until you decide (docs/LICENSING.md).
