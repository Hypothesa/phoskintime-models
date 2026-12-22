---
name: check-agreement
description: Check that ChronosPTM, the pack, the run spec, the run card and the bundle agree for a study. Use for "audit", "is everything consistent".
---
Run and report, each as pass / fail / not run:
- `pytest` in phoskintime-models; `pkt-models verify`.
- Study key identical in pack folder, ChronosPTM study name, run spec `study_key`, `models/<key>/`.
- Site ids are canonical ptmweave ids; `meta` declares time_unit and value_type; baseline observation present at `baseline_time`.
- `data_ref.records_sha256` in the run card equals the hash of the records you fetch now (stale data = fail).
- Prescribed inputs on the card equal those in the spec.
- A licence record exists for the study; no `public` run card for a study whose licence forbids it; nothing from `private/` is tracked by git (`git ls-files private`).
- Optional: parity test against a chronosptm checkout.
Never fix a failure in another repo; list it under docs/GAPS.md style proposals.
