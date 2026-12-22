"""Emulated records must never pass as ChronosPTM output: not in data_ref.json, not on a run card, not in public."""
import json
import pytest
from pktmodels import chronos, cli, pack, weave
from pktmodels.util import ROOT
from tests.studykit import mapper

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"
KEY = "Synthetic2026_demo"


@pytest.fixture(autouse=True)
def no_ptmweave(monkeypatch):
    monkeypatch.setattr(weave, "mapper", lambda *a: mapper)


@pytest.fixture
def packed(tmp_path):
    return pack.pack(CSV, tmp_path / "packs", KEY, "Fig. 1", "D-right", "Invented series", uniprot="P42229", gene="STAT5A",
                     ptm="pY694", doi="10.0000/synthetic")


def _fetch(packed, out, *how):
    assert cli.main(["fetch", "--pack", str(packed), "--out", str(out), *how]) == 0
    return json.loads((out / "data_ref.json").read_text())


@pytest.fixture
def emulated_ref(packed, tmp_path):
    return _fetch(packed, tmp_path / "emulated", "--emulate")


@pytest.fixture
def records_ref(packed, tmp_path):
    f = tmp_path / "records.json"; f.write_text(json.dumps(chronos.emulate_etl(packed)))   # stands in for a saved API reply
    return _fetch(packed, tmp_path / "from_records", "--records", str(f))


def test_emulated_fetch_never_claims_chronosptm_as_source(emulated_ref):
    assert emulated_ref["source"] != "chronosptm"
    assert emulated_ref["source"] == "emulated-chronosptm-etl"
    assert emulated_ref["emulated"] is True
    assert "NOT served by ChronosPTM" in emulated_ref["note"]


def test_non_emulated_fetch_keeps_chronosptm_source(records_ref):
    assert records_ref["source"] == "chronosptm" and records_ref["emulated"] is False
    assert "note" not in records_ref
