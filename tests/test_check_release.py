"""tools/check_release.py: a release passes only with one version everywhere, a dated changelog, notes and an index pin."""
import importlib.util, json, shutil
import pytest
from pktmodels.util import ROOT

spec = importlib.util.spec_from_file_location("check_release", ROOT / "tools" / "check_release.py")
cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
VERSION = cr.tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]     # the release being made
TAG = f"v{VERSION}"

LOCK = '''version = 1

[[package]]
name = "phoskintime"
version = "0.7.1"
source = { registry = "https://pypi.org/simple" }
'''


@pytest.fixture
def good(tmp_path):
    """A copy of the release files of this repository, as they must be on the day of its version's tag."""
    for f in ("pyproject.toml", "CITATION.cff", ".zenodo.json", "CHANGELOG.md"):
        shutil.copy(ROOT / f, tmp_path / f)
    (tmp_path / "src" / "pktmodels").mkdir(parents=True)
    shutil.copy(ROOT / "src" / "pktmodels" / "__init__.py", tmp_path / "src" / "pktmodels")
    (tmp_path / "release-notes").mkdir(); shutil.copy(ROOT / "release-notes" / f"{TAG}.md", tmp_path / "release-notes")
    py = (tmp_path / "pyproject.toml").read_text()
    dep = next(line for line in py.splitlines() if line.startswith("dependencies"))
    (tmp_path / "pyproject.toml").write_text(py.replace(dep, 'dependencies = ["phoskintime==0.7.1", "pandas"]'))
    ch = tmp_path / "CHANGELOG.md"
    if "RELEASE-DATE" in ch.read_text():  # not dated yet: date the copy (once dated, the repository's own date is used)
        ch.write_text(ch.read_text().replace("RELEASE-DATE", "2027-01-15"))
        cff = tmp_path / "CITATION.cff"; cff.write_text(cff.read_text() + "date-released: 2027-01-15\n")
    (tmp_path / "uv.lock").write_text(LOCK)
    return tmp_path


def test_the_release_files_pass_once_dated_and_pinned(good):
    assert cr.problems(TAG, good) == []
    assert cr.main([TAG, str(good)]) == 0


def test_the_repository_dependencies_are_releasable():
    """phoskintime is pinned exactly and locked from PyPI; the only thing left before a tag may be the release date."""
    found = cr.problems(TAG, ROOT)
    assert all("RELEASE-DATE" in p or "date" in p for p in found), found


@pytest.mark.parametrize("tag", ["0.1.0", "v0.1", "v0.1.0-rc1"])
def test_a_tag_that_is_not_vxyz_is_refused(good, tag):
    assert cr.problems(tag, good) == [f"tag {tag!r} is not vX.Y.Z"]


def test_another_version_anywhere_is_refused(good):
    z = good / ".zenodo.json"; d = json.loads(z.read_text()); d["version"] = "0.0.9"; z.write_text(json.dumps(d))
    assert cr.problems(TAG, good) == [f".zenodo.json has version '0.0.9', the tag '{VERSION}'"]
    assert any(f"pyproject.toml has version '{VERSION}', the tag '9.9.9'" == p for p in cr.problems("v9.9.9", good))


def test_citation_date_must_match_the_changelog(good):
    import re
    date = re.search(rf"^## \[{re.escape(VERSION)}\] - (\S+)$", (good / "CHANGELOG.md").read_text(), re.M).group(1)
    cff = good / "CITATION.cff"
    cff.write_text(re.sub(r"^date-released: .*$", "date-released: 1999-01-01", cff.read_text(), flags=re.M))
    assert cr.problems(TAG, good) == [f"CITATION.cff has date-released '1999-01-01', CHANGELOG.md '{date}'"]


def test_missing_or_unfinished_notes_are_refused(good):
    notes = good / "release-notes" / f"{TAG}.md"
    notes.write_text(notes.read_text() + "\nTODO: write this\n")
    assert cr.problems(TAG, good) == [f"release-notes/{TAG}.md still has ['TODO']"]
    notes.unlink()
    assert cr.problems(TAG, good) == [f"release-notes/{TAG}.md is missing or empty"]


@pytest.mark.parametrize("dep, why", [("phoskintime>=0.7", "pinned exactly"), ("phoskintime==0.7.2", "uv.lock has phoskintime 0.7.1")])
def test_phoskintime_pinned_exactly_and_as_locked(good, dep, why):
    py = good / "pyproject.toml"; py.write_text(py.read_text().replace("phoskintime==0.7.1", dep))
    assert why in " | ".join(cr.problems(TAG, good))


def test_a_git_lock_entry_is_refused(good):
    (good / "uv.lock").write_text(LOCK.replace('registry = "https://pypi.org/simple"', 'git = "https://github.com/x/y"'))
    assert "does not take phoskintime from a package index" in " | ".join(cr.problems(TAG, good))
