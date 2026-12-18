"""ChronosPTM API 1.1 (chronosptm da033c8): version check, study fields, record identity, time units, errors, conditions.

All numbers are invented. The fake server is the one of test_fetch_api."""
import json, re
import pandas as pd, pytest
from pktmodels import build, chronos, cli, fetch, pack
from pktmodels.util import ROOT
from tests.test_fetch_api import CSV, KEY, served, study  # noqa: F401  (served is a fixture)

SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"


def _pack(tmp_path, csv=CSV, key=KEY, label="Invented series"):
    return pack.pack(csv, tmp_path / "packs", key, "Fig. 1", "D-right", label, uniprot="P42229", gene="STAT5A",
                     ptm="pY694", doi="10.0000/synthetic")


def _with_errors(tmp_path, error_type="SD", n=True):
    """The invented series with an invented SD (and n) per time point."""
    df = pd.read_csv(CSV)
    df["error"] = [10.0, 50.0, 40.0, 30.0, 20.0]
    df["error_type"] = error_type
    if n:
        df["n"] = [3, 3, 4, 3, 3]
    path = tmp_path / "with_errors.csv"; df.to_csv(path, index=False)
    return path


# --- the API version --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("reply", [{"status": "ok"}, {"status": "ok", "api_version": "1.0"},
                                   {"status": "ok", "api_version": "2.0"}, {"status": "ok", "api_version": "one"}],
                         ids=["1.0 (no version)", "1.0", "2.0", "not a version"])
def test_an_api_other_than_1_1_is_refused_before_the_study_is_read(served, reply):
    _, _, seen, _, _, server, refused = served
    server["health"] = reply
    refused("the kit needs 1.1")
    assert [path for path, _ in seen] == ["/health"]


def test_a_later_1_x_api_and_the_public_mode_are_accepted_and_recorded(served, tmp_path):
    p, url, _, _, _, server, _ = served
    server["health"] = {"status": "ok", "api_version": "1.2", "mode": "public"}
    assert cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "f")]) == 0
    ref = json.loads((tmp_path / "f" / "data_ref.json").read_text())
    assert (ref["api_version"], ref["api_mode"]) == ("1.2", "public")


# --- the study fields of 1.1 -----------------------------------------------------------------------------------------

@pytest.mark.parametrize("field, other", [
    ("key", f"{KEY}_other"), ("key", None), ("baseline_time", 0.25), ("baseline_time", None),
    ("time_unit", "minutes"), ("time_unit", None), ("impute", True), ("impute", None), ("redistribute", True),
    ("redistribute", None), ("conditions", [{"condition_id": "treated", "stimulus": None, "perturbation": None,
                                              "dose": None, "description": None}])])
def test_a_1_1_study_field_that_differs_from_the_pack_is_refused(served, field, other):
    *_, studies, _, _, refused = served
    studies[1][field] = other
    refused(re.escape(f"differs from the pack: study {field}: ChronosPTM has {other!r}"))


def test_redistribute_not_stated_in_the_pack_may_be_null(served, tmp_path):
    p, url, _, studies, *_ = served
    meta = json.loads((p / "metadata.json").read_text()); del meta["redistribute"]
    (p / "metadata.json").write_text(json.dumps(meta))
    studies[1]["redistribute"] = None
    assert chronos.fetch_study(url, p)[1]["id"] == 7


def test_a_pack_without_1_1_options_matches_a_study_stored_before_1_1(served, tmp_path):
    """Packs written before: no impute key (ChronosPTM then interpolated, impute true)."""
    p, url, _, studies, *_ = served
    meta = json.loads((p / "metadata.json").read_text()); del meta["impute"]
    (p / "metadata.json").write_text(json.dumps(meta))
    studies[1]["impute"] = True
    assert chronos.fetch_study(url, p)[1]["id"] == 7


@pytest.mark.parametrize("change", [{"study_key": f"{KEY}_other"}, {"study_id": 3}, {"study_key": None}])
def test_records_that_name_another_study_are_refused(served, change, monkeypatch):
    p, url, *_ = served
    real = chronos._get

    def get(api, path, query, timeout):
        reply = real(api, path, query, timeout)
        return [{**r, **change} for r in reply] if path == "visualize" else reply
    monkeypatch.setattr(chronos, "_get", get)
    with pytest.raises(chronos.StudyMismatch, match="records of another study"):
        chronos.fetch_study(url, p)


# --- pack options: impute and errors ---------------------------------------------------------------------------------

def test_a_pack_keeps_a_gap_and_the_kit_invents_no_value_for_it(tmp_path):
    p = _pack(tmp_path)
    meta = json.loads((p / "metadata.json").read_text())
    assert meta["impute"] is False and meta["time_unit"] == "hours" and meta["baseline_time"] == min(meta["column_mapping"].values())
    data = pd.read_csv(p / "data.csv"); col = list(meta["column_mapping"])[2]
    data[col] = float("nan"); data.to_csv(p / "data.csv", index=False)
    recs = chronos.emulate_etl(p)
    assert len(recs) == 3 and not any(r["is_imputed"] for r in recs)              # no value at that time, none invented
    ms, t_min, ref = fetch.to_ms(recs, meta["baseline_time"])
    assert t_min == [0.0, 15.0, 120.0, 180.0] and ref["n_imputed"] == 0          # the 60 min time is not in the series


def test_a_gap_at_one_of_two_sites_is_refused():
    recs = _records("hours") + [{**_records("hours")[0], "residue": "S2"}]        # S2 has no value at 1 h
    with pytest.raises(ValueError, match=r"G_S2: no value at \[1.0\] hours"):
        fetch.to_ms(recs, 0.0)


def test_errors_and_counts_go_into_the_pack_and_come_back_per_value(served, tmp_path):
    _, url, _, studies, records, *_ = served
    p = _pack(tmp_path / "e", _with_errors(tmp_path))
    meta = json.loads((p / "metadata.json").read_text())
    assert meta["error_type"] == "SD" and len(meta["error_mapping"]) == len(meta["n_mapping"]) == 5
    data = pd.read_csv(p / "data.csv")
    assert data[list(meta["error_mapping"].values())].iloc[0].tolist() == [10.0, 50.0, 40.0, 30.0, 20.0]
    recs = chronos.emulate_etl(p)            # the baseline is not stored, nor its error
    assert [(r["time_value"], r["error"], r["error_type"], r["n"]) for r in recs] == \
        [(0.25, 50.0, "SD", 3), (1.0, 40.0, "SD", 4), (2.0, 30.0, "SD", 3), (3.0, 20.0, "SD", 3)]
    studies[1] = study(7, p); records[7] = recs
    assert cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "f")]) == 0
    errors = pd.read_csv(tmp_path / "f" / "errors.csv")
    assert list(errors.columns) == ["GeneID", "Psite", "time_min", "error", "error_type", "n"]
    assert errors.time_min.tolist() == [15.0, 60.0, 120.0, 180.0] and errors.error.tolist() == [50.0, 40.0, 30.0, 20.0]
    ref = json.loads((tmp_path / "f" / "data_ref.json").read_text())
    assert ref["errors"] == {"n_values": 4, "error_type": ["SD"], "n_given": 4,
                             "scale": "original units of the readout, not fold change"}


def test_without_errors_no_errors_file_is_written(served, tmp_path):
    p, url, *_ = served
    assert cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "f")]) == 0
    assert not (tmp_path / "f" / "errors.csv").exists() and not (tmp_path / "f" / "conditions.csv").exists()


@pytest.mark.parametrize("error_type", ["", "CI95", "sd"])
def test_errors_need_sd_or_sem(tmp_path, error_type):
    with pytest.raises(ValueError, match="error_type must be one of"):
        _pack(tmp_path, _with_errors(tmp_path, error_type))


def test_one_error_type_per_series(tmp_path):
    df = pd.read_csv(_with_errors(tmp_path)); df.loc[2, "error_type"] = "SEM"
    df.to_csv(tmp_path / "mixed.csv", index=False)
    with pytest.raises(ValueError, match="the same for every error"):
        _pack(tmp_path, tmp_path / "mixed.csv")


# --- time units and the baseline of the records ----------------------------------------------------------------------

def _records(unit, times=(0.5, 1.0), baseline=0.0):
    return [{"gene_name": "G", "residue": "S1", "time_value": t, "time_unit": unit, "log2fc": 1.0, "is_imputed": False,
             "baseline_time": baseline} for t in times]


@pytest.mark.parametrize("unit, minutes", [("seconds", [0.0, 0.008333, 0.016667]), ("minutes", [0.0, 0.5, 1.0]),
                                           ("hours", [0.0, 30.0, 60.0]), ("days", [0.0, 720.0, 1440.0])])
def test_every_chronosptm_time_unit_becomes_minutes(unit, minutes):
    ms, t_min, ref = fetch.to_ms(_records(unit), 0.0, time_unit=unit)
    assert t_min == minutes and ref["time_unit"] == unit and ms.x2.iloc[0] == 2.0


def test_records_in_another_unit_than_the_pack_are_refused():
    with pytest.raises(ValueError, match=r"time_unit \['minutes'\] in the records, 'hours' in the pack"):
        fetch.to_ms(_records("minutes"), 0.0)
    with pytest.raises(ValueError, match="time_unit 'weeks' of the pack"):
        fetch.to_ms(_records("hours"), 0.0, time_unit="weeks")


def test_records_with_another_baseline_than_the_pack_are_refused():
    with pytest.raises(ValueError, match=r"baseline_time \[0.25\] in the records, 0.0 in the pack"):
        fetch.to_ms(_records("hours", baseline=0.25), 0.0)
    assert fetch.to_ms(_records("hours", baseline=None), 0.0)[1] == [0.0, 30.0, 60.0]     # records of API 1.0


# --- conditions ------------------------------------------------------------------------------------------------------

CONDITIONS = [{"condition_id": "control", "stimulus": "invented stimulus", "perturbation": None, "dose": None,
               "description": "invented"},
              {"condition_id": "treated", "stimulus": "invented stimulus", "perturbation": "inhibit:JAK1@0.5",
               "dose": 0.5, "description": "invented"}]


def _conditions_pack(tmp_path):
    """The invented pack with a second row for a second condition (values halved after the baseline), as ChronosPTM 1.1
    reads it: a Condition column in data.csv and the declared conditions in metadata.json."""
    p = _pack(tmp_path)
    data = pd.read_csv(p / "data.csv")
    meta = json.loads((p / "metadata.json").read_text())
    cols = list(meta["column_mapping"])
    treated = data.copy(); treated[cols[1:]] = treated[cols[1:]] / 2
    pd.concat([data.assign(Condition="control"), treated.assign(Condition="treated")]).to_csv(p / "data.csv", index=False)
    meta["conditions"] = CONDITIONS
    (p / "metadata.json").write_text(json.dumps(meta))
    return p


def test_conditions_give_one_row_per_site_and_condition_and_phoskintime_s_conditions_table(served, tmp_path):
    _, url, _, studies, records, *_ = served
    p = _conditions_pack(tmp_path)
    recs = chronos.emulate_etl(p)
    assert sorted({r["condition_id"] for r in recs}) == ["control", "treated"]
    studies[1] = study(7, p); records[7] = recs
    assert studies[1]["conditions"] == CONDITIONS
    assert cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "f")]) == 0
    rows = pd.read_csv(tmp_path / "f" / "site_rows.csv")
    assert list(rows.columns)[-1] == "Condition" and rows.Condition.tolist() == ["control", "treated"]
    assert rows.x2.tolist() == pytest.approx([9.0, 4.5], rel=1e-12)                                         # invented 900 / 100, then halved
    table = pd.read_csv(tmp_path / "f" / "conditions.csv")
    assert list(table.columns) == ["condition", "stimulus", "perturbation", "dose", "description"]
    assert table.condition.tolist() == ["control", "treated"] and table.perturbation.tolist()[1] == "inhibit:JAK1@0.5"
    assert json.loads((tmp_path / "f" / "data_ref.json").read_text())["conditions"] == ["control", "treated"]


def test_another_condition_in_the_records_is_refused(served, tmp_path):
    _, url, _, studies, records, *_ = served
    p = _conditions_pack(tmp_path)
    studies[1] = study(7, p)
    records[7] = [{**r, "condition_id": "other" if r["condition_id"] == "treated" else r["condition_id"]}
                  for r in chronos.emulate_etl(p)]
    with pytest.raises(chronos.StudyMismatch, match="not those of the pack"):
        chronos.fetch_study(url, p)


def test_records_with_and_without_a_condition_are_refused():
    recs = _records("hours"); recs[0]["condition_id"] = "control"
    with pytest.raises(ValueError, match="some records name a condition"):
        fetch.to_ms(recs, 0.0)


def test_build_does_not_make_a_multi_condition_project_yet(tmp_path):
    p = _conditions_pack(tmp_path)
    meta = json.loads((p / "metadata.json").read_text())
    ms, t_min, _ = fetch.to_ms(chronos.emulate_etl(p), meta["baseline_time"])
    with pytest.raises(ValueError, match="no drive per condition"):
        build.build_project(build.load_run(SPEC), ms, t_min, tmp_path / "proj")
    assert not (tmp_path / "proj").exists()
