# Viewing a run

A finished run is one file, `<run id>.pkt.zip` (a *run bundle*). Two tools open it. All numbers on this page are
**invented**; they come from this repository's made-up test series, not from a study.

## In phoskintime-vis (figures)

The viewer is one HTML page that works offline. Build it once (Node 24 or later):

```bash
git clone https://github.com/BioVisForge/phoskintime-vis && cd phoskintime-vis
npm ci && npm run build:single
xdg-open dist-single/index.html
```

Choose **Open zip…** and pick the `.pkt.zip`. The page reads the file in the browser; it made no network request when we
tried it.

### What it refuses

We changed one thing at a time in an invented bundle and opened each copy (viewer 0.4.0, bundle schema 1.1):

| change | result |
|---|---|
| none | opens, "verified" |
| one byte of one file | refused: `sha256 does not match the manifest` |
| a listed file removed | refused: `is listed in the manifest but cannot be read` |
| a table column removed, hash corrected | refused: `column "value_pred" is missing from the Parquet file` |
| a column type changed, hash corrected | refused: `Parquet type STRING is not the contract dtype float64` |
| wrong parameter or state order hash | refused: `the order of names does not match its hash in the manifest` |
| a required manifest field removed | refused: `manifest.json does not match bundle schema 1.1` |
| schema 2.0 | refused: unsupported version |
| schema 1.7 | opens with a notice that the schema is newer than the viewer |
| truncated zip | refused: `Could not read zip archive` |

A bundle that fails a file, table or order check can still be opened with **Open unverified**; a red banner stays and exports
are marked UNVERIFIED. "Verified" means the file is intact and follows the format. It says nothing about the model.

### Reading a one-site run

- **The headline R² includes prescribed values.** The conserved protein pool is written as protein rows, so the viewer counts
  it as observations. In an invented run it covered 10 points, of which 5 were the pool and 1 the baseline, which is 1 by
  construction, so it looked better than the fit was. Use the *Phosphosite* row instead.
- **"Protein" squares at 1 are the prescribed pool**, not measurements. The mRNA line at 1 belongs to a part of the model that is
  not used.
- **Curves are straight lines between the stored times.** A peak between two measured times does not show.
- **"Parameters that are estimates: 0/8"** is expected when no profile likelihoods were run.
- **"Produced by PhosKinTime … at `<commit>`"** can name the wrong repository's commit; see P-6 in [GAPS](GAPS.md).
- The drive, its rate and the starting fraction are assumptions. The bundle does not say so; `RUN_CARD.json` does.

## In the phoskintime app (projects and runs)

```bash
uv run phoskintime app --workspace /absolute/path/to/work
```

The app runs on `127.0.0.1` and prints a link with a session token. It lists every folder of the workspace that has a
`config.toml`, with the runs under `<project>/runs/`. *Results and bundle* shows whether a run finished, its objective, and its
bundle. The app draws no figures and sends you to the viewer for them.

## Before sharing a bundle

A bundle contains its input series. Sharing the file shares the data, so the rules in [LICENSING](LICENSING.md) apply.
