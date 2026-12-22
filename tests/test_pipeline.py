import json, shutil
from pathlib import Path
import pandas as pd, pytest
from pktmodels import pack, chronos, fetch, register
from pktmodels.util import ROOT
from tests.studykit import mapper, records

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
    obs, ref, ids = fetch.to_study(chronos.emulate_etl(packed), meta["baseline_time"], mapper=mapper)
    assert set(obs.ptm_id) == {"P42229-Y-694-phospho"} and ref["study_time_unit"] == "h" and ref["value_type"] == "log2_fc"
    src = pd.read_csv(packed / "curation" / "source_long.csv").sort_values("time_h")
    assert 2.0 ** obs.sort_values("time").value.to_numpy() == pytest.approx((src.value / src.value.iloc[0]).to_numpy(), rel=1e-9)


def test_data_xlsx_names_times_by_their_value_and_declares_unit_and_type(packed, tmp_path):
    obs, ref, ids = fetch.to_study(chronos.emulate_etl(packed), 0.0, mapper=mapper)
    fetch.write_fetched(tmp_path, obs, ref, ids)
    sheets = fetch.read_sheets(tmp_path / "data.xlsx")
    assert [str(c) for c in sheets["phospho"].columns] == ["protein", "gene", "residue", "position", "ptm", "0", "0.25", "1", "2", "3"]
    assert sheets["meta"].iloc[0][["sheet", "time_unit", "value_type"]].tolist() == ["phospho", "h", "log2_fc"]
    ask, got = (pd.read_csv(tmp_path / n, dtype=str, keep_default_na=False) for n in fetch.ID_FILES)
    assert ask.values.tolist() == [["P42229", "STAT5A", "Y", "694", "phospho"]] and got.id.tolist() == ["P42229-Y-694-phospho"]
    long = pd.read_csv(tmp_path / "long.csv")
    assert list(long.columns) == ["site_id", "condition", "replicate", "time", "value"] and long.value.iloc[0] == 0.0


def test_imputed_points_are_sent_as_missing_and_counted():
    recs = records(); recs[1]["is_imputed"] = True
    obs, ref, ids = fetch.to_study(recs, 0.0, mapper=mapper)
    assert ref["n_imputed_left_out"] == 1 and sorted(obs.time) == [0.0, 0.25, 2.0, 3.0]


def test_unmapped_sites_are_counted_by_status_and_kept_without_an_id(tmp_path):
    recs = records() + records(acc="BAD001", gene="GENEX", residue="S9") + records(acc="P42229-1") + records(acc="P42229-2")
    obs, ref, ids = fetch.to_study(recs, 0.0, mapper=mapper)
    assert ref["n_unmapped_records"] == 12 and ref["unmapped_by_status"] == {"isoform": 2, "unknown": 1} and ref["n_sites"] == 1
    assert {u["gene"]: u["status"] for u in ref["unmapped"]}["GENEX"] == "unknown"
    assert set(obs[obs.ptm_id.notna()].protein) == {"P42229"}
    fetch.write_fetched(tmp_path, obs, ref, ids)
    assert len(fetch.read_sheets(tmp_path / "data.xlsx")["phospho"]) == 4 and pd.read_csv(tmp_path / "long.csv").site_id.nunique() == 1
    with pytest.raises(ValueError, match="no observation left"):
        fetch.to_study(records(acc="BAD001"), 0.0, mapper=mapper)


def test_a_second_value_for_one_site_and_time_is_refused_not_picked():
    with pytest.raises(ValueError, match="none is picked"):
        fetch.to_study(records() + records([9.0] * 4), 0.0, mapper=mapper)
    obs, ref, ids = fetch.to_study(records(replicate="a") + records([9.0] * 4, replicate="b"), 0.0, mapper=mapper)
    assert ref["replicates"] == ["a", "b"] and len(obs) == 10


def test_minutes_hours_guard():
    with pytest.raises(ValueError, match="time_unit"):
        fetch.to_study(records(unit="minutes"), 0.0, mapper=mapper)


@pytest.mark.parametrize("bad", ["S_473", "pS473", "473", ""])
def test_a_residue_the_mapping_cannot_read_is_left_out_not_repaired(bad):
    seen = []

    def strict(table):
        seen.extend(table.to_dict("records"))
        return mapper(table).assign(status=["ok" if str(r["position"]).isdigit() else "unknown" for r in seen])
    with pytest.raises(ValueError, match="no observation left"):
        fetch.to_study(records(residue=bad), 0.0, mapper=strict)
    assert seen[0]["position"] == ""


def test_register_refuses_bad_bundle(tmp_path):
    bad = tmp_path / "x.pkt.zip"; bad.write_bytes(b"not a zip")
    with pytest.raises(Exception):
        register.register(bad, {}, tmp_path, tmp_path, spec_path=bad, mechanism_path=bad, root=tmp_path)
