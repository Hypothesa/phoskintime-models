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
    monkeypatch.syspath_prepend(DIR)
    from pktmodels import chronos, fetch, pack
    from pktmodels.util import ROOT
    p = pack.pack(ROOT / "tests" / "fixtures" / "synthetic_series.csv", tmp_path, "Synthetic2026_demo", "Fig. 1",
                  "D-right", "Invented series", uniprot="P42229", gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")
    meta = json.loads((p / "metadata.json").read_text())
    from backend import models as bm
    from backend.database import Base, SessionLocal, engine
    Base.metadata.create_all(bind=engine)
    spec = importlib.util.spec_from_file_location("etl", os.path.join(DIR, "data_pipeline", "etl_processor.py"))
    etl = importlib.util.module_from_spec(spec); spec.loader.exec_module(etl)
    with SessionLocal() as s:
        st = bm.Study(name=meta["study_name"], author_year="Synthetic2026_demo", disease_doid=meta["disease_doid"], condition=meta["condition"])
        st.study_metadata = json.dumps({k: meta[k] for k in ("license", "doi", "source", "baseline_time", "units")})
        s.add(bm.Study(name="Synthetic2026_demo_second: Invented series", author_year="Synthetic2026_demo_second", disease_doid="Unknown",
                       condition="Invented series"))      # a longer key: the exact lookup must not return it
        s.add(st); s.commit(); s.refresh(st); sid = st.id
        etl.ETLProcessor(meta["column_mapping"], "hours").process_file(str(p / "data.csv"), sid, meta["disease_doid"], meta["condition"], session=s)
    from fastapi.testclient import TestClient
    client = TestClient(importlib.import_module("backend.main").app)
    monkeypatch.setattr(chronos, "_get", lambda api, path, query, timeout: client.get(f"/api/v1/{path}", params=query).json())
    recs, study = chronos.fetch_study("", p)
    assert study["id"] == sid
    assert len(recs) == 4 and all(r["time_unit"] == "hours" and not r["is_imputed"] for r in recs)
    ms, t_min, _ = fetch.to_ms(recs, meta["baseline_time"])
    src = pd.read_csv(p / "curation" / "source_long.csv").sort_values("time_h")
    want = (src.value / src.value.iloc[0]).to_numpy()
    got = ms[[c for c in ms.columns if c.startswith("x")]].iloc[0].to_numpy()
    assert got == pytest.approx(want, rel=1e-9) and ms.Psite.iloc[0] == "Y_694" and t_min == [0.0, 15.0, 60.0, 120.0, 180.0]
