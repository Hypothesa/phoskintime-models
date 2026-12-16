#!/usr/bin/env python3
"""Fail if a tracked file must not be in a public repository. Standard library only (Python 3.11+).

Run by CI (job `public-safety`) and as a pre-commit hook. It looks at the names of tracked files (`git ls-files`, so a staged
file counts), not at their content; gitleaks looks for secrets.

Every file of a study under models/ also needs a licence record that permits redistribution. That rule is not written again
here: it is `pktmodels.licence.load` and `may_publish_bundle`, which `pkt-models register --public` uses. `pkt-models verify`
checks the licence copied into each run card; this check reads the record in licences/ itself and covers files that have no card."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = ROOT / "tools" / "public_safe_allowlist.txt"      # reviewed PDFs, one path per line
RULES = (
    (re.compile(r"(^|/)(private|fetched[^/]*)/", re.I), "private or fetched study data"),
    (re.compile(r"\.(xlsx|xls)$", re.I), "spreadsheet"),
    (re.compile(r"\.(dump|sql|sql\.gz)$", re.I), "database dump"),
    (re.compile(r"(^|/)\.env(\.(?!example$)[^/]+)?$", re.I), "environment file"),
    (re.compile(r"\.(pem|key)$", re.I), "key file"),
    (re.compile(r"^(?!models/).*\.pkt\.zip$", re.I), "run bundle outside models/ (a bundle contains its input series)"),
)


def tracked() -> list[str]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], check=True, capture_output=True).stdout
    return [p for p in out.decode().split("\0") if p]


def problems(paths: list[str]) -> list[str]:
    sys.path.insert(0, str(ROOT / "src"))
    from pktmodels import licence

    allowed = {line.strip() for line in ALLOWLIST.read_text().splitlines() if line.strip() and not line.startswith("#")} if ALLOWLIST.is_file() else set()
    found, studies = [], {}
    for p in paths:
        found += [f"{p}: {why}" for rule, why in RULES if rule.search(p)]
        if p.lower().endswith(".pdf") and p not in allowed:
            found.append(f"{p}: PDF that is not in {ALLOWLIST.relative_to(ROOT)}")
        parts = p.split("/")
        if parts[0] == "models" and len(parts) > 2:
            studies.setdefault(parts[1], p)
    for study, example in studies.items():
        try:
            if not licence.may_publish_bundle(licence.load(study, ROOT)):
                found.append(f"{example}: the licence record of {study} does not allow redistribution")
        except licence.LicenceError as e:
            found.append(f"{example}: {str(e).replace(str(ROOT) + '/', '')}")
    return found


if __name__ == "__main__":
    paths = tracked()
    bad = problems(paths)
    print("\n".join([f"public-safety: {len(bad)} problem(s)", *("- " + b for b in bad)]) if bad else f"public-safety: {len(paths)} tracked files, none flagged")
    sys.exit(1 if bad else 0)
