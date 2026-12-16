---
name: register-model
description: Register a fitted run bundle into private/models/ (or models/ when public) with a run card. Use after the owner has produced a real .pkt.zip.
---
1. Confirm the bundle is real: ask where it came from; never register one you built or one that `check_bundle` or the synthetic warning flags.
2. `pkt-models register runs/<id>.toml BUNDLE.pkt.zip FETCHED_DIR` (under `private/`) (private by default; add `--public` only when `licences/<key>.toml` has `redistribute_data=true`). It runs `api.check_bundle`, refuses synthetic bundles and an existing run id, copies bundle + spec + mechanism, and writes `RUN_CARD.json` and the index of that place. Private runs go to `private/models/` (gitignored), public ones to `models/`. It refuses when run id, study key or input series do not match, and names what differs; never edit files to get past that.
3. `pkt-models verify` must print OK. Report the bundle schema, producer commit and any warnings from the card; do not copy fit numbers into prose.
4. Tell the owner how to view: open the zip in phoskintime-vis; for the explorer unzip and `phoskintime app --workspace`. State if you did not test that.
