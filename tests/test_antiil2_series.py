"""Primary series: Fig. 1D-right, Tregs + anti-IL-2. Same settings as the first series' scenarios; only key and id differ."""
import pytest
from tests.studykit import mapper
from pktmodels import build, chronos, fetch, licence, pack
from pktmodels.util import ROOT

OLD, NEW = "Vujanac2026_F1Dr_Treg_IL2pulse", "Vujanac2026_F1Dr_Treg_IL2pulse_antiIL2"
SCENARIOS = {"k0p02": 0.02, "k0p05": 0.05, "k0p1": 0.1, "k0p3": 0.3, "k1p0": 1.0}
CSV = ROOT / "private" / "vujanac2026_stat5_timeseries.csv"


def test_licence_record_is_a_byte_identical_copy_and_still_closed():
    a, b = (ROOT / "licences" / f"{k}.toml" for k in (OLD, NEW))
    assert a.read_bytes() == b.read_bytes()
    rec = licence.load(NEW)
    assert rec["license"] == "AAAS-exclusive" and not licence.may_publish_values(rec) and not licence.may_publish_bundle(rec)


@pytest.mark.parametrize("name, k", SCENARIOS.items())
def test_scenario_differs_from_the_first_series_only_in_key_and_run_id(name, k):
    old = build.load_run(ROOT / "runs" / f"vujanac2026_treg_il2_pulse_{name}.toml")
    new = build.load_run(ROOT / "runs" / f"vujanac2026_treg_il2_antiil2_{name}.toml")
    assert (old["run"].pop("study_key"), new["run"].pop("study_key")) == (OLD, NEW)
    old["run"].pop("id"); assert new["run"].pop("id") == f"treg_il2_antiil2_{name}_v1"
    assert new == old
    d = new["prescribed"]["drive"]
    assert d["k_per_min"] == k and "ASSUMPTION" in d["note"]
    assert (new["fit"]["observation_model"], new["fit"]["initial_condition_policy"]) == ("linear_fc_mse", "model_defaults")


def test_run_ids_are_unique():
    ids = [build.load_run(p)["run"]["id"] for p in (ROOT / "runs").glob("*.toml")]
    assert len(ids) == len(set(ids))


@pytest.mark.skipif(not CSV.is_file(), reason="private/ data not present")
def test_pack_holds_the_antibody_series(tmp_path):
    import pandas as pd
    p = pack.pack(CSV, tmp_path, NEW, "Fig. 1", "D-right", "IL-2 pulse Tregs + anti-IL-2", uniprot="P42229", gene="STAT5A",
                  ptm="pY694", doi="10.1126/scisignal.aeb3869", license_id="AAAS-exclusive")
    assert pd.read_csv(p / "curation" / "source_long.csv").neutralizing_antibody_added.tolist() == ["yes"] * 5
    obs, ref, ids = fetch.to_study(chronos.emulate_etl(p), 0.0, mapper=mapper, emulated=True)
    assert ref["times"] == [0.0, 0.25, 1.0, 2.0, 3.0] and ref["emulated"] is True
