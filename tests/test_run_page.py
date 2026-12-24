"""docs/run/ ("A full run"): tools/build_run_page.py's parts, and the page it wrote for the current releases."""
import importlib.util
import json
import sys
from importlib.metadata import version
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs" / "run"
_spec = importlib.util.spec_from_file_location("build_run_page", ROOT / "tools" / "build_run_page.py")
brp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(brp)

SOURCE = '''"""The docstring."""
from pktmodels import Study

study = Study("studies/il2")  # a comment

# %% data
study.data.add("phospho", "raw/sites.txt",
               baseline=0)  # kept with its line
study.data.plot()

# %% what moves?
study.curves.fit()
'''


# --- the builder's parts ---

def test_the_script_is_split_into_its_cells_and_statements():
    got = [(cell, code) for cell, code, _ in brp.statements(SOURCE)]
    assert got == [("setup", "from pktmodels import Study"),
                   ("setup", 'study = Study("studies/il2")  # a comment'),
                   ("data", 'study.data.add("phospho", "raw/sites.txt",\n               baseline=0)  # kept with its line'),
                   ("data", "study.data.plot()"),
                   ("what moves?", "study.curves.fit()")]


def test_local_paths_are_cleaned_and_what_is_left_is_found(tmp_path):
    work = tmp_path / "work"
    text = f"wrote {work}/studies/il2/x.csv; env {sys.prefix}/lib; repo {ROOT}/src"
    assert brp.clean(text, work) == "wrote ./studies/il2/x.csv; env <env>/lib; repo <repo>/src"
    assert brp.clean("sbml /tmp/phoskintime_sbml_ab/model.xml", work) == "sbml <tmp>/phoskintime_sbml_ab/model.xml"
    assert brp.leaks("ok ./studies and <env>/lib and <tmp>/x") == []
    assert brp.leaks("bad /home/someone/x and /tmp/abc/y") == ["/home/someone/x", "/tmp/abc/y"]


def test_a_table_shows_its_first_rows_and_says_how_many_there_are():
    md = brp.table_md(pd.DataFrame({"a": range(25), "b": range(25)}), rows=10)
    assert md.count("\n|") == 11 and "first 10 of 25 rows" in md            # header rule + 10 rows
    wide = brp.table_md(pd.DataFrame([list(range(14))], columns=[f"c{i}" for i in range(14)]), cols=10)
    assert "c9" in wide and "c10" not in wide and "first 10 of 14 columns" in wide
    assert "first" not in brp.table_md(pd.DataFrame({"a": [1]}))


def test_a_returned_text_that_was_printed_is_shown_once():
    assert brp.shown_text({"kind": "text", "text": "7 nodes"}, "net\n7 nodes\n") is None
    assert brp.shown_text({"kind": "text", "text": "# mechanism"}, "") == "# mechanism"
    assert brp.shown_text({"kind": "object", "text": "Curves"}, "") is None and brp.shown_text(None, "") is None


def test_a_transparent_figure_is_drawn_on_white(tmp_path):
    from PIL import Image
    Image.new("RGBA", (40, 20), (0, 0, 0, 0)).save(tmp_path / "clear.png")
    brp._png(tmp_path / "clear.png", tmp_path / "web.png")
    with Image.open(tmp_path / "web.png") as img:
        assert img.convert("RGB").getpixel((5, 5)) == (255, 255, 255)


def test_sizes_are_written_for_people():
    assert [brp.human(n) for n in (512, 2048, 5 * 2 ** 20)] == ["512 B", "2.0 KB", "5.0 MB"]


# --- the page as committed ---

@pytest.fixture(scope="module")
def record():
    return json.loads((DOCS / "run.json").read_text())


def test_the_page_shows_the_installed_releases(record):
    """When this fails, a tool was released or the lock changed: run `python tools/build_run_page.py` again. The
    kit's own version is left out: a version bump alone changes nothing the page shows."""
    tools = [t for t in brp.TOOLS if t != "phoskintime-models"]
    assert {t: record["versions"][t] for t in tools} == {t: version(t) for t in tools}


def test_the_page_holds_exactly_the_files_its_record_names(record):
    have = sorted(str(p.relative_to(DOCS)) for p in (DOCS / "files").rglob("*") if p.is_file())
    assert have == sorted(record["files"])


def test_the_page_stays_within_its_size_budget():
    assert sum(p.stat().st_size for p in DOCS.rglob("*") if p.is_file()) <= brp.BUDGET


def test_the_page_has_no_local_path_spreadsheet_or_bundle():
    for p in DOCS.rglob("*"):
        assert not p.name.endswith((".xlsx", ".xls", ".pkt.zip")), p
        if p.is_file() and p.suffix in (".md", ".json", ".html", ".csv", ".txt", ".svg"):
            assert brp.leaks(p.read_text(encoding="utf-8", errors="replace")) == [], p


def test_the_page_is_in_the_docs_nav_and_says_the_data_are_invented():
    assert '"run/index.md"' in (ROOT / "zensical.toml").read_text()
    assert "Invented data" in (DOCS / "index.md").read_text()
