"""One small View around every result of a `Study`: `.table(top=None)`, `.plot(...)`, `.save(path)`, `.summary()`.

A View holds functions, not copies: `.table()` calls the tool's function that makes the table, `.plot()` the one
that draws the figure, each time. A View only has the words that make sense for its result; another word raises
`NotForThis` with one sentence that says what the result has. The four words are written here and nowhere else in the
ecosystem.

`.save(path)`: the suffix picks the format. Tables: .csv .tsv .xlsx .json .html; figures: .pdf .png .svg (and .jpg),
at 1200 dpi (`SAVE_DPI`; `dpi=` changes it); text: .md .txt. A result with a table and a figure saves the one the
suffix names. A View of a Study saves a relative path under the study's run folder (`runs.Run.path`).
"""
from __future__ import annotations

from pathlib import Path

TABLE_SUFFIXES = (".csv", ".tsv", ".xlsx", ".json", ".html")
FIGURE_SUFFIXES = (".png", ".svg", ".pdf", ".jpg")
TEXT_SUFFIXES = (".md", ".txt")
SAVE_DPI = 1200     #: figures saved by .save, the page and Study.export
SHOW_DPI = 300      #: figures shown (the IDE, the page, a notebook) and embedded in the report


class NotForThis(TypeError):
    """A word that makes no sense for this result (a figure has no table, a table no figure)."""


class View:
    """A result: a table, a figure, a text, or some of them.

    Args:
        name: what it is, for messages and the report ("kinase activity").
        table: a function returning a pandas DataFrame (it may take keyword arguments: `.table(top, **kw)`).
        plot: a function returning a matplotlib Figure (`.plot(*args, **kw)` passes them on).
        text: a function returning a str (equations, an explanation, a summary).
        summary: a function returning a str for `.summary()`; default: made from the table or the text.
        on_figure: called with each figure `.plot()` returns (the Study collects them for its report).
        on_table: called with (name, DataFrame) for each table `.table()` returns.
        run: the study's `runs.Run`; `.save` writes a relative path under it (else as given).
        cache: called as `cache(kind, args, options, compute)` for each table and figure; the Study's session cache
            (`Study.view(owner=...)`). None: computed each time.
        on_show: called as `on_show(kind, name, obj)` after each `.table()` and `.plot()` (the Study's
            `show.Shower`; it has `.targets`). `.save()` and `.summary()` never show.
    """

    def __init__(self, name: str, *, table=None, plot=None, text=None, summary=None, on_figure=None, on_table=None,
                 run=None, cache=None, on_show=None):
        self.name, self._run, self._cache = name, run, cache
        self._table, self._plot, self._text, self._summary = table, plot, text, summary
        self._on_figure, self._on_table, self._on_show = on_figure, on_table, on_show

    def __repr__(self) -> str:
        has = [w for w, f in (("table", self._table), ("plot", self._plot), ("text", self._text)) if f is not None]
        return f"<View {self.name}: {', '.join(has) or 'nothing'}>"

    def __str__(self) -> str:
        return self.text() if self._text is not None else repr(self)

    def _get(self, kind: str, compute, args=(), options=None):
        options = options or {}
        if self._cache is None:
            return compute(*args, **options)
        return self._cache(kind, args, options, lambda: compute(*args, **options))

    def _has(self) -> str:
        words = [w for w, f in (("a table", self._table), ("a figure", self._plot), ("a text", self._text)) if f]
        return " and ".join(words) or "nothing"

    # ---- the four words -------------------------------------------------------------------------------------------
    def table(self, top: int | None = None, **options):
        """The table as a pandas DataFrame; `top`: its first rows only (the tool's order is kept)."""
        if self._table is None:
            raise NotForThis(f"{self.name} is {self._has()}, not a table; use .plot() or .save()")
        df = self._table_of(top, options)
        self._emit("table", df)
        return df

    def plot(self, *args, **options):
        """The figure as a matplotlib Figure (made without pyplot; shown only with the Study's `show=`)."""
        if self._plot is None:
            raise NotForThis(f"{self.name} is {self._has()}, not a figure; use .table() or .save()")
        fig = self._figure_of(args, options)
        self._emit("figure", fig)
        return fig

    def show(self, *args, **options):
        """Show this result on the Study's targets (with `show=` off: on `show.resolve("auto")`, so `$CI` and
        `$PKTMODELS_SHOW` still apply), and return it: the Figure if it has one, else the table, else the text."""
        from pktmodels import show as showing
        targets = getattr(self._on_show, "targets", ()) or showing.resolve("auto")
        if self._plot is not None:
            got, kind = self._figure_of(args, options), "figure"
        elif self._table is not None:
            got, kind = self._table_of(options.pop("top", None), options), "table"
        else:
            text = self.text()
            print(text)
            return text
        self._emit(kind, got, targets)
        return got

    # ---- notebooks (Jupyter, VS Code's Interactive Window, PyCharm) ----------------------------------------------
    def _repr_mimebundle_(self, include=None, exclude=None) -> dict:
        """A View as a cell's last line: its figure (300 dpi), else its table (first 50 rows), else its text. A
        figure that needs an argument (a site) gives way to the table. Never raises: an error is one line."""
        import html
        import io
        from pktmodels import report
        try:
            if self._plot is not None:
                try:
                    fig = self._figure_of((), {})
                except TypeError:                            # it needs an argument
                    fig = None
                if fig is not None:
                    buf = io.BytesIO()
                    fig.savefig(buf, format="png", dpi=SHOW_DPI)
                    return {"image/png": buf.getvalue(), "text/plain": repr(self)}
            if self._table is not None:
                return {"text/html": report._table(self._table_of(None, {})), "text/plain": repr(self)}
            if self._text is not None:
                text = self.text()
                return {"text/html": f"<pre>{html.escape(text)}</pre>", "text/plain": text}
        except Exception as e:
            return {"text/plain": f"{self.name}: cannot be drawn: {e}"}
        return {"text/plain": repr(self)}

    def _table_of(self, top, options):
        df = self._get("table", self._table, (), options)
        if self._on_table is not None:
            self._on_table(self.name, df)
        return df if top is None else df.head(int(top))

    def _figure_of(self, args, options):
        fig = self._get("plot", self._plot, args, options)
        if self._on_figure is not None:
            self._on_figure(self.name, fig)
        return fig

    def _emit(self, kind, obj, targets=None):
        """Show `obj`: `targets` None: on the Study's targets (none: nothing); else on these."""
        shower = self._on_show
        if targets is None:
            if shower is not None:
                shower(kind, self.name, obj)
            return
        if not targets:
            return
        if shower is None:                                   # a View of no Study: .show() still works
            from pktmodels import show as showing
            from pktmodels.runs import Run
            shower = self._on_show = showing.Shower(self._run or Run(), ())
        shower(kind, self.name, obj, targets)

    def text(self) -> str:
        """The text (equations, an explanation)."""
        if self._text is None:
            raise NotForThis(f"{self.name} is {self._has()}, not a text; use .table() or .plot()")
        return self._text()

    def summary(self, print_it: bool = True) -> str:
        """A few lines about the result, printed unless `print_it=False`; returned either way."""
        if self._summary is not None:
            text = self._summary()
        elif self._table is not None:
            df = self._get("table", self._table)
            text = f"{self.name}: {len(df)} rows, {df.shape[1]} columns ({', '.join(map(str, df.columns[:8]))}" \
                   f"{', ...' if df.shape[1] > 8 else ''})"
        elif self._text is not None:
            lines = self._text().splitlines()
            text = "\n".join([f"{self.name}:", *lines[:10], *(["..."] if len(lines) > 10 else [])])
        else:
            text = f"{self.name}: a figure; .plot() draws it"
        if print_it:
            print(text)
        return text

    def save(self, path, *args, dpi: int = SAVE_DPI, **options) -> Path:
        """Write the result to `path`; the suffix picks the format (module docstring). Returns the Path.

        `args` and `options` go to `.plot()` for a figure (`.save("fit.png", site)`) and to `.table()` otherwise;
        `dpi`: a figure's resolution (default 1200)."""
        path = self._run.path(path) if self._run is not None else Path(path)
        suffix = path.suffix.lower()
        path.parent.mkdir(parents=True, exist_ok=True)
        if suffix in FIGURE_SUFFIXES:
            self._figure_of(args, options).savefig(path, dpi=dpi)
        elif suffix in TEXT_SUFFIXES and self._text is not None:
            path.write_text(self.text(), encoding="utf-8")
        elif suffix in TABLE_SUFFIXES or suffix in TEXT_SUFFIXES:
            df = self._table_of(None, options)
            if suffix == ".csv":
                df.to_csv(path, index=False)
            elif suffix == ".tsv":
                df.to_csv(path, sep="\t", index=False)
            elif suffix == ".xlsx":
                df.to_excel(path, index=False)
            elif suffix == ".json":
                df.to_json(path, orient="records", indent=1)
            elif suffix == ".html":
                path.write_text(df.to_html(index=False), encoding="utf-8")
            else:
                path.write_text(df.to_csv(sep="\t", index=False), encoding="utf-8")
        else:
            raise NotForThis(f"{path.name}: unknown suffix {suffix!r}; {self.name} saves as "
                             f"{', '.join(self._suffixes())}")
        return path

    def _suffixes(self) -> list[str]:
        return [*(TABLE_SUFFIXES if self._table else ()), *(FIGURE_SUFFIXES if self._plot else ()),
                *(TEXT_SUFFIXES if self._text or self._table else ())]


class ViewMixin:
    """A step of a Study answers the four words with its main View (`_view()`)."""

    def _v(self, name: str, **parts) -> View:
        """A View of this step: the Study's session cache keeps its tables and figures (`Study.view`)."""
        return self.study.view(name, owner=self, **parts)

    def _fingerprint_files(self) -> list[Path]:
        """The files whose change means "compute again": the step record and the data."""
        return [self.study.root / ".pktmodels" / "steps.json", self.study.root / "data.xlsx"]

    def _view(self) -> View:  # pragma: no cover - every step defines it
        raise NotImplementedError

    def table(self, top: int | None = None, **options):
        return self._view().table(top, **options)

    def plot(self, *args, **options):
        return self._view().plot(*args, **options)

    def save(self, path, *args, **options) -> Path:
        return self._view().save(path, *args, **options)

    def show(self, *args, **options):
        return self._view().show(*args, **options)

    def _repr_mimebundle_(self, include=None, exclude=None) -> dict:
        """A step as a cell's last line (what `.fit()` returns): one line, nothing drawn."""
        name = type(self).__name__.lower().lstrip("_")
        return {"text/plain": f"study.{name} of {self.study.title}: .table(), .plot(), .show(), .save(path)"}

    def summary(self, print_it: bool = True) -> str:
        return self._view().summary(print_it)
