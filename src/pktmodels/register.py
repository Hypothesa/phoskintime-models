"""Register a fitted run: check its bundle with the library, write RUN_CARD.json, copy the bundle in, update index.json.
Only facts are recorded; no result numbers are copied out of the bundle (read them from its tables)."""
from __future__ import annotations
import io, json, re, shutil, tomllib, zipfile
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from . import licence as L
from . import build as B
from . import fetch as F
from .fetch import SOURCE_REAL, is_emulated, read_sheets
from .util import ROOT, sha256_file


NOT_MEASURED = "assumed, not measured"
MEASURED_DRIVE = "measured, read from ChronosPTM; that it is proportional to the kinase activity is assumed"
# What was done to the source values: open licences such as CC BY ask that changes are indicated
DATA_CHANGES = ("Values are the log2 fold change over the first time, as ChronosPTM serves them; the fit converts them to "
                "linear fold change and minutes. Prescribed rows (protein pool, drive) are not data.")
DATA_LICENCE = "DATA_LICENSE.md"
LOCAL_PATH = re.compile(rb"(?:/home/|/Users/|/root/|[A-Za-z]:(?:\\{1,2}|/)Users(?:\\{1,2}|/))[^\s\"',:;<>]*")
# visibility -> folder of registered runs. private/ is gitignored: a bundle embeds its input series.
PLACES = {"public": "models", "private": "private/models"}
# runs without fitted parameters (simulations, experiment designs, prior draws): never listed or counted as models
UNFITTED = {"public": "unfitted", "private": "private/unfitted"}
# bundle schemas this kit registers: the study-folder record exists in what phoskintime writes from 1.2 on; a newer or
# unknown version is refused, whatever the installed library accepts
SCHEMAS = ("1.2", "1.3", "1.4", "1.5", "1.6", "1.7")
STUDY_DIR = "provenance/study/folder"
NO_NETWORK = "no network"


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


MISMATCHES = ("network_mismatch_allowed", "kinase_fallback_mismatch_allowed")      # phoskintime's bundle warnings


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


def _under(bundle: Path, name: str) -> dict:
    data = _read(bundle, name)
    return json.loads(data) if data else {}


def _folder_files(folder: Path) -> dict[str, str]:
    """{relative path: sha256} of a study folder, as the library records it: hidden files and results* are left out."""
    return {f.relative_to(folder).as_posix(): sha256_file(f) for f in sorted(folder.rglob("*")) if f.is_file()
            and not any(x.startswith((".", "results")) for x in f.relative_to(folder).parts)}


def _same_table(have: pd.DataFrame, want: pd.DataFrame) -> str:
    """"" if the two sheets hold the same rows; else which rows differ. No values: they may be unpublished data."""
    ids = [c for c in ("protein", "gene", "residue", "position", "ptm", "condition", "replicate") if c in want.columns]
    def rows(d):
        d = d.copy(); d.columns = [str(c) for c in d.columns]
        out = {}
        for r in d.to_dict("records"):
            key = " ".join(str(r.get(c)) for c in ids)
            out[key] = {k: (round(float(v), 9) if isinstance(v, (int, float)) else str(v))
                        for k, v in r.items() if pd.notna(v) and k not in ids and str(v) != ""}
        return out
    a, b = rows(have), rows(want)
    diff = [k for k in sorted({*a, *b}) if a.get(k) != b.get(k)]
    return ("differing rows: " + ", ".join(diff)) if diff else ""


def identity_mismatches(bundle: Path, man: dict, spec: dict, fetched, study_dir, drive_data=None,
                        mechanism_path=None) -> list[str]:
    """What shows that bundle, spec, study folder and fetched folder do not belong together."""
    run, out, study_dir = spec["run"], [], Path(study_dir)
    md = _under(bundle, "provenance/metadata.json")
    folder = md.get("output_directory")
    have = Path(folder).name if folder else "not recorded"
    if have != run["id"]:
        out.append(f"run id: the bundle is from run {have!r}, the spec says {run['id']!r}")
    sheets, data_ref = B.fetched_data(fetched)
    key = data_ref.get("author_year") or "not recorded"
    if key != run["study_key"]:
        out.append(f"study key: the fetched folder is from {key!r}, the spec says {run['study_key']!r}")
    ran = man["study"]["files_sha256"]
    there = _folder_files(study_dir)
    if changed := sorted(k for k in {*ran, *there} if ran.get(k) != there.get(k)):
        out.append(f"study folder: the bundle ran other files than {study_dir.name}/ holds: {', '.join(changed)}")
        return out
    want, prescribed = B.study_tables(spec, sheets, data_ref, drive_data)
    used = read_sheets(study_dir / "data.xlsx")
    if sorted(used) != sorted(want):
        out.append(f"data.xlsx: sheets {sorted(used)}, spec + fetched folder give {sorted(want)}")
    for name in F.ID_FILES:
        if sha256_file(study_dir / name) != sha256_file(Path(fetched) / name):
            out.append(f"{name}: the study folder's is not the fetched folder's")
    for name in ("phospho", "protein", "mrna"):
        if name in want and name in used and (diff := _same_table(used[name], want[name])):
            out.append(f"data.xlsx sheet {name}: {diff}")
    config = tomllib.loads((study_dir / "config.toml").read_text())
    for table, values in B.settings(spec, prescribed, B.measured_layers(sheets)).items():
        if wrong := sorted(k for k, v in values.items() if not isinstance(v, dict) and config.get(table, {}).get(k) != v):
            out.append(f"config.toml [{table}]: {', '.join(wrong)} differ from the spec")
    if mechanism_path and sha256_file(mechanism_path) != sha256_file(study_dir / "mechanism.toml"):
        out.append("mechanism: the study folder's mechanism.toml is not the spec's mechanism file")
    return out


def fit_status(metadata: dict) -> dict:
    """What the bundle's multistart record says about convergence. A run whose selected start used up its evaluation budget,
    or that accepted none, has the status "budget exhausted, not converged"."""
    ms = metadata.get("multistart") or {}
    starts = ms.get("starts") or []
    selected = [s for s in starts if s.get("selected_best")]
    exhausted = int(ms.get("budget_exhausted") or 0)
    bad = any(s.get("convergence_status") == "budget_exhausted" for s in selected) or (
        exhausted > 0 and not ms.get("accepted_starts"))
    return {"status": "budget exhausted, not converged" if bad else
            (selected[0].get("convergence_status") if selected else None),
            "unconverged": bad, "starts": len(starts), "accepted_starts": ms.get("accepted_starts"),
            "budget_exhausted_starts": exhausted}


def _fitted_mrna_start(bundle: Path) -> bool:
    """Whether R(0) was fitted (a mechanism with the parameter group Rstart) instead of taken from the start policy."""
    raw = _read(bundle, "tables/parameter_provenance.parquet")
    return bool(raw) and any(str(x).startswith("Rstart") for x in pd.read_parquet(io.BytesIO(raw)).parameter)


def _tfs_without_data(md: dict) -> dict | None:
    """{TF: what was done} from the run's record. A latent time course is a fit of the model, not data."""
    said = {"drop": "edges dropped", "state": "own state, not observed", "latent": "unobserved (latent)"}
    found = (md.get("regulators") or {}).get("data_drive_fallback") or {}
    return {tf: said.get(how, how) for tf, how in sorted(found.items())} or None


#: what the card keeps of a ptmcurve drive's origin (T2.2): where it came from, never its curve or band values
DRIVE_ORIGIN = ("package", "version", "format_version", "sha256", "series", "condition", "curve", "value_type",
                "noise_mode")


def _drive_input(md: dict) -> dict | None:
    """The kinase drive the run was given (`kinase_drive_input`): an input, not observed. Ids and origin only."""
    rec = md.get("kinase_drive_input")
    if not rec:
        return None
    origin = rec.get("origin") or {}
    out = {"label": f"input (a {rec.get('source') or origin.get('package') or 'prescribed'} curve), not observed",
           **{k: rec[k] for k in ("id", "kind", "role", "kinases") if k in rec}, "observed": bool(rec.get("observed"))}
    if origin:
        band = origin.get("band") or {}
        out["origin"] = {**{k: origin[k] for k in DRIVE_ORIGIN if k in origin},
                         **({"band": {k: band[k] for k in ("level", "of") if k in band}} if band else {})}
    return out


def _tf_drive_sites(md: dict) -> dict | None:
    """{TF: the measured site chosen to drive it} (#85, `regulators.data_driven.<TF>.site`)."""
    driven = (md.get("regulators") or {}).get("data_driven") or {}
    return {tf: {"site": how["site"], "label": "measured, used as a drive"}
            for tf, how in sorted(driven.items()) if isinstance(how, dict) and how.get("site")} or None


def _delays(mechanism_path) -> dict | None:
    """{assignment: {mean, stages}} of the mechanism's delayed assignments (T2.3); the stage count is structural."""
    doc = tomllib.loads(Path(mechanism_path).read_text(encoding="utf-8"))
    return {a["id"]: {"mean": a["delay"]["mean"], "stages": a["delay"]["stages"]}
            for a in doc.get("assignments") or [] if isinstance(a, dict) and a.get("delay")} or None


def provenance_labels(bundle: Path, man: dict) -> dict:
    """What in the model was not fitted or not observed, as the bundle records it."""
    md = _under(bundle, "provenance/metadata.json")
    not_fitted = {}
    raw = _read(bundle, "tables/parameter_provenance.parquet")
    if raw:
        table = pd.read_parquet(io.BytesIO(raw))
        for label, group in table[table.provenance != "fitted"].groupby("provenance"):
            not_fitted[str(label)] = sorted(map(str, group.parameter))
    net = (md.get("study") or {}).get("network_record") or {}
    zero = md.get("zero_influence") or {}
    return {"value_provenance": man.get("value_provenance"), "parameters_not_fitted": not_fitted,
            "unobserved_tfs": md.get("unobserved"),
            "edges_left_out_of_the_network": net.get("edges_left_out"),
            "sites_without_kinase_edge": (net.get("unmatched") or {}).get("data_sites_without_kinase_edge"),
            "kinases_without_data": _dropped_kinases(md), "tfs_without_data": _tfs_without_data(md),
            "kinase_drive_input": _drive_input(md), "tf_drive_sites": _tf_drive_sites(md),
            "latent_tfs": _latent_tfs(man), "declared_drive_sites": (md.get("inputs_report") or {}).get("declared_drive_sites"),
            "start_values_clamped": md.get("start_clamped"), "kinopt_tfopt_networks": (md.get("study") or {}).get("tool_networks"),
            "zero_influence": {k: zero.get(k) for k in ("fixed_parameters", "sites_without_kinase_inflow") if zero.get(k)}}


def _latent_tfs(man: dict) -> dict | None:
    """TFs without data whose time course was fitted (V71): a curve of the model, never an observation. Names only."""
    rec = man.get("latent_tfs")
    return {"label": rec.get("label", "unobserved (latent)"), "tfs": sorted(rec.get("tfs") or {})} if rec else None


#: metadata.json records of left-out edges (P-16): a list of the edges, or, in a by-reference bundle of phoskintime
#: 0.8.0, only their count and regulator ids ({"n_edges": int, "regulators": [ids]}), which holds no edge
EDGE_RECORDS = (("regulators", "dropped_edges"), ("regulators", "kinases_without_data", "dropped_edges"),
                ("regulators", "zero_weight_edges", "kinase"), ("regulators", "zero_weight_edges", "tf"),
                ("regulators", "negative_kinase_weights", "edges"),
                ("regulators", "negative_kinase_weights", "kept_at_zero"),
                ("inputs_report", "kinases_without_data", "dropped_edges"),
                ("inputs_report", "kinopt_kinase_fallback", "only_kinopt"),
                ("inputs_report", "kinopt_kinase_fallback", "only_phoskintime"),
                ("inputs_report", "kinopt_kinase_fallback", "expected"),
                ("inputs_report", "tfopt_tf_edges", "only_tfopt"), ("inputs_report", "tfopt_tf_edges", "only_phoskintime"))


def n_edges(record) -> int:
    """How many edges a P-16 record counts: `n_edges` of the counts-only dict, else the length of the edge list."""
    if isinstance(record, dict):
        return int(record.get("n_edges") or 0)
    return len(record or [])


def _lists_edges(md: dict) -> bool:
    """Whether metadata.json lists any edge (a non-empty list in one of EDGE_RECORDS; a counts-only dict lists none)."""
    for path in EDGE_RECORDS:
        value = md
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        if isinstance(value, list) and value:
            return True
    return False


def _dropped_kinases(md: dict) -> dict | None:
    """Ids and counts only: the card is published, and the list of lost edges is part of the network."""
    d = (md.get("regulators") or {}).get("kinases_without_data") or {}
    if not (d.get("kinases") or d.get("kinases_sites_only")):
        return None
    return {"kinases": d.get("kinases") or [], "phosphosite_data_only_no_drive": d.get("kinases_sites_only") or [], "n_edges_dropped": n_edges(d.get("dropped_edges")),
            "n_sites_without_any_kinase": len(d.get("sites_without_any_kinase") or [])}


def edges_in_bundle(bundle: Path) -> list[str]:
    """Files of the bundle that hold the network's edges: its tables, the engine's edge inputs, lists of dropped edges. The
    fitted model's own wiring (SBML, weight matrices) is not counted."""
    if bundle.suffix != ".zip":
        files = {str(f.relative_to(bundle)): f.read_bytes() for f in bundle.rglob("*") if f.is_file()}
    else:
        with zipfile.ZipFile(bundle) as z:
            files = {n.split("/", 1)[-1]: z.read(n) for n in z.namelist()}
    found = []
    for name, body in files.items():
        # KinOpt and TFOpt results list the edges they weighed
        if name.startswith(f"{STUDY_DIR}/{B.TOOLS_DIR}/") or (name.startswith("provenance/inputs/")
                                                              and ("kinopt" in name or "tfopt" in name)):
            found.append(name)
            continue
        tables = name.startswith(f"{STUDY_DIR}/network/") and Path(name).stem in ("edges", "nodes")
        inputs = (name.startswith(("provenance/inputs/", "provenance/study/inputs/"))
                  and any(k in name for k in ("kinase_net", "tf_net", "tf_signs")) and len(body.splitlines()) > 1)
        if tables or inputs:
            found.append(name)
        elif name == "provenance/metadata.json":
            if _lists_edges(json.loads(body)):
                found.append(name)
    return sorted(found)


def network_card(bundle: Path, man: dict) -> dict | str:
    """The licence summary and file hashes of the network the run carried, or "no network"."""
    files = {k[len("network/"):]: v for k, v in man["study"]["files_sha256"].items() if k.startswith("network/")}
    if man["study"].get("network") is None:
        return NO_NETWORK
    manifest = _under(bundle, f"{STUDY_DIR}/network/manifest.json")
    storage = man["study"].get("network_storage", "copy")
    if storage == "reference":          # the tables are not in the bundle: their hashes are in the reference
        files = _under(bundle, f"{STUDY_DIR}/network/network_reference.json").get("files_sha256")
    return {"storage": storage, "licences": manifest.get("licences"), "files_sha256": files,
            "input_sha256": (manifest.get("input") or {}).get("sha256"),
            "ptmweave_version": manifest.get("ptmweave_version")}


def check_network_licence(network, lic: dict, key: str, edges: list[str]) -> None:
    """ptmweave's M-2: a public run carries the network, which has its own terms. `edges`: edges_in_bundle()."""
    if network == NO_NETWORK:
        return
    terms = network.get("licences")
    if not isinstance(terms, dict) or not {"non_commercial", "no_redistribution"} <= set(terms):
        raise L.LicenceError("the network's manifest.json does not say whether it may be redistributed (licences."
                             "non_commercial, licences.no_redistribution); refusing to publish it")
    named = ", ".join(map(str, terms.get("licences") or []))
    if terms["no_redistribution"]:
        if network.get("storage") != "reference":
            raise L.LicenceError(f"{key}: the network forbids redistribution, or its terms are unknown ({named}); only a "
                                 "run that stored it by reference can be published")
        if edges:
            raise L.LicenceError(f"{key}: the network is stored by reference, but the bundle still holds its edges in "
                                 f"{', '.join(edges)} ({named}); refusing to publish it. Register it as private")
    if terms["non_commercial"] and not lic.get("accepts_non_commercial_network"):
        raise L.LicenceError(f"{key}: the network holds non-commercial data ({named}); refusing to publish. Register it as "
                             "private, or decide yourself and set accepts_non_commercial_network = true in the licence record")


def register(bundle, spec: dict, fetched, study_dir, *, spec_path, mechanism_path, run_record=None, allow_synthetic=False,
             allow_unconverged=False, unfitted=False, allow_network_mismatch=False, visibility="private", root=ROOT, drive=None) -> Path:
    """fetched / drive: folders of `pkt-models fetch`; study_dir: the folder `pkt-models build` wrote and the run used."""
    from pktmodels.pkt import api as _api
    api = _api()
    bundle = Path(bundle)
    chk = api.check_bundle(bundle)
    if not chk.ok:
        raise ValueError(f"bundle failed the contract check: {chk.errors}")
    man = _manifest(bundle)
    if man.get("bundle_schema") not in SCHEMAS:
        raise ValueError(f"bundle schema {man.get('bundle_schema')!r}: this kit registers {', '.join(SCHEMAS)}")
    if not (man.get("study") or {}).get("files_sha256"):
        raise ValueError("the bundle records no study folder: it was not run with phoskintime.study.run")
    codes = [w.get("code") for w in man.get("warnings", [])]
    if "synthetic" in codes and not allow_synthetic:
        raise ValueError("bundle is synthetic (invented numbers); refusing to register it as a model")
    if (man.get("fitted") is False) != unfitted:
        raise ValueError("the bundle holds no fitted parameters: register it with --unfitted; it is not listed as a model"
                         if not unfitted else "the bundle is a fitted run: register it without --unfitted")
    run = spec["run"]
    if visibility not in ("private", "public"):
        raise ValueError("visibility must be 'private' or 'public'")
    public = visibility == "public"
    status = fit_status(_under(bundle, "provenance/metadata.json"))
    if status["unconverged"] and not allow_unconverged:
        raise ValueError(f"the run's status is {status['status']!r}: it is not a fit. Run again with a larger budget, or "
                         "register it with --allow-unconverged (the run card then says so in its first line)")
    drive_data = B.load_drive(spec, drive)
    sheets, data_ref = B.fetched_data(fetched)
    measured_keys = sorted({d["study_key"] for d in B.drives(spec) if d["kind"] == "measured"})
    if public:
        _require_api(run["study_key"], data_ref)
        if drive_data:
            _require_api(measured_keys[0], drive_data[1])
    lic = _licence(run["study_key"], root, public)
    studies = [("Fitted series", run["study_key"], lic, data_ref)]
    if drive_data:
        drive_lic = _licence(measured_keys[0], root, public)
        studies.append(("Measured drive", measured_keys[0], drive_lic, drive_data[1]))
    if wrong := identity_mismatches(bundle, man, spec, fetched, study_dir, drive_data, mechanism_path):
        raise MismatchError("bundle, spec, study folder and fetched folder do not belong together; nothing registered:\n- "
                            + "\n- ".join(wrong))
    network = network_card(bundle, man)
    allowed = [w["code"] for w in man.get("warnings", []) if w.get("code") in MISMATCHES]
    if allowed and not allow_network_mismatch:
        raise MismatchError(f"a KinOpt/TFOpt result was fitted on another network ({', '.join(allowed)}). Give "
                            "--allow-network-mismatch to register the run; the run card then says so")
    if public:
        check_network_licence(network, L.load(run["study_key"], root), run["study_key"], edges_in_bundle(bundle))
        if found := local_paths(bundle):
            raise ValueError(f"the bundle names a home folder in {', '.join(found)}; refusing to publish it. Fit again from "
                             "a neutral folder (docs/LICENSING.md): a bundle cannot be edited")
    root = Path(root)
    places = UNFITTED if unfitted else PLACES
    for place in (*PLACES.values(), *UNFITTED.values()):
        if (root / place / run["study_key"] / run["id"]).exists():
            raise FileExistsError(f"{root / place / run['study_key'] / run['id']} exists; registered runs are immutable, use a new run id")
    dst = root / places[visibility] / run["study_key"] / run["id"]
    dst.mkdir(parents=True)
    shutil.copy2(bundle, dst / bundle.name)
    shutil.copy2(spec_path, dst / "run_spec.toml")
    shutil.copy2(mechanism_path, dst / Path(mechanism_path).name)
    measured = any(d["kind"] == "measured" for d in B.drives(spec))
    card = {
        "card_version": 4, "kind": "unfitted" if unfitted else "fitted", "study_key": run["study_key"], "run_id": run["id"],
        "registered_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "bundle": {"file": bundle.name, "sha256": sha256_file(dst / bundle.name), "bundle_schema": man.get("bundle_schema"),
                   "bundle_id": man.get("bundle_id"), "model": man.get("model"), "warnings": man.get("warnings", [])},
        "producer": man.get("producer"),
        "visibility": visibility,
        "licence": _licence_card(lic),
        "data_changes": DATA_CHANGES,
        "data_source": _data_source(data_ref),
        "fit_status": status,
        "labels": provenance_labels(bundle, man),
        "network": network,
        "study_files_sha256": man["study"]["files_sha256"],
        "removed_parameters": man.get("removed_parameters"),
        "drive_assumption": {"statement": MEASURED_DRIVE if measured else NOT_MEASURED, "drives": B.drives(spec)},
        "starting_fraction": {"statement": NOT_MEASURED,
                              "initial_state": man.get("initial_state"), "fitted_mrna_start": _fitted_mrna_start(bundle)},
        "data_ref": data_ref,
        "prescribed_inputs": spec.get("prescribed", {}),
        "mechanism": {"file": Path(mechanism_path).name, "sha256": sha256_file(mechanism_path),
                      "delays": _delays(mechanism_path)},
        "run_spec_sha256": sha256_file(dst / "run_spec.toml"),
        "bundle_check": {"ok": chk.ok, "warnings": list(getattr(chk, "warnings", []))},
        "run_record": run_record,
        "open_with": {"phoskintime_vis": f"open {bundle.name} in phoskintime-vis (Open bundle)",
                      "phoskintime_app": "phoskintime app --workspace <folder with the unzipped project>"},
    }
    if status["unconverged"]:       # sorts before the lower-case keys: the card's first line
        card["WARNING"] = "budget exhausted, not converged: registered with --allow-unconverged; these values are not a fit"
    if drive_data:
        card["drive_data"] = {"study_key": measured_keys[0], "licence": _licence_card(drive_lic),
                              "data_source": _data_source(drive_data[1]), "data_ref": drive_data[1]}
    if public:
        (dst / DATA_LICENCE).write_text(_data_licence_text(run, studies))
        card["data_licence"] = {"file": DATA_LICENCE, "sha256": sha256_file(dst / DATA_LICENCE)}
    (dst / "RUN_CARD.json").write_text(json.dumps(card, indent=2, sort_keys=True) + "\n")
    if not unfitted:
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
    cards = [(v, c) for v in PLACES for c in _cards(root, v)]
    cards += [(v, c) for v in UNFITTED for c in sorted((root / UNFITTED[v]).glob("*/*/RUN_CARD.json"))]
    for place, c in cards:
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
