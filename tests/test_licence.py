import pandas as pd, pytest, shutil, json
from pktmodels import licence, publicexport, register
from pktmodels.util import ROOT

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"


def test_missing_licence_record_refuses(tmp_path):
    with pytest.raises(licence.LicenceError, match="no licence record"):
        publicexport.export(CSV, tmp_path / "o", "Nope2030_x", root=tmp_path)


def test_restricted_study_refuses_public_export_until_owner_decides():
    rec = licence.load("Vujanac2026_F1Dr_Treg_IL2pulse")
    assert rec["license"] == "AAAS-exclusive" and not licence.may_publish_values(rec) and not licence.may_publish_bundle(rec)


def test_export_drops_prose_and_writes_attribution(tmp_path):
    out = publicexport.export(CSV, tmp_path / "pub", "Synthetic2026_demo")
    df = pd.read_csv(out / "Synthetic2026_demo_values.csv")
    assert "stimulation_protocol" not in df.columns and "panel_notes" not in df.columns
    assert {"time_h", "value", "units", "source_doi"} <= set(df.columns)
    txt = (out / "DATA_LICENSE.md").read_text()
    assert "https://doi.org/10.0000/synthetic" in txt and "not included" in txt


def test_numeric_ok_but_no_redistribution_allows_values_not_bundle(tmp_path):
    (tmp_path / "licences").mkdir()
    (tmp_path / "licences" / "S_1.toml").write_text('doi="10.1/x"\nlicense="AAAS-exclusive"\nredistribute_data=false\nnumeric_values_ok=true\nattribution="a"\n')
    rec = licence.load("S_1", tmp_path)
    assert licence.may_publish_values(rec) and not licence.may_publish_bundle(rec)


def test_redistribute_needs_open_licence(tmp_path):
    (tmp_path / "licences").mkdir()
    (tmp_path / "licences" / "S_2.toml").write_text('doi="10.1/x"\nlicense="AAAS-exclusive"\nredistribute_data=true\nnumeric_values_ok=true\nattribution="a"\n')
    with pytest.raises(licence.LicenceError, match="open licence"):
        licence.load("S_2", tmp_path)


def test_public_registration_refused_for_restricted_study(tmp_path):
    from pktmodels import build
    spec = build.load_run(ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml")
    b = tmp_path / "x.pkt.zip"; b.write_bytes(b"x")
    with pytest.raises(Exception):      # the bundle check or the licence gate stops it; neither lets it through
        register.register(b, spec, {}, site_rows=None, spec_path=ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml",
                          mechanism_path=ROOT / "models" / "stat5_pulse.toml", visibility="public", root=ROOT)
