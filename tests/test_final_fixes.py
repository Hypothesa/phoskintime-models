"""The final review's findings, each pinned: showing and the page never raise or alter values."""
import gc, json, pickle, urllib.error, urllib.request, weakref

import pandas as pd
import pytest
from matplotlib.figure import Figure
from rich.console import Console

from pktmodels import Study, page, show
from pktmodels.runs import Run


@pytest.fixture
def on(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)


def _figure():
    fig = Figure(figsize=(2, 1.5))
    fig.add_subplot().plot([0, 1], [0, 1])
    return fig


def _req(url, method="GET", host=None):
    req = urllib.request.Request(url, data=b"" if method == "POST" else None, method=method)
    if host:
        req.add_header("Host", host)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


# I1: the server answers every error with JSON and prints no traceback
def test_a_save_that_fails_answers_with_an_error_not_a_traceback(tmp_path, capsys):
    pg = page.Page(tmp_path / "run" / "page")
    pg.add_figure(1, "a plot", "", _figure())
    (pg.folder / "01.fig.pickle").write_bytes(pickle.dumps(_Unloadable()))
    server = page.Server(page.Page(pg.folder))
    url = server.start()
    try:
        status, body = _req(url + "save?n=1&fmt=png", "POST")
        assert status == 500 and "error" in json.loads(body)
        assert _req(url + "%00")[0] == 404
    finally:
        server.stop()
    assert "Traceback" not in capsys.readouterr().err


class _Unloadable:
    def __reduce__(self):
        return (_boom, ())


def _boom():
    raise AttributeError("module '__main__' has no attribute 'fmt'")


# I2: PKTMODELS_SHOW's on words mean auto; a bad value says one line and turns showing off
@pytest.mark.parametrize("word", ["1", "true", "YES", "on", "AUTO"])
def test_on_words_mean_auto(on, monkeypatch, word):
    monkeypatch.setattr(show, "auto", lambda: ("terminal",))
    monkeypatch.setenv("PKTMODELS_SHOW", word)
    assert show.resolve(False) == ("terminal",)


def test_a_bad_pktmodels_show_does_not_stop_the_script(on, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("PKTMODELS_SHOW", "window")
    s = Study(tmp_path / "s")
    assert s.shower.targets == () and "PKTMODELS_SHOW" in capsys.readouterr().out


# I3: a table saved from the page is the table that was shown
def test_page_tables_save_their_values_unchanged(tmp_path):
    pg = page.Page(tmp_path / "run" / "page")
    df = pd.DataFrame({"gene": ["NA", "None", "007"], "v": [1.5, 2.0, 3.25]})
    pg.add_table(1, "genes", "", df)
    later = page.Page(pg.folder)
    assert later.save(1, "csv").read_bytes() == (pg.folder / "01.csv").read_bytes()
    back = pd.read_excel(later.save(1, "xlsx"), dtype={"gene": str}, keep_default_na=False)
    assert back["gene"].tolist() == ["NA", "None", "007"] and back["v"].tolist() == [1.5, 2.0, 3.25]


# I4: a View shown as a cell's last line is computed and collected once
def test_a_view_is_drawn_once_per_display(tmp_path):
    ipython = pytest.importorskip("IPython.core.interactiveshell")
    shell = ipython.InteractiveShell.instance()
    try:
        s = Study(tmp_path / "s")
        made = []
        shell.display_formatter.format(s.view("a plot", plot=lambda: made.append(1) or _figure()))
        shell.display_formatter.format(s.view("a table", table=lambda: made.append(2) or pd.DataFrame({"a": [1]})))
        assert made == [1, 2] and len(s.shown) == 2
    finally:
        ipython.InteractiveShell.clear_instance()


# I5: table text is shown as it is, never as rich markup
def test_rich_markup_in_values_is_shown_as_text():
    console = Console(record=True, width=120)
    df = pd.DataFrame({"note [a.u.]": ["x [bold]y", "oops [/y] here"]})
    show.render_table("t [x]", df, console, caption="c [i]")
    text = console.export_text()
    for s in ("note [a.u.]", "x [bold]y", "oops [/y] here", "t [x]", "c [i]"):
        assert s in text


# I6: the page answers only its own link (a token) and its own host
def test_the_page_needs_its_token_and_its_host(tmp_path):
    pg = page.Page(tmp_path / "run" / "page")
    pg.add_figure(1, "a plot", "", _figure())
    server = page.Server(pg)
    url = server.start()
    try:
        root = url.split("/", 3)[:3]
        assert len(url.rstrip("/").split("/")) == 4 and len(url.rstrip("/").rsplit("/", 1)[1]) >= 20
        assert _req("/".join(root) + "/results.json")[0] == 404                       # no token
        assert _req(url + "results.json", host="evil.example")[0] == 403              # DNS rebinding
        assert _req(url + "results.json")[0] == 200
    finally:
        server.stop()


# I7: a run folder that cannot be made names the folder and the variable, for any OS error
def test_a_run_dir_that_cannot_be_made_says_what_to_do(tmp_path):
    (tmp_path / ".run").write_text("a file, not a folder")
    with pytest.raises(OSError) as got:
        Run(tmp_path).folder
    assert str(tmp_path) in str(got.value) and "PKTMODELS_RUN_DIR" in str(got.value)


# minor 1, re-graded: a caption that cannot be found never stops the script
def test_a_failing_caption_does_not_raise(on, tmp_path, monkeypatch, capsys):
    def broken():
        raise RuntimeError("no stack")
    monkeypatch.setattr(show, "caption", broken)
    s = Study(tmp_path / "s", show="terminal")
    assert len(s.view("t", table=lambda: pd.DataFrame({"a": [1]})).table()) == 1


# minor 2, re-graded: the cache keeps its owner, so an owner's id is never reused for another one's results
def test_the_cache_keeps_its_owner_alive(tmp_path):
    class Owner:
        def _fingerprint_files(self):
            return []
    s = Study(tmp_path / "s")
    owner = Owner()
    ref = weakref.ref(owner)
    s.view("t", owner=owner, table=lambda: pd.DataFrame({"a": [1]})).table()
    del owner
    gc.collect()
    assert ref() is not None
