# Use it from Python

`pktmodels.Study` is one class over a study folder. It connects the tools of the ecosystem (ptmcurve, ptmweave,
KinOpt, TFOpt, PhosKinTime, phoskintime-ude) and adds no science: each line calls the tool's own function and gives
back a plain result.

!!! tip "See it run"
    [A full run](run/index.md) shows what every line of the script below prints, returns and writes on the current
    releases: tables, figures, the report and the app. The data are invented.

## The script

This is `examples/my_study.py`; CI runs it top to bottom on the invented files of `examples/raw/`
(`python tools/run_my_study.py`). Run it again and every finished step is skipped, and says so.

```python
from pktmodels import Study

SITE, KINASE = "STAT5A Y694", "JAK1"
study = Study("studies/il2", title="IL-2 signalling", show=True)  # show every result where this runs

# %% data
study.data.add("phospho", "raw/sites.txt", design="raw/design.tsv",
               baseline=0)  # intensities: against t = 0; data that start later: baseline="first"
study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")
study.data.add("mrna", "raw/rna.csv", unit="h", values="linear_fc")
study.data.add("conditions", "raw/conditions.csv")
study.data.plot()

# %% what moves?
study.curves.fit()
study.curves.plot(SITE)
study.curves.velocity.plot(SITE)
study.curves.changing(q=0.05).table(top=20)

# %% who could cause it?
study.network.build(predicted=True)
study.network.summary()
study.network.regulators(SITE).table()
study.network.around(KINASE).plot()

# %% who does cause it?
study.kinases.fit()
study.kinases.activity.plot(top=10)
study.kinases.contributions.plot(SITE)
study.kinases.knockouts.plot()
study.kinases.fragile.table(top=10)
study.tfs.fit()
study.tfs.load.plot(top=10)
study.tfs.diagram.plot()

# %% how does it work?
study.model.explain()
study.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml",
                fit_evaluations_per_parameter=500,  # runner options; the rivals reuse these settings
                sensitivity=True, sensitivity_by_observable=True)
study.model.plot()
study.model.equations.save("il2_equations.md")
study.model.parameters.table()
study.model.sensitivity.plot(SITE)
study.model.steady_state.table()

# %% is there a better mechanism?
rivals = study.rivals("sequential", "combinatorial", "saturation")
rivals.fit()
rivals.table()
rivals.plot(SITE)

# %% what if?
lab = study.model.lab
lab.knockout(KINASE).plot(SITE)
lab.inhibit(KINASE, 0.8).plot(SITE)
lab.dose_response(KINASE).plot(SITE)
lab.pulse(KINASE, off=30, tau=5).plot(SITE)
lab.cut(KINASE, SITE).plot(SITE)

# %% what to measure next, and what does the model miss?
lab.next_experiment().table()
study.gaps.fit()
study.gaps.plot(top=10)

# %% show it, share it
study.report("il2.html")
study.export("il2/")
study.bundle()
study.explore()
```

## Results: four words

Every table and figure is a `View` with the same four words:

| word | gives |
|---|---|
| `.table(top=None)` | a pandas DataFrame (its first `top` rows) |
| `.plot(...)` | a matplotlib Figure, made without pyplot: nothing is shown and the backend is left alone |
| `.save(path)` | a file; the suffix picks the format (`.csv .tsv .xlsx .json .html`, `.pdf .png .svg` at 1200 dpi, `.md .txt`); a relative path is in the run folder (below) |
| `.summary()` | a few lines of text, printed and returned |
| `.show(...)` | the result shown where the code runs (below), and returned: the Figure, else the table |

A word that makes no sense for a result says so in one sentence: `study.kinases.fragile.plot()` raises
`NotForThis: fragile targets is a table, not a figure; use .table() or .save()`.

## Seeing results, and where files go

`Study(..., show=True)` shows every `.table()` and `.plot()` where the code runs; each still returns its DataFrame or
Figure. `.show()` shows one result with the switch off.

| where | what you see |
|---|---|
| a terminal | tables as rich tables (20 rows, the columns that fit); a figure says where it went |
| VS Code | each figure in one image tab, `.run/pktmodels/current.png`, rewritten for every figure |
| PyCharm | each figure in the Plots pane (300 dpi) |
| anywhere with a terminal | a results page: the link is printed once (it holds a random token; the page answers only this link on this machine); every result with save buttons (PDF, PNG, SVG at 1200 dpi; CSV, XLSX) |
| a notebook (Jupyter, VS Code's Interactive Window) | each result inline, once |

`show=` also takes targets: `"terminal"`, `"ide"`, `"page"`, `"inline"` (`show=("terminal", "page")`).
`PKTMODELS_SHOW` overrides it (`0` off, or a comma list), and `CI` turns it off whatever it says. The script's
`# %%` lines are cells for VS Code's and PyCharm's cell runners.

!!! note "VS Code, once"
    VS Code's command line cannot open a file beside the code. When the image tab first opens, drag it beside the
    code, and set `"workbench.editor.revealIfOpen": true`: it then stays there and updates with every figure.

Everything a Study saves goes to `.run/pktmodels/<run id>/` beside the script (in a notebook: the current folder;
`PKTMODELS_RUN_DIR` changes it): one folder per run, `latest` pointing at the newest, and a `.gitignore` of its own,
so git never tracks it. A relative path (`.save("fit.pdf")`, `study.report("il2.html")`, `study.export("il2/")`) is
in that folder; an absolute path is written where you name it. The study folder itself (`studies/il2/`) stays where
it is. Figures are saved at 1200 dpi, shown at 300. After the script has ended, `pkt-models page` serves the last
run's results page again, so its save buttons work (only serve run folders you made).

## Everything else: `help()` and the gallery

The script uses a few lines of each part. `study.help()` prints every line a study offers, grouped by the question it
answers (what moves, who could cause it, who does, how it works, what if, what next, share it), one line each, with
the tool call behind it; lines that fit, sample or serve say "slow". `study.kinases.help()` (or any part's `help()`)
prints that part's lines only.

[`examples/gallery.py`](https://github.com/bibymaths/phoskintime-models/blob/main/examples/gallery.py) runs every one
of those lines in `# %%` cells on the same invented data; slow lines run only with `PKTMODELS_SLOW=1`. It is written
from one list, `src/pktmodels/registry.py`, which also gives the parts their attributes and `help()` its lines, so the
three cannot disagree (`python tools/build_gallery.py --check` fails if the gallery is out of date).

A name means one thing everywhere: `load`, `dominant`, `effects`, `components`, `bounds`, `quality`, `similarity`,
`curves`, `edges`, `weights`, `starts`, `checks`, `check`, `verify`, `page`, `figures`, `report_page` and
`write_tables` are the same question asked of KinOpt (`study.kinases`) and TFOpt (`study.tfs`). A table comes back as
a View, a figure as a View, a file as its `Path`. A name the installed tool does not have yet says which release has
it.

## Names

`"STAT5A Y694"`, `"STAT5A_Y694"`, `"JAK1"` and the canonical ids (`P42229-Y-694-phospho`, `P23458`) all work. They
are resolved in one place, through the study's `ids.csv` (what `phoskintime study map` wrote with `ptmweave map`) and
the network's node table, and each tool gets its own ids: PhosKinTime gets `P42229` and `Y_694`. A name that matches
nothing lists the closest ones; nothing is guessed. The ids are mapped (`phoskintime.study.map_ids`) before the
first step that needs them, and again only when the data change.

## The steps

| attribute | tool | what it calls |
|---|---|---|
| `study.data` | PhosKinTime's study folder | `.add(layer, file, unit=, values=, design=None)` writes the layer's sheet and `meta` row as `phoskintime study init` lays them out; with `design`, `ptmcurve.convert` reads the instrument file first. Units and values are written as they are: PhosKinTime converts them. `.from_chronosptm(key, api=...)` is `pkt-models fetch`. |
| `study.curves` | ptmcurve | `ptmcurve.smooth` (its options, its defaults); `.velocity` (`velocity_mean`, `velocity_sd`), `.changing(q)` (`stats.csv` `q_mod_f <= q`) |
| `study.network` | ptmweave | `ptmweave.build` on the data's ids (`predicted=True` adds the Kinase Library: CC BY-NC-SA 3.0, ptmweave warns), `.regulators(name)`, `.around(name)` |
| `study.kinases` | KinOpt | `kinopt.KinOpt(folder).fit()`; `.activity`, `.contributions`, `.knockouts`, `.fragile` |
| `study.tfs` | TFOpt | `tfopt.TFOpt(folder).fit()`; `.load`, `.contributions`, `.knockouts`, `.diagram` |
| `study.model` | PhosKinTime | `phoskintime.Model(folder).fit(likelihood=, posterior=, priors=)`; `.explain()`, `.equations`, `.parameters`, `.sensitivity`, `.steady_state`, `.lab` |
| `study.rivals(*families)` | PhosKinTime | one study folder per family of `api.presets()` next to the study, same data, network and settings, the study's own `[[observables]]`; `.table()` is `phoskintime.compare` |
| `study.gaps` | phoskintime-ude | `UDE.from_run(run).fit()`; `.plot(top=10)` is `Result.figure` |

`study.report(file)` writes one HTML file with the session's tables and figures, the sha256 of the study's files and
the tools' versions. `study.export(folder)` adds the model's standards export (`api.export_standards`) and the tables
and figures as files; `study.bundle()` is `api.make_bundle`, and registering a bundle is still
`pkt-models register`, with its checks. `study.explore()` opens PhosKinTime's app.

## What it does not do

- It does not decide anything a tool decides: no default, bound, prior or unit of its own. `lab.pulse` needs `off`
  and `tau` because PhosKinTime has no default time scale.
- A skipped step is skipped because the files it read and its settings hash the same; that says nothing about
  whether the model is right. A run on invented data or on stand-ins validates nothing.
- Intensities need a baseline: `study.data.add(..., baseline=0)`. Without one the step says so and PhosKinTime
  refuses the layer.
