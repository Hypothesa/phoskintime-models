# Show and save: results beside the code, saved under `.run/pktmodels/`

Date: 2026-12-24. Branch: `feat/show` (from `feat/facade`, which stays as it is, ready to push).

## Why

`pktmodels.Study` is meant to be used one plain line per step (`examples/my_study.py`). Every result is a `View`
(`src/pktmodels/view.py`) whose `.table()` returns a DataFrame and whose `.plot()` returns a matplotlib Figure made
without pyplot. Run as a script (`python my_study.py`, or Run in VS Code or PyCharm), those return values are thrown
away: nothing is seen except `.summary()` prints. Only a notebook, or VS Code's Interactive Window, shows a value, and
only the last line of a cell. PyCharm's Plots pane never sees the figures, because it only receives pyplot figures.

The owner wants, while working through a study: tables as well-formatted rich tables in the console, figures opening
beside the code in VS Code and PyCharm, and saving at publication resolution. Everything the API saves goes to one
place that git never tracks.

## Goals

1. **A switch, script lines unchanged (the owner's choice: option B).** `Study(folder, title, show=True)`. With it,
   every `.plot()` and `.table()` of the study also shows its result where the code runs. It still returns the same
   DataFrame or Figure. `.show()` also exists on a View and on each step, for showing one result with the switch off.
2. **All three ways of showing (the owner's choice: build 1, 2 and 3):**
   - **(1) Display layer.** It chooses by environment:
     - terminal: rich tables;
     - VS Code: figures in an image tab beside the code;
     - PyCharm: figures in the Plots pane;
     - notebook: inline display.
   - **(2) Live results page.** An HTML page that gains each result as the script runs, with save buttons.
   - **(3) Notebook display.** `View` gets `_repr_html_` / `_repr_png_` / `_repr_mimebundle_`, so a View or step
     shows itself as the last line of a notebook cell without the switch. `examples/my_study.py` gets `# %%` cell
     markers at its sections, so VS Code's and PyCharm's cell runners work on it.
3. **Resolution (the owner's numbers).**
   - Saved figures: 1200 dpi in PDF, PNG and SVG. PDF and SVG are vector, so the dpi affects only raster parts
     (heatmaps, images).
   - Shown figures: 300 dpi.
4. **`.run/pktmodels/` (the owner's rule; the subfolder is the owner's choice, because PyCharm keeps its shared
   run configurations, which git should track, in `.run/`).** Everything the API saves goes to
   `<dir>/.run/pktmodels/<run id>/`.
   - Each run gets its own folder (the owner's choice), and `<dir>/.run/pktmodels/latest` points at the newest.
   - When pktmodels makes `.run/pktmodels/`, it writes `.run/pktmodels/.gitignore` containing `*`. git ignores that
     folder (and nothing else in `.run/`) in any
     repository, with no change to the repository's own `.gitignore`.
5. **Caching within a session.** A table or figure is computed once per session and reused while the files it reads
   are unchanged, so that `.table()`, `.summary()`, showing and the page do not each recompute it. This does not remove
   a first call's cost (about 1 s for `network.regulators` and `tfs.load` on the real-tools run: starting the tool and
   reading its files; repeat calls already take 0–15 ms because the tools keep what they read).

## Non-goals

- polars, ArcticDB, dlt (explored, measured, declined).
  - The tables are 1–462 rows, and repeated calls take 0–15 ms.
  - polars would add a conversion on every call; every tool returns pandas and the brief says return DataFrames.
  - ArcticDB would be a second data store; ChronosPTM is the only one.
  - dlt loads APIs into warehouses, and there is nothing to load.
  - polars may come back later as an optional output.
- No change to the tools' logic, math, ids or formats. No change to what any method returns.
- The study folder (`studies/il2/`: `data.xlsx`, `config.toml`, the tools' `results*/`) is the study's inputs and
  fits. It is not "saved output" and stays where it is.

## Anti-goals (a failure even if it works)

- **Nothing pops up in CI.** CI runs `examples/my_study.py` (`tools/run_my_study.py`, and `--real`). With `CI` set,
  showing is off whatever the switch says.
- **Nothing blocks.** No window waits for a click and no server keeps the script alive. The script ends as it does today.
- **Nothing is written into the repository's tracked files:** no tracked output, and no edit of `.gitignore`.
- **No silent double display in a notebook** (see "Notebook").

## Constraints

- Python 3.14, uv. `rich` becomes a declared core dependency (7.2 is already installed through another package).
  IPython is not required; it is used when present.
- The brief: "Return DataFrames, Figures or Paths; never `plt.show()`."
  - The PyCharm branch is the only place that hands a figure to a GUI backend. It does that through the backend's
    figure manager (`new_figure_manager_given_figure(...).show()` of `MPLBACKEND`'s module), never `pyplot.show()`,
    and only with showing on and `PYCHARM_HOSTED` set.
  - The builder confirms that this reaches the Plots pane. If it cannot work without pyplot, the builder stops and
    reports it. The fallback is the same as VS Code: an image file and the page.
- Each method has a test. Existing tests keep passing, except where a test asserts the old 150 dpi or a relative save
  path landing in the current folder; those change with this design.
- Neither editor can be run in this repository's CI. Tests fake their environments (variables and a fake `code` on
  PATH). The owner checks the two editors by hand, and the PR says so.

## Approaches considered (all three chosen)

| | What | Trade-off |
|---|---|---|
| 1 | A display layer inside View, choosing by environment | Fits each editor's own place, but PyCharm needs a backend handoff (constraint above) |
| 2 | One live page, appended to as the script runs, with save buttons | Looks the same everywhere and holds the whole session, but needs a small local server |
| 3 | Notebook display methods and `# %%` cells | The least code, but it shows nothing from a plain Run |

The owner chose all three. They share one place, the `Study.view` hooks (`on_figure`, `on_table`) that already
collect `study.shown` for the report.

## Design

### The run folder (`src/pktmodels/runs.py`, new)

- **`<dir>`** is the directory of the running script (`__main__.__file__`), else the current folder (notebook, REPL).
  `PKTMODELS_RUN_DIR` overrides it (for tests and CI).
- **The run id** is the local time when the first file is written, `YYYY-MM-DDTHH-MM-SS`, plus `-2`, `-3`, ... on a
  clash. The folder is made lazily, so a run that saves nothing makes nothing. **One run per `Study(...)` object**, so
  re-running a notebook from the top (which makes a new Study) starts a new run folder. The run state belongs to the
  Study, not to a module global.
- **`.run/pktmodels/.gitignore`** (`*`) is written whenever `.run/pktmodels/` is made or the file is missing.
  Nothing else in `.run/` is touched (PyCharm's `*.run.xml` stay tracked).
- **`latest`** is a symlink to the newest run folder. Where symlinks fail (Windows without the privilege), the
  fallback is `latest.txt` holding the run id.
- **`runs.path(p)`:**
  - a relative path goes under the run folder;
  - an absolute path is used as given (the user named that place);
  - parent folders are made.

### What goes under the run folder

- `View.save(path)` and each step's `.save` (both through `runs.path`);
- `Study.report(file)`;
- `Study.export(folder)`;
- `Study.bundle(out=None)` and `Model.bundle(out=None)`: `out=None` becomes the run folder, and `make_bundle` keeps its
  own name and format there (`<run name>.pkt`, a zip only with `zip=True`). Only the place changes;
- `Model.export(folder)`;
- the shown PNGs (`<run>/shown/`), the page (`<run>/page/`) and the save-button files (`<run>/saved/`).

### Saving

- **Figures** are saved by suffix at 1200 dpi by default, in `.pdf`, `.png` or `.svg`. `.jpg` keeps working at
  1200 dpi, so the existing API keeps working; the docs name pdf, png and svg. `.save(path, dpi=N)` overrides the dpi.
- **`Study.export`** writes figures as PDF at 1200 dpi (today: PNG at 150 dpi). `export(folder, figures="png")`
  selects PNG.
- **Tables** keep their formats (csv, tsv, xlsx, json, html, md, txt).
- **The report** embeds figures at 300 dpi (today 110). It is a single file for reading on screen.

### Showing (the display layer, `src/pktmodels/show.py`, new)

`Study(..., show=...)` takes:
- `False` (the default, as today);
- `True` or `"auto"`;
- or one or more of `"terminal"`, `"ide"`, `"page"`, `"inline"` (for example `show=("ide", "page")`).

`PKTMODELS_SHOW` overrides it (`0` off, or the same words), and `CI` turns it off.

**`"auto"` chooses:**
- in a notebook (an IPython kernel): `inline`;
- in VS Code (`TERM_PROGRAM=vscode`, `code` on PATH): `terminal`, `ide` and `page`;
- in PyCharm (`PYCHARM_HOSTED=1`): `terminal`, `ide` and `page`;
- in any other terminal with a tty: `terminal` and `page`;
- with no tty and none of the above: off.

**What each target does:**
- **terminal:** a table prints as a rich `Table`, titled with the View's name:
  - the first 20 rows, then "… N more rows";
  - numbers to 4 significant digits;
  - the columns that fit, then "… N more columns".

  A figure prints one line: its name and where it was shown, or the page link.
- **ide, VS Code (the owner's choice: one fixed image tab):**
  - The figure is written as a 300 dpi PNG to `<run>/shown/NN_<name>.png` (every figure kept) and copied to one fixed
    file, `<dir>/.run/pktmodels/current.png`, which is overwritten each time, across runs.
  - The first figure of a run calls `code -r <dir>/.run/pktmodels/current.png`.
  - The VS Code CLI cannot open "beside". The user drags that tab beside the code once and sets
    `"workbench.editor.revealIfOpen": true` once. After that, `code -r` reveals the tab where it is, and VS Code's
    image preview reloads it on every figure. The docs say exactly this.
  - The owner checks this by hand: a test can only fake `code`.
- **ide, PyCharm:** the Figure goes to the Plots pane by the backend handoff (constraints), and is also written to
  `shown/` as for VS Code.
- **page:** see below.
- **inline:**
  - Figures are shown by `IPython.display.display(png at 300 dpi)` and tables by
    `display(DataFrame or rich html)`.
  - See "Notebook" for how the echo of a cell's last line is avoided.

Each shown result gets a caption: the line of the user's script that made it, found from the call stack (the first
frame outside pktmodels), for example `study.curves.plot(SITE)` at `my_study.py:21`.

### The live page (`src/pktmodels/page.py`, new)

- **Files:**
  - `<run>/page/index.html`, which is static;
  - `<run>/page/results.json`, the manifest, with one entry per result: kind, name, caption, file names;
  - per figure: `NN.png` (300 dpi) and `NN.fig.pickle` (the Figure, for saving later);
  - per table: `NN.csv` (the whole table) and `NN.html` (the first 50 rows, as the report shows them).
- **Server:** a stdlib `ThreadingHTTPServer` on `127.0.0.1`, on a free port, in a daemon thread, started with the
  first shown result. Its link is printed once ("results page: http://127.0.0.1:PORT/"); VS Code and PyCharm make
  that link clickable in their consoles. Nothing opens a browser by itself.
- **The page** polls `results.json` every second and appends new entries. Each figure has save buttons (PDF, PNG,
  SVG); each table has CSV and XLSX.
  - A button posts to `/save?n=NN&fmt=pdf`.
  - The server loads `NN.fig.pickle` and saves at 1200 dpi to `<run>/saved/NN_<name>.<fmt>`, or writes the table.
  - It returns the path, and the page shows it.
- **When the script ends,** the daemon thread ends with it. The page still loads as a file, but its buttons cannot
  save until it is served again with **`pkt-models page [RUN]`** (new CLI command; default `.run/pktmodels/latest`). That
  command serves the same folder until Ctrl+C and saves from the pickles, so no study is needed.
- **Pickles** are loaded only by `pkt-models page`, from a run folder pktmodels wrote. The docs say: only serve run
  folders you made.

### Notebook (approach 3)

- **View display methods:**
  - `_repr_mimebundle_` gives `text/html` (the table, first 50 rows, or the text) and `image/png` (the figure,
    300 dpi);
  - `_repr_html_` / `_repr_png_` are thin wrappers;
  - each step's `ViewMixin` forwards to its main View.
- **Choosing what to draw:**
  - A View with both a table and a figure shows the figure.
  - A View whose figure needs an argument (a site) shows its table if it has one, else its `repr`.
  - Display never raises: an error shows as one line of text.
- **The switch in a notebook** (`inline`) displays each result when it is made. The returned value of a cell's last
  line would then be echoed again by IPython. To stop that, `show.py` keeps the `id()`s of the objects it showed in
  the current cell (cleared at IPython's `post_run_cell`) and registers IPython formatters for
  `matplotlib.figure.Figure` and `pandas.DataFrame` that return nothing for those ids and defer to the usual formatter
  otherwise. No mark is put on the objects (pandas would copy `attrs` to `df.head()` and slices and hide them later).
- **Steps** (`study.model`, what `.fit()` and `.build()` return) do not draw themselves in a notebook: their display
  is one line of text (what has finished). Only Views draw, so a cell ending in `.fit()` costs nothing extra.
- **`examples/my_study.py`** gets `# %%` at each section comment (`# %% data`, `# %% what moves?`, ...), and
  `show=True` in its `Study(...)` line. `docs/python.md` follows it.

### Caching within a session

- Views are made anew on every access (`Study.view`, `ViewMixin`), so the cache lives on the Study, in memory, not on
  the View. Nothing is cached on disk.
- A View can be given `reads`, a function returning the paths its table or figure depends on. The steps already know
  them: `_reads()` on the tools, and the study folder files.
- The key is (the step object's identity, the View's name, the arguments, the files' mtimes and sizes). The step's
  identity keeps a rival's `"model fit"` apart from the study's.
- A cached DataFrame is returned as a copy, so a caller's edit cannot change the cache. Figures are returned as the
  same object (they are not copied).
- A View without `reads` is not cached (today's behaviour).

### `.show()`

- `View.show(*args, **options)` shows the View on the study's targets, or `"auto"` when the switch is off, and
  returns what `.plot()` would, else what `.table()` would.
- Steps forward it like `.plot()`.
- It honours `CI` like the switch.

### Names and help

`show` (the switch and the word) goes into `registry.py`, so that `study.help()`, the gallery and the shared names
know it. The gallery is regenerated.

## Tests (each method has one)

- **`runs`:**
  - the dir rule (script, cwd, `PKTMODELS_RUN_DIR`);
  - the lazy folder;
  - the gitignore: a temporary git repo, `git status --porcelain` empty after saves;
  - `latest`;
  - the run id clash;
  - relative versus absolute paths.
- **save:**
  - 1200 dpi in a PNG's pixel size;
  - pdf and svg written;
  - `dpi=` override;
  - jpg still works.
- **show:**
  - `auto` under each faked environment (`CI`, `TERM_PROGRAM`, `PYCHARM_HOSTED`, IPython present or absent, tty);
  - `PKTMODELS_SHOW`;
  - return values unchanged with the switch on.
- **terminal:** rich output, captured with `Console(record=True)`: the title, the row and column limits.
- **ide:**
  - a fake `code` on PATH records `-r current.png`;
  - PyCharm with a fake backend module records the figure.
- **page:**
  - start the server, add a figure and a table, GET `results.json`, POST save, check the file and its dpi;
  - `pkt-models page` on a finished run saves from the pickle.
- **notebook:**
  - `_repr_mimebundle_` for table, figure, text, an argument-needing figure and a raising View;
  - the formatter suppression with a stub IPython (the builder may use `IPython.core.interactiveshell` if IPython is
    installed in the dev extra).
- **caching:** a second call does not call the function; touching a read file recomputes it; a returned DataFrame
  edit does not change the cache.
- **The example and CI:**
  - `examples/my_study.py` still runs top to bottom in `tools/run_my_study.py` with `CI=1`, writing under the run
    dir and showing nothing;
  - `--gallery` and `--real` are unchanged apart from where files land;
  - the script-length test still holds.

## Docs and records

- `docs/python.md`, README (a short "seeing results" section), the guide page that lists `.save` formats, `CHANGELOG
  [Unreleased]`.
- A FACADE_LOG line per finished ask (append only), and the lines in the PR description.
- No GAPS entry unless the PyCharm handoff fails (then: what PyCharm would need).

## Left to the builder

The rich table's styling; the page's look (plain, like the report's CSS); module names inside the given files;
port selection; how the call-stack caption trims long lines; the order of commits.

## Calls made by Claude, not the owner (correct any)

- **Location:**
  - `<dir>` is the script's directory, else the current folder;
  - relative paths go under the run folder, absolute paths as given;
  - the study folder stays put.
- **Run folder:**
  - run id format;
  - lazy creation;
  - `latest` symlink with a `latest.txt` fallback;
  - a self-ignoring `.run/pktmodels/.gitignore`.
- **Showing:**
  - `CI` overrides the switch;
  - `"auto"`'s choices per environment;
  - VS Code reuses one image tab (`current.png`);
  - no browser opens by itself;
  - the page's link is printed.
- **Saving:**
  - `Study.export` saves PDF at 1200 dpi by default;
  - the report embeds 300 dpi;
  - `.jpg` kept for compatibility.
- **Page:**
  - figures are pickled so `pkt-models page` can save after the script ends;
  - tables in the page show 50 rows.
- **Notebook:**
  - display formatters suppress the echo of shown results, per cell, by id;
  - a View with both shows its figure;
  - steps display as one line of text, only Views draw.
- **Other:**
  - one run per `Study(...)`;
  - `bundle(out=None)` only changes the place, not make_bundle's name or format;
  - an in-memory cache on the Study, keyed by step, View name, arguments and the files' mtimes and sizes;
  - `rich` becomes a declared dependency;
  - a new branch `feat/show`.
