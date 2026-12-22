"""Runs only where the owner keeps the real digitized series in private/ (never committed)."""
import json, pytest
from tests.studykit import mapper
from pktmodels import chronos, fetch, pack
from pktmodels.util import ROOT

CSV = ROOT / "private" / "vujanac2026_stat5_timeseries.csv"
pytestmark = pytest.mark.skipif(not CSV.is_file(), reason="private/ data not present")


def test_vujanac_series_packs_and_roundtrips(tmp_path):
    p = pack.pack(CSV, tmp_path, "Vujanac2026_F1Dr_Treg_IL2pulse", "Fig. 1", "D-right", "IL-2 pulse Tregs", uniprot="P42229",
                  gene="STAT5A", ptm="pY694", doi="10.1126/scisignal.aeb3869", license_id="AAAS-exclusive")
    meta = json.loads((p / "metadata.json").read_text())
    assert meta["license"] == "AAAS-exclusive" and meta["redistribute"] is False
    obs, ref, ids = fetch.to_study(chronos.emulate_etl(p), meta["baseline_time"], mapper=mapper)
    assert obs.ptm_id.iloc[0].endswith("-Y-694-phospho") and ref["times"] == [0.0, 0.25, 1.0, 2.0, 3.0]
