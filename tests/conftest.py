"""Every test: saves go to its own tmp folder (`PKTMODELS_RUN_DIR`), and nothing is shown (`PKTMODELS_SHOW=0`). The
tests of showing set `PKTMODELS_SHOW`, and delete `CI`, themselves."""
import pytest


@pytest.fixture(autouse=True)
def _run_dir_and_no_showing(monkeypatch, tmp_path):
    monkeypatch.setenv("PKTMODELS_RUN_DIR", str(tmp_path))
    monkeypatch.setenv("PKTMODELS_SHOW", "0")
