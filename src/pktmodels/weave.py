"""ptmweave: canonical ids and networks. The only module that imports it."""
from __future__ import annotations
import tempfile
from pathlib import Path
import pandas as pd


class WeaveError(RuntimeError):
    pass


def mapper(mapping=None, cache=None, offline=False):
    """A function for fetch.to_study: ids_input.csv's table -> the ids.csv that `ptmweave map` writes for it.

    mapping: a mapping table of your own (`--mapping`: a path or a DataFrame); else the UniProt files in ptmweave's cache."""
    def run(table: pd.DataFrame) -> pd.DataFrame:
        from ptmweave.cli import main
        with tempfile.TemporaryDirectory() as tmp:
            source, out, own = (Path(tmp) / n for n in ("ids_input.csv", "ids.csv", "mapping.csv"))
            table.to_csv(source, index=False)
            given = mapping
            if isinstance(mapping, pd.DataFrame):
                mapping.to_csv(own, index=False); given = own
            argv = ["map", str(source), "-o", str(out), *_options(given, cache, offline)]
            if code := main(argv):
                raise WeaveError(f"ptmweave map failed (exit {code})")
            return pd.read_csv(out, dtype=str, keep_default_na=False)
    return run


def _options(mapping, cache, offline) -> list[str]:
    return [*(x for flag, v in (("--mapping", mapping), ("--cache", cache)) if v is not None for x in (flag, str(v))),
            *(["--offline"] if offline else [])]


def version() -> str:
    try:
        from importlib.metadata import version as v
        return v("ptmweave")
    except Exception:       # noqa: BLE001 - only recorded
        return "unknown"


def build_network(entities_csv, out, *, sources: list[str], min_evidence: str, expand: str | None = None,
                  mapping=None, cache=None, offline=False) -> None:
    """`ptmweave build <entities> -o <out> --sources ... --min-evidence ...` (the sources must have been fetched)."""
    from ptmweave.cli import main
    argv = ["build", str(entities_csv), "-o", str(out), "--sources", ",".join(sources), "--min-evidence", str(min_evidence)]
    if expand:
        argv += ["--expand", str(expand)]
    argv += _options(mapping, cache, offline)
    if code := main(argv):
        raise WeaveError(f"ptmweave build failed (exit {code}): ptmweave {' '.join(argv)}")


def module():
    """The `ptmweave` package (`build`, `read`, `Network`), for `pktmodels.Study.network` (through `pktmodels.tools`)."""
    import ptmweave
    return ptmweave


def map_file(source, out, *, key: str | None = None, mapping=None, cache=None, offline=False) -> Path:
    """`ptmweave map <source> -o <out> [--key KEY]`, e.g. on what `ptmcurve entities` wrote (key "site_id")."""
    from ptmweave.cli import main
    argv = ["map", str(source), "-o", str(out), *(["--key", key] if key else []), *_options(mapping, cache, offline)]
    if code := main(argv):
        raise WeaveError(f"ptmweave map failed (exit {code}): ptmweave {' '.join(argv)}")
    return Path(out)
