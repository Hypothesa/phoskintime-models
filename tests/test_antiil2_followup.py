"""Follow-up of the anti-IL-2 series: three more drive scenarios, and low/high baseline SCENARIOS (not measurements)."""
import numpy as np, pandas as pd, pytest
from pktmodels import build, licence
from pktmodels.util import ROOT

KEY = "Vujanac2026_F1Dr_Treg_IL2pulse_antiIL2"
RUNS = ROOT / "runs"
NEW_K = {"k0p0175": 0.0175, "k0p03": 0.03, "k0p075": 0.075}
BASELINES = {"blo": ("low", -1), "bhi": ("high", 1)}
SCN = ROOT / "private" / "scenarios"
CSV = ROOT / "private" / "vujanac2026_stat5_timeseries.csv"


def _spec(name):
    return build.load_run(RUNS / f"vujanac2026_treg_il2_antiil2_{name}.toml")


@pytest.mark.parametrize("name, k", NEW_K.items())
def test_new_k_differs_from_k0p1_only_in_id_k_and_note(name, k):
    ref, s = _spec("k0p1"), _spec(name)
    ref["run"].pop("id"); assert s["run"].pop("id") == f"treg_il2_antiil2_{name}_v1"
    a, b = ref["prescribed"]["drive"], s["prescribed"]["drive"]
    assert b.pop("k_per_min") == k and "ASSUMPTION" in b["note"] and f"k = {k:g} " in b.pop("note")
    a.pop("k_per_min"); a.pop("note")
    assert s == ref


@pytest.mark.parametrize("name, k", NEW_K.items())
def test_new_k_drive_stays_within_0p01_of_the_exponential(name, k):
    from pktmodels.pkt import kinase_drive; KinaseDrive = kinase_drive()
    series = build.drive_series(_spec(name)["prescribed"]["drive"], [0.0, 15.0, 60.0, 120.0, 180.0])
    grid, v = np.array(list(series)), np.array(list(series.values()))
    drive = KinaseDrive(grid, np.maximum(v, 1e-6)[None], "hold", 60.0)
    assert max(abs(drive.evaluate(x)[0] - np.exp(-k * x)) for x in np.linspace(0, 180, 3601)) < 0.01


@pytest.mark.parametrize("k", ["k0p02", "k0p1"])
@pytest.mark.parametrize("tag", BASELINES)
def test_baseline_scenario_differs_only_in_key_and_id_and_says_so(tag, k):
    ref, s = _spec(k), _spec(f"{tag}_{k}")
    key = f"{KEY}_SCENARIO_baseline_{BASELINES[tag][0]}"
    assert s["run"].pop("study_key") == key and s["run"].pop("id") == f"treg_il2_antiil2_{tag}_{k}_v1"
    ref["run"].pop("study_key"); ref["run"].pop("id")
    assert s == ref
    assert "BASELINE SCENARIO, NOT A MEASUREMENT" in (RUNS / f"vujanac2026_treg_il2_antiil2_{tag}_{k}.toml").read_text()
    assert (ROOT / "licences" / f"{key}.toml").read_bytes() == (ROOT / "licences" / f"{KEY}.toml").read_bytes()
    assert not licence.may_publish_values(licence.load(key))


@pytest.mark.skipif(not CSV.is_file(), reason="private/ data not present")
@pytest.mark.parametrize("tag", BASELINES)
def test_scenario_copy_changes_only_the_t0_value_and_is_labelled(tag):
    src = pd.read_csv(CSV)
    src = src[(src.source_figure == "Fig. 1") & (src.source_panel == "D-right") & (src.series_label == "IL-2 pulse Tregs + anti-IL-2")].reset_index(drop=True)
    s = pd.read_csv(SCN / tag / "series_SCENARIO.csv")
    assert s.value[1:].tolist() == src.value[1:].tolist()
    assert s.value[0] == src.value[0] + BASELINES[tag][1] * src.digitization_uncertainty_abs[0]
    text = lambda c: c.astype(object).where(c.notna(), "").astype(str).tolist()      # an all-empty column changes dtype
    changed = {c for c in src if text(s[c]) != text(src[c])}
    assert changed == {"value", "series_label", "data_origin"}
    assert s.series_label.str.startswith("SCENARIO, NOT A MEASUREMENT").all() and s.data_origin.str.startswith("SCENARIO").all()
    rows = pd.read_csv(SCN / tag / "fetched" / "site_rows.csv")
    assert rows[[f"x{i}" for i in range(1, 6)]].iloc[0].tolist() == pytest.approx((s.value / s.value[0]).tolist(), rel=1e-9)
