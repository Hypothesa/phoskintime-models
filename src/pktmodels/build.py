"""Run spec (runs/<id>.toml) + fetched ChronosPTM data -> one PhosKinTime study folder (phoskintime.study).

The folder holds config.toml, mechanism.toml, data.xlsx and, unless the spec says there is none, network/. It is run
through `phoskintime.study.run(folder)`. Every setting is written as TOML from the run spec; no text is edited. Prescribed
(unmeasured) inputs are declared in the spec, written to the `protein` sheet and named in `[networkmodel] prescribed`."""
from __future__ import annotations
import json, shlex, shutil, tomllib
from pathlib import Path
import numpy as np
import pandas as pd
import tomlkit
from . import fetch as F, weave
from .util import ROOT, sha256_file

PRIORS = {"linear_fc_mse": "priors_lognormal.toml", "log_fc_gaussian": "priors_likelihood.toml"}
# [fit] exports: what a finished run writes after its bundle (library default "all"). The kit writes "none" unless the spec
# says otherwise: the COMBINE archive and the web app carry the data, and the archive asks UniProt and EBI OLS online.
EXPORTS = ("standards", "webapp")
FIT_KEYS = ("observation_model", "initial_condition_policy", "seed", "n_starts", "exports")
BUILD_RECORD = "pkt_build.json"


def load_run(path) -> dict:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def exports_setting(spec: dict) -> str:
    """[fit] exports as the run option: "none" (default), "all", or a comma-separated subset of EXPORTS."""
    value = str(spec.get("fit", {}).get("exports", "none")).strip().lower()
    parts = [x.strip() for x in value.split(",")]
    if value in ("none", "all") or (parts and all(x in EXPORTS for x in parts)):
        return value
    raise ValueError(f"[fit] exports must be none, all or a comma-separated subset of {EXPORTS}, got {value!r}")


# every table of a run spec and its keys; [fit] and [network] check their own, [config] is checked in settings()
SPEC_KEYS = {"run": {"id", "study_key", "kinase", "gene"}, "model": {"mechanism"}, "prescribed": {"protein_pool", "drive"},
             "prescribed.drive": {"node", "condition", "kind", "k_per_min", "grid_min", "note", "study_key", "ptm_id"}}


# [networkmodel] keys that phoskintime.study sets from the folder
STUDY_OWNED = {"ms", "rna", "kinase_net", "tf_net", "mechanism", "time_unit", "output_dir", "dataset_manifest",
               "noise_sd_file", "timepoints", "conditions", "collectri"}


def check_spec(spec: dict) -> None:
    """An unknown table or key is an error, never ignored."""
    if unknown := sorted(set(spec) - {"run", "model", "network", "prescribed", "fit", "config", "tools"}):
        raise ValueError(f"run spec: unknown table(s) {unknown}")
    drive = spec.get("prescribed", {}).get("drive", [])
    for name, tables in (("run", [spec.get("run", {})]), ("model", [spec.get("model", {})]),
                         ("prescribed", [spec.get("prescribed", {})]),
                         ("prescribed.drive", [drive] if isinstance(drive, dict) else drive)):
        for table in tables:
            if unknown := sorted(set(table) - SPEC_KEYS[name]):
                raise ValueError(f"[{name}] unknown key(s) {unknown}")


def drives(spec: dict) -> list[dict]:
    """[prescribed.drive] (one) or [[prescribed.drive]] (several kinases or conditions). Each has a node name."""
    d = spec.get("prescribed", {}).get("drive", [])
    out = [dict(x) for x in ([d] if isinstance(d, dict) else d)]
    for x in out:
        x.setdefault("node", spec["run"].get("kinase"))
        if not x["node"] or any(c in str(x["node"]) for c in "-_ "):
            raise ValueError(f"[prescribed.drive] node {x['node']!r}: the kinase's protein id, without '-', '_' or blanks")
    if len(keys := [(x["node"], x.get("condition")) for x in out]) != len(set(keys)):
        raise ValueError("[prescribed.drive] two drives for one node and condition")
    return out


def network_spec(spec: dict) -> dict:
    """[network]: exactly one of none = true, path = "<folder>", or sources + min_evidence [+ expand] (ptmweave build)."""
    n = spec.get("network")
    if not n:
        raise ValueError("the run spec needs a [network] table: none = true, path = ..., or sources + min_evidence")
    if unknown := sorted(set(n) - {"none", "path", "sources", "min_evidence", "expand", "storage", "build"}):
        raise ValueError(f"[network] unknown key(s) {unknown}")
    kinds = [k for k, on in (("none", n.get("none")), ("path", n.get("path")), ("build", n.get("sources"))) if on]
    if len(kinds) != 1 or (kinds == ["build"] and not n.get("min_evidence")):
        raise ValueError("[network] give one of: none = true; path; sources and min_evidence")
    if n.get("storage", "copy") not in ("copy", "reference"):
        raise ValueError("[network] storage must be copy or reference")
    if n.get("build") and kinds != ["path"]:
        raise ValueError("[network] build is the command of a network given by path; with sources the kit writes it")
    return {**n, "kind": kinds[0]}


def fetched_data(folder) -> tuple[dict[str, pd.DataFrame], dict]:
    """(sheets of data.xlsx, data_ref) of a fetched folder."""
    folder = Path(folder)
    if not (folder / "data.xlsx").is_file():
        raise ValueError(f"{folder}: no data.xlsx (fetch again with this version of the kit)")
    if not all((folder / n).is_file() for n in F.ID_FILES):
        raise ValueError(f"{folder}: no {' and '.join(F.ID_FILES)} (fetch again with this version of the kit)")
    sheets = F.read_sheets(folder / "data.xlsx")
    ids = [pd.read_csv(folder / n, dtype=str, keep_default_na=False) for n in F.ID_FILES]
    return {**sheets, "ids": F.attach_ids(ids[0], *ids)}, json.loads((folder / "data_ref.json").read_text())


def mapped(sheets: dict, layer: str) -> pd.DataFrame:
    """The rows of a layer that have a canonical id, with it as `ptm_id`: the rows phoskintime reads."""
    table = sheets[layer].copy()
    known = {tuple(r[c] for c in F.ENTITY): r["ptm_id"] for r in sheets["ids"].to_dict("records") if r["status"] == "ok"}
    clean = lambda v: "" if pd.isna(v) else (f"{v:g}" if isinstance(v, float) else str(v))
    table["ptm_id"] = [known.get(tuple(clean(r.get(c, "")) for c in F.ENTITY)) for r in table.to_dict("records")]
    table = table[table.ptm_id.notna()].reset_index(drop=True)
    table["protein"] = table.ptm_id.str.split("-").str[0]
    return table


def load_drive(spec: dict, folder) -> tuple[dict, dict] | None:
    """(sheets, data_ref) of the fetched study that holds a measured drive; None when every drive is declared in the spec."""
    measured = [d for d in drives(spec) if d["kind"] == "measured"]
    if bool(measured) != (folder is not None):
        raise ValueError("a measured drive needs its own fetched folder (--drive DIR)" if folder is None else
                         "--drive is only for a [prescribed.drive] of kind \"measured\"")
    if folder is None:
        return None
    sheets, ref = fetched_data(folder)
    if wrong := sorted({d["study_key"] for d in measured} - {ref.get("author_year")}):
        raise ValueError(f"[prescribed.drive] study_key is {wrong}, the fetched drive is from {ref.get('author_year')!r}")
    return sheets, ref


def _times(sheet: pd.DataFrame) -> list[str]:
    return [c for c in sheet.columns if str(c) not in (*F.ID_COLUMNS, "condition", "replicate", "sd")]


def _minutes(label, unit: str) -> float:
    return round(float(label) * F.MINUTES_PER_UNIT[unit], 6)


def _measured_series(d: dict, t: np.ndarray, condition: str, drive_data) -> dict[float, float]:
    """The fetched fold changes of the drive's site at its own times up to the last data time. Nothing is interpolated."""
    if "grid_min" in d or "k_per_min" in d:
        raise ValueError("[prescribed.drive] a measured drive takes no k_per_min or grid_min: its times are the measured ones")
    sheets, ref = drive_data
    s = mapped(sheets, "phospho")
    row = s[s.ptm_id == d["ptm_id"]]
    if "condition" in s.columns:
        row = row[row.condition.astype(str) == condition]
    if len(row) != 1:
        raise ValueError(f"[prescribed.drive] the fetched drive has {len(row)} rows for {d['ptm_id']} ({condition}), expected 1")
    out = {_minutes(c, ref["study_time_unit"]): float(2.0 ** float(row.iloc[0][c])) for c in _times(s) if pd.notna(row.iloc[0][c])}
    if min(out) != t[0]:
        raise ValueError(f"[prescribed.drive] the drive starts at {min(out):g} min, the data at {t[0]:g} min")
    if missing := [float(v) for v in t if v not in out]:
        raise ValueError(f"[prescribed.drive] the drive was not measured at {missing} min, where there are data; it is not interpolated")
    return {k: v for k, v in out.items() if k <= t[-1]}


def drive_series(d: dict, times_min, condition: str = "default", drive_data=None) -> dict[float, float]:
    """{minute: value} of one drive. exp_decay: the data times plus the optional `grid_min`. measured: `_measured_series`."""
    t = np.asarray(sorted(times_min), float)
    if d["kind"] == "measured":
        if drive_data is None:
            raise ValueError("a measured drive needs the fetched drive study")
        return _measured_series(d, t, condition, drive_data)
    if d["kind"] != "exp_decay":
        raise ValueError(f"drive kind {d['kind']!r} not implemented")
    k, extra = float(d["k_per_min"]), np.asarray(d.get("grid_min", []), float)
    if not (np.isfinite(k) and k > 0):
        raise ValueError(f"[prescribed.drive] k_per_min must be > 0, got {k}")
    if not np.all((extra >= t[0]) & (extra <= t[-1])):      # also refuses nan
        raise ValueError(f"[prescribed.drive] grid_min must lie within the measured times {t[0]:g} to {t[-1]:g} min, got {extra.tolist()}")
    grid = np.union1d(t, extra)
    return {float(x): float(v) for x, v in zip(grid, np.exp(-k * (grid - t[0])))}


def study_tables(spec: dict, sheets: dict, data_ref: dict, drive_data=None) -> tuple[dict[str, pd.DataFrame], list[str]]:
    """(the sheets of the study's data.xlsx, the prescribed proteins). `register` rebuilds them to check a bundle.

    The measured sheets are the fetched ones, unmapped rows included: ids.csv says why phoskintime leaves those out.
    Prescribed rows go into the `protein` sheet with their accession as `ptm_id`, in the sheet's own unit and value type."""
    check_spec(spec)
    phospho = mapped(sheets, "phospho")
    conds = sorted(phospho.condition.astype(str).unique()) if "condition" in phospho.columns else ["default"]
    unit = data_ref["study_time_unit"]
    t = sorted(_minutes(c, unit) for c in _times(phospho))
    all_drives = drives(spec)
    if unknown := sorted({d["condition"] for d in all_drives if d.get("condition")} - set(conds)):
        raise ValueError(f"[prescribed.drive] condition(s) {unknown} are not in the data ({conds})")
    pool = spec.get("prescribed", {}).get("protein_pool", "none")
    if pool not in ("conserved", "none"):
        raise ValueError("[prescribed] protein_pool must be conserved or none")
    measured = set(mapped(sheets, "protein").protein) if "protein" in sheets else set()
    if both := sorted(measured & {d["node"] for d in all_drives}):
        raise ValueError(f"[prescribed.drive] {both}: the protein is measured; a drive cannot replace data")
    rows, nodes = [], []
    for cond in conds:
        if pool == "conserved":
            for protein in sorted(set(phospho.protein) - measured):
                rows.append({"protein": protein, "condition": cond, "values": dict.fromkeys(t, 1.0)})
                nodes.append(protein)
        for d in all_drives:
            if d.get("condition") not in (None, cond):
                continue
            rows.append({"protein": d["node"], "condition": cond, "values": drive_series(d, t, cond, drive_data)})
            nodes.append(d["node"])
    for d in all_drives:        # a node with a drive in one condition only would be read as 1 in the others
        if lacking := [c for c in conds if not any(r["protein"] == d["node"] and r["condition"] == c for r in rows)]:
            raise ValueError(f"[prescribed.drive] {d['node']}: no drive for condition(s) {lacking}")
    out = {k: sheets[k] for k in ("phospho", "protein", "mrna", "conditions") if k in sheets}
    meta = sheets["meta"]
    if rows:
        label = (lambda x: F.time_label(x / F.MINUTES_PER_UNIT[unit])) if measured else F.time_label
        value = np.log2 if measured else float
        grid = sorted({x for r in rows for x in r["values"]})
        prescribed = pd.DataFrame([{"protein": r["protein"], "ptm_id": r["protein"],
                                    **({"condition": r["condition"]} if conds != ["default"] else {}),
                                    **{label(x): value(r["values"].get(x, np.nan)) for x in grid}} for r in rows])
        if measured:
            table = pd.concat([sheets["protein"], prescribed], ignore_index=True)
            names = [c for c in table.columns if c not in _times(table)]
            out["protein"] = table[[*names, *sorted(_times(table), key=float)]]
        else:
            out["protein"] = prescribed
            meta = pd.concat([meta[meta.sheet != "protein"], pd.DataFrame([{"sheet": "protein", "time_unit": "min",
                              "value_type": "linear_fc", "baseline": np.nan}])], ignore_index=True)
    out["meta"] = meta
    return out, sorted(set(nodes))


def measured_layers(sheets: dict) -> set[str]:
    return {x for x in F.LAYERS.values() if x in sheets}


def settings(spec: dict, prescribed: list[str], measured=("phospho",)) -> dict[str, dict]:
    """{table: {key: value}} written into config.toml: the kit's choices, then [fit], then [config.<table>]."""
    fit = spec.get("fit", {})
    if unknown := sorted(set(fit) - set(FIT_KEYS)):
        raise ValueError(f"[fit] unknown key(s) {unknown}; put other settings under [config.networkmodel]")
    # a layer enters the fit when it was measured; prescribed protein rows never do
    nm = {**{f"lambda_{k}": float(layer in measured) for k, layer in (("protein", "protein"), ("rna", "mrna"), ("phospho", "phospho"))},
          "seed": int(fit.get("seed", 42)), "n_starts": int(fit.get("n_starts", 4)), "exports": exports_setting(spec),
          "portable_paths": True}
    if prescribed:
        nm["prescribed"] = ",".join(f"protein:{n}" for n in prescribed)
    if "observation_model" in fit:
        if fit["observation_model"] not in PRIORS:
            raise ValueError(f"[fit] observation_model must be one of {tuple(PRIORS)}, got {fit['observation_model']!r}")
        nm.update({"observation_model": fit["observation_model"], "prior_file": PRIORS[fit["observation_model"]]})
    if "initial_condition_policy" in fit:       # not checked here: the library refuses an unknown value
        nm["initial_condition_policy"] = str(fit["initial_condition_policy"])
    out = {"networkmodel": nm}
    for table, values in spec.get("config", {}).items():
        if not isinstance(values, dict):
            raise ValueError(f"[config] {table}: give config.toml tables, such as [config.networkmodel]")
        if table == "networkmodel" and (twice := sorted(set(values) & (set(FIT_KEYS) | {"prescribed", "prior_file"}))):
            raise ValueError(f"[config.networkmodel] {twice}: set by [fit] or [prescribed], not twice")
        out.setdefault(table, {}).update(values)
    if owned := sorted(STUDY_OWNED & set(spec.get("config", {}).get("networkmodel", {}))):
        raise ValueError(f"[config.networkmodel] {owned}: the study folder sets these; phoskintime refuses them in config.toml")
    if workbook := sorted(set(TOOLS) & set(out["networkmodel"])):
        raise ValueError(f"[config.networkmodel] {workbook}: name KinOpt and TFOpt results under [tools]")
    return out


def _merge(doc, values: dict) -> None:
    for key, value in values.items():
        if isinstance(value, dict):
            if key not in doc:
                doc[key] = tomlkit.table()
            _merge(doc[key], value)
        else:
            doc[key] = value


def _entities(phospho: pd.DataFrame) -> pd.DataFrame:
    e = phospho.ptm_id.drop_duplicates().str.split("-", expand=True)
    return e.set_axis(["uniprot", "residue", "position", "ptm"], axis=1)


def _safe_place(out: Path, root: Path) -> None:
    """A study folder holds study data: inside the registry it goes under private/ or work/ (both ignored by git)."""
    root = root.resolve()
    if root in out.parents and out.relative_to(root).parts[0] not in ("private", "work"):
        raise ValueError(f"{out}: a study folder holds study data; inside the registry write it under private/ or work/")


ENTITIES = "network_entities.csv"


def network_reference(net: dict, network_dir: Path) -> dict:
    """[study] keys that keep the network's edges out of the run's copy of the folder; {} for a network stored as a copy.

    phoskintime requires this for a manifest that says no_redistribution. The build command goes into the bundle, so it
    names no folder of this computer."""
    terms = json.loads((network_dir / "manifest.json").read_text()).get("licences") or {}
    if not (terms.get("no_redistribution") or net.get("storage") == "reference"):
        return {}
    if net["kind"] == "path":
        command = net.get("build")
        if not command:
            raise ValueError("this network is stored by reference (no_redistribution, or storage = \"reference\"): give "
                             "[network] build = \"ptmweave build ... -o network\", the command that builds it")
    else:
        command = (f"ptmweave build {ENTITIES} -o network --sources {','.join(net['sources'])} "
                   f"--min-evidence {net['min_evidence']}" + (f" --expand {net['expand']}" if net.get("expand") else ""))
    return {"network_storage": "reference", "network_build": command}


TOOLS = ("kinopt", "tfopt", "kinopt_run_dir")     # run spec [tools]: paths of KinOpt/TFOpt results, from the repo root
TOOLS_DIR = "tools"


def tool_inputs(spec: dict) -> dict[str, str]:
    tools = spec.get("tools", {})
    if unknown := sorted(set(tools) - set(TOOLS)):
        raise ValueError(f"[tools] unknown key(s) {unknown}; allowed: {', '.join(TOOLS)}")
    return tools


def _one_drive_source(spec: dict, mechanism: Path) -> None:
    """A mechanism's own `[[inputs]] kinase_drive` replaces the drive rows of the data, so the run card would state a drive the
    model did not use. One of the two declares it."""
    inputs = tomllib.loads(Path(mechanism).read_text()).get("inputs", [])
    if spec.get("prescribed", {}).get("drive") and any(i.get("id") == "kinase_drive" and i.get("kind") != "data" for i in inputs):
        raise ValueError(f"{mechanism.name} declares [[inputs]] kinase_drive and the run spec has [prescribed.drive]; keep one")


def _place_tools(spec: dict, root: Path, out: Path) -> dict:
    """Copy [tools] into the folder; returns the [study] keys that name them."""
    keys = {}
    for name, path in tool_inputs(spec).items():
        source = root / path
        if not source.exists():
            raise ValueError(f"[tools] {name}: {path} does not exist")
        keys[name] = f"{TOOLS_DIR}/{source.name}"
        (out / TOOLS_DIR).mkdir(exist_ok=True)
        (shutil.copytree if source.is_dir() else shutil.copyfile)(source, out / keys[name])
    return keys


def build_study(spec: dict, fetched, out, *, spec_path=None, root=ROOT, drive=None, mapping=None, cache=None,
                offline=False, allow_network_mismatch=False) -> Path:
    """Write the study folder and check it. `fetched` and `drive` are folders of `pkt-models fetch`; `mapping`, `cache` and
    `offline` go to `ptmweave build`."""
    from .pkt import shipped_file, study
    root, out = Path(root), Path(out).resolve()
    _safe_place(out, root)
    sheets, data_ref = fetched_data(fetched)
    net = network_spec(spec)
    tables, prescribed = study_tables(spec, sheets, data_ref, load_drive(spec, drive))
    conf_values = settings(spec, prescribed, measured_layers(sheets))
    _one_drive_source(spec, root / spec["model"]["mechanism"])
    lib = study()
    lib.init(out, network=net["kind"] != "none")                 # refuses a folder that is not empty
    shutil.copyfile(root / spec["model"]["mechanism"], out / "mechanism.toml")
    with pd.ExcelWriter(out / "data.xlsx") as xw:
        for name, table in tables.items():
            table.to_excel(xw, sheet_name=name, index=False)
    for name in F.ID_FILES:
        shutil.copyfile(Path(fetched) / name, out / name)
    doc = tomlkit.parse((out / "config.toml").read_text())
    doc["study"]["name"] = spec["run"]["id"]
    _merge(doc, conf_values)
    (out / "config.toml").write_text(tomlkit.dumps(doc))
    if (prior := conf_values["networkmodel"].get("prior_file")) and not (out / prior).is_file():
        shutil.copyfile(shipped_file(prior), out / prior)
    if net["kind"] == "path":
        shutil.copytree(root / net["path"], out / "network", dirs_exist_ok=True)
    elif net["kind"] == "build":
        entities = out / ENTITIES                               # in the folder: a rebuild by reference reads it
        _entities(mapped(sheets, "phospho")).to_csv(entities, index=False)
        weave.build_network(entities, out / "network", sources=net["sources"], min_evidence=net["min_evidence"],
                            expand=net.get("expand"), mapping=mapping, cache=cache, offline=offline)
    stored = network_reference(net, out / "network") if net["kind"] != "none" else {}
    allowed = {"allow_network_mismatch": True} if allow_network_mismatch else {}
    if extra := {**stored, **_place_tools(spec, root, out), **allowed}:
        doc["study"].update(extra)
        (out / "config.toml").write_text(tomlkit.dumps(doc))
    # the template's README names the folder's absolute path, and the bundle carries every file of the folder
    (out / "README.md").write_text(f"# Study {spec['run']['id']}\n\nWritten by `pkt-models build`; run it with "
                                   "`phoskintime.study.run`.\n")
    record = {"study_key": spec["run"]["study_key"], "run_id": spec["run"]["id"], "data_ref": data_ref,
              "run_spec_sha256": sha256_file(spec_path) if spec_path else None}
    (out / BUILD_RECORD).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    report = lib.check(out)
    if not report["ok"]:
        raise ValueError("the study folder does not pass `phoskintime study check`:\n- " +
                         "\n- ".join(report["validation"]["errors"]))
    for line in report["validation"]["warnings"]:
        print(f"warning: {line}")
    dropped = (report["validation"].get("counts") or {}).get("kinases_without_data") or {}
    if dropped.get("kinases"):
        print(f"kinases without data or a drive, left out by phoskintime ({len(dropped['kinases'])}): "
              f"{', '.join(dropped['kinases'])}; {len(dropped.get('dropped_edges') or [])} edge(s), "
              f"{len(dropped.get('sites_without_any_kinase') or [])} site(s) left without a kinase")
    return out


def run_command(folder, run_id: str) -> str:
    """The fit, which the owner runs. The run folder is named after the run id: the bundle records it."""
    return shlex.join(["phoskintime", "study", "run", str(folder), "--output-dir", str(Path(folder).parent / "runs" / run_id)])
