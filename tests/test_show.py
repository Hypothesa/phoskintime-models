"""Showing: which targets, the rich tables in the terminal, `.show()`; return values never change."""
import sys

import pandas as pd
import pytest
from matplotlib.figure import Figure
from rich.console import Console

from pktmodels import Study, show


@pytest.fixture
def on(monkeypatch):
    """Showing allowed: no CI, no PKTMODELS_SHOW (conftest turns it off for every other test)."""
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)
    for name in ("TERM_PROGRAM", "PYCHARM_HOSTED"):
        monkeypatch.delenv(name, raising=False)


def _rows(n, cols=3):
    return pd.DataFrame({f"c{j}": [i * 1.234567 + j for i in range(n)] for j in range(cols)})


def test_ci_turns_showing_off_whatever_the_switch(on, monkeypatch):
    monkeypatch.setenv("CI", "1")
    monkeypatch.setenv("PKTMODELS_SHOW", "terminal")
    assert show.resolve(True) == () and show.resolve(("terminal", "page")) == ()


def test_pktmodels_show_overrides_the_switch(on, monkeypatch):
    monkeypatch.setenv("PKTMODELS_SHOW", "terminal,page")
    assert show.resolve(False) == ("terminal", "page")
    monkeypatch.setenv("PKTMODELS_SHOW", "0")
    assert show.resolve(True) == ()


def test_the_switch_takes_false_a_name_or_names(on):
    assert show.resolve(False) == () and show.resolve("page") == ("page",)
    assert show.resolve(("ide", "terminal")) == ("ide", "terminal")


def test_auto_by_environment(on, monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False, raising=False)
    assert show.auto() == ()
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True, raising=False)
    assert show.auto() == ("terminal", "page")
    monkeypatch.setenv("TERM_PROGRAM", "vscode")
    assert show.auto() == ("terminal", "ide", "page")
    monkeypatch.delenv("TERM_PROGRAM")
    monkeypatch.setenv("PYCHARM_HOSTED", "1")
    assert show.auto() == ("terminal", "ide", "page")
    assert show.resolve(True) == show.resolve("auto") == ("terminal", "ide", "page")


def test_an_unknown_target_is_refused(on):
    with pytest.raises(ValueError, match="terminal"):
        show.resolve("window")


def test_a_table_prints_as_a_rich_table(on, tmp_path, capsys):
    s = Study(tmp_path / "s", show="terminal")
    s.view("big table", table=lambda: _rows(30)).table()
    out = capsys.readouterr().out
    assert "big table" in out and "10 more rows" in out
    assert "1.235" in out and "1.234567" not in out          # 4 significant digits
    assert "36.8" not in out                                  # row 30 (index 29: 29*1.234567 = 35.8 + c1) cut


def test_wide_tables_show_the_columns_that_fit():
    console = Console(record=True, width=60)
    show.render_table("wide", _rows(3, cols=40), console)
    text = console.export_text()
    assert "more columns" in text and "c0" in text and "c39" not in text


def test_return_values_are_unchanged_with_showing_on(on, tmp_path, capsys):
    df = _rows(5)
    quiet, loud = Study(tmp_path / "a"), Study(tmp_path / "b", show="terminal")
    pd.testing.assert_frame_equal(quiet.view("t", table=lambda: df).table(), loud.view("t", table=lambda: df).table())
    assert isinstance(loud.view("f", plot=lambda: Figure()).plot(), Figure)


def test_save_and_summary_do_not_show(on, tmp_path, capsys):
    s = Study(tmp_path / "s", show="terminal")
    v = s.view("quiet table", table=lambda: _rows(3))
    v.save("t.csv")
    v.summary(print_it=False)
    assert "quiet table" not in capsys.readouterr().out


def test_a_failing_target_says_one_line_and_does_not_raise(on, tmp_path, capsys, monkeypatch):
    def broken(*a, **k):
        raise RuntimeError("no console")
    monkeypatch.setattr(show, "render_table", broken)
    s = Study(tmp_path / "s", show="terminal")
    v = s.view("t", table=lambda: _rows(3))
    assert len(v.table()) == 3 and len(v.table()) == 3
    assert capsys.readouterr().out.count("show: terminal: no console") == 1


def _where():
    return show.caption()


def test_the_caption_is_the_user_s_line():
    got = _where()
    assert got.startswith("test_show.py:") and "return show.caption()" in got


def test_view_show_with_the_switch_off_uses_auto(on, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(show, "auto", lambda: ("terminal",))
    s = Study(tmp_path / "s")
    fig = s.view("a figure", plot=lambda: Figure()).show()
    df = s.view("a table", table=lambda: _rows(2)).show()
    out = capsys.readouterr().out
    assert isinstance(fig, Figure) and len(df) == 2 and "a figure" in out and "a table" in out


def test_view_show_honours_ci(on, tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("CI", "true")
    monkeypatch.setattr(show, "auto", lambda: ("terminal",))
    Study(tmp_path / "s").view("a table", table=lambda: _rows(2)).show()
    assert "a table" not in capsys.readouterr().out


def test_steps_show_their_main_view(on, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(show, "auto", lambda: ("terminal",))
    s = Study(tmp_path / "s")
    monkeypatch.setattr(type(s.data), "_view", lambda self: s.view("data coverage", table=lambda: _rows(2)))
    assert len(s.data.show()) == 2 and "data coverage" in capsys.readouterr().out
