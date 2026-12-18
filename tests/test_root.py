"""Which registry the kit works on: PKT_MODELS_ROOT, then the working folder and its parents, then the clone."""
from pathlib import Path
from pktmodels import util


def _registry(p: Path) -> Path:
    (p / "runs").mkdir(parents=True); (p / "licences").mkdir()
    return p


def test_the_environment_variable_wins(tmp_path):
    reg = _registry(tmp_path / "reg")
    assert util.find_root(tmp_path, {"PKT_MODELS_ROOT": str(tmp_path / "elsewhere")}) == (tmp_path / "elsewhere").resolve()
    assert util.find_root(reg, {"PKT_MODELS_ROOT": str(reg)}) == reg.resolve()


def test_the_nearest_registry_at_or_above_the_working_folder(tmp_path):
    reg = _registry(tmp_path / "reg")
    (reg / "work" / "proj").mkdir(parents=True)
    assert util.find_root(reg / "work" / "proj", {}) == reg.resolve()
    assert util.find_root(reg, {}) == reg.resolve()


def test_outside_any_registry_the_clone_is_used(tmp_path):
    clone = Path(util.__file__).resolve().parents[2]
    assert util.is_registry(clone)
    assert util.find_root(tmp_path, {}) == clone


def test_a_folder_needs_both_runs_and_licences(tmp_path):
    (tmp_path / "runs").mkdir()
    assert not util.is_registry(tmp_path)
