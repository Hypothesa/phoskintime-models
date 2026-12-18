"""register refuses a bundle, spec and fetched folder that do not belong together, and says what differs."""
import copy, json, shutil, types
import pytest
from pktmodels import build, cli, register
from pktmodels.util import ROOT
from tests import stub_bundle as stub

KEY = "Synthetic2026_demo"
SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
REF = {"source": "chronosptm", "emulated": False, "via": "api", "author_year": KEY, "times_min": stub.TIMES}


@pytest.fixture
def trio(tmp_path, monkeypatch):
    from pktmodels.pkt import api as _api; api = _api()
    monkeypatch.setattr(api, "check_bundle", lambda b: types.SimpleNamespace(ok=True, errors=[], warnings=[]))
    root = tmp_path / "root"; (root / "licences").mkdir(parents=True)
    shutil.copy(ROOT / "licences" / f"{KEY}.toml", root / "licences")
    spec = build.load_run(SPEC); spec["run"].update(study_key=KEY, id="run_a")

    def go(bundle=None, spec_=None, ref=REF, rows=stub.SITES):
        b = bundle or stub.write(tmp_path / "a.pkt.zip", spec)
        return register.register(b, spec_ or spec, ref, site_rows=rows, spec_path=SPEC, mechanism_path=ROOT / "models" / "stat5_pulse.toml", root=root)
    return types.SimpleNamespace(go=go, spec=spec, root=root, tmp=tmp_path)


def _refused(trio, *words, **kw):
    with pytest.raises(register.MismatchError) as e:
        trio.go(**kw)
    assert all(w in str(e.value) for w in words), str(e.value)
    assert not (trio.root / "private").exists() and not (trio.root / "models").exists()
    return str(e.value)


def test_matching_trio_registers(trio):
    card = json.loads(trio.go().read_text())
    assert card["run_id"] == "run_a" and card["bundle"]["input_series_sha256"]


def test_bundle_from_another_run_is_refused(trio):
    other = stub.write(trio.tmp / "renamed_to_run_a.pkt.zip", trio.spec, run_id="run_b")
    msg = _refused(trio, "run id", "run_b", "run_a", bundle=other)
    assert "study key" not in msg and "series" not in msg


def test_spec_with_another_study_key_is_refused(trio):
    spec = copy.deepcopy(trio.spec); spec["run"]["study_key"] = "Other2026_demo"
    msg = _refused(trio, "study key", "Other2026_demo", KEY, spec_=spec)
    assert "run id" not in msg and "series" not in msg


def test_fetched_folder_from_another_series_is_refused(trio):
    msg = _refused(trio, "input series", "STAT5A Y_694", rows=stub.rows(1.0, 5.0, 4.0, 3.0, 2.5))
    assert "IL2R" not in msg and "study key" not in msg and "2.5" not in msg      # names the row, prints no values


def test_spec_with_another_drive_is_refused(trio):
    spec = copy.deepcopy(trio.spec); spec["prescribed"]["drive"]["k_per_min"] = 0.5
    assert "STAT5A Y_694" not in _refused(trio, "input series", "IL2R", spec_=spec)


def test_all_differences_are_named_at_once(trio):
    spec = copy.deepcopy(trio.spec); spec["run"].update(study_key="Other2026_demo", id="run_c")
    _refused(trio, "run id", "study key", "input series", spec_=spec, rows=stub.rows(1.0, 9.0, 4.0, 3.0, 2.0))


def test_missing_identity_facts_are_refused_not_assumed(trio):
    _refused(trio, "study key", "not recorded", ref={k: v for k, v in REF.items() if k != "author_year"})


def test_cli_passes_the_fetched_series(tmp_path, monkeypatch):
    (tmp_path / "data_ref.json").write_text(json.dumps(REF)); stub.SITES.to_csv(tmp_path / "site_rows.csv", index=False)
    got = {}
    monkeypatch.setattr(register, "register", lambda *a, **k: got.update(k))
    assert cli.main(["register", str(SPEC), "b.pkt.zip", str(tmp_path)]) == 0
    assert got["site_rows"].equals(stub.SITES)
