"""tools/check_public_safe.py on throwaway git repositories. Invented content only."""
import shutil, subprocess, sys
from pathlib import Path
import pytest
from pktmodels.util import ROOT

GUARD = ROOT / "tools" / "check_public_safe.py"
OPEN = 'doi = "10.0000/x"\nlicense = "CC0"\nredistribute_data = true\nnumeric_values_ok = true\nattribution = "invented"\n'
CLOSED = OPEN.replace('"CC0"', '"AAAS-exclusive"').replace("= true", "= false")


@pytest.fixture
def repo(tmp_path):
    for d in ("tools", "src/pktmodels"):
        (tmp_path / d).mkdir(parents=True)
    shutil.copy(GUARD, tmp_path / "tools")
    for f in ("__init__.py", "licence.py", "util.py"):
        shutil.copy(ROOT / "src" / "pktmodels" / f, tmp_path / "src" / "pktmodels")
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True)
    git("init", "-q"); git("add", "-A")

    def check(**files):
        for name, text in files.items():
            p = tmp_path / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); git("add", "-f", name)
        return subprocess.run([sys.executable, str(tmp_path / "tools" / "check_public_safe.py")], capture_output=True, text=True)
    check.root = tmp_path
    return check


def test_clean_repository_passes(repo):
    r = repo(**{"docs/a.md": "x", ".env.example": "KEY=", "models/mechanism.toml": "x", "models/.gitkeep": ""})
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.parametrize("path", ["private/a.csv", "sub/private/a.txt", "fetched/site_rows.csv", "fetched_x/a.json", "t.xlsx", "T.XLS", "d.dump",
                                  "d.sql", "d.sql.gz", ".env", "app/.env", ".env.local", "k.pem", "k.key", "paper.pdf", "run.pkt.zip"])
def test_unsafe_path_fails_and_is_named(repo, path):
    r = repo(**{path: "x"})
    assert r.returncode == 1 and path in r.stdout


def test_untracked_files_are_not_checked(repo):
    (repo.root / "private").mkdir(); (repo.root / "private" / "a.csv").write_text("x")
    assert repo().returncode == 0


def test_pdf_passes_only_when_allowlisted(repo):
    allow = "# reviewed\ndocs/ours.pdf\n"
    assert repo(**{"docs/ours.pdf": "x", "tools/public_safe_allowlist.txt": allow}).returncode == 0
    r = repo(**{"docs/other.pdf": "x"})
    assert r.returncode == 1 and "docs/other.pdf" in r.stdout and "ours.pdf" not in r.stdout


def test_allowlist_covers_pdfs_only(repo):
    assert repo(**{"private/a.csv": "x", "tools/public_safe_allowlist.txt": "private/a.csv\n"}).returncode == 1


def test_models_need_a_licence_that_allows_redistribution(repo):
    run = "models/Study_A/r1/RUN_CARD.json"
    r = repo(**{run: "{}"}); assert r.returncode == 1 and "Study_A" in r.stdout and "no licence record" in r.stdout
    r = repo(**{"licences/Study_A.toml": CLOSED}); assert r.returncode == 1 and "does not allow" in r.stdout
    r = repo(**{"licences/Study_A.toml": OPEN, "models/Study_A/r1/b.pkt.zip": "x"}); assert r.returncode == 0, r.stdout


def test_this_repository_passes():
    r = subprocess.run([sys.executable, str(GUARD)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
