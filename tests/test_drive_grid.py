"""[prescribed.drive] grid_min: extra drive times for exp_decay. Only the drive gets values there; data rows stay blank."""
import copy, tomllib
import numpy as np, pandas as pd, pytest
from pktmodels import build
from pktmodels.util import ROOT

SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
TIMES = [0.0, 15.0, 60.0, 120.0, 180.0]
SITES = pd.DataFrame([{"GeneID": "STAT5A", "Psite": "Y_694", "x1": 1.0, "x2": 5.0, "x3": 4.0, "x4": 3.0, "x5": 2.0}])  # invented
GRID = [0, 5, 10, 15, 30, 60, 120, 180]
SCENARIOS = {"k0p01": 0.01, "k0p02": 0.02, "k0p03": 0.03, "k0p05": 0.05, "k0p1": 0.1, "k0p2": 0.2, "k0p3": 0.3, "k0p5": 0.5,
             "k1p0": 1.0}


def _build(tmp_path, monkeypatch, name, **drive):
    spec = copy.deepcopy(build.load_run(SPEC)); spec["prescribed"]["drive"].update(drive)
    cwd = tmp_path / name; cwd.mkdir(); monkeypatch.chdir(cwd)
    build.build_project(spec, SITES, TIMES, "proj")
    return cwd / "proj"


def _ms(p):
    return pd.read_csv(p / "data" / "ms.csv", keep_default_na=True)


def _files(p):
    return {str(f.relative_to(p)): f.read_bytes() for f in p.rglob("*") if f.is_file()}


def test_grid_equal_to_the_measured_times_changes_nothing(tmp_path, monkeypatch):
    assert _files(_build(tmp_path, monkeypatch, "a")) == _files(_build(tmp_path, monkeypatch, "b", grid_min=[0, 15, 60, 120, 180]))


@pytest.mark.parametrize("grid", [GRID, [5, 10, 30], [30, 5, 10, 5]])
def test_merged_grid_and_rows(tmp_path, monkeypatch, grid):
    p = _build(tmp_path, monkeypatch, "g", grid_min=grid, k_per_min=0.05)
    tp = tomllib.loads((p / "config.toml").read_text())["networkmodel"]["timepoints"]
    assert tp["protein"] == [float(t) for t in GRID] and tp["phospho_protein"] == TIMES
    ms = _ms(p); x = ms[[f"x{i + 1}" for i in range(8)]].to_numpy(float)
    measured = np.isin(GRID, TIMES)
    pool, drive, site = x
    assert ms.GeneID.tolist() == ["STAT5A", "IL2R", "STAT5A"] and ms.Psite.isna().tolist() == [True, True, False]
    assert drive == pytest.approx(np.exp(-0.05 * np.array(GRID)), rel=1e-12)      # no blank: the library reads one as 1
    assert pool[measured].tolist() == [1.0] * 5 and np.isnan(pool[~measured]).all()
    assert site[measured].tolist() == [1.0, 5.0, 4.0, 3.0, 2.0] and np.isnan(site[~measured]).all()


@pytest.mark.parametrize("drive, message", [
    ({"grid_min": [-1, 5]}, "grid_min"), ({"grid_min": [5, 181]}, "grid_min"), ({"grid_min": [5, float("nan")]}, "grid_min"),
    ({"k_per_min": 0}, "k_per_min"), ({"k_per_min": -0.02}, "k_per_min"), ({"k_per_min": float("nan")}, "k_per_min")])
def test_bad_drive_is_refused_and_nothing_is_written(tmp_path, monkeypatch, drive, message):
    with pytest.raises(ValueError, match=rf"\[prescribed\.drive\] {message}"):
        _build(tmp_path, monkeypatch, "bad", **drive)
    assert not (tmp_path / "bad" / "proj").exists()


def test_finer_project_passes_library_validation(tmp_path, monkeypatch):
    from pktmodels.pkt import api as _api; api = _api()
    r = api.validate_inputs(_build(tmp_path, monkeypatch, "v", grid_min=GRID) / "config.toml")
    assert r.ok is True, r.errors
    assert r.counts["ms"]["phospho_values"] == 5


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
    grid, values = build.drive_series(d, TIMES)
    drive = KinaseDrive(grid, np.maximum(values, 1e-6)[None], "hold", 60.0)      # the library floors the drive at 1e-6
    t = np.union1d(np.linspace(0, 20, 2001), np.linspace(20, 180, 1601))
    assert max(abs(drive.evaluate(x)[0] - np.exp(-k * x)) for x in t) < 0.01
