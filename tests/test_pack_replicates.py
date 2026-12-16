"""pack needs one value per time. Repeated times used to shift every later value by one column and drop the last one."""
import pandas as pd, pytest
from pktmodels import pack
from pktmodels.util import ROOT

FIX = ROOT / "tests" / "fixtures"
ARGS = dict(uniprot="P42229", gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")


def _pack(csv, out, label):
    return pack.pack(csv, out, "Synthetic2026_demo", "Fig. 1", "D-right", label, **ARGS)


def test_repeated_times_are_refused_and_named(tmp_path):
    with pytest.raises(ValueError, match=r"repeated times.*0\.25, 2 h") as e:
        _pack(FIX / "synthetic_series_replicates.csv", tmp_path / "out", "Invented series with replicates")
    assert "900" not in str(e.value) and "920" not in str(e.value)      # times only, no values
    assert not (tmp_path / "out").exists()


def test_different_times_that_would_share_a_column_name_are_refused(tmp_path):
    d = pd.read_csv(FIX / "synthetic_series.csv"); d["time_h"] = d.time_h.astype(float)
    d.loc[3, "time_h"], d.loc[4, "time_h"] = 100.0001, 100.0002
    d.to_csv(tmp_path / "x.csv", index=False)
    with pytest.raises(ValueError, match=r"100\.0001, 100\.0002 h"):
        _pack(tmp_path / "x.csv", tmp_path / "out", "Invented series")


def test_one_value_per_time_still_packs_each_value_under_its_time(tmp_path):
    p = _pack(FIX / "synthetic_series.csv", tmp_path, "Invented series")
    row = pd.read_csv(p / "data.csv").iloc[0]
    src = pd.read_csv(FIX / "synthetic_series.csv")
    assert [row[f"pSTAT5_{t:g}h"] for t in src.time_h] == src.value.tolist()
