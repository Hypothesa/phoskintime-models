"""Optional: needs a chronosptm checkout (CHRONOSPTM_DIR) and pandas<3 (its ETL calls DataFrame.applymap, removed in pandas 3).
Run in a separate environment: uv venv --python 3.12 && uv pip install 'pandas<3' numpy sqlalchemy pytest && PYTHONPATH=src CHRONOSPTM_DIR=... pytest tests/test_etl_parity.py"""
import importlib.util, json, os, sys, types
from pathlib import Path
import pytest

DIR = os.environ.get("CHRONOSPTM_DIR")
pd = pytest.importorskip("pandas")
pytestmark = pytest.mark.skipif(not DIR or int(pd.__version__.split(".")[0]) >= 3, reason="needs CHRONOSPTM_DIR and pandas<3")


def test_emulated_etl_equals_real(tmp_path):
    import numpy as np
    from pktmodels import chronos, pack
    from pktmodels.util import ROOT
    p = pack.pack(ROOT / "tests" / "fixtures" / "synthetic_series.csv", tmp_path, "K", "Fig. 1", "D-right",
                  "Invented series", uniprot="P42229", gene="STAT5A", ptm="pY694", doi="x")
    meta = json.loads((p / "metadata.json").read_text())
    for n in ("backend", "backend.database", "backend.models"):
        sys.modules.setdefault(n, types.ModuleType(n))
    sys.modules["backend.database"].SessionLocal = None
    sys.modules["backend"].models = sys.modules["backend.models"]
    spec = importlib.util.spec_from_file_location("etl", Path(DIR) / "data_pipeline" / "etl_processor.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    E = m.ETLProcessor(meta["column_mapping"], "hours")
    agg, tps = E._aggregate_replicates(E._read_input(str(p / "data.csv")))
    imp, _ = E._impute_missing(E._baseline_normalize(agg, min(tps)))
    real = pd.Series(imp.iloc[0].to_numpy(), index=[float(c) for c in imp.columns]).sort_index()
    mine = pd.DataFrame(chronos.emulate_etl(p)).set_index("time_value").log2fc.sort_index()
    assert np.allclose(real.to_numpy(), mine.to_numpy(), atol=1e-12)
