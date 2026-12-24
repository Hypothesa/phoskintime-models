# Invented raw files of `examples/my_study.py`

Every value here is invented (a rise with a 10 min time constant, written by hand for the example): no measurement,
no paper. The accessions and gene names are real so that the names in the script read naturally.

- `sites.txt`: a `Phospho (STY)Sites.txt` in MaxQuant's columns (as ptmcurve reads it), three sites, ten samples.
- `conditions.csv`: the one condition, IL2, in the columns of the `conditions` sheet (`phoskintime study init`).
- `design.tsv`: the samples' condition, replicate and time (`ptmcurve convert --design`).
- `protein.csv`: total protein, one column per time (minutes, the phospho times: phoskintime reads a kinase's drive
  from its protein series on that grid), linear fold change.
- `rna.csv`: mRNA as a long table (`time`, `value`; hours: 0, 0.25, 0.5, 1, inside the phospho grid's 0–60 min,
  because TFOpt puts each TF's protein series on the mRNA times and does not extrapolate), linear fold change.
- `mapping.csv`: a ptmweave mapping table for these four proteins, so that `ptmweave map` runs offline in CI. A real
  study leaves it out: ptmweave then uses its cached UniProt table.
