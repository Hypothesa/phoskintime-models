"""The ide target: VS Code's one image tab (`code -r current.png`), PyCharm's Plots pane (its backend's manager)."""
import os, struct, subprocess, sys, textwrap, time, types
from pathlib import Path

import pytest
from matplotlib.figure import Figure

from pktmodels import Study


@pytest.fixture
def on(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("PKTMODELS_SHOW", raising=False)
    for name in ("TERM_PROGRAM", "PYCHARM_HOSTED", "MPLBACKEND"):
        monkeypatch.delenv(name, raising=False)


def _figure():
    fig = Figure(figsize=(2, 1.5))
    fig.add_subplot().plot([0, 1], [0, 1])
    return fig


def _fake_code(tmp_path, monkeypatch):
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    calls = tmp_path / "calls"
    (bin_ / "code").write_text(f'#!/bin/sh\necho "$@" >> {calls}\n')
    (bin_ / "code").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    return calls


def _lines(path, n, wait=5.0):
    end = time.time() + wait
    while time.time() < end:
        if path.exists() and len(path.read_text().splitlines()) >= n:
            break
        time.sleep(0.05)
    return path.read_text().splitlines() if path.exists() else []


def test_vscode_opens_the_current_image_once(on, tmp_path, monkeypatch):
    calls = _fake_code(tmp_path, monkeypatch)
    monkeypatch.setenv("TERM_PROGRAM", "vscode")
    s = Study(tmp_path / "s", show="ide")
    s.view("first plot", plot=_figure).plot()
    s.view("second plot", plot=_figure).plot()
    current = s.run.root / "current.png"
    assert _lines(calls, 1) == [f"-r {current}"]
    time.sleep(0.3)
    assert _lines(calls, 1) == [f"-r {current}"]                      # once per run, not per figure
    shown = sorted((s.run.folder / "shown").glob("*.png"))
    assert [p.name for p in shown] == ["01_first_plot.png", "02_second_plot.png"]
    assert current.read_bytes() == shown[1].read_bytes()


def test_vscode_without_code_says_where_the_figure_is(on, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TERM_PROGRAM", "vscode")
    monkeypatch.setenv("PATH", str(tmp_path / "nothing"))
    s = Study(tmp_path / "s", show="ide")
    s.view("a plot", plot=_figure).plot()
    s.view("a plot", plot=_figure).plot()
    out = capsys.readouterr().out
    assert out.count('show: ide: no "code" command') == 1 and str(s.run.root / "current.png") in out


def test_pycharm_hands_the_figure_to_the_ide_backend(on, tmp_path, monkeypatch):
    got = []

    class Manager:
        def __init__(self, num, fig):
            self.num, self.fig = num, fig

        def show(self):
            got.append((self.num, self.fig, self.fig.dpi))

    fake = types.ModuleType("fake_interagg")
    fake.new_figure_manager_given_figure = lambda num, fig: Manager(num, fig)
    monkeypatch.setitem(sys.modules, "fake_interagg", fake)
    monkeypatch.setenv("PYCHARM_HOSTED", "1")
    monkeypatch.setenv("MPLBACKEND", "module://fake_interagg")
    s = Study(tmp_path / "s", show="ide")
    fig = s.view("a plot", plot=_figure).plot()
    assert got == [(1, fig, 300)] and fig.dpi == 100                  # shown at 300 dpi, then as it was
    assert (s.run.root / "current.png").is_file()


def test_the_shown_png_is_300_dpi(on, tmp_path, monkeypatch):
    s = Study(tmp_path / "s", show="ide")
    s.view("a plot", plot=_figure).plot()
    png = next((s.run.folder / "shown").glob("*.png")).read_bytes()
    assert struct.unpack(">II", png[16:24]) == (600, 450)


def test_matplotlib_pyplot_is_never_imported(tmp_path):
    (tmp_path / "fake_interagg.py").write_text(textwrap.dedent("""
        class M:
            def show(self): pass
        def new_figure_manager_given_figure(num, fig): return M()
    """))
    code = textwrap.dedent(f"""
        import sys
        from matplotlib.figure import Figure
        from pktmodels import Study
        s = Study({str(tmp_path / 's')!r}, show=("terminal", "ide"))
        s.view("a plot", plot=lambda: Figure()).plot()
        assert "matplotlib.pyplot" not in sys.modules, "pyplot imported"
        print("ok")
    """)
    env = {**os.environ, "PYTHONPATH": str(tmp_path), "PYCHARM_HOSTED": "1", "MPLBACKEND": "module://fake_interagg",
           "PKTMODELS_RUN_DIR": str(tmp_path)}
    env.pop("CI", None)
    env.pop("PKTMODELS_SHOW", None)
    done = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0 and "ok" in done.stdout, done.stdout + done.stderr
