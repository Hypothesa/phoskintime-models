"""Optional end-to-end: packs -> ChronosPTM's real ingest.py and ETL into SQLite -> its real FastAPI endpoints (TestClient)
-> kit fetch, against ChronosPTM API 1.1 (chronosptm da033c8 or later). Invented numbers.
Needs a chronosptm checkout (CHRONOSPTM_DIR), pandas<3, sqlalchemy, fastapi, httpx, python-multipart.
Not covered: Postgres, docker, Alembic, DVC, the frontend.
Run in its own process: PYTHONPATH=src:. CHRONOSPTM_DIR=... pytest tests/test_chronos_live.py"""
import importlib, json, os, shutil
import pytest

DIR = os.environ.get("CHRONOSPTM_DIR")
pd = pytest.importorskip("pandas")
for mod in ("sqlalchemy", "fastapi", "httpx", "multipart"):
    pytest.importorskip(mod)
pytestmark = pytest.mark.skipif(not DIR or int(pd.__version__.split(".")[0]) >= 3, reason="needs CHRONOSPTM_DIR and pandas<3")

KEY = "Synthetic2026_demo"


def test_packs_through_the_real_ingest_and_api_to_ms(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path/'c.db'}")
    monkeypatch.syspath_prepend(DIR)
    from pktmodels import chronos, fetch
    from tests.test_chronos_v11 import _conditions_pack, _pack, _with_errors
    packs = {"plain": _pack(tmp_path / "a"), "errors": _pack(tmp_path / "b", _with_errors(tmp_path), key=f"{KEY}_errors"),
             "conditions": _conditions_pack(tmp_path / "c")}
    for p in packs.values():
        meta = json.loads((p / "metadata.json").read_text())
        assert meta["impute"] is False
    # the conditions pack has the plain pack's key: give it its own
    c = packs["conditions"]; ckey = f"{KEY}_conditions"
    meta = json.loads((c / "metadata.json").read_text())
    meta.update(author_year=ckey, study_name=f"{ckey}: Invented series")
    (c / "metadata.json").write_text(json.dumps(meta)); packs["conditions"] = c.rename(c.with_name(ckey))
    assets = tmp_path / "assets"; assets.mkdir()
    for p in packs.values():
        shutil.copytree(p, assets / p.name)

    from backend.database import Base, engine
    Base.metadata.create_all(bind=engine)
    ingest = importlib.import_module("data_pipeline.ingest")
    monkeypatch.setattr(ingest, "ASSETS_DIR", assets)
    ingest.process_all_folders()
    out = capsys.readouterr().out
    assert out.count("Successfully ingested") == 3, out
    assert "4 rows read" not in out and "1 rows read, 1 stored, 0 dropped; 0 values imputed" in out

    from fastapi.testclient import TestClient
    client = TestClient(importlib.import_module("backend.main").app)
    monkeypatch.setattr(chronos, "_get", lambda api, path, query, timeout:
                        client.get(path if path.startswith("/") else f"/api/v1/{path}", params=query).json())

    recs, study = chronos.fetch_study("", packs["plain"])
    assert (study["api_version"], study["api_mode"], study["key"], study["impute"]) == ("1.1", "local", KEY, False)
    assert len(recs) == 4 and all(r["time_unit"] == "hours" and not r["is_imputed"] and r["study_key"] == KEY for r in recs)
    ms, t_min, _ = fetch.to_ms(recs, 0.0)
    src = pd.read_csv(packs["plain"] / "curation" / "source_long.csv").sort_values("time_h")
    want = (src.value / src.value.iloc[0]).to_numpy()
    got = ms[[c for c in ms.columns if c.startswith("x")]].iloc[0].to_numpy()
    assert got == pytest.approx(want, rel=1e-9) and ms.Psite.iloc[0] == "Y_694" and t_min == [0.0, 15.0, 60.0, 120.0, 180.0]

    recs, _ = chronos.fetch_study("", packs["errors"])
    errors = fetch.errors_table(recs)
    emulated = fetch.errors_table(chronos.emulate_etl(packs["errors"]))
    pd.testing.assert_frame_equal(errors, emulated)
    assert errors.error.tolist() == [50.0, 40.0, 30.0, 20.0] and set(errors.error_type) == {"SD"}

    recs, study = chronos.fetch_study("", packs["conditions"])
    ms, _, ref = fetch.to_ms(recs, 0.0)
    assert ms.Condition.tolist() == ["control", "treated"] and ref["conditions"] == ["control", "treated"]
    emulated, _, _ = fetch.to_ms(chronos.emulate_etl(packs["conditions"]), 0.0)
    pd.testing.assert_frame_equal(ms, emulated, rtol=1e-12)
    assert fetch.conditions_table(study["conditions"]).condition.tolist() == ["control", "treated"]
