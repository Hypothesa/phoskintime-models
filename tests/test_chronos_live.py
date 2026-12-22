"""Optional end-to-end: packs -> ChronosPTM's real ingest.py and ETL into SQLite -> its real FastAPI endpoints (TestClient)
-> kit fetch, against ChronosPTM API 1.2 or later (chronosptm 0.1.1). Invented numbers.
Needs a chronosptm checkout (CHRONOSPTM_DIR), sqlalchemy, fastapi, httpx, python-multipart.
Not covered: Postgres, docker, Alembic, DVC, the frontend.
Run in its own process: PYTHONPATH=src:. CHRONOSPTM_DIR=... pytest tests/test_chronos_live.py"""
import importlib, json, os, shutil
import pytest

DIR = os.environ.get("CHRONOSPTM_DIR")
pd = pytest.importorskip("pandas")
for mod in ("sqlalchemy", "fastapi", "httpx", "multipart"):
    pytest.importorskip(mod)
pytestmark = pytest.mark.skipif(not DIR, reason="needs CHRONOSPTM_DIR")

KEY = "Synthetic2026_demo"


def test_packs_through_the_real_ingest_and_api_to_ms(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path/'c.db'}")
    monkeypatch.syspath_prepend(DIR)
    from pktmodels import chronos, fetch
    from tests.studykit import mapper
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
    assert (study["api_mode"], study["key"], study["impute"]) == ("local", KEY, False) and study["api_version"].startswith("1.")
    assert len(recs) == 5 and all(        # /records serves the baseline value too
        r["time_unit"] == "hours" and not r["is_imputed"] and r["study_key"] == KEY for r in recs)
    obs, ref, ids = fetch.to_study(recs, 0.0, mapper=mapper)
    src = pd.read_csv(packs["plain"] / "curation" / "source_long.csv").sort_values("time_h")
    assert 2.0 ** obs.sort_values("time").value.to_numpy() == pytest.approx((src.value / src.value.iloc[0]).to_numpy(), rel=1e-9)
    assert set(obs.ptm_id) == {"P42229-Y-694-phospho"} and ref["times"] == [0.0, 0.25, 1.0, 2.0, 3.0]

    recs, _ = chronos.fetch_study("", packs["errors"])
    errors = fetch.errors_table(recs)      # /records gives the replicate and the baseline value's error as well
    errors = errors[errors.time_min > 0].drop(columns="replicate").reset_index(drop=True)
    emulated = fetch.errors_table(chronos.emulate_etl(packs["errors"]))
    pd.testing.assert_frame_equal(errors, emulated)
    assert errors.error.tolist() == [50.0, 40.0, 30.0, 20.0] and set(errors.error_type) == {"SD"}

    recs, study = chronos.fetch_study("", packs["conditions"])
    obs, ref, ids = fetch.to_study(recs, 0.0, mapper=mapper)
    emulated, *_ = fetch.to_study(chronos.emulate_etl(packs["conditions"]), 0.0, mapper=mapper)
    assert ref["conditions"] == ["control", "treated"]
    # the emulated ETL has no replicate; /records numbers the single one
    pd.testing.assert_frame_equal(obs.assign(replicate=""), emulated.assign(replicate=""), rtol=1e-12)
    assert fetch.conditions_table(study["conditions"]).condition.tolist() == ["control", "treated"]
