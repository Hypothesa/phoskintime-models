# Model repositories (design)

How one registered model could be published as a repository of its own, which anyone can simulate without ChronosPTM or this
kit. This page is a plan. Nothing on it has been built, no model repository exists, and it is not legal advice.

## What phoskintime 0.7.1 already provides

Read in its code (develop, version 0.7.1), not yet run for this purpose:

- **Simulation:** `api.simulate` loads a run bundle, a COMBINE archive or a plain SBML file and runs in-silico experiments: the
  presets `timecourse`, `pulse`, `inhibit`, `knockout`, `dose_response` and `d5`.
- **Web app:** `phoskintime export webapp` writes a static folder that simulates in the browser: no Python, no phoskintime, no
  network. It needs a static web server (`python -m http.server`, or GitHub Pages); it cannot be opened from disk.
- **COMBINE archive:** SBML, SED-ML experiments and the run's PEtab problem.
- **Measured data in the exports:** the web app attaches the observed points (it has a switch for them), and the archive's PEtab
  problem contains the measurements (`--no-petab` leaves it out). A release without data needs both switched off; this has not been
  tried yet.

## The model repository

One repository per study. Each registered run is a tagged release, because registered runs never change. The kit generates
the repository; nobody edits it by hand.

```
<study>-model/
  README.md            what was fitted, the assumptions (drive, starting fraction), what is not identifiable, how to cite
  RUN_CARD.json        copied from phoskintime-models: hashes of bundle, spec, mechanism and records
  model/model.xml      the fitted SBML
  model/model.omex     COMBINE archive: SBML and SED-ML experiments (and PEtab only if the data may be published)
  bundle/<run>.pkt.zip only if the data may be published
  DATA_LICENSE.md      only then
  simulate.py          `# %%` cells for an IDE: load, simulate the presets, plot
  pyproject.toml, uv.lock   phoskintime pinned exactly (0.7.1)
  webapp/              the static simulator, deployed to GitHub Pages
  CITATION.cff, LICENSE, .zenodo.json
  .github/workflows/   re-simulate and compare with reference curves recorded at release; deploy the web app
```

It depends on the other repositories in one direction only:

- **Using the model** needs a browser, or phoskintime alone.
- **Reproducing the fit** needs this kit and ChronosPTM: the run card names the study key and the records' sha256 in ChronosPTM, and
  the run spec in this repository.
- **The link between the two is checked both ways:** the registry entry here records the model repository's URL and the bundle's
  sha256; the model repository carries the same run card. A `pkt-models verify-release` would compare them.

## Two levels, set by the licence

| | open data (`redistribute_data = true`) | data not open |
|---|---|---|
| bundle with its inputs | yes | no |
| COMBINE archive | with the PEtab measurements | SBML and SED-ML only (`--no-petab`) |
| web app | with the observed points | model curves only |
| what a user can do | simulate, refit, compare with the data | simulate the fitted model; the data stay with the article |

For the second level: fitted parameters and model curves are not the measured values, but they are derived from them. Whether to
publish them is the owner's decision, per study. There is also a scientific point: a model fitted under an assumed drive, whose
identifiability has not been assessed, would look more final in a public repository than it is. Such a release waits for the
identifiability check, and its README says what was assumed.

## What is missing, by repository

| repository | what |
|---|---|
| phoskintime-models | `pkt-models release-model RUN --out DIR` and the repository template; `verify-release`; a registry field for the repository URL; reference curves recorded at release, so that the model repository's CI re-simulates and finds drift between phoskintime versions |
| phoskintime | the command-line switches for a web app and an archive without data, confirmed; `portable_paths` and the provenance block (proposed for 0.7.1), so that a released bundle shows no local paths and names its study |
| phoskintime-vis | optional: open a bundle from a URL, so that the model repository's page can link "view this run" for open-data models |
| chronosptm | nothing new: its public mode serves only studies whose licence allows it, so for open-data models the run card can point to the series there |

## Order

1. The command and the template, tested with an invented model.
2. A release without data of a privately registered run, made locally as a dry run and kept under `private/`, to see what it
   contains. Not published.
3. The first public model repository, from an open-licence study ([open-licence studies](OPEN_STUDY_PIPELINE.md)).
