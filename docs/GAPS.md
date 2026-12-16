# chronosptm gaps

The audited list is in the chronosptm patch: `KNOWN_ISSUES.md` (ids C-01 to C-15, each marked **ran** or **read**).
The patch is in `chronosptm-patch/`; it changes no application code. The kit-side effects:

| kit rule | caused by |
|---|---|
| refuse imputed rows | C-10 (interpolation cannot be turned off) |
| baseline time carried in the pack metadata | C-09 (baseline column dropped and not stored) |
| hours only | C-11 |
| provenance and licence in `metadata.json` (ignored by ingest today) | C-12 |
| ingest via `ETLProcessor.process_file` until ingest.py imports | C-02, C-03, C-04 |
| use `pandas<3` for the ETL | C-01 |
| non-PTM series stay out of chronosptm | C-13 |

Run so far (SQLite, pandas 2.x): real ETL and the real `/visualize` and `/export` endpoints. Not run: PostgreSQL, Alembic,
docker, DVC, frontend, `/search`, `/upload`.
