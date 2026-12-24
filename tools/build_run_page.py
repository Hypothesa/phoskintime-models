#!/usr/bin/env python3
"""Write docs/run/ ("A full run"): examples/my_study.py run statement by statement on the released tools, with what
each line printed, returned and wrote; every figure and table the tools wrote; the report; the app.

    python tools/build_run_page.py [WORK]       # about 15 minutes: real fits of the invented data

Run it again at each release: tests/test_run_page.py fails when the installed versions are not the page's. The set-up
is run_my_study.py --real's (a stand-in only for ptmweave's build, which downloads its sources). The app's
screenshots need a headless Chromium (Playwright's headless shell, or Chromium or Chrome on the PATH); without
one the page says that none were taken.
Design: docs/superpowers/specs/2026-12-24-full-run-page-design.md.
"""
import ast
import contextlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs" / "run"
FILES = DOCS / "files"
TOOLS = ("phoskintime", "ptmweave", "ptmcurve", "phoskintime-ude", "kinopt", "tfopt", "phoskintime-models")
BUDGET = 25 * 2 ** 20                   # bytes, the whole of docs/run/
TABLE_ROWS, TABLE_COLS = 10, 10         # what a table shows on the page
CSV_MAX = 200_000                       # bytes: a table's CSV is copied when it is at most this
SVG_MAX = 300_000
FIG_DPI, FIG_PX = 110, 1000             # the script's figures; the tools' own figures at most FIG_PX wide
PRINTED_LINES = 60
STUDY = Path("studies") / "il2"
RESULTS = {"results": "PhosKinTime", "results_ptmcurve": "ptmcurve", "results_kinopt": "KinOpt",
           "results_tfopt": "TFOpt", "results_ude": "phoskintime-ude"}
NOT_THE_RUN = ("raw/", "my_study.py", "gallery.py")       # the inputs prepare() copies in
LEAK = re.compile(r"(?<![\w.~<>-])/(?:home|tmp|Users)/[^\s'\"<>)\]]*")


# ---- the parts (tests/test_run_page.py) --------------------------------------------------------------------------
def statements(source: str) -> list[tuple[str, str, ast.stmt]]:
    """(cell, code, node) of each top-level statement; a cell is the text after `# %%`, "setup" before the first.
    The module's docstring is left out; a statement's code is its whole lines, comments included."""
    lines = source.splitlines()
    marks = [(n, line[4:].strip()) for n, line in enumerate(lines, 1) if line.startswith("# %%")]
    out = []
    for i, node in enumerate(ast.parse(source).body):
        if i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, str):
            continue
        cell = next((title for n, title in reversed(marks) if n < node.lineno), "setup")
        out.append((cell, "\n".join(lines[node.lineno - 1:node.end_lineno]).rstrip(), node))
    return out


def clean(text: str, work: Path) -> str:
    """The work folder as `.`, the environment as `<env>`, this repository as `<repo>`, the home folder as `~`, a
    temporary folder as `<tmp>`."""
    for path, word in ((Path(work).resolve(), "."), (Path(work), "."), (Path(sys.prefix), "<env>"), (ROOT, "<repo>"),
                       (Path.home(), "~")):
        text = text.replace(str(path), word)
    for tmp in {tempfile.gettempdir(), "/tmp"}:          # the tools' own temporary files, gone after the run
        text = re.sub(rf"(?<![\w.~<>-]){re.escape(tmp)}/", "<tmp>/", text)
    return text


def shown_text(res: dict | None, printed: str) -> str | None:
    """The text a line returned, unless it is not a text or the line printed it already."""
    if not res or res["kind"] not in ("text", "path") or not res["text"].strip():
        return None
    return None if res["text"].strip() in printed else res["text"]


def leaks(text: str) -> list[str]:
    """Absolute home or temporary paths left in a text."""
    return LEAK.findall(text)


def _cell(value) -> str:
    if isinstance(value, float):
        value = f"{value:.4g}"
    return str(value).replace("|", "\\|").replace("\n", " ")


def table_md(df, rows: int = TABLE_ROWS, cols: int = TABLE_COLS) -> str:
    """A Markdown table of the first rows and columns, and a line that says how many there are."""
    import pandas as pd
    if not isinstance(df.index, pd.RangeIndex):
        df = df.reset_index()
    shown = df.iloc[:rows, :cols]
    out = ["| " + " | ".join(_cell(c) for c in shown.columns) + " |",
           "|" + "---|" * shown.shape[1]]
    out += ["| " + " | ".join(_cell(v) for v in row) + " |" for row in shown.itertuples(index=False)]
    note = [f"first {rows} of {len(df)} rows"] if len(df) > rows else []
    note += [f"first {cols} of {df.shape[1]} columns"] if df.shape[1] > cols else []
    return "\n".join(out) + (f"\n\n*{'; '.join(note)}*" if note else "")


def human(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    return f"{n / 1024:.1f} KB" if n < 2 ** 20 else f"{n / 2 ** 20:.1f} MB"


# ---- running the script --------------------------------------------------------------------------------------------
class _Tee(io.TextIOBase):
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)
        return len(s)

    def flush(self):
        for st in self.streams:
            st.flush()


def snapshot(work: Path) -> dict[str, tuple[int, int]]:
    out = {}
    for d, _, names in os.walk(work):
        for name in names:
            p = Path(d) / name
            rel = str(p.relative_to(work))
            if not rel.startswith(NOT_THE_RUN) and p.is_file():
                st = p.stat()
                out[rel] = (st.st_size, st.st_mtime_ns)
    return out


def _png(src_or_fig, dst: Path, width: int = FIG_PX) -> None:
    """A web-sized PNG (at most `width` px wide, 256 colours) of a Figure or an image file."""
    from PIL import Image
    dst.parent.mkdir(parents=True, exist_ok=True)
    if hasattr(src_or_fig, "savefig"):
        buf = io.BytesIO()
        src_or_fig.savefig(buf, dpi=FIG_DPI, bbox_inches="tight", facecolor="white")
        buf.seek(0)
        src_or_fig = buf
    with Image.open(src_or_fig) as img:
        img = img.convert("RGBA")
        img = Image.alpha_composite(Image.new("RGBA", img.size, "white"), img).convert("RGB")   # transparent: white
        if img.width > width:
            img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
        img.quantize(256).save(dst, optimize=True)


def _rel(p: Path) -> str:
    return str(p.relative_to(DOCS))


def result(value, n: int, work: Path) -> dict | None:
    """What a line returned, as the page shows it: a figure, a table, a text, a path or the name of an object."""
    import pandas as pd
    from matplotlib.figure import Figure
    from pktmodels.view import View
    if value is None:
        return None
    if isinstance(value, Figure):
        _png(value, FILES / "lines" / f"{n:02d}.png")
        return {"kind": "figure", "file": f"files/lines/{n:02d}.png"}
    if isinstance(value, pd.DataFrame):
        out = {"kind": "table", "shape": list(value.shape), "markdown": clean(table_md(value), work), "file": None}
        text = clean(value.to_csv(index=not isinstance(value.index, pd.RangeIndex)), work)
        if len(text.encode()) <= CSV_MAX:
            (FILES / "lines").mkdir(parents=True, exist_ok=True)
            (FILES / "lines" / f"{n:02d}.csv").write_text(text, encoding="utf-8")
            out["file"] = f"files/lines/{n:02d}.csv"
        return out
    if isinstance(value, View) or isinstance(value, str):
        return {"kind": "text", "text": clean(str(value), work)}
    if isinstance(value, Path):
        return {"kind": "path", "text": clean(str(value), work)}
    return {"kind": "object", "text": type(value).__name__}


def _execute(node: ast.stmt, ns: dict):
    if isinstance(node, ast.Expr):
        return eval(compile(ast.Expression(node.value), "my_study.py", "eval"), ns)
    exec(compile(ast.Module([node], []), "my_study.py", "exec"), ns)
    return None


def browser() -> list[str] | None:
    """A headless browser that writes a screenshot: Playwright's Chromium headless shell, else Chromium or Chrome on
    the PATH. Its sandbox is off (`--no-sandbox`): it opens only the app this script started on 127.0.0.1."""
    import glob
    found = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))
    exe = found[-1] if found else next(filter(None, map(shutil.which, ("chromium", "chromium-browser", "google-chrome"))),
                                       None)
    if exe is None:
        return None
    return [exe, *([] if exe.endswith("chrome-headless-shell") else ["--headless"]), "--no-sandbox",
            "--hide-scrollbars", "--window-size=1400,1000", "--virtual-time-budget=20000"]


def screenshots(run_dir: Path, out: Path) -> dict:
    """The app (`phoskintime app <run>`) in a headless browser: {"files": [...], "note": what happened}."""
    command = browser()
    if command is None:
        return {"files": [], "note": "no screenshots: no headless Chromium where the page was built"}
    out.mkdir(parents=True, exist_ok=True)
    ws = tempfile.mkdtemp(prefix="app-ws-")
    app = subprocess.Popen([sys.executable, "-m", "phoskintime.networkmodel.app", str(run_dir), "--no-browser",
                            "--port", "0", "--workspace", ws], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, start_new_session=True)
    try:
        url = None
        for line in app.stdout:
            m = re.search(r"(http://127\.0\.0\.1:\d+/\?token=\S+)", line)
            if m:
                url = m.group(1)
                break
        if not url:
            return {"files": [], "note": "no screenshots: the app printed no address"}
        shot = out / "app.png"
        with contextlib.suppress(subprocess.TimeoutExpired):
            subprocess.run([*command, f"--screenshot={shot}", url], capture_output=True, timeout=180)
        if not shot.is_file():
            return {"files": [], "note": "no screenshots: the headless browser wrote none"}
        _png(shot, shot, width=1400)
        return {"files": [_rel(shot)], "note": "its first page, with the experiment dialog open, on the fitted run"}
    finally:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(app.pid, signal.SIGTERM)
        shutil.rmtree(ws, ignore_errors=True)


def run(work: Path) -> dict:
    """my_study.py statement by statement in `work`, on the released tools."""
    sys.path.insert(0, str(ROOT / "tools"))
    import run_my_study
    run_my_study.prepare(work, real=True)
    import pktmodels.facade as facade
    app = {"files": [], "note": "no screenshots: study.explore() was not reached"}

    def explore(self, **options):           # it would serve until Ctrl+C: screenshots of the app instead
        app.update(screenshots(Path(self.model.run_dir), FILES / "app"))
        print(f"explore: {app['note']}")
    facade.Study.explore = explore
    ns = {"__name__": "__main__", "__file__": str(work / "my_study.py")}
    lines, before, start = [], snapshot(work), time.time()
    for n, (cell, code, node) in enumerate(statements((work / "my_study.py").read_text()), 1):
        print(f"[build_run_page] {n:02d} {code.splitlines()[0]}", file=sys.__stderr__, flush=True)
        printed, t0 = io.StringIO(), time.time()
        with contextlib.redirect_stdout(_Tee(sys.__stdout__, printed)):
            value = _execute(node, ns)
        after = snapshot(work)
        wrote = sorted(k for k, v in after.items() if before.get(k) != v)
        before = after
        lines.append({"cell": cell, "code": code, "printed": clean(printed.getvalue(), work),
                      "seconds": round(time.time() - t0, 1), "result": result(value, n, work),
                      "wrote": [[k, after[k][0]] for k in wrote]})
    return {"lines": lines, "app": app, "minutes": round((time.time() - start) / 60, 1)}


# ---- what the tools wrote ------------------------------------------------------------------------------------------
def _copy_text(src: Path, dst: Path, work: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(clean(src.read_text(encoding="utf-8", errors="replace"), work), encoding="utf-8")


def tool_files(work: Path) -> list[dict]:
    """Each tool's results folder: every figure (web-sized), every table (shape; the CSV when small), the rest listed."""
    import pandas as pd
    out = []
    for folder, tool in RESULTS.items():
        base = work / STUDY / folder
        if not base.is_dir():
            continue
        entry = {"folder": str(STUDY / folder), "tool": tool, "figures": [], "tables": [], "other": []}
        for f in sorted(p for p in base.rglob("*") if p.is_file()):
            rel, size = str(f.relative_to(base)), f.stat().st_size
            flat = rel.replace("/", "__")
            dst = FILES / "tools" / folder / flat
            if f.suffix.lower() in (".png", ".jpg", ".jpeg"):
                _png(f, dst.with_suffix(".png"))
                entry["figures"].append({"name": rel, "file": _rel(dst.with_suffix(".png"))})
            elif f.suffix.lower() == ".svg" and size <= SVG_MAX:
                _copy_text(f, dst, work)
                entry["figures"].append({"name": rel, "file": _rel(dst)})
            elif f.suffix.lower() in (".csv", ".tsv"):
                try:
                    shape = list(pd.read_csv(f, sep="\t" if f.suffix.lower() == ".tsv" else ",").shape)
                except Exception:                # noqa: BLE001 - a table the page cannot read is listed as a file
                    shape = None
                copied = None
                if size <= CSV_MAX:
                    _copy_text(f, dst, work)
                    copied = _rel(dst)
                entry["tables"].append({"name": rel, "size": size, "shape": shape, "file": copied})
            else:
                entry["other"].append({"name": rel, "size": size})
        out.append(entry)
    return out


def tree(work: Path) -> list[list]:
    return sorted([k, v[0]] for k, v in snapshot(work).items())


def report(work: Path) -> dict:
    saved = work / ".run" / "pktmodels" / "latest"
    out = {}
    if (saved / "il2.html").is_file():
        _copy_text(saved / "il2.html", FILES / "report" / "il2.html", work)
        out["report"] = "files/report/il2.html"
    if (saved / "il2_equations.md").is_file():
        out["equations"] = clean((saved / "il2_equations.md").read_text(encoding="utf-8"), work)
    return out


# ---- the page ------------------------------------------------------------------------------------------------------
def _indent(text: str, by: int = 4) -> str:
    return "\n".join((" " * by + line) if line else "" for line in text.splitlines())


def _printed(text: str) -> str:
    lines = text.rstrip().splitlines()
    more = len(lines) - PRINTED_LINES
    lines = lines[:PRINTED_LINES] + ([f"... ({more} more lines)"] if more > 0 else [])
    return "```text\n" + "\n".join(lines) + "\n```"


def _wrote(files: list) -> str:
    total = sum(s for _, s in files)
    body = "\n".join(f"- `{name}` ({human(size)})" for name, size in files)
    return f'??? note "Wrote {len(files)} file{"s" if len(files) != 1 else ""} ({human(total)})"\n\n{_indent(body)}'


def page(rec: dict) -> str:
    v = rec["versions"]
    out = [
        "# A full run",
        "",
        '!!! warning "Invented data"',
        "    Every number on this page comes from the invented files in `examples/raw/`. The fits are real fits of "
        "invented data: they show what the kit does with the current releases, and they validate nothing. "
        "ptmweave's network build is a stand-in, because a real build downloads its sources. Its id mapping and "
        "`Network` are the released ones.",
        "",
        f"This is `examples/my_study.py`, run line by line on {rec['date']} by `python tools/build_run_page.py` "
        f"({rec['minutes']} minutes). Each line shows what it printed, what it returned and the files it wrote. Below "
        "the script: the report, the app, every figure and table each tool wrote, and every file.",
        "",
        "| package | version |",
        "|---|---|",
        *[f"| {t} | {v[t]} |" for t in TOOLS],
        "",
    ]
    cell = None
    for line in rec["lines"]:
        if line["cell"] != cell:
            cell = line["cell"]
            out += [f"## {cell[0].upper() + cell[1:]}", ""]
        out += ["```python", line["code"], "```", ""]
        if line["printed"].strip():
            out += [_printed(line["printed"]), ""]
        r = line["result"]
        if r and r["kind"] == "figure":
            out += [f"![{line['code'].splitlines()[0]}]({r['file']}){{ loading=lazy }}", ""]
        elif r and r["kind"] == "table":
            out += [r["markdown"], ""]
            if r["file"]:
                out += [f"[The whole table ({r['shape'][0]} × {r['shape'][1]}, CSV)]({r['file']})", ""]
        elif shown_text(r, line["printed"]):
            out += [_printed(r["text"]), ""]
        if line["wrote"]:
            out += [_wrote(line["wrote"]), ""]
    out += ["## The report", ""]
    if rec["report"].get("report"):
        out += ["`study.report(\"il2.html\")` writes one self-contained page; here it is as written "
                f"([open it alone]({rec['report']['report']})).", "",
                f'<iframe src="{rec["report"]["report"]}" title="the report" loading="lazy" '
                'style="width:100%; height:900px; border:1px solid #ccc"></iframe>', ""]
    if rec["report"].get("equations"):
        out += ['??? note "The equations (`study.model.equations.save(\\"il2_equations.md\\")`)"', "",
                _indent(rec["report"]["equations"]), ""]
    out += ["## The app", "", f"`study.explore()` opens PhosKinTime's app on the fitted run ({rec['app']['note']}).", ""]
    out += [f"![the app]({f}){{ loading=lazy }}" for f in rec["app"]["files"]] + [""]
    out += ["## What each tool wrote", ""]
    for entry in rec["tools"]:
        n_files = len(entry["figures"]) + len(entry["tables"]) + len(entry["other"])
        out += [f"### {entry['tool']}", "", f"`{entry['folder']}/`: {n_files} files.", ""]
        if entry["figures"]:
            figs = " ".join(f'![{f["name"]}]({f["file"]} "{f["name"]}"){{ width="320" loading=lazy }}'
                            for f in entry["figures"])
            out += [f'???+ example "{len(entry["figures"])} figures"', "", _indent(figs), ""]
        if entry["tables"]:
            rows = ["| table | rows × columns | size |", "|---|---|---|"]
            for t in entry["tables"]:
                name = f"[{t['name']}]({t['file']})" if t["file"] else f"`{t['name']}`"
                shape = f"{t['shape'][0]} × {t['shape'][1]}" if t["shape"] else ""
                rows.append(f"| {name} | {shape} | {human(t['size'])} |")
            out += [f'??? note "{len(entry["tables"])} tables"', "", _indent("\n".join(rows)), ""]
        if entry["other"]:
            body = "\n".join(f"- `{o['name']}` ({human(o['size'])})" for o in entry["other"])
            out += [f'??? note "{len(entry["other"])} other files"', "", _indent(body), ""]
    groups: dict[str, list] = {}
    for name, size in rec["tree"]:
        groups.setdefault("/".join(name.split("/")[:3]) if name.count("/") >= 2 else name, []).append(size)
    total = sum(s for _, s in rec["tree"])
    out += ["## Every file", "", f"The run wrote {len(rec['tree'])} files ({human(total)}) under its folder:", "",
            "| folder | files | size |", "|---|---|---|",
            *[f"| `{g}` | {len(s)} | {human(sum(s))} |" for g, s in sorted(groups.items())], "",
            '??? note "All of them"', "",
            _indent("\n".join(f"- `{name}` ({human(size)})" for name, size in rec["tree"])), ""]
    return "\n".join(out)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    work = Path(argv[0]).resolve() if argv else Path(tempfile.mkdtemp(prefix="run-page-"))
    from importlib.metadata import version
    shutil.rmtree(DOCS, ignore_errors=True)
    FILES.mkdir(parents=True)
    rec = {"date": date.today().isoformat(), "versions": {t: version(t) for t in TOOLS}, **run(work)}
    rec.update(report=report(work), tools=tool_files(work), tree=tree(work))
    rec["files"] = sorted(_rel(p) for p in FILES.rglob("*") if p.is_file())
    (DOCS / "index.md").write_text(page(rec), encoding="utf-8")
    (DOCS / "run.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    bad = [f"{p.relative_to(ROOT)}: {leaks(p.read_text(encoding='utf-8', errors='replace'))[:3]}"
           for p in DOCS.rglob("*") if p.suffix in (".md", ".json", ".html", ".csv", ".svg")
           and leaks(p.read_text(encoding="utf-8", errors="replace"))]
    size = sum(p.stat().st_size for p in DOCS.rglob("*") if p.is_file())
    print(f"build_run_page: docs/run/ {human(size)} (budget {human(BUDGET)}), {len(rec['files'])} files; {rec['app']['note']}")
    if bad:
        print("build_run_page: local paths left:\n- " + "\n- ".join(bad), file=sys.stderr)
    if size > BUDGET:
        print("build_run_page: over the size budget", file=sys.stderr)
    return 1 if bad or size > BUDGET else 0


if __name__ == "__main__":
    sys.exit(main())
