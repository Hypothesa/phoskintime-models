"""Optional end-to-end: pack -> real ChronosPTM ETL into SQLite -> real FastAPI endpoints (TestClient) -> kit fetch.
Needs a chronosptm checkout (CHRONOSPTM_DIR), pandas<3, sqlalchemy, fastapi, httpx, python-multipart.
Not covered: Postgres, docker, Alembic, DVC, ingest.py (it cannot be imported, see docs/GAPS.md G5), the frontend.
Run in its own process: PYTHONPATH=src CHRONOSPTM_DIR=... pytest tests/test_chronos_live.py"""
import importlib, importlib.util, json, os, sys
import pytest

DIR = os.environ.get("CHRONOSPTM_DIR")
pd = pytest.importorskip("pandas")
for mod in ("sqlalchemy", "fastapi", "httpx", "multipart"):
    pytest.importorskip(mod)
pytestmark = pytest.mark.skipif(not DIR or int(pd.__version__.split(".")[0]) >= 3, reason="needs CHRONOSPTM_DIR and pandas<3")


def test_pack_to_api_to_ms(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path/'c.db'}")
    monkeypatch.syspath_prepend(DIR); monkeypatch.syspath_prepend(os.path.join(DIR, "backend"))
    from pktmodels import fetch, pack
    from pktmodels.util import ROOT
    p = pack.pack(ROOT / "tests" / "fixtures" / "synthetic_series.csv", tmp_path, "Synthetic2026_demo", "Fig. 1",
                  "D-right", "Invented series", uniprot="P42229", gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")
    meta = json.loads((p / "metadata.json").read_text())
    import backend, database                         # noqa: F401  (top-level `database`/`models`, as main.py uses them)
    from backend import models as bm
    database.Base.metadata.create_all(bind=database.engine)
    from backend.database import SessionLocal
    spec = importlib.util.spec_from_file_location("etl", os.path.join(DIR, "data_pipeline", "etl_processor.py"))
    etl = importlib.util.module_from_spec(spec); spec.loader.exec_module(etl)
    with SessionLocal() as s:
        st = bm.Study(name=meta["study_name"], author_year="Synthetic2026_demo", disease_doid="Unknown", condition="x")
        s.add(st); s.commit(); s.refresh(st); sid = st.id
        etl.ETLProcessor(meta["column_mapping"], "hours").process_file(str(p / "data.csv"), sid, "Unknown", "x", session=s)
    from fastapi.testclient import TestClient
    client = TestClient(importlib.import_module("backend.main").app)
    recs = client.get("/api/v1/visualize", params={"study_id": sid, "gene": "STAT5A"}).json()
    assert len(recs) == 4 and all(r["time_unit"] == "hours" and not r["is_imputed"] for r in recs)
    ms, t_min, _ = fetch.to_ms(recs, meta["baseline_time"])
    src = pd.read_csv(p / "curation" / "source_long.csv").sort_values("time_h")
    want = (src.value / src.value.iloc[0]).to_numpy()
    got = ms[[c for c in ms.columns if c.startswith("x")]].iloc[0].to_numpy()
    assert got == pytest.approx(want, rel=1e-9) and ms.Psite.iloc[0] == "Y_694" and t_min == [0.0, 15.0, 60.0, 120.0, 180.0]
