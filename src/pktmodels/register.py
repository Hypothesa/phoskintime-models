"""Register a fitted run: check its bundle with the library, write RUN_CARD.json, copy the bundle in, update index.json.
Only facts are recorded; no result numbers are copied out of the bundle (read them from its tables)."""
from __future__ import annotations
import hashlib, io, json, re, shutil, zipfile
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from . import licence as L
from .build import fit_options, input_table
from .fetch import SOURCE_REAL, is_emulated
from .util import ROOT, sha256_file


NOT_MEASURED = "assumed, not measured"
MEASURED_DRIVE = "measured, read from ChronosPTM; that it is proportional to the kinase activity is assumed"
# What was done to the source values: open licences such as CC BY ask that changes are indicated
DATA_CHANGES = ("Each value was divided by the value at the first time (fold change) and times were converted to minutes. "
                "The conserved protein pool is not data.")
DATA_LICENCE = "DATA_LICENSE.md"
LOCAL_PATH = re.compile(rb"(?:/home/|/Users/|/root/|[A-Za-z]:(?:\\{1,2}|/)Users(?:\\{1,2}|/))[^\s\"',:;<>]*")
# visibility -> folder of registered runs. private/ is gitignored: a bundle embeds its input series.
PLACES = {"public": "models", "private": "private/models"}


def _index_path(root: Path, visibility: str) -> Path:
    return root / "index.json" if visibility == "public" else root / PLACES["private"] / "index.json"


def _cards(root: Path, visibility: str) -> list[Path]:
    return sorted((root / PLACES[visibility]).glob("*/*/RUN_CARD.json"))


def _data_source(ref: dict) -> dict:
    if is_emulated(ref):
        kind = "emulated, not served by ChronosPTM"
    elif ref.get("source") != SOURCE_REAL:
        kind = "unknown"
    else:
        kind = {"api": "real ChronosPTM (API)"}.get(ref.get("via"), "records file stated to be ChronosPTM output")
    return {"kind": kind, "source": ref.get("source"), "emulated": is_emulated(ref)}


class MismatchError(ValueError):
    """The bundle, the run spec and the fetched folder do not belong together."""


def _read(bundle: Path, name: str) -> bytes | None:
    """A file of the bundle (path relative to its manifest.json), or None."""
    if bundle.suffix != ".zip":
        return (bundle / name).read_bytes() if (bundle / name).is_file() else None
    with zipfile.ZipFile(bundle) as z:
        top = next(n for n in z.namelist() if n.endswith("manifest.json") and n.count("/") <= 1)[:-len("manifest.json")]
        return z.read(top + name) if top + name in z.namelist() else None


def local_paths(bundle: Path) -> list[str]:
    """Files of the bundle that name a home folder. Its files are hashed, so a path cannot be removed afterwards."""
    if bundle.suffix != ".zip":
        return [str(f.relative_to(bundle)) for f in sorted(bundle.rglob("*")) if f.is_file() and LOCAL_PATH.search(f.read_bytes())]
    with zipfile.ZipFile(bundle) as z:
        return [n.split("/", 1)[-1] for n in z.namelist() if LOCAL_PATH.search(z.read(n))]


def _licence(key: str, root, public: bool) -> dict:
    """The licence record of a study. Public: it must exist, allow redistribution, and say whom to credit."""
    try:
        lic = L.load(key, root)
    except L.LicenceError:
        if public:
            raise
        return {"license": "unknown", "redistribute_data": False, "numeric_values_ok": False, "doi": None, "attribution": ""}
    if public and not L.may_publish_bundle(lic):
        raise L.LicenceError(f"{key}: licence {lic['license']!r} does not allow publishing a bundle "
                             "(it embeds the input series); register it as private")
    if public and not (str(lic["attribution"]).strip() and str(lic["doi"]).strip()):
        raise L.LicenceError(f"{key}: the licence record needs a DOI and an attribution sentence before anything is published")
    return lic


def _require_api(key: str, ref: dict) -> None:
    """Public runs: only records that this kit read from the ChronosPTM API itself."""
    if is_emulated(ref):
        raise ValueError(f"{key}: the records were emulated, not served by ChronosPTM; refusing to register the run as public")
    if ref.get("source") != SOURCE_REAL or ref.get("via") != "api":
        raise ValueError(f"{key}: the records were not fetched from the ChronosPTM API (source {ref.get('source')!r}, via "
                         f"{ref.get('via')!r}); refusing to register the run as public")


def _licence_card(lic: dict) -> dict:
    return {k: lic.get(k) for k in ("doi", "license", "redistribute_data", "numeric_values_ok", "attribution")}


def _data_licence_text(run: dict, studies: list[tuple[str, str, dict, dict]]) -> str:
    """DATA_LICENSE.md of a public run. studies: (role, key, licence record, data_ref)."""
    out = [f"# Data licence: {run['id']}", "", "The bundle in this folder contains the study data listed here. They are covered by the "
           "licences below, not by the code licence of this repository."]
    for role, key, lic, ref in studies:
        url = L.URLS.get(lic["license"])
        out += ["", f"## {role}: {key}", "", str(lic["attribution"]).strip(), "", f"- Source: https://doi.org/{lic['doi']}",
                f"- Licence: {lic['license']}" + (f" ({url})" if url else ""), f"- Changes: {DATA_CHANGES}",
                f"- Origin of the values: {ref.get('data_origin') or 'not recorded'}"]
    return "\n".join(out + ["", "The fitted parameters and curves in the bundle are model output, not data of these studies.", ""])


def _manifest(bundle: Path) -> dict:
    return json.loads(_read(bundle, "manifest.json"))


def _differing_rows(have: bytes | None, want: str) -> str:
    """Names the ms.csv rows that differ. No values: they may be unpublished data."""
    if have is None:
        return "the bundle holds no copy of ms.csv to compare row by row"
    def rows(text):
        d = pd.read_csv(io.StringIO(text), keep_default_na=False, dtype=str)
        return {f"{r.pop('GeneID')} {r.pop('Psite')}".strip(): [v for v in r.values() if v] for r in d.to_dict("records")}
    a, b = rows(have.decode()), rows(want)
    diff = [k for k in sorted({*a, *b}) if a.get(k) != b.get(k)]
    return "differing rows: " + ", ".join(diff) if diff else "same values at different times"


def identity_mismatches(bundle: Path, man: dict, spec: dict, data_ref: dict, site_rows: pd.DataFrame,
                        drive_data=None) -> list[str]:
    """What shows that bundle, spec and fetched folder do not belong together. A bundle records its run folder name and the
    sha256 of the ms.csv it was fitted to, but no study key: the key is compared between spec and fetched folder."""
    run, out = spec["run"], []
    folder = json.loads(_read(bundle, "provenance/metadata.json") or b"{}").get("output_directory")
    have = Path(folder).name if folder else "not recorded"
    if have != run["id"]:
        out.append(f"run id: the bundle is from run {have!r}, the spec says {run['id']!r}")
    key = data_ref.get("author_year") or "not recorded"
    if key != run["study_key"]:
        out.append(f"study key: the fetched folder is from {key!r}, the spec says {run['study_key']!r}")
    entry = next((i for i in man.get("inputs", []) if i.get("name") == "ms.csv"), {})
    if not data_ref.get("times_min"):
        out.append("input series: the fetched folder's times are not recorded")
        return out
    want = input_table(spec, site_rows, data_ref["times_min"], drive_data)[0].to_csv(index=False)
    sha = hashlib.sha256(want.encode()).hexdigest()
    if entry.get("sha256") != sha:
        out.append(f"input series: ms.csv of the bundle has sha256 {str(entry.get('sha256'))[:12]}, spec + fetched folder give "
                   f"{sha[:12]}; {_differing_rows(_read(bundle, entry['path']) if entry.get('path') else None, want)}")
    return out


def register(bundle, spec: dict, data_ref: dict, *, site_rows, spec_path, mechanism_path, run_record=None,
             allow_synthetic=False, visibility="private", root=ROOT, drive_data=None) -> Path:
    """drive_data: (site rows, data_ref) of a measured drive, from build.load_drive."""
    from pktmodels.pkt import api as _api
    api = _api()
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
    options = fit_options(spec)
    public, drive_key = visibility == "public", spec["prescribed"]["drive"].get("study_key")
    if (spec["prescribed"]["drive"]["kind"] == "measured") != bool(drive_data):
        raise ValueError("a measured drive, and only that, needs the fetched drive study")
    if public:
        _require_api(run["study_key"], data_ref)
        if drive_data:
            _require_api(drive_key, drive_data[1])
    lic = _licence(run["study_key"], root, public)
    studies = [("Fitted series", run["study_key"], lic, data_ref)]
    if drive_data:
        drive_lic = _licence(drive_key, root, public)
        studies.append(("Measured drive", drive_key, drive_lic, drive_data[1]))
    if public and (found := local_paths(bundle)):
        raise ValueError(f"the bundle names a home folder in {', '.join(found)}; refusing to publish it. Fit again from a "
                         "neutral folder (docs/LICENSING.md): a bundle cannot be edited")
    if wrong := identity_mismatches(bundle, man, spec, data_ref, site_rows, drive_data):
        raise MismatchError("bundle, spec and fetched folder do not belong together; nothing registered:\n- " + "\n- ".join(wrong))
    root = Path(root)
    for place in PLACES.values():
        if (root / place / run["study_key"] / run["id"]).exists():
            raise FileExistsError(f"{root / place / run['study_key'] / run['id']} exists; registered runs are immutable, use a new run id")
    dst = root / PLACES[visibility] / run["study_key"] / run["id"]
    dst.mkdir(parents=True)
    shutil.copy2(bundle, dst / bundle.name)
    shutil.copy2(spec_path, dst / "run_spec.toml")
    shutil.copy2(mechanism_path, dst / Path(mechanism_path).name)
    card = {
        "card_version": 3, "study_key": run["study_key"], "run_id": run["id"],
        "registered_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "bundle": {"file": bundle.name, "sha256": sha256_file(dst / bundle.name), "bundle_schema": man.get("bundle_schema"),
                   "bundle_id": man.get("bundle_id"),
                   "input_series_sha256": next(i["sha256"] for i in man["inputs"] if i["name"] == "ms.csv"), "model": man.get("model"), "warnings": man.get("warnings", [])},
        "producer": man.get("producer"),
        "visibility": visibility,
        "licence": _licence_card(lic),
        "data_changes": DATA_CHANGES,
        "data_source": _data_source(data_ref),
        "drive_assumption": {"statement": MEASURED_DRIVE if drive_data else NOT_MEASURED, **spec["prescribed"]["drive"]},
        "observation_model": options["observation_model"],
        "starting_fraction": {"initial_condition_policy": options["initial_condition_policy"], "statement": NOT_MEASURED},
        "data_ref": data_ref,
        "prescribed_inputs": spec["prescribed"],
        "mechanism": {"file": Path(mechanism_path).name, "sha256": sha256_file(mechanism_path)},
        "run_spec_sha256": sha256_file(dst / "run_spec.toml"),
        "bundle_check": {"ok": chk.ok, "warnings": list(getattr(chk, "warnings", []))},
        "run_record": run_record,
        "open_with": {"phoskintime_vis": f"open {bundle.name} in phoskintime-vis (Open bundle)",
                      "phoskintime_app": "phoskintime app --workspace <folder with the unzipped project>"},
    }
    if drive_data:
        card["drive_data"] = {"study_key": drive_key, "licence": _licence_card(drive_lic), "data_source": _data_source(drive_data[1]),
                              "data_ref": drive_data[1]}
    if public:
        (dst / DATA_LICENCE).write_text(_data_licence_text(run, studies))
        card["data_licence"] = {"file": DATA_LICENCE, "sha256": sha256_file(dst / DATA_LICENCE)}
    (dst / "RUN_CARD.json").write_text(json.dumps(card, indent=2, sort_keys=True) + "\n")
    _write_index(root, visibility)
    return dst / "RUN_CARD.json"


def _index(root: Path, visibility: str) -> dict:
    entries = []
    for c in _cards(root, visibility):
        d = json.loads(c.read_text())
        entries.append({"study_key": d["study_key"], "run_id": d["run_id"], "path": str(c.parent.relative_to(root)),
                        "bundle": d["bundle"]["file"], "bundle_sha256": d["bundle"]["sha256"],
                        "doi": d["data_ref"].get("doi"), "phoskintime_version": (d.get("producer") or {}).get("phoskintime_version"),
                        "visibility": d.get("visibility", "private"),
                        "license": (d.get("licence") or {}).get("license"),
                        "synthetic": "synthetic" in [w.get("code") for w in d["bundle"]["warnings"]]})
    return {"format": "phoskintime-models-index/1", "runs": entries}


def _write_index(root: Path, visibility: str) -> Path:
    out = _index_path(root, visibility)
    out.write_text(json.dumps(_index(root, visibility), indent=2) + "\n")
    return out


def update_index(root=ROOT) -> Path:
    """Rebuild index.json (models/, tracked) and, if there are private runs, private/models/index.json (gitignored)."""
    root = Path(root)
    if (root / PLACES["private"]).is_dir():
        _write_index(root, "private")
    return _write_index(root, "public")


def verify(root=ROOT) -> list[str]:
    root = Path(root); errs = []
    for place, c in [(v, c) for v in PLACES for c in _cards(root, v)]:
        d = json.loads(c.read_text())
        if place == "public" and d.get("visibility") != "public":
            errs.append(f"{c.parent}: private run in the tracked folder models/ (belongs in private/models/)")
        if place == "public" and is_emulated(d["data_ref"]):
            errs.append(f"{c.parent}: emulated records in the tracked folder models/")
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
        if place == "public":
            drive = d.get("drive_data")
            if drive and not (drive.get("licence") or {}).get("redistribute_data"):
                errs.append(f"{c.parent}: the licence of the measured drive does not allow redistributing its data")
            if any(not (x or {}).get("attribution") for x in (lic, *([drive.get("licence")] if drive else []))):
                errs.append(f"{c.parent}: public run without an attribution")
            notice = d.get("data_licence") or {}
            if not (c.parent / DATA_LICENCE).is_file() or sha256_file(c.parent / DATA_LICENCE) != notice.get("sha256"):
                errs.append(f"{c.parent}: {DATA_LICENCE} missing or changed")
        if not d.get("licence"):
            errs.append(f"{c.parent}: run card has no licence block")
    for v in PLACES:
        f = _index_path(root, v); have = json.loads(f.read_text())["runs"] if f.is_file() else []
        if have != _index(root, v)["runs"]:
            errs.append(f"{f.relative_to(root)} is out of date (run: pkt-models index)")
    return errs
