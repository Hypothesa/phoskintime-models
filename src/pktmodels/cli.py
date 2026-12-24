"""pkt-models: study pack -> (ChronosPTM) -> fetch -> build -> (phoskintime fit) -> register."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import build as B, chronos, fetch as F, pack as P, publicexport as X, register as R, weave
from .util import ROOT


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pkt-models"); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack", help="curated long CSV -> ChronosPTM study pack")
    for a in ("long_csv", "out_root", "key", "figure", "panel", "series_label"): p.add_argument(a)
    for a in ("uniprot", "gene", "ptm", "doi"): p.add_argument("--" + a, required=True)
    p.add_argument("--disease-doid", default="Unknown"); p.add_argument("--license", default="unknown", dest="license_id")
    p.add_argument("--value-type", help="what the values are (written to metadata.json), such as intensity")
    f = sub.add_parser("fetch", help="ChronosPTM records -> data.xlsx, long.csv (ptmcurve) and data_ref.json")
    f.add_argument("--api", help="base URL of ChronosPTM; the study is found by the pack's study key"); f.add_argument("--records"); f.add_argument("--pack", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--emulate", action="store_true", help="offline: run the documented ETL steps on the pack instead of calling the API")
    f.add_argument("--mapping", help="ptmweave identifier mapping table (default: ptmweave's cached UniProt table)"); f.add_argument("--cache", help="ptmweave cache folder"); f.add_argument("--offline", action="store_true")
    b = sub.add_parser("build", help="run spec + fetched data -> study folder (phoskintime.study)"); b.add_argument("spec"); b.add_argument("fetched"); b.add_argument("--out", required=True)
    b.add_argument("--drive", help="fetched folder of the study that holds a measured drive")
    b.add_argument("--mapping"); b.add_argument("--cache"); b.add_argument("--offline", action="store_true")
    b.add_argument("--allow-network-mismatch", action="store_true", help="take KinOpt/TFOpt results not shown to come from the study's network")
    b.add_argument("--legacy", action="store_true", help="the 0.7.1 project builder (one release only; needs phoskintime 0.7.1)")
    g = sub.add_parser("register", help="fitted bundle -> private/models/<study>/<run>/ (or models/ with --public) with RUN_CARD.json")
    g.add_argument("spec"); g.add_argument("bundle"); g.add_argument("fetched"); g.add_argument("study_dir", help="the study folder the run used")
    g.add_argument("--drive", help="fetched folder of a measured drive, as given to build"); g.add_argument("--allow-synthetic", action="store_true")
    g.add_argument("--allow-network-mismatch", action="store_true", help="as for build; written into the run card")
    g.add_argument("--allow-unconverged", action="store_true", help="register a run that used up its budget; the card says so first")
    g.add_argument("--unfitted", action="store_true", help="a run without fitted parameters: kept apart, never listed as a model")
    g.add_argument("--public", action="store_true", help="mark the run public: needs an open licence with attribution, records from the API, a redistributable network and a bundle without local paths")
    e = sub.add_parser("export-public", help="numeric-only CSV + DATA_LICENSE.md, gated by licences/<key>.toml"); e.add_argument("long_csv"); e.add_argument("study_key"); e.add_argument("--out", required=True)
    sub.add_parser("index"); sub.add_parser("verify")
    pg = sub.add_parser("page", help="serve a run's results page again, to save its results (default .run/pktmodels/latest)")
    pg.add_argument("run", nargs="?"); pg.add_argument("--port", type=int, default=0)
    a = ap.parse_args(argv)
    if a.cmd == "pack":
        print(P.pack(a.long_csv, a.out_root, a.key, a.figure, a.panel, a.series_label, uniprot=a.uniprot, gene=a.gene, ptm=a.ptm, doi=a.doi, disease_doid=a.disease_doid, license_id=a.license_id, value_type=a.value_type)); return 0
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
        obs, ref, ids = F.to_study(recs, meta["baseline_time"], mapper=weave.mapper(a.mapping, a.cache, a.offline), time_unit=unit, emulated=a.emulate)
        conditions = study.get("conditions") if a.api else chronos.options_of(meta)["conditions"]
        ref.update({"doi": meta.get("doi"), "data_origin": meta.get("data_origin"), "author_year": meta.get("author_year"), "study_id": study.get("id"), "study_name": study.get("name"), "api_url": a.api,
                    "api_version": study.get("api_version"), "api_mode": study.get("api_mode"), "impute": study.get("impute") if a.api else meta.get("impute", True),
                    "ptmweave_version": weave.version(), "via": "emulated ETL (offline)" if a.emulate else ("records file" if a.records else "api")})
        out = Path(a.out)
        F.write_fetched(out, obs, ref, ids, F.conditions_table(conditions))
        if (errors := F.errors_table(recs, unit)) is not None:
            errors.to_csv(out / "errors.csv", index=False)
        (out / "data_ref.json").write_text(json.dumps(ref, indent=2) + "\n")
        print(f"{out}: {ref['layers']} entities per layer; {ref['n_unmapped_records']} records without a canonical id "
              f"{ref['unmapped_by_status'] or ''} (in ids.csv, left out of the fit); {ref['n_imputed_left_out']} imputed values left out")
        return 0
    if a.cmd == "build":
        spec = B.load_run(a.spec)
        if a.legacy:
            from . import legacy
            print(f"{legacy.build_project(spec, a.fetched, a.out)}\nlegacy 0.7.1 project; `register` does not take it")
            return 0
        folder = B.build_study(spec, a.fetched, a.out, spec_path=a.spec, drive=a.drive, mapping=a.mapping, cache=a.cache,
                               offline=a.offline, allow_network_mismatch=a.allow_network_mismatch)
        print(f"{folder}\nstudy check passed. The fit is yours to run:\n{B.run_command(folder, spec['run']['id'])}")
        return 0
    if a.cmd == "register":
        spec = B.load_run(a.spec)
        print(R.register(a.bundle, spec, a.fetched, a.study_dir, spec_path=a.spec, mechanism_path=ROOT / spec["model"]["mechanism"], allow_synthetic=a.allow_synthetic,
                         allow_unconverged=a.allow_unconverged, unfitted=a.unfitted, allow_network_mismatch=a.allow_network_mismatch, visibility="public" if a.public else "private", drive=a.drive))
        return 0
    if a.cmd == "export-public":
        print(X.export(a.long_csv, a.out, a.study_key)); return 0
    if a.cmd == "index":
        print(R.update_index()); return 0
    if a.cmd == "page":
        from . import page
        page.Server(page.Page(page.run_folder(a.run) / "page"), a.port).serve_forever(); return 0
    if a.cmd == "verify":
        e = R.verify(); print("OK" if not e else "\n".join(e)); return 1 if e else 0


if __name__ == "__main__":
    sys.exit(main())
