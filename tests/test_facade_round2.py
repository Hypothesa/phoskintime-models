"""Round 2: every name of the registry returns what the tool's own method returns, help() lists them by question, the
gallery is written from the registry and runs, and a shared name means the same in every part."""
import os, subprocess, sys
from pathlib import Path

import pandas as pd
import pytest
from matplotlib.figure import Figure

from pktmodels import registry, tools
from pktmodels.util import ROOT
from pktmodels.view import View
from tests import standins
from tests.test_facade import KINASE, RAW, SITE, SITE_ID, calls, stand_ins, study  # noqa: F401 - fixtures

KINASE_NAME = {"protein": KINASE, "site": SITE}


@pytest.fixture
def done(study):
    """The example's study with every step finished (on stand-ins)."""
    study.curves.fit()
    study.network.build()
    study.kinases.fit(), study.tfs.fit()
    study.model.fit()
    study.gaps.fit()
    return study


def owner(study, e):
    """The stand-in object the entry's method lives on, opened afresh on the study's files."""
    if e.part == "kinases":
        return standins.KinOpt2(study.root)
    if e.part == "tfs":
        return standins.TFOpt2(study.root)
    if e.part == "network":
        return tools.get("ptmweave") if e.source == "ptmweave" else tools.get("ptmweave").read(study.root / "network")
    if e.part == "curves":
        return tools.get("ptmcurve") if e.source.startswith("ptmcurve") else standins.Bundle2(study.curves.out)
    if e.part == "gaps":
        return standins.UDE2(None) if e.source == "ude" else standins.Result2.open(study.gaps.folder / "result")
    if e.part == "data":
        return tools.get("ptmcurve")
    if e.part == "model":
        return standins.Model2(study.root)
    if e.part == "lab":
        return standins.Model2(study.root).lab
    raise AssertionError(e)


def direct(obj, e, *args, **kw):
    member = obj
    for attr in (e.method or e.name).split("."):
        member = getattr(member, attr)
    return member(*args, **kw) if callable(member) else member


WIRED = [e for e in registry.ENTRIES if e.kind != "own"]


@pytest.mark.parametrize("e", WIRED, ids=[f"{e.part}.{e.name}" for e in WIRED])
def test_each_name_returns_what_the_tool_returns(done, e, tmp_path):
    part = done.model.lab if e.part == "lab" else done.rivals("sequential") if e.part == "rivals" else getattr(done, e.part)
    got = getattr(part, e.name)
    obj = owner(done, e)
    if e.kind == "table":
        try:
            want = direct(obj, e)
        except Exception as err:                     # the tool refuses (reported() without dbptm): so does the View
            with pytest.raises(type(err)):
                got.table()
            return
        if isinstance(want, dict):
            want = pd.DataFrame.from_dict(want, orient="index").rename_axis("name").reset_index()
        assert isinstance(got, View) and got.table().equals(want)
        if e.keyword:
            name = KINASE_NAME[e.arg] if e.arg != "protein" or e.part != "tfs" else "CISH"
            canonical = done.resolve(name, e.arg)
            member = getattr(obj, e.method or e.name)
            if callable(member):
                assert got.table(**{e.keyword: name}).equals(member(**{e.keyword: canonical}))
        if e.plot:
            first = None if e.plot[1] is None else ("CISH" if e.part == "tfs" and e.keyword else SITE if e.keyword
                                                      or e.part == "curves" else None)
            if e.part == "gaps" and e.name == "corrected":
                first = SITE
            assert isinstance(got.plot(first) if first else got.plot(), Figure)
    elif e.kind == "of":
        name = KINASE if e.name == "components" else "STAT5A"
        assert got(name).table().equals(direct(obj, e, done.resolve(name, "protein")))
    elif e.kind == "tables":
        want = direct(obj, e)
        assert list(got.tables()) == list(want) and got.table().equals(next(iter(want.values())))
        assert got.table(name=list(want)[-1]).equals(want[list(want)[-1]])
    elif e.kind == "figure":
        assert isinstance(got.plot(), Figure)
    else:
        args = {"write_tables": [tmp_path / "t"], "cytoscape": [tmp_path / "n.cyjs"], "inspect": [RAW / "sites.txt"],
                "subnetworks": [tmp_path / "sub"], "sbml": [tmp_path / "m"], "sbgn": [tmp_path / "s"],
                "petab": [tmp_path / "p"], "webapp": [tmp_path / "w"], "run": [tmp_path / "e.json"],
                "write": [None, tmp_path / "ko.pke.zip"]}.get(e.name, [])
        if e.name == "write":
            args[0] = done.model.lab.knockout(KINASE)
        out = got(*args)
        if e.part == "lab" and e.name != "write":                  # a sim.Result comes back as an experiment View
            assert isinstance(out, View) and out.result.trajectories.equals(direct(obj, e, *args).trajectories)
            assert isinstance(out.plot(SITE), Figure)
            return
        args = [getattr(a, "result", a) for a in args]
        if e.source == "ptmcurve_bundle":
            want = direct(obj, e, standins.Bundle2(done.curves.out))
        else:
            want = direct(obj, e, *args)
        if isinstance(want, pd.DataFrame):
            assert isinstance(out, View) and out.table().equals(want)
        elif isinstance(want, (Path, dict, str)):
            assert out == want
        else:
            assert type(out) is type(want)


def test_rivals_overview_is_phoskintime_overview(done):
    rivals = done.rivals("sequential")
    rivals.fit()
    table = rivals.overview().table()
    assert list(table["label"]) == list(rivals._runs()) and calls("phoskintime", "overview")
    assert "rivals.overview().table()" in rivals.help(print_it=False)


def test_names_are_translated_to_each_tool_s_ids(done):
    done.kinases.edge_load.table(site=SITE)
    assert calls("kinases", "edge_load")[-1][3] == {"site": SITE_ID}
    done.tfs.dominant.table(target="CISH")
    assert calls("tfs", "dominant")[-1][3] == {"target": "Q9NSE2"}
    done.kinases.components(KINASE).table()
    assert calls("kinases", "components")[-1][2] == ("P23458",)


def test_a_name_the_part_does_not_have_says_where_to_look(done):
    with pytest.raises(AttributeError, match=r"study.kinases has no 'nonsense'; study.kinases.help\(\) lists"):
        done.kinases.nonsense


def test_a_tool_without_the_method_says_so(done, monkeypatch):
    class Old(standins.KinOpt):          # a round-1 release
        pass
    monkeypatch.setattr(done.kinases, "_obj", Old(done.root))
    with pytest.raises(tools.ToolMissing, match="Old has no load"):
        done.kinases.load.table()


def test_help_lists_everything_by_question_and_says_slow(study, capsys):
    text = study.help()
    assert capsys.readouterr().out.strip() == text.strip()
    for question in registry.QUESTIONS.values():
        assert question in text
    for e in registry.ENTRIES:
        assert e.line in text
    slow = [line for line in text.splitlines() if "study.model.fit(" in line]
    assert slow and "slow" in slow[0]
    part = study.kinases.help(print_it=False)
    assert "study.kinases.load.table(top=10)" in part and "study.tfs" not in part
    assert "lab.knockout(KINASE)" in study.model.lab.help(print_it=False)


def test_shared_names_mean_the_same_in_every_part():
    shared = ["load", "dominant", "effects", "components", "bounds", "quality", "similarity", "curves", "edges",
              "weights", "starts", "checks", "check", "verify", "activity", "page", "figures", "report_page",
              "write_tables"]
    for name in shared:
        have = {p for p in ("kinases", "tfs") if name in registry.BY_PART[p]}
        assert have == {"kinases", "tfs"}, name
    for name in ("unmapped", "licences"):
        assert name in registry.BY_PART["network"]


def test_the_gallery_is_written_from_the_registry():
    assert subprocess.run([sys.executable, ROOT / "tools" / "build_gallery.py", "--check"]).returncode == 0
    text = (ROOT / "examples" / "gallery.py").read_text()
    for e in registry.ENTRIES:
        assert e.line in text
    assert text.count("if SLOW:") == sum(e.slow for e in registry.ENTRIES)


def test_the_front_door_stays_about_fifty_lines():
    script = (ROOT / "examples" / "my_study.py").read_text()
    body = [x for x in script[script.index("from pktmodels import Study"):].splitlines() if x.strip()]
    assert len(body) <= 60


def test_the_gallery_runs_after_the_example(tmp_path):
    env = {**os.environ, "MPLBACKEND": "Agg", "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"}
    env.pop("PKTMODELS_SLOW", None)
    done = subprocess.run([sys.executable, ROOT / "tools" / "run_my_study.py", tmp_path / "g", "--gallery"], env=env,
                          capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-3000:]
    assert "gallery: ran top to bottom" in done.stdout
