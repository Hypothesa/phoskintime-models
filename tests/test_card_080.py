"""The run card shows phoskintime 0.8.0's new records: a ptmcurve kinase drive (T2.2), the site that drives a TF
(#85), assignment delays (T2.3) and an estimated Hill exponent (T2.4). Stub bundles and invented numbers."""
import json

import pandas as pd

from tests import studykit as S
from tests.test_study_register import _card, reg  # noqa: F401 - the fixture

DRIVE_INPUT = {
    "id": "kinase_drive", "per": "kinase", "kind": "pchip", "role": "input", "observed": False, "kinases": ["K00001"],
    "knots": [0.0, 10.0, 60.0], "values": {"K00001": [1.0, 4.123456, 2.0]}, "extrapolate": "hold", "source": "ptmcurve",
    "origin": {"package": "ptmcurve", "version": "0.6.0", "format_version": 3, "bundle": "curves/", "sha256": "ab" * 32,
               "series": "kinase_activity", "condition": "EGF", "curve": "mean", "value_type": "fold_change",
               "reference_time": {"by_kinase": {"K00001": 0.0}, "from": "first time"}, "noise_mode": "pooled",
               "band": {"level": 0.9, "of": "mean", "times": [0.0, 10.0, 60.0],
                        "by_kinase": {"K00001": {"lower": [0.5, 3.987654, 1.5], "upper": [1.5, 5.0, 2.5]}}}}}


def test_card_shows_a_ptmcurve_drive_as_an_input_not_data(reg):
    card = _card(reg.go(bundle_args={"metadata": {"kinase_drive_input": DRIVE_INPUT}}))
    got = card["labels"]["kinase_drive_input"]
    assert got["label"] == "input (a ptmcurve curve), not observed" and got["observed"] is False
    assert {k: got[k] for k in ("id", "kind", "role", "kinases")} == {
        "id": "kinase_drive", "kind": "pchip", "role": "input", "kinases": ["K00001"]}
    assert got["origin"] == {"package": "ptmcurve", "version": "0.6.0", "format_version": 3, "sha256": "ab" * 32,
                             "series": "kinase_activity", "condition": "EGF", "curve": "mean",
                             "value_type": "fold_change", "noise_mode": "pooled", "band": {"level": 0.9, "of": "mean"}}
    text = json.dumps(card)
    assert "4.123456" not in text and "3.987654" not in text       # the curve's values stay in the bundle


def test_card_without_a_drive_input_says_nothing_of_one(reg):
    assert _card(reg.go())["labels"]["kinase_drive_input"] is None


def test_card_shows_the_site_chosen_to_drive_a_tf(reg):
    driven = {"TF1": {"measurement": "phospho", "psites": ["S_5"], "site": "S_5"},
              "TF2": {"measurement": "rna", "psites": []}}
    card = _card(reg.go(bundle_args={"metadata": {"regulators": {"data_driven": driven}}}))
    assert card["labels"]["tf_drive_sites"] == {"TF1": {"site": "S_5", "label": "measured, used as a drive"}}
    assert _card(reg.go(S.spec(run={"id": "r2"})))["labels"]["tf_drive_sites"] is None


def test_card_lists_the_delays_of_the_mechanism_s_assignments(reg, tmp_path, monkeypatch):
    assert _card(reg.go())["mechanism"]["delays"] is None
    mech = tmp_path / "delayed.toml"
    mech.write_text(S.MECH.read_text() + '\n[[assignments]]\nid = "late"\nper = "protein"\nformula = "x"\n'
                    'delay = { mean = 15.0, stages = 3 }\n')
    monkeypatch.setattr(S, "MECH", mech)            # the study folder's and the spec's mechanism
    card = _card(reg.go(S.spec(run={"id": "r2"})))
    assert card["mechanism"]["delays"] == {"late": {"mean": 15.0, "stages": 3}}


def test_an_estimated_hill_exponent_is_listed_as_not_fitted(reg, tmp_path):
    table = tmp_path / "p.parquet"
    pd.DataFrame({"parameter": ["n_tf", "k1"], "provenance": ["estimate", "fitted"]}).to_parquet(table)
    args = {"members": {"tables/parameter_provenance.parquet": table.read_bytes()}}
    assert _card(reg.go(bundle_args=args))["labels"]["parameters_not_fitted"] == {"estimate": ["n_tf"]}
