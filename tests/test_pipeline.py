import json, shutil
from pathlib import Path
import pandas as pd, pytest
from pktmodels import pack, chronos, fetch, build, register
from pktmodels.util import ROOT

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"
KEY = "Synthetic2026_demo"
ARGS = dict(uniprot="P42229", gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")


@pytest.fixture
def packed(tmp_path):
    return pack.pack(CSV, tmp_path, KEY, "Fig. 1", "D-right", "Invented series", **ARGS)


def test_pack_has_only_measured_values_and_baseline_meta(packed):
    meta = json.loads((packed / "metadata.json").read_text())
    assert meta["baseline_time"] == 0.0 and meta["doi"] == ARGS["doi"]
    raw = pd.read_csv(packed / "data.csv")
    assert list(raw[["UniProt", "Gene", "PTM"]].iloc[0]) == ["P42229", "STAT5A", "pY694"]
    assert len(meta["column_mapping"]) == 5


def test_etl_drops_baseline_and_logs(packed):
    recs = chronos.emulate_etl(packed)
    assert {r["time_value"] for r in recs}.isdisjoint({0.0})      # ChronosPTM drops the baseline column
    assert all(r["residue"] == "Y694" and not r["is_imputed"] for r in recs)


def test_roundtrip_recovers_curated_values(packed):
    meta = json.loads((packed / "metadata.json").read_text())
    ms, t_min, ref = fetch.to_ms(chronos.emulate_etl(packed), meta["baseline_time"])
    assert ms.Psite.iloc[0] == "Y_694" and t_min[0] == 0.0 and t_min[-1] > t_min[1] > 0
    src = pd.read_csv(packed / "curation" / "source_long.csv").sort_values("time_h")
    want = (src.value / src.value.iloc[0]).to_numpy()
    got = ms[[c for c in ms.columns if c.startswith("x")]].iloc[0].to_numpy()
    assert got == pytest.approx(want, rel=1e-9)


def test_imputed_refused():
    recs = [{"gene_name": "G", "residue": "S1", "time_value": 1.0, "time_unit": "hours", "log2fc": 1.0, "is_imputed": True}]
    with pytest.raises(ValueError, match="imputed"):
        fetch.to_ms(recs, 0.0)


def test_minutes_hours_guard():
    recs = [{"gene_name": "G", "residue": "S1", "time_value": 1.0, "time_unit": "minutes", "log2fc": 1.0, "is_imputed": False}]
    with pytest.raises(ValueError, match="time_unit"):
        fetch.to_ms(recs, 0.0)


@pytest.mark.parametrize("bad", ["S_473", "pS473", "473", ""])
def test_residue_format_enforced(bad):
    with pytest.raises(ValueError):
        fetch.residue_to_psite(bad)


def test_build_passes_library_validation(packed, tmp_path):
    from pktmodels.pkt import api as _api; api = _api()
    meta = json.loads((packed / "metadata.json").read_text())
    ms, t_min, _ = fetch.to_ms(chronos.emulate_etl(packed), meta["baseline_time"])
    cfg = build.build_project(build.load_run(ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"), ms, t_min, tmp_path / "proj")
    assert api.validate_inputs(cfg).ok is True


def test_register_refuses_bad_bundle(tmp_path):
    bad = tmp_path / "x.pkt.zip"; bad.write_bytes(b"not a zip")
    with pytest.raises(Exception):
        register.register(bad, build.load_run(ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"), {}, site_rows=None, spec_path=ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml",
                          mechanism_path=ROOT / "models" / "stat5_pulse.toml", root=tmp_path)
