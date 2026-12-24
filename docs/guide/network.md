# Network

The network limits what the model may use as a cause. A kinase that is not in it cannot explain anything, and a wrong edge
can absorb the effect of a missing one.

```python
import pandas as pd

edges = pd.read_csv("studies/inhibits_KINA/network/edges.csv")
print(edges[["source_id", "target_id", "edge_type", "evidence_class", "source_db"]].to_string(index=False))
```

## Curated edges

[ptmweave](https://github.com/bibymaths/ptmweave) collects edges from public databases, for the proteins you measured:

```bash
ptmweave sources
ptmweave fetch omnipath
ptmweave build ids_input.csv -o network --expand upstream:1 --min-evidence curated
ptmweave licences network
```

`--expand upstream:1` adds kinases and factors one step upstream that you did not measure. Curated means that someone read it in a
paper, in some cell type, often not yours. Well-studied kinases have more edges because they are well studied.

**Licences.** Read what `ptmweave licences` prints. If some data may not be redistributed, set `network_storage = "reference"` in
`[study]`. The run then records the network's hashes and the command that builds it, and leaves out the tables.

## Predicted edges

[ptmlink](https://github.com/bibymaths/ptmlink) scores how well the sequence around a site matches each kinase's motif. ptmweave
adds these edges as a source of their own:

```bash
pip install "ptmweave[kinase]"
ptmweave fetch kinase_library
ptmweave build ids_input.csv -o network --sources omnipath,kinase_library --min-evidence predicted --min-score kinase_library=95 --expand upstream:1
```

The score is a percentile among many sites, **not a probability**. 95 does not mean that the edge is right in 95 % of cases. Kinases
of one family have nearly the same motif, so the data often cannot tell them apart. Add predicted edges for sites that have
no curated kinase, and check that your conclusion holds without them. The Kinase Library's data are for non-commercial use.

## Weights

When two kinases share a site, the model needs to know how they share it. [KinOpt](https://github.com/bibymaths/kinopt) estimates
the weights from your time courses; TFOpt does so for transcription factors. Both install with the kit, next to PhosKinTime;
`uvx` also runs each on its own:

```bash
uvx kinopt run studies/inhibits_KINA --condition ligand
uvx --from tfopt tfopt run studies/inhibits_KINA --condition ligand
```

Copy the two bundles into the study folder and name them in `config.toml`:

```toml
[study]
kinopt = "results_kinopt.kinopt.zip"
tfopt = "results_tfopt.tfopt.zip"
```

PhosKinTime refuses a result that was fitted on another network. After you change `network/`, run the tools again.

A weight is a share of a correlation in time. Two kinases with similar time courses cannot be told apart, whatever the weights
say. Weights from the same data you fit are not independent evidence. Without the tools every weight is 1.

## Kinases without data

A kinase *has data* when its protein or any of its phosphosites is measured. The others are left out with their edges, because
the model has no time course to drive them. `study check` counts them, and the run lists them:

```python
dropped = pd.read_csv("results/inhibits_KINA/kinases_dropped_edges.csv")
print(dropped.to_string(index=False))
```

So "KINC plays no role" is never a result here: KINC was not in the model. A kinase with only phosphosite data also needs KinOpt's
result, which turns its sites into an activity.

If you know a kinase's activity from elsewhere, declare it in the mechanism ([Mechanism](mechanism.md#a-known-kinase-activity)).

## No network

Without a network each site gets one constant rate. This describes the data and gives a baseline that a network model should beat.

```python
import shutil
from pathlib import Path
import tomlkit
from phoskintime import study

folder = Path("scratch/no_network")
study.init(folder, network=False)
shutil.copy("studies/inhibits_KINA/data.xlsx", folder)
sheets = pd.read_excel(folder / "data.xlsx", sheet_name=None)
sheets["conditions"]["perturbation"] = ""                      # there is no kinase to inhibit
with pd.ExcelWriter(folder / "data.xlsx") as out:
    for name, table in sheets.items():
        table.to_excel(out, sheet_name=name, index=False)
study.map_ids(folder, mapping_table="studies/invented_mapping.csv", offline=True)    # real data: study.map_ids(folder)
report = study.check(folder)
print("no network:", report["ok"])
```
