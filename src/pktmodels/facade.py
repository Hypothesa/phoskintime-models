"""`pktmodels.Study`: one study folder, from raw files to a tested model, one plain line per step.

The class connects the tools and makes their results pleasant; it adds no science. Every step calls the tool's own
function (through `pktmodels.tools`, `pkt.py` and `weave.py`) and every result is a `View` (`view.py`): `.table()`,
`.plot()`, `.save()`, `.summary()`. Names such as "STAT5A Y694" and "JAK1" are resolved in one place (`names.py`),
and each tool gets its own ids.

    from pktmodels import Study
    study = Study("studies/il2", title="IL-2 signalling")     # opens the folder, or makes it (phoskintime study init)
    study.data.add("protein", "raw/protein.csv", unit="min", values="linear_fc")
    study.kinases.fit(); study.kinases.activity.plot(top=10)
    study.model.fit(likelihood="log_fc_gaussian"); study.model.plot()

A finished step is skipped when the files it read and its settings are unchanged, and it says so (`steps.py`);
`.fit(again=True)` runs it anyway. The steps write only where the tools write (`results*`, `network/`) or in the
hidden `.pktmodels/`, so the record PhosKinTime keeps of the folder changes only when an input changes.
"""
from __future__ import annotations

import os
import shlex
import shutil
import sys
from pathlib import Path

import pandas as pd

from pktmodels import pkt, runs, show as showing, steps as S, tools
from pktmodels.names import Names
from pktmodels.view import SAVE_DPI, NotForThis, View, ViewMixin
from pktmodels.wiring import Registered

LAYERS = ("mrna", "protein", "phospho")
#: the readable columns of a layer's sheet, as `phoskintime study init` lays them out (then condition, replicate, times)
SHEET_IDS = {"mrna": ["protein", "gene"], "protein": ["protein", "gene"],
             "phospho": ["protein", "gene", "residue", "position", "ptm", "ptm_id"]}
SERIES = ["condition", "replicate"]
#: the sources of `network.build(predicted=True)`: ptmweave's default plus the Kinase Library (ptmweave, FACADE_LOG W3)
PREDICTED_SOURCES = ["omnipath", "kinase_library"]
#: where the steps write, inside the study folder (results*: left out of PhosKinTime's record of the folder)
CURVES_DIR, UDE_DIR, KINOPT_DIR, TFOPT_DIR = "results_ptmcurve", "results_ude", "results_kinopt", "results_tfopt"
SOURCES_DIR = "sources"          # what ptmcurve convert made of an instrument file: an input of the study
#: a ptmweave mapping table for `ptmweave map` (default: ptmweave's cached UniProt table)
MAPPING_ENV = "PKTMODELS_MAPPING"


def say(text: str) -> None:
    print(text, flush=True)


def _label(t) -> str:
    """A time as a column name: 0, 15, 0.5 (as `fetch.time_label`)."""
    from pktmodels.fetch import time_label
    return time_label(float(t))


def _read_table(file) -> pd.DataFrame:
    p = Path(file)
    if p.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(p, dtype=object)
    return pd.read_csv(p, sep="\t" if p.suffix.lower() in (".tsv", ".txt", ".tab") else ",", dtype=object,
                       keep_default_na=False, na_values=[""])


def _wide(df: pd.DataFrame, ids: list[str], where: str) -> pd.DataFrame:
    """A long table (time, value) as a layer's sheet: one row per entity and series, one column per time. Nothing is
    added, dropped or averaged: a second value for one cell is an error."""
    keys = [c for c in [*ids, *SERIES] if c in df.columns and df[c].notna().any()]
    dup = df.duplicated([*keys, "time"], keep=False)
    if dup.any():
        first = df[dup].iloc[0]
        raise ValueError(f"{where}: {int(dup.sum())} rows give a second value for one entity, series and time "
                         f"(e.g. {dict(first[[*keys, 'time']])}); one value is expected, none is picked")
    df = df.assign(_t=pd.to_numeric(df["time"]))
    wide = df.pivot(index=keys, columns="_t", values="value").sort_index(axis=1)
    wide.columns = [_label(t) for t in wide.columns]
    return wide.reset_index()


class Study:
    """A study folder and the tools that work on it.

    Args:
        folder: the study folder; made with `phoskintime.study.init` when it does not exist (or is empty).
        title: the study's name for a new folder (`[study] name`) and the report; default: the folder's name.
        mapping: a ptmweave mapping table for the ids (`phoskintime study map --mapping`); default
            `$PKTMODELS_MAPPING`, else ptmweave's cached UniProt table.
        offline: map ids with ptmweave's cached files only.
        show: show every table and figure where the code runs (`show.py`): False (default), True or "auto" (chosen
            by environment), or targets ("terminal", "ide", "page", "inline"). `$CI` turns it off;
            `$PKTMODELS_SHOW` overrides it. Return values never change.

    Attributes:
        data, curves, network, kinases, tfs, model, gaps: the steps (ptmcurve, ptmweave, KinOpt, TFOpt, PhosKinTime,
            phoskintime-ude). names: the study's names (`names.Names`).
    """

    def __init__(self, folder, title: str | None = None, *, mapping=None, offline: bool = False, show=False):
        self.run = runs.Run()                   # where everything this Study saves goes (.run/pktmodels/<run id>/)
        self.shower = showing.Shower(self.run, showing.resolve(show))
        self.root = Path(folder).expanduser().resolve()
        if not (self.root / "config.toml").is_file():
            pkt.study().init(self.root, name=title)
            say(f"{self.root}: a new study folder (phoskintime study init)")
        self.title = title or self._name()
        self.mapping = mapping if mapping is not None else os.environ.get(MAPPING_ENV) or None
        self.offline = offline
        self.names = Names(self.root)
        self.steps = S.Steps(self.root, say=say)
        self.shown: list[tuple[str, str, object]] = []      # (kind, name, table or figure) of this session
        self._cache: dict = {}                               # Study.view(owner=...): the session cache
        self.data, self.curves, self.network = Data(self), Curves(self), Network(self)
        self.kinases, self.tfs, self.model, self.gaps = Kinases(self), TFs(self), Model(self), Gaps(self)

    def __repr__(self) -> str:
        return f"Study({str(self.root)!r}, title={self.title!r})"

    def _name(self) -> str:
        import tomllib
        st = tomllib.loads((self.root / "config.toml").read_text(encoding="utf-8")).get("study") or {}
        return st.get("name") or self.root.name

    # ---- shared --------------------------------------------------------------------------------------------------
    def view(self, name: str, *, owner=None, **parts) -> View:
        """A View whose tables and figures this session's report collects. With an `owner` (a step), they are
        computed once and kept until a file of `owner._fingerprint_files()` changes (a step finished, new data)."""
        cache = (lambda kind, args, options, compute: self._cached(owner, name, kind, args, options, compute)) \
            if owner is not None else None
        return View(name, on_figure=lambda n, f: self.shown.append(("figure", n, f)),
                    on_table=lambda n, t: self.shown.append(("table", n, t)), run=self.run, cache=cache,
                    on_show=self.shower, **parts)

    def _cached(self, owner, name, kind, args, options, compute):
        stamp = tuple((p.stat().st_mtime_ns, p.stat().st_size) if p.exists() else None
                      for p in map(Path, owner._fingerprint_files()))
        key = (id(owner), name, kind, args, tuple(sorted(options.items())), stamp)
        try:
            hash(key)
        except TypeError:                                    # an argument that cannot be a key: not kept
            return compute()
        if key not in self._cache:
            self._cache[key] = (owner, compute())    # the owner is kept, so its id is never another's
        got = self._cache[key][1]
        return got.copy() if isinstance(got, pd.DataFrame) else got

    def resolve(self, name, kind: str | None = None) -> str:
        """The canonical id of a name ("STAT5A Y694", "JAK1", "P42229-Y-694-phospho"); `names.Names.resolve`."""
        self.ids()
        return self.names.resolve(name, kind)

    def ids(self, again: bool = False) -> dict | None:
        """Map the data's entities to canonical ids (`phoskintime.study.map_ids`, which runs `ptmweave map`), unless
        the data are unchanged since the last mapping. Returns map_ids's counts, or None when nothing was run."""
        data, out = self.root / "data.xlsx", [self.root / "ids.csv", self.root / "ids_input.csv"]
        settings = {"mapping": str(self.mapping) if self.mapping else None, "offline": self.offline}
        if not data.is_file():
            return None
        quiet = S.Steps(self.root, say=lambda _: None)
        if not again and quiet.unchanged("ids", [data], settings, out):
            return None
        command = None
        if not os.environ.get("PTMWEAVE") and shutil.which("ptmweave") is None:      # this Python's ptmweave
            command = shlex.join([sys.executable, "-c", "import sys; from ptmweave.cli import main; sys.exit(main())"])
        counts = pkt.study().map_ids(self.root, command=command, mapping_table=self.mapping and str(self.mapping),
                                     offline=self.offline)
        say(f"ids: {counts['ok']} of {counts['entities']} entities have a canonical id"
            + (f"; not mapped: {counts['not_ok']} (ids.csv says why)" if counts["not_ok"] else ""))
        quiet.done("ids", [data], settings, out)
        return counts

    def help(self, print_it: bool = True) -> str:
        """Everything the study offers, grouped by question, one line each; slow lines say "slow"."""
        from pktmodels import registry
        text = registry.lines()
        if print_it:
            print(text)
        return text

    def rivals(self, *families: str) -> "Rivals":
        """One study folder per model family of `api.presets()`: same data, network and settings; only the reactions
        change (the study's own `[[observables]]` stay)."""
        return Rivals(self, families)

    def summary(self, print_it: bool = True) -> str:
        """What the folder holds and which steps have finished."""
        lines = [f"{self.title} ({self.root})"]
        if (self.root / "data.xlsx").is_file():
            for layer, df in self.data.sheets().items():
                lines.append(f"  {layer}: {len(df)} rows")
        done = S.Steps(self.root)._read()
        lines.append("  finished: " + (", ".join(sorted(k for k in done if k != "ids")) or "nothing yet"))
        text = "\n".join(lines)
        if print_it:
            print(text)
        return text

    # ---- show it, share it ---------------------------------------------------------------------------------------
    def report(self, file) -> Path:
        """One HTML file with this session's tables and figures, the sha256 of the study's files and the tools'
        versions (`report.write`)."""
        from pktmodels import report
        return report.write(self, self.run.path(file))

    def export(self, folder, figures: str = "pdf") -> Path:
        """The model's standards (`api.export_standards`: SBML, equations, SED-ML, PEtab) in `folder/model`, this
        session's tables (CSV) and figures (`figures`: pdf, png or svg, at 1200 dpi), and the report. A relative
        `folder` is in the run folder."""
        if figures not in ("pdf", "png", "svg"):
            raise ValueError(f"figures={figures!r}: pdf, png or svg")
        folder = self.run.path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.model.export(folder / "model")
        for i, (kind, name, obj) in enumerate(self.shown, 1):
            stem = f"{i:02d}_" + "".join(c if c.isalnum() else "_" for c in name).strip("_")
            if kind == "table":
                (folder / "tables").mkdir(parents=True, exist_ok=True)
                obj.to_csv(folder / "tables" / f"{stem}.csv", index=False)
            else:
                (folder / "figures").mkdir(parents=True, exist_ok=True)
                obj.savefig(folder / "figures" / f"{stem}.{figures}", dpi=SAVE_DPI)
        self.report(folder / "report.html")
        say(f"export: {folder}")
        return folder

    def bundle(self, out=None, **options) -> Path:
        """The model's run bundle for the viewers (`api.make_bundle`). Registering it is `pkt-models register`."""
        return self.model.bundle(out, **options)

    def explore(self, **options):
        """Open the fitted model in PhosKinTime's app (`networkmodel.app.server.serve`) until Ctrl+C."""
        return self.model.explore(**options)


# ==== data ===========================================================================================================
#: the data coverage figure: (missing, measured); measured is the docs' teal
COVERAGE_COLOURS = ("#eeeeee", "#0f6f67")


class Data(Registered, ViewMixin):
    """The study's data: one sheet per layer in `data.xlsx` and a `meta` row each, as `phoskintime study init` lays
    them out. Values and units are written as they are: PhosKinTime converts them (`study.convert`)."""

    part = "data"

    def __init__(self, study: Study):
        self.study = study

    @property
    def path(self) -> Path:
        return self.study.root / "data.xlsx"

    def sheets(self) -> dict[str, pd.DataFrame]:
        """The layer sheets that hold rows."""
        if not self.path.is_file():
            return {}
        book = pd.read_excel(self.path, sheet_name=None, dtype=object)
        return {k: v for k, v in book.items() if k in LAYERS and len(v)}

    def meta(self) -> pd.DataFrame:
        return pd.read_excel(self.path, sheet_name="meta", dtype=object)

    def add(self, layer: str, file, unit: str | None = None, values: str | None = None, design=None, *,
            baseline=None) -> Path:
        """Write one layer's sheet and its `meta` row from a file, or the `conditions` sheet.

        Args:
            layer: "mrna", "protein" or "phospho"; or "conditions": the experiment's conditions as you describe them
                (columns as `phoskintime study init` lays them out: condition, stimulus, perturbation, dose,
                description), written as given. PhosKinTime refuses data whose conditions the sheet does not declare.
            file: a table in the sheet's layout (readable columns, condition, replicate, one column per time), or a
                long one (the readable columns, condition, replicate, `time`, `value`); CSV, TSV or xlsx. With
                `design`: an instrument file, read by `ptmcurve.convert` first.
            unit: the time unit of the file ("s", "min", "h"); with `design`, the design's.
            values: what the values are ("linear_fc", "log2_fc", "intensity", "log2_intensity"); with `design`,
                what ptmcurve read.
            design: the design table (sample, condition, replicate, time, time_unit) or SDRF of an instrument file.
            baseline: the `meta` baseline, your choice; PhosKinTime takes either of two forms:
                `baseline=0` (a time): each series against its sample at that time, in the file's own time unit;
                `baseline="first"`: each series against its earliest time, for data that start after t = 0.
                Fold changes need none; intensities need one, and PhosKinTime refuses them without
                (`phoskintime.study.convert.resolve`). No baseline is ever chosen for you.

        Returns:
            Path: data.xlsx.
        """
        if layer == "conditions":
            return self._conditions(file)
        if layer not in LAYERS:
            raise ValueError(f"layer {layer!r}: one of {[*LAYERS, 'conditions']}")
        where = f"{Path(file).name} -> {layer}"
        if design is not None:
            table, unit, values = self._converted(layer, file, design, unit, values)
        else:
            if unit is None or values is None:
                raise ValueError(f"{where}: give unit= and values= (what the file's times and values are); "
                                 "nothing is assumed")
            table = _read_table(file)
            table.columns = [str(c).strip() for c in table.columns]
            if {"time", "value"} <= set(table.columns):
                table = _wide(table, SHEET_IDS[layer], where)
        # PhosKinTime's own reading of the meta row, before anything is written: its spellings, the baseline's two
        # forms, and its refusal of intensities without a baseline, with its messages
        pkt.study_convert().resolve(where, meta={"time_unit": unit, "value_type": values, "baseline": baseline})
        if not {"protein", "ptm_id"} & set(table.columns):
            raise ValueError(f"{where}: no protein column (or ptm_id); columns {list(table.columns)}")
        self._write(layer, table, {"sheet": layer, "time_unit": unit, "value_type": values,
                                   "baseline": "" if baseline is None else baseline})
        say(f"data: {layer}: {len(table)} rows from {Path(file).name} ({unit}, {values})")
        return self.path

    def _conditions(self, file) -> Path:
        """The conditions sheet from a table, in the columns `phoskintime study init` wrote (nothing is filled in)."""
        header = list(pd.read_excel(self.path, sheet_name="conditions", nrows=0).columns) \
            if "conditions" in pd.ExcelFile(self.path).sheet_names else ["condition"]
        table = _read_table(file)
        table.columns = [str(c).strip() for c in table.columns]
        extra = [c for c in table.columns if c not in header]
        if "condition" not in table.columns or extra:
            raise ValueError(f"{Path(file).name} -> conditions: columns {list(table.columns)}; the sheet has {header}"
                             f"{f' (not {extra})' if extra else ''} and needs condition")
        self._write("conditions", table.reindex(columns=header), None)
        say(f"data: conditions: {', '.join(map(str, table['condition']))} from {Path(file).name}")
        return self.path

    def _converted(self, layer, file, design, unit, values):
        """`ptmcurve.convert(file, out, design)`, then the canonical long table as the layer's sheet."""
        pc = tools.get("ptmcurve", "convert")
        out = self.study.root / SOURCES_DIR / f"{layer}.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        for old in out.parent.glob(f"{layer}.instrument.*"):            # one instrument file per layer
            old.unlink()
        shutil.copyfile(file, out.with_suffix(".instrument" + Path(file).suffix))   # what ptmcurve smooth reads
        shutil.copyfile(design, out.with_suffix(".design" + Path(design).suffix))
        done = pc.convert(file, out, design=design)
        dropped = ", ".join(f"{k}: {v}" for k, v in done.dropped.items()) or "none"
        say(f"ptmcurve convert: {Path(file).name} -> {done.path.name}; rows dropped: {dropped}")
        for note in done.notes:
            say(f"  {note}")
        long = pd.read_csv(done.path, dtype=object, keep_default_na=False, na_values=[""])
        samples = pd.DataFrame(done.design["samples"])
        long = long.merge(samples[["sample", "condition", "replicate", "time"]], on="sample", how="left")
        if long["time"].isna().any():
            raise ValueError(f"{Path(file).name}: samples without a time in the design: "
                             f"{sorted(long.loc[long['time'].isna(), 'sample'].unique())[:5]}")
        read = {"time_unit": done.design.get("time_unit"),
                "value_type": "/".join(sorted(long["value_type"].dropna().unique()))}
        for key, given in (("time_unit", unit), ("value_type", values)):
            if given is not None and str(given) != str(read[key]):
                raise ValueError(f"{Path(file).name}: {key}={given!r} given, ptmcurve read {read[key]!r}")
        if "ptm_id" in long and not long["ptm_id"].fillna("").str.strip().any():
            long = long.drop(columns="ptm_id")
        return _wide(long, SHEET_IDS[layer], Path(file).name), read["time_unit"], read["value_type"]

    def _write(self, layer: str, table: pd.DataFrame, meta_row: dict | None) -> None:
        book = pd.read_excel(self.path, sheet_name=None, dtype=object)
        book[layer] = table
        meta = book.get("meta", pd.DataFrame(columns=["sheet", "time_unit", "value_type", "baseline"]))
        if meta_row is None:                          # the conditions sheet has no meta row
            meta_row = {}
        at = meta.index[meta["sheet"].astype(str) == layer]
        if not meta_row:
            book["meta"] = meta
        elif len(at):                                   # in place: the rows keep their order
            for k, v in meta_row.items():
                meta.loc[at[0], k] = v
            book["meta"] = meta.drop(index=at[1:])
        else:
            book["meta"] = pd.concat([meta, pd.DataFrame([meta_row])], ignore_index=True)
        order = [*(k for k in book if k not in ("meta", "conditions")), "meta", *(["conditions"] if "conditions" in book else [])]
        new = self.path.with_name(".data.new.xlsx")
        with pd.ExcelWriter(new) as xw:
            for name in order:
                book[name].to_excel(xw, sheet_name=name, index=False)
        before, after = (pd.read_excel(f, sheet_name=None, dtype=object) for f in (self.path, new))
        if list(before) == list(after) and all(before[k].equals(after[k]) for k in before):
            new.unlink()        # the same sheets: keep the file, so that its sha256, and the steps that read it, stay
        else:
            new.replace(self.path)

    def from_chronosptm(self, key: str, *, api: str | None = None, records=None, pack=None) -> Path:
        """The layers of a ChronosPTM study (`pkt-models fetch`: `chronos.fetch_records`, `fetch.to_study`).

        Args:
            key: the study key.
            api: ChronosPTM's base URL. records: a records file (JSON) or list instead of the API.
            pack: the study pack, for its baseline time and time unit (and `chronos.fetch_study`'s checks); without
                one, the records must name one baseline time and one time unit.
        """
        import json
        from pktmodels import chronos, fetch, weave
        if pack is not None:
            meta = json.loads((Path(pack) / "metadata.json").read_text())
            if records is None:
                records, _ = chronos.fetch_study(api, pack)
            baseline, unit = meta["baseline_time"], meta.get("time_unit", "hours")
        else:
            if records is None:
                if api is None:
                    raise ValueError("from_chronosptm needs api= (ChronosPTM's URL), records= or pack=")
                records = chronos.fetch_records(api, key)
            baseline, unit = self._one(records, "baseline_time"), self._one(records, "time_unit")
        if isinstance(records, (str, Path)):
            records = json.loads(Path(records).read_text())
        mapper = weave.mapper(self.study.mapping, None, self.study.offline)
        obs, ref, ids = fetch.to_study(records, baseline, mapper=mapper, time_unit=unit)
        out = self.study.root / ".pktmodels" / "fetched" / key
        fetch.write_fetched(out, obs, {**ref, "study_key": key}, ids)
        (out / "data_ref.json").write_text(json.dumps({**ref, "study_key": key, "via": "pktmodels.Study"}, indent=2, default=str))
        sheets = fetch.read_sheets(out / "data.xlsx")
        meta = sheets.pop("meta")
        for layer, table in sheets.items():
            if layer in LAYERS:
                row = meta[meta["sheet"] == layer].iloc[0].to_dict()
                self._write(layer, table, {k: ("" if pd.isna(v) else v) for k, v in row.items()})
                say(f"data: {layer}: {len(table)} rows from ChronosPTM {key} ({row['time_unit']}, {row['value_type']})")
        return self.path

    @staticmethod
    def _one(records, field):
        vals = {r.get(field) for r in records}
        if len(vals) != 1:
            raise ValueError(f"the records give {len(vals)} values of {field} ({sorted(map(str, vals))}); pass pack=")
        return vals.pop()

    # ---- coverage --------------------------------------------------------------------------------------------------
    def coverage(self) -> pd.DataFrame:
        """One row per sheet row: layer, entity, condition, replicate, and how many of the sheet's times have a value."""
        rows = []
        for layer, df in self.sheets().items():
            times = [c for c in df.columns if c not in [*SHEET_IDS[layer], *SERIES]]
            for r in df.to_dict("records"):
                who = " ".join(str(r[c]) for c in ("gene", "protein") if c in r and pd.notna(r[c]))[:40]
                site = f" {r['residue']}{r['position']}" if layer == "phospho" and pd.notna(r.get("residue")) else ""
                rows.append({"layer": layer, "entity": (who.split(" ")[0] if who else str(r.get("ptm_id"))) + site,
                             "condition": r.get("condition", ""), "replicate": r.get("replicate", ""),
                             "times": len(times), "measured": int(sum(pd.notna(r[t]) for t in times))})
        return pd.DataFrame(rows, columns=["layer", "entity", "condition", "replicate", "times", "measured"])

    def _coverage_figure(self):
        from matplotlib.colors import ListedColormap
        from matplotlib.figure import Figure
        from matplotlib.patches import Patch
        sheets = self.sheets()
        if not sheets:
            raise NotForThis("the study has no data yet; add a layer with study.data.add(...)")
        missing, measured = COVERAGE_COLOURS
        fig = Figure(figsize=(4.2 * len(sheets), 3.4), layout="constrained")
        for ax, (layer, df) in zip(fig.subplots(1, len(sheets), squeeze=False)[0], sheets.items()):
            times = [c for c in df.columns if c not in [*SHEET_IDS[layer], *SERIES]]
            present = df[times].notna().to_numpy(dtype=float)
            ax.imshow(present, aspect="auto", cmap=ListedColormap([missing, measured]), vmin=0, vmax=1,
                      interpolation="nearest")
            labels = self.coverage().query("layer == @layer")
            reps = labels["replicate"].astype(str).str.strip()
            rep = [f"rep {r}" if reps.nunique() > 1 and r else "" for r in reps]     # replicates: one row each
            ax.set_yticks(range(len(df)), [" ".join(w for w in (str(e), str(c), r) if w and w != "nan")
                                           for e, c, r in zip(labels["entity"], labels["condition"], rep)], fontsize=6)
            ax.set_xticks(range(len(times)), times, fontsize=7, rotation=90)
            ax.set(title=f"{layer}: {int(present.sum())} values", xlabel="time")
            ax.set_xticks([x - 0.5 for x in range(len(times) + 1)], minor=True)      # one cell per value
            ax.set_yticks([y - 0.5 for y in range(len(df) + 1)], minor=True)
            ax.grid(which="minor", color="white", linewidth=1.5)
            ax.tick_params(which="minor", length=0)
        fig.legend(handles=[Patch(color=measured, label="measured"), Patch(color=missing, label="missing")],
                   loc="outside lower center", ncols=2, frameon=False, fontsize=8)
        return fig

    def _view(self) -> View:
        return self._v("data coverage", table=self.coverage, plot=self._coverage_figure)


# ==== curves (ptmcurve) ==============================================================================================
class Curves(Registered, ViewMixin):
    """The phospho layer's curves: `ptmcurve.smooth` on its long table, read as a `ptmcurve.Bundle`."""

    layer, part = "phospho", "curves"

    def _source(self, source):
        return self.bundle if source == "bundle" else super()._source(source)

    def _ids_for(self, entry, name, table=None):
        return self._site_ids(name)

    def __init__(self, study: Study):
        self.study = study
        self._bundle = None

    @property
    def out(self) -> Path:
        return self.study.root / CURVES_DIR / self.layer

    @property
    def bundle(self):
        """The `ptmcurve.Bundle` (raises until `.fit()` has made one)."""
        if self._bundle is None:
            if not (self.out / "metadata.json").is_file():
                raise RuntimeError(f"{self.out}: no ptmcurve bundle yet; call study.curves.fit() first")
            self._bundle = tools.get("ptmcurve", "Bundle").Bundle(self.out)
        return self._bundle

    def _input(self):
        """(input, design, value_type, time_unit) for ptmcurve smooth: the instrument file `data.add` read with its
        design (ptmcurve reads it as `ptmcurve smooth --input FILE --design DESIGN` does), else the sheet as a plain
        long table (site_id, condition, replicate, time, value)."""
        root = self.study.root
        instrument = next(iter(sorted((root / SOURCES_DIR).glob(f"{self.layer}.instrument.*"))), None)
        if instrument is not None:
            design = next(iter(sorted((root / SOURCES_DIR).glob(f"{self.layer}.design.*"))), None)
            return instrument, design, None, None
        sheet = self.study.data.sheets().get(self.layer)
        if sheet is None:
            raise RuntimeError(f"the study has no {self.layer} data; study.data.add({self.layer!r}, ...) first")
        meta = self.study.data.meta().set_index("sheet").loc[self.layer]
        self.study.ids()
        ids = pd.read_csv(root / "ids.csv", dtype=str, keep_default_na=False)
        ids = ids[(ids["status"] == "ok") & (ids["residue"] != "")]
        key = ["accession", "residue", "position", "ptm"]
        times = [c for c in sheet.columns if c not in [*SHEET_IDS[self.layer], *SERIES]]
        long = sheet.melt(id_vars=[c for c in sheet.columns if c not in times], value_vars=times, var_name="time",
                          value_name="value").dropna(subset=["value"])
        long = long.rename(columns={"protein": "accession"}).astype({"position": str})
        long["position"] = long["position"].str.replace(r"\.0$", "", regex=True)
        long = long.merge(ids[[*key, "id"]], on=key, how="inner")
        out = root / ".pktmodels" / "curves" / f"{self.layer}_long.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        table = long.rename(columns={"id": "site_id"}).assign(
            condition=lambda d: d.get("condition", pd.Series("default", index=d.index)).fillna("default"),
            replicate=lambda d: d.get("replicate", pd.Series("1", index=d.index)).fillna("1"))
        table[["site_id", "condition", "replicate", "time", "value"]].to_csv(out, index=False)
        return out, None, meta["value_type"], meta["time_unit"]

    def fit(self, again: bool = False, **options) -> "Curves":
        """`ptmcurve.smooth` on the layer (options as `ptmcurve smooth`'s, with its defaults), its ids mapped by
        `ptmcurve.entities` and `ptmweave map --key site_id`. Returns self."""
        pc = tools.get("ptmcurve", "smooth", "entities")
        source, design, value_type, time_unit = self._input()
        settings = {"value_type": value_type, "time_unit": time_unit, **options}
        reads = [source, *([design] if design else [])]
        if not again and self.study.steps.unchanged("curves", reads, settings, [self.out / "metadata.json"]):
            return self
        from pktmodels import weave
        work = self.study.root / ".pktmodels" / "curves"
        work.mkdir(parents=True, exist_ok=True)
        entities = pc.entities(source, work / "entities.csv")
        id_map = weave.map_file(entities, work / "id_map.csv", key="site_id", mapping=self.study.mapping,
                                offline=self.study.offline)
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self._bundle = pc.smooth(source, self.out, value_type=value_type, time_unit=time_unit, id_map=id_map,
                                 **({"design": design} if design else {}), **options)
        self.study.steps.done("curves", reads, settings, [self.out / "metadata.json"])
        say(f"curves: {self.out}")
        return self

    # ---- results ----------------------------------------------------------------------------------------------------
    def _site_ids(self, name) -> list[str]:
        """The bundle's site_ids of a name: by its canonical id (`series.ptm_id`), else the site_id itself."""
        series = self.bundle.series
        if name in set(series["site_id"]):
            return [name]
        canonical = self.study.resolve(name, "site")
        hit = sorted(set(series.loc[series["ptm_id"].fillna("") == canonical, "site_id"])
                     | set(series.loc[series["site_id"] == canonical, "site_id"]))
        if not hit:
            raise KeyError(f"{name} ({canonical}) has no series in the curves")
        return hit

    def _rows(self, table: pd.DataFrame, site) -> pd.DataFrame:
        return table if site is None else table[table["site_id"].isin(self._site_ids(site))]

    def _draw(self, site, mean: str, sd: str, ylabel: str, points: bool):
        from matplotlib.figure import Figure
        if site is None:
            raise TypeError("plot(site): name a site, e.g. curves.plot(\"STAT5A Y694\")")
        curves = self._rows(self.bundle.curves, site)
        fig = Figure(figsize=(5.5, 3.6), layout="constrained")
        ax = fig.subplots()
        for (sid, cond), c in curves.groupby(["site_id", "condition"]):
            c = c.sort_values("time")
            line = ax.plot(c["time"], c[mean], label=f"{sid} {cond}")[0]
            ax.fill_between(c["time"], c[mean] - c[sd], c[mean] + c[sd], alpha=0.2, color=line.get_color())
            if points:
                obs = self.bundle.observations
                o = obs[(obs["site_id"] == sid) & (obs["condition"] == cond)]
                ax.plot(o["time"], o["value"], "o", ms=3, color=line.get_color())
        ax.set(title=str(site), xlabel="time (min)", ylabel=ylabel)
        ax.legend(fontsize=7)
        return fig

    def _view(self) -> View:
        return self._v("curves", table=lambda site=None: self._rows(self.bundle.curves, site),
                               plot=lambda site=None: self._draw(site, "mean", "sd", "posterior mean ± sd", True))

    @property
    def velocity(self) -> View:
        """`velocity_mean` and `velocity_sd` of the curves (`curves.csv`)."""
        cols = ["site_id", "condition", "time", "velocity_mean", "velocity_sd"]
        return self._v("velocity", table=lambda site=None: self._rows(self.bundle.curves, site)[cols],
                               plot=lambda site=None: self._draw(site, "velocity_mean", "velocity_sd",
                                                                 "velocity (per min) ± sd", False))

    def changing(self, q: float = 0.05) -> View:
        """The series whose `stats.csv` `q_mod_f` is at most `q`, smallest first."""
        def table():
            stats = self.bundle.stats
            if stats is None:
                raise NotForThis("the bundle has no statistics (stats.csv); fit without no_stats=True")
            return stats[stats["q_mod_f"] <= q].sort_values("q_mod_f").reset_index(drop=True)
        return self._v(f"series changing (q_mod_f <= {q:g})", table=table)

    @property
    def series(self) -> View:
        return self._v("series", table=lambda: self.bundle.series)

    @property
    def observations(self) -> View:
        return self._v("observations", table=lambda: self.bundle.observations)

    @property
    def contrasts(self) -> View:
        def table():
            if self.bundle.contrasts is None:
                raise NotForThis("the bundle has no contrasts (contrasts.csv); fit without no_stats=True")
            return self.bundle.contrasts
        return self._v("contrasts", table=table)


# ==== network (ptmweave) =============================================================================================
class Network(Registered, ViewMixin):
    """The study's network in `network/` (ptmweave format v1), built by `ptmweave.build` on the data's ids."""

    part = "network"

    def _source(self, source):
        return self.net if source == "net" else super()._source(source)

    def __init__(self, study: Study):
        self.study = study
        self._net = None

    @property
    def folder(self) -> Path:
        return self.study.root / "network"

    @property
    def net(self):
        """The `ptmweave.Network` of `network/` (`ptmweave.read`)."""
        if self._net is None:
            if not (self.folder / "manifest.json").is_file():
                raise RuntimeError(f"{self.folder}: no network yet; call study.network.build() first")
            self._net = tools.get("ptmweave", "read").read(self.folder)
        return self._net

    def entities(self) -> Path:
        """The input of `ptmweave build`: the data's entities that have a canonical id (ids.csv)."""
        self.study.ids()
        ids = pd.read_csv(self.study.root / "ids.csv", dtype=str, keep_default_na=False)
        ids = ids[ids["status"] == "ok"]
        out = self.study.root / ".pktmodels" / "network" / "entities.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        ids.rename(columns={"accession": "uniprot"})[["uniprot", "gene", "residue", "position", "ptm"]].to_csv(
            out, index=False)
        return out

    def build(self, predicted: bool = False, again: bool = False, **options) -> "Network":
        """`ptmweave.build(entities, sources=...)`, written to `network/`.

        Args:
            predicted: also the Kinase Library's predicted kinases (`sources=["omnipath", "kinase_library"]`; needs
                `ptmweave[kinase]`; CC BY-NC-SA 3.0, ptmweave warns). False: ptmweave's default sources.
            **options: `ptmweave.build`'s (`expand="upstream:1"`, `min_evidence`, `source_options`, ...).
        """
        pw = tools.get("ptmweave", "build", "read")
        entities = self.entities()
        sources = PREDICTED_SOURCES if predicted else options.pop("sources", None)
        settings = {"sources": sources, **options}
        if not again and self.study.steps.unchanged("network", [entities], settings, [self.folder / "manifest.json"]):
            return self
        if self.study.mapping and "mapping" not in options:
            options["mapping"] = self.study.mapping
        net = pw.build(entities, sources=sources, **options)
        if self.folder.exists():
            shutil.rmtree(self.folder)
        net.write(self.folder)
        self._net = None
        self.study.steps.done("network", [entities], settings, [self.folder / "manifest.json"])
        say(f"network: {self.folder} ({len(net.nodes)} nodes, {len(net.edges)} edges)")
        return self

    def _view(self) -> View:
        return self._v("network", table=lambda: self.net.edges, plot=lambda **kw: self.net.plot(**kw),
                               summary=lambda: self.net.summary(print_it=False))

    @property
    def nodes(self) -> View:
        return self._v("network nodes", table=lambda: self.net.nodes)

    def regulators(self, name) -> View:
        """The edges into one site or protein, strongest evidence first (`Network.regulators`)."""
        tools.get("ptmweave", "Network.regulators")
        return self._v(f"regulators of {name}", table=lambda: self.net.regulators(self.study.resolve(name)))

    def around(self, name, depth: int = 1) -> View:
        """The neighbourhood of one entity, a new network (`Network.around`), drawn by ptmweave's `.plot()`."""
        tools.get("ptmweave", "Network.around")
        sub = []

        def net():
            if not sub:
                sub.append(self.net.around(self.study.resolve(name), depth=depth))
            return sub[0]
        view = self._v(f"network around {name} (depth {depth})", table=lambda: net().edges,
                               plot=lambda **kw: net().plot(**kw), summary=lambda: net().summary(print_it=False))
        view.network = net
        return view


# ==== kinases (KinOpt) and TFs (TFOpt) ===============================================================================
class _Tool(Registered, ViewMixin):
    """A step that runs one of the network tools on the study folder (`kinopt.KinOpt`, `tfopt.TFOpt`)."""

    tool, cls, step, results = "", "", "", ""

    def __init__(self, study: Study, condition=None):
        self.study, self.condition = study, condition
        self._obj = None

    def __repr__(self) -> str:
        return f"<{self.step} of {self.study.root.name}: {self.cls}>"

    @property
    def obj(self):
        """The tool's object (`kinopt.KinOpt(study_folder, condition)` or `tfopt.TFOpt(...)`)."""
        if self._obj is None:
            self._obj = getattr(tools.get(self.tool, self.cls), self.cls)(self.study.root, condition=self.condition)
        return self._obj

    def _reads(self) -> list[Path]:
        root = self.study.root
        return [root / "config.toml", root / "data.xlsx", root / "ids.csv", root / "network"]

    def fit(self, again: bool = False, **settings):
        """The tool's fit on the study folder (its `.fit(**settings)`); returns self."""
        self.study.ids()
        settings_rec = {"condition": self.condition, **settings}
        out = [self.study.root / self.results]
        if not again and self.study.steps.unchanged(self.step, self._reads(), settings_rec, out):
            return self
        self.obj.fit(**settings)
        self.study.steps.done(self.step, self._reads(), settings_rec, out)
        return self

    @property
    def results_dir(self) -> Path:
        return Path(self.obj.results_dir)

    @property
    def bundle(self):
        return self.obj.bundle

    def tables(self) -> dict:
        return self.obj.tables()


class Kinases(_Tool):
    """KinOpt on the study folder: kinase activity, contributions, knockouts and fragile targets."""

    tool, cls, step, results, part = "kinopt", "KinOpt", "kinases", KINOPT_DIR, "kinases"

    @property
    def activity(self) -> View:
        return self._v("kinase activity", table=lambda: self.obj.activity(),
                               plot=lambda top=10: self.obj.plot_activity(top=top))

    @property
    def contributions(self) -> View:
        def canonical(site):
            return None if site is None else self.study.resolve(site, "site")
        return self._v("kinase contributions", table=lambda site=None: self.obj.contributions(canonical(site)),
                               plot=lambda site: self.obj.plot_contributions(canonical(site)))

    @property
    def knockouts(self) -> View:
        return self._v("kinase knockouts", table=lambda: self.obj.knockouts(),
                               plot=lambda: self.obj.plot_knockouts())

    @property
    def fragile(self) -> View:
        return self._v("fragile targets", table=lambda: self.obj.fragile())

    def _view(self) -> View:
        return self.activity


class TFs(_Tool):
    """TFOpt on the study folder: regulatory load, contributions, knockouts and the diagram."""

    tool, cls, step, results, part = "tfopt", "TFOpt", "tfs", TFOPT_DIR, "tfs"

    @property
    def load(self) -> View:
        return self._v("TF load", table=lambda: self.obj.load(), plot=lambda top=10: self.obj.plot_load(top=top))

    @property
    def contributions(self) -> View:
        def canonical(target):
            return None if target is None else self.study.resolve(target, "protein")
        return self._v("TF contributions", table=lambda target=None: self.obj.contributions(canonical(target)))

    @property
    def knockouts(self) -> View:
        return self._v("TF knockouts", table=lambda: self.obj.knockouts())

    @property
    def diagram(self) -> View:
        return self._v("TF diagram", plot=lambda **kw: self.obj.plot_diagram(**kw))

    def _view(self) -> View:
        return self.load


# ==== the model (PhosKinTime) ========================================================================================
def _model_reads(root: Path) -> list[Path]:
    """What a PhosKinTime fit of a study folder reads: the folder (results* and hidden files left out) and the newest
    KinOpt and TFOpt results it may take (phoskintime P7)."""
    return [root, *(p for p in (root / KINOPT_DIR, root / TFOPT_DIR) if p.is_dir())]


class Model(Registered, ViewMixin):
    """PhosKinTime on the study folder (`phoskintime.Model`): the fit, its tables and figures, and the lab."""

    part = "model"

    def _source(self, source):
        return self.m if source == "obj" else super()._source(source)

    def __init__(self, study: Study, folder: Path | None = None, label: str = "model"):
        self.study = study
        self.folder = Path(folder) if folder is not None else study.root
        self.label = label
        self._m = None
        self.settings: dict = {}            # what the last fit was given (the rivals reuse it)

    @property
    def m(self):
        """The `phoskintime.Model` of the folder (opened on its newest finished run)."""
        if self._m is None:
            self._m = tools.get("phoskintime", "Model").Model(self.folder)
        return self._m

    @property
    def run_dir(self) -> Path | None:
        return self.m.run_dir

    def explain(self) -> View:
        """The mechanism in words (`api.explain_mechanism`); needs no fit."""
        return self._v("mechanism", text=lambda: self.m.explain())

    def fit(self, likelihood: str | None = None, posterior: str | None = None, priors=None, again: bool = False,
            **settings) -> "Model":
        """`phoskintime.Model.fit` (`study.run`). `likelihood`, `posterior` and `priors` set the config's
        observation_model, `[networkmodel.posterior] method` and priors file for this run; without them the study's
        config.toml decides. `priors` is a path, or a file name: the study folder's file of that name, else the file
        PhosKinTime ships ("priors_likelihood.toml"); a name that is both is refused (GAPS P-23). Any other keyword
        is a runner option of the same name, checked by `pkt.runner_args` (`fit_evaluations_per_parameter=500` is
        `--fit-evaluations-per-parameter 500`, `sensitivity=True` the switch `--sensitivity`). Returns self."""
        if self.folder == self.study.root:
            self.study.ids()
        self.settings = {"likelihood": likelihood, "posterior": posterior, "priors": priors, **settings}
        priors = self._priors(priors)
        extra = pkt.runner_args(settings)
        chosen = {"likelihood": likelihood, "posterior": posterior, "priors": priors, **settings}
        rec = {k: (str(v) if k == "priors" and v is not None else v) for k, v in chosen.items()}
        steps = S.Steps(self.folder, say=say)
        reads = _model_reads(self.folder)
        if not again and self.run_dir is not None and steps.unchanged("model", reads, rec, [self.run_dir], self.label):
            return self
        given = {"likelihood": likelihood, "posterior": posterior, "priors": priors}
        self.m.fit(**{k: v for k, v in given.items() if v is not None}, **({"extra_args": extra} if extra else {}))
        steps.done("model", reads, rec, [self.run_dir])
        say(f"{self.label}: {self.run_dir}")
        return self

    def _fingerprint_files(self) -> list[Path]:
        return [self.folder / ".pktmodels" / "steps.json", self.study.root / "data.xlsx"]

    def _priors(self, priors):
        """A priors file name as one path: the study folder's, else PhosKinTime's own; both: refused (P-23)."""
        if priors is None or Path(priors).is_absolute() or len(Path(priors).parts) > 1:
            return priors
        own = self.folder / priors
        try:
            shipped = pkt.shipped_file(str(priors))
        except FileNotFoundError:
            shipped = None
        if own.is_file() and shipped is not None:
            raise ValueError(f"priors {priors!r} is both the study's ({own}) and PhosKinTime's own ({shipped}); "
                             "give the path you mean")
        if own.is_file():
            return own
        if shipped is not None:
            return Path(shipped)
        raise FileNotFoundError(f"priors {priors!r}: not in {self.folder} and not a file PhosKinTime ships")

    # ---- tables and figures ----------------------------------------------------------------------------------------
    def _engine(self, name):
        """(protein, psite) of a name, PhosKinTime's ids; psite "" for a protein."""
        return self.study.names.to_engine(self.study.resolve(name))

    def _fit_figure(self, layer=None, site=None):
        if site is None:
            return self.m.plot_fit(layer=layer)
        protein, psite = self._engine(site)
        return self.m.plot_fit(layer=layer if layer is not None or not psite else None, site=psite or protein)

    def _view(self) -> View:
        return self._v("model fit", table=lambda: self.m.trajectories(), plot=self._fit_figure)

    @property
    def trajectories(self) -> View:
        return self._view()

    @property
    def equations(self) -> View:
        """The ODEs as Markdown, as the standards export writes equations.md."""
        return self._v("equations", text=lambda: self.m.equations())

    @property
    def parameters(self) -> View:
        """The fitted parameters with their provenance."""
        return self._v("parameters", table=lambda: self.m.parameters())

    def _observable(self, site):
        if site is None:
            return None
        protein, psite = self._engine(site)
        return pkt.sbml_id(f"X_{protein}_{psite}") if psite else protein

    @property
    def sensitivity(self) -> View:
        """Morris indices: run-wide, or of one site's observable (`X_<protein>_<psite>`)."""
        return self._v("sensitivity", table=lambda site=None: self.m.sensitivity(self._observable(site)),
                               plot=lambda site=None, top=15: self.m.plot_sensitivity(self._observable(site), top=top))

    @property
    def steady_state(self) -> View:
        return self._v("steady state", table=lambda: self.m.steady_state())

    def tables(self) -> dict:
        return self.m.tables()

    @property
    def lab(self) -> "Lab":
        """In-silico experiments on the fitted model (`phoskintime.Model.lab`)."""
        return Lab(self)

    def export(self, folder) -> dict:
        return self.m.export(self.study.run.path(folder))

    def bundle(self, out=None, **options) -> Path:
        """The run bundle (`make_bundle`), by default in the run folder under make_bundle's own name."""
        if out is None:
            out = self.study.run.folder / pkt.bundle_name(self.run_dir, zip=bool(options.get("zip")))
        else:
            out = self.study.run.path(out)
        return self.m.make_bundle(out, **options)

    def explore(self, **options):
        return self.m.explore(**options)


class Lab(Registered):
    """`phoskintime.Model.lab` with the study's names. Each experiment is a View of the `sim.Result` (its
    `trajectories` table, with the unperturbed time course); `.plot(site)` draws one site or protein."""

    part = "lab"

    def __init__(self, model: Model):
        self.model = model
        self.study = model.study

    def _source(self, source):
        return self.model.m.lab if source == "obj" else super()._source(source)

    def _target(self, name) -> str:
        return self.model._engine(name)[0]

    def _site(self, name) -> str:
        protein, psite = self.model._engine(name)
        return f"{protein}_{psite}" if psite else protein

    def _wrap(self, label: str, got):
        """A registry call's answer: a sim.Result (it has trajectories) as an experiment View, else as it is."""
        return self._result(label, got) if hasattr(got, "trajectories") else got

    def _result(self, label: str, result) -> View:
        view = self.study.view(label, table=lambda: result.trajectories,
                               plot=lambda site=None: self._figure(label, result, site))
        view.result = result
        return view

    def _figure(self, label, result, site):
        from matplotlib.figure import Figure
        df = result.trajectories
        if site is not None:
            protein, psite = self.model._engine(site)
            want = [pkt.sbml_id(f"Xsite_{protein}_{psite}"), pkt.sbml_id(f"X_{protein}_{psite}")] if psite \
                else [pkt.sbml_id(f"Ptotal_{protein}")]
            have = [v for v in want if v in set(df["variable"])]
            if not have:
                raise KeyError(f"{site}: the result has no variable {' or '.join(want)}")
            df = df[df["variable"] == have[0]]
        fig = Figure(figsize=(5.5, 3.6), layout="constrained")
        ax = fig.subplots()
        bands = getattr(result, "bands", pd.DataFrame())
        for (scenario, var), s in df.groupby(["scenario", "variable"]):
            s = s.sort_values("time")
            line = ax.plot(s["time"], s["fold_change"], label=f"{scenario}" + ("" if site else f" {var}"))[0]
            b = bands[(bands["scenario"] == scenario) & (bands["variable"] == var)] if len(bands) else bands
            q = sorted(c for c in b.columns if str(c).startswith("q")) if len(b) else []
            if len(q) >= 2:
                b = b.sort_values("time")
                ax.fill_between(b["time"], b[q[0]], b[q[-1]], alpha=0.2, color=line.get_color())
        ax.set(title=f"{label}" + (f": {site}" if site else ""), xlabel="time (min)", ylabel="fold change")
        ax.legend(fontsize=7)
        return fig

    def knockout(self, target) -> View:
        return self._result(f"knockout {target}", self.model.m.lab.knockout(self._target(target)))

    def inhibit(self, target, fraction: float) -> View:
        return self._result(f"inhibit {target} {fraction:g}", self.model.m.lab.inhibit(self._target(target), fraction))

    def knockdown(self, target, fraction: float) -> View:
        return self._result(f"knockdown {target} {fraction:g}",
                            self.model.m.lab.knockdown(self._target(target), fraction))

    def dose_response(self, target) -> View:
        return self._result(f"dose response {target}", self.model.m.lab.dose_response(self._target(target)))

    def pulse(self, target, off: float, tau: float) -> View:
        """The stimulus of `target` withdrawn at `off` minutes, relaxing with `tau` minutes; both required."""
        return self._result(f"pulse {target} off {off:g} tau {tau:g}",
                            self.model.m.lab.pulse(self._target(target), off=off, tau=tau))

    def cut(self, kinase, site) -> View:
        """The edge kinase -> site removed (`Perturbation("remove_edge")`)."""
        return self._result(f"cut {kinase} -> {site}", self.model.m.lab.cut(self._target(kinase), self._site(site)))

    def next_experiment(self, **options) -> View:
        """The experiment designs scored at the fitted parameters (`api.analyze("design")`)."""
        table = self.model.m.lab.next_experiment(**options)
        return self.study.view("next experiment", table=lambda: table)


# ==== rivals =========================================================================================================
def rival_mechanism(study_mechanism: Path, family_file: Path) -> str:
    """The family's mechanism with the study's own `[[observables]]` (only the reactions change)."""
    import tomlkit
    own = tomlkit.parse(study_mechanism.read_text(encoding="utf-8"))
    doc = tomlkit.parse(Path(family_file).read_text(encoding="utf-8"))
    if "observables" in doc:
        del doc["observables"]
    if "observables" not in own:
        raise ValueError(f"{study_mechanism}: no [[observables]]")
    doc["observables"] = own["observables"]
    return tomlkit.dumps(doc)


class Rivals:
    """One study folder per model family, next to the study (`<study>-rivals/<family>`), each with the study's data,
    network, ids, settings and KinOpt/TFOpt results, and the family's reactions."""

    def __init__(self, study: Study, families):
        presets = pkt.api().presets()
        unknown = [f for f in families if f not in presets]
        if unknown or not families:
            raise KeyError(f"model families {unknown or '(none given)'}: api.presets() has {list(presets)}")
        self.study = study
        self.folder = study.root.parent / f"{study.root.name}-rivals"
        self.models = {}
        for family in families:
            folder = self.folder / family
            self._copy(folder)
            (folder / "mechanism.toml").write_text(rival_mechanism(self._mechanism(), presets[family]), encoding="utf-8")
            self.models[family] = Model(study, folder, label=f"rival {family}")
        say(f"rivals: {', '.join(families)} in {self.folder}")

    def _mechanism(self) -> Path:
        import tomllib
        st = tomllib.loads((self.study.root / "config.toml").read_text(encoding="utf-8"))["study"]
        return self.study.root / st.get("mechanism", "mechanism.toml")

    def _copy(self, folder: Path) -> None:
        """The study folder's files, except its own results, hidden files and the mechanism (written after)."""
        root = self.study.root
        for p in sorted(root.rglob("*")):
            rel = p.relative_to(root)
            if not p.is_file() or rel.parts[0] in ("results", CURVES_DIR, UDE_DIR) \
                    or any(x.startswith(".") for x in rel.parts):
                continue
            dest = folder / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.is_file() or S.files_sha256([p])[p.as_posix()] != S.files_sha256([dest])[dest.as_posix()]:
                shutil.copy2(p, dest)

    def fit(self, again: bool = False, **settings) -> "Rivals":
        """Each family's `phoskintime.Model.fit` with the same settings: those given, else the ones the study's own
        model was fitted with (likelihood, priors, runner options), so that only the reactions differ. Returns self."""
        if not settings:
            settings = {k: v for k, v in getattr(self.study.model, "settings", {}).items() if v is not None}
        for model in self.models.values():
            model.fit(again=again, **settings)
        return self

    def _runs(self) -> dict:
        runs = {f: m.m for f, m in self.models.items()}
        if self.study.model.run_dir is not None:
            runs = {"study": self.study.model.m, **runs}
        return runs

    def table(self, top: int | None = None) -> pd.DataFrame:
        """AIC, AICc and BIC of the rivals, and of the study's own model when it is fitted (`phoskintime.compare`)."""
        df = tools.get("phoskintime", "compare").compare(list(self._runs().values()))
        self.study.shown.append(("table", "rivals", df))
        return df if top is None else df.head(top)

    def overview(self) -> View:
        """One row per model, the study's and the rivals' (`phoskintime.overview`: analysis summary_table)."""
        models = {label: m for label, m in self._runs().items()}
        table = tools.get("phoskintime", "overview").overview(models)
        return self.study.view("rivals overview", table=lambda: table)

    def help(self, print_it: bool = True) -> str:
        from pktmodels import registry
        text = registry.lines("rivals")
        if print_it:
            print(text)
        return text

    def plot(self, site):
        """Each rival's fit of one site (or protein), from its trajectories, with the data."""
        from matplotlib.figure import Figure
        protein, psite = self.study.names.to_engine(self.study.resolve(site))
        fig = Figure(figsize=(5.5, 3.6), layout="constrained")
        ax = fig.subplots()
        shown = False
        for family, m in self._runs().items():
            t = m.trajectories()
            t = t[(t["protein"].astype(str) == protein) & (t["psite"].fillna("").astype(str) == psite)]
            if t.empty:
                continue
            for _, s in t.groupby([c for c in ("layer", "condition") if c in t.columns] or (lambda _: 0)):
                s = s.sort_values("time")
                ax.plot(s["time"], s["value_pred"], label=family)
                if not shown:
                    ax.plot(s["time"], s["value_obs"], "ko", ms=3, label="data")
            shown = True
        if not shown:
            raise KeyError(f"{site}: no rival's trajectories have {protein} {psite}".rstrip())
        ax.set(title=f"rivals: {site}", xlabel="time (min)", ylabel="value")
        ax.legend(fontsize=7)
        self.study.shown.append(("figure", f"rivals {site}", fig))
        return fig


# ==== gaps (phoskintime-ude) =========================================================================================
class Gaps(Registered, ViewMixin):
    """What the mechanism misses: phoskintime-ude's correction trained on the fitted run (`UDE.from_run(...).fit()`)."""

    part = "gaps"

    def __init__(self, study: Study):
        self.study = study
        self.result = None
        self.ude = None

    def _source(self, source):
        if source in ("result", "result_attr"):
            return self._result()
        if source == "ude":
            return self._ude()
        return super()._source(source)

    def _petab(self, run) -> Path:
        return self.folder / Path(run).name / "petab"

    def _ude(self):
        """The UDE of the run (kept from the fit, else `UDE.from_petab` on its export)."""
        if self.ude is None:
            run = self.study.model.run_dir
            if run is None or not (self._petab(run) / "problem.yaml").is_file():
                raise RuntimeError("no correction yet; call study.gaps.fit() first")
            self.ude = tools.get("phoskintime_ude", "UDE.from_petab").UDE.from_petab(self._petab(run))
        return self.ude

    def _ids_for(self, entry, name, table=None):
        """PEtab observableIds of the table that carry a site's or protein's PhosKinTime id (X_<accession>_<psite>)."""
        protein, psite = self.study.names.to_engine(self.study.resolve(name))
        key = pkt.sbml_id(f"{protein}_{psite}" if psite else protein)
        column = table["observableId"] if table is not None else self._result().predictions["observableId"]
        ids = sorted({str(o) for o in column if key in str(o)})
        if not ids:
            raise KeyError(f"{name}: no observableId of the correction carries {key}")
        return ids

    @property
    def folder(self) -> Path:
        return self.study.root / UDE_DIR

    def fit(self, again: bool = False, reactions="*", **options) -> "Gaps":
        """`UDE.from_run(run_dir, <study>/results_ude/<run>/petab, project_dir=<study>).fit(reactions, **options)`
        (`UDE.from_petab` on that export when it exists: from_run does not write over one); the result is saved
        (`Result.save`) in `results_ude/result`. Returns self."""
        run = self.study.model.run_dir
        if run is None:
            raise RuntimeError("the model has no fitted run; call study.model.fit() first")
        ude = tools.get("phoskintime_ude", "UDE.from_run")
        settings = {"run": str(run), "reactions": reactions, **options}
        out = self.folder / "result"
        if not again and self.study.steps.unchanged("gaps", [run], settings, [out / "reactions.tsv"]):
            return self
        petab = self._petab(run)
        model = ude.UDE.from_petab(petab) if (petab / "problem.yaml").is_file() else \
            ude.UDE.from_run(run, petab, project_dir=self.study.root)
        self.ude = model
        self.result = model.fit(reactions, **options)
        self.result.save(out)
        self.study.steps.done("gaps", [run], settings, [out / "reactions.tsv"])
        say(f"gaps: {out}")
        return self

    def _result(self):
        if self.result is None:
            out = self.folder / "result"
            if not (out / "reactions.tsv").is_file():
                raise RuntimeError("no correction yet; call study.gaps.fit() first")
            self.result = tools.get("phoskintime_ude", "Result.open").Result.open(out)    # nothing is retrained
        return self.result

    def _view(self) -> View:
        return self._v("model gaps", table=lambda: self._result().reactions,
                               plot=lambda top=10: self._result().figure(top=top),
                               summary=lambda: "gaps: " + ", ".join(f"{k}={v}" for k, v in self._result().summary.items()))

