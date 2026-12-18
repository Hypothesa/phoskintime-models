"""tools/check_release.py: a release passes only with one version everywhere, a dated changelog, notes and an index pin."""
import importlib.util, json, shutil
import pytest
from pktmodels.util import ROOT

spec = importlib.util.spec_from_file_location("check_release", ROOT / "tools" / "check_release.py")
cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)

LOCK = '''version = 1

[[package]]
name = "phoskintime"
version = "0.7.1"
source = { registry = "https://pypi.org/simple" }
'''


@pytest.fixture
def good(tmp_path):
    """A copy of the release files of this repository, as they must be on the day of a 0.1.0 tag."""
    for f in ("pyproject.toml", "CITATION.cff", ".zenodo.json", "CHANGELOG.md"):
        shutil.copy(ROOT / f, tmp_path / f)
    (tmp_path / "src" / "pktmodels").mkdir(parents=True)
    shutil.copy(ROOT / "src" / "pktmodels" / "__init__.py", tmp_path / "src" / "pktmodels")
    (tmp_path / "release-notes").mkdir(); shutil.copy(ROOT / "release-notes" / "v0.1.0.md", tmp_path / "release-notes")
    py = (tmp_path / "pyproject.toml").read_text()
    dep = next(line for line in py.splitlines() if line.startswith("dependencies"))
    (tmp_path / "pyproject.toml").write_text(py.replace(dep, 'dependencies = ["phoskintime==0.7.1", "pandas"]'))
    ch = tmp_path / "CHANGELOG.md"; ch.write_text(ch.read_text().replace("RELEASE-DATE", "2027-01-15"))
    cff = tmp_path / "CITATION.cff"; cff.write_text(cff.read_text() + "date-released: 2027-01-15\n")
    (tmp_path / "uv.lock").write_text(LOCK)
    return tmp_path


def test_the_release_files_pass_once_dated_and_pinned(good):
    assert cr.problems("v0.1.0", good) == []
    assert cr.main(["v0.1.0", str(good)]) == 0


def test_the_repository_today_is_not_releasable():
    """The date is not set and phoskintime comes from a git commit: both must stop a release."""
    found = " | ".join(cr.problems("v0.1.0", ROOT))
    assert "RELEASE-DATE" in found and "not from a package index" in found and "pinned exactly" in found


@pytest.mark.parametrize("tag", ["0.1.0", "v0.1", "v0.1.0-rc1"])
def test_a_tag_that_is_not_vxyz_is_refused(good, tag):
    assert cr.problems(tag, good) == [f"tag {tag!r} is not vX.Y.Z"]


def test_another_version_anywhere_is_refused(good):
    z = good / ".zenodo.json"; d = json.loads(z.read_text()); d["version"] = "0.0.9"; z.write_text(json.dumps(d))
    assert cr.problems("v0.1.0", good) == [".zenodo.json has version '0.0.9', the tag '0.1.0'"]
    assert any("pyproject.toml has version '0.1.0', the tag '0.2.0'" == p for p in cr.problems("v0.2.0", good))


def test_citation_date_must_match_the_changelog(good):
    cff = good / "CITATION.cff"; cff.write_text(cff.read_text().replace("2027-01-15", "2027-01-16"))
    assert cr.problems("v0.1.0", good) == ["CITATION.cff has date-released '2027-01-16', CHANGELOG.md '2027-01-15'"]


def test_missing_or_unfinished_notes_are_refused(good):
    notes = good / "release-notes" / "v0.1.0.md"
    notes.write_text(notes.read_text() + "\nTODO: write this\n")
    assert cr.problems("v0.1.0", good) == ["release-notes/v0.1.0.md still has ['TODO']"]
    notes.unlink()
    assert cr.problems("v0.1.0", good) == ["release-notes/v0.1.0.md is missing or empty"]


@pytest.mark.parametrize("dep, why", [("phoskintime>=0.7", "pinned exactly"), ("phoskintime==0.7.2", "uv.lock has phoskintime 0.7.1")])
def test_phoskintime_pinned_exactly_and_as_locked(good, dep, why):
    py = good / "pyproject.toml"; py.write_text(py.read_text().replace("phoskintime==0.7.1", dep))
    assert why in " | ".join(cr.problems("v0.1.0", good))


def test_a_git_lock_entry_is_refused(good):
    (good / "uv.lock").write_text(LOCK.replace('registry = "https://pypi.org/simple"', 'git = "https://github.com/x/y"'))
    assert "does not take phoskintime from a package index" in " | ".join(cr.problems("v0.1.0", good))
