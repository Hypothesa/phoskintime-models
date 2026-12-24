# Show and Save Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `Study(..., show=True)` shows every table and figure where the code runs (rich console, VS Code image tab,
PyCharm Plots pane, a live results page, notebook inline), and everything the API saves goes to
`<dir>/.run/pktmodels/<run id>/`, which git ignores by itself. Figures are saved at 1200 dpi and shown at 300 dpi.

**Architecture:**
- `runs.py` owns the run folder.
- `show.py` decides the targets and dispatches each result to them.
- `page.py` is the live page and its server.
- `View` gets `.show()`, notebook display methods and a hook for showing.
- `Study` owns the run, the targets and an in-memory cache.

All of it hangs off the existing `Study.view(...)` hooks (`on_table`, `on_figure`).

**Tech Stack:** Python 3.14, uv, pandas, matplotlib (no pyplot), rich, stdlib `http.server`, IPython (optional;
present in the dev extra through ipykernel).

**Spec:** `docs/superpowers/specs/2026-12-24-show-and-save-design.md` (approved 2026-12-24). Read it with this plan.

## Global Constraints

- Branch `feat/show`. Do not push, open a PR, tag or release. Commit after each task, ending with the attribution lines
  the session gives.
- Commands: `uv run --locked --extra dev --group kits pytest ...`. After Task 4 adds `rich`, run `uv lock` once.
- **Return values never change:**
  - `.table()` returns the DataFrame, `.plot()` the Figure, `.save()` the Path;
  - showing is a side effect only;
  - a failure while showing prints one line (`show: <target>: <error>`) and never raises into the user's script.
- **Never `pyplot.show()` and never import `matplotlib.pyplot`.** PyCharm gets the figure through the backend's
  canvas manager (Task 5).
- **`CI` set** (any value) turns showing off, whatever `show=` or `PKTMODELS_SHOW` say.
- **Resolution:**
  - saved figures: 1200 dpi (`SAVE_DPI = 1200`);
  - shown figures: 300 dpi (`SHOW_DPI = 300`);
  - the report embeds at 300.
- **Run folder:**
  - path `<dir>/.run/pktmodels/<run id>/`;
  - `.run/pktmodels/.gitignore` = `*\n`;
  - nothing else in `.run/` is touched;
  - `latest` is a symlink, else `latest.txt`.
- **No change to the tools' logic, math, ids or formats.** Each new method gets a test. Existing behaviour is
  kept except where the spec changes it (save place and dpi, export format).
- **Records:**
  - after the last task, append one line to `~/Documents/FACADE_LOG.md` with `>>` only;
  - add that line to `.git/PR_BODY.md` (create a `feat/show` section);
  - write any `@name` in backticks.

## Review Focus

1. **A figure that cannot be pickled** (an artist holding a lambda). The page still shows it and saves it while the
   script runs. After the script ends, its buttons say "save needs the script running"; no traceback. *Test in
   Task 6.*
2. **The page server cannot start** (port refused, sandbox). Showing goes on with the other targets, and one line
   says the page is off. *Test in Task 6.*
3. **`TERM_PROGRAM=vscode` but no `code` on PATH** (remote shells). The ide target is skipped with one line, and the
   file is still written. *Test in Task 5.*
4. **View names that are not file names** (`series changing (q_mod_f <= 0.05)`, `regulators of STAT5A Y694`). Every
   file stem is made safe and unique. *Test in Task 1 (`runs.stem`).*
5. **The run dir is not writable.** The error names the folder and `PKTMODELS_RUN_DIR`. *Test in Task 1.*

---

### Task 1: The run folder (`runs.py`)

**Files:**
- Create: `src/pktmodels/runs.py`
- Create: `tests/conftest.py`
- Test: `tests/test_runs.py`

**Interfaces:**
- Produces:
  - `runs.base_dir() -> Path`: `$PKTMODELS_RUN_DIR`, else the directory of `sys.modules["__main__"].__file__`,
    else `Path.cwd()`.
  - `runs.stem(name: str) -> str`: lower case, `[^a-z0-9]+` → `_`, stripped, at most 60 chars, `"result"` if empty.
  - `class Run`:
    - `Run(base: Path | None = None)`; `base` is resolved by `base_dir()` once, at construction.
    - `.root -> Path`: `base/.run/pktmodels`.
    - `.folder -> Path`: made on first access. It writes `.gitignore` and points `latest` at it. The id is
      `YYYY-MM-DDTHH-MM-SS` local time, with `-2`, `-3`, ... on a clash.
    - `.path(p) -> Path`: relative → `folder / p`, absolute → `p`; parents made.
    - `.made -> bool`.

- [ ] **Step 1: Write `tests/conftest.py`.** An autouse fixture sets `PKTMODELS_RUN_DIR` to `tmp_path` and
  `PKTMODELS_SHOW=0` for every test, so no test writes beside pytest or shows anything. Show tests override
  `PKTMODELS_SHOW`, and delete `CI`, themselves.
- [ ] **Step 2: Write the failing tests** in `tests/test_runs.py`:

```python
def test_base_dir_is_the_env_then_the_script_then_cwd(monkeypatch, tmp_path): ...
    # env set -> tmp_path; env unset + fake __main__ with __file__=tmp_path/"s"/"x.py" -> tmp_path/"s";
    # __main__ without __file__ -> cwd (monkeypatch.chdir)
def test_nothing_is_made_until_a_file_is_written(tmp_path):
    r = Run(tmp_path); assert not (tmp_path / ".run").exists() and not r.made
def test_the_run_folder_ignores_itself_in_git(tmp_path):
    # git init tmp_path; r.path("a/b.txt").write_text("x"); (tmp_path/".run"/"keep.run.xml").write_text("x")
    # git status --porcelain lists ".run/keep.run.xml" (or ".run/") and nothing under .run/pktmodels
    assert (tmp_path / ".run/pktmodels/.gitignore").read_text() == "*\n"
def test_latest_points_at_the_newest_run(tmp_path):
    a, b = Run(tmp_path).folder, Run(tmp_path).folder
    assert a != b and b.name.startswith(a.name[:13])  # same day; clash gets "-2"
    assert (tmp_path / ".run/pktmodels/latest").resolve() == b
def test_relative_paths_go_under_the_run_and_absolute_ones_stay(tmp_path):
    r = Run(tmp_path); assert r.path("x/y.md") == r.folder / "x/y.md" and r.path(tmp_path / "z.md") == tmp_path / "z.md"
def test_stem_makes_any_name_a_file_name():
    assert stem("series changing (q_mod_f <= 0.05)") == "series_changing_q_mod_f_0_05"; assert stem("") == "result"
def test_an_unwritable_run_dir_names_the_folder_and_the_variable(tmp_path):
    # tmp_path chmod 0o500; Run(tmp_path).folder raises PermissionError whose message contains str(tmp_path)
    # and "PKTMODELS_RUN_DIR"
```

- [ ] **Step 3:** Run `uv run --locked --extra dev --group kits pytest tests/test_runs.py -q`. Expected: FAIL (no
  module `pktmodels.runs`).
- [ ] **Step 4: Implement `src/pktmodels/runs.py`.**
  - `latest`: create the symlink under a temporary name, then `os.replace` it (relative target = the run id). On
    `OSError`, write `latest.txt` instead.
- [ ] **Step 5:** Run the tests. Expected: PASS.
- [ ] **Step 6: Commit:** `feat: a run folder per Study under .run/pktmodels, ignored by git`.

### Task 2: Every save goes to the run; 1200 dpi

**Files:**
- Modify:
  - `src/pktmodels/view.py` (`save`, constants);
  - `src/pktmodels/facade.py` (`Study.__init__`, `Study.view`, `report`, `export`, `bundle`, `Model.export`,
    `Model.bundle`);
  - `src/pktmodels/report.py:24` (dpi);
  - `tools/run_my_study.py:51-56`.
- Test: `tests/test_facade.py` (update `test_report_export_bundle` and the View save tests), new tests below.

**Interfaces:**
- Consumes: `runs.Run`.
- Produces:
  - `Study.run: runs.Run`, made in `__init__` before anything else.
  - `View(..., run: runs.Run | None = None)`: `.save(path, *args, dpi=SAVE_DPI, **options)` writes to
    `run.path(path)` when `run` is given, else to `path` as given. A View without a Study keeps today's behaviour.
  - `view.SAVE_DPI = 1200`, `view.SHOW_DPI = 300`.
  - `Study.export(folder, figures="pdf")` takes `figures` in `{"pdf", "png", "svg"}`.

- [ ] **Step 1: Write the failing tests** (in `tests/test_facade.py`):

```python
def test_a_relative_save_lands_in_the_study_s_run(fitted):
    p = fitted.model.equations.save("eq.md"); assert p == fitted.run.folder / "eq.md" and p.is_file()
def test_figures_are_saved_at_1200_dpi(fitted, tmp_path):
    p = fitted.kinases.activity.save(tmp_path / "a.png")   # after fitted.kinases.fit()
    w, h = PIL-free: read the PNG IHDR (struct.unpack(">II", p.read_bytes()[16:24]))
    fig = fitted.kinases.activity.plot(); assert (w, h) == (round(fig.get_figwidth()*1200), round(fig.get_figheight()*1200))
def test_pdf_and_svg_save_and_dpi_can_be_given(fitted, tmp_path): ...   # .pdf, .svg non-empty; dpi=72 png is smaller
def test_jpg_still_saves(fitted, tmp_path): ...
def test_report_export_and_bundle_default_into_the_run(fitted):
    # report("r.html"), export("x") -> under fitted.run.folder; export figures are *.pdf; export(figures="png") -> *.png
    # bundle() -> a path under fitted.run.folder
```

- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - `Study.view` passes `run=self.run`.
  - `report`/`export`, and `Model.export(folder)`, call `self.run.path(...)` (`Model` through `self.study.run`).
  - `Study.bundle` and `Model.bundle`: when `out is None`, pass `out=self.study.run.folder` (a folder) to
    `make_bundle`, which keeps its own name and format.
  - `report.py`: `dpi=300`.
  - In `test_report_export_bundle`, change the `figures/*.png` check to `*.pdf`.
- [ ] **Step 4: `tools/run_my_study.py`.**
  - Set `os.environ["PKTMODELS_RUN_DIR"] = str(work)` and `os.environ.setdefault("PKTMODELS_SHOW", "0")` before
    `runpy`.
  - Check `il2.html`, `il2_equations.md` and `il2/report.html` under `work/.run/pktmodels/latest/`.
- [ ] **Step 5:** Run `pytest tests/test_facade.py tests/test_facade_round2.py -q`. Expected: PASS (the example test
  included).
- [ ] **Step 6: Commit:** `feat: saves go to the study's run folder; figures at 1200 dpi`.

### Task 3: An in-memory cache on the Study

**Files:**
- Modify:
  - `src/pktmodels/view.py` (`View.__init__`, `table`, `plot`, `summary`);
  - `src/pktmodels/facade.py` (`Study.view`, the `self.study.view(` calls in Data, Curves, Network, `_Tool`,
    Kinases, TFs, Model, Gaps);
  - `src/pktmodels/wiring.py:_wire`.
- Test: `tests/test_view_cache.py`.

**Interfaces:**
- Produces:
  - `Study.view(name, *, owner=None, **parts)`. With an `owner`, the View's table and plot results are cached in
    `Study._cache: dict`.
  - The key is `(id(owner), name, "table" | "plot", args, sorted options, fingerprint)`.
  - `fingerprint = tuple((p.stat().st_mtime_ns, p.stat().st_size) if p.exists() else None for p in owner._fingerprint_files())`.
  - `ViewMixin._fingerprint_files() -> list[Path]`: `[folder/".pktmodels/steps.json", study.root/"data.xlsx"]`,
    where `folder` is `self.folder` for Model and `study.root` otherwise.
  - A cached DataFrame is returned as `.copy()`. A Figure is returned as is.
  - `summary()` uses the cached table.
  - Arguments that cannot be hashed are not cached.

- [ ] **Step 1: Write the failing tests:**

```python
def test_a_second_call_does_not_recompute(study_with_fake_owner): calls == 1 after two .table()
def test_a_finished_step_or_new_data_recomputes(...): touch steps.json -> calls == 2; touch data.xlsx -> 3
def test_editing_a_returned_table_does_not_change_the_cache(...)
def test_views_of_two_owners_with_one_name_are_kept_apart(...)   # the study's "model fit" vs a rival's
def test_a_view_without_owner_is_not_cached(...)
def test_summary_uses_the_cached_table(...)
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - Add `owner=self` at each `self.study.view(` inside step classes, and `owner=part` in `wiring._wire`.
  - Lab views and the rivals overview stay without an owner, because their results are in memory already.
- [ ] **Step 4:** Run these tests and `tests/test_facade*.py`. Expected: PASS.
- [ ] **Step 5: Commit:** `feat: a session cache for tables and figures, cleared when a step finishes or data change`.

### Task 4: Showing: targets, terminal, `.show()`, the switch

**Files:**
- Create: `src/pktmodels/show.py`
- Modify:
  - `pyproject.toml` (`"rich"` in `dependencies`), then `uv lock`;
  - `src/pktmodels/view.py` (`on_show`, `show`);
  - `src/pktmodels/facade.py` (`Study.__init__(..., show=False)`, `Study.view`);
  - `src/pktmodels/view.py:ViewMixin` (`show`).
- Test: `tests/test_show.py`.

**Interfaces:**
- Produces:
  - `show.TARGETS = ("terminal", "ide", "page", "inline")`.
  - `show.resolve(setting) -> tuple[str, ...]`:
    - `CI` set → `()`;
    - else `$PKTMODELS_SHOW`: `"0"` → `()`, a comma list of targets, or `"auto"`;
    - else `setting`: `False` → `()`, `True`/`"auto"` → `auto()`, a str or a tuple of target names.
    - An unknown name raises `ValueError` listing `TARGETS`.
  - `show.auto() -> tuple`:
    - an IPython kernel (`get_ipython()` has `kernel`) → `("inline",)`;
    - `TERM_PROGRAM == "vscode"` or `PYCHARM_HOSTED == "1"` → `("terminal", "ide", "page")`;
    - `sys.stdout.isatty()` → `("terminal", "page")`;
    - else `()`.
  - `show.caption() -> str`: `"<file name>:<line>  <code>"` of the first stack frame whose file is outside the
    `pktmodels` package and outside `runpy`. Empty if none.
  - `class show.Shower(study)`:
    - `.targets`;
    - `.table(name, df, caption)` and `.figure(name, fig, caption)` dispatch to each target. Each target is wrapped
      in its own try/except that prints `show: <target>: <error>` once.
    - `.n` counts shown results (`NN` = `f"{n:02d}"`).
  - `show.render_table(name, df, console) -> None`: a rich `Table` titled `name`; the first 20 rows, then a row
    `… N more rows`; floats `f"{v:.4g}"`; the columns that fit `console.width` (at least 2), then a final column
    `… N more columns`.
  - Terminal figure line: `"<name>: shown in <where>"`, or `"<name>: results page <url>"`.
  - View:
    - `View(..., on_show=None)`: the public `.table()` and `.plot()` call `on_show(kind, name, obj)` after
      `on_table`/`on_figure`;
    - `.save()` and `.summary()` never call `on_show`;
    - `View.show(*args, **options)` shows on the study's targets, or on `show.resolve("auto")` when they are empty
      (so `CI` and `PKTMODELS_SHOW` still apply), and
      returns `.plot(...)` if the View has a plot, else `.table(...)`, else prints and returns `.text()`;
    - `ViewMixin.show` forwards it.
  - `Study(folder, title=None, *, mapping=None, offline=False, show=False)` sets `self.shower = Shower(self)` with
    `resolve(show)`.

- [ ] **Step 1: Write the failing tests:**

```python
def test_ci_turns_showing_off_whatever_the_switch(monkeypatch): CI=1, PKTMODELS_SHOW="terminal" -> resolve(True) == ()
def test_pktmodels_show_overrides_the_switch(monkeypatch): delenv CI; "terminal,page" -> ("terminal","page"); "0" -> ()
def test_auto_by_environment(monkeypatch): vscode / pycharm / tty / nothing (patch sys.stdout.isatty) as in Interfaces
def test_an_unknown_target_is_refused(): pytest.raises(ValueError, match="terminal")
def test_a_table_prints_as_a_rich_table(fitted, monkeypatch, capsys):   # show="terminal"; 30-row frame
    # output contains the view name, "… 10 more rows", and no row 21 value
def test_wide_tables_show_the_columns_that_fit(): Console(record=True, width=60); 40 columns -> "more columns" in text
def test_return_values_are_unchanged_with_showing_on(fitted): same frame (pd.testing) and same Figure type as with show=False
def test_save_and_summary_do_not_show(...): on_show not called
def test_a_failing_target_says_one_line_and_does_not_raise(...): a target that raises -> result returned, "show: terminal:" printed once
def test_the_caption_is_the_user_s_line(): caption() inside a helper called from the test -> "test_show.py:<line>  ..."
def test_view_show_with_the_switch_off_uses_auto(...): returns the Figure; resolve patched to ("terminal",)
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement `show.py`, then the View and Study changes. Add `rich` to `dependencies` and run
  `uv lock`.
- [ ] **Step 4:** Run `tests/test_show.py` and `tests/test_facade*.py`. Expected: PASS.
- [ ] **Step 5: Commit:** `feat: Study(show=...) shows tables as rich tables where the code runs; View.show()`.

### Task 5: The ide target: VS Code image tab, PyCharm Plots pane

**Files:**
- Modify: `src/pktmodels/show.py`
- Test: `tests/test_show_ide.py`

**Interfaces:**
- Consumes: `Shower`, `Run`, `view.SHOW_DPI`.
- Produces: `Shower._ide(name, fig, caption)`.
  1. It always writes `run.folder/"shown"/f"{NN}_{stem(name)}.png"` at 300 dpi, and copies it to
     `run.root/"current.png"`.
  2. **VS Code** (`TERM_PROGRAM == "vscode"`): on the first figure of this Shower, it runs
     `[shutil.which("code"), "-r", str(run.root / "current.png")]` (no wait, output discarded). Without `code` on
     PATH it prints `show: ide: no "code" command; the figure is in <path>` once.
  3. **PyCharm** (`PYCHARM_HOSTED == "1"` and `MPLBACKEND` starting with `module://`): it imports that module and
     calls `module.FigureCanvas.new_manager(fig, NN).show()`. It falls back to
     `module.new_figure_manager_given_figure(NN, fig).show()` when there is no `FigureCanvas`. Any failure means the
     file in step 1 stands, plus one line.
  4. The terminal line names where it went.

- [ ] **Step 1: Write the failing tests:**

```python
def test_vscode_opens_the_current_image_once(monkeypatch, tmp_path, fitted):
    # fake `code` script on PATH appends its argv to tmp_path/"calls"; TERM_PROGRAM=vscode; show="ide"; plot twice
    # calls has exactly one line "-r <run.root>/current.png"; shown/ has 01_*.png and 02_*.png; current.png == 02's bytes
def test_vscode_without_code_says_where_the_figure_is(monkeypatch, capsys, fitted): PATH without code -> one "show: ide:" line
def test_pycharm_hands_the_figure_to_the_ide_backend(monkeypatch, fitted):
    # sys.modules["fake_interagg"] = module with FigureCanvas whose new_manager(fig, num) returns an object
    # recording .show(); MPLBACKEND="module://fake_interagg", PYCHARM_HOSTED=1 -> recorded the same Figure
def test_the_shown_png_is_300_dpi(...): IHDR size == figsize*300
def test_matplotlib_pyplot_is_never_imported(): subprocess: show a figure with ide on (fake backend), then
    assert "matplotlib.pyplot" not in sys.modules
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - Check PyCharm's real backend first. PyCharm's helper is `backend_interagg` (it ships in PyCharm's
    `helpers/pycharm_matplotlib_backend`; it is not installed here). If the source is reachable (the PyCharm
    community repository, `python/helpers/pycharm_matplotlib_backend/backend_interagg.py`), confirm that it exports
    `FigureCanvas` with `new_manager`, or `new_figure_manager_given_figure`, and that the manager's or canvas's
    `show()` sends the image.
  - If it only sends through pyplot's figure registry, stop and report to the owner (spec constraint). Do not import
    pyplot.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5: Commit:** `feat: show figures in VS Code's image tab and PyCharm's Plots pane`.

### Task 6: The live results page and `pkt-models page`

**Files:**
- Create: `src/pktmodels/page.py`
- Modify:
  - `src/pktmodels/show.py` (the `page` target);
  - `src/pktmodels/cli.py` (subcommand `page`).
- Test: `tests/test_page.py`

**Interfaces:**
- Produces:
  - `class page.Page(folder: Path)`; `folder` is `run.folder/"page"`.
    - `.add_figure(n, name, caption, fig)`: writes `NN.png` (300 dpi) and tries `NN.fig.pickle`. On failure it
      records `"pickled": false`. It keeps `fig` in `self.live[n]`.
    - `.add_table(n, name, caption, df)`: writes `NN.csv` (all rows) and `NN.html` (the first 50 rows, like
      `report._table`).
    - Both append to `results.json`, a list of `{n, kind, name, caption, files, pickled}`, written to a temp file
      and then `os.replace`d.
    - It copies `index.html` once.
  - `page.save(folder, n, fmt) -> Path`:
    - figure formats `pdf`/`png`/`svg` at 1200 dpi, from `live[n]` if present, else from the pickle;
    - table formats `csv`/`xlsx`, from `NN.csv`;
    - output `folder.parent/"saved"/f"{NN}_{stem(name)}.{fmt}"`.
    - It raises `LookupError("save needs the script running")` for an unpickled figure without a live copy, and
      `ValueError` for an unknown fmt or n.
  - `class page.Server(page: Page)`:
    - `.start() -> str` (the URL) binds `ThreadingHTTPServer(("127.0.0.1", port or 0))` in a daemon thread;
    - `.serve_forever()`;
    - `.stop()`.
    - GET serves files inside the page folder only; any other path is 404.
    - `POST /save?n=NN&fmt=FMT` returns `{"path": ...}` or `{"error": ...}` with 400.
  - `index.html` (a constant in `page.py`, styled like `report.STYLE`):
    - it polls `results.json` every 1 s and appends new entries;
    - buttons per figure: PDF PNG SVG; per table: CSV XLSX;
    - it shows the saved path or the error under the entry;
    - it shows "the script has ended; `pkt-models page` to save" when a fetch fails.
  - Shower's `page` target: a `Page` and a `Server` made on the first result. If `Server.start()` raises, it prints
    `show: page: off (<error>)` once and stops trying. It prints `results page: <url>` once.
  - CLI: `pkt-models page [RUN] [--port N]`. `RUN` defaults to `<cwd>/.run/pktmodels/latest`. It serves until
    Ctrl+C and returns 0.

- [ ] **Step 1: Write the failing tests:**

```python
def test_results_appear_in_the_manifest(tmp_path, fig, df): add both -> results.json has 2 entries, files exist
def test_the_server_serves_the_page_and_saves_at_1200_dpi(tmp_path, fig):
    # start(); GET / -> 200 html; POST /save?n=1&fmt=png -> path; PNG IHDR == figsize*1200; fmt=pdf, svg work
def test_tables_save_as_csv_and_xlsx(...)
def test_paths_outside_the_page_are_not_served(...): GET /../../etc/passwd and /%2e%2e/x -> 404
def test_saving_after_the_script_ended_uses_the_pickle(tmp_path, fig):
    # add, then a new Page object on the same folder (no live) -> page.save(folder, 1, "pdf") works
def test_a_figure_that_cannot_be_pickled_saves_only_while_live(...):   # Review Focus 1
    # fig with ax.plot(...); fig._unpicklable = lambda: 0 (or an artist with a lambda) -> pickled False;
    # save works with live; new Page -> LookupError("save needs the script running")
def test_the_page_is_off_when_the_server_cannot_start(monkeypatch, capsys, fitted):   # Review Focus 2
    # Server.start patched to raise OSError -> one "show: page: off" line; terminal target still printed
def test_pkt_models_page_serves_a_finished_run(tmp_path): cli.main(["page", str(run), "--port", "0"]) in a thread
    # with Server.serve_forever patched to return at once -> returns 0
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement `page.py`, the target and the CLI.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5: Commit:** `feat: a live results page with 1200 dpi save buttons; pkt-models page`.

### Task 7: Notebook display

**Files:**
- Modify:
  - `src/pktmodels/view.py` (`_repr_mimebundle_`, `_repr_html_`, `_repr_png_`);
  - `ViewMixin` (`_repr_mimebundle_` → one text line);
  - `src/pktmodels/show.py` (the `inline` target, the formatters).
- Test: `tests/test_notebook.py`

**Interfaces:**
- Produces:
  - `View._repr_mimebundle_(include=None, exclude=None) -> dict`:
    - a View with a plot whose function needs no argument: `{"image/png": bytes at 300 dpi, "text/plain": repr}`;
    - else with a table: `{"text/html": the first 50 rows, as `report._table`, "text/plain": repr}`;
    - else text: `{"text/html": "<pre>…</pre>", "text/plain": text}`;
    - any exception: `{"text/plain": f"{self.name}: cannot be drawn: {error}"}`.
    - "Needs an argument" means calling `.plot()` raises `TypeError`, or the plot function has a required
      parameter (`inspect.signature`).
  - `_repr_html_` / `_repr_png_` return the matching value of the bundle, or None.
  - `ViewMixin._repr_mimebundle_` returns `{"text/plain": self.summary(print_it=False)}` when it can, else `repr`.
    A step never draws.
  - `inline` target:
    - `IPython.display.display(Image(png 300 dpi))` for figures and `display(HTML(df.head(50).to_html()))` for
      tables;
    - it adds `id(obj)` to `show._shown_this_cell`.
  - The first inline use registers, once per shell:
    - `formatters["image/png"].for_type(Figure, f)` and `formatters["text/html"].for_type(pd.DataFrame, g)`. `f` and
      `g` return None for ids in `_shown_this_cell` and otherwise call the formatter that was registered before;
    - `shell.events.register("post_run_cell", clear)`.

- [ ] **Step 1: Write the failing tests** (`IPython.core.interactiveshell.InteractiveShell.instance()`; skip if
  IPython is missing):

```python
def test_a_figure_view_draws_itself_as_png(...): bundle has "image/png" starting b"\x89PNG"
def test_a_table_view_draws_its_first_50_rows(...): "<table" in html and "first 50 of" note for 80 rows
def test_a_figure_that_needs_a_site_shows_its_table(...)
def test_a_text_view_and_a_failing_view(...): <pre> ; "cannot be drawn" and no raise
def test_a_step_shows_one_line_and_does_not_draw(fitted): "image/png" not in fitted.model._repr_mimebundle_()
def test_a_shown_result_is_not_echoed_again_in_its_cell(...):
    # inline target shows fig; shell.display_formatter.format(fig) has no "image/png";
    # after shell.events.trigger("post_run_cell", None) it has
def test_other_frames_are_untouched(...): df not shown -> html present; df.head() of a shown df -> html present
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5: Commit:** `feat: Views draw themselves in notebooks; shown results are not echoed twice`.

### Task 8: The example, names, docs, and the full check

**Files:**
- Modify:
  - `examples/my_study.py`: `show=True` in the `Study(...)` line; each section comment becomes `# %% <section>`;
  - `docs/python.md` (the same script; a short "Seeing results" section: the switch, the targets, `.run/pktmodels/`,
    the VS Code one-time steps from the spec, `pkt-models page`, 1200/300 dpi);
  - `src/pktmodels/registry.py`: an `Entry` for `show` (part `study`, kind `own`, question `share`, line
    `study.kinases.activity.show()`), and `pkt-models page` mentioned in `help()`;
  - `examples/gallery.py` (regenerate: `uv run ... python tools/build_gallery.py`);
  - `README.md` (three lines: the switch, the run folder, the page command);
  - `CHANGELOG.md [Unreleased]`.
- Test: the existing example, docs, gallery and length tests.

- [ ] **Step 1:** Make the edits. Keep the body of `my_study.py` at 60 non-blank lines or fewer
  (`test_the_front_door_stays_about_fifty_lines`).
- [ ] **Step 2: Run the full check:**
  - `uv run --locked --extra dev --group kits pytest -q`: expected all passed apart from the 8 known skips;
  - `uv run --locked --extra dev --group kits python tools/build_gallery.py --check`: OK;
  - `uv run --locked --extra dev --group kits python tools/run_my_study.py --gallery`: "ran top to bottom";
  - `uv run --locked --extra dev --group kits pkt-models verify`: OK;
  - `python tools/check_public_safe.py`: none flagged.
- [ ] **Step 3: By hand, in a terminal with a tty** (not CI):
  - `PKTMODELS_SHOW=terminal,page uv run --locked --extra dev --group kits python tools/run_my_study.py` (with
    `PKTMODELS_SHOW` set, run_my_study's `setdefault` keeps it): rich tables print and a results-page URL prints;
  - fetch the URL and POST one save;
  - the work folder's `.run/pktmodels/latest/saved/` has the file, and `.run/pktmodels/.gitignore` is there (git
    ignoring it is pinned by Task 1's test).
  - Record what was seen. VS Code and PyCharm are the owner's check.
- [ ] **Step 4: Commit:** `docs: seeing and saving results; the example shows them`.
- [ ] **Step 5: Records.** Append the FACADE_LOG line (`>>`). Add it to `.git/PR_BODY.md` under a `feat/show`
  heading, with "Not run: VS Code and PyCharm by hand (owner)".
