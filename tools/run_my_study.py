#!/usr/bin/env python3
"""CI: run examples/my_study.py top to bottom, as written, in a new folder with the invented raw files.

By default every tool is a stand-in of tests/standins.py (same shapes, nothing computed is a fit): quick, for every
push. phoskintime's study folders, id mapping (`ptmweave map`, offline with the invented mapping table) and model
families are always the released ones.

    python tools/run_my_study.py [FOLDER] [--gallery] [--real]      # default: a temporary folder

--gallery: then examples/gallery.py in the same folder (its slow lines left out, as in CI).
--real: the released tools (phoskintime, KinOpt and TFOpt fit, ptmcurve smooths, phoskintime-ude trains, on the
        invented data); a stand-in only for standins.NOT_RELEASED_HERE: ptmweave's build, which downloads its
        sources. The last line, study.explore(), is not served: it serves until Ctrl+C.
--summary FILE: run the script statement by statement and write, as Markdown, each line with its seconds, what it
        returned and how many files it wrote, the tools' versions and the result folders (CI's job summary). A failed
        line is named there, then raised.
"""
import os, runpy, shutil, sys, tempfile, time, traceback
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))                 # build_run_page, for --summary


def prepare(work: Path, real: bool) -> Path:
    """The example's folder (the raw files, my_study.py, gallery.py), the environment, the stand-ins, and, on the
    released tools, a `study.explore()` that does not serve. Changes into `work`. Also used by build_run_page.py."""
    work.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "examples" / "raw", work / "raw", dirs_exist_ok=True)
    for name in ("my_study.py", "gallery.py"):
        shutil.copy(ROOT / "examples" / name, work / name)
    os.environ.setdefault("MPLBACKEND", "Agg")
    os.environ["PKTMODELS_MAPPING"] = str(work / "raw" / "mapping.csv")
    os.environ["PKTMODELS_RUN_DIR"] = str(work)            # what the script saves: work/.run/pktmodels/<run id>/
    os.environ.setdefault("PKTMODELS_SHOW", "0")           # unattended: nothing shown unless asked for
    sys.path.insert(0, str(ROOT / "tests"))
    import standins
    standins.install(standins.NOT_RELEASED_HERE if real else None)
    if real:
        # study.explore() serves PhosKinTime's app until Ctrl+C (networkmodel.app.server.serve), so it cannot run
        # unattended: here it only checks that the app is there, and says so.
        import pktmodels.facade as facade

        def explore(self, **options):
            from phoskintime.networkmodel.app import server
            assert callable(server.serve)
            print("explore: not served here (it serves until Ctrl+C); phoskintime's app is installed", flush=True)
            return 0
        facade.Study.explore = explore
    os.chdir(work)
    return work


def _code(text: str) -> str:
    first = text.splitlines()[0].strip()
    first = first if len(first) <= 90 else first[:89] + "…"
    return "`" + first.replace("`", "'").replace("|", "\\|") + "`"


def summary_md(lines: list[dict], versions: dict, folders: dict, failed: tuple | None, real: bool = True) -> str:
    """The job summary: `lines` of {"n", "code", "seconds", "returned", "wrote"}, `folders` of name: (files, bytes),
    `failed` (n, message) or None."""
    from build_run_page import human
    total = sum(x["seconds"] for x in lines)
    out = ["## examples/my_study.py on " + ("the released tools" if real else "stand-ins (not fits)"), "",
           (f"**stopped at line {failed[0]}**: `{failed[1]}`" if failed else
            f"ran top to bottom in {total / 60:.1f} min") + " (invented data: this shows the kit runs, it validates "
           "no model).", ""]
    if versions:
        out += ["| package | version |", "|---|---|", *[f"| {k} | {v} |" for k, v in versions.items()], ""]
    out += ["| # | line | seconds | returned | files written |", "|---|---|---|---|---|",
            *[f"| {x['n']} | {_code(x['code'])} | {x['seconds']:.1f} | {x['returned'] or ''} | {x['wrote']} |"
              for x in lines], ""]
    if folders:
        out += ["| folder | files | size |", "|---|---|---|",
                *[f"| {k} | {n} | {human(b)} |" for k, (n, b) in folders.items()], ""]
    return "\n".join(out)


def _returned(value) -> str | None:
    if value is None:
        return None
    shape = getattr(value, "shape", None)
    return type(value).__name__ + (f" {shape[0]}×{shape[1]}" if isinstance(shape, tuple) and len(shape) == 2 else "")


def run_lines(work: Path, summary: Path, real: bool) -> None:
    """my_study.py statement by statement, timed, with `summary` written even when a line fails."""
    from build_run_page import TOOLS, _execute, snapshot, statements
    ns = {"__name__": "__main__", "__file__": str(work / "my_study.py")}
    lines, failed, before = [], None, snapshot(work)
    try:
        for n, (_, code, node) in enumerate(statements((work / "my_study.py").read_text()), 1):
            print(f"[my_study] {n:02d} {code.splitlines()[0]}", flush=True)
            t0 = time.time()
            try:
                value = _execute(node, ns)
            except BaseException as e:
                failed = (n, traceback.format_exception_only(e)[-1].strip()[:300])
                lines.append({"n": n, "code": code, "seconds": time.time() - t0, "returned": None, "wrote": 0})
                raise
            after = snapshot(work)
            lines.append({"n": n, "code": code, "seconds": time.time() - t0, "returned": _returned(value),
                          "wrote": sum(before.get(k) != v for k, v in after.items())})
            before = after
    finally:
        folders = {}
        for d in sorted((work / "studies" / "il2").glob("results*")) + [work / ".run"]:
            files = [p for p in d.rglob("*") if p.is_file()]
            if files:
                folders[d.name] = (len(files), sum(p.stat().st_size for p in files))
        summary.write_text(summary_md(lines, {t: version(t) for t in TOOLS}, folders, failed, real), encoding="utf-8")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    gallery, real = "--gallery" in argv, "--real" in argv
    summary = None
    if "--summary" in argv:
        i = argv.index("--summary")
        summary = Path(argv[i + 1]).resolve()
        del argv[i:i + 2]
    argv = [a for a in argv if a not in ("--gallery", "--real")]
    work = prepare(Path(argv[0]) if argv else Path(tempfile.mkdtemp(prefix="my_study-")), real)
    import standins
    print(f"my_study: running in {work} on " + (f"the released tools (stand-ins: {', '.join(standins.NOT_RELEASED_HERE)})"
          if real else "stand-ins (not fits)"), flush=True)
    if summary:
        run_lines(work, summary, real)
    else:
        runpy.run_path(str(work / "my_study.py"), run_name="__main__")
    saved = work / ".run" / "pktmodels" / "latest"
    for need in ("studies/il2/data.xlsx", "studies/il2/ids.csv", "studies/il2/network/manifest.json",
                 saved / "il2.html", saved / "il2_equations.md", saved / "il2/report.html"):
        if not (work / need).is_file():
            print(f"my_study: {need} was not written", file=sys.stderr)
            return 1
    print("my_study: ran top to bottom", flush=True)
    if gallery:
        os.environ.pop("PKTMODELS_SLOW", None)
        runpy.run_path(str(work / "gallery.py"), run_name="__main__")
        print("gallery: ran top to bottom (slow lines left out)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
