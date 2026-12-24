# A full run

!!! warning "Invented data"
    Every number on this page comes from the invented files in `examples/raw/`. The fits are real fits of invented data: they show what the kit does with the current releases, and they validate nothing. ptmweave's network build is a stand-in, because a real build downloads its sources. Its id mapping and `Network` are the released ones.

This is `examples/my_study.py`, run line by line on 2026-12-24 by `python tools/build_run_page.py` (14.9 minutes). Each line shows what it printed, what it returned and the files it wrote. Below the script: the report, the app, every figure and table each tool wrote, and every file.

| package | version |
|---|---|
| phoskintime | 0.8.0 |
| ptmweave | 0.5.0 |
| ptmcurve | 0.6.0 |
| phoskintime-ude | 0.2.0 |
| kinopt | 0.14.0 |
| tfopt | 0.4.0 |
| phoskintime-models | 0.2.0 |

## Setup

```python
from pktmodels import Study
```

```python
SITE, KINASE = "STAT5A Y694", "JAK1"
```

```python
study = Study("studies/il2", title="IL-2 signalling", show=True)  # show every result where this runs
```

```text
./studies/il2: a new study folder (phoskintime study init)
```

??? note "Wrote 5 files (44.4 KB)"

    - `studies/il2/README.md` (885 B)
    - `studies/il2/config.toml` (26.5 KB)
    - `studies/il2/data.xlsx` (7.2 KB)
    - `studies/il2/mechanism.toml` (7.0 KB)
    - `studies/il2/priors_lognormal.toml` (2.8 KB)

## Data

```python
study.data.add("phospho", "raw/sites.txt", design="raw/design.tsv",
               baseline=0)  # intensities: against t = 0; data that start later: baseline="first"
```

```text
ptmcurve convert: sites.txt -> phospho.csv; rows dropped: none
  MaxQuant 0 intensities read as missing; values log2-transformed
data: phospho: 6 rows from sites.txt (min, log2_intensity)
```

```text
./studies/il2/data.xlsx
```

??? note "Wrote 5 files (12.7 KB)"

    - `studies/il2/data.xlsx` (7.9 KB)
    - `studies/il2/sources/phospho.csv` (2.8 KB)
    - `studies/il2/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2/sources/phospho.design.tsv` (284 B)
    - `studies/il2/sources/phospho.instrument.txt` (866 B)

```python
study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")
```

```text
data: protein: 6 rows from protein.csv (min, linear_fc)
```

```text
./studies/il2/data.xlsx
```

??? note "Wrote 1 file (8.2 KB)"

    - `studies/il2/data.xlsx` (8.2 KB)

```python
study.data.add("mrna", "raw/rna.csv", unit="h", values="linear_fc")
```

```text
data: mrna: 2 rows from rna.csv (h, linear_fc)
```

```text
./studies/il2/data.xlsx
```

??? note "Wrote 1 file (8.3 KB)"

    - `studies/il2/data.xlsx` (8.3 KB)

```python
study.data.add("conditions", "raw/conditions.csv")
```

```text
data: conditions: IL2 from conditions.csv
```

```text
./studies/il2/data.xlsx
```

??? note "Wrote 1 file (8.4 KB)"

    - `studies/il2/data.xlsx` (8.4 KB)

```python
study.data.plot()
```

![study.data.plot()](files/lines/08.png){ loading=lazy }

## What moves?

```python
study.curves.fit()
```

```text
3 rows: ok 3
written to ./studies/il2/.pktmodels/curves/id_map.csv
curves: ./studies/il2/results_ptmcurve/phospho
```

??? note "Wrote 12 files (968.2 KB)"

    - `studies/il2/.pktmodels/curves/entities.csv` (162 B)
    - `studies/il2/.pktmodels/curves/id_map.csv` (535 B)
    - `studies/il2/.pktmodels/steps.json` (294 B)
    - `studies/il2/results_ptmcurve/phospho/contrasts.csv` (2.6 KB)
    - `studies/il2/results_ptmcurve/phospho/curves.csv` (18.5 KB)
    - `studies/il2/results_ptmcurve/phospho/figures/curves.html` (860.4 KB)
    - `studies/il2/results_ptmcurve/phospho/figures/curves.pdf` (20.8 KB)
    - `studies/il2/results_ptmcurve/phospho/figures/curves.svg` (51.7 KB)
    - `studies/il2/results_ptmcurve/phospho/metadata.json` (8.5 KB)
    - `studies/il2/results_ptmcurve/phospho/observations.csv` (3.6 KB)
    - `studies/il2/results_ptmcurve/phospho/series.csv` (703 B)
    - `studies/il2/results_ptmcurve/phospho/stats.csv` (518 B)

```python
study.curves.plot(SITE)
```

```text
ids: 7 of 7 entities have a canonical id
```

![study.curves.plot(SITE)](files/lines/10.png){ loading=lazy }

??? note "Wrote 3 files (1.5 KB)"

    - `studies/il2/.pktmodels/steps.json` (691 B)
    - `studies/il2/ids.csv` (634 B)
    - `studies/il2/ids_input.csv` (181 B)

```python
study.curves.velocity.plot(SITE)
```

![study.curves.velocity.plot(SITE)](files/lines/11.png){ loading=lazy }

```python
study.curves.changing(q=0.05).table(top=20)
```

| site_id | condition | n_obs | n_distinct_times | d_resid | s2_resid | low_power | llr | p_llr | q_llr |
|---|---|---|---|---|---|---|---|---|---|
| P42229_Y694 | IL2 | 10 | 5 | 5 | 0.00045 | False | 4000 | 0.0001 | 0.0001 |
| P51692_Y699 | IL2 | 10 | 5 | 5 | 0.00045 | False | 2244 | 0.0001 | 0.0001 |
| P23458_Y1034 | IL2 | 10 | 5 | 5 | 0.00045 | False | 237.7 | 0.0001 | 0.0001 |

*first 10 of 15 columns*

[The whole table (3 × 15, CSV)](files/lines/12.csv)

## Who could cause it?

```python
study.network.build(predicted=True)
```

```text
network: ./studies/il2/network (7 nodes, 4 edges)
```

??? note "Wrote 5 files (12.3 KB)"

    - `studies/il2/.pktmodels/network/entities.csv` (181 B)
    - `studies/il2/.pktmodels/steps.json` (981 B)
    - `studies/il2/network/edges.parquet` (5.9 KB)
    - `studies/il2/network/manifest.json` (736 B)
    - `studies/il2/network/nodes.parquet` (4.6 KB)

```python
study.network.summary()
```

```text
<ptmweave.Network: 7 nodes, 4 edges, stand-in>
nodes: 4 proteins, 3 sites (7 from the input)
edges by type and source:
  enzyme->site     stand-in         2
  tf->gene         stand-in         2
unmapped input entities: 0
licences: stand-in: CC0-1.0
```

```python
study.network.regulators(SITE).table()
```

| source_id | target_id | edge_type | sign | score | evidence_class | source_db | db_version | reference | licence |
|---|---|---|---|---|---|---|---|---|---|
| P23458 | P42229-Y-694-phospho | enzyme->site | 1 | 1 | predicted | stand-in | 0 |  | CC0-1.0 |

[The whole table (1 × 10, CSV)](files/lines/15.csv)

```python
study.network.around(KINASE).plot()
```

![study.network.around(KINASE).plot()](files/lines/16.png){ loading=lazy }

## Who does cause it?

```python
study.kinases.fit()
```

??? note "Wrote 44 files (7.5 MB)"

    - `studies/il2/.pktmodels/steps.json` (1.2 KB)
    - `studies/il2/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2/results_kinopt/report.html` (2.5 KB)
    - `studies/il2/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2/results_kinopt/study/input1.csv` (574 B)

```python
study.kinases.activity.plot(top=10)
```

![study.kinases.activity.plot(top=10)](files/lines/18.png){ loading=lazy }

```python
study.kinases.contributions.plot(SITE)
```

![study.kinases.contributions.plot(SITE)](files/lines/19.png){ loading=lazy }

```python
study.kinases.knockouts.plot()
```

![study.kinases.knockouts.plot()](files/lines/20.png){ loading=lazy }

```python
study.kinases.fragile.table(top=10)
```

| protein | psite | n_kinases | n_missing_kinases | dominant_kinase | fragility | pred_auc_abs | pred_peak_abs | obs_auc_abs | obs_peak_abs |
|---|---|---|---|---|---|---|---|---|---|
| P42229 | Y_694 | 1 | 0 | P23458 | 1 | 1.257 | 1.319 | 2.56 | 3.023 |
| P51692 | Y_699 | 1 | 0 | P23458 | 1 | 1.257 | 1.319 | 2.012 | 2.293 |

*first 10 of 12 columns*

[The whole table (2 × 12, CSV)](files/lines/21.csv)

```python
study.tfs.fit()
```

??? note "Wrote 28 files (6.1 MB)"

    - `studies/il2/.pktmodels/steps.json` (1.4 KB)
    - `studies/il2/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2/results_tfopt/report.html` (9.5 KB)
    - `studies/il2/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2/results_tfopt/unresolved_entities.csv` (26 B)

```python
study.tfs.load.plot(top=10)
```

![study.tfs.load.plot(top=10)](files/lines/23.png){ loading=lazy }

```python
study.tfs.diagram.plot()
```

![study.tfs.diagram.plot()](files/lines/24.png){ loading=lazy }

## How does it work?

```python
study.model.explain()
```

```text
# distributive (mechanism.toml)

mRNA -> protein -> one form per modified site (distributive)

family label: distributive
sha256: 2791006bebe084b3e47903cc32e724091bb384529c36ee9b5e0e40070482aded
skeleton: mrna_protein (models/skeletons/mrna_protein.toml, sha256 90902c7f3c33)

## States of a protein

- mRNA R, then the forms: P and one form X_<site> per site, modified at that site only ([forms] sets = 'singletons')
- modification: phosphorylation (reaction kind 'phosphorylation', reverse 'dephosphorylation')

## Reactions

1. transcription (per protein): ∅ -> R, rate = {synth}; modifiers: regulators
2. mrna_decay (per protein): R -> ∅, rate = {B} * {R}
3. translation (per protein): ∅ -> P, rate = {C} * {R}; modifiers: R
4. protein_decay (per protein): P -> ∅, rate = {D} * {P}
5. phosphorylation (per site): P -> X, rate = {S} * {P}; modifiers: site_kinases
6. dephosphorylation (per site): X -> P, rate = {E} * {X}
7. phospho_decay (per site): X -> ∅, rate = ({D} + {Dp}) * {X}

## Parameters

id | per | SBML name | unit | bounds (lower .. upper) | value from | in θ
---|---|---|---|---|---|---
A_i | protein | A | per_min | B_i.lower * R_lo / if_else(tf_edges > 0, 1.0 + tf_scale.upper / 2.0, 1.0) .. B_i.upper * R_hi / if_else(tf_edges > 0, 1.0 / (1.0 + tf_scale.upper), 1.0) | start from the bound rule | yes
B_i | protein | B | per_min | k_min_rna .. k_max_rna | start from the bound rule | yes
C_i | protein | C | per_min | D_i.lower * P_lo / R_hi .. (D_i.upper + 1 * Dp_i.upper) * P_hi / R_lo | start from the bound rule | yes
D_i | protein | D | per_min | k_min_protein .. k_max_protein | start from the bound rule | yes
E_i | protein | E | per_min | k_min_phospho .. k_max_phospho | start from the bound rule | yes
c_k | kinase | ck | per_min | k_min_phospho .. if_else(var(kinase_drive) <= 0, 15, clip(0.1 / var(kinase_drive), 5, 15)) | start from the bound rule | yes
tf_scale | global | tf_scale | dimensionless | if_else(tf_density < 2, 0.5, 0.1) .. if_else(tf_density < 2, 5.0, 2.5) | start from the bound rule | yes
Dp_i | site | Dp | per_min | k_min_phospho .. k_max_phospho | start from the bound rule | yes
k_basal | site, where no_kinase | kb | per_min | k_min_phospho .. k_max_phospho | start from design_geomean | yes

## Layers and observables

- mrna (per protein): R, normalised as fold_change
- protein (per protein): sum(forms), normalised as fold_change
- phospho (per site): sum(forms_with_site), normalised as fold_change

## Inputs

- kinase_drive: the kinases' own data (kind 'data')

## Assignments

- K (per kinase) = {ck} * {drive}
- S (per site) = sum(site_kinases, ({w}) * {K})
- Ptotal (per protein) = sum(forms, {state})
- TFinput (per protein) = (sum(regulators, ({w}) * {driver})) / ({deg})
- q (per protein) = {TFinput} / (1 + abs({TFinput}))
- synth (per protein) = piecewise({A} * (1 + {tf_scale} * {q} / (1 + {q} + 0.000001)), geq({q}, 0), {A} / (1 + {tf_scale} * abs({q})))

## Experimental conditions

- from the input set: one condition, or the rows of its conditions table (data.conditions); a mechanism file declares none
```

```python
study.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml",
                fit_evaluations_per_parameter=500,  # runner options; the rivals reuse these settings
                sensitivity=True, sensitivity_by_observable=True)
```

```text
model: ./studies/il2/results
```

??? note "Wrote 261 files (11.2 MB)"

    - `studies/il2/.pktmodels/steps.json` (1.9 KB)
    - `studies/il2/results/S_rates_picked.csv` (397 B)
    - `studies/il2/results/S_rates_report.pdf` (27.0 KB)
    - `studies/il2/results/__main___20261224.log` (26.4 KB)
    - `studies/il2/results/artifacts/progress.jsonl` (10.8 KB)
    - `studies/il2/results/command.txt` (515 B)
    - `studies/il2/results/config_resolved.yaml` (11.5 KB)
    - `studies/il2/results/console.log` (26.4 KB)
    - `studies/il2/results/diagnostics/dense_kinase_drive.csv` (28.3 KB)
    - `studies/il2/results/diagnostics/dense_trajectories.csv` (157.3 KB)
    - `studies/il2/results/fitted_params_picked.json` (591 B)
    - `studies/il2/results/goodness_of_fit.png` (292.2 KB)
    - `studies/il2/results/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2/results/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2/results/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2/results/initial_conditions_y0.csv` (230 B)
    - `studies/il2/results/inputs/dataset_manifest.json` (3.9 KB)
    - `studies/il2/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2/results/insights/network/network_diagnostics_summary.json` (918 B)
    - `studies/il2/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2/results/insights/parameters/parameter_diagnostics_summary.json` (783 B)
    - `studies/il2/results/insights/parameters/parameter_distribution_A_i.png` (35.2 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_B_i.png` (34.0 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_C_i.png` (35.5 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_D_i.png` (32.5 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_Dp_i.png` (29.1 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_E_i.png` (32.1 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_c_k.png` (28.6 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_tf_scale.png` (28.5 KB)
    - `studies/il2/results/insights/parameters/physical_parameter_group_summary.csv` (864 B)
    - `studies/il2/results/insights/parameters/physical_parameters_tidy.csv` (855 B)
    - `studies/il2/results/insights/parameters/raw_theta_bound_flags.csv` (3.8 KB)
    - `studies/il2/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (944 B)
    - `studies/il2/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2/results/insights/trajectory_features/top_phospho_amplitudes.png` (25.9 KB)
    - `studies/il2/results/insights/trajectory_features/top_protein_amplitudes.png` (32.1 KB)
    - `studies/il2/results/insights/trajectory_features/top_rna_amplitudes.png` (29.1 KB)
    - `studies/il2/results/insights/trajectory_features/trajectory_feature_summary.json` (1.6 KB)
    - `studies/il2/results/insights/trajectory_features/trajectory_features.csv` (3.1 KB)
    - `studies/il2/results/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2/results/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2/results/logs/__main___20261224.log` (25.7 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.0 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (826 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.7 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.run.export_20261224.log` (1.9 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (935 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.4 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2/results/metadata.json` (62.4 KB)
    - `studies/il2/results/mode_metadata.json` (436 B)
    - `studies/il2/results/model/model.xml` (40.4 KB)
    - `studies/il2/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2/results/model_parameters_kinases.csv` (90 B)
    - `studies/il2/results/model_spec/fit.json` (931 B)
    - `studies/il2/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2/results/model_spec/lower.npy` (304 B)
    - `studies/il2/results/model_spec/multistart_solutions.npy` (480 B)
    - `studies/il2/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2/results/model_spec/spec.json` (15.7 KB)
    - `studies/il2/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2/results/model_spec/upper.npy` (304 B)
    - `studies/il2/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2/results/network_W_global.csv` (97 B)
    - `studies/il2/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2/results/network_tf_mat.csv` (91 B)
    - `studies/il2/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2/results/optimization/best_fit.csv` (758 B)
    - `studies/il2/results/optimization/frechet_selection.csv` (194 B)
    - `studies/il2/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2/results/parameter_provenance.csv` (899 B)
    - `studies/il2/results/parameter_status.csv` (3.3 KB)
    - `studies/il2/results/phoskintime.networkmodel.data.io_20261224.log` (5.9 KB)
    - `studies/il2/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (826 B)
    - `studies/il2/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.7 KB)
    - `studies/il2/results/phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `studies/il2/results/phoskintime.networkmodel.run.export_20261224.log` (1.9 KB)
    - `studies/il2/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (935 B)
    - `studies/il2/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.4 KB)
    - `studies/il2/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2/results/picked_objectives.json` (618 B)
    - `studies/il2/results/plots/S_rates_report.pdf` (27.0 KB)
    - `studies/il2/results/plots/goodness_of_fit.png` (292.2 KB)
    - `studies/il2/results/plots/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2/results/plots/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2/results/plots/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2/results/plots/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2/results/plots/residuals_analysis.png` (42.9 KB)
    - `studies/il2/results/plots/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2/results/priors_resolved.csv` (5.5 KB)
    - `studies/il2/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2/results/problem/petab_v1/model.xml` (47.8 KB)
    - `studies/il2/results/problem/petab_v1/observables.tsv` (690 B)
    - `studies/il2/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2/results/problem/petab_v2/model.xml` (47.8 KB)
    - `studies/il2/results/problem/petab_v2/observables.tsv` (716 B)
    - `studies/il2/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2/results/progress.jsonl` (16.7 KB)
    - `studies/il2/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2/results/residuals_analysis.png` (42.9 KB)
    - `studies/il2/results/residuals_table.csv` (3.4 KB)
    - `studies/il2/results/results.pkt.zip` (271.4 KB)
    - `studies/il2/results/scalar_objective.csv` (104 B)
    - `studies/il2/results/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2/results/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2/results/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2/results/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2/results/sensitivity_perturbations/cloud_P42229.png` (477.0 KB)
    - `studies/il2/results/sensitivity_perturbations/cloud_P51692.png` (475.6 KB)
    - `studies/il2/results/sensitivity_perturbations/cloud_Q9NSE2.png` (346.4 KB)
    - `studies/il2/results/sensitivity_trajectories.csv` (475 B)
    - `studies/il2/results/standards/phoskintime_model.omex` (48.5 KB)
    - `studies/il2/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2/results/standards/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `studies/il2/results/standards/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `studies/il2/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2/results/standards/phoskintime_model/equations.md` (17.1 KB)
    - `studies/il2/results/standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2/results/standards/phoskintime_model/model.xml` (41.2 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/model.xml` (41.5 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/observables.tsv` (676 B)
    - `studies/il2/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `studies/il2/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `studies/il2/results/standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `studies/il2/results/steady_state_summary/steady_state_S_all.csv` (46 B)
    - `studies/il2/results/steady_state_summary/steady_state_S_all_hist.png` (79.2 KB)
    - `studies/il2/results/steady_state_summary/steady_state_convergence.csv` (212 B)
    - `studies/il2/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (161 B)
    - `studies/il2/results/steady_state_summary/steady_state_dy_hist.png` (79.9 KB)
    - `studies/il2/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (119.4 KB)
    - `studies/il2/results/steady_state_summary/steady_state_kinase_drive.csv` (74 B)
    - `studies/il2/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2/results/steady_state_summary/steady_state_method.json` (268 B)
    - `studies/il2/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (161 B)
    - `studies/il2/results/steady_state_summary/steady_state_protein_summary.csv` (451 B)
    - `studies/il2/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2/results/steady_state_summary/steady_state_top_dy.csv` (326 B)
    - `studies/il2/results/steady_state_summary/steady_state_top_kinase_drive.png` (79.4 KB)
    - `studies/il2/results/steady_state_summary/steady_state_top_phos_fraction.png` (90.4 KB)
    - `studies/il2/results/study/config.toml` (27.6 KB)
    - `studies/il2/results/study/folder/README.md` (885 B)
    - `studies/il2/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2/results/study/folder/ids.csv` (634 B)
    - `studies/il2/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2/results/study/folder/mechanism.toml` (7.0 KB)
    - `studies/il2/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2/results/study/inputs/entities.csv` (261 B)
    - `studies/il2/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2/results/study/inputs/ms.csv` (871 B)
    - `studies/il2/results/study/inputs/rna.csv` (110 B)
    - `studies/il2/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2/results/study/study.json` (8.6 KB)
    - `studies/il2/results/tables/S_rates_picked.csv` (397 B)
    - `studies/il2/results/tables/fitted_params_picked.json` (591 B)
    - `studies/il2/results/tables/initial_conditions_y0.csv` (230 B)
    - `studies/il2/results/tables/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2/results/tables/mode_metadata.json` (436 B)
    - `studies/il2/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2/results/tables/model_parameters_kinases.csv` (90 B)
    - `studies/il2/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2/results/tables/network_W_global.csv` (97 B)
    - `studies/il2/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2/results/tables/picked_objectives.json` (618 B)
    - `studies/il2/results/tables/priors_resolved.csv` (5.5 KB)
    - `studies/il2/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2/results/tables/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2/results/tables/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2/results/tables/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2/results/tables/sensitivity_trajectories.csv` (475 B)
    - `studies/il2/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2/results/webapp/model/bundle.json` (163.9 KB)
    - `studies/il2/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2/results/webapp/model/models/default/model.json` (15.4 KB)
    - `studies/il2/results/webapp/model/models/default/model.wasm` (15.2 KB)
    - `studies/il2/results/webapp/model/models/default/model.xml` (76.8 KB)
    - `studies/il2/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2/results/webapp/sbml/model.xml` (70.8 KB)

```python
study.model.plot()
```

![study.model.plot()](files/lines/27.png){ loading=lazy }

```python
study.model.equations.save("il2_equations.md")
```

```text
SBML written to <tmp>/phoskintime_sbml_ez9w9elo/model.xml  model 
'phoskintime_distributive', 0.06 s
SBML written to <tmp>/phoskintime_verify_9z3gtsqv/model.xml  model 
'phoskintime_distributive', 0.01 s
{
  "source_directory": "./studies/il2/results",
  "source_fit": "./studies/il2/results/fitted_params_picked.json",
  "model": "networkmodel/distributive",
  "network": {
    "genes": 3,
    "kinases": 1,
    "sites": 2,
    "species": 9,
    "reactions": 18,
    "assignments": 15,
    "reaction_modifiers": 9
  },
  "rhs_comparison": {
    "tested_times": [
      0.0,
      2.5,
      5.0
    ],
    "max_abs_rhs_error": 5.551115123125783e-17,
    "reference": "roadrunner on the written SBML"
  },
  "fit_parameter_groups": [
    "A_i",
    "B_i",
    "C_i",
    "D_i",
    "Dp_i",
    "E_i",
    "c_k",
    "tf_scale"
  ],
  "SBML_validation": null,
  "transcription_modifier_edges": 4,
  "phosphorylation_modifier_edges": 2
}
SBML written to <tmp>/phoskintime-equations-w5xwjtp8/networkmodel_reactions.xml  
model 'phoskintime_distributive', 0.01 s
SBML: <tmp>/phoskintime-equations-w5xwjtp8/networkmodel_reactions.xml
Reactions: 18 | Species: 9
Manifest: <tmp>/phoskintime-equations-w5xwjtp8/networkmodel_sbml_manifest.json
```

```text
./.run/pktmodels/2026-12-24T22-30-40/il2_equations.md
```

??? note "Wrote 2 files (16.4 KB)"

    - `.run/pktmodels/.gitignore` (2 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2_equations.md` (16.4 KB)

```python
study.model.parameters.table()
```

| workflow | scenario | sample_id | name | group | label | protein | psite | kinase | value |
|---|---|---|---|---|---|---|---|---|---|
| networkmodel | fit | best | A_i[P42229] | A_i | None | P42229 | nan | nan | 0.01525 |
| networkmodel | fit | best | A_i[P51692] | A_i | None | P51692 | nan | nan | 0.01447 |
| networkmodel | fit | best | A_i[Q9NSE2] | A_i | None | Q9NSE2 | nan | nan | 0.1794 |
| networkmodel | fit | best | B_i[P42229] | B_i | None | P42229 | nan | nan | 0.02061 |
| networkmodel | fit | best | B_i[P51692] | B_i | None | P51692 | nan | nan | 0.02075 |
| networkmodel | fit | best | B_i[Q9NSE2] | B_i | None | Q9NSE2 | nan | nan | 0.04625 |
| networkmodel | fit | best | C_i[P42229] | C_i | None | P42229 | nan | nan | 0.008762 |
| networkmodel | fit | best | C_i[P51692] | C_i | None | P51692 | nan | nan | 0.008327 |
| networkmodel | fit | best | C_i[Q9NSE2] | C_i | None | Q9NSE2 | nan | nan | 0.02265 |
| networkmodel | fit | best | D_i[P42229] | D_i | None | P42229 | nan | nan | 0.001774 |

*first 10 of 462 rows; first 10 of 32 columns*

[The whole table (462 × 32, CSV)](files/lines/29.csv)

```python
study.model.sensitivity.plot(SITE)
```

![study.model.sensitivity.plot(SITE)](files/lines/30.png){ loading=lazy }

```python
study.model.steady_state.table()
```

| workflow | protein | condition | state | time | value | dydt_abs |
|---|---|---|---|---|---|---|
| networkmodel | P42229 | None | R | 2.016e+04 | 0.7398 | None |
| networkmodel | P42229 | None | P_unphos | 2.016e+04 | 0.3625 | None |
| networkmodel | P42229 | None | P_phos | 2.016e+04 | 1.654 | None |
| networkmodel | P42229 | None | P_total | 2.016e+04 | 2.016 | None |
| networkmodel | P51692 | None | R | 2.016e+04 | 0.6973 | None |
| networkmodel | P51692 | None | P_unphos | 2.016e+04 | 0.5694 | None |
| networkmodel | P51692 | None | P_phos | 2.016e+04 | 0.9682 | None |
| networkmodel | P51692 | None | P_total | 2.016e+04 | 1.538 | None |
| networkmodel | Q9NSE2 | None | R | 2.016e+04 | 3.552 | None |
| networkmodel | Q9NSE2 | None | P_unphos | 2.016e+04 | 2.848 | None |

*first 10 of 12 rows*

[The whole table (12 × 7, CSV)](files/lines/31.csv)

## Is there a better mechanism?

```python
rivals = study.rivals("sequential", "combinatorial", "saturation")
```

```text
rivals: sequential, combinatorial, saturation in ./studies/il2-rivals
```

??? note "Wrote 252 files (40.9 MB)"

    - `studies/il2-rivals/combinatorial/README.md` (885 B)
    - `studies/il2-rivals/combinatorial/config.toml` (26.5 KB)
    - `studies/il2-rivals/combinatorial/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/combinatorial/ids.csv` (634 B)
    - `studies/il2-rivals/combinatorial/ids_input.csv` (181 B)
    - `studies/il2-rivals/combinatorial/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/combinatorial/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/combinatorial/network/manifest.json` (736 B)
    - `studies/il2-rivals/combinatorial/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/combinatorial/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/report.html` (2.5 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/report.html` (9.5 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2-rivals/combinatorial/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/combinatorial/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/combinatorial/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/combinatorial/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/saturation/README.md` (885 B)
    - `studies/il2-rivals/saturation/config.toml` (26.5 KB)
    - `studies/il2-rivals/saturation/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/saturation/ids.csv` (634 B)
    - `studies/il2-rivals/saturation/ids_input.csv` (181 B)
    - `studies/il2-rivals/saturation/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/saturation/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/saturation/network/manifest.json` (736 B)
    - `studies/il2-rivals/saturation/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/saturation/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2-rivals/saturation/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2-rivals/saturation/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/report.html` (2.5 KB)
    - `studies/il2-rivals/saturation/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2-rivals/saturation/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2-rivals/saturation/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2-rivals/saturation/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2-rivals/saturation/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2-rivals/saturation/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2-rivals/saturation/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2-rivals/saturation/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2-rivals/saturation/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2-rivals/saturation/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2-rivals/saturation/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2-rivals/saturation/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2-rivals/saturation/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2-rivals/saturation/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2-rivals/saturation/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2-rivals/saturation/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2-rivals/saturation/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2-rivals/saturation/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2-rivals/saturation/results_tfopt/report.html` (9.5 KB)
    - `studies/il2-rivals/saturation/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2-rivals/saturation/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2-rivals/saturation/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2-rivals/saturation/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2-rivals/saturation/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2-rivals/saturation/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/saturation/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/saturation/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/saturation/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/sequential/README.md` (885 B)
    - `studies/il2-rivals/sequential/config.toml` (26.5 KB)
    - `studies/il2-rivals/sequential/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/sequential/ids.csv` (634 B)
    - `studies/il2-rivals/sequential/ids_input.csv` (181 B)
    - `studies/il2-rivals/sequential/mechanism.toml` (6.8 KB)
    - `studies/il2-rivals/sequential/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/sequential/network/manifest.json` (736 B)
    - `studies/il2-rivals/sequential/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/sequential/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2-rivals/sequential/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2-rivals/sequential/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/report.html` (2.5 KB)
    - `studies/il2-rivals/sequential/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2-rivals/sequential/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2-rivals/sequential/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2-rivals/sequential/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2-rivals/sequential/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2-rivals/sequential/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2-rivals/sequential/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2-rivals/sequential/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2-rivals/sequential/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2-rivals/sequential/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2-rivals/sequential/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2-rivals/sequential/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2-rivals/sequential/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2-rivals/sequential/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2-rivals/sequential/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2-rivals/sequential/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2-rivals/sequential/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2-rivals/sequential/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2-rivals/sequential/results_tfopt/report.html` (9.5 KB)
    - `studies/il2-rivals/sequential/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2-rivals/sequential/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2-rivals/sequential/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2-rivals/sequential/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2-rivals/sequential/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2-rivals/sequential/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/sequential/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/sequential/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/sequential/sources/phospho.instrument.txt` (866 B)

```python
rivals.fit()
```

```text
rival sequential: ./studies/il2-rivals/sequential/results
rival combinatorial: ./studies/il2-rivals/combinatorial/results
rival saturation: ./studies/il2-rivals/saturation/results
```

??? note "Wrote 783 files (33.2 MB)"

    - `studies/il2-rivals/combinatorial/.pktmodels/steps.json` (505 B)
    - `studies/il2-rivals/combinatorial/results/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/combinatorial/results/S_rates_report.pdf` (26.8 KB)
    - `studies/il2-rivals/combinatorial/results/__main___20261224.log` (26.7 KB)
    - `studies/il2-rivals/combinatorial/results/artifacts/progress.jsonl` (9.7 KB)
    - `studies/il2-rivals/combinatorial/results/command.txt` (557 B)
    - `studies/il2-rivals/combinatorial/results/config_resolved.yaml` (12.0 KB)
    - `studies/il2-rivals/combinatorial/results/console.log` (26.7 KB)
    - `studies/il2-rivals/combinatorial/results/diagnostics/dense_kinase_drive.csv` (28.2 KB)
    - `studies/il2-rivals/combinatorial/results/diagnostics/dense_trajectories.csv` (154.3 KB)
    - `studies/il2-rivals/combinatorial/results/fitted_params_picked.json` (582 B)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit.png` (239.8 KB)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit_Phosphorylation.png` (220.9 KB)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit_Protein.png` (179.2 KB)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit_RNA.png` (234.2 KB)
    - `studies/il2-rivals/combinatorial/results/initial_conditions_y0.csv` (373 B)
    - `studies/il2-rivals/combinatorial/results/inputs/dataset_manifest.json` (4.2 KB)
    - `studies/il2-rivals/combinatorial/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2-rivals/combinatorial/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2-rivals/combinatorial/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/network_diagnostics_summary.json` (1002 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2-rivals/combinatorial/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_diagnostics_summary.json` (867 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_A_i.png` (34.6 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_B_i.png` (34.9 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_C_i.png` (31.1 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_D_i.png` (32.4 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_Dp_i.png` (31.3 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_E_i.png` (32.2 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_c_k.png` (28.8 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_tf_scale.png` (28.4 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/physical_parameter_group_summary.csv` (842 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/physical_parameters_tidy.csv` (846 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/raw_theta_bound_flags.csv` (3.7 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (541 B)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_phospho_amplitudes.png` (30.3 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_protein_amplitudes.png` (32.2 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_rna_amplitudes.png` (29.2 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/trajectory_feature_summary.json` (1.7 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/trajectory_features.csv` (3.0 KB)
    - `studies/il2-rivals/combinatorial/results/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/combinatorial/results/kinase_activities_plot.png` (31.2 KB)
    - `studies/il2-rivals/combinatorial/results/logs/__main___20261224.log` (26.0 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (846 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (2.3 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.model.network_20261224.log` (545 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.run.export_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (998 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2-rivals/combinatorial/results/metadata.json` (63.7 KB)
    - `studies/il2-rivals/combinatorial/results/mode_metadata.json` (436 B)
    - `studies/il2-rivals/combinatorial/results/model/model.xml` (40.3 KB)
    - `studies/il2-rivals/combinatorial/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/combinatorial/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/combinatorial/results/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/fit.json` (925 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/lower.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/multistart_solutions.npy` (480 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/model_spec/spec.json` (15.9 KB)
    - `studies/il2-rivals/combinatorial/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/upper.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/combinatorial/results/network_W_global.csv` (97 B)
    - `studies/il2-rivals/combinatorial/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/combinatorial/results/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/combinatorial/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2-rivals/combinatorial/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2-rivals/combinatorial/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2-rivals/combinatorial/results/optimization/best_fit.csv` (756 B)
    - `studies/il2-rivals/combinatorial/results/optimization/frechet_selection.csv` (193 B)
    - `studies/il2-rivals/combinatorial/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/combinatorial/results/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.data.io_20261224.log` (6.4 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (846 B)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (2.3 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.model.network_20261224.log` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.run.export_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (998 B)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/picked_objectives.json` (611 B)
    - `studies/il2-rivals/combinatorial/results/plots/S_rates_report.pdf` (26.8 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit.png` (239.8 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit_Phosphorylation.png` (220.9 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit_Protein.png` (179.2 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit_RNA.png` (234.2 KB)
    - `studies/il2-rivals/combinatorial/results/plots/kinase_activities_plot.png` (31.2 KB)
    - `studies/il2-rivals/combinatorial/results/plots/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/combinatorial/results/plots/sensitivity_mu_star.png` (102.0 KB)
    - `studies/il2-rivals/combinatorial/results/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/model.xml` (47.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/observables.tsv` (678 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/model.xml` (47.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/observables.tsv` (704 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2-rivals/combinatorial/results/progress.jsonl` (15.6 KB)
    - `studies/il2-rivals/combinatorial/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/combinatorial/results/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/combinatorial/results/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/combinatorial/results/results.pkt.zip` (271.6 KB)
    - `studies/il2-rivals/combinatorial/results/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/combinatorial/results/sensitivity_indices.csv` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_mu_star.png` (102.0 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_parameter_bounds.csv` (1000 B)
    - `studies/il2-rivals/combinatorial/results/sensitivity_perturbations/cloud_P42229.png` (469.7 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_perturbations/cloud_P51692.png` (468.5 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_perturbations/cloud_Q9NSE2.png` (485.0 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_trajectories.csv` (473 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model.omex` (48.6 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/cellml/model.cellml` (28.3 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/equations.md` (17.0 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments.sedml` (31.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (263 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (264 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/model.xml` (41.1 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/model.xml` (41.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/observables.tsv` (664 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model_standards_report.json` (7.6 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_S_all.csv` (46 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_S_all_hist.png` (79.2 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_convergence.csv` (193 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (160 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_dy_hist.png` (69.5 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (121.8 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_kinase_drive.csv` (75 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_method.json` (270 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (160 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_protein_summary.csv` (446 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_dy.csv` (327 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_kinase_drive.png` (83.2 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_phos_fraction.png` (81.5 KB)
    - `studies/il2-rivals/combinatorial/results/study/config.toml` (27.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/README.md` (885 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/ids.csv` (634 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/entities.csv` (261 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/ms.csv` (871 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/rna.csv` (110 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2-rivals/combinatorial/results/study/study.json` (8.7 KB)
    - `studies/il2-rivals/combinatorial/results/tables/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/combinatorial/results/tables/fitted_params_picked.json` (582 B)
    - `studies/il2-rivals/combinatorial/results/tables/initial_conditions_y0.csv` (373 B)
    - `studies/il2-rivals/combinatorial/results/tables/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/combinatorial/results/tables/mode_metadata.json` (436 B)
    - `studies/il2-rivals/combinatorial/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/combinatorial/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/combinatorial/results/tables/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/combinatorial/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/combinatorial/results/tables/network_W_global.csv` (97 B)
    - `studies/il2-rivals/combinatorial/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/combinatorial/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/combinatorial/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/combinatorial/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/combinatorial/results/tables/picked_objectives.json` (611 B)
    - `studies/il2-rivals/combinatorial/results/tables/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/combinatorial/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/combinatorial/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/combinatorial/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_indices.csv` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_parameter_bounds.csv` (1000 B)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_trajectories.csv` (473 B)
    - `studies/il2-rivals/combinatorial/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/bundle.json` (163.7 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/model.json` (15.8 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/model.wasm` (15.3 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/model.xml` (77.3 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/model.xml` (71.3 KB)
    - `studies/il2-rivals/saturation/.pktmodels/steps.json` (502 B)
    - `studies/il2-rivals/saturation/results/S_rates_picked.csv` (387 B)
    - `studies/il2-rivals/saturation/results/S_rates_report.pdf` (26.7 KB)
    - `studies/il2-rivals/saturation/results/__main___20261224.log` (26.5 KB)
    - `studies/il2-rivals/saturation/results/artifacts/progress.jsonl` (8.7 KB)
    - `studies/il2-rivals/saturation/results/command.txt` (551 B)
    - `studies/il2-rivals/saturation/results/config_resolved.yaml` (11.9 KB)
    - `studies/il2-rivals/saturation/results/console.log` (26.5 KB)
    - `studies/il2-rivals/saturation/results/diagnostics/dense_kinase_drive.csv` (27.4 KB)
    - `studies/il2-rivals/saturation/results/diagnostics/dense_trajectories.csv` (156.2 KB)
    - `studies/il2-rivals/saturation/results/fitted_params_picked.json` (577 B)
    - `studies/il2-rivals/saturation/results/goodness_of_fit.png` (291.2 KB)
    - `studies/il2-rivals/saturation/results/goodness_of_fit_Phosphorylation.png` (254.3 KB)
    - `studies/il2-rivals/saturation/results/goodness_of_fit_Protein.png` (170.2 KB)
    - `studies/il2-rivals/saturation/results/goodness_of_fit_RNA.png` (238.4 KB)
    - `studies/il2-rivals/saturation/results/initial_conditions_y0.csv` (229 B)
    - `studies/il2-rivals/saturation/results/inputs/dataset_manifest.json` (4.1 KB)
    - `studies/il2-rivals/saturation/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2-rivals/saturation/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2-rivals/saturation/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2-rivals/saturation/results/insights/network/network_diagnostics_summary.json` (990 B)
    - `studies/il2-rivals/saturation/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2-rivals/saturation/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2-rivals/saturation/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2-rivals/saturation/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_diagnostics_summary.json` (855 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_A_i.png` (34.3 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_B_i.png` (33.9 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_C_i.png` (28.4 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_D_i.png` (29.0 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_Dp_i.png` (28.3 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_E_i.png` (32.2 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_c_k.png` (28.7 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_tf_scale.png` (28.4 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/physical_parameter_group_summary.csv` (836 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/physical_parameters_tidy.csv` (841 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/raw_theta_bound_flags.csv` (3.8 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (541 B)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_phospho_amplitudes.png` (30.4 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_protein_amplitudes.png` (32.3 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_rna_amplitudes.png` (29.0 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/trajectory_feature_summary.json` (1.7 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/trajectory_features.csv` (3.1 KB)
    - `studies/il2-rivals/saturation/results/kinase_activities_dynamic.csv` (27.4 KB)
    - `studies/il2-rivals/saturation/results/kinase_activities_plot.png` (34.2 KB)
    - `studies/il2-rivals/saturation/results/logs/__main___20261224.log` (25.8 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.1 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2-rivals/saturation/results/metadata.json` (63.5 KB)
    - `studies/il2-rivals/saturation/results/mode_metadata.json` (436 B)
    - `studies/il2-rivals/saturation/results/model/model.xml` (41.4 KB)
    - `studies/il2-rivals/saturation/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/saturation/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/saturation/results/model_parameters_kinases.csv` (89 B)
    - `studies/il2-rivals/saturation/results/model_spec/fit.json` (920 B)
    - `studies/il2-rivals/saturation/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2-rivals/saturation/results/model_spec/lower.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/multistart_solutions.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2-rivals/saturation/results/model_spec/spec.json` (15.9 KB)
    - `studies/il2-rivals/saturation/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/upper.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/saturation/results/network_W_global.csv` (97 B)
    - `studies/il2-rivals/saturation/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/saturation/results/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/saturation/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2-rivals/saturation/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2-rivals/saturation/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2-rivals/saturation/results/optimization/best_fit.csv` (764 B)
    - `studies/il2-rivals/saturation/results/optimization/frechet_selection.csv` (192 B)
    - `studies/il2-rivals/saturation/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2-rivals/saturation/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/saturation/results/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.data.io_20261224.log` (6.3 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2-rivals/saturation/results/picked_objectives.json` (606 B)
    - `studies/il2-rivals/saturation/results/plots/S_rates_report.pdf` (26.7 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit.png` (291.2 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit_Phosphorylation.png` (254.3 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit_Protein.png` (170.2 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit_RNA.png` (238.4 KB)
    - `studies/il2-rivals/saturation/results/plots/kinase_activities_plot.png` (34.2 KB)
    - `studies/il2-rivals/saturation/results/plots/residuals_analysis.png` (43.5 KB)
    - `studies/il2-rivals/saturation/results/plots/sensitivity_mu_star.png` (99.2 KB)
    - `studies/il2-rivals/saturation/results/priors_resolved.csv` (5.4 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/model.xml` (48.8 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/observables.tsv` (690 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/model.xml` (48.8 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/observables.tsv` (716 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2-rivals/saturation/results/progress.jsonl` (14.5 KB)
    - `studies/il2-rivals/saturation/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/saturation/results/residuals_analysis.png` (43.5 KB)
    - `studies/il2-rivals/saturation/results/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/saturation/results/results.pkt.zip` (271.6 KB)
    - `studies/il2-rivals/saturation/results/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/saturation/results/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_mu_star.png` (99.2 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_parameter_bounds.csv` (991 B)
    - `studies/il2-rivals/saturation/results/sensitivity_perturbations/cloud_P42229.png` (366.1 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_perturbations/cloud_P51692.png` (435.5 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_perturbations/cloud_Q9NSE2.png` (437.6 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_trajectories.csv` (472 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model.omex` (48.8 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/cellml/model.cellml` (29.3 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/cellml/model.rdf` (19.6 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/equations.md` (17.3 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (263 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (264 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/model.xml` (42.2 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/model.xml` (42.5 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/observables.tsv` (676 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.1 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.4 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_S_all.csv` (44 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_S_all_hist.png` (79.1 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_convergence.csv` (213 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (161 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_dy_hist.png` (69.9 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (118.6 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_kinase_drive.csv` (73 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_method.json` (267 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (161 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_protein_summary.csv` (452 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_dy.csv` (322 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_kinase_drive.png` (79.5 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_phos_fraction.png` (87.6 KB)
    - `studies/il2-rivals/saturation/results/study/config.toml` (27.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/README.md` (885 B)
    - `studies/il2-rivals/saturation/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2-rivals/saturation/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/saturation/results/study/folder/ids.csv` (634 B)
    - `studies/il2-rivals/saturation/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2-rivals/saturation/results/study/folder/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/saturation/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2-rivals/saturation/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/saturation/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/saturation/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2-rivals/saturation/results/study/inputs/entities.csv` (261 B)
    - `studies/il2-rivals/saturation/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2-rivals/saturation/results/study/inputs/ms.csv` (871 B)
    - `studies/il2-rivals/saturation/results/study/inputs/rna.csv` (110 B)
    - `studies/il2-rivals/saturation/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2-rivals/saturation/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2-rivals/saturation/results/study/study.json` (8.7 KB)
    - `studies/il2-rivals/saturation/results/tables/S_rates_picked.csv` (387 B)
    - `studies/il2-rivals/saturation/results/tables/fitted_params_picked.json` (577 B)
    - `studies/il2-rivals/saturation/results/tables/initial_conditions_y0.csv` (229 B)
    - `studies/il2-rivals/saturation/results/tables/kinase_activities_dynamic.csv` (27.4 KB)
    - `studies/il2-rivals/saturation/results/tables/mode_metadata.json` (436 B)
    - `studies/il2-rivals/saturation/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/saturation/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/saturation/results/tables/model_parameters_kinases.csv` (89 B)
    - `studies/il2-rivals/saturation/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/saturation/results/tables/network_W_global.csv` (97 B)
    - `studies/il2-rivals/saturation/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/saturation/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/saturation/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/saturation/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/saturation/results/tables/picked_objectives.json` (606 B)
    - `studies/il2-rivals/saturation/results/tables/priors_resolved.csv` (5.4 KB)
    - `studies/il2-rivals/saturation/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/saturation/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/saturation/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_parameter_bounds.csv` (991 B)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_trajectories.csv` (472 B)
    - `studies/il2-rivals/saturation/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/bundle.json` (184.3 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/model.json` (15.4 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/model.wasm` (15.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/model.xml` (65.5 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2-rivals/saturation/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2-rivals/saturation/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2-rivals/saturation/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2-rivals/saturation/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2-rivals/saturation/results/webapp/sbml/model.xml` (59.5 KB)
    - `studies/il2-rivals/sequential/.pktmodels/steps.json` (502 B)
    - `studies/il2-rivals/sequential/results/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/sequential/results/S_rates_report.pdf` (27.0 KB)
    - `studies/il2-rivals/sequential/results/__main___20261224.log` (26.8 KB)
    - `studies/il2-rivals/sequential/results/artifacts/progress.jsonl` (9.7 KB)
    - `studies/il2-rivals/sequential/results/command.txt` (551 B)
    - `studies/il2-rivals/sequential/results/config_resolved.yaml` (11.9 KB)
    - `studies/il2-rivals/sequential/results/console.log` (26.8 KB)
    - `studies/il2-rivals/sequential/results/diagnostics/dense_kinase_drive.csv` (28.3 KB)
    - `studies/il2-rivals/sequential/results/diagnostics/dense_trajectories.csv` (157.3 KB)
    - `studies/il2-rivals/sequential/results/fitted_params_picked.json` (591 B)
    - `studies/il2-rivals/sequential/results/goodness_of_fit.png` (292.2 KB)
    - `studies/il2-rivals/sequential/results/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2-rivals/sequential/results/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2-rivals/sequential/results/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2-rivals/sequential/results/initial_conditions_y0.csv` (230 B)
    - `studies/il2-rivals/sequential/results/inputs/dataset_manifest.json` (4.1 KB)
    - `studies/il2-rivals/sequential/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2-rivals/sequential/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2-rivals/sequential/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2-rivals/sequential/results/insights/network/network_diagnostics_summary.json` (990 B)
    - `studies/il2-rivals/sequential/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2-rivals/sequential/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2-rivals/sequential/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2-rivals/sequential/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_diagnostics_summary.json` (855 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_A_i.png` (35.2 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_B_i.png` (34.0 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_C_i.png` (35.5 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_D_i.png` (32.5 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_Dp_i.png` (29.1 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_E_i.png` (32.1 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_c_k.png` (28.6 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_tf_scale.png` (28.5 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/physical_parameter_group_summary.csv` (864 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/physical_parameters_tidy.csv` (855 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/raw_theta_bound_flags.csv` (3.8 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (944 B)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_phospho_amplitudes.png` (25.9 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_protein_amplitudes.png` (32.1 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_rna_amplitudes.png` (29.1 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/trajectory_feature_summary.json` (1.7 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/trajectory_features.csv` (3.1 KB)
    - `studies/il2-rivals/sequential/results/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/sequential/results/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2-rivals/sequential/results/logs/__main___20261224.log` (26.1 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.1 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2-rivals/sequential/results/metadata.json` (63.5 KB)
    - `studies/il2-rivals/sequential/results/mode_metadata.json` (436 B)
    - `studies/il2-rivals/sequential/results/model/model.xml` (40.4 KB)
    - `studies/il2-rivals/sequential/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/sequential/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/sequential/results/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/sequential/results/model_spec/fit.json` (931 B)
    - `studies/il2-rivals/sequential/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2-rivals/sequential/results/model_spec/lower.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_spec/multistart_solutions.npy` (480 B)
    - `studies/il2-rivals/sequential/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2-rivals/sequential/results/model_spec/spec.json` (15.8 KB)
    - `studies/il2-rivals/sequential/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_spec/upper.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/sequential/results/network_W_global.csv` (97 B)
    - `studies/il2-rivals/sequential/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/sequential/results/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/sequential/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2-rivals/sequential/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2-rivals/sequential/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2-rivals/sequential/results/optimization/best_fit.csv` (758 B)
    - `studies/il2-rivals/sequential/results/optimization/frechet_selection.csv` (194 B)
    - `studies/il2-rivals/sequential/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2-rivals/sequential/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/sequential/results/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.data.io_20261224.log` (6.3 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2-rivals/sequential/results/picked_objectives.json` (618 B)
    - `studies/il2-rivals/sequential/results/plots/S_rates_report.pdf` (27.0 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit.png` (292.2 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2-rivals/sequential/results/plots/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2-rivals/sequential/results/plots/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/sequential/results/plots/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2-rivals/sequential/results/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/model.xml` (47.8 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/observables.tsv` (690 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/model.xml` (47.8 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/observables.tsv` (716 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2-rivals/sequential/results/progress.jsonl` (15.6 KB)
    - `studies/il2-rivals/sequential/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/sequential/results/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/sequential/results/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/sequential/results/results.pkt.zip` (271.4 KB)
    - `studies/il2-rivals/sequential/results/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/sequential/results/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2-rivals/sequential/results/sensitivity_perturbations/cloud_P42229.png` (477.0 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_perturbations/cloud_P51692.png` (475.6 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_perturbations/cloud_Q9NSE2.png` (346.4 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_trajectories.csv` (475 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model.omex` (48.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/cellml/model.rdf` (19.6 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/equations.md` (17.1 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/model.xml` (41.2 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/model.xml` (41.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/observables.tsv` (676 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_S_all.csv` (46 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_S_all_hist.png` (79.2 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_convergence.csv` (212 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (161 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_dy_hist.png` (79.9 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (119.4 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_kinase_drive.csv` (74 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_method.json` (268 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (161 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_protein_summary.csv` (451 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_dy.csv` (326 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_kinase_drive.png` (79.4 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_phos_fraction.png` (90.4 KB)
    - `studies/il2-rivals/sequential/results/study/config.toml` (27.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/README.md` (885 B)
    - `studies/il2-rivals/sequential/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2-rivals/sequential/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/sequential/results/study/folder/ids.csv` (634 B)
    - `studies/il2-rivals/sequential/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2-rivals/sequential/results/study/folder/mechanism.toml` (6.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/sequential/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2-rivals/sequential/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/sequential/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/sequential/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2-rivals/sequential/results/study/inputs/entities.csv` (261 B)
    - `studies/il2-rivals/sequential/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2-rivals/sequential/results/study/inputs/ms.csv` (871 B)
    - `studies/il2-rivals/sequential/results/study/inputs/rna.csv` (110 B)
    - `studies/il2-rivals/sequential/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2-rivals/sequential/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2-rivals/sequential/results/study/study.json` (8.7 KB)
    - `studies/il2-rivals/sequential/results/tables/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/sequential/results/tables/fitted_params_picked.json` (591 B)
    - `studies/il2-rivals/sequential/results/tables/initial_conditions_y0.csv` (230 B)
    - `studies/il2-rivals/sequential/results/tables/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/sequential/results/tables/mode_metadata.json` (436 B)
    - `studies/il2-rivals/sequential/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/sequential/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/sequential/results/tables/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/sequential/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/sequential/results/tables/network_W_global.csv` (97 B)
    - `studies/il2-rivals/sequential/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/sequential/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/sequential/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/sequential/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/sequential/results/tables/picked_objectives.json` (618 B)
    - `studies/il2-rivals/sequential/results/tables/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/sequential/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/sequential/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/sequential/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_trajectories.csv` (475 B)
    - `studies/il2-rivals/sequential/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/bundle.json` (163.9 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/model.json` (15.4 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/model.wasm` (15.2 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/model.xml` (76.8 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2-rivals/sequential/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2-rivals/sequential/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2-rivals/sequential/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2-rivals/sequential/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2-rivals/sequential/results/webapp/sbml/model.xml` (70.8 KB)

```python
rivals.table()
```

| run | mechanism | conditions | n | k | nll | AIC | AICc | BIC | theta_hat |
|---|---|---|---|---|---|---|---|---|---|
| ./studies/il2/results | mechanism.toml | 1 | 38 | 21 | -117.7 | -193.4 | -135.7 | -159.1 | posterior mode (prior on) |
| ./studies/il2-rivals/sequential/results | mechanism.toml | 1 | 38 | 21 | -117.7 | -193.4 | -135.7 | -159.1 | posterior mode (prior on) |
| ./studies/il2-rivals/combinatorial/results | mechanism.toml | 1 | 38 | 21 | -113.2 | -184.4 | -126.6 | -150 | posterior mode (prior on) |
| ./studies/il2-rivals/saturation/results | mechanism.toml | 1 | 38 | 21 | -89.39 | -136.8 | -79.03 | -102.4 | posterior mode (prior on) |

*first 10 of 13 columns*

[The whole table (4 × 13, CSV)](files/lines/34.csv)

```python
rivals.plot(SITE)
```

![rivals.plot(SITE)](files/lines/35.png){ loading=lazy }

## What if?

```python
lab = study.model.lab
```

```python
lab.knockout(KINASE).plot(SITE)
```

![lab.knockout(KINASE).plot(SITE)](files/lines/37.png){ loading=lazy }

```python
lab.inhibit(KINASE, 0.8).plot(SITE)
```

![lab.inhibit(KINASE, 0.8).plot(SITE)](files/lines/38.png){ loading=lazy }

```python
lab.dose_response(KINASE).plot(SITE)
```

![lab.dose_response(KINASE).plot(SITE)](files/lines/39.png){ loading=lazy }

```python
lab.pulse(KINASE, off=30, tau=5).plot(SITE)
```

![lab.pulse(KINASE, off=30, tau=5).plot(SITE)](files/lines/40.png){ loading=lazy }

```python
lab.cut(KINASE, SITE).plot(SITE)
```

![lab.cut(KINASE, SITE).plot(SITE)](files/lines/41.png){ loading=lazy }

## What to measure next, and what does the model miss?

```python
lab.next_experiment().table()
```

| design | description | rank | delta_log_det | flat_min_eigenvalue | two_sided | times | status |
|---|---|---|---|---|---|---|---|
| D1 | D1 | 12 | 0.7329 | 0.03318 | 11 | [2.5, 8.660254] | ok |
| D2 | D2 | 12 | 18.28 | 0.1765 | 11 | [120.0, 240.0] | ok |
| D3 | D3 | 12 | 0 | 0.03316 | 11 | None | ok |
| D4 | D4 | 12 | 3.338 | 0.07695 | 11 | None | ok |
| D5 | knock-down A_i × 0.5: A_i[P51692] | 12 | 15.09 | 0.1765 | 11 | None | ok |
| D6 | replicates (σ/√2) | 12 | 6.819 | 0.0655 | 11 | None | ok |

[The whole table (6 × 8, CSV)](files/lines/42.csv)

??? note "Wrote 3 files (367.1 KB)"

    - `studies/il2/results/analysis/design/experiment_design_report.md` (2.4 KB)
    - `studies/il2/results/analysis/design/record.json` (1.1 KB)
    - `studies/il2/results/analysis/design/results/experiment_design.json` (363.6 KB)

```python
study.gaps.fit()
```

```text
gaps: ./studies/il2/results_ude/result
```

??? note "Wrote 15 files (79.2 KB)"

    - `studies/il2/.pktmodels/steps.json` (2.2 KB)
    - `studies/il2/results_ude/result/correction.eqx` (16.1 KB)
    - `studies/il2/results_ude/result/history.tsv` (1.3 KB)
    - `studies/il2/results_ude/result/predictions.tsv` (3.5 KB)
    - `studies/il2/results_ude/result/reactions.tsv` (2.2 KB)
    - `studies/il2/results_ude/result/settings.json` (969 B)
    - `studies/il2/results_ude/result/summary.json` (182 B)
    - `studies/il2/results_ude/results/petab/conditions.tsv` (15 B)
    - `studies/il2/results_ude/results/petab/measurements.tsv` (1.8 KB)
    - `studies/il2/results_ude/results/petab/model.xml` (41.5 KB)
    - `studies/il2/results_ude/results/petab/observables.tsv` (650 B)
    - `studies/il2/results_ude/results/petab/parameters.tsv` (4.4 KB)
    - `studies/il2/results_ude/results/petab/phoskintime_reference.json` (1.4 KB)
    - `studies/il2/results_ude/results/petab/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2/results_ude/results/petab/problem.yaml` (199 B)

```python
study.gaps.plot(top=10)
```

![study.gaps.plot(top=10)](files/lines/44.png){ loading=lazy }

## Show it, share it

```python
study.report("il2.html")
```

```text
report: ./.run/pktmodels/2026-12-24T22-30-40/il2.html
```

??? note "Wrote 1 file (2.7 MB)"

    - `.run/pktmodels/2026-12-24T22-30-40/il2.html` (2.7 MB)

```python
study.export("il2/")
```

```text
SBML written to <tmp>/phoskintime_sbml_g0quuqtj/model.xml  model 
'phoskintime_distributive', 0.01 s
SBML written to <tmp>/phoskintime_sbml_f4mkspw9/model.xml  model 
'phoskintime_distributive', 0.01 s
SBML written to <tmp>/phoskintime_verify_md60_gyj/model.xml  model 
'phoskintime_distributive', 0.01 s
SBML written to <tmp>/phoskintime_sbml_ephd97hd/model.xml  model 
'phoskintime_distributive', 0.01 s
SBML written to <tmp>/tmp4ho3sj4h/v1/model.xml  model 'phoskintime_distributive',
0.01 s
SBML written to 
./.run/pktmodels/2026-12-24T22-30
-40/il2/model/phoskintime_model/model.xml  model 'phoskintime_distributive', 
0.01 s
report: ./.run/pktmodels/2026-12-24T22-30-40/il2/report.html
export: ./.run/pktmodels/2026-12-24T22-30-40/il2
```

??? note "Wrote 48 files (3.9 MB)"

    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/01_data_coverage.pdf` (20.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/02_curves.pdf` (15.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/03_velocity.pdf` (16.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/06_network_around_JAK1__depth_1.pdf` (13.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/07_kinase_activity.pdf` (13.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/08_kinase_contributions.pdf` (14.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/09_kinase_knockouts.pdf` (19.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/11_TF_load.pdf` (12.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/12_TF_diagram.pdf` (577.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/13_model_fit.pdf` (17.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/15_sensitivity.pdf` (10.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/18_rivals_STAT5A_Y694.pdf` (11.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/19_knockout_JAK1.pdf` (15.1 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/20_inhibit_JAK1_0_8.pdf` (15.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/21_dose_response_JAK1.pdf` (16.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/22_pulse_JAK1_off_30_tau_5.pdf` (16.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/23_cut_JAK1____STAT5A_Y694.pdf` (15.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/25_model_gaps.pdf` (14.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model.omex` (48.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/README.md` (7.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/equations.md` (17.1 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments.sedml` (31.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/model.xml` (41.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/model.xml` (41.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/observables.tsv` (676 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/problem.yaml` (195 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model_standards_report.json` (7.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/report.html` (2.7 MB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/04_series_changing__q_mod_f____0_05.csv` (518 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/05_regulators_of_STAT5A_Y694.csv` (172 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/10_fragile_targets.csv` (423 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/14_parameters.csv` (49.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/16_steady_state.csv` (835 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/17_rivals.csv` (1.1 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/24_next_experiment.csv` (478 B)

```python
study.bundle()
```

```text
./.run/pktmodels/2026-12-24T22-30-40/results.pkt
```

??? note "Wrote 65 files (603.0 KB)"

    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/arrays/matrix_W_site_kinase.npy` (144 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/arrays/matrix_tf_target_tf.npy` (144 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/manifest.json` (37.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/conditions.tsv` (15 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/measurements.tsv` (1.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/model.xml` (47.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/observables.tsv` (690 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/parameters.tsv` (3.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/phoskintime_reference.json` (1.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/phoskintime_reference.tsv` (2.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/problem.yaml` (199 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/measurements.tsv` (1.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/model.xml` (47.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/observables.tsv` (716 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/parameters.tsv` (2.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/problem.yaml` (195 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/command.txt` (515 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/config_resolved.yaml` (11.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/console.log` (26.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/fitted_params_picked.json` (591 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/00_kinase_net.csv` (64 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/01_tf_net.csv` (42 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/02_ms.csv` (871 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/03_rna.csv` (110 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/04_results_kinopt.kinopt.zip` (75.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/05_results_tfopt.tfopt.zip` (87.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/06_conditions.csv` (102 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/metadata.json` (62.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/mode_metadata.json` (436 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/model/model.xml` (40.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/parameter_status.csv` (3.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/priors_resolved.csv` (5.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/config.toml` (27.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/README.md` (885 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/config.toml` (26.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/data.xlsx` (8.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/ids.csv` (634 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/ids_input.csv` (181 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/mechanism.toml` (7.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/network/edges.parquet` (5.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/network/manifest.json` (736 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/network/nodes.parquet` (4.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/priors_lognormal.toml` (2.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.csv` (2.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.design.tsv` (284 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.instrument.txt` (866 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/conditions.csv` (102 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/entities.csv` (261 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/kinase_net.csv` (64 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/ms.csv` (871 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/rna.csv` (110 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/tf_net.csv` (42 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/tf_signs.csv` (101 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/study.json` (8.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/kinase_activity.parquet` (7.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/matrix_labels.parquet` (1.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/metrics.parquet` (2.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/multistart.parquet` (2.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/parameter_provenance.parquet` (4.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/parameters.parquet` (9.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/sensitivity.parquet` (3.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/state_index.parquet` (1.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/steady_state.parquet` (2.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/trajectories.parquet` (4.1 KB)

```python
study.explore()
```

```text
explore: its first page, with the experiment dialog open, on the fitted run
```

## The report

`study.report("il2.html")` writes one self-contained page; here it is as written ([open it alone](files/report/il2.html)).

<iframe src="files/report/il2.html" title="the report" loading="lazy" style="width:100%; height:900px; border:1px solid #ccc"></iframe>

??? note "The equations (`study.model.equations.save(\"il2_equations.md\")`)"

    # PhosKinTime network model (distributive)

    Model `phoskintime_distributive`, SBML Level 3 Version 1, read from networkmodel\_reactions.xml, written by sbmlode 0.3.4.

    Kinase drive: PCHIP through the measured points; after the last knot: hold.

    Initial state per layer (initial\_condition\_policy per\_layer): 3 species without a measurement at the first time start at their steady state (initial assignments).

    Exported from fitted PhosKinTime networkmodel (MODEL=0 distributive); reactions from the mechanism file mechanism.toml (distributive, PTM phosphorylation, sha256 2791006bebe0).

    Every reaction and modifier is explicit for reaction graph visualization.

    Fitted physical parameters are read from fitted\_params\_picked.json.

    Kinase inputs: the PCHIP drive through the observed kinase fold changes, times the fitted gains c\_k.

    TF input uses TF @ P\_vec with degree normalization; a TF that is a kinase enters with its kinase drive.

    States and time are dimensionless in this SBML representation (fit uses normalized fold changes).

    Do not reinterpret experimental kinase abundance proxies as measured catalytic activities.

    Units: time in min; amounts, the substance unit and every state are dimensionless fold changes; rate constants in 1/min.

    Kinase drive K: PCHIP (Fritsch-Carlson) through the kinase knots, written per interval in the normalised time s = (t - t\_i)/h\_i; kinase activity Kt = c\_k \* K.

    KNOWN\_ISSUES V33: a TF that is also a kinase enters the TF input with its activity c\_k \* K (1/min), summed with the dimensionless total protein of the other TFs, exactly as the fit's right-hand side does.

    Licence of this model file: CC-BY-4.0.

    Generated by PhosKinTime 0.8.0 (commit unknown).

    Built with sbmlutils (model creation), pymetadata (annotations) and libSBML 5.22.0. Cite: König, M. (2026). sbmlutils: Python utilities for SBML (version 0.28.0). https://doi.org/10.5281/zenodo.25436874. all versions: https://doi.org/10.5281/zenodo.597149. König, M. (2026). pymetadata are python utilities for working with metadata (version 0.10.0). https://doi.org/10.5281/zenodo.25068557. all versions: https://doi.org/10.5281/zenodo.5308801. Bergmann F, Hucka M, Beber ME, et al. python-libsbml (version 5.22.0). https://doi.org/10.5281/zenodo.24744585. all versions: https://doi.org/10.5281/zenodo.3975546.

    ## Units

    | Time | Substance | Extent | Volume | Area | Length |
    | --- | --- | --- | --- | --- | --- |
    | min | \- | \- | \- | \- | \- |

    ## Compartments

    | Symbol | Id | Name | Size | Unit | Constant |
    | --- | --- | --- | --- | --- | :---: |
    | $\mathrm{cell}$ | `cell` | cell (fold-change model, unit volume) | $1$ | \- | ✓ |

    ## Species

    | Symbol | Id | Name | Compartment | Value | Unit | Properties |
    | --- | --- | --- | --- | --- | --- | --- |
    | $K_{\mathrm{P23458}}$ | `K_P23458` | kinase drive P23458 | $\mathrm{cell}$ |  | \- | amount, boundary |
    | $R_{\mathrm{P42229}}$ | `R_P42229` |  | $\mathrm{cell}$ | $1$ | \- | amount |
    | $P_{\mathrm{P42229}}$ | `P_P42229` |  | $\mathrm{cell}$ | $0.7$ | \- | amount |
    | $X_{\mathrm{P42229\_Y\_694}}$ | `X_P42229_Y_694` |  | $\mathrm{cell}$ | $0.3$ | \- | amount |
    | $R_{\mathrm{P51692}}$ | `R_P51692` |  | $\mathrm{cell}$ | $1$ | \- | amount |
    | $P_{\mathrm{P51692}}$ | `P_P51692` |  | $\mathrm{cell}$ | $0.7$ | \- | amount |
    | $X_{\mathrm{P51692\_Y\_699}}$ | `X_P51692_Y_699` |  | $\mathrm{cell}$ | $0.3$ | \- | amount |
    | $R_{\mathrm{Q9NSE2}}$ | `R_Q9NSE2` |  | $\mathrm{cell}$ | $1$ | \- | amount |
    | $P_{\mathrm{Q9NSE2}}$ | `P_Q9NSE2` |  | $\mathrm{cell}$ | $1$ | \- | amount |

    ## Parameters

    | Symbol | Id | Name | Value | Unit | Constant |
    | --- | --- | --- | --- | --- | :---: |
    | $\mathrm{ck}_{\mathrm{P23458}}$ | `ck_P23458` |  | $0.06606951693848237$ | 1/min | ✓ |
    | $A_{\mathrm{P42229}}$ | `A_P42229` |  | $0.015248196392173882$ | 1/min | ✓ |
    | $B_{\mathrm{P42229}}$ | `B_P42229` |  | $0.020612580184228405$ | 1/min | ✓ |
    | $C_{\mathrm{P42229}}$ | `C_P42229` |  | $0.008761887725874011$ | 1/min | ✓ |
    | $D_{\mathrm{P42229}}$ | `D_P42229` |  | $0.0017741149894985207$ | 1/min | ✓ |
    | $E_{\mathrm{P42229}}$ | `E_P42229` |  | $0.010951100898213828$ | 1/min | ✓ |
    | $\mathrm{Dp}_{\mathrm{P42229\_Y\_694}}$ | `Dp_P42229_Y_694` |  | $0.0017560199451853436$ | 1/min | ✓ |
    | $\mathrm{Ptotal}_{\mathrm{P42229}}$ | `Ptotal_P42229` |  |  | \- |  |
    | $\mathrm{TFinput}_{\mathrm{P42229}}$ | `TFinput_P42229` |  |  | \- |  |
    | $q_{\mathrm{P42229}}$ | `q_P42229` |  |  | \- |  |
    | $\mathrm{synth}_{\mathrm{P42229}}$ | `synth_P42229` |  |  | 1/min |  |
    | $A_{\mathrm{P51692}}$ | `A_P51692` |  | $0.01446587693336487$ | 1/min | ✓ |
    | $B_{\mathrm{P51692}}$ | `B_P51692` |  | $0.020746353508868755$ | 1/min | ✓ |
    | $C_{\mathrm{P51692}}$ | `C_P51692` |  | $0.008326928886995164$ | 1/min | ✓ |
    | $D_{\mathrm{P51692}}$ | `D_P51692` |  | $0.0026697201606214536$ | 1/min | ✓ |
    | $E_{\mathrm{P51692}}$ | `E_P51692` |  | $0.03443028056878851$ | 1/min | ✓ |
    | $\mathrm{Dp}_{\mathrm{P51692\_Y\_699}}$ | `Dp_P51692_Y_699` |  | $0.001756897973229567$ | 1/min | ✓ |
    | $\mathrm{Ptotal}_{\mathrm{P51692}}$ | `Ptotal_P51692` |  |  | \- |  |
    | $\mathrm{TFinput}_{\mathrm{P51692}}$ | `TFinput_P51692` |  |  | \- |  |
    | $q_{\mathrm{P51692}}$ | `q_P51692` |  |  | \- |  |
    | $\mathrm{synth}_{\mathrm{P51692}}$ | `synth_P51692` |  |  | 1/min |  |
    | $A_{\mathrm{Q9NSE2}}$ | `A_Q9NSE2` |  | $0.17937699315483693$ | 1/min | ✓ |
    | $B_{\mathrm{Q9NSE2}}$ | `B_Q9NSE2` |  | $0.04624523696623182$ | 1/min | ✓ |
    | $C_{\mathrm{Q9NSE2}}$ | `C_Q9NSE2` |  | $0.022654150060766806$ | 1/min | ✓ |
    | $D_{\mathrm{Q9NSE2}}$ | `D_Q9NSE2` |  | $0.028251617396610463$ | 1/min | ✓ |
    | $E_{\mathrm{Q9NSE2}}$ | `E_Q9NSE2` |  | $1$ | 1/min | ✓ |
    | $\mathrm{Ptotal}_{\mathrm{Q9NSE2}}$ | `Ptotal_Q9NSE2` |  |  | \- |  |
    | $\mathrm{TFinput}_{\mathrm{Q9NSE2}}$ | `TFinput_Q9NSE2` |  |  | \- |  |
    | $q_{\mathrm{Q9NSE2}}$ | `q_Q9NSE2` |  |  | \- |  |
    | $\mathrm{synth}_{\mathrm{Q9NSE2}}$ | `synth_Q9NSE2` |  |  | 1/min |  |
    | $\mathrm{tf}_{\mathrm{scale}}$ | `tf_scale` |  | $0.6561626506181537$ | \- | ✓ |
    | $S_{\mathrm{P42229\_Y\_694}}$ | `S_P42229_Y_694` |  |  | 1/min |  |
    | $S_{\mathrm{P51692\_Y\_699}}$ | `S_P51692_Y_699` |  |  | 1/min |  |
    | $\mathrm{Kt}_{\mathrm{P23458}}$ | `Kt_P23458` | kinase activity P23458 |  | 1/min |  |

    ## Initial assignments and assignment rules

    The initial assignments set the values at $t = 0$:

    $$
    \begin{aligned}
    P_{\mathrm{Q9NSE2}} &= \frac{C_{\mathrm{Q9NSE2}} \cdot R_{\mathrm{Q9NSE2}}}{D_{\mathrm{Q9NSE2}}} \\[1ex]
    R_{\mathrm{P42229}} &= \frac{\mathrm{synth}_{\mathrm{P42229}}}{B_{\mathrm{P42229}}} \\[1ex]
    R_{\mathrm{P51692}} &= \frac{\mathrm{synth}_{\mathrm{P51692}}}{B_{\mathrm{P51692}}}
    \end{aligned}
    $$

    The assignment rules hold at every time $t$:

    $$
    \begin{aligned}
    K_{\mathrm{P23458}} &= \begin{cases} 1 & \text{if } t < 0 \\ 1 + 0 \cdot \frac{t - 0}{5} + 0 \cdot \mathopen{}\left(\frac{t - 0}{5}\right)^{2} + 0 \cdot \mathopen{}\left(\frac{t - 0}{5}\right)^{3} & \text{if } t < 5 \\ 1 + 0 \cdot \frac{t - 5}{10} + 0 \cdot \mathopen{}\left(\frac{t - 5}{10}\right)^{2} + 0 \cdot \mathopen{}\left(\frac{t - 5}{10}\right)^{3} & \text{if } t < 15 \\ 1 + 0 \cdot \frac{t - 15}{15} + 0 \cdot \mathopen{}\left(\frac{t - 15}{15}\right)^{2} + 0 \cdot \mathopen{}\left(\frac{t - 15}{15}\right)^{3} & \text{if } t < 30 \\ 1 + 0 \cdot \frac{t - 30}{30} + 0 \cdot \mathopen{}\left(\frac{t - 30}{30}\right)^{2} + 0 \cdot \mathopen{}\left(\frac{t - 30}{30}\right)^{3} & \text{if } t \leq 60 \\ 1 & \text{otherwise} \end{cases} \\[1ex]
    \mathrm{Kt}_{\mathrm{P23458}} &= \mathrm{ck}_{\mathrm{P23458}} \cdot K_{\mathrm{P23458}} \\[1ex]
    S_{\mathrm{P42229\_Y\_694}} &= 1 \cdot \mathrm{Kt}_{\mathrm{P23458}} \\[1ex]
    S_{\mathrm{P51692\_Y\_699}} &= 1 \cdot \mathrm{Kt}_{\mathrm{P23458}} \\[1ex]
    \mathrm{Ptotal}_{\mathrm{P42229}} &= P_{\mathrm{P42229}} + X_{\mathrm{P42229\_Y\_694}} \\[1ex]
    \mathrm{TFinput}_{\mathrm{P42229}} &= \frac{0}{1} \\[1ex]
    q_{\mathrm{P42229}} &= \frac{\mathrm{TFinput}_{\mathrm{P42229}}}{1 + \mathopen{}\left| \mathrm{TFinput}_{\mathrm{P42229}} \right|} \\[1ex]
    \mathrm{synth}_{\mathrm{P42229}} &= \begin{cases} A_{\mathrm{P42229}} \cdot \mathopen{}\left(1 + \frac{\mathrm{tf}_{\mathrm{scale}} \cdot q_{\mathrm{P42229}}}{1 + q_{\mathrm{P42229}} + 10^{-6}}\right) & \text{if } q_{\mathrm{P42229}} \geq 0 \\ \frac{A_{\mathrm{P42229}}}{1 + \mathrm{tf}_{\mathrm{scale}} \cdot \mathopen{}\left| q_{\mathrm{P42229}} \right|} & \text{otherwise} \end{cases} \\[1ex]
    \mathrm{Ptotal}_{\mathrm{P51692}} &= P_{\mathrm{P51692}} + X_{\mathrm{P51692\_Y\_699}} \\[1ex]
    \mathrm{TFinput}_{\mathrm{P51692}} &= \frac{0}{1} \\[1ex]
    q_{\mathrm{P51692}} &= \frac{\mathrm{TFinput}_{\mathrm{P51692}}}{1 + \mathopen{}\left| \mathrm{TFinput}_{\mathrm{P51692}} \right|} \\[1ex]
    \mathrm{synth}_{\mathrm{P51692}} &= \begin{cases} A_{\mathrm{P51692}} \cdot \mathopen{}\left(1 + \frac{\mathrm{tf}_{\mathrm{scale}} \cdot q_{\mathrm{P51692}}}{1 + q_{\mathrm{P51692}} + 10^{-6}}\right) & \text{if } q_{\mathrm{P51692}} \geq 0 \\ \frac{A_{\mathrm{P51692}}}{1 + \mathrm{tf}_{\mathrm{scale}} \cdot \mathopen{}\left| q_{\mathrm{P51692}} \right|} & \text{otherwise} \end{cases} \\[1ex]
    \mathrm{Ptotal}_{\mathrm{Q9NSE2}} &= P_{\mathrm{Q9NSE2}} \\[1ex]
    \mathrm{TFinput}_{\mathrm{Q9NSE2}} &= \frac{-1.65086005164249 \cdot \mathrm{Ptotal}_{\mathrm{P42229}} + 1.79885326447667 \cdot \mathrm{Ptotal}_{\mathrm{P51692}}}{3.44971331611917} \\[1ex]
    q_{\mathrm{Q9NSE2}} &= \frac{\mathrm{TFinput}_{\mathrm{Q9NSE2}}}{1 + \mathopen{}\left| \mathrm{TFinput}_{\mathrm{Q9NSE2}} \right|} \\[1ex]
    \mathrm{synth}_{\mathrm{Q9NSE2}} &= \begin{cases} A_{\mathrm{Q9NSE2}} \cdot \mathopen{}\left(1 + \frac{\mathrm{tf}_{\mathrm{scale}} \cdot q_{\mathrm{Q9NSE2}}}{1 + q_{\mathrm{Q9NSE2}} + 10^{-6}}\right) & \text{if } q_{\mathrm{Q9NSE2}} \geq 0 \\ \frac{A_{\mathrm{Q9NSE2}}}{1 + \mathrm{tf}_{\mathrm{scale}} \cdot \mathopen{}\left| q_{\mathrm{Q9NSE2}} \right|} & \text{otherwise} \end{cases}
    \end{aligned}
    $$

    ## Reactions

    | Rate | Id | Name | Equation | Modifiers |
    | --- | --- | --- | --- | --- |
    | $v_{\mathrm{rx\_transcription\_P42229}}$ | `rx_transcription_P42229` | transcription P42229 | $\varnothing \longrightarrow R_{\mathrm{P42229}}$ |  |
    | $v_{\mathrm{rx\_mrna\_decay\_P42229}}$ | `rx_mrna_decay_P42229` | mrna\_decay P42229 | $R_{\mathrm{P42229}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_translation\_P42229}}$ | `rx_translation_P42229` | translation P42229 | $\varnothing \longrightarrow P_{\mathrm{P42229}}$ | $R_{\mathrm{P42229}}$ |
    | $v_{\mathrm{rx\_protein\_decay\_P42229}}$ | `rx_protein_decay_P42229` | protein\_decay P42229 | $P_{\mathrm{P42229}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_phosphorylation\_P42229\_Y\_694}}$ | `rx_phosphorylation_P42229_Y_694` | phosphorylation P42229\_Y\_694 | $P_{\mathrm{P42229}} \longrightarrow X_{\mathrm{P42229\_Y\_694}}$ | $K_{\mathrm{P23458}}$ |
    | $v_{\mathrm{rx\_dephosphorylation\_P42229\_Y\_694}}$ | `rx_dephosphorylation_P42229_Y_694` | dephosphorylation P42229\_Y\_694 | $X_{\mathrm{P42229\_Y\_694}} \longrightarrow P_{\mathrm{P42229}}$ |  |
    | $v_{\mathrm{rx\_phospho\_decay\_P42229\_Y\_694}}$ | `rx_phospho_decay_P42229_Y_694` | phospho\_decay P42229\_Y\_694 | $X_{\mathrm{P42229\_Y\_694}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_transcription\_P51692}}$ | `rx_transcription_P51692` | transcription P51692 | $\varnothing \longrightarrow R_{\mathrm{P51692}}$ |  |
    | $v_{\mathrm{rx\_mrna\_decay\_P51692}}$ | `rx_mrna_decay_P51692` | mrna\_decay P51692 | $R_{\mathrm{P51692}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_translation\_P51692}}$ | `rx_translation_P51692` | translation P51692 | $\varnothing \longrightarrow P_{\mathrm{P51692}}$ | $R_{\mathrm{P51692}}$ |
    | $v_{\mathrm{rx\_protein\_decay\_P51692}}$ | `rx_protein_decay_P51692` | protein\_decay P51692 | $P_{\mathrm{P51692}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_phosphorylation\_P51692\_Y\_699}}$ | `rx_phosphorylation_P51692_Y_699` | phosphorylation P51692\_Y\_699 | $P_{\mathrm{P51692}} \longrightarrow X_{\mathrm{P51692\_Y\_699}}$ | $K_{\mathrm{P23458}}$ |
    | $v_{\mathrm{rx\_dephosphorylation\_P51692\_Y\_699}}$ | `rx_dephosphorylation_P51692_Y_699` | dephosphorylation P51692\_Y\_699 | $X_{\mathrm{P51692\_Y\_699}} \longrightarrow P_{\mathrm{P51692}}$ |  |
    | $v_{\mathrm{rx\_phospho\_decay\_P51692\_Y\_699}}$ | `rx_phospho_decay_P51692_Y_699` | phospho\_decay P51692\_Y\_699 | $X_{\mathrm{P51692\_Y\_699}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_transcription\_Q9NSE2}}$ | `rx_transcription_Q9NSE2` | transcription Q9NSE2 | $\varnothing \longrightarrow R_{\mathrm{Q9NSE2}}$ | $P_{\mathrm{P42229}}, X_{\mathrm{P42229\_Y\_694}}, P_{\mathrm{P51692}}, X_{\mathrm{P51692\_Y\_699}}$ |
    | $v_{\mathrm{rx\_mrna\_decay\_Q9NSE2}}$ | `rx_mrna_decay_Q9NSE2` | mrna\_decay Q9NSE2 | $R_{\mathrm{Q9NSE2}} \longrightarrow \varnothing$ |  |
    | $v_{\mathrm{rx\_translation\_Q9NSE2}}$ | `rx_translation_Q9NSE2` | translation Q9NSE2 | $\varnothing \longrightarrow P_{\mathrm{Q9NSE2}}$ | $R_{\mathrm{Q9NSE2}}$ |
    | $v_{\mathrm{rx\_protein\_decay\_Q9NSE2}}$ | `rx_protein_decay_Q9NSE2` | protein\_decay Q9NSE2 | $P_{\mathrm{Q9NSE2}} \longrightarrow \varnothing$ |  |

    The rates of the reactions are:

    $$
    \begin{aligned}
    v_{\mathrm{rx\_transcription\_P42229}} &= \mathrm{synth}_{\mathrm{P42229}} \\[1ex]
    v_{\mathrm{rx\_mrna\_decay\_P42229}} &= B_{\mathrm{P42229}} \cdot R_{\mathrm{P42229}} \\[1ex]
    v_{\mathrm{rx\_translation\_P42229}} &= C_{\mathrm{P42229}} \cdot R_{\mathrm{P42229}} \\[1ex]
    v_{\mathrm{rx\_protein\_decay\_P42229}} &= D_{\mathrm{P42229}} \cdot P_{\mathrm{P42229}} \\[1ex]
    v_{\mathrm{rx\_phosphorylation\_P42229\_Y\_694}} &= S_{\mathrm{P42229\_Y\_694}} \cdot P_{\mathrm{P42229}} \\[1ex]
    v_{\mathrm{rx\_dephosphorylation\_P42229\_Y\_694}} &= E_{\mathrm{P42229}} \cdot X_{\mathrm{P42229\_Y\_694}} \\[1ex]
    v_{\mathrm{rx\_phospho\_decay\_P42229\_Y\_694}} &= \mathopen{}\left(D_{\mathrm{P42229}} + \mathrm{Dp}_{\mathrm{P42229\_Y\_694}}\right) \cdot X_{\mathrm{P42229\_Y\_694}} \\[1ex]
    v_{\mathrm{rx\_transcription\_P51692}} &= \mathrm{synth}_{\mathrm{P51692}} \\[1ex]
    v_{\mathrm{rx\_mrna\_decay\_P51692}} &= B_{\mathrm{P51692}} \cdot R_{\mathrm{P51692}} \\[1ex]
    v_{\mathrm{rx\_translation\_P51692}} &= C_{\mathrm{P51692}} \cdot R_{\mathrm{P51692}} \\[1ex]
    v_{\mathrm{rx\_protein\_decay\_P51692}} &= D_{\mathrm{P51692}} \cdot P_{\mathrm{P51692}} \\[1ex]
    v_{\mathrm{rx\_phosphorylation\_P51692\_Y\_699}} &= S_{\mathrm{P51692\_Y\_699}} \cdot P_{\mathrm{P51692}} \\[1ex]
    v_{\mathrm{rx\_dephosphorylation\_P51692\_Y\_699}} &= E_{\mathrm{P51692}} \cdot X_{\mathrm{P51692\_Y\_699}} \\[1ex]
    v_{\mathrm{rx\_phospho\_decay\_P51692\_Y\_699}} &= \mathopen{}\left(D_{\mathrm{P51692}} + \mathrm{Dp}_{\mathrm{P51692\_Y\_699}}\right) \cdot X_{\mathrm{P51692\_Y\_699}} \\[1ex]
    v_{\mathrm{rx\_transcription\_Q9NSE2}} &= \mathrm{synth}_{\mathrm{Q9NSE2}} \\[1ex]
    v_{\mathrm{rx\_mrna\_decay\_Q9NSE2}} &= B_{\mathrm{Q9NSE2}} \cdot R_{\mathrm{Q9NSE2}} \\[1ex]
    v_{\mathrm{rx\_translation\_Q9NSE2}} &= C_{\mathrm{Q9NSE2}} \cdot R_{\mathrm{Q9NSE2}} \\[1ex]
    v_{\mathrm{rx\_protein\_decay\_Q9NSE2}} &= D_{\mathrm{Q9NSE2}} \cdot P_{\mathrm{Q9NSE2}}
    \end{aligned}
    $$

    ## ODE system

    The states change in time with the rates of the reactions:

    $$
    \begin{aligned}
    \frac{\mathrm{d} R_{\mathrm{P42229}}}{\mathrm{d} t} &= v_{\mathrm{rx\_transcription\_P42229}} - v_{\mathrm{rx\_mrna\_decay\_P42229}} \\[1ex]
    \frac{\mathrm{d} P_{\mathrm{P42229}}}{\mathrm{d} t} &= v_{\mathrm{rx\_translation\_P42229}} - v_{\mathrm{rx\_protein\_decay\_P42229}} - v_{\mathrm{rx\_phosphorylation\_P42229\_Y\_694}} + v_{\mathrm{rx\_dephosphorylation\_P42229\_Y\_694}} \\[1ex]
    \frac{\mathrm{d} X_{\mathrm{P42229\_Y\_694}}}{\mathrm{d} t} &= v_{\mathrm{rx\_phosphorylation\_P42229\_Y\_694}} - v_{\mathrm{rx\_dephosphorylation\_P42229\_Y\_694}} - v_{\mathrm{rx\_phospho\_decay\_P42229\_Y\_694}} \\[1ex]
    \frac{\mathrm{d} R_{\mathrm{P51692}}}{\mathrm{d} t} &= v_{\mathrm{rx\_transcription\_P51692}} - v_{\mathrm{rx\_mrna\_decay\_P51692}} \\[1ex]
    \frac{\mathrm{d} P_{\mathrm{P51692}}}{\mathrm{d} t} &= v_{\mathrm{rx\_translation\_P51692}} - v_{\mathrm{rx\_protein\_decay\_P51692}} - v_{\mathrm{rx\_phosphorylation\_P51692\_Y\_699}} + v_{\mathrm{rx\_dephosphorylation\_P51692\_Y\_699}} \\[1ex]
    \frac{\mathrm{d} X_{\mathrm{P51692\_Y\_699}}}{\mathrm{d} t} &= v_{\mathrm{rx\_phosphorylation\_P51692\_Y\_699}} - v_{\mathrm{rx\_dephosphorylation\_P51692\_Y\_699}} - v_{\mathrm{rx\_phospho\_decay\_P51692\_Y\_699}} \\[1ex]
    \frac{\mathrm{d} R_{\mathrm{Q9NSE2}}}{\mathrm{d} t} &= v_{\mathrm{rx\_transcription\_Q9NSE2}} - v_{\mathrm{rx\_mrna\_decay\_Q9NSE2}} \\[1ex]
    \frac{\mathrm{d} P_{\mathrm{Q9NSE2}}}{\mathrm{d} t} &= v_{\mathrm{rx\_translation\_Q9NSE2}} - v_{\mathrm{rx\_protein\_decay\_Q9NSE2}}
    \end{aligned}
    $$

## The app

`study.explore()` opens PhosKinTime's app on the fitted run (its first page, with the experiment dialog open, on the fitted run).

![the app](files/app/app.png){ loading=lazy }

## What each tool wrote

### PhosKinTime

`studies/il2/results/`: 263 files.

???+ example "36 figures"

    ![goodness_of_fit.png](files/tools/results/goodness_of_fit.png "goodness_of_fit.png"){ width="320" loading=lazy } ![goodness_of_fit_Phosphorylation.png](files/tools/results/goodness_of_fit_Phosphorylation.png "goodness_of_fit_Phosphorylation.png"){ width="320" loading=lazy } ![goodness_of_fit_Protein.png](files/tools/results/goodness_of_fit_Protein.png "goodness_of_fit_Protein.png"){ width="320" loading=lazy } ![goodness_of_fit_RNA.png](files/tools/results/goodness_of_fit_RNA.png "goodness_of_fit_RNA.png"){ width="320" loading=lazy } ![insights/network/kinase_outdegree_hist.png](files/tools/results/insights__network__kinase_outdegree_hist.png "insights/network/kinase_outdegree_hist.png"){ width="320" loading=lazy } ![insights/network/site_indegree_hist.png](files/tools/results/insights__network__site_indegree_hist.png "insights/network/site_indegree_hist.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_A_i.png](files/tools/results/insights__parameters__parameter_distribution_A_i.png "insights/parameters/parameter_distribution_A_i.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_B_i.png](files/tools/results/insights__parameters__parameter_distribution_B_i.png "insights/parameters/parameter_distribution_B_i.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_C_i.png](files/tools/results/insights__parameters__parameter_distribution_C_i.png "insights/parameters/parameter_distribution_C_i.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_D_i.png](files/tools/results/insights__parameters__parameter_distribution_D_i.png "insights/parameters/parameter_distribution_D_i.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_Dp_i.png](files/tools/results/insights__parameters__parameter_distribution_Dp_i.png "insights/parameters/parameter_distribution_Dp_i.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_E_i.png](files/tools/results/insights__parameters__parameter_distribution_E_i.png "insights/parameters/parameter_distribution_E_i.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_c_k.png](files/tools/results/insights__parameters__parameter_distribution_c_k.png "insights/parameters/parameter_distribution_c_k.png"){ width="320" loading=lazy } ![insights/parameters/parameter_distribution_tf_scale.png](files/tools/results/insights__parameters__parameter_distribution_tf_scale.png "insights/parameters/parameter_distribution_tf_scale.png"){ width="320" loading=lazy } ![insights/trajectory_features/top_phospho_amplitudes.png](files/tools/results/insights__trajectory_features__top_phospho_amplitudes.png "insights/trajectory_features/top_phospho_amplitudes.png"){ width="320" loading=lazy } ![insights/trajectory_features/top_protein_amplitudes.png](files/tools/results/insights__trajectory_features__top_protein_amplitudes.png "insights/trajectory_features/top_protein_amplitudes.png"){ width="320" loading=lazy } ![insights/trajectory_features/top_rna_amplitudes.png](files/tools/results/insights__trajectory_features__top_rna_amplitudes.png "insights/trajectory_features/top_rna_amplitudes.png"){ width="320" loading=lazy } ![kinase_activities_plot.png](files/tools/results/kinase_activities_plot.png "kinase_activities_plot.png"){ width="320" loading=lazy } ![plots/goodness_of_fit.png](files/tools/results/plots__goodness_of_fit.png "plots/goodness_of_fit.png"){ width="320" loading=lazy } ![plots/goodness_of_fit_Phosphorylation.png](files/tools/results/plots__goodness_of_fit_Phosphorylation.png "plots/goodness_of_fit_Phosphorylation.png"){ width="320" loading=lazy } ![plots/goodness_of_fit_Protein.png](files/tools/results/plots__goodness_of_fit_Protein.png "plots/goodness_of_fit_Protein.png"){ width="320" loading=lazy } ![plots/goodness_of_fit_RNA.png](files/tools/results/plots__goodness_of_fit_RNA.png "plots/goodness_of_fit_RNA.png"){ width="320" loading=lazy } ![plots/kinase_activities_plot.png](files/tools/results/plots__kinase_activities_plot.png "plots/kinase_activities_plot.png"){ width="320" loading=lazy } ![plots/residuals_analysis.png](files/tools/results/plots__residuals_analysis.png "plots/residuals_analysis.png"){ width="320" loading=lazy } ![plots/sensitivity_mu_star.png](files/tools/results/plots__sensitivity_mu_star.png "plots/sensitivity_mu_star.png"){ width="320" loading=lazy } ![residuals_analysis.png](files/tools/results/residuals_analysis.png "residuals_analysis.png"){ width="320" loading=lazy } ![sensitivity_mu_star.png](files/tools/results/sensitivity_mu_star.png "sensitivity_mu_star.png"){ width="320" loading=lazy } ![sensitivity_perturbations/cloud_P42229.png](files/tools/results/sensitivity_perturbations__cloud_P42229.png "sensitivity_perturbations/cloud_P42229.png"){ width="320" loading=lazy } ![sensitivity_perturbations/cloud_P51692.png](files/tools/results/sensitivity_perturbations__cloud_P51692.png "sensitivity_perturbations/cloud_P51692.png"){ width="320" loading=lazy } ![sensitivity_perturbations/cloud_Q9NSE2.png](files/tools/results/sensitivity_perturbations__cloud_Q9NSE2.png "sensitivity_perturbations/cloud_Q9NSE2.png"){ width="320" loading=lazy } ![steady_state_summary/steady_state_S_all_hist.png](files/tools/results/steady_state_summary__steady_state_S_all_hist.png "steady_state_summary/steady_state_S_all_hist.png"){ width="320" loading=lazy } ![steady_state_summary/steady_state_dy_hist.png](files/tools/results/steady_state_summary__steady_state_dy_hist.png "steady_state_summary/steady_state_dy_hist.png"){ width="320" loading=lazy } ![steady_state_summary/steady_state_kinase_Kt_vs_drive.png](files/tools/results/steady_state_summary__steady_state_kinase_Kt_vs_drive.png "steady_state_summary/steady_state_kinase_Kt_vs_drive.png"){ width="320" loading=lazy } ![steady_state_summary/steady_state_top_dominant_kinase_counts.png](files/tools/results/steady_state_summary__steady_state_top_dominant_kinase_counts.png "steady_state_summary/steady_state_top_dominant_kinase_counts.png"){ width="320" loading=lazy } ![steady_state_summary/steady_state_top_kinase_drive.png](files/tools/results/steady_state_summary__steady_state_top_kinase_drive.png "steady_state_summary/steady_state_top_kinase_drive.png"){ width="320" loading=lazy } ![steady_state_summary/steady_state_top_phos_fraction.png](files/tools/results/steady_state_summary__steady_state_top_phos_fraction.png "steady_state_summary/steady_state_top_phos_fraction.png"){ width="320" loading=lazy }

??? note "98 tables"

    | table | rows × columns | size |
    |---|---|---|
    | [S_rates_picked.csv](files/tools/results/S_rates_picked.csv) | 10 × 4 | 397 B |
    | [diagnostics/dense_kinase_drive.csv](files/tools/results/diagnostics__dense_kinase_drive.csv) | 1002 × 2 | 28.3 KB |
    | [diagnostics/dense_trajectories.csv](files/tools/results/diagnostics__dense_trajectories.csv) | 1002 × 9 | 157.3 KB |
    | [initial_conditions_y0.csv](files/tools/results/initial_conditions_y0.csv) | 8 × 4 | 230 B |
    | [insights/network/kinase_support.csv](files/tools/results/insights__network__kinase_support.csv) | 1 × 9 | 161 B |
    | [insights/network/protein_observability.csv](files/tools/results/insights__network__protein_observability.csv) | 3 × 15 | 363 B |
    | [insights/network/site_topology.csv](files/tools/results/insights__network__site_topology.csv) | 2 × 7 | 152 B |
    | [insights/network/tf_support.csv](files/tools/results/insights__network__tf_support.csv) | 3 × 4 | 83 B |
    | [insights/parameters/physical_parameter_group_summary.csv](files/tools/results/insights__parameters__physical_parameter_group_summary.csv) | 8 × 7 | 864 B |
    | [insights/parameters/physical_parameters_tidy.csv](files/tools/results/insights__parameters__physical_parameters_tidy.csv) | 19 × 5 | 855 B |
    | [insights/parameters/raw_theta_bound_flags.csv](files/tools/results/insights__parameters__raw_theta_bound_flags.csv) | 19 × 15 | 3.8 KB |
    | [insights/parameters/raw_theta_parameters_near_bounds.csv](files/tools/results/insights__parameters__raw_theta_parameters_near_bounds.csv) | 4 × 15 | 944 B |
    | [insights/trajectory_features/top_dynamic_entities.csv](files/tools/results/insights__trajectory_features__top_dynamic_entities.csv) | 8 × 22 | 1.8 KB |
    | [insights/trajectory_features/trajectory_features.csv](files/tools/results/insights__trajectory_features__trajectory_features.csv) | 13 × 22 | 3.1 KB |
    | [kinase_activities_dynamic.csv](files/tools/results/kinase_activities_dynamic.csv) | 1001 × 2 | 28.2 KB |
    | [model_parameters_genes.csv](files/tools/results/model_parameters_genes.csv) | 3 × 11 | 1.4 KB |
    | [model_parameters_genes_psites.csv](files/tools/results/model_parameters_genes_psites.csv) | 3 × 11 | 1.3 KB |
    | [model_parameters_kinases.csv](files/tools/results/model_parameters_kinases.csv) | 1 × 4 | 90 B |
    | [model_spec/parameter_table.tsv](files/tools/results/model_spec__parameter_table.tsv) | 19 × 14 | 2.8 KB |
    | [model_trajectories.csv](files/tools/results/model_trajectories.csv) | 61 × 6 | 3.0 KB |
    | [network_W_global.csv](files/tools/results/network_W_global.csv) | 2 × 3 | 97 B |
    | [network_kinase_inputs.csv](files/tools/results/network_kinase_inputs.csv) | 1 × 6 | 61 B |
    | [network_tf_mat.csv](files/tools/results/network_tf_mat.csv) | 2 × 3 | 91 B |
    | [observations_scaled/phospho.csv](files/tools/results/observations_scaled__phospho.csv) | 20 × 6 | 829 B |
    | [observations_scaled/protein.csv](files/tools/results/observations_scaled__protein.csv) | 20 × 5 | 703 B |
    | [observations_scaled/rna.csv](files/tools/results/observations_scaled__rna.csv) | 8 × 5 | 298 B |
    | [optimization/best_fit.csv](files/tools/results/optimization__best_fit.csv) | 1 × 26 | 758 B |
    | [optimization/frechet_selection.csv](files/tools/results/optimization__frechet_selection.csv) | 1 × 7 | 194 B |
    | [optimization/multistart_parameters.csv](files/tools/results/optimization__multistart_parameters.csv) | 20 × 26 | 8.9 KB |
    | [optimization/multistart_summary.csv](files/tools/results/optimization__multistart_summary.csv) | 20 × 13 | 2.9 KB |
    | [parameter_provenance.csv](files/tools/results/parameter_provenance.csv) | 19 × 16 | 899 B |
    | [parameter_status.csv](files/tools/results/parameter_status.csv) | 22 × 14 | 3.3 KB |
    | [priors_resolved.csv](files/tools/results/priors_resolved.csv) | 19 × 26 | 5.5 KB |
    | [problem/petab_v1/conditions.tsv](files/tools/results/problem__petab_v1__conditions.tsv) | 1 × 1 | 15 B |
    | [problem/petab_v1/measurements.tsv](files/tools/results/problem__petab_v1__measurements.tsv) | 38 × 4 | 1.8 KB |
    | [problem/petab_v1/observables.tsv](files/tools/results/problem__petab_v1__observables.tsv) | 5 × 5 | 690 B |
    | [problem/petab_v1/parameters.tsv](files/tools/results/problem__petab_v1__parameters.tsv) | 22 × 11 | 3.9 KB |
    | [problem/petab_v1/phoskintime_reference.tsv](files/tools/results/problem__petab_v1__phoskintime_reference.tsv) | 38 × 5 | 2.7 KB |
    | [problem/petab_v2/measurements.tsv](files/tools/results/problem__petab_v2__measurements.tsv) | 38 × 4 | 1.7 KB |
    | [problem/petab_v2/observables.tsv](files/tools/results/problem__petab_v2__observables.tsv) | 5 × 6 | 716 B |
    | [problem/petab_v2/parameters.tsv](files/tools/results/problem__petab_v2__parameters.tsv) | 22 × 8 | 2.9 KB |
    | [regulators_dropped_edges.csv](files/tools/results/regulators_dropped_edges.csv) | 0 × 4 | 28 B |
    | [residuals_table.csv](files/tools/results/residuals_table.csv) | 48 × 9 | 3.4 KB |
    | [scalar_objective.csv](files/tools/results/scalar_objective.csv) | 1 × 3 | 104 B |
    | [sensitivity_indices.csv](files/tools/results/sensitivity_indices.csv) | 19 × 5 | 1.7 KB |
    | [sensitivity_indices_by_observable.csv](files/tools/results/sensitivity_indices_by_observable.csv) | 16 × 6 | 1.6 KB |
    | [sensitivity_model_responses.csv](files/tools/results/sensitivity_model_responses.csv) | 2000 × 2 | 45.4 KB |
    | [sensitivity_parameter_bounds.csv](files/tools/results/sensitivity_parameter_bounds.csv) | 19 × 4 | 1019 B |
    | [sensitivity_trajectories.csv](files/tools/results/sensitivity_trajectories.csv) | 20 × 2 | 475 B |
    | [standards/phoskintime_model/petab/measurements.tsv](files/tools/results/standards__phoskintime_model__petab__measurements.tsv) | 38 × 4 | 1.7 KB |
    | [standards/phoskintime_model/petab/observables.tsv](files/tools/results/standards__phoskintime_model__petab__observables.tsv) | 5 × 6 | 676 B |
    | [standards/phoskintime_model/petab/parameters.tsv](files/tools/results/standards__phoskintime_model__petab__parameters.tsv) | 22 × 8 | 2.9 KB |
    | [steady_state_summary/steady_state_S_all.csv](files/tools/results/steady_state_summary__steady_state_S_all.csv) | 2 × 1 | 46 B |
    | [steady_state_summary/steady_state_convergence.csv](files/tools/results/steady_state_summary__steady_state_convergence.csv) | 3 × 4 | 212 B |
    | [steady_state_summary/steady_state_dominant_kinase_counts.csv](files/tools/results/steady_state_summary__steady_state_dominant_kinase_counts.csv) | 1 × 2 | 34 B |
    | [steady_state_summary/steady_state_dominant_kinase_per_site.csv](files/tools/results/steady_state_summary__steady_state_dominant_kinase_per_site.csv) | 2 × 5 | 161 B |
    | [steady_state_summary/steady_state_kinase_drive.csv](files/tools/results/steady_state_summary__steady_state_kinase_drive.csv) | 1 × 3 | 74 B |
    | [steady_state_summary/steady_state_labels_top_Kt.csv](files/tools/results/steady_state_summary__steady_state_labels_top_Kt.csv) | 1 × 1 | 14 B |
    | [steady_state_summary/steady_state_labels_top_drive.csv](files/tools/results/steady_state_summary__steady_state_labels_top_drive.csv) | 1 × 1 | 14 B |
    | [steady_state_summary/steady_state_labels_top_mismatch.csv](files/tools/results/steady_state_summary__steady_state_labels_top_mismatch.csv) | 1 × 1 | 14 B |
    | [steady_state_summary/steady_state_most_dominated_sites_top100.csv](files/tools/results/steady_state_summary__steady_state_most_dominated_sites_top100.csv) | 2 × 5 | 161 B |
    | [steady_state_summary/steady_state_protein_summary.csv](files/tools/results/steady_state_summary__steady_state_protein_summary.csv) | 3 × 9 | 451 B |
    | [steady_state_summary/steady_state_top_dy.csv](files/tools/results/steady_state_summary__steady_state_top_dy.csv) | 8 × 3 | 326 B |
    | [study/folder/ids.csv](files/tools/results/study__folder__ids.csv) | 7 × 10 | 634 B |
    | [study/folder/ids_input.csv](files/tools/results/study__folder__ids_input.csv) | 7 × 5 | 181 B |
    | [study/folder/sources/phospho.csv](files/tools/results/study__folder__sources__phospho.csv) | 30 × 13 | 2.8 KB |
    | [study/folder/sources/phospho.design.tsv](files/tools/results/study__folder__sources__phospho.design.tsv) | 10 × 5 | 284 B |
    | [study/inputs/conditions.csv](files/tools/results/study__inputs__conditions.csv) | 1 × 5 | 102 B |
    | [study/inputs/entities.csv](files/tools/results/study__inputs__entities.csv) | 7 × 5 | 261 B |
    | [study/inputs/kinase_net.csv](files/tools/results/study__inputs__kinase_net.csv) | 2 × 3 | 64 B |
    | [study/inputs/ms.csv](files/tools/results/study__inputs__ms.csv) | 12 × 9 | 871 B |
    | [study/inputs/rna.csv](files/tools/results/study__inputs__rna.csv) | 2 × 7 | 110 B |
    | [study/inputs/tf_net.csv](files/tools/results/study__inputs__tf_net.csv) | 2 × 2 | 42 B |
    | [study/inputs/tf_signs.csv](files/tools/results/study__inputs__tf_signs.csv) | 2 × 4 | 101 B |
    | [tables/S_rates_picked.csv](files/tools/results/tables__S_rates_picked.csv) | 10 × 4 | 397 B |
    | [tables/initial_conditions_y0.csv](files/tools/results/tables__initial_conditions_y0.csv) | 8 × 4 | 230 B |
    | [tables/kinase_activities_dynamic.csv](files/tools/results/tables__kinase_activities_dynamic.csv) | 1001 × 2 | 28.2 KB |
    | [tables/model_parameters_genes.csv](files/tools/results/tables__model_parameters_genes.csv) | 3 × 11 | 1.4 KB |
    | [tables/model_parameters_genes_psites.csv](files/tools/results/tables__model_parameters_genes_psites.csv) | 3 × 11 | 1.3 KB |
    | [tables/model_parameters_kinases.csv](files/tools/results/tables__model_parameters_kinases.csv) | 1 × 4 | 90 B |
    | [tables/model_trajectories.csv](files/tools/results/tables__model_trajectories.csv) | 61 × 6 | 3.0 KB |
    | [tables/network_W_global.csv](files/tools/results/tables__network_W_global.csv) | 2 × 3 | 97 B |
    | [tables/network_kinase_inputs.csv](files/tools/results/tables__network_kinase_inputs.csv) | 1 × 6 | 61 B |
    | [tables/network_tf_mat.csv](files/tools/results/tables__network_tf_mat.csv) | 2 × 3 | 91 B |
    | [tables/parameter_provenance.csv](files/tools/results/tables__parameter_provenance.csv) | 19 × 16 | 899 B |
    | [tables/parameter_status.csv](files/tools/results/tables__parameter_status.csv) | 22 × 14 | 3.3 KB |
    | [tables/priors_resolved.csv](files/tools/results/tables__priors_resolved.csv) | 19 × 26 | 5.5 KB |
    | [tables/regulators_dropped_edges.csv](files/tools/results/tables__regulators_dropped_edges.csv) | 0 × 4 | 28 B |
    | [tables/residuals_table.csv](files/tools/results/tables__residuals_table.csv) | 48 × 9 | 3.4 KB |
    | [tables/scalar_objective.csv](files/tools/results/tables__scalar_objective.csv) | 1 × 3 | 104 B |
    | [tables/sensitivity_indices.csv](files/tools/results/tables__sensitivity_indices.csv) | 19 × 5 | 1.7 KB |
    | [tables/sensitivity_indices_by_observable.csv](files/tools/results/tables__sensitivity_indices_by_observable.csv) | 16 × 6 | 1.6 KB |
    | [tables/sensitivity_model_responses.csv](files/tools/results/tables__sensitivity_model_responses.csv) | 2000 × 2 | 45.4 KB |
    | [tables/sensitivity_parameter_bounds.csv](files/tools/results/tables__sensitivity_parameter_bounds.csv) | 19 × 4 | 1019 B |
    | [tables/sensitivity_trajectories.csv](files/tools/results/tables__sensitivity_trajectories.csv) | 20 × 2 | 475 B |
    | [webapp/sbml/data/phospho/.phospho.tsv](files/tools/results/webapp__sbml__data__phospho__.phospho.tsv) | 20 × 8 | 1.2 KB |
    | [webapp/sbml/data/protein/.protein.tsv](files/tools/results/webapp__sbml__data__protein__.protein.tsv) | 20 × 7 | 1.1 KB |
    | [webapp/sbml/data/rna/.rna.tsv](files/tools/results/webapp__sbml__data__rna__.rna.tsv) | 8 × 7 | 460 B |

??? note "129 other files"

    - `S_rates_report.pdf` (27.0 KB)
    - `__main___20261224.log` (26.4 KB)
    - `analysis/design/experiment_design_report.md` (2.4 KB)
    - `analysis/design/record.json` (1.1 KB)
    - `analysis/design/results/experiment_design.json` (363.6 KB)
    - `artifacts/progress.jsonl` (10.8 KB)
    - `command.txt` (515 B)
    - `config_resolved.yaml` (11.5 KB)
    - `console.log` (26.4 KB)
    - `fitted_params_picked.json` (591 B)
    - `inputs/dataset_manifest.json` (3.9 KB)
    - `inputs/validation_report.json` (1.1 KB)
    - `insights/network/network_diagnostics_summary.json` (918 B)
    - `insights/parameters/parameter_diagnostics_summary.json` (783 B)
    - `insights/trajectory_features/trajectory_feature_summary.json` (1.6 KB)
    - `logs/__main___20261224.log` (25.7 KB)
    - `logs/phoskintime.networkmodel.data.io_20261224.log` (2.0 KB)
    - `logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (826 B)
    - `logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.7 KB)
    - `logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `logs/phoskintime.networkmodel.run.export_20261224.log` (1.9 KB)
    - `logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (935 B)
    - `logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.4 KB)
    - `logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `metadata.json` (62.4 KB)
    - `mode_metadata.json` (436 B)
    - `model/model.xml` (40.4 KB)
    - `model_spec/fit.json` (931 B)
    - `model_spec/fixed_mask.npy` (150 B)
    - `model_spec/lower.npy` (304 B)
    - `model_spec/multistart_solutions.npy` (480 B)
    - `model_spec/spec.json` (15.7 KB)
    - `model_spec/theta_hat.npy` (304 B)
    - `model_spec/theta_start.npy` (304 B)
    - `model_spec/upper.npy` (304 B)
    - `optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `phoskintime.networkmodel.data.io_20261224.log` (5.9 KB)
    - `phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (826 B)
    - `phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.7 KB)
    - `phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `phoskintime.networkmodel.run.export_20261224.log` (1.9 KB)
    - `phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (935 B)
    - `phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.4 KB)
    - `phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `picked_objectives.json` (618 B)
    - `plots/S_rates_report.pdf` (27.0 KB)
    - `problem/petab_v1/model.xml` (47.8 KB)
    - `problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `problem/petab_v1/problem.yaml` (199 B)
    - `problem/petab_v2/model.xml` (47.8 KB)
    - `problem/petab_v2/problem.yaml` (195 B)
    - `progress.jsonl` (16.7 KB)
    - `results.pkt.zip` (271.4 KB)
    - `standards/phoskintime_model/README.md` (7.3 KB)
    - `standards/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `standards/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `standards/phoskintime_model/equations.md` (17.1 KB)
    - `standards/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `standards/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `standards/phoskintime_model/model.xml` (41.2 KB)
    - `standards/phoskintime_model/petab/model.xml` (41.5 KB)
    - `standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `standards/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `standards/phoskintime_model.omex` (48.5 KB)
    - `standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `steady_state_summary/steady_state_method.json` (268 B)
    - `study/config.toml` (27.6 KB)
    - `study/folder/README.md` (885 B)
    - `study/folder/config.toml` (26.5 KB)
    - `study/folder/data.xlsx` (8.4 KB)
    - `study/folder/mechanism.toml` (7.0 KB)
    - `study/folder/network/edges.parquet` (5.9 KB)
    - `study/folder/network/manifest.json` (736 B)
    - `study/folder/network/nodes.parquet` (4.6 KB)
    - `study/folder/priors_lognormal.toml` (2.8 KB)
    - `study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `study/folder/sources/phospho.instrument.txt` (866 B)
    - `study/study.json` (8.6 KB)
    - `tables/fitted_params_picked.json` (591 B)
    - `tables/mode_metadata.json` (436 B)
    - `tables/picked_objectives.json` (618 B)
    - `webapp/model/README.md` (1.6 KB)
    - `webapp/model/bundle.json` (163.9 KB)
    - `webapp/model/index.html` (6.0 KB)
    - `webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `webapp/model/models/default/engine.wasm` (1.4 MB)
    - `webapp/model/models/default/lineage.json` (120 B)
    - `webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `webapp/model/models/default/model.json` (15.4 KB)
    - `webapp/model/models/default/model.wasm` (15.2 KB)
    - `webapp/model/models/default/model.xml` (76.8 KB)
    - `webapp/model/models/default/plot.wasm` (2.3 MB)
    - `webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `webapp/model/web/LICENSE` (1.0 KB)
    - `webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `webapp/model/web/VERSION.json` (461 B)
    - `webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `webapp/model/webapp-shell.js` (32.1 KB)
    - `webapp/sbml/model.xml` (70.8 KB)

### ptmcurve

`studies/il2/results_ptmcurve/`: 9 files.

???+ example "1 figures"

    ![phospho/figures/curves.svg](files/tools/results_ptmcurve/phospho__figures__curves.svg "phospho/figures/curves.svg"){ width="320" loading=lazy }

??? note "5 tables"

    | table | rows × columns | size |
    |---|---|---|
    | [phospho/contrasts.csv](files/tools/results_ptmcurve/phospho__contrasts.csv) | 15 × 17 | 2.6 KB |
    | [phospho/curves.csv](files/tools/results_ptmcurve/phospho__curves.csv) | 150 × 9 | 18.5 KB |
    | [phospho/observations.csv](files/tools/results_ptmcurve/phospho__observations.csv) | 30 × 15 | 3.6 KB |
    | [phospho/series.csv](files/tools/results_ptmcurve/phospho__series.csv) | 3 × 21 | 703 B |
    | [phospho/stats.csv](files/tools/results_ptmcurve/phospho__stats.csv) | 3 × 15 | 518 B |

??? note "3 other files"

    - `phospho/figures/curves.html` (860.4 KB)
    - `phospho/figures/curves.pdf` (20.8 KB)
    - `phospho/metadata.json` (8.5 KB)

### KinOpt

`studies/il2/results_kinopt/`: 43 files.

???+ example "29 figures"

    ![General/Goodness_of_Fit.png](files/tools/results_kinopt/General__Goodness_of_Fit.png "General/Goodness_of_Fit.png"){ width="320" loading=lazy } ![General/PCA_P23458.png](files/tools/results_kinopt/General__PCA_P23458.png "General/PCA_P23458.png"){ width="320" loading=lazy } ![General/PCA_P42229.png](files/tools/results_kinopt/General__PCA_P42229.png "General/PCA_P42229.png"){ width="320" loading=lazy } ![General/PCA_P51692.png](files/tools/results_kinopt/General__PCA_P51692.png "General/PCA_P51692.png"){ width="320" loading=lazy } ![General/boxplot_parameters.png](files/tools/results_kinopt/General__boxplot_parameters.png "General/boxplot_parameters.png"){ width="320" loading=lazy } ![General/cdf_parameters.png](files/tools/results_kinopt/General__cdf_parameters.png "General/cdf_parameters.png"){ width="320" loading=lazy } ![General/constraint_residuals.png](files/tools/results_kinopt/General__constraint_residuals.png "General/constraint_residuals.png"){ width="320" loading=lazy } ![General/distribution_parameters.png](files/tools/results_kinopt/General__distribution_parameters.png "General/distribution_parameters.png"){ width="320" loading=lazy } ![General/error_trends.png](files/tools/results_kinopt/General__error_trends.png "General/error_trends.png"){ width="320" loading=lazy } ![General/kld.png](files/tools/results_kinopt/General__kld.png "General/kld.png"){ width="320" loading=lazy } ![General/multistart_fun_vs_rank_runtime.png](files/tools/results_kinopt/General__multistart_fun_vs_rank_runtime.png "General/multistart_fun_vs_rank_runtime.png"){ width="320" loading=lazy } ![General/observed_range.png](files/tools/results_kinopt/General__observed_range.png "General/observed_range.png"){ width="320" loading=lazy } ![General/residual_profiles.png](files/tools/results_kinopt/General__residual_profiles.png "General/residual_profiles.png"){ width="320" loading=lazy } ![General/tSNE_P23458.png](files/tools/results_kinopt/General__tSNE_P23458.png "General/tSNE_P23458.png"){ width="320" loading=lazy } ![General/tSNE_P42229.png](files/tools/results_kinopt/General__tSNE_P42229.png "General/tSNE_P42229.png"){ width="320" loading=lazy } ![General/tSNE_P51692.png](files/tools/results_kinopt/General__tSNE_P51692.png "General/tSNE_P51692.png"){ width="320" loading=lazy } ![General/time_residuals.png](files/tools/results_kinopt/General__time_residuals.png "General/time_residuals.png"){ width="320" loading=lazy } ![General/variance_residuals.png](files/tools/results_kinopt/General__variance_residuals.png "General/variance_residuals.png"){ width="320" loading=lazy } ![General/violin_parameters.png](files/tools/results_kinopt/General__violin_parameters.png "General/violin_parameters.png"){ width="320" loading=lazy } ![P42229/P42229_autocorrelation_residuals_.png](files/tools/results_kinopt/P42229__P42229_autocorrelation_residuals_.png "P42229/P42229_autocorrelation_residuals_.png"){ width="320" loading=lazy } ![P42229/P42229_cumulative_residuals_.png](files/tools/results_kinopt/P42229__P42229_cumulative_residuals_.png "P42229/P42229_cumulative_residuals_.png"){ width="320" loading=lazy } ![P42229/P42229_fit_.png](files/tools/results_kinopt/P42229__P42229_fit_.png "P42229/P42229_fit_.png"){ width="320" loading=lazy } ![P42229/P42229_histogram_residuals_.png](files/tools/results_kinopt/P42229__P42229_histogram_residuals_.png "P42229/P42229_histogram_residuals_.png"){ width="320" loading=lazy } ![P42229/P42229_qqplot_residuals_.png](files/tools/results_kinopt/P42229__P42229_qqplot_residuals_.png "P42229/P42229_qqplot_residuals_.png"){ width="320" loading=lazy } ![P51692/P51692_autocorrelation_residuals_.png](files/tools/results_kinopt/P51692__P51692_autocorrelation_residuals_.png "P51692/P51692_autocorrelation_residuals_.png"){ width="320" loading=lazy } ![P51692/P51692_cumulative_residuals_.png](files/tools/results_kinopt/P51692__P51692_cumulative_residuals_.png "P51692/P51692_cumulative_residuals_.png"){ width="320" loading=lazy } ![P51692/P51692_fit_.png](files/tools/results_kinopt/P51692__P51692_fit_.png "P51692/P51692_fit_.png"){ width="320" loading=lazy } ![P51692/P51692_histogram_residuals_.png](files/tools/results_kinopt/P51692__P51692_histogram_residuals_.png "P51692/P51692_histogram_residuals_.png"){ width="320" loading=lazy } ![P51692/P51692_qqplot_residuals_.png](files/tools/results_kinopt/P51692__P51692_qqplot_residuals_.png "P51692/P51692_qqplot_residuals_.png"){ width="320" loading=lazy }

??? note "7 tables"

    | table | rows × columns | size |
    |---|---|---|
    | [General/fitted_series.csv](files/tools/results_kinopt/General__fitted_series.csv) | 6 × 7 | 559 B |
    | [General/kinase_substrate.csv](files/tools/results_kinopt/General__kinase_substrate.csv) | 2 × 8 | 228 B |
    | [General/multistart_summary.csv](files/tools/results_kinopt/General__multistart_summary.csv) | 64 × 13 | 9.2 KB |
    | [General/network_edges_not_fitted.csv](files/tools/results_kinopt/General__network_edges_not_fitted.csv) | 0 × 5 | 42 B |
    | [General/top_connections.csv](files/tools/results_kinopt/General__top_connections.csv) | 2 × 3 | 86 B |
    | [study/ids.csv](files/tools/results_kinopt/study__ids.csv) | 6 × 11 | 537 B |
    | [study/input1.csv](files/tools/results_kinopt/study__input1.csv) | 6 × 6 | 574 B |

??? note "7 other files"

    - `General/multistart_params.npz` (1.6 KB)
    - `General/sankey.html` (4.6 MB)
    - `kinopt_results.xlsx` (12.6 KB)
    - `logs/kinopt_20261224.log` (13.2 KB)
    - `report.html` (2.5 KB)
    - `results_kinopt.kinopt.zip` (75.7 KB)
    - `run_config.json` (10.2 KB)

### TFOpt

`studies/il2/results_tfopt/`: 27 files.

???+ example "13 figures"

    ![Box_Plot_Alpha.png](files/tools/results_tfopt/Box_Plot_Alpha.png "Box_Plot_Alpha.png"){ width="320" loading=lazy } ![Box_Plot_Beta.png](files/tools/results_tfopt/Box_Plot_Beta.png "Box_Plot_Beta.png"){ width="320" loading=lazy } ![CDF_Alpha.png](files/tools/results_tfopt/CDF_Alpha.png "CDF_Alpha.png"){ width="320" loading=lazy } ![CDF_Beta.png](files/tools/results_tfopt/CDF_Beta.png "CDF_Beta.png"){ width="320" loading=lazy } ![Goodness_of_Fit.png](files/tools/results_tfopt/Goodness_of_Fit.png "Goodness_of_Fit.png"){ width="320" loading=lazy } ![KLD.png](files/tools/results_tfopt/KLD.png "KLD.png"){ width="320" loading=lazy } ![Q9NSE2/Q9NSE2_model_fit_.png](files/tools/results_tfopt/Q9NSE2__Q9NSE2_model_fit_.png "Q9NSE2/Q9NSE2_model_fit_.png"){ width="320" loading=lazy } ![Residual_Heatmap.png](files/tools/results_tfopt/Residual_Heatmap.png "Residual_Heatmap.png"){ width="320" loading=lazy } ![TF_P42229_beta_group.png](files/tools/results_tfopt/TF_P42229_beta_group.png "TF_P42229_beta_group.png"){ width="320" loading=lazy } ![TF_P51692_beta_group.png](files/tools/results_tfopt/TF_P51692_beta_group.png "TF_P51692_beta_group.png"){ width="320" loading=lazy } ![Time_Wise_Residuals.png](files/tools/results_tfopt/Time_Wise_Residuals.png "Time_Wise_Residuals.png"){ width="320" loading=lazy } ![alpha_distribution_Q9NSE2.png](files/tools/results_tfopt/alpha_distribution_Q9NSE2.png "alpha_distribution_Q9NSE2.png"){ width="320" loading=lazy } ![multistart_fun_vs_rank_runtime.png](files/tools/results_tfopt/multistart_fun_vs_rank_runtime.png "multistart_fun_vs_rank_runtime.png"){ width="320" loading=lazy }

??? note "5 tables"

    | table | rows × columns | size |
    |---|---|---|
    | [inputs/input1.csv](files/tools/results_tfopt/inputs__input1.csv) | 6 × 7 | 559 B |
    | [inputs/input3.csv](files/tools/results_tfopt/inputs__input3.csv) | 1 × 5 | 61 B |
    | [inputs/input4.csv](files/tools/results_tfopt/inputs__input4.csv) | 2 × 3 | 51 B |
    | [multistart_summary.csv](files/tools/results_tfopt/multistart_summary.csv) | 64 × 16 | 10.3 KB |
    | [unresolved_entities.csv](files/tools/results_tfopt/unresolved_entities.csv) | 0 × 4 | 26 B |

??? note "9 other files"

    - `Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `diagnostics.json` (1.2 KB)
    - `logs/tfopt_20261224.log` (1.9 KB)
    - `multistart_params.npz` (5.6 KB)
    - `report.html` (9.5 KB)
    - `results_tfopt.tfopt.zip` (87.3 KB)
    - `run_config.json` (9.6 KB)
    - `tfopt_model_latex.tex` (4.7 KB)
    - `tfopt_results.xlsx` (12.1 KB)

### phoskintime-ude

`studies/il2/results_ude/`: 14 files.

??? note "8 tables"

    | table | rows × columns | size |
    |---|---|---|
    | [result/history.tsv](files/tools/results_ude/result__history.tsv) | 21 × 4 | 1.3 KB |
    | [result/predictions.tsv](files/tools/results_ude/result__predictions.tsv) | 38 × 7 | 3.5 KB |
    | [result/reactions.tsv](files/tools/results_ude/result__reactions.tsv) | 18 × 6 | 2.2 KB |
    | [results/petab/conditions.tsv](files/tools/results_ude/results__petab__conditions.tsv) | 1 × 1 | 15 B |
    | [results/petab/measurements.tsv](files/tools/results_ude/results__petab__measurements.tsv) | 38 × 4 | 1.8 KB |
    | [results/petab/observables.tsv](files/tools/results_ude/results__petab__observables.tsv) | 5 × 5 | 650 B |
    | [results/petab/parameters.tsv](files/tools/results_ude/results__petab__parameters.tsv) | 22 × 11 | 4.4 KB |
    | [results/petab/phoskintime_reference.tsv](files/tools/results_ude/results__petab__phoskintime_reference.tsv) | 38 × 5 | 2.7 KB |

??? note "6 other files"

    - `result/correction.eqx` (16.1 KB)
    - `result/settings.json` (969 B)
    - `result/summary.json` (182 B)
    - `results/petab/model.xml` (41.5 KB)
    - `results/petab/phoskintime_reference.json` (1.4 KB)
    - `results/petab/problem.yaml` (199 B)

## Every file

The run wrote 1525 files (107.6 MB) under its folder:

| folder | files | size |
|---|---|---|
| `.run/pktmodels/.gitignore` | 1 | 2 B |
| `.run/pktmodels/2026-12-24T22-30-40` | 115 | 7.2 MB |
| `studies/il2-rivals/combinatorial` | 345 | 24.6 MB |
| `studies/il2-rivals/saturation` | 345 | 24.6 MB |
| `studies/il2-rivals/sequential` | 345 | 24.8 MB |
| `studies/il2/.pktmodels` | 4 | 3.1 KB |
| `studies/il2/README.md` | 1 | 885 B |
| `studies/il2/config.toml` | 1 | 26.5 KB |
| `studies/il2/data.xlsx` | 1 | 8.4 KB |
| `studies/il2/ids.csv` | 1 | 634 B |
| `studies/il2/ids_input.csv` | 1 | 181 B |
| `studies/il2/mechanism.toml` | 1 | 7.0 KB |
| `studies/il2/network` | 3 | 11.2 KB |
| `studies/il2/priors_lognormal.toml` | 1 | 2.8 KB |
| `studies/il2/results` | 263 | 11.6 MB |
| `studies/il2/results_kinopt` | 43 | 7.5 MB |
| `studies/il2/results_ptmcurve` | 9 | 967.2 KB |
| `studies/il2/results_tfopt` | 27 | 6.1 MB |
| `studies/il2/results_ude` | 14 | 77.0 KB |
| `studies/il2/sources` | 4 | 4.8 KB |

??? note "All of them"

    - `.run/pktmodels/.gitignore` (2 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2.html` (2.7 MB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/01_data_coverage.pdf` (20.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/02_curves.pdf` (15.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/03_velocity.pdf` (16.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/06_network_around_JAK1__depth_1.pdf` (13.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/07_kinase_activity.pdf` (13.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/08_kinase_contributions.pdf` (14.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/09_kinase_knockouts.pdf` (19.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/11_TF_load.pdf` (12.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/12_TF_diagram.pdf` (577.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/13_model_fit.pdf` (17.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/15_sensitivity.pdf` (10.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/18_rivals_STAT5A_Y694.pdf` (11.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/19_knockout_JAK1.pdf` (15.1 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/20_inhibit_JAK1_0_8.pdf` (15.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/21_dose_response_JAK1.pdf` (16.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/22_pulse_JAK1_off_30_tau_5.pdf` (16.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/23_cut_JAK1____STAT5A_Y694.pdf` (15.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/figures/25_model_gaps.pdf` (14.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model.omex` (48.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/README.md` (7.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/equations.md` (17.1 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments.sedml` (31.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/model.xml` (41.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/model.xml` (41.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/observables.tsv` (676 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/petab/problem.yaml` (195 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/model/phoskintime_model_standards_report.json` (7.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/report.html` (2.7 MB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/04_series_changing__q_mod_f____0_05.csv` (518 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/05_regulators_of_STAT5A_Y694.csv` (172 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/10_fragile_targets.csv` (423 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/14_parameters.csv` (49.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/16_steady_state.csv` (835 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/17_rivals.csv` (1.1 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/il2/tables/24_next_experiment.csv` (478 B)
    - `.run/pktmodels/2026-12-24T22-30-40/il2_equations.md` (16.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/arrays/matrix_W_site_kinase.npy` (144 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/arrays/matrix_tf_target_tf.npy` (144 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/manifest.json` (37.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/conditions.tsv` (15 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/measurements.tsv` (1.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/model.xml` (47.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/observables.tsv` (690 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/parameters.tsv` (3.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/phoskintime_reference.json` (1.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/phoskintime_reference.tsv` (2.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v1/problem.yaml` (199 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/measurements.tsv` (1.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/model.xml` (47.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/observables.tsv` (716 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/parameters.tsv` (2.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/petab/v2/problem.yaml` (195 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/command.txt` (515 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/config_resolved.yaml` (11.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/console.log` (26.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/fitted_params_picked.json` (591 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/00_kinase_net.csv` (64 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/01_tf_net.csv` (42 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/02_ms.csv` (871 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/03_rna.csv` (110 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/04_results_kinopt.kinopt.zip` (75.7 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/05_results_tfopt.tfopt.zip` (87.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/inputs/06_conditions.csv` (102 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/metadata.json` (62.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/mode_metadata.json` (436 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/model/model.xml` (40.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/parameter_status.csv` (3.3 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/priors_resolved.csv` (5.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/config.toml` (27.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/README.md` (885 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/config.toml` (26.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/data.xlsx` (8.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/ids.csv` (634 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/ids_input.csv` (181 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/mechanism.toml` (7.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/network/edges.parquet` (5.9 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/network/manifest.json` (736 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/network/nodes.parquet` (4.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/priors_lognormal.toml` (2.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.csv` (2.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.design.tsv` (284 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/folder/sources/phospho.instrument.txt` (866 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/conditions.csv` (102 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/entities.csv` (261 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/kinase_net.csv` (64 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/ms.csv` (871 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/rna.csv` (110 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/tf_net.csv` (42 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/inputs/tf_signs.csv` (101 B)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/provenance/study/study.json` (8.6 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/kinase_activity.parquet` (7.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/matrix_labels.parquet` (1.4 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/metrics.parquet` (2.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/multistart.parquet` (2.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/parameter_provenance.parquet` (4.2 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/parameters.parquet` (9.5 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/sensitivity.parquet` (3.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/state_index.parquet` (1.8 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/steady_state.parquet` (2.0 KB)
    - `.run/pktmodels/2026-12-24T22-30-40/results.pkt/tables/trajectories.parquet` (4.1 KB)
    - `studies/il2-rivals/combinatorial/.pktmodels/steps.json` (505 B)
    - `studies/il2-rivals/combinatorial/README.md` (885 B)
    - `studies/il2-rivals/combinatorial/config.toml` (26.5 KB)
    - `studies/il2-rivals/combinatorial/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/combinatorial/ids.csv` (634 B)
    - `studies/il2-rivals/combinatorial/ids_input.csv` (181 B)
    - `studies/il2-rivals/combinatorial/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/combinatorial/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/combinatorial/network/manifest.json` (736 B)
    - `studies/il2-rivals/combinatorial/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/combinatorial/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/combinatorial/results/S_rates_report.pdf` (26.8 KB)
    - `studies/il2-rivals/combinatorial/results/__main___20261224.log` (26.7 KB)
    - `studies/il2-rivals/combinatorial/results/artifacts/progress.jsonl` (9.7 KB)
    - `studies/il2-rivals/combinatorial/results/command.txt` (557 B)
    - `studies/il2-rivals/combinatorial/results/config_resolved.yaml` (12.0 KB)
    - `studies/il2-rivals/combinatorial/results/console.log` (26.7 KB)
    - `studies/il2-rivals/combinatorial/results/diagnostics/dense_kinase_drive.csv` (28.2 KB)
    - `studies/il2-rivals/combinatorial/results/diagnostics/dense_trajectories.csv` (154.3 KB)
    - `studies/il2-rivals/combinatorial/results/fitted_params_picked.json` (582 B)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit.png` (239.8 KB)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit_Phosphorylation.png` (220.9 KB)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit_Protein.png` (179.2 KB)
    - `studies/il2-rivals/combinatorial/results/goodness_of_fit_RNA.png` (234.2 KB)
    - `studies/il2-rivals/combinatorial/results/initial_conditions_y0.csv` (373 B)
    - `studies/il2-rivals/combinatorial/results/inputs/dataset_manifest.json` (4.2 KB)
    - `studies/il2-rivals/combinatorial/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2-rivals/combinatorial/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2-rivals/combinatorial/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/network_diagnostics_summary.json` (1002 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2-rivals/combinatorial/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2-rivals/combinatorial/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_diagnostics_summary.json` (867 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_A_i.png` (34.6 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_B_i.png` (34.9 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_C_i.png` (31.1 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_D_i.png` (32.4 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_Dp_i.png` (31.3 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_E_i.png` (32.2 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_c_k.png` (28.8 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/parameter_distribution_tf_scale.png` (28.4 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/physical_parameter_group_summary.csv` (842 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/physical_parameters_tidy.csv` (846 B)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/raw_theta_bound_flags.csv` (3.7 KB)
    - `studies/il2-rivals/combinatorial/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (541 B)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_phospho_amplitudes.png` (30.3 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_protein_amplitudes.png` (32.2 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/top_rna_amplitudes.png` (29.2 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/trajectory_feature_summary.json` (1.7 KB)
    - `studies/il2-rivals/combinatorial/results/insights/trajectory_features/trajectory_features.csv` (3.0 KB)
    - `studies/il2-rivals/combinatorial/results/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/combinatorial/results/kinase_activities_plot.png` (31.2 KB)
    - `studies/il2-rivals/combinatorial/results/logs/__main___20261224.log` (26.0 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (846 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (2.3 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.model.network_20261224.log` (545 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.run.export_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (998 B)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2-rivals/combinatorial/results/metadata.json` (63.7 KB)
    - `studies/il2-rivals/combinatorial/results/mode_metadata.json` (436 B)
    - `studies/il2-rivals/combinatorial/results/model/model.xml` (40.3 KB)
    - `studies/il2-rivals/combinatorial/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/combinatorial/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/combinatorial/results/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/fit.json` (925 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/lower.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/multistart_solutions.npy` (480 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/model_spec/spec.json` (15.9 KB)
    - `studies/il2-rivals/combinatorial/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_spec/upper.npy` (304 B)
    - `studies/il2-rivals/combinatorial/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/combinatorial/results/network_W_global.csv` (97 B)
    - `studies/il2-rivals/combinatorial/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/combinatorial/results/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/combinatorial/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2-rivals/combinatorial/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2-rivals/combinatorial/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2-rivals/combinatorial/results/optimization/best_fit.csv` (756 B)
    - `studies/il2-rivals/combinatorial/results/optimization/frechet_selection.csv` (193 B)
    - `studies/il2-rivals/combinatorial/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2-rivals/combinatorial/results/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/combinatorial/results/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.data.io_20261224.log` (6.4 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (846 B)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (2.3 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.model.network_20261224.log` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.run.export_20261224.log` (2.1 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (998 B)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/picked_objectives.json` (611 B)
    - `studies/il2-rivals/combinatorial/results/plots/S_rates_report.pdf` (26.8 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit.png` (239.8 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit_Phosphorylation.png` (220.9 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit_Protein.png` (179.2 KB)
    - `studies/il2-rivals/combinatorial/results/plots/goodness_of_fit_RNA.png` (234.2 KB)
    - `studies/il2-rivals/combinatorial/results/plots/kinase_activities_plot.png` (31.2 KB)
    - `studies/il2-rivals/combinatorial/results/plots/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/combinatorial/results/plots/sensitivity_mu_star.png` (102.0 KB)
    - `studies/il2-rivals/combinatorial/results/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/model.xml` (47.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/observables.tsv` (678 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/model.xml` (47.7 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/observables.tsv` (704 B)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/combinatorial/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2-rivals/combinatorial/results/progress.jsonl` (15.6 KB)
    - `studies/il2-rivals/combinatorial/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/combinatorial/results/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/combinatorial/results/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/combinatorial/results/results.pkt.zip` (271.6 KB)
    - `studies/il2-rivals/combinatorial/results/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/combinatorial/results/sensitivity_indices.csv` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_mu_star.png` (102.0 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_parameter_bounds.csv` (1000 B)
    - `studies/il2-rivals/combinatorial/results/sensitivity_perturbations/cloud_P42229.png` (469.7 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_perturbations/cloud_P51692.png` (468.5 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_perturbations/cloud_Q9NSE2.png` (485.0 KB)
    - `studies/il2-rivals/combinatorial/results/sensitivity_trajectories.csv` (473 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model.omex` (48.6 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/cellml/model.cellml` (28.3 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/equations.md` (17.0 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments.sedml` (31.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (263 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (264 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/model.xml` (41.1 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/model.xml` (41.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/observables.tsv` (664 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.4 KB)
    - `studies/il2-rivals/combinatorial/results/standards/phoskintime_model_standards_report.json` (7.6 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_S_all.csv` (46 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_S_all_hist.png` (79.2 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_convergence.csv` (193 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (160 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_dy_hist.png` (69.5 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (121.8 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_kinase_drive.csv` (75 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_method.json` (270 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (160 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_protein_summary.csv` (446 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_dy.csv` (327 B)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_kinase_drive.png` (83.2 KB)
    - `studies/il2-rivals/combinatorial/results/steady_state_summary/steady_state_top_phos_fraction.png` (81.5 KB)
    - `studies/il2-rivals/combinatorial/results/study/config.toml` (27.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/README.md` (885 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/ids.csv` (634 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/combinatorial/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/entities.csv` (261 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/ms.csv` (871 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/rna.csv` (110 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2-rivals/combinatorial/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2-rivals/combinatorial/results/study/study.json` (8.7 KB)
    - `studies/il2-rivals/combinatorial/results/tables/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/combinatorial/results/tables/fitted_params_picked.json` (582 B)
    - `studies/il2-rivals/combinatorial/results/tables/initial_conditions_y0.csv` (373 B)
    - `studies/il2-rivals/combinatorial/results/tables/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/combinatorial/results/tables/mode_metadata.json` (436 B)
    - `studies/il2-rivals/combinatorial/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/combinatorial/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/combinatorial/results/tables/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/combinatorial/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/combinatorial/results/tables/network_W_global.csv` (97 B)
    - `studies/il2-rivals/combinatorial/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/combinatorial/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/combinatorial/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/combinatorial/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/combinatorial/results/tables/picked_objectives.json` (611 B)
    - `studies/il2-rivals/combinatorial/results/tables/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/combinatorial/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/combinatorial/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/combinatorial/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_indices.csv` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_parameter_bounds.csv` (1000 B)
    - `studies/il2-rivals/combinatorial/results/tables/sensitivity_trajectories.csv` (473 B)
    - `studies/il2-rivals/combinatorial/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/bundle.json` (163.7 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/model.json` (15.8 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/model.wasm` (15.3 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/model.xml` (77.3 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2-rivals/combinatorial/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2-rivals/combinatorial/results/webapp/sbml/model.xml` (71.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/report.html` (2.5 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2-rivals/combinatorial/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2-rivals/combinatorial/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2-rivals/combinatorial/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/report.html` (9.5 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2-rivals/combinatorial/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2-rivals/combinatorial/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/combinatorial/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/combinatorial/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/combinatorial/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/saturation/.pktmodels/steps.json` (502 B)
    - `studies/il2-rivals/saturation/README.md` (885 B)
    - `studies/il2-rivals/saturation/config.toml` (26.5 KB)
    - `studies/il2-rivals/saturation/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/saturation/ids.csv` (634 B)
    - `studies/il2-rivals/saturation/ids_input.csv` (181 B)
    - `studies/il2-rivals/saturation/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/saturation/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/saturation/network/manifest.json` (736 B)
    - `studies/il2-rivals/saturation/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/saturation/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/saturation/results/S_rates_picked.csv` (387 B)
    - `studies/il2-rivals/saturation/results/S_rates_report.pdf` (26.7 KB)
    - `studies/il2-rivals/saturation/results/__main___20261224.log` (26.5 KB)
    - `studies/il2-rivals/saturation/results/artifacts/progress.jsonl` (8.7 KB)
    - `studies/il2-rivals/saturation/results/command.txt` (551 B)
    - `studies/il2-rivals/saturation/results/config_resolved.yaml` (11.9 KB)
    - `studies/il2-rivals/saturation/results/console.log` (26.5 KB)
    - `studies/il2-rivals/saturation/results/diagnostics/dense_kinase_drive.csv` (27.4 KB)
    - `studies/il2-rivals/saturation/results/diagnostics/dense_trajectories.csv` (156.2 KB)
    - `studies/il2-rivals/saturation/results/fitted_params_picked.json` (577 B)
    - `studies/il2-rivals/saturation/results/goodness_of_fit.png` (291.2 KB)
    - `studies/il2-rivals/saturation/results/goodness_of_fit_Phosphorylation.png` (254.3 KB)
    - `studies/il2-rivals/saturation/results/goodness_of_fit_Protein.png` (170.2 KB)
    - `studies/il2-rivals/saturation/results/goodness_of_fit_RNA.png` (238.4 KB)
    - `studies/il2-rivals/saturation/results/initial_conditions_y0.csv` (229 B)
    - `studies/il2-rivals/saturation/results/inputs/dataset_manifest.json` (4.1 KB)
    - `studies/il2-rivals/saturation/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2-rivals/saturation/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2-rivals/saturation/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2-rivals/saturation/results/insights/network/network_diagnostics_summary.json` (990 B)
    - `studies/il2-rivals/saturation/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2-rivals/saturation/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2-rivals/saturation/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2-rivals/saturation/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_diagnostics_summary.json` (855 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_A_i.png` (34.3 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_B_i.png` (33.9 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_C_i.png` (28.4 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_D_i.png` (29.0 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_Dp_i.png` (28.3 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_E_i.png` (32.2 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_c_k.png` (28.7 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/parameter_distribution_tf_scale.png` (28.4 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/physical_parameter_group_summary.csv` (836 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/physical_parameters_tidy.csv` (841 B)
    - `studies/il2-rivals/saturation/results/insights/parameters/raw_theta_bound_flags.csv` (3.8 KB)
    - `studies/il2-rivals/saturation/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (541 B)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_phospho_amplitudes.png` (30.4 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_protein_amplitudes.png` (32.3 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/top_rna_amplitudes.png` (29.0 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/trajectory_feature_summary.json` (1.7 KB)
    - `studies/il2-rivals/saturation/results/insights/trajectory_features/trajectory_features.csv` (3.1 KB)
    - `studies/il2-rivals/saturation/results/kinase_activities_dynamic.csv` (27.4 KB)
    - `studies/il2-rivals/saturation/results/kinase_activities_plot.png` (34.2 KB)
    - `studies/il2-rivals/saturation/results/logs/__main___20261224.log` (25.8 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.1 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/saturation/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2-rivals/saturation/results/metadata.json` (63.5 KB)
    - `studies/il2-rivals/saturation/results/mode_metadata.json` (436 B)
    - `studies/il2-rivals/saturation/results/model/model.xml` (41.4 KB)
    - `studies/il2-rivals/saturation/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/saturation/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/saturation/results/model_parameters_kinases.csv` (89 B)
    - `studies/il2-rivals/saturation/results/model_spec/fit.json` (920 B)
    - `studies/il2-rivals/saturation/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2-rivals/saturation/results/model_spec/lower.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/multistart_solutions.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2-rivals/saturation/results/model_spec/spec.json` (15.9 KB)
    - `studies/il2-rivals/saturation/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_spec/upper.npy` (304 B)
    - `studies/il2-rivals/saturation/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/saturation/results/network_W_global.csv` (97 B)
    - `studies/il2-rivals/saturation/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/saturation/results/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/saturation/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2-rivals/saturation/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2-rivals/saturation/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2-rivals/saturation/results/optimization/best_fit.csv` (764 B)
    - `studies/il2-rivals/saturation/results/optimization/frechet_selection.csv` (192 B)
    - `studies/il2-rivals/saturation/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2-rivals/saturation/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2-rivals/saturation/results/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/saturation/results/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.data.io_20261224.log` (6.3 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/saturation/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2-rivals/saturation/results/picked_objectives.json` (606 B)
    - `studies/il2-rivals/saturation/results/plots/S_rates_report.pdf` (26.7 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit.png` (291.2 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit_Phosphorylation.png` (254.3 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit_Protein.png` (170.2 KB)
    - `studies/il2-rivals/saturation/results/plots/goodness_of_fit_RNA.png` (238.4 KB)
    - `studies/il2-rivals/saturation/results/plots/kinase_activities_plot.png` (34.2 KB)
    - `studies/il2-rivals/saturation/results/plots/residuals_analysis.png` (43.5 KB)
    - `studies/il2-rivals/saturation/results/plots/sensitivity_mu_star.png` (99.2 KB)
    - `studies/il2-rivals/saturation/results/priors_resolved.csv` (5.4 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/model.xml` (48.8 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/observables.tsv` (690 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/model.xml` (48.8 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/observables.tsv` (716 B)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/saturation/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2-rivals/saturation/results/progress.jsonl` (14.5 KB)
    - `studies/il2-rivals/saturation/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/saturation/results/residuals_analysis.png` (43.5 KB)
    - `studies/il2-rivals/saturation/results/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/saturation/results/results.pkt.zip` (271.6 KB)
    - `studies/il2-rivals/saturation/results/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/saturation/results/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_mu_star.png` (99.2 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_parameter_bounds.csv` (991 B)
    - `studies/il2-rivals/saturation/results/sensitivity_perturbations/cloud_P42229.png` (366.1 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_perturbations/cloud_P51692.png` (435.5 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_perturbations/cloud_Q9NSE2.png` (437.6 KB)
    - `studies/il2-rivals/saturation/results/sensitivity_trajectories.csv` (472 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model.omex` (48.8 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/cellml/model.cellml` (29.3 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/cellml/model.rdf` (19.6 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/equations.md` (17.3 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (263 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (264 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/model.xml` (42.2 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/model.xml` (42.5 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/observables.tsv` (676 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.1 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.4 KB)
    - `studies/il2-rivals/saturation/results/standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_S_all.csv` (44 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_S_all_hist.png` (79.1 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_convergence.csv` (213 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (161 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_dy_hist.png` (69.9 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (118.6 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_kinase_drive.csv` (73 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_method.json` (267 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (161 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_protein_summary.csv` (452 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_dy.csv` (322 B)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_kinase_drive.png` (79.5 KB)
    - `studies/il2-rivals/saturation/results/steady_state_summary/steady_state_top_phos_fraction.png` (87.6 KB)
    - `studies/il2-rivals/saturation/results/study/config.toml` (27.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/README.md` (885 B)
    - `studies/il2-rivals/saturation/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2-rivals/saturation/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/saturation/results/study/folder/ids.csv` (634 B)
    - `studies/il2-rivals/saturation/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2-rivals/saturation/results/study/folder/mechanism.toml` (7.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/saturation/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2-rivals/saturation/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/saturation/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/saturation/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/saturation/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2-rivals/saturation/results/study/inputs/entities.csv` (261 B)
    - `studies/il2-rivals/saturation/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2-rivals/saturation/results/study/inputs/ms.csv` (871 B)
    - `studies/il2-rivals/saturation/results/study/inputs/rna.csv` (110 B)
    - `studies/il2-rivals/saturation/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2-rivals/saturation/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2-rivals/saturation/results/study/study.json` (8.7 KB)
    - `studies/il2-rivals/saturation/results/tables/S_rates_picked.csv` (387 B)
    - `studies/il2-rivals/saturation/results/tables/fitted_params_picked.json` (577 B)
    - `studies/il2-rivals/saturation/results/tables/initial_conditions_y0.csv` (229 B)
    - `studies/il2-rivals/saturation/results/tables/kinase_activities_dynamic.csv` (27.4 KB)
    - `studies/il2-rivals/saturation/results/tables/mode_metadata.json` (436 B)
    - `studies/il2-rivals/saturation/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/saturation/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/saturation/results/tables/model_parameters_kinases.csv` (89 B)
    - `studies/il2-rivals/saturation/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/saturation/results/tables/network_W_global.csv` (97 B)
    - `studies/il2-rivals/saturation/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/saturation/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/saturation/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/saturation/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/saturation/results/tables/picked_objectives.json` (606 B)
    - `studies/il2-rivals/saturation/results/tables/priors_resolved.csv` (5.4 KB)
    - `studies/il2-rivals/saturation/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/saturation/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/saturation/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_indices_by_observable.csv` (1.5 KB)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_parameter_bounds.csv` (991 B)
    - `studies/il2-rivals/saturation/results/tables/sensitivity_trajectories.csv` (472 B)
    - `studies/il2-rivals/saturation/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/bundle.json` (184.3 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/model.json` (15.4 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/model.wasm` (15.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/model.xml` (65.5 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2-rivals/saturation/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2-rivals/saturation/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2-rivals/saturation/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2-rivals/saturation/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2-rivals/saturation/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2-rivals/saturation/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2-rivals/saturation/results/webapp/sbml/model.xml` (59.5 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2-rivals/saturation/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2-rivals/saturation/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2-rivals/saturation/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2-rivals/saturation/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2-rivals/saturation/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/report.html` (2.5 KB)
    - `studies/il2-rivals/saturation/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2-rivals/saturation/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2-rivals/saturation/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2-rivals/saturation/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2-rivals/saturation/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2-rivals/saturation/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2-rivals/saturation/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2-rivals/saturation/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2-rivals/saturation/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2-rivals/saturation/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2-rivals/saturation/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2-rivals/saturation/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2-rivals/saturation/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2-rivals/saturation/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2-rivals/saturation/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2-rivals/saturation/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2-rivals/saturation/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2-rivals/saturation/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2-rivals/saturation/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2-rivals/saturation/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2-rivals/saturation/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2-rivals/saturation/results_tfopt/report.html` (9.5 KB)
    - `studies/il2-rivals/saturation/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2-rivals/saturation/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2-rivals/saturation/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2-rivals/saturation/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2-rivals/saturation/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2-rivals/saturation/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/saturation/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/saturation/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/saturation/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/sequential/.pktmodels/steps.json` (502 B)
    - `studies/il2-rivals/sequential/README.md` (885 B)
    - `studies/il2-rivals/sequential/config.toml` (26.5 KB)
    - `studies/il2-rivals/sequential/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/sequential/ids.csv` (634 B)
    - `studies/il2-rivals/sequential/ids_input.csv` (181 B)
    - `studies/il2-rivals/sequential/mechanism.toml` (6.8 KB)
    - `studies/il2-rivals/sequential/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/sequential/network/manifest.json` (736 B)
    - `studies/il2-rivals/sequential/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/sequential/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/sequential/results/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/sequential/results/S_rates_report.pdf` (27.0 KB)
    - `studies/il2-rivals/sequential/results/__main___20261224.log` (26.8 KB)
    - `studies/il2-rivals/sequential/results/artifacts/progress.jsonl` (9.7 KB)
    - `studies/il2-rivals/sequential/results/command.txt` (551 B)
    - `studies/il2-rivals/sequential/results/config_resolved.yaml` (11.9 KB)
    - `studies/il2-rivals/sequential/results/console.log` (26.8 KB)
    - `studies/il2-rivals/sequential/results/diagnostics/dense_kinase_drive.csv` (28.3 KB)
    - `studies/il2-rivals/sequential/results/diagnostics/dense_trajectories.csv` (157.3 KB)
    - `studies/il2-rivals/sequential/results/fitted_params_picked.json` (591 B)
    - `studies/il2-rivals/sequential/results/goodness_of_fit.png` (292.2 KB)
    - `studies/il2-rivals/sequential/results/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2-rivals/sequential/results/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2-rivals/sequential/results/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2-rivals/sequential/results/initial_conditions_y0.csv` (230 B)
    - `studies/il2-rivals/sequential/results/inputs/dataset_manifest.json` (4.1 KB)
    - `studies/il2-rivals/sequential/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2-rivals/sequential/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2-rivals/sequential/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2-rivals/sequential/results/insights/network/network_diagnostics_summary.json` (990 B)
    - `studies/il2-rivals/sequential/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2-rivals/sequential/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2-rivals/sequential/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2-rivals/sequential/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_diagnostics_summary.json` (855 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_A_i.png` (35.2 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_B_i.png` (34.0 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_C_i.png` (35.5 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_D_i.png` (32.5 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_Dp_i.png` (29.1 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_E_i.png` (32.1 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_c_k.png` (28.6 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/parameter_distribution_tf_scale.png` (28.5 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/physical_parameter_group_summary.csv` (864 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/physical_parameters_tidy.csv` (855 B)
    - `studies/il2-rivals/sequential/results/insights/parameters/raw_theta_bound_flags.csv` (3.8 KB)
    - `studies/il2-rivals/sequential/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (944 B)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_phospho_amplitudes.png` (25.9 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_protein_amplitudes.png` (32.1 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/top_rna_amplitudes.png` (29.1 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/trajectory_feature_summary.json` (1.7 KB)
    - `studies/il2-rivals/sequential/results/insights/trajectory_features/trajectory_features.csv` (3.1 KB)
    - `studies/il2-rivals/sequential/results/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/sequential/results/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2-rivals/sequential/results/logs/__main___20261224.log` (26.1 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.1 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/sequential/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2-rivals/sequential/results/metadata.json` (63.5 KB)
    - `studies/il2-rivals/sequential/results/mode_metadata.json` (436 B)
    - `studies/il2-rivals/sequential/results/model/model.xml` (40.4 KB)
    - `studies/il2-rivals/sequential/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/sequential/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/sequential/results/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/sequential/results/model_spec/fit.json` (931 B)
    - `studies/il2-rivals/sequential/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2-rivals/sequential/results/model_spec/lower.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_spec/multistart_solutions.npy` (480 B)
    - `studies/il2-rivals/sequential/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2-rivals/sequential/results/model_spec/spec.json` (15.8 KB)
    - `studies/il2-rivals/sequential/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_spec/upper.npy` (304 B)
    - `studies/il2-rivals/sequential/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/sequential/results/network_W_global.csv` (97 B)
    - `studies/il2-rivals/sequential/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/sequential/results/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/sequential/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2-rivals/sequential/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2-rivals/sequential/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2-rivals/sequential/results/optimization/best_fit.csv` (758 B)
    - `studies/il2-rivals/sequential/results/optimization/frechet_selection.csv` (194 B)
    - `studies/il2-rivals/sequential/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2-rivals/sequential/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2-rivals/sequential/results/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/sequential/results/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.data.io_20261224.log` (6.3 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (844 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.8 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.run.export_20261224.log` (2.0 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (989 B)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.5 KB)
    - `studies/il2-rivals/sequential/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2-rivals/sequential/results/picked_objectives.json` (618 B)
    - `studies/il2-rivals/sequential/results/plots/S_rates_report.pdf` (27.0 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit.png` (292.2 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2-rivals/sequential/results/plots/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2-rivals/sequential/results/plots/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2-rivals/sequential/results/plots/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/sequential/results/plots/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2-rivals/sequential/results/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/model.xml` (47.8 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/observables.tsv` (690 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/model.xml` (47.8 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/observables.tsv` (716 B)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/sequential/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2-rivals/sequential/results/progress.jsonl` (15.6 KB)
    - `studies/il2-rivals/sequential/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/sequential/results/residuals_analysis.png` (42.9 KB)
    - `studies/il2-rivals/sequential/results/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/sequential/results/results.pkt.zip` (271.4 KB)
    - `studies/il2-rivals/sequential/results/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/sequential/results/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2-rivals/sequential/results/sensitivity_perturbations/cloud_P42229.png` (477.0 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_perturbations/cloud_P51692.png` (475.6 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_perturbations/cloud_Q9NSE2.png` (346.4 KB)
    - `studies/il2-rivals/sequential/results/sensitivity_trajectories.csv` (475 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model.omex` (48.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/cellml/model.rdf` (19.6 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/equations.md` (17.1 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/model.xml` (41.2 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/model.xml` (41.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/observables.tsv` (676 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `studies/il2-rivals/sequential/results/standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_S_all.csv` (46 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_S_all_hist.png` (79.2 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_convergence.csv` (212 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (161 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_dy_hist.png` (79.9 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (119.4 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_kinase_drive.csv` (74 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_method.json` (268 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (161 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_protein_summary.csv` (451 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_dy.csv` (326 B)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_kinase_drive.png` (79.4 KB)
    - `studies/il2-rivals/sequential/results/steady_state_summary/steady_state_top_phos_fraction.png` (90.4 KB)
    - `studies/il2-rivals/sequential/results/study/config.toml` (27.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/README.md` (885 B)
    - `studies/il2-rivals/sequential/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2-rivals/sequential/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2-rivals/sequential/results/study/folder/ids.csv` (634 B)
    - `studies/il2-rivals/sequential/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2-rivals/sequential/results/study/folder/mechanism.toml` (6.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2-rivals/sequential/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2-rivals/sequential/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2-rivals/sequential/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/sequential/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2-rivals/sequential/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2-rivals/sequential/results/study/inputs/entities.csv` (261 B)
    - `studies/il2-rivals/sequential/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2-rivals/sequential/results/study/inputs/ms.csv` (871 B)
    - `studies/il2-rivals/sequential/results/study/inputs/rna.csv` (110 B)
    - `studies/il2-rivals/sequential/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2-rivals/sequential/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2-rivals/sequential/results/study/study.json` (8.7 KB)
    - `studies/il2-rivals/sequential/results/tables/S_rates_picked.csv` (397 B)
    - `studies/il2-rivals/sequential/results/tables/fitted_params_picked.json` (591 B)
    - `studies/il2-rivals/sequential/results/tables/initial_conditions_y0.csv` (230 B)
    - `studies/il2-rivals/sequential/results/tables/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2-rivals/sequential/results/tables/mode_metadata.json` (436 B)
    - `studies/il2-rivals/sequential/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2-rivals/sequential/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2-rivals/sequential/results/tables/model_parameters_kinases.csv` (90 B)
    - `studies/il2-rivals/sequential/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2-rivals/sequential/results/tables/network_W_global.csv` (97 B)
    - `studies/il2-rivals/sequential/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2-rivals/sequential/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2-rivals/sequential/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2-rivals/sequential/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2-rivals/sequential/results/tables/picked_objectives.json` (618 B)
    - `studies/il2-rivals/sequential/results/tables/priors_resolved.csv` (5.5 KB)
    - `studies/il2-rivals/sequential/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2-rivals/sequential/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2-rivals/sequential/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2-rivals/sequential/results/tables/sensitivity_trajectories.csv` (475 B)
    - `studies/il2-rivals/sequential/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/bundle.json` (163.9 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/model.json` (15.4 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/model.wasm` (15.2 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/model.xml` (76.8 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2-rivals/sequential/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2-rivals/sequential/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2-rivals/sequential/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2-rivals/sequential/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2-rivals/sequential/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2-rivals/sequential/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2-rivals/sequential/results/webapp/sbml/model.xml` (70.8 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2-rivals/sequential/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2-rivals/sequential/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2-rivals/sequential/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2-rivals/sequential/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2-rivals/sequential/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/report.html` (2.5 KB)
    - `studies/il2-rivals/sequential/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2-rivals/sequential/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2-rivals/sequential/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2-rivals/sequential/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2-rivals/sequential/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2-rivals/sequential/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2-rivals/sequential/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2-rivals/sequential/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2-rivals/sequential/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2-rivals/sequential/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2-rivals/sequential/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2-rivals/sequential/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2-rivals/sequential/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2-rivals/sequential/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2-rivals/sequential/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2-rivals/sequential/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2-rivals/sequential/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2-rivals/sequential/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2-rivals/sequential/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2-rivals/sequential/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2-rivals/sequential/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2-rivals/sequential/results_tfopt/report.html` (9.5 KB)
    - `studies/il2-rivals/sequential/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2-rivals/sequential/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2-rivals/sequential/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2-rivals/sequential/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2-rivals/sequential/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2-rivals/sequential/sources/phospho.csv` (2.8 KB)
    - `studies/il2-rivals/sequential/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2-rivals/sequential/sources/phospho.design.tsv` (284 B)
    - `studies/il2-rivals/sequential/sources/phospho.instrument.txt` (866 B)
    - `studies/il2/.pktmodels/curves/entities.csv` (162 B)
    - `studies/il2/.pktmodels/curves/id_map.csv` (535 B)
    - `studies/il2/.pktmodels/network/entities.csv` (181 B)
    - `studies/il2/.pktmodels/steps.json` (2.2 KB)
    - `studies/il2/README.md` (885 B)
    - `studies/il2/config.toml` (26.5 KB)
    - `studies/il2/data.xlsx` (8.4 KB)
    - `studies/il2/ids.csv` (634 B)
    - `studies/il2/ids_input.csv` (181 B)
    - `studies/il2/mechanism.toml` (7.0 KB)
    - `studies/il2/network/edges.parquet` (5.9 KB)
    - `studies/il2/network/manifest.json` (736 B)
    - `studies/il2/network/nodes.parquet` (4.6 KB)
    - `studies/il2/priors_lognormal.toml` (2.8 KB)
    - `studies/il2/results/S_rates_picked.csv` (397 B)
    - `studies/il2/results/S_rates_report.pdf` (27.0 KB)
    - `studies/il2/results/__main___20261224.log` (26.4 KB)
    - `studies/il2/results/analysis/design/experiment_design_report.md` (2.4 KB)
    - `studies/il2/results/analysis/design/record.json` (1.1 KB)
    - `studies/il2/results/analysis/design/results/experiment_design.json` (363.6 KB)
    - `studies/il2/results/artifacts/progress.jsonl` (10.8 KB)
    - `studies/il2/results/command.txt` (515 B)
    - `studies/il2/results/config_resolved.yaml` (11.5 KB)
    - `studies/il2/results/console.log` (26.4 KB)
    - `studies/il2/results/diagnostics/dense_kinase_drive.csv` (28.3 KB)
    - `studies/il2/results/diagnostics/dense_trajectories.csv` (157.3 KB)
    - `studies/il2/results/fitted_params_picked.json` (591 B)
    - `studies/il2/results/goodness_of_fit.png` (292.2 KB)
    - `studies/il2/results/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2/results/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2/results/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2/results/initial_conditions_y0.csv` (230 B)
    - `studies/il2/results/inputs/dataset_manifest.json` (3.9 KB)
    - `studies/il2/results/inputs/validation_report.json` (1.1 KB)
    - `studies/il2/results/insights/network/kinase_outdegree_hist.png` (30.6 KB)
    - `studies/il2/results/insights/network/kinase_support.csv` (161 B)
    - `studies/il2/results/insights/network/network_diagnostics_summary.json` (918 B)
    - `studies/il2/results/insights/network/protein_observability.csv` (363 B)
    - `studies/il2/results/insights/network/site_indegree_hist.png` (33.4 KB)
    - `studies/il2/results/insights/network/site_topology.csv` (152 B)
    - `studies/il2/results/insights/network/tf_support.csv` (83 B)
    - `studies/il2/results/insights/parameters/parameter_diagnostics_summary.json` (783 B)
    - `studies/il2/results/insights/parameters/parameter_distribution_A_i.png` (35.2 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_B_i.png` (34.0 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_C_i.png` (35.5 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_D_i.png` (32.5 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_Dp_i.png` (29.1 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_E_i.png` (32.1 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_c_k.png` (28.6 KB)
    - `studies/il2/results/insights/parameters/parameter_distribution_tf_scale.png` (28.5 KB)
    - `studies/il2/results/insights/parameters/physical_parameter_group_summary.csv` (864 B)
    - `studies/il2/results/insights/parameters/physical_parameters_tidy.csv` (855 B)
    - `studies/il2/results/insights/parameters/raw_theta_bound_flags.csv` (3.8 KB)
    - `studies/il2/results/insights/parameters/raw_theta_parameters_near_bounds.csv` (944 B)
    - `studies/il2/results/insights/trajectory_features/top_dynamic_entities.csv` (1.8 KB)
    - `studies/il2/results/insights/trajectory_features/top_phospho_amplitudes.png` (25.9 KB)
    - `studies/il2/results/insights/trajectory_features/top_protein_amplitudes.png` (32.1 KB)
    - `studies/il2/results/insights/trajectory_features/top_rna_amplitudes.png` (29.1 KB)
    - `studies/il2/results/insights/trajectory_features/trajectory_feature_summary.json` (1.6 KB)
    - `studies/il2/results/insights/trajectory_features/trajectory_features.csv` (3.1 KB)
    - `studies/il2/results/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2/results/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2/results/logs/__main___20261224.log` (25.7 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.data.io_20261224.log` (2.0 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (826 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.model.build_matrix_20261224.log` (252 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.7 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.model.network_20261224.log` (252 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.run.export_20261224.log` (1.9 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (935 B)
    - `studies/il2/results/logs/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.4 KB)
    - `studies/il2/results/logs/phoskintime.networkmodel.utils_20261224.log` (445 B)
    - `studies/il2/results/metadata.json` (62.4 KB)
    - `studies/il2/results/mode_metadata.json` (436 B)
    - `studies/il2/results/model/model.xml` (40.4 KB)
    - `studies/il2/results/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2/results/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2/results/model_parameters_kinases.csv` (90 B)
    - `studies/il2/results/model_spec/fit.json` (931 B)
    - `studies/il2/results/model_spec/fixed_mask.npy` (150 B)
    - `studies/il2/results/model_spec/lower.npy` (304 B)
    - `studies/il2/results/model_spec/multistart_solutions.npy` (480 B)
    - `studies/il2/results/model_spec/parameter_table.tsv` (2.8 KB)
    - `studies/il2/results/model_spec/spec.json` (15.7 KB)
    - `studies/il2/results/model_spec/theta_hat.npy` (304 B)
    - `studies/il2/results/model_spec/theta_start.npy` (304 B)
    - `studies/il2/results/model_spec/upper.npy` (304 B)
    - `studies/il2/results/model_trajectories.csv` (3.0 KB)
    - `studies/il2/results/network_W_global.csv` (97 B)
    - `studies/il2/results/network_kinase_inputs.csv` (61 B)
    - `studies/il2/results/network_tf_mat.csv` (91 B)
    - `studies/il2/results/observations_scaled/phospho.csv` (829 B)
    - `studies/il2/results/observations_scaled/protein.csv` (703 B)
    - `studies/il2/results/observations_scaled/rna.csv` (298 B)
    - `studies/il2/results/optimization/best_fit.csv` (758 B)
    - `studies/il2/results/optimization/frechet_selection.csv` (194 B)
    - `studies/il2/results/optimization/multistart_parameters.csv` (8.9 KB)
    - `studies/il2/results/optimization/multistart_summary.csv` (2.9 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_0.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_1.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_10.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_11.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_12.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_13.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_14.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_15.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_16.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_17.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_18.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_19.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_2.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_3.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_4.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_5.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_6.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_7.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_8.json` (11.7 KB)
    - `studies/il2/results/optimization/sbmlsim_runs/PetabExperiment_run_9.json` (11.7 KB)
    - `studies/il2/results/parameter_provenance.csv` (899 B)
    - `studies/il2/results/parameter_status.csv` (3.3 KB)
    - `studies/il2/results/phoskintime.networkmodel.data.io_20261224.log` (5.9 KB)
    - `studies/il2/results/phoskintime.networkmodel.fit.fit_sbmlsim_20261224.log` (826 B)
    - `studies/il2/results/phoskintime.networkmodel.fit.posterior_objective_20261224.log` (2.1 KB)
    - `studies/il2/results/phoskintime.networkmodel.model.build_matrix_20261224.log` (754 B)
    - `studies/il2/results/phoskintime.networkmodel.model.initial_conditions_20261224.log` (1.7 KB)
    - `studies/il2/results/phoskintime.networkmodel.model.network_20261224.log` (756 B)
    - `studies/il2/results/phoskintime.networkmodel.run.export_20261224.log` (1.9 KB)
    - `studies/il2/results/phoskintime.networkmodel.uncertainty.sensitivity_20261224.log` (935 B)
    - `studies/il2/results/phoskintime.networkmodel.uncertainty.steady_state_analysis_20261224.log` (1.4 KB)
    - `studies/il2/results/phoskintime.networkmodel.utils_20261224.log` (1.6 KB)
    - `studies/il2/results/picked_objectives.json` (618 B)
    - `studies/il2/results/plots/S_rates_report.pdf` (27.0 KB)
    - `studies/il2/results/plots/goodness_of_fit.png` (292.2 KB)
    - `studies/il2/results/plots/goodness_of_fit_Phosphorylation.png` (238.2 KB)
    - `studies/il2/results/plots/goodness_of_fit_Protein.png` (263.6 KB)
    - `studies/il2/results/plots/goodness_of_fit_RNA.png` (237.8 KB)
    - `studies/il2/results/plots/kinase_activities_plot.png` (33.5 KB)
    - `studies/il2/results/plots/residuals_analysis.png` (42.9 KB)
    - `studies/il2/results/plots/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2/results/priors_resolved.csv` (5.5 KB)
    - `studies/il2/results/problem/petab_v1/conditions.tsv` (15 B)
    - `studies/il2/results/problem/petab_v1/measurements.tsv` (1.8 KB)
    - `studies/il2/results/problem/petab_v1/model.xml` (47.8 KB)
    - `studies/il2/results/problem/petab_v1/observables.tsv` (690 B)
    - `studies/il2/results/problem/petab_v1/parameters.tsv` (3.9 KB)
    - `studies/il2/results/problem/petab_v1/phoskintime_reference.json` (1.4 KB)
    - `studies/il2/results/problem/petab_v1/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2/results/problem/petab_v1/problem.yaml` (199 B)
    - `studies/il2/results/problem/petab_v2/measurements.tsv` (1.7 KB)
    - `studies/il2/results/problem/petab_v2/model.xml` (47.8 KB)
    - `studies/il2/results/problem/petab_v2/observables.tsv` (716 B)
    - `studies/il2/results/problem/petab_v2/parameters.tsv` (2.9 KB)
    - `studies/il2/results/problem/petab_v2/problem.yaml` (195 B)
    - `studies/il2/results/progress.jsonl` (16.7 KB)
    - `studies/il2/results/regulators_dropped_edges.csv` (28 B)
    - `studies/il2/results/residuals_analysis.png` (42.9 KB)
    - `studies/il2/results/residuals_table.csv` (3.4 KB)
    - `studies/il2/results/results.pkt.zip` (271.4 KB)
    - `studies/il2/results/scalar_objective.csv` (104 B)
    - `studies/il2/results/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2/results/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2/results/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2/results/sensitivity_mu_star.png` (101.6 KB)
    - `studies/il2/results/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2/results/sensitivity_perturbations/cloud_P42229.png` (477.0 KB)
    - `studies/il2/results/sensitivity_perturbations/cloud_P51692.png` (475.6 KB)
    - `studies/il2/results/sensitivity_perturbations/cloud_Q9NSE2.png` (346.4 KB)
    - `studies/il2/results/sensitivity_trajectories.csv` (475 B)
    - `studies/il2/results/standards/phoskintime_model.omex` (48.5 KB)
    - `studies/il2/results/standards/phoskintime_model/README.md` (7.3 KB)
    - `studies/il2/results/standards/phoskintime_model/cellml/model.cellml` (28.4 KB)
    - `studies/il2/results/standards/phoskintime_model/cellml/model.rdf` (19.5 KB)
    - `studies/il2/results/standards/phoskintime_model/diagrams/model_af.sbgn` (4.0 KB)
    - `studies/il2/results/standards/phoskintime_model/diagrams/model_pd.sbgn` (17.4 KB)
    - `studies/il2/results/standards/phoskintime_model/equations.md` (17.1 KB)
    - `studies/il2/results/standards/phoskintime_model/experiments.sedml` (31.5 KB)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_A_P42229.json` (264 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_A_P51692.json` (264 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_A_Q9NSE2.json` (263 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/d5_ck_P23458.json` (265 B)
    - `studies/il2/results/standards/phoskintime_model/experiments/timecourse.json` (2.4 KB)
    - `studies/il2/results/standards/phoskintime_model/model.xml` (41.2 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/measurements.tsv` (1.7 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/model.xml` (41.5 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/observables.tsv` (676 B)
    - `studies/il2/results/standards/phoskintime_model/petab/parameters.tsv` (2.9 KB)
    - `studies/il2/results/standards/phoskintime_model/petab/problem.yaml` (195 B)
    - `studies/il2/results/standards/phoskintime_model/sensitivity/global_morris.nc` (33.0 KB)
    - `studies/il2/results/standards/phoskintime_model/sensitivity/global_morris_design.json` (3.5 KB)
    - `studies/il2/results/standards/phoskintime_model_standards_report.json` (7.5 KB)
    - `studies/il2/results/steady_state_summary/steady_state_S_all.csv` (46 B)
    - `studies/il2/results/steady_state_summary/steady_state_S_all_hist.png` (79.2 KB)
    - `studies/il2/results/steady_state_summary/steady_state_convergence.csv` (212 B)
    - `studies/il2/results/steady_state_summary/steady_state_dominant_kinase_counts.csv` (34 B)
    - `studies/il2/results/steady_state_summary/steady_state_dominant_kinase_per_site.csv` (161 B)
    - `studies/il2/results/steady_state_summary/steady_state_dy_hist.png` (79.9 KB)
    - `studies/il2/results/steady_state_summary/steady_state_kinase_Kt_vs_drive.png` (119.4 KB)
    - `studies/il2/results/steady_state_summary/steady_state_kinase_drive.csv` (74 B)
    - `studies/il2/results/steady_state_summary/steady_state_labels_top_Kt.csv` (14 B)
    - `studies/il2/results/steady_state_summary/steady_state_labels_top_drive.csv` (14 B)
    - `studies/il2/results/steady_state_summary/steady_state_labels_top_mismatch.csv` (14 B)
    - `studies/il2/results/steady_state_summary/steady_state_method.json` (268 B)
    - `studies/il2/results/steady_state_summary/steady_state_most_dominated_sites_top100.csv` (161 B)
    - `studies/il2/results/steady_state_summary/steady_state_protein_summary.csv` (451 B)
    - `studies/il2/results/steady_state_summary/steady_state_top_dominant_kinase_counts.png` (84.0 KB)
    - `studies/il2/results/steady_state_summary/steady_state_top_dy.csv` (326 B)
    - `studies/il2/results/steady_state_summary/steady_state_top_kinase_drive.png` (79.4 KB)
    - `studies/il2/results/steady_state_summary/steady_state_top_phos_fraction.png` (90.4 KB)
    - `studies/il2/results/study/config.toml` (27.6 KB)
    - `studies/il2/results/study/folder/README.md` (885 B)
    - `studies/il2/results/study/folder/config.toml` (26.5 KB)
    - `studies/il2/results/study/folder/data.xlsx` (8.4 KB)
    - `studies/il2/results/study/folder/ids.csv` (634 B)
    - `studies/il2/results/study/folder/ids_input.csv` (181 B)
    - `studies/il2/results/study/folder/mechanism.toml` (7.0 KB)
    - `studies/il2/results/study/folder/network/edges.parquet` (5.9 KB)
    - `studies/il2/results/study/folder/network/manifest.json` (736 B)
    - `studies/il2/results/study/folder/network/nodes.parquet` (4.6 KB)
    - `studies/il2/results/study/folder/priors_lognormal.toml` (2.8 KB)
    - `studies/il2/results/study/folder/sources/phospho.csv` (2.8 KB)
    - `studies/il2/results/study/folder/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2/results/study/folder/sources/phospho.design.tsv` (284 B)
    - `studies/il2/results/study/folder/sources/phospho.instrument.txt` (866 B)
    - `studies/il2/results/study/inputs/conditions.csv` (102 B)
    - `studies/il2/results/study/inputs/entities.csv` (261 B)
    - `studies/il2/results/study/inputs/kinase_net.csv` (64 B)
    - `studies/il2/results/study/inputs/ms.csv` (871 B)
    - `studies/il2/results/study/inputs/rna.csv` (110 B)
    - `studies/il2/results/study/inputs/tf_net.csv` (42 B)
    - `studies/il2/results/study/inputs/tf_signs.csv` (101 B)
    - `studies/il2/results/study/study.json` (8.6 KB)
    - `studies/il2/results/tables/S_rates_picked.csv` (397 B)
    - `studies/il2/results/tables/fitted_params_picked.json` (591 B)
    - `studies/il2/results/tables/initial_conditions_y0.csv` (230 B)
    - `studies/il2/results/tables/kinase_activities_dynamic.csv` (28.2 KB)
    - `studies/il2/results/tables/mode_metadata.json` (436 B)
    - `studies/il2/results/tables/model_parameters_genes.csv` (1.4 KB)
    - `studies/il2/results/tables/model_parameters_genes_psites.csv` (1.3 KB)
    - `studies/il2/results/tables/model_parameters_kinases.csv` (90 B)
    - `studies/il2/results/tables/model_trajectories.csv` (3.0 KB)
    - `studies/il2/results/tables/network_W_global.csv` (97 B)
    - `studies/il2/results/tables/network_kinase_inputs.csv` (61 B)
    - `studies/il2/results/tables/network_tf_mat.csv` (91 B)
    - `studies/il2/results/tables/parameter_provenance.csv` (899 B)
    - `studies/il2/results/tables/parameter_status.csv` (3.3 KB)
    - `studies/il2/results/tables/picked_objectives.json` (618 B)
    - `studies/il2/results/tables/priors_resolved.csv` (5.5 KB)
    - `studies/il2/results/tables/regulators_dropped_edges.csv` (28 B)
    - `studies/il2/results/tables/residuals_table.csv` (3.4 KB)
    - `studies/il2/results/tables/scalar_objective.csv` (104 B)
    - `studies/il2/results/tables/sensitivity_indices.csv` (1.7 KB)
    - `studies/il2/results/tables/sensitivity_indices_by_observable.csv` (1.6 KB)
    - `studies/il2/results/tables/sensitivity_model_responses.csv` (45.4 KB)
    - `studies/il2/results/tables/sensitivity_parameter_bounds.csv` (1019 B)
    - `studies/il2/results/tables/sensitivity_trajectories.csv` (475 B)
    - `studies/il2/results/webapp/model/README.md` (1.6 KB)
    - `studies/il2/results/webapp/model/bundle.json` (163.9 KB)
    - `studies/il2/results/webapp/model/index.html` (6.0 KB)
    - `studies/il2/results/webapp/model/models/default/THIRD_PARTY.md` (58.9 KB)
    - `studies/il2/results/webapp/model/models/default/engine.wasm` (1.4 MB)
    - `studies/il2/results/webapp/model/models/default/lineage.json` (120 B)
    - `studies/il2/results/webapp/model/models/default/mathlib.wasm` (60.6 KB)
    - `studies/il2/results/webapp/model/models/default/model.json` (15.4 KB)
    - `studies/il2/results/webapp/model/models/default/model.wasm` (15.2 KB)
    - `studies/il2/results/webapp/model/models/default/model.xml` (76.8 KB)
    - `studies/il2/results/webapp/model/models/default/plot.wasm` (2.3 MB)
    - `studies/il2/results/webapp/model/models/default/sbmlsim-core.js` (395.9 KB)
    - `studies/il2/results/webapp/model/sbmlsim-theme.css` (12.0 KB)
    - `studies/il2/results/webapp/model/web/LICENSE` (1.0 KB)
    - `studies/il2/results/webapp/model/web/THIRD_PARTY_NOTICES.md` (4.8 KB)
    - `studies/il2/results/webapp/model/web/VERSION.json` (461 B)
    - `studies/il2/results/webapp/model/web/sbmlsim-web.iife.js` (364.6 KB)
    - `studies/il2/results/webapp/model/webapp-shell.js` (32.1 KB)
    - `studies/il2/results/webapp/sbml/data/phospho/.phospho.tsv` (1.2 KB)
    - `studies/il2/results/webapp/sbml/data/protein/.protein.tsv` (1.1 KB)
    - `studies/il2/results/webapp/sbml/data/rna/.rna.tsv` (460 B)
    - `studies/il2/results/webapp/sbml/model.xml` (70.8 KB)
    - `studies/il2/results_kinopt/General/Goodness_of_Fit.png` (170.9 KB)
    - `studies/il2/results_kinopt/General/PCA_P23458.png` (67.8 KB)
    - `studies/il2/results_kinopt/General/PCA_P42229.png` (64.0 KB)
    - `studies/il2/results_kinopt/General/PCA_P51692.png` (65.7 KB)
    - `studies/il2/results_kinopt/General/boxplot_parameters.png` (54.1 KB)
    - `studies/il2/results_kinopt/General/cdf_parameters.png` (61.1 KB)
    - `studies/il2/results_kinopt/General/constraint_residuals.png` (105.9 KB)
    - `studies/il2/results_kinopt/General/distribution_parameters.png` (66.3 KB)
    - `studies/il2/results_kinopt/General/error_trends.png` (100.2 KB)
    - `studies/il2/results_kinopt/General/fitted_series.csv` (559 B)
    - `studies/il2/results_kinopt/General/kinase_substrate.csv` (228 B)
    - `studies/il2/results_kinopt/General/kld.png` (74.1 KB)
    - `studies/il2/results_kinopt/General/multistart_fun_vs_rank_runtime.png` (139.6 KB)
    - `studies/il2/results_kinopt/General/multistart_params.npz` (1.6 KB)
    - `studies/il2/results_kinopt/General/multistart_summary.csv` (9.2 KB)
    - `studies/il2/results_kinopt/General/network_edges_not_fitted.csv` (42 B)
    - `studies/il2/results_kinopt/General/observed_range.png` (72.1 KB)
    - `studies/il2/results_kinopt/General/residual_profiles.png` (57.0 KB)
    - `studies/il2/results_kinopt/General/sankey.html` (4.6 MB)
    - `studies/il2/results_kinopt/General/tSNE_P23458.png` (71.7 KB)
    - `studies/il2/results_kinopt/General/tSNE_P42229.png` (65.7 KB)
    - `studies/il2/results_kinopt/General/tSNE_P51692.png` (67.6 KB)
    - `studies/il2/results_kinopt/General/time_residuals.png` (75.0 KB)
    - `studies/il2/results_kinopt/General/top_connections.csv` (86 B)
    - `studies/il2/results_kinopt/General/variance_residuals.png` (68.7 KB)
    - `studies/il2/results_kinopt/General/violin_parameters.png` (104.3 KB)
    - `studies/il2/results_kinopt/P42229/P42229_autocorrelation_residuals_.png` (70.6 KB)
    - `studies/il2/results_kinopt/P42229/P42229_cumulative_residuals_.png` (134.8 KB)
    - `studies/il2/results_kinopt/P42229/P42229_fit_.png` (219.0 KB)
    - `studies/il2/results_kinopt/P42229/P42229_histogram_residuals_.png` (92.4 KB)
    - `studies/il2/results_kinopt/P42229/P42229_qqplot_residuals_.png` (119.5 KB)
    - `studies/il2/results_kinopt/P51692/P51692_autocorrelation_residuals_.png` (72.6 KB)
    - `studies/il2/results_kinopt/P51692/P51692_cumulative_residuals_.png` (140.4 KB)
    - `studies/il2/results_kinopt/P51692/P51692_fit_.png` (212.9 KB)
    - `studies/il2/results_kinopt/P51692/P51692_histogram_residuals_.png` (91.3 KB)
    - `studies/il2/results_kinopt/P51692/P51692_qqplot_residuals_.png` (116.4 KB)
    - `studies/il2/results_kinopt/kinopt_results.xlsx` (12.6 KB)
    - `studies/il2/results_kinopt/logs/kinopt_20261224.log` (13.2 KB)
    - `studies/il2/results_kinopt/report.html` (2.5 KB)
    - `studies/il2/results_kinopt/results_kinopt.kinopt.zip` (75.7 KB)
    - `studies/il2/results_kinopt/run_config.json` (10.2 KB)
    - `studies/il2/results_kinopt/study/ids.csv` (537 B)
    - `studies/il2/results_kinopt/study/input1.csv` (574 B)
    - `studies/il2/results_ptmcurve/phospho/contrasts.csv` (2.6 KB)
    - `studies/il2/results_ptmcurve/phospho/curves.csv` (18.5 KB)
    - `studies/il2/results_ptmcurve/phospho/figures/curves.html` (860.4 KB)
    - `studies/il2/results_ptmcurve/phospho/figures/curves.pdf` (20.8 KB)
    - `studies/il2/results_ptmcurve/phospho/figures/curves.svg` (51.7 KB)
    - `studies/il2/results_ptmcurve/phospho/metadata.json` (8.5 KB)
    - `studies/il2/results_ptmcurve/phospho/observations.csv` (3.6 KB)
    - `studies/il2/results_ptmcurve/phospho/series.csv` (703 B)
    - `studies/il2/results_ptmcurve/phospho/stats.csv` (518 B)
    - `studies/il2/results_tfopt/Box_Plot_Alpha.png` (51.4 KB)
    - `studies/il2/results_tfopt/Box_Plot_Beta.png` (52.7 KB)
    - `studies/il2/results_tfopt/CDF_Alpha.png` (56.6 KB)
    - `studies/il2/results_tfopt/CDF_Beta.png` (51.1 KB)
    - `studies/il2/results_tfopt/Goodness_of_Fit.png` (346.3 KB)
    - `studies/il2/results_tfopt/KLD.png` (85.2 KB)
    - `studies/il2/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.html` (4.6 MB)
    - `studies/il2/results_tfopt/Q9NSE2/Q9NSE2_model_fit_.png` (284.8 KB)
    - `studies/il2/results_tfopt/Residual_Heatmap.png` (101.4 KB)
    - `studies/il2/results_tfopt/TF_P42229_beta_group.png` (53.1 KB)
    - `studies/il2/results_tfopt/TF_P51692_beta_group.png` (53.4 KB)
    - `studies/il2/results_tfopt/Time_Wise_Residuals.png` (79.9 KB)
    - `studies/il2/results_tfopt/alpha_distribution_Q9NSE2.png` (63.0 KB)
    - `studies/il2/results_tfopt/diagnostics.json` (1.2 KB)
    - `studies/il2/results_tfopt/inputs/input1.csv` (559 B)
    - `studies/il2/results_tfopt/inputs/input3.csv` (61 B)
    - `studies/il2/results_tfopt/inputs/input4.csv` (51 B)
    - `studies/il2/results_tfopt/logs/tfopt_20261224.log` (1.9 KB)
    - `studies/il2/results_tfopt/multistart_fun_vs_rank_runtime.png` (104.2 KB)
    - `studies/il2/results_tfopt/multistart_params.npz` (5.6 KB)
    - `studies/il2/results_tfopt/multistart_summary.csv` (10.3 KB)
    - `studies/il2/results_tfopt/report.html` (9.5 KB)
    - `studies/il2/results_tfopt/results_tfopt.tfopt.zip` (87.3 KB)
    - `studies/il2/results_tfopt/run_config.json` (9.6 KB)
    - `studies/il2/results_tfopt/tfopt_model_latex.tex` (4.7 KB)
    - `studies/il2/results_tfopt/tfopt_results.xlsx` (12.1 KB)
    - `studies/il2/results_tfopt/unresolved_entities.csv` (26 B)
    - `studies/il2/results_ude/result/correction.eqx` (16.1 KB)
    - `studies/il2/results_ude/result/history.tsv` (1.3 KB)
    - `studies/il2/results_ude/result/predictions.tsv` (3.5 KB)
    - `studies/il2/results_ude/result/reactions.tsv` (2.2 KB)
    - `studies/il2/results_ude/result/settings.json` (969 B)
    - `studies/il2/results_ude/result/summary.json` (182 B)
    - `studies/il2/results_ude/results/petab/conditions.tsv` (15 B)
    - `studies/il2/results_ude/results/petab/measurements.tsv` (1.8 KB)
    - `studies/il2/results_ude/results/petab/model.xml` (41.5 KB)
    - `studies/il2/results_ude/results/petab/observables.tsv` (650 B)
    - `studies/il2/results_ude/results/petab/parameters.tsv` (4.4 KB)
    - `studies/il2/results_ude/results/petab/phoskintime_reference.json` (1.4 KB)
    - `studies/il2/results_ude/results/petab/phoskintime_reference.tsv` (2.7 KB)
    - `studies/il2/results_ude/results/petab/problem.yaml` (199 B)
    - `studies/il2/sources/phospho.csv` (2.8 KB)
    - `studies/il2/sources/phospho.csv.provenance.json` (878 B)
    - `studies/il2/sources/phospho.design.tsv` (284 B)
    - `studies/il2/sources/phospho.instrument.txt` (866 B)
