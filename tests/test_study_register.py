"""Registration of study-folder runs: identity, where runs go, licences of data and network, convergence, unfitted runs.
Stub bundles and invented numbers; nothing here is a fit."""
import json, shutil, subprocess
import pytest
from pktmodels import build, cli, licence, register
from pktmodels.util import ROOT
from tests import studykit as S

CLOSED = "Closed2026_demo"
RECORD = 'doi = "10.0000/{n}"\nlicense = "{lic}"\nredistribute_data = {ok}\nnumeric_values_ok = false\nattribution = "{att}"\n{more}'
EMULATED = {"source": "emulated-chronosptm-etl", "emulated": True, "via": "emulated ETL (offline)"}


@pytest.fixture
def reg(tmp_path, monkeypatch):
    k = S.kit(tmp_path, monkeypatch)

    def record(key, n="series", lic="CC-BY-4.0", ok="true", att="Doe et al. (invented), CC BY 4.0.", more=""):
        (k.root / "licences" / f"{key}.toml").write_text(RECORD.format(n=n, lic=lic, ok=ok, att=att, more=more))
    record(S.KEY); record(S.DRIVE_KEY, "drive", att="Roe et al. (invented), CC BY 4.0."); record(CLOSED, lic="AAAS-exclusive", ok="false")
    k.record = record
    return k


def _card(path):
    return json.loads(path.read_text())


# --- where runs go ---

def test_private_and_public_runs_have_their_own_place_and_index(reg):
    p = reg.go(S.spec(run={"id": "p1"})); o = reg.go(S.spec(run={"id": "o1"}), visibility="public")
    assert p == reg.root / "private" / "models" / S.KEY / "p1" / "RUN_CARD.json"
    assert o == reg.root / "models" / S.KEY / "o1" / "RUN_CARD.json"
    ids = lambda f: [r["run_id"] for r in json.loads((reg.root / f).read_text())["runs"]]
    assert ids("index.json") == ["o1"] and ids("private/models/index.json") == ["p1"] and register.verify(reg.root) == []
    (o.parent / "run_spec.toml").write_text("changed")
    assert any("run_spec changed" in e for e in register.verify(reg.root))


def test_index_command_rebuilds_both(reg):
    reg.go(S.spec(run={"id": "p1"})); reg.go(S.spec(run={"id": "o1"}), visibility="public")
    (reg.root / "index.json").write_text('{"runs": []}'); (reg.root / "private/models/index.json").write_text('{"runs": []}')
    assert len([e for e in register.verify(reg.root) if "out of date" in e]) == 2
    register.update_index(reg.root)
    assert register.verify(reg.root) == []


def test_private_run_leaves_git_clean(reg):
    shutil.copy(ROOT / ".gitignore", reg.root)
    git = lambda *a: subprocess.run(["git", "-C", str(reg.root), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                                    check=True, capture_output=True, text=True).stdout
    git("init", "-q"); git("add", "-A"); git("commit", "-qm", "start")
    reg.go()
    assert git("status", "--porcelain") == ""


def test_a_run_id_cannot_be_used_twice_even_across_the_two_places(reg):
    reg.go()
    with pytest.raises(FileExistsError, match="immutable"):
        reg.go(visibility="public")


def test_verify_flags_a_private_run_in_the_tracked_folder(reg):
    reg.go(S.spec(run={"study_key": CLOSED}), key=CLOSED)
    (reg.root / "models").mkdir()
    shutil.move(reg.root / "private" / "models" / CLOSED, reg.root / "models" / CLOSED); register.update_index(reg.root)
    assert any("private run" in e for e in register.verify(reg.root))


# --- identity ---

def test_bundle_from_another_run_is_refused(reg):
    reg.refused(register.MismatchError, "run id", bundle_args={"run_id": "other"})


def test_fetched_data_of_another_study_is_refused(reg):
    reg.refused(register.MismatchError, "study key: the fetched folder is from 'Other'", key="Other")


def test_a_study_folder_built_from_another_drive_is_refused(reg):
    other = S.spec(prescribed={"drive": {"kind": "exp_decay", "k_per_min": 0.5, "note": "invented"}})
    reg.refused(register.MismatchError, "data.xlsx sheet protein: differing rows: K00001", ran=other)


def test_a_study_folder_built_with_other_settings_is_refused(reg):
    reg.refused(register.MismatchError, r"config.toml \[networkmodel\]: seed differ", ran=S.spec(fit={"seed": 7}))


def test_a_study_folder_changed_after_the_run_is_refused(tmp_path, reg, monkeypatch):
    real = S.write_bundle
    def changed(path, study, *a, **k):
        out = real(path, study, *a, **k); (study / "mechanism.toml").write_text("changed"); return out
    monkeypatch.setattr(S, "write_bundle", changed)
    reg.refused(register.MismatchError, "other files than study/ holds: mechanism.toml")


def test_names_rows_and_prints_no_values(reg):
    fetched = S.records([2.32, 2.0, 1.58, 0.731])
    real = S.write_study
    def study(folder, s, f, *a):
        other = S.write_fetched(folder.parent / "used", S.records())
        return real(folder, s, other, *a)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(S, "write_study", study)
        with pytest.raises(register.MismatchError) as e:
            reg.go(recs=fetched)
    assert "P42229 STAT5A Y 694" in str(e.value) and "0.731" not in str(e.value)


# --- what the bundle must be ---

@pytest.mark.parametrize("schema", ["1.0", "1.1", "1.8", "2.0", None])
def test_unknown_bundle_schema_is_refused(reg, schema):
    reg.refused(ValueError, "bundle schema", bundle_args={"schema": schema})


def test_synthetic_bundle_is_refused(reg):
    reg.refused(ValueError, "synthetic", bundle_args={"warnings": ["synthetic"]})


EXHAUSTED = {"starts": [{"selected_best": True, "convergence_status": "budget_exhausted"}], "accepted": 0, "exhausted": 1}


def test_a_run_out_of_budget_is_refused_and_says_so_first_when_allowed(reg):
    reg.refused(ValueError, "budget exhausted, not converged", bundle_args=EXHAUSTED)
    card = reg.go(bundle_args=EXHAUSTED, allow_unconverged=True)
    assert card.read_text().splitlines()[1].strip().startswith('"WARNING": "budget exhausted, not converged')


def test_an_exhausted_start_that_was_not_selected_is_recorded_not_refused(reg):
    starts = [{"selected_best": True, "convergence_status": "converged"}, {"selected_best": False, "convergence_status": "budget_exhausted"}]
    card = _card(reg.go(bundle_args={"starts": starts, "exhausted": 1}))
    assert card["fit_status"]["budget_exhausted_starts"] == 1 and "WARNING" not in card


def test_an_unfitted_run_is_kept_apart_and_never_listed_as_a_model(reg):
    reg.refused(ValueError, "no fitted parameters", bundle_args={"fitted": False})
    reg.refused(ValueError, "is a fitted run", unfitted=True)
    card = reg.go(bundle_args={"fitted": False}, unfitted=True)
    assert card == reg.root / "private" / "unfitted" / S.KEY / "r1" / "RUN_CARD.json" and _card(card)["kind"] == "unfitted"
    assert not (reg.root / "private" / "models").exists() and register.verify(reg.root) == []
    register.update_index(reg.root)
    assert json.loads((reg.root / "index.json").read_text())["runs"] == []
    (card.parent / "run_spec.toml").write_text("changed")
    assert any("run_spec changed" in e for e in register.verify(reg.root))


# --- licences: data ---

def test_public_run_carries_attribution_licence_link_and_changes(reg):
    card = reg.go(visibility="public"); d = _card(card); text = (card.parent / "DATA_LICENSE.md").read_text()
    for part in (d["licence"]["attribution"], "https://doi.org/10.0000/series", "https://creativecommons.org/licenses/by/4.0/",
                 d["data_changes"], "Origin of the values: invented"):
        assert part in text
    assert register.verify(reg.root) == []
    (card.parent / "DATA_LICENSE.md").unlink()
    assert any("DATA_LICENSE.md missing or changed" in e for e in register.verify(reg.root))


def test_private_run_has_the_attribution_on_the_card_but_no_licence_file(reg):
    card = reg.go()
    assert _card(card)["licence"]["attribution"] and not (card.parent / "DATA_LICENSE.md").exists()


@pytest.mark.parametrize("change", [{"att": " "}, {"n": "", "att": ""}])
def test_public_without_attribution_is_refused(reg, change):
    reg.record(S.KEY, **change)
    reg.refused(licence.LicenceError, "attribution sentence", visibility="public")


def test_closed_licence_blocks_public(reg):
    reg.refused(licence.LicenceError, "does not allow", s=S.spec(run={"study_key": CLOSED}), key=CLOSED, visibility="public")


@pytest.mark.parametrize("folder", ["/home/someone/work", "/Users/someone/work", "/root/work"])
def test_public_bundle_that_names_a_home_folder_is_refused_but_private_is_not(reg, folder):
    reg.refused(ValueError, "home folder in provenance/metadata.json", visibility="public", bundle_args={"folder": folder})
    assert reg.go(bundle_args={"folder": folder}).is_file()


@pytest.mark.parametrize("ref, match", [
    ({"via": "records file"}, "not fetched from the ChronosPTM API"), ({"via": None}, "not fetched"), ({"source": None}, "not fetched"),
    (EMULATED, "emulated"), ({"source": "chronosptm", "via": "emulated ETL (offline)"}, "emulated")])
def test_public_needs_records_read_from_the_api(reg, ref, match):
    reg.refused(ValueError, match, visibility="public", ref=ref)


# --- licences: network ---

OPEN = {"licences": ["CC0"], "non_commercial": False, "no_redistribution": False}


def test_non_commercial_network_blocks_public_unless_the_licence_record_accepts_it(reg):
    terms = {**OPEN, "non_commercial": True}
    reg.refused(licence.LicenceError, "accepts_non_commercial_network", visibility="public", terms=terms)
    assert reg.go(S.spec(run={"id": "private1"}), terms=terms).is_file()
    reg.record(S.KEY, more="accepts_non_commercial_network = true\n")
    assert reg.go(S.spec(run={"id": "public1"}), visibility="public", terms=terms).is_file()


CLOSED_NET = {**OPEN, "no_redistribution": True}
BY_REFERENCE = {"terms": CLOSED_NET, "bundle_args": {"reference": True}}


def test_no_redistribution_network_is_published_only_by_reference_and_without_edges(reg):
    reg.record(S.KEY, more="accepts_no_redistribution_network = true\n")        # no longer accepted
    reg.refused(licence.LicenceError, "only a run that stored it by reference", visibility="public", terms=CLOSED_NET)
    assert reg.go(S.spec(run={"id": "private1"}), terms=CLOSED_NET).is_file()
    card = reg.go(S.spec(run={"id": "public1"}), visibility="public", **BY_REFERENCE)
    assert _card(card)["network"]["storage"] == "reference" and "edges.csv" in _card(card)["network"]["files_sha256"]


@pytest.mark.parametrize("name, body", [
    ("provenance/inputs/00_kinase_net.csv", "GeneID,Psite,Kinase\nP1,Y_1,K1\n"),
    ("provenance/inputs/01_tf_net.csv", "Source,Target\nT1,P1\n"),
    ("provenance/study/folder/network/edges.parquet", "x"),
    ("provenance/metadata.json", '{"regulators": {"kinases_without_data": {"dropped_edges": [["P1", "Y_1", "K1"]]}}}'),
    ("provenance/metadata.json", '{"regulators": {"zero_weight_edges": {"kinase": [["P1", "Y_1", "K1"]]}}}'),
    ("provenance/metadata.json", '{"inputs_report": {"tfopt_tf_edges": {"only_tfopt": [["T1", "P1"]]}}}')])
def test_edges_left_in_a_by_reference_bundle_block_public(reg, name, body):
    args = {"reference": True, "members": {name: body}}
    reg.refused(licence.LicenceError, f"still holds its edges in {name}", visibility="public", terms=CLOSED_NET, bundle_args=args)


#: phoskintime 0.8.0 (P-16): a by-reference bundle's metadata.json keeps only counts and regulator ids of these
COUNTS_ONLY = {"n_edges": 2, "regulators": ["K9"]}
P16_METADATA = {
    "regulators": {"dropped_edges": COUNTS_ONLY,
                   "kinases_without_data": {"kinases": ["K9"], "dropped_edges": COUNTS_ONLY,
                                            "sites_without_any_kinase": [["P1", "Y_1"]]},
                   "zero_weight_edges": {"kinase": COUNTS_ONLY, "tf": COUNTS_ONLY},
                   "negative_kinase_weights": {"edges": COUNTS_ONLY, "kept_at_zero": COUNTS_ONLY}},
    "inputs_report": {"kinases_without_data": {"dropped_edges": COUNTS_ONLY},
                      "kinopt_kinase_fallback": {"only_kinopt": COUNTS_ONLY, "only_phoskintime": COUNTS_ONLY,
                                                 "expected": COUNTS_ONLY},
                      "tfopt_tf_edges": {"only_tfopt": COUNTS_ONLY, "only_phoskintime": COUNTS_ONLY}}}


def test_counts_of_left_out_edges_in_a_by_reference_bundle_do_not_block_public(reg):
    """0.8.0's counts-only records hold no edge, even when edges were left out (n_edges > 0)."""
    args = {"reference": True, "members": {"provenance/metadata.json": json.dumps(P16_METADATA)}}
    card = _card(reg.go(S.spec(run={"id": "public1"}), visibility="public", terms=CLOSED_NET, bundle_args=args))
    assert card["labels"]["kinases_without_data"]["n_edges_dropped"] == 2


def test_card_counts_left_out_edges_of_either_shape(reg):
    lists = {"kinases_without_data": {"kinases": ["K9"], "dropped_edges": [["P1", "Y_1", "K9"]] * 3}}
    assert _card(reg.go(bundle_args={"metadata": {"regulators": lists}}))["labels"]["kinases_without_data"][
        "n_edges_dropped"] == 3
    counts = {"kinases_without_data": {"kinases": ["K9"], "dropped_edges": {"n_edges": 0, "regulators": []}}}
    assert _card(reg.go(S.spec(run={"id": "r2"}), bundle_args={"run_id": "r2", "metadata": {"regulators": counts}}))[
        "labels"]["kinases_without_data"]["n_edges_dropped"] == 0


def test_card_lists_kinases_left_out_without_listing_their_edges(reg):
    regulators = {"kinases_without_data": {"kinases": ["K9"], "dropped_edges": [["P1", "Y_1", "K9"]], "sites_without_any_kinase": []}}
    d = _card(reg.go(bundle_args={"metadata": {"regulators": regulators}}))
    assert d["labels"]["kinases_without_data"] == {"kinases": ["K9"], "phosphosite_data_only_no_drive": [], "n_edges_dropped": 1, "n_sites_without_any_kinase": 0}
    assert "Y_1" not in json.dumps(d)


def test_a_network_that_does_not_state_its_terms_is_not_published(reg):
    reg.refused(licence.LicenceError, "does not say whether", visibility="public", terms={"licences": ["CC0"]})


def test_card_records_the_network_and_its_hashes_or_no_network(reg):
    d = _card(reg.go())
    assert d["network"]["licences"] == OPEN and set(d["network"]["files_sha256"]) == {"manifest.json", "nodes.csv", "edges.csv"}
    assert _card(reg.go(S.spec(run={"id": "r2"}, network={"none": True}), network=False))["network"] == "no network"


# --- the card ---

def test_card_records_the_network_input_and_removed_parameters_when_the_bundle_names_them(reg):
    d = _card(reg.go(bundle_args={"extra": {"removed_parameters": ["tf_scale"]}}))
    assert d["removed_parameters"] == ["tf_scale"] and d["network"]["input_sha256"] == "0" * 64
    assert _card(reg.go(S.spec(run={"id": "r2"})))["removed_parameters"] is None


@pytest.mark.parametrize("ref, kind", [
    ({}, "real ChronosPTM (API)"), (EMULATED, "emulated, not served by ChronosPTM"),
    ({"via": "records file"}, "records file stated to be ChronosPTM output"), ({"source": None}, "unknown")])
def test_card_names_the_data_source(reg, ref, kind):
    assert _card(reg.go(ref=ref))["data_source"]["kind"] == kind


def test_card_states_what_was_assumed(reg):
    d = _card(reg.go())
    assert d["drive_assumption"]["statement"] == "assumed, not measured" and d["drive_assumption"]["drives"][0]["k_per_min"] == 0.02
    assert d["starting_fraction"]["statement"] == "assumed, not measured" and "fold change" in d["data_changes"]


# --- measured drive ---

def _measured():
    return S.spec(prescribed={"drive": {"kind": "measured", "study_key": S.DRIVE_KEY, "ptm_id": "J00001-Y-10-phospho", "note": "invented"}})


def _drive(tmp_path, **ref):
    return S.write_fetched(tmp_path / f"drive{len(list(tmp_path.glob('drive*')))}",
                           S.records([3.0, 2.0, 1.0, 0.5], acc="J00001", gene="JAK", residue="Y10"), key=S.DRIVE_KEY, ref=ref)


def test_public_run_with_a_measured_drive_names_both_studies(tmp_path, reg):
    card = reg.go(_measured(), visibility="public", drive=_drive(tmp_path)); d = _card(card)
    assert d["drive_assumption"]["statement"].startswith("measured, read from ChronosPTM")
    assert d["drive_data"]["study_key"] == S.DRIVE_KEY and "Roe et al." in (card.parent / "DATA_LICENSE.md").read_text()
    assert register.verify(reg.root) == []
    d["drive_data"]["licence"]["redistribute_data"] = False; card.write_text(json.dumps(d))
    assert any("licence of the measured drive" in e for e in register.verify(reg.root))


def test_closed_or_unproven_drive_study_blocks_a_public_run(tmp_path, reg):
    reg.refused(ValueError, f"{S.DRIVE_KEY}: the records were not fetched", s=_measured(), visibility="public",
                drive=_drive(tmp_path, via="records file"))
    reg.record(S.DRIVE_KEY, lic="AAAS-exclusive", ok="false")
    reg.refused(licence.LicenceError, f"{S.DRIVE_KEY}: licence 'AAAS-exclusive'", s=_measured(), visibility="public",
                drive=_drive(tmp_path))


def test_cli_passes_the_folders(monkeypatch):
    got = {}
    monkeypatch.setattr(register, "register", lambda *a, **k: got.update(a=a, k=k))
    monkeypatch.setattr(build, "load_run", lambda p: S.spec())
    assert cli.main(["register", "spec.toml", "b.pkt.zip", "fetched", "study", "--unfitted", "--allow-unconverged"]) == 0
    assert got["a"][2:] == ("fetched", "study") and got["k"]["unfitted"] and got["k"]["allow_unconverged"]
