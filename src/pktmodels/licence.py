"""Study licence records (licences/<study_key>.toml) and the rules that depend on them. Not legal advice.

A record says what the article's licence is and what the OWNER has decided about redistributing values:
    license            e.g. "CC-BY-4.0", "CC-BY-NC-4.0", "CC0", "AAAS-exclusive", "unknown"
    redistribute_data  true only if the licence lets the whole data/bundle be redistributed (CC licences)
    numeric_values_ok  owner decision: may the numeric values alone (no prose, no figures, no files) be published?
Unknown or missing = nothing is published."""
from __future__ import annotations
import tomllib
from pathlib import Path
from .util import ROOT

OPEN = {"CC0", "CC-BY-4.0", "CC-BY-NC-4.0", "public-domain"}
URLS = {"CC0": "https://creativecommons.org/publicdomain/zero/1.0/", "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
        "CC-BY-NC-4.0": "https://creativecommons.org/licenses/by-nc/4.0/"}
REQUIRED = ("doi", "license", "redistribute_data", "numeric_values_ok", "attribution")


class LicenceError(ValueError):
    pass


def load(study_key: str, root=ROOT) -> dict:
    p = Path(root) / "licences" / f"{study_key}.toml"
    if not p.is_file():
        raise LicenceError(f"no licence record {p}: write one (docs/LICENSING.md) before publishing anything for this study")
    with open(p, "rb") as fh:
        d = tomllib.load(fh)
    missing = [k for k in REQUIRED if k not in d]
    if missing:
        raise LicenceError(f"{p.name}: missing {missing}")
    if d["license"] in OPEN and not d["redistribute_data"]:
        pass  # allowed: owner may be stricter than the licence
    if d["redistribute_data"] and d["license"] not in OPEN:
        raise LicenceError(f"{p.name}: redistribute_data=true needs an open licence ({sorted(OPEN)}), got {d['license']!r}")
    return d


def may_publish_values(d: dict) -> bool:
    return bool(d["redistribute_data"] or d["numeric_values_ok"])


def may_publish_bundle(d: dict) -> bool:
    """A bundle embeds the input series and provenance copies, so it is data redistribution."""
    return bool(d["redistribute_data"])
