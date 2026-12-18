"""What a public registration needs beyond an open licence: attribution, stated changes, API records, no local paths; and a
measured drive taken from its own study. Stub bundles and invented numbers; nothing here is a fit."""
import copy, json, shutil, types
import numpy as np, pandas as pd, pytest
from pktmodels import build, cli, licence, register
from pktmodels.util import ROOT
from tests import stub_bundle as stub

KEY, DRIVE = "Synthetic2026_demo", "Synthetic2026_drive"
SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
MECH = ROOT / "models" / "stat5_pulse.toml"
REF = {"source": "chronosptm", "emulated": False, "via": "api", "doi": "10.0000/synthetic", "author_year": KEY, "times_min": stub.TIMES,
       "data_origin": "invented"}
DRIVE_TIMES = [0.0, 5.0, 15.0, 60.0, 120.0, 180.0, 240.0]
DRIVE_REF = {**REF, "author_year": DRIVE, "times_min": DRIVE_TIMES}
DRIVE_ROWS = stub.rows(1.0, 9.0, 8.0, 4.0, 2.0, 1.5, 1.2, gene="JAK1", psite="Y_1034")
RECORD = 'doi = "10.0000/{n}"\nlicense = "{lic}"\nredistribute_data = {ok}\nnumeric_values_ok = false\nattribution = "{att}"\n'


def measured(spec):
    spec = copy.deepcopy(spec)
    spec["prescribed"]["drive"] = {"kind": "measured", "study_key": DRIVE, "gene": "JAK1", "site": "Y_1034", "note": "invented"}
    return spec


@pytest.fixture
def reg(tmp_path, monkeypatch):
    from pktmodels.pkt import api as _api; api = _api()
    monkeypatch.setattr(api, "check_bundle", lambda b: types.SimpleNamespace(ok=True, errors=[], warnings=[]))
    root = tmp_path / "root"; (root / "licences").mkdir(parents=True)
    spec = build.load_run(SPEC); spec["run"].update(study_key=KEY, id="r1")

    def record(key, n="series", lic="CC-BY-4.0", ok="true", att="Doe et al. (invented), CC BY 4.0."):
        (root / "licences" / f"{key}.toml").write_text(RECORD.format(n=n, lic=lic, ok=ok, att=att))
    record(KEY); record(DRIVE, "drive", att="Roe et al. (invented), CC BY 4.0.")

    def go(visibility="public", ref=REF, drive=None, spec_=None, folder="/somewhere"):
        s = spec_ or (measured(spec) if drive else spec)
        b = stub.write(tmp_path / "b.pkt.zip", s, drive_data=drive, folder=folder)
        return register.register(b, s, ref, site_rows=stub.SITES, spec_path=SPEC, mechanism_path=MECH, visibility=visibility,
                                 root=root, drive_data=drive)

    def refused(error, match, **kw):
        with pytest.raises(error, match=match):
            go(**kw)
        assert not (root / "models").exists() and not (root / "private").exists()
    return types.SimpleNamespace(go=go, refused=refused, record=record, root=root)


def test_public_run_carries_attribution_licence_link_and_changes(reg):
    card = reg.go(); d = json.loads(card.read_text()); text = (card.parent / "DATA_LICENSE.md").read_text()
    assert d["licence"]["attribution"] == "Doe et al. (invented), CC BY 4.0." and "fold change" in d["data_changes"]
    for part in (d["licence"]["attribution"], "https://doi.org/10.0000/series", "https://creativecommons.org/licenses/by/4.0/",
                 d["data_changes"], "Origin of the values: invented"):
        assert part in text
    assert register.verify(reg.root) == []


def test_private_run_has_the_attribution_on_the_card_but_no_licence_file(reg):
    card = reg.go("private")
    assert json.loads(card.read_text())["licence"]["attribution"] and not (card.parent / "DATA_LICENSE.md").exists()


@pytest.mark.parametrize("change", [{"att": " "}, {"n": "", "att": ""}])
def test_public_without_attribution_is_refused(reg, change):
    reg.record(KEY, **change)
    reg.refused(licence.LicenceError, "attribution sentence")


def test_verify_flags_a_changed_or_missing_licence_file_and_a_missing_attribution(reg):
    card = reg.go(); f = card.parent / "DATA_LICENSE.md"
    f.write_text("changed"); assert any("DATA_LICENSE.md missing or changed" in e for e in register.verify(reg.root))
    f.unlink(); assert any("DATA_LICENSE.md missing or changed" in e for e in register.verify(reg.root))
    d = json.loads(card.read_text()); d["licence"]["attribution"] = ""; card.write_text(json.dumps(d))
    assert any("without an attribution" in e for e in register.verify(reg.root))


@pytest.mark.parametrize("folder", ["/home/someone/work", "/Users/someone/work", "C:\\Users\\someone\\work", "/root/work"])
def test_public_bundle_that_names_a_home_folder_is_refused_but_private_is_not(reg, folder):
    reg.refused(ValueError, "home folder in provenance/metadata.json", folder=folder)
    assert reg.go("private", folder=folder).is_file()


@pytest.mark.parametrize("ref", [{"via": "records file"}, {"via": None}, {"source": None}])
def test_public_needs_records_read_from_the_api(reg, ref):
    reg.refused(ValueError, "not fetched from the ChronosPTM API", ref={**REF, **ref})


# --- measured drive ---

def test_measured_drive_is_used_at_its_own_times_and_never_filled(reg):
    ms, grid = build.input_table(measured(build.load_run(SPEC)), stub.SITES, stub.TIMES, (DRIVE_ROWS, DRIVE_REF))
    assert grid.tolist() == [0.0, 5.0, 15.0, 60.0, 120.0, 180.0]             # 240 min is after the last data point
    x = ms[[f"x{i + 1}" for i in range(6)]].to_numpy(float)
    assert x[1].tolist() == [1.0, 9.0, 8.0, 4.0, 2.0, 1.5]                   # the drive, no blank
    assert np.isnan(x[2][1]) and x[2][[0, 2, 3, 4, 5]].tolist() == [1.0, 5.0, 4.0, 3.0, 2.0]


@pytest.mark.parametrize("rows,times,match", [
    (stub.rows(1.0, 9.0, 4.0, 2.0, gene="JAK1", psite="Y_1034"), [0.0, 15.0, 60.0, 180.0], r"not measured at \[120.0\] min"),
    (stub.rows(1.0, 9.0, 4.0, 2.0, 1.5, gene="JAK1", psite="Y_1034"), [5.0, 15.0, 60.0, 120.0, 180.0], "starts at 5 min"),
    (stub.rows(1.0, 9.0, float("nan"), 2.0, 1.5, gene="JAK1", psite="Y_1034"), stub.TIMES, "above 0"),
    (stub.rows(1.0, 9.0, 0.0, 2.0, 1.5, gene="JAK1", psite="Y_1034"), stub.TIMES, "above 0"),
    (stub.rows(1.0, 9.0, 4.0, 2.0, 1.5, gene="JAK2", psite="Y_1007"), stub.TIMES, "0 rows for JAK1 Y_1034")])
def test_unusable_measured_drive_is_refused(rows, times, match):
    with pytest.raises(ValueError, match=match):
        build.input_table(measured(build.load_run(SPEC)), stub.SITES, stub.TIMES, (rows, {**DRIVE_REF, "times_min": times}))


def test_measured_drive_takes_no_assumed_parameters():
    s = measured(build.load_run(SPEC)); s["prescribed"]["drive"]["k_per_min"] = 0.1
    with pytest.raises(ValueError, match="takes no k_per_min"):
        build.input_table(s, stub.SITES, stub.TIMES, (DRIVE_ROWS, DRIVE_REF))


def _folder(path, ref, rows):
    path.mkdir(); (path / "data_ref.json").write_text(json.dumps(ref)); rows.to_csv(path / "site_rows.csv", index=False)
    return path


def test_drive_folder_must_fit_the_spec(tmp_path):
    spec = build.load_run(SPEC); f = _folder(tmp_path / "d", DRIVE_REF, DRIVE_ROWS); other = _folder(tmp_path / "o", REF, DRIVE_ROWS)
    assert build.load_drive(spec, None) is None and build.load_drive(measured(spec), f)[1] == DRIVE_REF
    for s, d, match in ((spec, f, "--drive is only for"), (measured(spec), None, "needs its own fetched folder"), (measured(spec), other, "study_key is")):
        with pytest.raises(ValueError, match=match):
            build.load_drive(s, d)


def test_cli_builds_a_project_with_a_measured_drive_that_the_library_accepts(tmp_path, monkeypatch):
    from pktmodels.pkt import api as _api; api = _api()
    monkeypatch.setattr(build, "load_run", lambda p, real=build.load_run: measured(real(p)))
    data = _folder(tmp_path / "s", REF, stub.SITES); drive = _folder(tmp_path / "d", DRIVE_REF, DRIVE_ROWS)
    assert cli.main(["build", str(SPEC), str(data), "--drive", str(drive), "--out", str(tmp_path / "proj")]) == 0
    r = api.validate_inputs(tmp_path / "proj" / "config.toml")
    assert r.ok, r.errors


def test_public_run_with_a_measured_drive_names_both_studies(reg):
    card = reg.go(drive=(DRIVE_ROWS, DRIVE_REF)); d = json.loads(card.read_text()); text = (card.parent / "DATA_LICENSE.md").read_text()
    assert d["drive_assumption"]["statement"].startswith("measured, read from ChronosPTM") and "is assumed" in d["drive_assumption"]["statement"]
    assert d["drive_data"]["study_key"] == DRIVE and d["drive_data"]["licence"]["doi"] == "10.0000/drive"
    assert "Doe et al." in text and "Roe et al." in text and register.verify(reg.root) == []
    d["drive_data"]["licence"]["redistribute_data"] = False; card.write_text(json.dumps(d))
    assert any("licence of the measured drive" in e for e in register.verify(reg.root))


def test_closed_or_unproven_drive_study_blocks_a_public_run(reg):
    reg.refused(ValueError, f"{DRIVE}: the records were not fetched", drive=(DRIVE_ROWS, {**DRIVE_REF, "via": "records file"}))
    reg.refused(ValueError, f"{DRIVE}: the records were emulated", drive=(DRIVE_ROWS, {**DRIVE_REF, "emulated": True}))
    reg.record(DRIVE, lic="AAAS-exclusive", ok="false")
    reg.refused(licence.LicenceError, f"{DRIVE}: licence 'AAAS-exclusive' does not allow", drive=(DRIVE_ROWS, DRIVE_REF))


def test_register_refuses_a_measured_drive_without_its_study(reg):
    with pytest.raises(ValueError, match="needs the fetched drive study"):
        register.register(stub.write(reg.root / "b.pkt.zip", measured(build.load_run(SPEC)), drive_data=(DRIVE_ROWS, DRIVE_REF)),
                          measured(build.load_run(SPEC)), REF, site_rows=stub.SITES, spec_path=SPEC, mechanism_path=MECH, root=reg.root)
