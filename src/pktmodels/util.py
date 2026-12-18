import hashlib, json, os
from pathlib import Path


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def sha256_json(obj) -> str:
    """Hash of a JSON-able object, independent of key order and whitespace."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def is_registry(folder) -> bool:
    """A registry folder holds the run specs and the licence records: `runs/` and `licences/`."""
    return (Path(folder) / "runs").is_dir() and (Path(folder) / "licences").is_dir()


def find_root(start=None, env=None) -> Path:
    """The registry the kit works on: PKT_MODELS_ROOT if set; else the nearest folder at or above `start` (default: the
    working folder) that is a registry; else the clone this code is in (a source checkout); else `start`.

    A clone keeps working from anywhere, as before; an installed kit (pip) works on the registry it is run in."""
    env = os.environ if env is None else env
    if env.get("PKT_MODELS_ROOT"):
        return Path(env["PKT_MODELS_ROOT"]).expanduser().resolve()
    start = Path(start or Path.cwd()).resolve()
    for folder in (start, *start.parents):
        if is_registry(folder):
            return folder
    clone = Path(__file__).resolve().parents[2]
    return clone if is_registry(clone) else start


ROOT = find_root()
