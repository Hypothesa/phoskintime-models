"""Check that a tag may be released: python3 tools/check_release.py vX.Y.Z [ROOT]. Exit 1 and list every problem.

Run by .github/workflows/release.yml before anything is built or published, and by the maintainer before tagging.
- the version of the tag is the one in pyproject.toml, src/pktmodels/__init__.py, CITATION.cff and .zenodo.json;
- CHANGELOG.md has a section "## [X.Y.Z] - YYYY-MM-DD" with a real date, and CITATION.cff the same date-released;
- release-notes/vX.Y.Z.md exists and has no placeholder left;
- every dependency is pinned from a package index: PyPI refuses a git or URL dependency, and phoskintime is pinned
  exactly (==), as in uv.lock.
Standard library only."""
from __future__ import annotations
import datetime as dt
import json, re, sys, tomllib
from pathlib import Path

PLACEHOLDERS = ("RELEASE-DATE", "TODO", "TBD")


def _cff(text: str, key: str) -> str | None:
    m = re.search(rf"(?m)^{key}:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", text)
    return m.group(1).strip() if m else None


def problems(tag: str, root: Path) -> list[str]:
    out = []
    m = re.fullmatch(r"v(\d+\.\d+\.\d+)", tag)
    if not m:
        return [f"tag {tag!r} is not vX.Y.Z"]
    version = m.group(1)
    py = tomllib.loads((root / "pyproject.toml").read_text())
    init = re.search(r'__version__\s*=\s*"([^"]+)"', (root / "src" / "pktmodels" / "__init__.py").read_text())
    cff = (root / "CITATION.cff").read_text()
    zenodo_file = root / ".zenodo.json"
    zenodo = json.loads(zenodo_file.read_text()) if zenodo_file.exists() else {}
    found = {"pyproject.toml": py["project"]["version"], "src/pktmodels/__init__.py": init.group(1) if init else None,
             "CITATION.cff": _cff(cff, "version"), ".zenodo.json": zenodo.get("version")}
    out += [f"{where} has version {v!r}, the tag {version!r}" for where, v in found.items() if v != version]

    head = re.search(rf"(?m)^## \[{re.escape(version)}\] - (\S+)\s*$", (root / "CHANGELOG.md").read_text())
    date = None
    if not head:
        out.append(f"CHANGELOG.md has no section '## [{version}] - YYYY-MM-DD'")
    else:
        try:
            date = dt.date.fromisoformat(head.group(1)).isoformat()
        except ValueError:
            out.append(f"CHANGELOG.md: the date of [{version}] is {head.group(1)!r}, not YYYY-MM-DD")
    released = _cff(cff, "date-released")
    if date and released != date:
        out.append(f"CITATION.cff has date-released {released!r}, CHANGELOG.md {date!r}")

    notes = root / "release-notes" / f"{tag}.md"
    if not notes.is_file() or not notes.read_text().strip():
        out.append(f"{notes.relative_to(root)} is missing or empty")
    elif left := [p for p in PLACEHOLDERS if p in notes.read_text()]:
        out.append(f"{notes.relative_to(root)} still has {left}")

    for dep in py["project"]["dependencies"]:
        if "@" in dep or "://" in dep:
            out.append(f"dependency {dep!r} is not from a package index: PyPI refuses it")
    pkt = [d for d in py["project"]["dependencies"] if re.match(r"phoskintime\b(?!-)", d)]
    if not pkt or not re.fullmatch(r"phoskintime==\d+\.\d+\.\d+", pkt[0].replace(" ", "")):
        out.append(f"phoskintime must be pinned exactly (phoskintime==X.Y.Z), found {pkt}")
    lock = (root / "uv.lock").read_text()
    entry = re.search(r'(?ms)^\[\[package\]\]\nname = "phoskintime"\nversion = "([^"]+)"\nsource = \{ ([^}]*) \}', lock)
    if not entry or "registry" not in entry.group(2):
        out.append("uv.lock does not take phoskintime from a package index; run uv lock after pinning it")
    elif pkt and entry.group(1) != pkt[0].split("==")[-1].strip():
        out.append(f"uv.lock has phoskintime {entry.group(1)}, pyproject.toml {pkt[0]}")
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) not in (1, 2):
        print(__doc__.splitlines()[0]); return 2
    root = Path(argv[1] if len(argv) == 2 else Path(__file__).resolve().parents[1])
    found = problems(argv[0], root)
    for p in found:
        print(f"release check: {p}")
    print("release check: ok" if not found else f"release check: {len(found)} problem(s); nothing may be released")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
