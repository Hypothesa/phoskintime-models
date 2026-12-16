---
name: add-study
description: Curate a new paper's time series and prepare it for ChronosPTM (study pack), without fitting. Use for "add this paper", "digitize", "new study".
---
1. Ask for the paper + supplement paths and DOI. Read the licence statement in the PDF (copyright line, CC licence). Write `licences/<key>.toml` from what the PDF says, with `numeric_values_ok=false`; tell the owner the decision is theirs. Record sha256 of each file; keep the files and the digitized CSV under `private/` (gitignored).
2. Extract values. Prefer exact sources (tables, source-data xlsx, vector art coordinates) over digitizing. Mark each series `exact | table | digitized` and give the uncertainty for digitized ones. No pixel records, no claim.
3. Write the long-format CSV (columns as in `tests/fixtures/synthetic_series.csv`; `time_h` is hours).
4. Decide per series: is it a **phospho-site readout** (pack it: gene, UniProt, residue as `Y694`) or a total-protein / derived / prescribed series (do **not** pack; see docs/CONTRACTS.md "non-PTM readouts")?
5. `pkt-models pack LONG.csv OUT KEY "Fig. 1" PANEL "series" --uniprot .. --gene .. --ptm pY694 --doi .. --license <id>`
6. Check the pack: metadata has `baseline_time`, `units`, `data_origin`. Tell the owner to copy it into chronosptm's assets and ingest (you do not).
7. Stop. Report what was packed, what was left out and why.
