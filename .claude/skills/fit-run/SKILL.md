---
name: fit-run
description: Prepare a PhosKinTime project for a study from ChronosPTM records and give the commands to fit it. Use for "build the model", "set up the fit".
---
1. Fetch: `pkt-models fetch --pack PACK --api URL --out private/fetched/<key>` (or `--records FILE`; `--emulate` for offline tests only, which is not ChronosPTM output).
2. Write `runs/<id>.toml` (copy `examples/study_demo/spec.toml`): kinase, mechanism (format 2), `[network]`, `[prescribed]` with a note saying what is assumed.
3. `pkt-models build runs/<id>.toml FETCHED --out work/<id>`. It runs `study check`.
4. Do **not** fit. Give the owner the command `build` printed.
5. State the identifiability and placeholder caveats from the run spec.
