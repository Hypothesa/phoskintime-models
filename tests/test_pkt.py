"""pktmodels.pkt (the one place the kit imports phoskintime), and the phoskintime 0.8.0 calls the guide relies on."""
from pathlib import Path

import pandas as pd
import pytest

from pktmodels import pkt

DRIVE = '''
[[inputs]]
id = "kinase_drive"
kind = "expr"
value = "1 + 2 * exp(-0.1 * t)"
grid = [0, 5, 10, 30, 60]
source = "user"
'''
PLANNED = {"protein": [0, 5, 10, 30, 60], "rna": [0, 30, 60], "phospho": [0, 5, 10, 30, 60]}


def build(folder, time_points):
    (folder / "mechanism.toml").write_text(Path(pkt.api().presets()["distributive"]).read_text() + DRIVE)
    edges = pd.DataFrame({"protein": ["P1", "P1"], "psite": ["Y_10", "S_20"], "kinase": "K1", "alpha": 1.0})
    return pkt.api().build_model(folder / "mechanism.toml", edges, kinase_source="user", draw_from_prior=True,
                                 seed=1, time_points=time_points,
                                 parameters={"tf_scale": 1.0}, provenance={"tf_scale": "placeholder"})


def test_a_model_without_data_builds_on_the_planned_grids(tmp_path, monkeypatch):
    """The guide's "A model without data": no config is selected or written, the grids are an argument, and the
    default priors file is found (P-26)."""
    monkeypatch.chdir(tmp_path)
    assert len(build(tmp_path, PLANNED).parameters) > 0
    assert not (tmp_path / "config.toml").exists()


def test_without_planned_grids_the_build_says_which_it_needs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match=r"time_points=\{'protein'"):
        build(tmp_path, None)


def test_runner_args_follow_the_runner_s_own_parser():
    assert pkt.runner_args({"fit_evaluations_per_parameter": 500, "sensitivity": True,
                            "sensitivity_by_observable": True}) == [
        "--fit-evaluations-per-parameter", "500", "--sensitivity", "--sensitivity-by-observable", "true"]
    assert pkt.runner_args({"sensitivity": False}) == []
    with pytest.raises(ValueError, match="not a PhosKinTime runner option"):
        pkt.runner_args({"fit_evaluation": 5})
    with pytest.raises(ValueError, match="a switch"):
        pkt.runner_args({"sensitivity": "yes"})
