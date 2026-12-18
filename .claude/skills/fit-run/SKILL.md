---
name: fit-run
description: Prepare a PhosKinTime project for a study from ChronosPTM records and give the commands to fit it. Use for "build the model", "set up the fit".
---
1. Get records: `pkt-models fetch --api URL` (ChronosPTM API 1.1, `/api/v1/visualize?key=`), or `GET /api/v1/visualize?key=..` saved as JSON, or the pack with `--emulate` for offline tests only (record that it was emulated; it is not ChronosPTM output).
2. `pkt-models fetch --pack PACK --records records.json --out fetched/` (refuses imputed rows and non-hour units).
3. Write `runs/<id>.toml` (copy `runs/vujanac2026_treg_il2_pulse.toml`): gene, kinase, mechanism file, `[prescribed]` with a note saying it is a placeholder if it is.
4. `pkt-models build runs/<id>.toml fetched/ --out work/<id>`; run `api.validate_inputs(work/<id>/config.toml).ok`.
5. Do **not** fit. Give the owner: `phoskintime run work/<id>/config.toml` (or `api.problem` -> `api.run`), then `api.make_bundle(run_dir, zip=True)`.
6. State the identifiability and placeholder caveats from the run spec.
