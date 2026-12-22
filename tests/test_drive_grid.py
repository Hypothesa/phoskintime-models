"""The drive scenarios of the run specs: what they change, and that the library's drive curve follows the exponential."""
import numpy as np, pytest
from pktmodels import build
from pktmodels.util import ROOT

SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
TIMES = [0.0, 15.0, 60.0, 120.0, 180.0]
GRID = [0, 5, 10, 15, 30, 60, 120, 180]
SCENARIOS = {"k0p01": 0.01, "k0p02": 0.02, "k0p03": 0.03, "k0p05": 0.05, "k0p1": 0.1, "k0p2": 0.2, "k0p3": 0.3, "k0p5": 0.5,
             "k1p0": 1.0}


@pytest.mark.parametrize("name, k", SCENARIOS.items())
def test_scenario_specs_differ_from_the_linear_spec_only_in_id_and_drive(name, k):
    base, s = build.load_run(SPEC), build.load_run(SPEC.with_name(f"vujanac2026_treg_il2_pulse_{name}.toml"))
    d = s["prescribed"].pop("drive"); base["prescribed"].pop("drive")
    assert d["kind"] == "exp_decay" and d["k_per_min"] == k and "ASSUMPTION" in d["note"] and set(GRID) <= set(d["grid_min"])
    assert s["run"].pop("id") == f"treg_il2_pulse_{name}_v1"; base["run"].pop("id")
    assert s == base and s["fit"]["observation_model"] == "linear_fc_mse"


@pytest.mark.parametrize("name, k", SCENARIOS.items())
def test_library_drive_stays_within_0p01_of_the_exponential(name, k):
    from pktmodels.pkt import kinase_drive; KinaseDrive = kinase_drive()
    d = build.load_run(SPEC.with_name(f"vujanac2026_treg_il2_pulse_{name}.toml"))["prescribed"]["drive"]
    series = build.drive_series(d, TIMES)
    grid, values = np.array(list(series)), np.array(list(series.values()))
    drive = KinaseDrive(grid, np.maximum(values, 1e-6)[None], "hold", 60.0)      # the library floors the drive at 1e-6
    t = np.union1d(np.linspace(0, 20, 2001), np.linspace(20, 180, 1601))
    assert max(abs(drive.evaluate(x)[0] - np.exp(-k * x)) for x in t) < 0.01
