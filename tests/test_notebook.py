"""Notebooks: a View draws itself as a cell's last line; with show="inline" each result is displayed when made, and
the cell's echo of that same object is not shown a second time."""
import pandas as pd
import pytest
from matplotlib.figure import Figure

from pktmodels import Study, show

InteractiveShell = pytest.importorskip("IPython.core.interactiveshell").InteractiveShell


def _figure():
    fig = Figure(figsize=(2, 1.5))
    fig.add_subplot().plot([0, 1], [0, 1])
    return fig


def _df(n=80):
    return pd.DataFrame({"a": range(n)})


@pytest.fixture
def s(tmp_path):
    return Study(tmp_path / "s")


@pytest.fixture
def shell(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)
    sh = InteractiveShell.instance()
    monkeypatch.setattr(sh, "kernel", object(), raising=False)           # as in Jupyter's kernel
    yield sh
    show._shown_this_cell.clear()
    InteractiveShell.clear_instance()


def test_a_figure_view_draws_itself_as_png(s):
    got = s.view("a plot", plot=_figure)._repr_mimebundle_()
    assert got["image/png"].startswith(b"\x89PNG") and "a plot" in got["text/plain"]


def test_a_table_view_draws_its_first_50_rows(s):
    html = s.view("a table", table=lambda: _df(80))._repr_mimebundle_()["text/html"]
    assert "<table" in html and "first 50 of 80 rows" in html


def test_a_figure_that_needs_a_site_shows_its_table(s):
    v = s.view("by site", table=lambda site=None: _df(3), plot=lambda site: _figure())
    got = v._repr_mimebundle_()
    assert "image/png" not in got and "<table" in got["text/html"]


def test_a_text_view_and_a_failing_view(s):
    assert "<pre># eq</pre>" in s.view("eq", text=lambda: "# eq")._repr_mimebundle_()["text/html"]

    def broken():
        raise RuntimeError("no run yet")
    got = s.view("broken", table=broken)._repr_mimebundle_()
    assert got == {"text/plain": "broken: cannot be drawn: no run yet"}


def test_a_step_shows_one_line_and_does_not_draw(s):
    got = s.data._repr_mimebundle_()
    assert set(got) == {"text/plain"} and "\n" not in got["text/plain"] and "data" in got["text/plain"]


def test_a_shown_result_is_not_echoed_again_in_its_cell(shell, tmp_path):
    shell.display_formatter.formatters["image/png"].for_type(Figure, lambda f: b"png")   # the kernel's own
    st = Study(tmp_path / "t", show="inline")
    fig = st.view("a plot", plot=_figure).plot()
    df = st.view("a table", table=lambda: _df(3)).table()
    assert shell.display_formatter.format(fig) == ({}, {}) and shell.display_formatter.format(df) == ({}, {})
    shell.events.trigger("post_run_cell", None)
    assert "image/png" in shell.display_formatter.format(fig)[0]
    assert "text/html" in shell.display_formatter.format(df)[0]


def test_other_frames_are_untouched(shell, tmp_path):
    st = Study(tmp_path / "t", show="inline")
    df = st.view("a table", table=lambda: _df(3)).table()
    assert "text/html" in shell.display_formatter.format(df.head())[0]
    assert "text/html" in shell.display_formatter.format(_df(2))[0]


def test_inline_needs_ipython(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)
    InteractiveShell.clear_instance()
    st = Study(tmp_path / "t", show="inline")
    assert isinstance(st.view("a plot", plot=_figure).plot(), Figure)
    assert "show: inline: not in IPython" in capsys.readouterr().out
