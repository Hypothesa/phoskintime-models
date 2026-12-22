# Data

One workbook, `data.xlsx`, with one sheet per kind of measurement: `phospho`, `protein`, `mrna`. You need at least one.

```python
import pandas as pd

sheets = pd.read_excel("studies/inhibits_KINA/data.xlsx", sheet_name=None)
print(sheets["phospho"].head(2).to_string(index=False))
print(sheets["meta"].to_string(index=False))
print(sheets["conditions"].to_string(index=False))
```

| column | meaning |
|---|---|
| `protein` | UniProt accession |
| `gene` | gene name, for reading only |
| `residue`, `position`, `ptm` | the site, in the `phospho` sheet |
| `condition`, `replicate` | optional |
| `sd` | optional: one standard deviation per row |
| `0`, `2`, `5`, … | one column per time, named by the time itself |

**Units are declared, never guessed.** The `meta` sheet gives `time_unit` (`s`, `min`, `h`) and `value_type` for each sheet: `linear_fc`,
`log2_fc`, `intensity` or `log2_intensity`. PhosKinTime works in minutes and in fold changes over the first time, and records each
conversion. Rates in the results are therefore per minute.

**A blank cell is no observation.** Do not fill it with 0, 1 or an interpolated value.

**What a fold change hides.** After dividing by time 0, the data no longer say how much of a protein is phosphorylated. The model
has to assume a starting state, and rates that depend on it are only as good as that assumption.

## Replicates

Give each replicate its own rows. The fit uses all of them, so their spread informs the estimated noise. Averaging first throws that
away.

Two technical replicates are not two independent experiments. The fit counts every value as independent, so technical
replicates make the result look more certain than it is.

## Conditions

The `conditions` sheet has one row per condition. All conditions share the same rate constants and differ only in what you state in
`perturbation`:

| `perturbation` | meaning |
|---|---|
| empty | nothing besides what the data show |
| `inhibit:P00002@0.8` | the kinase keeps 20 % of its activity |
| `knockdown:P00001@0.7` | the gene's synthesis is lowered by 70 % |

The perturbation is a known input. It is not estimated, so a wrong strength pushes the error into other parameters. If you do
not know the strength, fit several and compare them. A perturbation acts from time 0; pre-treatment has to be put into the starting state.

More: [conditions in the PhosKinTime documentation](https://bibymaths.github.io/phoskintime/Documentation/configuration.html).

## Ids

`phoskintime study map` writes `ids_input.csv` (what was asked) and `ids.csv` (the answer). Run it again after any change to
the entities of `data.xlsx`.

```python
ids = pd.read_csv("studies/inhibits_KINA/ids.csv")
print(ids.status.value_counts().to_string())
```

Every row that is not `ok` is left out of the fit. If a site you care about is missing here, fix the accession or position in the
data; do not edit `ids.csv`.

## Smoothing

[ptmcurve](https://github.com/bibymaths/ptmcurve) fits a smooth curve with an uncertainty band to each site. It helps you to decide whether a site
changes at all, and to see outliers. It is a separate program, installed with Rust's `cargo`; it is not on PyPI.

```bash
cargo install --git https://github.com/bibymaths/ptmcurve --tag v0.5.0 --features cli ptmcurve
ptmcurve entities --input sites.csv --out entities.csv
ptmweave map entities.csv --key site_id -o idmap.csv
ptmcurve smooth --input sites.csv --value-type log2-intensity --time-unit min --id-map idmap.csv --out studies/NAME/ptmcurve/sites
```

Name the sites in `sites.csv` by their canonical id, such as `P00001-S-20-phospho`. With other names, `entities.csv` has empty `residue`,
`position` and `ptm` columns: fill them in, and put the accession in `protein`, before you run `ptmweave map`.

A ptmcurve result can also be a study's data source, in place of a sheet. In `mechanism.toml`, replace the layer's `sheet` line:

```toml
[[observables]]
layer = "phospho"
bundle = "ptmcurve/sites"
```

PhosKinTime then reads the raw observations stored in that result, **not the smooth curves**. Fitting smoothed points would count
the smoother's guesses as measurements.

## Noise

By default every value of a layer has the same weight, and the size of the noise is estimated per layer. With `noise = "data"` in
`config.toml`, each row is weighted by its `sd`. Every row then needs one.
