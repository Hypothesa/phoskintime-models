# Open-licence study pipeline (design)

How one time-course study under CC BY could go from the article to a **public** registered model. This page is a plan and a
checklist. Nothing on it has been run, no study has been chosen, and it is not legal advice.

A bundle contains its input series, so publishing a model means publishing data. That is why the licence comes first, and why
`pkt-models register --public` refuses a study whose licence record does not allow it.

## What a candidate study must have

Stop at the first "no".

**Licence**

- [ ] The article itself says CC BY 4.0 (or CC0), read on the article page **and** in the PDF. A journal's policy is not enough.
- [ ] The file the numbers come from is covered too. Supplements, source-data files and repository deposits can carry other terms.
- [ ] The figure or table is the authors' own, not reused "with permission" from elsewhere.
- [ ] The DOI, the licence text with its version, and the attribution sentence can be written down.

The kit also treats CC BY-NC as open. This plan leaves it out: "non-commercial" is hard to guarantee in a public repository.

**Observable**

- [ ] One phosphorylation site with a known residue, gene symbol and UniProt accession. A "pan-phospho" signal is not enough.
- [ ] A readout proportional to the amount of phosphorylated protein (targeted or quantitative mass spectrometry, calibrated
      immunoassay, mean fluorescence). Percent positive cells is not an amount and needs a model of the readout.
- [ ] The kinase acting on the site is known from other work.
- [ ] Total protein was measured, or there is a stated reason to treat it as constant.

**Time points and baseline**

- [ ] A measured value at a labelled baseline time, above zero and above background. All later values are divided by it.
- [ ] At least six time points after the baseline, covering both the rise and the fall. This is our working minimum, not a rule
      from the library: with few points, the gain, the loss rate and the drive cannot be told apart.
- [ ] Times with units, convertible to hours. ChronosPTM stores hours only.
- [ ] No gaps in the chosen series. ChronosPTM fills them by interpolation, and the kit refuses interpolated values.

**Units and errors**

- [ ] Units, normalisation and background subtraction are stated.
- [ ] Replicates or an error per time point, with the type (SD, SEM) and n.
- [ ] Exact numbers (table or source-data file). Digitized values are a fallback and need a recorded uncertainty.

**Drive**

- [ ] The upstream activity was measured in the same experiment, or its time course is fixed by the protocol (for example, a kinase
      inhibitor added at a known time). If it must be assumed, the result stays "fitted under an assumed drive".

## Three types of study to look for

These are types, not papers. Any real candidate has to pass the checklist above.

| type | why it suits | what to watch |
|---|---|---|
| **1. Ligand stimulation with the upstream kinase or receptor measured as well** | the drive comes from data instead of an assumption | the kit has only a decaying exponential drive today, so a measured one needs new code |
| **2. Inhibitor chase: stimulate, then block the kinase and follow the loss of the site** | with the kinase off, the fall reports the loss rate nearly on its own | incomplete or slow inhibition; the series starts high, which neither starting-fraction option is made for |
| **3. Quantitative phosphoproteomics time course with deposited tables, one well-known site taken from it** | exact numbers, replicates, often total protein | the deposit's licence can differ from the article's; missing values; site numbering and isoforms |

Type 2 is the one most likely to separate the loss rate from the drive. Type 3 is the easiest to find with exact numbers.

## The steps

| # | step | who | stop if |
|---|---|---|---|
| 1 | Go through the checklist above and write the answers down with page or table numbers | owner, with help | any "no" |
| 2 | Write `licences/<key>.toml`: DOI, licence, attribution. **Only the owner sets `redistribute_data = true`**, after reading the licence | owner | the licence is unclear |
| 3 | Choose the key, `Author2026_<figure>_<what>`, at most 64 characters, one per measured series | owner | another key starts with it: choose a clearer name |
| 4 | Curate the long-format CSV under `private/`: value, unit, time, error and its type, origin (`exact`, `table` or `digitized`) | helper; a second person checks | a value cannot be traced to its source |
| 5 | `pkt-models pack … --license CC-BY-4.0` and review `metadata.json` | helper | repeated times, units or baseline missing |
| 6 | Back up ChronosPTM, then ingest this one pack (chronosptm: `docs/ingesting_a_study_pack.md`) | owner | anything but "Successfully ingested" |
| 7 | `pkt-models fetch --api URL` and compare the series with the pack | owner | a key, metadata or value mismatch |
| 8 | Write the run spec: observation model, starting fraction, drive, each assumption marked. Merge it to `main` **before** the fit, because the bundle records the commit | owner | an assumption has no note |
| 9 | Build, check the inputs, fit, make the bundle, `check_bundle` | owner | any check fails, or a parameter sits at a bound |
| 10 | Assess identifiability (profile likelihoods) and look at the bundle in the viewer | owner | the claim would rest on a parameter the data do not fix |
| 11 | `pkt-models register … --public`, then `pkt-models verify` | owner | either refuses |
| 12 | Pull request with the bundle, run card, licence record and index. `public-safety` and `verify` run in CI | owner | a check fails |

A run id cannot be registered both privately and publicly, and registered runs never change. Decide at step 8 whether a run is
meant to be public, and give trial runs their own ids.

## What the licence gate checks

| gate | refuses |
|---|---|
| `licences/<key>.toml` | `redistribute_data = true` with a licence that is not on the open list |
| `register --public` | no licence record, no right to redistribute, emulated records, a bundle that does not belong to the spec and the data |
| `verify` (CI) | a public card without the right to redistribute, a changed bundle |
| `public-safety` (CI) | files under `models/<study>/` without a licence record that allows them |

The gate trusts the licence record. It cannot tell whether the record is right, so step 2 is the one that matters.

## Open points before the first public run

Found by reading the code; none is fixed yet.

- [ ] **Attribution.** CC BY requires it. The run card copies the DOI and the licence but not the `attribution` sentence, and
      `register --public` writes no data licence file beside the bundle (`export-public` does).
- [ ] **Changes to the data.** CC BY asks for changes to be indicated. The card should say that values were converted to fold changes.
- [ ] **Local paths.** A bundle records the folder it was run in. Run public fits from a neutral path, or have the library drop it.
- [ ] **Contribution rule.** `CONTRIBUTING.md` forbids paper-derived data whatever the licence. It should name the owner's
      public registration as the one exception.
- [ ] **Records file.** `register --public` accepts records read from a file, which cannot be proven to come from ChronosPTM. Public runs
      should require a fetch from the API.
- [ ] **Measured drive.** Needed for study type 1.

## Wording for a public run

State what was fitted, to which series, under which assumptions, and what is not identifiable. Do not call a model validated
because it fits: that needs data that were not used in the fit.
