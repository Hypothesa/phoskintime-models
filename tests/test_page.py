"""The live results page: results.json grows as results are shown; its buttons save at 1200 dpi, also after the
script ended (`pkt-models page`)."""
import json, struct, threading, urllib.error, urllib.request

import pandas as pd
import pytest
from matplotlib.figure import Figure

from pktmodels import Study, cli, page


def _figure():
    fig = Figure(figsize=(2, 1.5))
    fig.add_subplot().plot([0, 1], [0, 1])
    return fig


def _df(n=80):
    return pd.DataFrame({"a": range(n), "b": [i / 3 for i in range(n)]})


@pytest.fixture
def pg(tmp_path):
    return page.Page(tmp_path / "run" / "page")


def _get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.read()


def _post(url):
    req = urllib.request.Request(url, data=b"", method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_results_appear_in_the_manifest(pg):
    pg.add_figure(1, "a plot", "my_study.py:3  study.x.plot()", _figure())
    pg.add_table(2, "a table", "", _df())
    got = json.loads((pg.folder / "results.json").read_text())
    assert [(e["n"], e["kind"], e["name"]) for e in got] == [(1, "figure", "a plot"), (2, "table", "a table")]
    assert got[0]["caption"] == "my_study.py:3  study.x.plot()" and got[0]["pickled"] is True
    for e in got:
        assert all((pg.folder / f).is_file() for f in e["files"])
    assert len(pd.read_csv(pg.folder / "02.csv")) == 80 and "first 50 of 80" in (pg.folder / "02.html").read_text()
    assert (pg.folder / "index.html").is_file()


def test_the_server_serves_the_page_and_saves_at_1200_dpi(pg):
    pg.add_figure(1, "a plot", "", _figure())
    server = page.Server(pg)
    url = server.start()
    try:
        status, body = _get(url)
        assert status == 200 and b"results.json" in body
        status, got = _post(url + "save?n=1&fmt=png")
        assert status == 200
        assert struct.unpack(">II", open(got["path"], "rb").read()[16:24]) == (2400, 1800)
        for fmt in ("pdf", "svg"):
            assert _post(url + f"save?n=1&fmt={fmt}")[1]["path"].endswith(f"01_a_plot.{fmt}")
        assert _post(url + "save?n=1&fmt=docx")[0] == 400 and _post(url + "save?n=9&fmt=png")[0] == 400
    finally:
        server.stop()


def test_tables_save_as_csv_and_xlsx(pg):
    pg.add_table(1, "a table", "", _df())
    assert len(pd.read_csv(pg.save(1, "csv"))) == 80 and len(pd.read_excel(pg.save(1, "xlsx"))) == 80
    assert pg.save(1, "csv").parent == pg.folder.parent / "saved"


def test_paths_outside_the_page_are_not_served(pg, tmp_path):
    pg.add_table(1, "a table", "", _df(3))
    (tmp_path / "run" / "secret.txt").write_text("no")
    server = page.Server(pg)
    url = server.start()
    try:
        for bad in ("../secret.txt", "%2e%2e/secret.txt", "..%2fsecret.txt"):
            with pytest.raises(urllib.error.HTTPError) as e:
                _get(url + bad)
            assert e.value.code == 404
    finally:
        server.stop()


def test_saving_after_the_script_ended_uses_the_pickle(pg):
    pg.add_figure(1, "a plot", "", _figure())
    later = page.Page(pg.folder)                    # pkt-models page on the finished run: no live figures
    assert later.save(1, "pdf").stat().st_size > 0


def test_a_saved_file_never_leaves_the_saved_folder(pg, monkeypatch):
    """Defence in depth: whatever a name becomes, `save` writes only inside <run>/saved/ (CodeQL py/path-injection)."""
    pg.add_table(1, "a table", "", pd.DataFrame({"a": [1, 2]}))
    monkeypatch.setattr("pktmodels.runs.stem", lambda name: "x/../../../escaped")   # saved/01_x/../../../
    with pytest.raises(ValueError, match="outside"):
        pg.save(1, "csv")
    assert not (pg.folder.parent.parent / "escaped.csv").exists()


def test_a_figure_that_cannot_be_pickled_saves_only_while_live(pg):
    fig = _figure()
    fig.keep = threading.Lock()                     # cannot be pickled
    pg.add_figure(1, "a plot", "", fig)
    assert json.loads((pg.folder / "results.json").read_text())[0]["pickled"] is False
    assert pg.save(1, "png").is_file()
    with pytest.raises(LookupError, match="save needs the script running"):
        page.Page(pg.folder).save(1, "png")


def test_the_study_s_page_target_prints_its_link_once(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)
    s = Study(tmp_path / "s", show="page")
    try:
        s.view("a plot", plot=_figure).plot()
        s.view("a table", table=lambda: _df(3)).table()
        out = capsys.readouterr().out
        assert out.count("results page: http://127.0.0.1:") == 1
        url = out.split("results page: ")[1].split()[0]
        assert len(json.loads(_get(url + "results.json")[1])) == 2
        assert (s.run.folder / "page" / "01.png").is_file()
    finally:
        s.shower.close()


def test_the_page_is_off_when_the_server_cannot_start(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)

    def refuse(self):
        raise OSError("port refused")
    monkeypatch.setattr(page.Server, "start", refuse)
    s = Study(tmp_path / "s", show=("terminal", "page"))
    s.view("a table", table=lambda: _df(3)).table()
    s.view("b table", table=lambda: _df(3)).table()
    out = capsys.readouterr().out
    assert out.count("show: page: off (port refused)") == 1 and "a table" in out and "b table" in out


def test_pkt_models_page_serves_a_finished_run(tmp_path, monkeypatch):
    run = tmp_path / ".run" / "pktmodels" / "2026-12-24T10-00-00"
    page.Page(run / "page").add_figure(1, "a plot", "", _figure())
    served = []
    monkeypatch.setattr(page.Server, "serve_forever", lambda self: served.append(self.page.folder))
    assert cli.main(["page", str(run), "--port", "0"]) == 0 and served == [run / "page"]
    monkeypatch.chdir(tmp_path)
    (run.parent / "latest").symlink_to(run.name)
    assert cli.main(["page"]) == 0 and served[-1].resolve() == (run / "page").resolve()
