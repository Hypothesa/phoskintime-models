"""The registry's names on a Study's parts (`registry.py`): `Registered` gives each part its attributes and `help()`.

A name is wired to the tool's own method, attribute or function: a DataFrame comes back in a View, a Figure in a
View, anything else (a Path, a dict of Paths, a report, a graph) as the tool gives it. Nothing is computed here,
except drawing a table that has no drawing code of its own (`registry.Entry.plot`)."""
from __future__ import annotations

import sys

import pandas as pd

from pktmodels import tools
from pktmodels.view import NotForThis


# ==== round 2: the registry's names on the parts (registry.py) ======================================================
class Registered:
    """A part answers the registry's names of its part (`registry.BY_PART`), and `help()` lists them."""

    part = ""

    def help(self, print_it: bool = True) -> str:
        """Everything this part offers, grouped by question, one line each; slow lines say "slow"."""
        from pktmodels import registry
        text = registry.lines(self.part)
        if print_it:
            print(text)
        return text

    def __getattr__(self, name):
        from pktmodels import registry
        if name.startswith("_"):
            raise AttributeError(name)
        entry = registry.BY_PART.get(type(self).part, {}).get(name)
        if entry is None or entry.kind == "own":
            raise AttributeError(f"study.{type(self).part} has no {name!r}; study.{type(self).part}.help() lists what "
                                 "it has")
        return _wire(self, entry)

    # where a registry entry's method lives (Entry.source); parts override what they have
    def _source(self, source: str):
        if source == "ptmcurve" or source == "ptmcurve_bundle":
            return tools.get("ptmcurve")
        if source == "ptmweave":
            return tools.get("ptmweave")
        if source == "obj":
            return self.obj
        raise RuntimeError(f"study.{self.part}: no {source}")

    def _ids_for(self, entry, name, table=None) -> list[str]:
        """The ids of the tool's table that a name stands for (to pick rows to draw)."""
        return [_translate(self.study, entry.arg or "any", name)]


def _translate(study, arg, name):
    if name is None or arg is None:
        return name
    return study.resolve(name, None if arg == "any" else arg)


def _member(part, entry):
    src = part._source(entry.source)
    obj = src
    for attr in (entry.method or entry.name).split("."):
        obj = getattr(obj, attr, None)
        if obj is None:
            owner = type(src).__name__ if not isinstance(src, type(sys)) else src.__name__
            raise tools.ToolMissing(f"{owner} has no {entry.method or entry.name} ({entry.call}); install the release "
                                    "that has it")
    return obj


def _value(part, entry, **kw):
    member = _member(part, entry)
    if entry.keyword and kw.get(entry.keyword) is not None:
        kw[entry.keyword] = _translate(part.study, entry.arg, kw[entry.keyword])
    if entry.source == "ptmcurve_bundle":
        return member(part.bundle, **kw)
    value = member(**kw) if callable(member) else member
    if value is None:
        raise NotForThis(f"study.{entry.part}.{entry.name}: the result has none ({entry.call})")
    if isinstance(value, dict) and entry.kind == "table":           # {name: record} (ptmweave.connectors.sources)
        value = pd.DataFrame.from_dict(value, orient="index").rename_axis("name").reset_index()
    return value


def _draw(part, entry, table, first=None, top: int = 10, **kw):
    """A table drawn as lines or bars (registry `plot`); `first` names the entity to draw, `top` the number."""
    from matplotlib.figure import Figure
    spec = entry.plot
    tool_filters = entry.keyword is not None and callable(_member(part, entry))
    df = table(**({entry.keyword: first} if first is not None and tool_filters else {}), **kw)
    fig = Figure(figsize=(5.5, 3.6), layout="constrained")
    ax = fig.subplots()
    if spec[0] == "bars":
        _, label, value = spec
        d = df.sort_values(value, ascending=False).head(top)
        ax.barh(d[label].astype(str)[::-1], d[value][::-1])
        ax.set(xlabel=value, title=entry.name)
        return fig
    _, idcol, x, ys = spec[:4]
    series = spec[4] if len(spec) > 4 else None
    if first is not None and idcol is not None and not tool_filters:
        df = df[df[idcol].astype(str).isin(part._ids_for(entry, first, df))]
        if df.empty:
            raise KeyError(f"{first}: no rows in study.{entry.part}.{entry.name}")
    if first is None and idcol is not None:
        keep = df.groupby(idcol)[ys[0]].apply(lambda v: v.abs().max()).sort_values(ascending=False).head(top).index
        df = df[df[idcol].isin(keep)]
    groups = [c for c in (idcol, series) if c is not None]
    for key, g in (df.groupby(groups) if groups else [((), df)]):
        g = g.sort_values(x)
        label = " ".join(map(str, key if isinstance(key, tuple) else (key,)))
        for y in ys:
            ax.plot(g[x], g[y], "o-" if y == ys[0] and len(ys) > 1 else "-", ms=3, lw=0.8 if series else 1.4,
                    label=f"{label} {y}".strip() if not series else None)
    ax.set(xlabel=x, ylabel=", ".join(ys), title=f"{entry.name}" + (f": {first}" if first is not None else ""))
    if not series and len(ax.lines) <= 12:
        ax.legend(fontsize=7)
    return fig


def _wire(part, entry):
    study, name = part.study, f"{entry.part} {entry.name}"
    if entry.kind == "table":
        table = lambda **kw: _value(part, entry, **kw)   # noqa: E731
        plot = (lambda first=None, **kw: _draw(part, entry, table, first, **kw)) if entry.plot else None
        return study.view(name, owner=part, table=table, plot=plot)
    if entry.kind == "of":
        member = _member(part, entry)
        return lambda who: study.view(f"{name} of {who}", owner=part,
                                      table=lambda: member(_translate(study, entry.arg, who)))
    if entry.kind == "tables":
        def pick(name=None):
            got = _value(part, entry)
            which = next(iter(got)) if name is None else name
            if which not in got:
                raise KeyError(f"{entry.part}.{entry.name}: no table {which!r}; it has {list(got)}")
            return got[which]
        view = study.view(name, owner=part, table=pick, summary=lambda: f"{name}: tables {', '.join(_value(part, entry))}; "
                          ".table(name=...) picks one")
        view.tables = lambda: _value(part, entry)
        return view
    if entry.kind == "figure":
        return study.view(name, owner=part, plot=lambda **kw: _member(part, entry)(**kw))
    if entry.kind == "call":
        def call(*args, **kw):
            member = _member(part, entry)
            args = [getattr(a, "result", a) for a in args]           # a lab View stands for its sim.Result
            got = member(part.bundle, *args, **kw) if entry.source == "ptmcurve_bundle" else member(*args, **kw)
            if isinstance(got, pd.DataFrame):
                return study.view(name, table=lambda: got)
            wrap = getattr(part, "_wrap", None)
            return wrap(f"{entry.name}", got) if wrap is not None else got
        call.__doc__ = f"{entry.call}{' (slow)' if entry.slow else ''}"
        return call
    raise ValueError(f"registry: unknown kind {entry.kind!r}")
