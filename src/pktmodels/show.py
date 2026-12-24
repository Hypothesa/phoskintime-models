"""Showing results where the code runs: `Study(..., show=True)`, or `.show()` on one result.

Targets: "terminal" (rich tables), "ide" (VS Code's image tab, PyCharm's Plots pane), "page" (the live results page,
`page.py`), "inline" (a notebook). `show=True` (or "auto") picks them from the environment (`auto`).
`$PKTMODELS_SHOW` overrides the switch ("0" off, or a comma list of targets, or "auto"); `$CI` turns showing off,
whatever the switch and the variable say.

Showing is a side effect only: every call still returns its DataFrame or Figure, and a target that fails prints one
line (`show: <target>: <error>`) and never raises into the user's script. pyplot is never imported.
"""
from __future__ import annotations

import inspect
import os
import sys
from pathlib import Path

TARGETS = ("terminal", "ide", "page", "inline")
ENV = "PKTMODELS_SHOW"
MAX_ROWS = 20                  #: rows of a table printed in the terminal
_OFF = ("0", "false", "off", "no", "none")
_ON = ("1", "true", "on", "yes", "auto")
_HERE = Path(__file__).resolve().parent
_shown_this_cell: dict[int, object] = {}   #: id -> object shown inline in the running cell (kept alive, so
#: its id is not reused; cleared after the cell)


def _names(value) -> tuple[str, ...]:
    items = [x.strip() for x in value.split(",")] if isinstance(value, str) else [str(x).strip() for x in value]
    items = [x for x in items if x]
    bad = [x for x in items if x not in TARGETS]
    if bad:
        raise ValueError(f"show: unknown target {', '.join(map(repr, bad))}; the targets are {', '.join(TARGETS)} "
                         "(or True / 'auto')")
    return tuple(dict.fromkeys(items))


def resolve(setting) -> tuple[str, ...]:
    """The targets of a `show=` setting, after `$CI` (off) and `$PKTMODELS_SHOW` (overrides)."""
    if os.environ.get("CI"):
        return ()
    env = (os.environ.get(ENV) or "").strip()
    if env:
        if env.lower() in _OFF:
            return ()
        if env.lower() in _ON:
            return auto()
        try:
            return _names(env.lower())
        except ValueError as e:                          # a bad variable never stops the script
            print(f"{e} in ${ENV}={env!r}; showing is off", flush=True)
            return ()
    if setting is None or setting is False:
        return ()
    if setting is True or setting == "auto":
        return auto()
    return _names(setting)


def _kernel() -> bool:
    """Running in an IPython kernel (Jupyter, VS Code's Interactive Window, PyCharm's notebooks)."""
    ipython = sys.modules.get("IPython")
    shell = ipython.get_ipython() if ipython is not None else None
    return shell is not None and getattr(shell, "kernel", None) is not None


def auto() -> tuple[str, ...]:
    """The targets for where the code runs: a notebook, VS Code, PyCharm, another terminal, or nothing."""
    if _kernel():
        return ("inline",)
    if os.environ.get("TERM_PROGRAM") == "vscode" or os.environ.get("PYCHARM_HOSTED") == "1":
        return ("terminal", "ide", "page")
    try:
        tty = sys.stdout.isatty()
    except (AttributeError, ValueError):
        tty = False
    return ("terminal", "page") if tty else ()


def caption() -> str:
    """`<file>:<line>  <code>` of the user's line that made the result (the first frame outside pktmodels)."""
    for frame in inspect.stack(context=1)[1:]:
        file = Path(frame.filename)
        if file.is_relative_to(_HERE) or "runpy" in file.name or frame.filename.startswith("<frozen"):
            continue
        code = (frame.code_context or [""])[0].strip()
        return f"{file.name}:{frame.lineno}  {code}".rstrip()
    return ""


def _no_echo(shell) -> None:
    """Once per shell: in a kernel, an object shown inline in the running cell formats as nothing, so the cell's
    echo of it (its last line) does not show it twice; `_shown_this_cell` is cleared after each cell."""
    if getattr(shell, "_pktmodels_no_echo", False):
        return
    fmt = shell.display_formatter
    original = fmt.format

    def format(obj, include=None, exclude=None):
        if id(obj) in _shown_this_cell and getattr(shell, "kernel", None) is not None:
            return {}, {}
        return original(obj, include=include, exclude=exclude)
    fmt.format = format
    shell.events.register("post_run_cell", lambda *_: _shown_this_cell.clear())
    shell._pktmodels_no_echo = True


def _cell(v) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return "" if v is None else str(v)


def render_table(name: str, df, console, caption: str = "") -> None:
    """`df` as a rich Table titled `name`: the first 20 rows, numbers to 4 significant digits, the columns that fit."""
    from rich.markup import escape
    from rich.table import Table
    rows = df.head(MAX_ROWS)
    cells = {c: [_cell(v) for v in rows[c].tolist()] for c in df.columns}       # widths: the text as shown
    room, shown = max(console.width, 30) - 24, []                    # 24: the "… N more columns" column
    for c in df.columns:
        need = max([len(str(c)), *map(len, cells[c])]) + 3
        if len(shown) >= 2 and need > room:
            break
        shown.append(c)
        room -= need
    more_cols = len(df.columns) - len(shown)
    table = Table(title=escape(str(name)), caption=escape(caption) if caption else None, title_justify="left",
                  caption_justify="left")
    for c in shown:                                  # escape(): values are text, never rich markup
        table.add_column(escape(str(c)), justify="right" if df[c].dtype.kind in "iuf" else "left", no_wrap=True)
    if more_cols:
        table.add_column(f"… {more_cols} more columns", style="dim", no_wrap=True)
    for i in range(len(rows)):
        table.add_row(*[escape(cells[c][i]) for c in shown], *([""] if more_cols else []))
    if len(df) > len(rows):
        table.add_row(f"… {len(df) - len(rows)} more rows", *[""] * (len(shown) - 1 + bool(more_cols)), style="dim")
    console.print(table)


class Shower:
    """Shows each result on its targets; one per Study (`Study.shower`), called by its Views."""

    def __init__(self, run, targets=()):
        self.run, self.targets, self.n = run, tuple(targets), 0
        self._failed: set[str] = set()
        self._where: list[str] = []
        self._opened = False                     # VS Code's tab opened (or said why not) in this run
        self._pg = self._server = None
        self._url, self._page_off = "", False

    def __call__(self, kind: str, name: str, obj, targets=None) -> None:
        targets = self.targets if targets is None else tuple(targets)
        if not targets:
            return
        self.n += 1
        try:
            cap = caption()
        except Exception:                                                   # never into the user's script
            cap = ""
        self._where = []
        for target in sorted(targets, key=lambda t: t == "terminal"):       # the terminal last: it says where
            try:
                getattr(self, f"_{target}")(kind, name, obj, cap)
            except Exception as e:                                          # never into the user's script
                if target not in self._failed:
                    self._failed.add(target)
                    print(f"show: {target}: {e}", flush=True)

    def _ide(self, kind, name, obj, cap):
        """A figure as a 300 dpi PNG in `shown/` and as `.run/pktmodels/current.png`; VS Code opens that file once
        per run (`code -r`; its image preview reloads it), PyCharm gets it in its Plots pane (`$MPLBACKEND`'s
        `new_figure_manager_given_figure(num, figure).show()`, PyCharm's backend_interagg; no pyplot)."""
        if kind != "figure":
            return
        import shutil
        import subprocess
        from pktmodels.runs import stem
        from pktmodels.view import SHOW_DPI
        shown = self.run.folder / "shown"
        shown.mkdir(parents=True, exist_ok=True)
        file = shown / f"{self.n:02d}_{stem(name)}.png"
        obj.savefig(file, dpi=SHOW_DPI)
        current = self.run.root / "current.png"
        tmp = current.with_name(f".current-{os.getpid()}.png")
        shutil.copyfile(file, tmp)
        os.replace(tmp, current)
        if os.environ.get("TERM_PROGRAM") == "vscode":
            if not self._opened:
                self._opened = True
                code = shutil.which("code")
                if code is None:
                    print(f'show: ide: no "code" command; the figure is in {current}', flush=True)
                else:
                    subprocess.Popen([code, "-r", str(current)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
            self._where.append(f"VS Code ({current.name})")
        backend = os.environ.get("MPLBACKEND", "")
        if os.environ.get("PYCHARM_HOSTED") == "1" and backend.startswith("module://"):
            import importlib
            module = importlib.import_module(backend[len("module://"):])
            dpi = obj.dpi
            try:
                obj.set_dpi(SHOW_DPI)
                module.new_figure_manager_given_figure(self.n, obj).show()
            finally:
                obj.set_dpi(dpi)
            self._where.append("PyCharm's Plots pane")
        if not self._where:
            self._where.append(str(file))

    def _inline(self, kind, name, obj, cap):
        """Display the result in the notebook now (a 300 dpi PNG, or the first 50 rows), and keep the cell's echo of
        the same object from showing it again."""
        import html
        import io
        ipython = sys.modules.get("IPython")
        shell = ipython.get_ipython() if ipython is not None else None
        if shell is None:
            raise RuntimeError("not in IPython (a notebook or IPython shell)")
        from IPython.display import HTML, Image, display
        from pktmodels import report
        from pktmodels.view import SHOW_DPI
        _no_echo(shell)
        if kind == "figure":
            buf = io.BytesIO()
            obj.savefig(buf, format="png", dpi=SHOW_DPI)
            display(Image(buf.getvalue(), width=int(obj.get_figwidth() * 100)))
        else:
            display(HTML(f"<b>{html.escape(name)}</b>" + report._table(obj)))
        _shown_this_cell[id(obj)] = obj

    def _page_target(self):
        if self._pg is None and not self._page_off:
            from pktmodels import page
            self._pg = page.Page(self.run.folder / "page")
            self._server = page.Server(self._pg)
            try:
                self._url = self._server.start()
            except Exception as e:
                self._pg, self._server, self._page_off = None, None, True
                raise RuntimeError(f"off ({e})") from e
            print(f"results page: {self._url}", flush=True)
        return self._pg

    def _page(self, kind, name, obj, cap):
        """Add the result to the live page (`page.py`), served while the script runs."""
        pg = self._page_target()
        if pg is None:
            return
        if kind == "figure":
            pg.add_figure(self.n, name, cap, obj)
            self._where.append(f"results page {self._url}")
        else:
            pg.add_table(self.n, name, cap, obj)

    def close(self) -> None:
        """Stop the page's server (it also stops with the script)."""
        if self._server is not None:
            self._server.stop()
            self._server = None

    def _terminal(self, kind, name, obj, cap):
        from rich.console import Console
        if kind == "table":
            render_table(name, obj, Console(), cap)
        else:
            where = "; ".join(self._where) or "not shown here (show=('terminal', 'page') or .save(...))"
            print(f"{name}: {where}", flush=True)
