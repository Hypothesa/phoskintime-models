"""The run folder: <dir>/.run/pktmodels/<run id>/, made when a file is first written, ignored by git by itself."""
import os, subprocess, sys, types
from pathlib import Path

import pytest

from pktmodels import runs
from pktmodels.runs import Run, stem


def test_base_dir_is_the_env_then_the_script_then_cwd(monkeypatch, tmp_path):
    assert runs.base_dir() == tmp_path
    monkeypatch.delenv("PKTMODELS_RUN_DIR")
    main = types.ModuleType("__main__")
    main.__file__ = str(tmp_path / "s" / "x.py")
    monkeypatch.setitem(sys.modules, "__main__", main)
    assert runs.base_dir() == tmp_path / "s"
    del main.__file__
    monkeypatch.chdir(tmp_path)
    assert runs.base_dir() == tmp_path


def test_nothing_is_made_until_a_file_is_written(tmp_path):
    r = Run(tmp_path)
    assert not (tmp_path / ".run").exists() and not r.made
    r.path("a.txt").write_text("x")
    assert r.made and (r.folder / "a.txt").is_file()


def test_the_run_folder_ignores_itself_in_git(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    Run(tmp_path).path("a/b.txt").write_text("x")
    (tmp_path / ".run" / "keep.run.xml").write_text("x")          # PyCharm's shared run configuration
    status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=tmp_path,
                            capture_output=True, text=True, check=True).stdout
    assert ".run/keep.run.xml" in status and "pktmodels" not in status
    assert (tmp_path / ".run/pktmodels/.gitignore").read_text() == "*\n"


def test_latest_points_at_the_newest_run(tmp_path):
    a, b = Run(tmp_path).folder, Run(tmp_path).folder
    assert a != b and b.name.startswith(a.name[:10])
    assert (tmp_path / ".run/pktmodels/latest").resolve() == b


def test_relative_paths_go_under_the_run_and_absolute_ones_stay(tmp_path):
    r = Run(tmp_path)
    assert r.path("x/y.md") == r.folder / "x/y.md" and (r.folder / "x").is_dir()
    assert r.path(tmp_path / "z" / "z.md") == tmp_path / "z" / "z.md" and (tmp_path / "z").is_dir()


def test_stem_makes_any_name_a_file_name():
    assert stem("series changing (q_mod_f <= 0.05)") == "series_changing_q_mod_f_0_05"
    assert stem("regulators of STAT5A Y694") == "regulators_of_stat5a_y694"
    assert stem("") == "result" and len(stem("x" * 200)) == 60


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes anywhere")
def test_an_unwritable_run_dir_names_the_folder_and_the_variable(tmp_path):
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0o500)
    try:
        with pytest.raises(PermissionError) as got:
            Run(locked).folder
        assert str(locked) in str(got.value) and "PKTMODELS_RUN_DIR" in str(got.value)
    finally:
        locked.chmod(0o700)
