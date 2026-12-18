"""phoskintime is imported only in src/pktmodels/pkt.py, so a moved module changes one file (0.7.1 kept no aliases)."""
import re
from pktmodels import pkt
from pktmodels.util import ROOT


def test_only_pkt_imports_phoskintime():
    found = [f"{p.relative_to(ROOT)}:{n}" for p in (ROOT / "src" / "pktmodels").glob("*.py") if p.name != "pkt.py"
             for n, line in enumerate(p.read_text().splitlines(), 1) if re.match(r"\s*(from|import)\s+phoskintime\b", line)]
    assert found == []


def test_the_library_names_the_kit_uses_exist():
    api = pkt.api()
    for name in ("validate_inputs", "problem", "run", "read_results", "simulate", "make_bundle", "check_bundle",
                 "write_example", "load_config"):
        assert callable(getattr(api, name)), name
    assert pkt.shipped_file("priors_lognormal.toml").is_file()
    assert pkt.config_text("seed = 1\n", {"seed": 2}) == "seed = 2\n"
    assert hasattr(pkt.kinase_drive(), "evaluate")
