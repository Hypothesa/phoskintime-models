"""Skip a finished step when nothing it read has changed (M6).

A step records, when it finishes, the sha256 of every file it read and its settings, in the study folder's
`.pktmodels/steps.json` (a hidden folder: PhosKinTime's record of the folder leaves it out). Next time the step is
skipped, and says so, when the files hash the same, the settings are equal and what it wrote is still there.
`again=True` runs it anyway.
"""
from __future__ import annotations

import json
from pathlib import Path

from pktmodels.util import sha256_file, sha256_json

STATE = ".pktmodels/steps.json"


def files_sha256(paths) -> dict[str, str]:
    """`{path: sha256}` of the given files and of every file under the given folders (hidden ones and results* left
    out, as PhosKinTime's record of a study folder does); a path that does not exist hashes as "missing"."""
    out = {}
    for p in map(Path, paths):
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                rel = f.relative_to(p).parts
                if f.is_file() and not any(x.startswith(".") or x.startswith("results") for x in rel):
                    out[f.as_posix()] = sha256_file(f)
        else:
            out[p.as_posix()] = sha256_file(p) if p.is_file() else "missing"
    return out


def _jsonable(settings: dict) -> dict:
    return json.loads(json.dumps(settings, default=str, sort_keys=True))


class Steps:
    """The step records of one study folder."""

    def __init__(self, study_dir, say=print):
        self.path = Path(study_dir) / STATE
        self.say = say

    def _read(self) -> dict:
        return json.loads(self.path.read_text()) if self.path.is_file() else {}

    def record(self, step: str) -> dict | None:
        return self._read().get(step)

    def unchanged(self, step: str, reads, settings: dict, outputs=(), label: str | None = None) -> bool:
        """True (and says so) when `step` finished on these files and settings and its outputs exist."""
        rec = self.record(step)
        if rec is None or not all(Path(o).exists() for o in outputs):
            return False
        same = rec["reads_sha256"] == sha256_json(files_sha256(reads)) and rec["settings"] == _jsonable(settings)
        if same:
            self.say(f"{label or step}: skipped: it finished before on the same files and settings (sha256); "
                     f".fit(again=True) runs it again")
        return same

    def done(self, step: str, reads, settings: dict, outputs=()) -> None:
        state = self._read()
        state[step] = {"reads_sha256": sha256_json(files_sha256(reads)), "settings": _jsonable(settings),
                       "outputs": [str(o) for o in outputs]}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(state, indent=1, sort_keys=True))
