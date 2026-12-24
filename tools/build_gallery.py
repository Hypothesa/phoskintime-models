#!/usr/bin/env python3
"""Write examples/gallery.py from the registry (src/pktmodels/registry.py): every line a Study offers, in `# %%` cells
grouped by question. Slow lines run only with PKTMODELS_SLOW=1; CI leaves them out.

    python tools/build_gallery.py            # write it
    python tools/build_gallery.py --check    # fail if it differs from the registry
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pktmodels import registry  # noqa: E402

OUT = ROOT / "examples" / "gallery.py"
HEAD = '''"""Every line a Study offers, grouped by question (written from src/pktmodels/registry.py by tools/build_gallery.py).

Run it after examples/my_study.py, in the same folder: the steps that finished there are skipped here. Lines marked
slow fit, sample or serve; they run only with PKTMODELS_SLOW=1. `study.help()` prints the same list.
"""
# %% setup
import os

from pktmodels import Study

SLOW = os.environ.get("PKTMODELS_SLOW") == "1"
SITE, KINASE = "STAT5A Y694", "JAK1"
study = Study("studies/il2", title="IL-2 signalling")
lab = study.model.lab
study.help()
'''


def text() -> str:
    out = [HEAD]
    for key, question in registry.QUESTIONS.items():
        rows = [e for e in registry.ENTRIES if e.question == key]
        out.append(f"\n# %% {question}")
        for e in rows:
            if e.slow:
                out.append(f"if SLOW:  # slow: {e.call}\n    {e.line}")
            elif e.needs:
                out.append(f"try:  # needs {e.needs}\n    {e.line}\nexcept Exception as err:\n"
                           f"    print(\"{e.line.split('(')[0]}: not available here:\", err)")
            else:
                out.append(e.line)
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    new = text()
    if "--check" in argv:
        if not OUT.is_file() or OUT.read_text() != new:
            print(f"{OUT.relative_to(ROOT)} differs from the registry: run python tools/build_gallery.py", file=sys.stderr)
            return 1
        return 0
    OUT.write_text(new)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
