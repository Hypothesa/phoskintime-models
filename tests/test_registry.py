"""Where registered runs go: private ones under private/models/ (gitignored), public ones under models/.
Stub bundles in a temporary git repository; the library's bundle check is replaced. Nothing here is a fit."""
import json, shutil, subprocess, types
import pytest
from pktmodels import build, licence, register
from pktmodels.util import ROOT
from tests import stub_bundle as stub

KEY, CLOSED = "Synthetic2026_demo", "Closed2026_demo"
SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
MECH = ROOT / "models" / "stat5_pulse.toml"
REAL = {"source": "chronosptm", "emulated": False, "via": "api", "doi": "10.0000/synthetic"}
EMULATED = {"source": "emulated-chronosptm-etl", "emulated": True, "via": "emulated ETL (offline)", "doi": "10.0000/synthetic"}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    from pktmodels.pkt import api as _api; api = _api()
    monkeypatch.setattr(api, "check_bundle", lambda b: types.SimpleNamespace(ok=True, errors=[], warnings=[]))
    root = tmp_path / "repo"; (root / "licences").mkdir(parents=True)
    shutil.copy(ROOT / ".gitignore", root)
    open_rec = (ROOT / "licences" / f"{KEY}.toml").read_text()
    (root / "licences" / f"{KEY}.toml").write_text(open_rec)
    (root / "licences" / f"{CLOSED}.toml").write_text(open_rec.replace('"CC0"', '"AAAS-exclusive"').replace("= true", "= false"))
    git = lambda *a: subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True, text=True).stdout
    git("init", "-q"); git("add", "-A"); git("commit", "-qm", "start")

    def go(visibility="private", key=KEY, ref=REAL, run_id="r1"):
        spec = build.load_run(SPEC); spec["run"].update(study_key=key, id=run_id)
        bundle = stub.write(tmp_path / "stub.pkt.zip", spec); ref = {"author_year": key, "times_min": stub.TIMES, **ref}
        return register.register(bundle, spec, ref, site_rows=stub.SITES, spec_path=SPEC, mechanism_path=MECH, visibility=visibility, root=root)
    return types.SimpleNamespace(root=root, register=go, status=lambda: git("status", "--porcelain"))


def test_private_run_goes_to_private_models_and_leaves_git_clean(repo):
    card = repo.register("private", CLOSED, EMULATED)
    assert card == repo.root / "private" / "models" / CLOSED / "r1" / "RUN_CARD.json" and card.is_file()
    assert repo.status() == "" and not (repo.root / "models").exists() and not (repo.root / "index.json").exists()


def test_public_run_goes_to_models(repo):
    assert repo.register("public") == repo.root / "models" / KEY / "r1" / "RUN_CARD.json"
    assert "models/" in repo.status()


def test_public_refuses_emulated_records_and_closed_licences_and_writes_nothing(repo):
    with pytest.raises(ValueError, match="emulated"):
        repo.register("public", ref=EMULATED)
    with pytest.raises(licence.LicenceError, match="does not allow"):
        repo.register("public", CLOSED)
    assert repo.status() == "" and not (repo.root / "models").exists()


def test_each_place_has_its_own_index_and_verify_covers_both(repo):
    repo.register("private", CLOSED, EMULATED, "p1"); repo.register("public", run_id="o1")
    ids = lambda f: [r["run_id"] for r in json.loads((repo.root / f).read_text())["runs"]]
    assert ids("index.json") == ["o1"] and ids("private/models/index.json") == ["p1"]
    assert register.verify(repo.root) == []
    for d in (f"private/models/{CLOSED}/p1", f"models/{KEY}/o1"):
        (repo.root / d / "run_spec.toml").write_text("changed")
    assert [e for e in register.verify(repo.root) if "run_spec changed" in e and CLOSED in e]
    assert [e for e in register.verify(repo.root) if "run_spec changed" in e and KEY in e]


def test_index_command_rebuilds_both(repo):
    repo.register("private", run_id="p1"); repo.register("public", run_id="o1")
    (repo.root / "index.json").write_text('{"runs": []}'); (repo.root / "private/models/index.json").write_text('{"runs": []}')
    assert len([e for e in register.verify(repo.root) if "out of date" in e]) == 2
    register.update_index(repo.root)
    assert register.verify(repo.root) == []


def test_a_run_id_cannot_be_used_twice_even_across_the_two_places(repo):
    repo.register("private")
    with pytest.raises(FileExistsError, match="immutable"):
        repo.register("public")


def test_verify_flags_a_private_run_that_sits_in_the_tracked_folder(repo):
    card = repo.register("private", CLOSED, EMULATED)
    shutil.move(repo.root / "private" / "models" / CLOSED, repo.root / "models" / CLOSED); register.update_index(repo.root)
    errs = register.verify(repo.root)
    assert any("private run" in e for e in errs)
