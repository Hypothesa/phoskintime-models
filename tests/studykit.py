"""Invented fetched folders, study folders and stub bundles for the tests. Nothing here is a fit, and no network or id is real.

The stub bundle records what a real 1.6 bundle of `phoskintime.study.run` records about itself: the run folder's name, the
sha256 of every file of the study folder, the network's manifest and the multistart status. No library is needed to make it."""
import copy, hashlib, importlib.util, json, shutil, types, zipfile
from pathlib import Path
import pandas as pd
import tomlkit
from pktmodels import build, fetch, register
from pktmodels.util import ROOT

KEY, DRIVE_KEY = "Synthetic2026_demo", "Synthetic2026_drive"
TIMES = [0.25, 1.0, 2.0, 3.0]                     # hours after the baseline at 0
VALUES = [2.32, 2.0, 1.58, 1.0]                   # log2 fold changes, invented
SITE_ID = "P42229-Y-694-phospho"
MECH = ROOT / "examples" / "study_demo" / "mechanism.toml"
_spec = importlib.util.spec_from_file_location("study_demo_example", ROOT / "examples" / "study_demo" / "example.py")
example = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(example)

SPEC = {"run": {"id": "r1", "study_key": KEY, "kinase": "K00001"}, "model": {"mechanism": "mechanism.toml"},
        "network": {"path": "network"},
        "prescribed": {"protein_pool": "conserved", "drive": {"kind": "exp_decay", "k_per_min": 0.02, "note": "invented"}},
        "fit": {"seed": 42, "initial_condition_policy": "model_defaults"}}


def mapper(table):
    """Stands in for `ptmweave map`: every row maps, except an accession that starts with BAD or has a number (-1)."""
    out = []
    for i, r in enumerate(table.to_dict("records"), 1):
        acc = r["protein"]
        status = "unknown" if acc.startswith("BAD") else "isoform" if "-" in acc else "ok"
        site = f"-{r['residue']}-{r['position']}-{r['ptm']}" if r["residue"] else ""
        out.append({"input_row": i, "input": f"{acc} {r['residue']}{r['position']} {r['ptm']}".strip(),
                    "id": f"{acc}{site}" if status == "ok" else "", "status": status,
                    "reason": {"ok": "", "unknown": "not in the table", "isoform": "a numbered isoform"}[status]})
    return pd.DataFrame(out)


def records(values=VALUES, times=TIMES, *, acc="P42229", gene="STAT5A", residue="Y694", unit="hours", condition=None, **extra):
    return [{"protein_ptm": f"{gene}_{residue}", "uniprot_id": acc, "gene_name": gene, "modification_type": "Phosphorylation",
             "residue": residue, "time_value": float(t), "time_unit": unit, "log2fc": float(v), "is_imputed": False,
             "baseline_time": 0.0, "condition_id": condition, "error": None, "error_type": None, "n": None, **extra}
            for t, v in zip(times, values)]


def write_fetched(folder, recs=None, *, ref=None, key=KEY, unit="hours", conditions=None):
    """A fetched folder, as `pkt-models fetch` writes it. `ref` overrides data_ref keys."""
    obs, data_ref, ids = fetch.to_study(recs or records(unit=unit), 0.0, mapper=mapper, time_unit=unit)
    data_ref.update({"doi": "10.0000/synthetic", "data_origin": "invented", "author_year": key, "via": "api", **(ref or {})})
    folder = Path(folder)
    fetch.write_fetched(folder, obs, data_ref, ids, fetch.conditions_table(conditions))
    (folder / "data_ref.json").write_text(json.dumps({k: v for k, v in data_ref.items() if v is not ...}))
    return folder


def spec(**changes):
    s = copy.deepcopy(SPEC)
    for table, values in changes.items():
        s[table] = {**s.get(table, {}), **values}
    return s


def write_study(folder, s, fetched, drive=None, network=True):
    """What `pkt-models build` writes, without the library's templates and check."""
    folder = Path(folder); folder.mkdir(parents=True)
    sheets, ref = build.fetched_data(fetched)
    tables, prescribed = build.study_tables(s, sheets, ref, build.load_drive(s, drive))
    with pd.ExcelWriter(folder / "data.xlsx") as xw:
        for name, table in tables.items():
            table.to_excel(xw, sheet_name=name, index=False)
    (folder / "config.toml").write_text(tomlkit.dumps({"study": {"name": s["run"]["id"]}, **build.settings(s, prescribed, build.measured_layers(sheets))}))
    for name in fetch.ID_FILES:
        shutil.copy(Path(fetched) / name, folder / name)
    shutil.copy(MECH, folder / "mechanism.toml")
    if network:
        example.write_network(folder / "network", acc="P42229")
    return folder


def write_bundle(path, study_dir, run_id, *, folder="/somewhere", schema="1.6", fitted=True, starts=None, accepted=1,
                 exhausted=0, warnings=(), extra=None, reference=False, members=None,
                 metadata=None):
    study_dir = Path(study_dir)
    files = register._folder_files(study_dir)
    manifest = {"bundle_schema": schema, "fitted": fitted, "warnings": [{"code": c} for c in warnings],
                "study": {"files_sha256": files, "network": "network" if (study_dir / "network").is_dir() else None}, **(extra or {})}
    meta = {"output_directory": f"{folder}/runs/{run_id}", "multistart": {
        "starts": starts or [{"selected_best": True, "convergence_status": "converged"}], "accepted_starts": accepted,
        "budget_exhausted": exhausted}, **(metadata or {})}
    if reference:
        manifest["study"]["network_storage"] = "reference"
    if members and "provenance/metadata.json" in members:
        meta.update(json.loads(members.pop("provenance/metadata.json")))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(f"{run_id}.pkt/manifest.json", json.dumps(manifest))
        z.writestr(f"{run_id}.pkt/provenance/metadata.json", json.dumps(meta))
        for name, body in (members or {}).items():
            z.writestr(f"{run_id}.pkt/{name}", body)
        if reference:
            hashes = {f.name: register.sha256_file(f) for f in (study_dir / "network").iterdir()}
            z.writestr(f"{run_id}.pkt/provenance/study/folder/network/network_reference.json", json.dumps({"files_sha256": hashes}))
        if (study_dir / "network").is_dir():
            z.writestr(f"{run_id}.pkt/provenance/study/folder/network/manifest.json", (study_dir / "network" / "manifest.json").read_text())
    return Path(path)


def kit(tmp_path, monkeypatch, root=None):
    """A temporary registry and `go()`: fetch, write the study folder, stub the bundle, register. The library's bundle check
    is replaced."""
    from pktmodels.pkt import api as _api; api = _api()
    monkeypatch.setattr(api, "check_bundle", lambda b: types.SimpleNamespace(ok=True, errors=[], warnings=[]))
    root = Path(root or tmp_path / "root"); (root / "licences").mkdir(parents=True, exist_ok=True)
    if not (root / "licences" / f"{KEY}.toml").is_file():
        shutil.copy(ROOT / "licences" / f"{KEY}.toml", root / "licences")
    count = iter(range(10_000))

    def go(s=None, *, visibility="private", recs=None, ref=None, key=KEY, network=True, terms=None, drive=None,
           bundle_args=None, ran=None, **register_args):
        """ran: the spec the study folder was built from, when it differs from the one handed to register."""
        s = s or spec(); ran = ran or s
        work = tmp_path / f"w{next(count)}"; work.mkdir()
        fetched = write_fetched(work / "fetched", recs, ref=ref, key=key)
        study = write_study(work / "study", ran, fetched, drive, network)
        if terms is not None:
            m = json.loads((study / "network" / "manifest.json").read_text()); m["licences"] = terms
            (study / "network" / "manifest.json").write_text(json.dumps(m))
        bundle = write_bundle(work / "b.pkt.zip", study, **{"run_id": s["run"]["id"], **(bundle_args or {})})
        spec_path = work / "spec.toml"; spec_path.write_text(tomlkit.dumps(s))
        return register.register(bundle, s, fetched, study, spec_path=spec_path, mechanism_path=MECH, visibility=visibility,
                                 root=root, drive=drive, **register_args)

    def refused(error, match, **kw):
        with pytest.raises(error, match=match):
            go(**kw)
        assert not (root / "models").exists() and not (root / "private").exists()
    import pytest
    return types.SimpleNamespace(go=go, refused=refused, root=root)
