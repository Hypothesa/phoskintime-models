"""What `pkt-models build` puts in a study folder: the sheets, the drives, the settings. Invented numbers."""
import json, tomllib
import numpy as np, pandas as pd, pytest
from pktmodels import build, cli, pkt, weave
from pktmodels.util import ROOT
from tests import studykit as S

GRID = [0, 5, 10, 15, 30, 60, 120, 180]
DATA_MIN = [0.0, 15.0, 60.0, 120.0, 180.0]


def _tables(tmp_path, s, recs=None, drive=None):
    sheets, ref = build.fetched_data(S.write_fetched(tmp_path / "f", recs))
    return build.study_tables(s, sheets, ref, drive)


def _rows(tables):
    p = tables["protein"].set_index("protein").drop(columns="ptm_id")
    return {i: p.loc[i].dropna().to_dict() for i in p.index.unique()}


def test_drive_gets_extra_times_and_data_rows_stay_blank(tmp_path):
    tables, prescribed = _tables(tmp_path, S.spec(prescribed={"drive": {"kind": "exp_decay", "k_per_min": 0.05, "grid_min": GRID, "note": "x"}}))
    p = tables["protein"].set_index("protein").drop(columns="ptm_id")
    assert prescribed == ["K00001", "P42229"] and [float(c) for c in p.columns] == GRID and tables["protein"].ptm_id.tolist() == tables["protein"].protein.tolist()
    assert p.loc["K00001"].to_numpy(float) == pytest.approx(np.exp(-0.05 * np.array(GRID)))     # no blank: it would read as 1
    pool = p.loc["P42229"].to_numpy(float); measured = np.isin(GRID, DATA_MIN)
    assert pool[measured].tolist() == [1.0] * 5 and np.isnan(pool[~measured]).all()
    meta = tables["meta"].set_index("sheet")
    assert meta.loc["protein", ["time_unit", "value_type"]].tolist() == ["min", "linear_fc"]
    assert meta.loc["phospho", ["time_unit", "value_type"]].tolist() == ["h", "log2_fc"]


@pytest.mark.parametrize("change, message", [
    ({"grid_min": [-1, 5]}, "grid_min"), ({"grid_min": [5, 181]}, "grid_min"), ({"grid_min": [5, float("nan")]}, "grid_min"),
    ({"k_per_min": 0}, "k_per_min"), ({"k_per_min": float("nan")}, "k_per_min")])
def test_bad_drive_is_refused(tmp_path, change, message):
    with pytest.raises(ValueError, match=rf"\[prescribed\.drive\] {message}"):
        _tables(tmp_path, S.spec(prescribed={"drive": {"kind": "exp_decay", "k_per_min": 0.02, **change}}))


def _two_conditions():
    return S.records(condition="control") + S.records([1.0, 0.5, 0.2, 0.1], condition="treated")


def test_several_kinases_and_conditions(tmp_path):
    drive = [{"node": "K00001", "kind": "exp_decay", "k_per_min": 0.02},
             {"node": "K00002", "kind": "exp_decay", "k_per_min": 0.1, "condition": "control"},
             {"node": "K00002", "kind": "exp_decay", "k_per_min": 0.2, "condition": "treated"}]
    tables, prescribed = _tables(tmp_path, S.spec(prescribed={"drive": drive}), _two_conditions())
    p = tables["protein"].set_index(["protein", "condition"])
    assert prescribed == ["K00001", "K00002", "P42229"] and len(p) == 6
    assert p.loc[("K00002", "control"), "15"] == pytest.approx(np.exp(-1.5))
    assert p.loc[("K00002", "treated"), "15"] == pytest.approx(np.exp(-3.0))


@pytest.mark.parametrize("drive, message", [
    ([{"node": "K00002", "kind": "exp_decay", "k_per_min": 0.1, "condition": "control"}], "no drive for condition"),
    ([{"node": "K00002", "kind": "exp_decay", "k_per_min": 0.1, "condition": "other"}], "not in the data"),
    ([{"node": "K00002", "kind": "exp_decay", "k_per_min": 0.1}] * 2, "two drives"),
    ([{"node": "BAD_ID", "kind": "exp_decay", "k_per_min": 0.1}], "without '-'")])
def test_bad_multi_drive_is_refused(tmp_path, drive, message):
    with pytest.raises(ValueError, match=message):
        _tables(tmp_path, S.spec(prescribed={"drive": drive}), _two_conditions())


def _measured(tmp_path, values=(3.0, 2.0, 1.0, 0.5), times=S.TIMES):
    folder = S.write_fetched(tmp_path / "d", S.records(values, times, acc="J00001", gene="JAK", residue="Y10"), key=S.DRIVE_KEY)
    return S.spec(prescribed={"drive": {"kind": "measured", "study_key": S.DRIVE_KEY, "ptm_id": "J00001-Y-10-phospho"}}), folder


def test_unknown_run_spec_keys_and_tables_are_refused(tmp_path):
    for s, message in ((S.spec(run={"sed": 1}), r"\[run\] unknown"), (S.spec(prescribed={"pool": 1}), r"\[prescribed\] unknown"),
                       (S.spec(prescribed={"drive": {"kind": "exp_decay", "k_per_min": 1.0, "site": "x"}}), r"\[prescribed.drive\] unknown"),
                       ({**S.spec(), "fits": {}}, "unknown table")):
        with pytest.raises(ValueError, match=message):
            build.check_spec(s)
    build.check_spec(S.spec())


def test_measured_drive_is_used_at_its_own_times_and_never_filled(tmp_path):
    s, folder = _measured(tmp_path, (3.0, 2.0, 1.5, 1.0, 0.5), [0.0833333, 0.25, 1.0, 2.0, 3.0])
    tables, _ = _tables(tmp_path, s, drive=build.load_drive(s, folder))
    row = _rows(tables)["K00001"]
    assert list(row.values()) == pytest.approx([1.0, 8.0, 4.0, 2 ** 1.5, 2.0, 2 ** 0.5])


@pytest.mark.parametrize("values, times, message", [
    ((3.0, 2.0, 0.5), [0.25, 1.0, 3.0], r"not measured at \[120.0\] min"),
    ((3.0, 2.0, float("nan"), 0.5), S.TIMES, r"not measured at \[120.0\] min")])
def test_unusable_measured_drive_is_refused(tmp_path, values, times, message):
    s, folder = _measured(tmp_path, values, times)
    with pytest.raises(ValueError, match=message):
        _tables(tmp_path, s, drive=build.load_drive(s, folder))


def test_measured_drive_takes_no_assumed_parameters(tmp_path):
    s, folder = _measured(tmp_path); s["prescribed"]["drive"]["k_per_min"] = 0.1
    with pytest.raises(ValueError, match="takes no k_per_min"):
        _tables(tmp_path, s, drive=build.load_drive(s, folder))


def test_drive_folder_must_fit_the_spec(tmp_path):
    s, folder = _measured(tmp_path); other = S.write_fetched(tmp_path / "o")
    assert build.load_drive(S.spec(), None) is None
    for spec, d, match in ((S.spec(), folder, "--drive is only for"), (s, None, "needs its own fetched folder"), (s, other, "study_key is")):
        with pytest.raises(ValueError, match=match):
            build.load_drive(spec, d)


def test_settings_are_written_from_the_spec(tmp_path):
    nm = build.settings(S.spec(), ["K00001"])["networkmodel"]
    assert nm["prescribed"] == "protein:K00001" and nm["exports"] == "none" and nm["portable_paths"] is True
    assert nm["initial_condition_policy"] == "model_defaults" and "observation_model" not in nm
    s = S.spec(fit={"observation_model": "log_fc_gaussian", "exports": "webapp"}, config={"networkmodel": {"cores": 2}, "other": {"a": 1}})
    out = build.settings(s, [])
    assert out["networkmodel"]["prior_file"] == "priors_likelihood.toml" and out["networkmodel"]["exports"] == "webapp"
    assert out["networkmodel"]["cores"] == 2 and out["other"] == {"a": 1}


@pytest.mark.parametrize("changes, message", [
    ({"fit": {"exports": "sbml"}}, "exports must be"), ({"fit": {"exports": ""}}, "exports must be"),
    ({"fit": {"observation_model": "log"}}, "observation_model"), ({"fit": {"cores": 2}}, r"\[fit\] unknown key"),
    ({"config": {"networkmodel": {"seed": 1}}}, "not twice"), ({"config": {"networkmodel": {"kinopt": "x.xlsx"}}}, "under"),
    ({"config": {"seed": 1}}, "config.toml tables"), ({"config": {"networkmodel": {"ms": "x.csv"}}}, "study folder sets these"),
    ({"config": {"networkmodel": {"timepoints": {"protein": [0]}}}}, "study folder sets these")])
def test_bad_settings_are_refused(changes, message):
    with pytest.raises(ValueError, match=message):
        build.settings(S.spec(**changes), [])


@pytest.mark.parametrize("network, message", [
    (None, "needs a \\[network\\]"), ({"none": True, "path": "x"}, "give one of"), ({"sources": ["omnipath"]}, "give one of"),
    ({"pathh": "x"}, "unknown key")])
def test_the_network_must_be_stated(network, message):
    s = S.spec(); s["network"] = network
    with pytest.raises(ValueError, match=message):
        build.network_spec(s)
    assert build.network_spec(S.spec(network={"path": "network"}))["kind"] == "path"


def test_a_study_folder_is_not_written_into_the_tracked_part_of_the_registry(tmp_path):
    with pytest.raises(ValueError, match="private/ or work/"):
        build.build_study(S.spec(), tmp_path, ROOT / "examples" / "x")


def test_run_specs_without_a_network_table_are_refused_not_guessed(tmp_path):
    """The specs of runs registered with 0.7.1 are kept as records; a new build needs [network] and a format-2 mechanism."""
    with pytest.raises(ValueError, match="needs a \\[network\\]"):
        build.network_spec(build.load_run(ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"))


def _manifest(tmp_path, **terms):
    (tmp_path / "manifest.json").write_text(json.dumps({"licences": {"no_redistribution": False, **terms}}))
    return tmp_path


def test_a_no_redistribution_network_is_stored_by_reference_with_a_command_without_local_paths(tmp_path):
    built = {"kind": "build", "sources": ["omnipath"], "min_evidence": "curated", "expand": "upstream:1"}
    got = build.network_reference(built, _manifest(tmp_path, no_redistribution=True))
    assert got == {"network_storage": "reference", "network_build":
                   "ptmweave build network_entities.csv -o network --sources omnipath --min-evidence curated --expand upstream:1"}
    assert build.network_reference(built, _manifest(tmp_path)) == {}
    with pytest.raises(ValueError, match="build = "):
        build.network_reference({"kind": "path"}, _manifest(tmp_path, no_redistribution=True))


def test_a_drive_is_declared_once_by_the_spec_or_by_the_mechanism(tmp_path):
    (tmp_path / "m.toml").write_text('[[inputs]]\nid = "kinase_drive"\nkind = "expr"\nvalue = "exp(-t)"\ngrid = [0, 5]\n')
    with pytest.raises(ValueError, match="keep one"):
        build._one_drive_source(S.spec(), tmp_path / "m.toml")
    build._one_drive_source(S.spec(), S.MECH)


def test_ids_come_from_ptmweave_map(tmp_path):
    """ptmweave itself, offline, with a mapping table of invented ids."""
    table = pd.DataFrame({"uniprot": ["P00001"], "gene": ["GENEA"]})
    got = weave.mapper(table, cache=tmp_path, offline=True)(pd.DataFrame(
        [{"uniprot": "P00001", "residue": "Y", "position": "10", "ptm": "Phosphorylation"},
         {"uniprot": "Q99999", "residue": "S", "position": "1", "ptm": "Phosphorylation"}]))
    assert got.id[0] == "P00001-Y-10-phospho" and got.status.tolist() == ["ok", "unknown"]


def test_the_example_network_is_a_valid_ptmweave_network(tmp_path):
    from ptmweave.cli import main
    S.example.write_network(tmp_path / "network")
    assert main(["check", str(tmp_path / "network")]) in (0, None)


def test_a_blank_drive_value_fails_study_check(tmp_path):
    """phoskintime up to 0.7.1 read it as 1 and said the inputs were valid (docs/GAPS.md P-3)."""
    study_dir, _ = S.example.build_demo(tmp_path)
    sheets = pd.read_excel(study_dir / "data.xlsx", sheet_name=None)
    p = sheets["protein"]; p.loc[p.protein == "K00001", "15"] = np.nan
    with pd.ExcelWriter(study_dir / "data.xlsx") as xw:
        for name, table in sheets.items():
            table.to_excel(xw, sheet_name=name, index=False)
    report = pkt.study().check(study_dir)
    assert report["ok"] is False and "kinase_value_missing" in str(report["validation"]["errors"])


def test_the_example_shows_the_kinase_phoskintime_leaves_out(tmp_path, capsys):
    S.example.build_demo(tmp_path)
    assert "left out by phoskintime (1): K00002" in capsys.readouterr().out


def test_the_invented_example_builds_and_passes_study_check(tmp_path):
    study, fetched = S.example.build_demo(tmp_path)
    assert {"config.toml", "data.xlsx", "mechanism.toml", "network"} <= {p.name for p in study.iterdir()}
    config = tomllib.loads((study / "config.toml").read_text())
    assert config["networkmodel"]["prescribed"] == "protein:K00001,protein:P00001" and (fetched / "long.csv").is_file()
    assert all(str(tmp_path) not in (study / f).read_text() for f in ("README.md", "config.toml", "mechanism.toml"))


def test_the_built_example_has_no_unexpected_study_check_warning(tmp_path):
    """The template of `study init`, filled by the kit, passes `study check`."""
    study_dir, _ = S.example.build_demo(tmp_path)
    report = pkt.study().check(study_dir)
    # without KinOpt/TFOpt workbooks, and with a kinase that has no data, phoskintime warns (docs/GAPS.md P-15); its default
    # start of the dephosphorylation rate is outside the bounds this sampling allows, which it says too
    expected = ("start_values_clamped", "kinopt:", "tfopt:", "edge_without_alpha", "alpha_row_sum", "network_entity_without_data")
    other = [w for w in report["validation"]["warnings"] if not w.startswith(expected)]
    assert report["ok"] and not other, other
