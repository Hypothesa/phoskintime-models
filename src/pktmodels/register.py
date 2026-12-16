"""Register a fitted run: check its bundle with the library, write RUN_CARD.json, copy the bundle in, update index.json.
Only facts are recorded; no result numbers are copied out of the bundle (read them from its tables)."""
from __future__ import annotations
import json, shutil, zipfile
from datetime import datetime, timezone
from pathlib import Path
from . import licence as L
from .fetch import is_emulated
from .util import ROOT, sha256_file


def _manifest(bundle: Path) -> dict:
    if bundle.suffix == ".zip":
        with zipfile.ZipFile(bundle) as z:
            name = next(n for n in z.namelist() if n.endswith("manifest.json") and n.count("/") <= 1)
            return json.loads(z.read(name))
    return json.loads((bundle / "manifest.json").read_text())


def register(bundle, spec: dict, data_ref: dict, *, spec_path, mechanism_path, run_record=None,
             allow_synthetic=False, visibility="private", root=ROOT) -> Path:
    from phoskintime.networkmodel import api
    bundle = Path(bundle)
    chk = api.check_bundle(bundle)
    if not chk.ok:
        raise ValueError(f"bundle failed the contract check: {chk.errors}")
    man = _manifest(bundle)
    codes = [w.get("code") for w in man.get("warnings", [])]
    if "synthetic" in codes and not allow_synthetic:
        raise ValueError("bundle is synthetic (invented numbers); refusing to register it as a model")
    run = spec["run"]
    if visibility not in ("private", "public"):
        raise ValueError("visibility must be 'private' or 'public'")
    emulated = is_emulated(data_ref)
    if visibility == "public" and emulated:
        raise ValueError("the records were emulated, not served by ChronosPTM; refusing to register the run as public")
    try:
        lic = L.load(run["study_key"], root)
    except L.LicenceError:
        if visibility == "public":
            raise
        lic = {"license": "unknown", "redistribute_data": False, "numeric_values_ok": False, "doi": None, "attribution": ""}
    if visibility == "public" and not L.may_publish_bundle(lic):
        raise L.LicenceError(f"{run['study_key']}: licence {lic['license']!r} does not allow publishing a bundle "
                             "(it embeds the input series); register it as private")
    dst = Path(root) / "models" / run["study_key"] / run["id"]
    if dst.exists():
        raise FileExistsError(f"{dst} exists; registered runs are immutable, use a new run id")
    dst.mkdir(parents=True)
    shutil.copy2(bundle, dst / bundle.name)
    shutil.copy2(spec_path, dst / "run_spec.toml")
    shutil.copy2(mechanism_path, dst / Path(mechanism_path).name)
    card = {
        "card_version": 1, "study_key": run["study_key"], "run_id": run["id"],
        "registered_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "bundle": {"file": bundle.name, "sha256": sha256_file(dst / bundle.name), "bundle_schema": man.get("bundle_schema"),
                   "bundle_id": man.get("bundle_id"), "model": man.get("model"), "warnings": man.get("warnings", [])},
        "producer": man.get("producer"),
        "visibility": visibility,
        "licence": {k: lic.get(k) for k in ("doi", "license", "redistribute_data", "numeric_values_ok")},
        "data_source": {"source": data_ref.get("source"), "emulated": emulated},
        "data_ref": data_ref,
        "prescribed_inputs": spec["prescribed"],
        "mechanism": {"file": Path(mechanism_path).name, "sha256": sha256_file(mechanism_path)},
        "run_spec_sha256": sha256_file(dst / "run_spec.toml"),
        "bundle_check": {"ok": chk.ok, "warnings": list(getattr(chk, "warnings", []))},
        "run_record": run_record,
        "open_with": {"phoskintime_vis": f"open {bundle.name} in phoskintime-vis (Open bundle)",
                      "phoskintime_app": "phoskintime app --workspace <folder with the unzipped project>"},
    }
    (dst / "RUN_CARD.json").write_text(json.dumps(card, indent=2, sort_keys=True) + "\n")
    update_index(root)
    return dst / "RUN_CARD.json"


def update_index(root=ROOT) -> Path:
    root = Path(root)
    entries = []
    for c in sorted((root / "models").glob("*/*/RUN_CARD.json")):
        d = json.loads(c.read_text())
        entries.append({"study_key": d["study_key"], "run_id": d["run_id"], "path": str(c.parent.relative_to(root)),
                        "bundle": d["bundle"]["file"], "bundle_sha256": d["bundle"]["sha256"],
                        "doi": d["data_ref"].get("doi"), "phoskintime_version": (d.get("producer") or {}).get("phoskintime_version"),
                        "visibility": d.get("visibility", "private"),
                        "license": (d.get("licence") or {}).get("license"),
                        "synthetic": "synthetic" in [w.get("code") for w in d["bundle"]["warnings"]]})
    out = root / "index.json"
    out.write_text(json.dumps({"format": "phoskintime-models-index/1", "runs": entries}, indent=2) + "\n")
    return out


def verify(root=ROOT) -> list[str]:
    root = Path(root); errs = []
    for c in sorted((root / "models").glob("*/*/RUN_CARD.json")):
        d = json.loads(c.read_text())
        b = c.parent / d["bundle"]["file"]
        if not b.is_file():
            errs.append(f"{c.parent}: bundle missing"); continue
        if sha256_file(b) != d["bundle"]["sha256"]:
            errs.append(f"{c.parent}: bundle sha256 changed")
        if sha256_file(c.parent / "run_spec.toml") != d["run_spec_sha256"]:
            errs.append(f"{c.parent}: run_spec changed")
        if sha256_file(c.parent / d["mechanism"]["file"]) != d["mechanism"]["sha256"]:
            errs.append(f"{c.parent}: mechanism changed")
        lic = d.get("licence") or {}
        if d.get("visibility") == "public" and not lic.get("redistribute_data"):
            errs.append(f"{c.parent}: marked public but the licence does not allow redistributing the data")
        if not d.get("licence"):
            errs.append(f"{c.parent}: run card has no licence block")
    idx = json.loads((root / "index.json").read_text()) if (root / "index.json").is_file() else {"runs": []}
    if len(idx["runs"]) != len(list((root / "models").glob("*/*/RUN_CARD.json"))):
        errs.append("index.json is out of date (run: pkt-models index)")
    return errs
