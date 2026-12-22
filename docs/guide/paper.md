# From a paper to results

The invented case: a paper treats cells with a ligand, alone or together with an inhibitor, and measures phosphosites, proteins and
mRNAs at seven times in two replicates. The authors say the inhibitor blocks the kinase KINA. **The question:** do the data need
KINA to be inhibited, or are they explained as well without it?

Steps marked **you** are yours by design: they need your judgement, touch your database, or cost hours of computing.

## 1. State the hypothesis so that it can lose

Write at least two versions that differ in one thing. Here:

- `inhibits_KINA`: under the inhibitor, KINA keeps 20 % of its activity;
- `no_effect`: the inhibitor does nothing to KINA.

A single model that fits well tells you little, because a flexible model fits many data sets.

## 2. Get the data (**you**)

Read the values from the paper's tables, or digitise the figure and record the reading error. Check the licence of the paper and of
its supplement before you store or share anything ([licensing](../LICENSING.md)). Then one of two ways:

=== "Through ChronosPTM"

    Use this when others should be able to fit the same data. You pack the series, ingest it, and fetch it back:

    ```bash
    pkt-models pack curated.csv private/packs KEY "Fig. 2" B "ligand" --uniprot P00001 --gene GENEA --ptm pY10 --doi 10.0000/invented
    pkt-models fetch --pack private/packs/KEY --api http://localhost:8000 --out private/fetched
    ```

    `fetch` writes `data.xlsx`, `ids_input.csv` and `ids.csv`. Continue with a run spec and `pkt-models build`, as
    [the flow](../FLOW.md) describes; that way also gives you a registered model with a licence record.

=== "By hand"

    Make a study folder and fill its `data.xlsx` ([Data](data.md)):

    ```bash
    phoskintime study init studies/inhibits_KINA
    ```

## 3. Give every site its canonical id

```bash
phoskintime study map studies/inhibits_KINA
```

This asks `ptmweave map` for the UniProt-based id of each measured site. Read the counts it prints. An unmapped row stays in
`data.xlsx` but is not fitted. The usual reasons are an outdated accession, a residue that does not match the sequence, and
a numbered isoform such as `P12345-2`; these are never guessed.

## 4. Build the network

```bash
ptmweave fetch omnipath
ptmweave build studies/inhibits_KINA/ids_input.csv -o studies/inhibits_KINA/network --expand upstream:1 --min-evidence curated
```

The network says which kinase *can* act on which site. Predicted edges from ptmlink can be added; see [Network](network.md).

## 5. Look at the curves (optional)

```bash
ptmcurve smooth --input sites.csv --value-type log2-fc --time-unit min --out smoothed
```

ptmcurve shows whether a time course is more than noise and where it is uncertain. The fit always uses your raw values, never the
smoothed curve ([Data](data.md#smoothing)).

## 6. Weights (optional)

When several kinases share a site, KinOpt estimates how much each contributes; TFOpt does the same for transcription factors:

```bash
kinopt run studies/inhibits_KINA --condition ligand
tfopt run studies/inhibits_KINA --condition ligand
```

Without them every edge has weight 1 ([Network](network.md#weights)).

## 7. Write the mechanism (**you**)

`mechanism.toml` holds the reactions. The template has distributive phosphorylation: each site is phosphorylated on its own. Change
it only if your hypothesis is about the mechanism ([Mechanism](mechanism.md)). In our case both hypotheses share it and differ in one
cell of the `conditions` sheet.

## 8. Check, then fit

```bash
phoskintime study check studies/inhibits_KINA
phoskintime study run studies/inhibits_KINA --output-dir results/inhibits_KINA
```

`check` fits nothing. Read each warning. **You** start the fit of a real study: it can take hours. `analysis.py` does this
step and all later ones for every folder in `studies/`.

## 9. Compare, look, doubt

```python
from pathlib import Path
import analysis

folders = analysis.studies(Path("."))
runs = {name: Path("results") / name for name in folders}
print(analysis.compare(runs).round(1).to_string(index=False))
```

In the invented data the inhibitor was made to block KINA, and the comparison finds it: `no_effect` is worse by an AIC difference in the
hundreds. In real data, expect smaller differences, and look at the curves before you trust the number
([Results](results.md)).

## 10. Keep the bundle

`results/<name>/<name>.pkt.zip` is the whole run in one file: data, network, mechanism, settings, estimates, software versions.

```bash
phoskintime bundle verify results/inhibits_KINA/inhibits_KINA.pkt.zip
```

The bundle contains your input data, so sharing it shares the data. To register the model with its licence record, use
`pkt-models register`; it is private unless you ask otherwise ([the flow](../FLOW.md)).
