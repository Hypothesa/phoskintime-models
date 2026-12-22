"""What phoskintime 0.7.2 added: per-series sd, KinOpt/TFOpt inputs, the reports on the run card, priors, the study smoke
test and the old builder. Invented numbers throughout."""
import inspect, json, math, shutil, subprocess, sys, zipfile
import pandas as pd, pytest
from pktmodels import build, chronos, cli, fetch, legacy, pkt, register
from pktmodels.util import ROOT
from tests import studykit as S

needs_071 = pytest.mark.skipif(pkt.has_study(), reason="the old builder runs with phoskintime 0.7.1 only")


@pytest.fixture
def reg(tmp_path, monkeypatch):
    return S.kit(tmp_path, monkeypatch)


def _card(path):
    return json.loads(path.read_text())


def test_sd_is_one_per_series_from_chronosptm_sigma(tmp_path):
    recs = [{**r, "sigma": s} for r, s in zip(S.records(), (0.1, 0.2, 0.2, 0.1))]
    obs, ref, ids = fetch.to_study(recs, 0.0, mapper=S.mapper)
    assert list(obs.sd.round(6).unique()) == [round((0.025) ** 0.5, 6)] and "root mean square" in ref["errors"]["sd"]
    assert fetch.sheet(obs).columns.tolist()[len(fetch.ENTITY)] == "sd"


def test_no_sd_is_written_when_a_value_lacks_an_error():
    recs = [{**r, "sigma": s} for r, s in zip(S.records(), (0.1, None, 0.2, 0.1))]
    obs, ref, ids = fetch.to_study(recs, 0.0, mapper=S.mapper)
    assert "sd" not in obs and ref["errors"]["sd"] is None


# --- KinOpt and TFOpt results ---

def test_unknown_tool_keys_are_refused():
    with pytest.raises(ValueError, match="unknown key"):
        build.tool_inputs({"tools": {"kinopt_results": "x"}})


@pytest.mark.parametrize("code", register.MISMATCHES)
def test_register_refuses_a_tool_result_of_another_network_unless_allowed(reg, code):
    args = {"bundle_args": {"warnings": [code]}}
    reg.refused(register.MismatchError, "allow-network-mismatch", **args)
    assert code in [w["code"] for w in _card(reg.go(allow_network_mismatch=True, **args))["bundle"]["warnings"]]


@pytest.mark.parametrize("name", ["provenance/study/folder/tools/a.kinopt.zip", "provenance/inputs/03_tfopt.xlsx"])
def test_tool_results_in_a_bundle_count_as_edges(tmp_path, name):
    with zipfile.ZipFile(tmp_path / "b.zip", "w") as z:
        z.writestr(f"r1.pkt/{name}", "x")
    assert register.edges_in_bundle(tmp_path / "b.zip") == [name]


# --- the run card ---

def test_card_names_tfs_without_data_and_labels_latent_ones(reg):
    regulators = {"data_drive_fallback": {"T1": "drop", "T2": "latent", "T3": "state"}}
    labels = _card(reg.go(bundle_args={"metadata": {"regulators": regulators}}))["labels"]
    assert labels["tfs_without_data"] == {"T1": "edges dropped", "T2": "unobserved (latent)", "T3": "own state, not observed"}


def test_card_says_whether_r0_was_fitted(reg, tmp_path):
    assert _card(reg.go())["starting_fraction"]["fitted_mrna_start"] is False
    table = tmp_path / "p.parquet"
    pd.DataFrame({"parameter": ["Rstart_P1"], "provenance": ["fitted"]}).to_parquet(table)
    args = {"members": {"tables/parameter_provenance.parquet": table.read_bytes()}}
    assert _card(reg.go(S.spec(run={"id": "r2"}), bundle_args=args))["starting_fraction"]["fitted_mrna_start"] is True


# --- with the library ---

@pytest.mark.parametrize("observation_model", sorted(build.PRIORS))
def test_the_priors_the_kit_selects_pass_the_mass_check(tmp_path, observation_model):
    """The kit writes no prior of its own; `study check`, which build runs, builds the problem and checks each prior's mass."""
    S.example.build_demo(tmp_path)
    root = tmp_path / "registry"
    spec = build.load_run(root / "runs" / "study_demo_v1.toml")
    spec["fit"] = {**spec["fit"], "observation_model": observation_model}
    out = build.build_study(spec, root / "private" / "fetched", root / "work" / "p", root=root)
    assert (out / build.PRIORS[observation_model]).is_file()


def test_noise_data_is_refused_while_prescribed_rows_have_no_sd(tmp_path):
    """The kit does not invent an sd for a prescribed input (docs/GAPS.md P-18). Change this when phoskintime skips them."""
    root = S.example.make_registry(tmp_path / "registry")
    fetched = S.write_fetched(tmp_path / "fetched", S.records(sigma=0.1))
    spec = build.load_run(root / "runs" / "study_demo_v1.toml")
    spec["config"] = {"networkmodel": {"noise": "data"}}
    S.example.write_network(root / "network", acc="P42229")
    with pytest.raises(ValueError, match="protein rows have no positive sd"):
        build.build_study(spec, fetched, root / "work" / "n", root=root)


def test_study_init_map_check_gives_no_warning():
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "study_smoke.py")], capture_output=True, text=True)
    assert done.returncode == 0 and "no errors, no warnings" in done.stdout, done.stdout[-2000:] + done.stderr[-2000:]


@needs_071
def test_the_legacy_builder_writes_a_project_phoskintime_071_accepts(tmp_path):
    S.example.make_registry(tmp_path / "registry")
    fetched = S.write_fetched(tmp_path / "fetched")
    spec = build.load_run(tmp_path / "registry" / "runs" / "study_demo_v1.toml")
    shutil.copy(pkt.shipped_file("models/distributive.toml"), tmp_path / "registry" / "mechanism.toml")   # format 1
    config = legacy.build_project(spec, fetched, tmp_path / "p", root=tmp_path / "registry")
    assert pkt.api().validate_inputs(config).ok


def test_the_legacy_builder_refuses_a_newer_phoskintime(tmp_path):
    with pytest.raises(RuntimeError, match="0.7.1"):
        legacy.build_project({}, tmp_path, tmp_path / "p")


def test_tool_workbooks_named_in_the_run_spec_reach_the_run_and_its_bundle(tmp_path):
    root = S.example.make_registry(tmp_path / "registry")
    S.example.build_demo(tmp_path / "other")
    (root / "results").mkdir()
    for name, row in {"Alpha Values": {"Gene": "P00001", "Psite": "Y_10", "Kinase": "K00001", "Alpha": 1.0},
                      "Beta Values": {"Kinase": "K00001", "Psite": "", "Beta": 1.0}}.items():
        mode = "a" if (root / "results" / "kinopt_results.xlsx").is_file() else "w"
        with pd.ExcelWriter(root / "results" / "kinopt_results.xlsx", mode=mode, engine="openpyxl") as xw:
            pd.DataFrame([row]).to_excel(xw, sheet_name=name, index=False)
    spec = build.load_run(root / "runs" / "study_demo_v1.toml")
    spec["tools"] = {"kinopt": "results/kinopt_results.xlsx"}
    fetched = tmp_path / "other" / "registry" / "private" / "fetched"
    out = build.build_study(spec, fetched, root / "work" / "t", root=root)
    bundle = next(pkt.study().run(out, root / "work" / "runs" / "study_demo_v1").glob("*.zip"))
    assert "provenance/study/folder/tools/kinopt_results.xlsx" in register.edges_in_bundle(bundle)


@pytest.mark.parametrize("flags, seen", [([], False), (["--allow-network-mismatch"], True)])
def test_the_build_command_passes_its_arguments_to_build_study(tmp_path, monkeypatch, flags, seen):
    calls = []
    real = build.build_study
    def record(*args, **kwargs):
        inspect.signature(real).bind(*args, **kwargs)          # a name build_study does not take is an error
        calls.append(kwargs["allow_network_mismatch"])
        return tmp_path
    monkeypatch.setattr(build, "build_study", record)
    spec = ROOT / "examples" / "study_demo" / "spec.toml"
    assert cli.main(["build", str(spec), "fetched", "--out", str(tmp_path), *flags]) == 0 and calls == [seen]


# --- ChronosPTM's /records (API 1.2) ---

def _served(entity, protein, times, values, *, site=None, replicate="1", baseline=0.0, value_type="log2_fc", sigma=0.1):
    residue, position = site or (None, None)
    return [{"study_id": 7, "study_key": S.KEY, "site_id": None, "id_status": "ok", "entity_kind": entity, "protein": protein,
             "gene": "STAT5A", "accession": protein, "residue": residue, "position": position, "ptm": "phospho" if site else None,
             "condition": None, "replicate": replicate, "time": t, "time_unit": "hours", "value": v, "value_type": value_type,
             "baseline_time": baseline, "sigma": sigma, "error": None, "error_type": None, "n": None, "is_imputed": False}
            for t, v in zip(times, values)]


@pytest.fixture
def layered(monkeypatch):
    recs = [*_served("ptm_site", "P42229", [0, 1, 3], [0.1, 2.0, 1.0], site=("Y", 694)),
            *_served("ptm_site", "P42229", [1, 3], [2.2, 1.1], site=("Y", 694), replicate="2"),
            *_served("protein", "P42229", [1, 3], [0.2, 0.3]), *_served("transcript", "P42229", [1, 3], [0.5, 0.6])]
    monkeypatch.setattr(chronos, "_get", lambda *a, **k: recs)
    return chronos.fetch_records("http://x", S.KEY)


def test_records_give_one_sheet_per_layer_and_every_replicate(layered, tmp_path):
    obs, ref, ids = fetch.to_study(layered, 0.0, mapper=S.mapper)
    assert ref["layers"] == {"mrna": 1, "phospho": 1, "protein": 1} and ref["replicates"] == ["1", "2"]
    # replicate 1 has its own value at the baseline time (against the median): kept; the other series get their 0
    base = obs[(obs.time == 0) & (obs.layer == "phospho")].set_index("replicate").value
    assert base.to_dict() == {"1": 0.1, "2": 0.0} and ref["n_baseline_added"] == 3
    fetch.write_fetched(tmp_path, obs, ref, ids)
    sheets = fetch.read_sheets(tmp_path / "data.xlsx")
    assert sheets["meta"].sheet.tolist() == ["phospho", "protein", "mrna"] and len(sheets["phospho"]) == 2
    assert not any(str(c).startswith("x") for s in sheets.values() for c in s.columns)


def test_ratios_get_no_invented_baseline():
    recs = S.records(value_type="log2_ratio", baseline_time=None)
    obs, ref, _ = fetch.to_study(recs, 0.0, mapper=S.mapper)
    assert ref["n_baseline_added"] == 0 and 0.0 not in set(obs.time)


def test_a_measured_protein_enters_the_fit_beside_a_prescribed_drive(layered, tmp_path):
    fetched = tmp_path / "f"; obs, ref, ids = fetch.to_study(layered, 0.0, mapper=S.mapper)
    fetch.write_fetched(fetched, obs, {**ref, "author_year": S.KEY}, ids)
    (fetched / "data_ref.json").write_text(json.dumps({**ref, "author_year": S.KEY}))
    sheets, ref = build.fetched_data(fetched)
    tables, prescribed = build.study_tables(S.spec(), sheets, ref)
    nm = build.settings(S.spec(), prescribed, build.measured_layers(sheets))["networkmodel"]
    assert prescribed == ["K00001"] and (nm["lambda_protein"], nm["lambda_rna"], nm["prescribed"]) == (1.0, 1.0, "protein:K00001")
    p = tables["protein"].set_index("protein")          # one sheet, one unit: hours and log2, as fetched
    assert p.loc["K00001", "1"] == pytest.approx(-0.02 * 60 / math.log(2)) and p.loc["P42229", "1"] == 0.2


def test_two_names_for_one_id_are_refused():
    recs = S.records() + S.records(gene="OTHER")
    with pytest.raises(ValueError, match="reach one id"):
        fetch.to_study(recs, 0.0, mapper=S.mapper)


def test_study_map_on_the_built_folder_gives_the_fetched_ids(tmp_path):
    folder, fetched = S.example.build_demo(tmp_path)
    table = tmp_path / "mapping.csv"; pd.DataFrame({"uniprot": [S.example.ACC], "gene": [S.example.GENE]}).to_csv(table, index=False)
    pkt.study().map_ids(folder, mapping_table=str(table), offline=True)
    assert all((folder / n).read_bytes() == (fetched / n).read_bytes() for n in fetch.ID_FILES)
