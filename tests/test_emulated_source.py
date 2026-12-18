"""Emulated records must never pass as ChronosPTM output: not in data_ref.json, not on a run card, not in public."""
import json, shutil, types
import pytest
from pktmodels import build, chronos, cli, pack, register
from pktmodels.util import ROOT
from tests import stub_bundle as stub

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"
KEY = "Synthetic2026_demo"
SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
MECH = ROOT / "models" / "stat5_pulse.toml"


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


@pytest.fixture
def do_register(tmp_path, monkeypatch):
    """register() into a temporary root with a stub bundle: the library's bundle check is replaced, nothing here is a fit."""
    from pktmodels.pkt import api as _api; api = _api()
    monkeypatch.setattr(api, "check_bundle", lambda b: types.SimpleNamespace(ok=True, errors=[], warnings=[]))
    root = tmp_path / "root"; (root / "licences").mkdir(parents=True)
    shutil.copy(ROOT / "licences" / f"{KEY}.toml", root / "licences")
    spec = build.load_run(SPEC); spec["run"]["study_key"] = KEY
    bundle = stub.write(tmp_path / "stub.pkt.zip", spec)

    def go(ref, visibility):
        return register.register(bundle, spec, {"author_year": KEY, "times_min": stub.TIMES, **ref}, site_rows=stub.SITES, spec_path=SPEC, mechanism_path=MECH, visibility=visibility, root=root)
    go.root = root
    return go


def test_emulated_fetch_never_claims_chronosptm_as_source(emulated_ref):
    assert emulated_ref["source"] != "chronosptm"
    assert emulated_ref["source"] == "emulated-chronosptm-etl"
    assert emulated_ref["emulated"] is True
    assert "NOT served by ChronosPTM" in emulated_ref["emulation_note"]


def test_non_emulated_fetch_keeps_chronosptm_source(records_ref):
    assert records_ref["source"] == "chronosptm" and records_ref["emulated"] is False
    assert "emulation_note" not in records_ref


def test_run_card_carries_source_and_emulation_flag(do_register, emulated_ref):
    card = json.loads(do_register(emulated_ref, "private").read_text())
    assert card["data_source"]["source"] == "emulated-chronosptm-etl" and card["data_source"]["emulated"] is True


def test_public_register_refuses_emulated_records(do_register, emulated_ref):
    with pytest.raises(ValueError, match="emulated"):
        do_register(emulated_ref, "public")
    assert not (do_register.root / "models").exists()


def test_public_register_refuses_old_data_ref_that_only_says_via_emulated(do_register):
    with pytest.raises(ValueError, match="emulated"):
        do_register({"source": "chronosptm", "via": "emulated ETL (offline)"}, "public")


def test_public_register_refuses_a_records_file(do_register, records_ref):
    with pytest.raises(ValueError, match="not fetched from the ChronosPTM API"):
        do_register(records_ref, "public")
    assert not (do_register.root / "models").exists()
    assert json.loads(do_register(records_ref, "private").read_text())["visibility"] == "private"


def test_public_register_still_accepts_records_from_the_api(do_register, records_ref):
    card = json.loads(do_register({**records_ref, "via": "api"}, "public").read_text())
    assert card["visibility"] == "public" and card["data_source"]["emulated"] is False
