"""The run folder: everything a Study saves goes to `<dir>/.run/pktmodels/<run id>/`.

`<dir>` is `$PKTMODELS_RUN_DIR`, else the folder of the running script, else the current folder (a notebook, a REPL).
The folder is made when the first file is written; one run per `Study(...)`. `.run/pktmodels/.gitignore` holds `*`,
so git ignores the folder in any repository; nothing else in `.run/` is touched (PyCharm keeps its shared run
configurations there). `latest` points at the newest run (`latest.txt` where a symlink cannot be made).
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime
from pathlib import Path

ENV = "PKTMODELS_RUN_DIR"
SUBDIR = Path(".run") / "pktmodels"


def base_dir() -> Path:
    """`$PKTMODELS_RUN_DIR`, else the directory of `__main__.__file__`, else the current folder."""
    if os.environ.get(ENV):
        return Path(os.environ[ENV]).expanduser().resolve()
    file = getattr(sys.modules.get("__main__"), "__file__", None)
    return Path(file).resolve().parent if file else Path.cwd()


def stem(name: str) -> str:
    """A file name made of a result's name: lower case, other characters as "_", at most 60 characters."""
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")[:60].strip("_") or "result"


class Run:
    """One run's folder, made when first needed."""

    def __init__(self, base: Path | None = None):
        self.base = Path(base) if base is not None else base_dir()
        self._folder: Path | None = None

    @property
    def root(self) -> Path:
        return self.base / SUBDIR

    @property
    def made(self) -> bool:
        return self._folder is not None

    @property
    def folder(self) -> Path:
        if self._folder is None:
            try:
                self.root.mkdir(parents=True, exist_ok=True)
                ignore = self.root / ".gitignore"
                if not ignore.is_file():
                    ignore.write_text("*\n", encoding="utf-8")
                rid = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
                folder, n = self.root / rid, 1
                while True:
                    try:
                        folder.mkdir()
                        break
                    except FileExistsError:
                        n += 1
                        folder = self.root / f"{rid}-{n}"
            except OSError as e:                     # not allowed, read-only, a file in the way
                raise type(e)(f"cannot write the run folder {self.root} ({e.strerror or e}); "
                              f"set {ENV} to a folder you can write") from e
            self._folder = folder
            self._point_latest()
        return self._folder

    def _point_latest(self) -> None:
        latest, tmp = self.root / "latest", self.root / f".latest-{os.getpid()}"
        try:
            if tmp.is_symlink() or tmp.exists():
                tmp.unlink()
            tmp.symlink_to(self._folder.name, target_is_directory=True)
            os.replace(tmp, latest)
        except OSError:
            (self.root / "latest.txt").write_text(self._folder.name + "\n", encoding="utf-8")

    def path(self, p) -> Path:
        """A relative path under this run's folder; an absolute one as given. Parent folders are made."""
        p = Path(p).expanduser()
        out = p if p.is_absolute() else self.folder / p
        out.parent.mkdir(parents=True, exist_ok=True)
        return out
