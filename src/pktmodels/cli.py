"""pkt-models: study pack -> (ChronosPTM) -> fetch -> build -> (phoskintime fit) -> register."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import build as B, chronos, fetch as F, pack as P, publicexport as X, register as R
from .util import ROOT


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pkt-models"); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack", help="curated long CSV -> ChronosPTM study pack")
    for a in ("long_csv", "out_root", "key", "figure", "panel", "series_label"): p.add_argument(a)
    for a in ("uniprot", "gene", "ptm", "doi"): p.add_argument("--" + a, required=True)
    p.add_argument("--disease-doid", default="Unknown"); p.add_argument("--license", default="unknown", dest="license_id")
    f = sub.add_parser("fetch", help="ChronosPTM records -> data/ms rows + data_ref.json")
    f.add_argument("--api", help="base URL of ChronosPTM; the study is found by the pack's study key"); f.add_argument("--records"); f.add_argument("--pack", required=True)
    f.add_argument("--out", required=True); f.add_argument("--allow-imputed", action="store_true")
    f.add_argument("--emulate", action="store_true", help="offline: run the documented ETL steps on the pack instead of calling the API")
    b = sub.add_parser("build", help="run spec + fetched data -> PhosKinTime project"); b.add_argument("spec"); b.add_argument("fetched"); b.add_argument("--out", required=True)
    b.add_argument("--drive", help="fetched folder of the study that holds a measured drive")
    g = sub.add_parser("register", help="fitted bundle -> private/models/<study>/<run>/ (or models/ with --public) with RUN_CARD.json")
    g.add_argument("spec"); g.add_argument("bundle"); g.add_argument("fetched"); g.add_argument("--drive", help="fetched folder of a measured drive, as given to build"); g.add_argument("--allow-synthetic", action="store_true"); g.add_argument("--public", action="store_true", help="mark the run public: needs an open licence with attribution, records from the API and a bundle without local paths")
    e = sub.add_parser("export-public", help="numeric-only CSV + DATA_LICENSE.md, gated by licences/<key>.toml"); e.add_argument("long_csv"); e.add_argument("study_key"); e.add_argument("--out", required=True)
    sub.add_parser("index"); sub.add_parser("verify")
    a = ap.parse_args(argv)
    if a.cmd == "pack":
        print(P.pack(a.long_csv, a.out_root, a.key, a.figure, a.panel, a.series_label, uniprot=a.uniprot, gene=a.gene, ptm=a.ptm, doi=a.doi, disease_doid=a.disease_doid, license_id=a.license_id)); return 0
    if a.cmd == "fetch":
        meta = json.loads((Path(a.pack) / "metadata.json").read_text())
        study = {}
        if a.emulate:
            recs = chronos.emulate_etl(a.pack)
        elif a.records:
            recs = json.loads(Path(a.records).read_text())
        elif a.api:
            recs, study = chronos.fetch_study(a.api, a.pack)
        else:
            ap.error("fetch needs --api, --records or --emulate")
        unit = meta.get("time_unit", "hours")
        ms, t_min, ref = F.to_ms(recs, meta["baseline_time"], time_unit=unit, allow_imputed=a.allow_imputed, emulated=a.emulate)
        conditions = study.get("conditions") if a.api else chronos.options_of(meta)["conditions"]
        ref.update({"doi": meta.get("doi"), "data_origin": meta.get("data_origin"), "author_year": meta.get("author_year"), "study_id": study.get("id"), "study_name": study.get("name"), "api_url": a.api,
                    "api_version": study.get("api_version"), "api_mode": study.get("api_mode"), "impute": study.get("impute") if a.api else meta.get("impute", True),
                    "via": "emulated ETL (offline)" if a.emulate else ("records file" if a.records else "api")})
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        ms.to_csv(out / "site_rows.csv", index=False)
        for name, table in (("errors.csv", F.errors_table(recs, unit)), ("conditions.csv", F.conditions_table(conditions))):
            if table is not None:
                table.to_csv(out / name, index=False)
        (out / "data_ref.json").write_text(json.dumps({**ref, "times_min": t_min}, indent=2) + "\n"); print(out); return 0
    if a.cmd == "build":
        import pandas as pd
        spec = B.load_run(a.spec); ref = json.loads((Path(a.fetched) / "data_ref.json").read_text())
        print(B.build_project(spec, pd.read_csv(Path(a.fetched) / "site_rows.csv"), ref["times_min"], a.out, drive_data=B.load_drive(spec, a.drive))); return 0
    if a.cmd == "register":
        import pandas as pd
        spec = B.load_run(a.spec); ref = json.loads((Path(a.fetched) / "data_ref.json").read_text())
        print(R.register(a.bundle, spec, ref, site_rows=pd.read_csv(Path(a.fetched) / "site_rows.csv"), spec_path=a.spec, mechanism_path=ROOT / spec["model"]["mechanism"], allow_synthetic=a.allow_synthetic, visibility="public" if a.public else "private", drive_data=B.load_drive(spec, a.drive))); return 0
    if a.cmd == "export-public":
        print(X.export(a.long_csv, a.out, a.study_key)); return 0
    if a.cmd == "index":
        print(R.update_index()); return 0
    if a.cmd == "verify":
        e = R.verify(); print("OK" if not e else "\n".join(e)); return 1 if e else 0


if __name__ == "__main__":
    sys.exit(main())
