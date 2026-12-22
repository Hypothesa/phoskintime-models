"""Writes examples/guide/analysis.ipynb, the notebook form of examples/guide/analysis.py. `--check` fails if it is out of date.

The notebook calls the script's functions, so the two cannot differ; only the text between the steps is here."""
import json, sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "examples" / "guide" / "analysis.ipynb"
CELLS = [
    ("md", "# From study folders to results\n\nThis notebook does what `analysis.py` does, one step at a time. It uses that file's functions, so keep the two "
           "together, beside `studies/`. Each folder in `studies/` is one hypothesis on the same data. To run your own project, change only `studies/`.\n\n"
           "The numbers of the example are **invented**."),
    ("py", "from pathlib import Path\nimport analysis as a\n\nproject = Path.cwd()\n(project / \"report\").mkdir(exist_ok=True)\nfolders = a.studies(project)\nfolders"),
    ("md", "## 1. Check\n\nNothing is fitted yet. Read every warning: it says which kinases or factors have no data and are left out, and which start values were moved."),
    ("py", "for name, folder in folders.items():\n    print(name, *a.check(folder), sep=\"\\n  \")"),
    ("md", "## 2. Fit\n\nOne run per hypothesis. A finished run is reused; delete `results/<name>` to fit again. The example takes about a minute; a real study can take hours."),
    ("py", "%%capture log\nruns = a.fit(project, folders)"),
    ("md", "## 3. Which hypothesis do the data prefer?\n\nThe AIC weighs the fit against the number of fitted parameters; lower is better. It ranks the hypotheses you wrote down. "
           "It does not say that the best one is true."),
    ("py", "table = a.compare(runs)\ntable.to_csv(project / \"report\" / \"hypotheses.csv\", index=False)\ntable"),
    ("md", "## 4. The fitted parameters\n\nRates are per minute. `at_bound` means that the allowed range chose the value, not the data. `not assessed` means that no profile was computed: "
           "do not interpret such a value on its own."),
    ("py", "best = table.hypothesis[0]\na.use(runs[best])\nfitted = a.parameters(runs[best])\nfitted.to_csv(project / \"report\" / \"parameters.csv\", index=False)\nfitted"),
    ("md", "## 5. The fit against the data\n\nLook for a systematic miss, such as a peak the line never reaches. A small error with such a miss is still a wrong model."),
    ("py", "from IPython.display import Image\nImage(str(a.plot_fit(runs[best], project / \"report\" / \"fit.png\")))"),
    ("md", "## 6. A prediction: knock the kinase out\n\nThe fitted model without the kinase's activity. This is what the model implies, to be tested by an experiment."),
    ("py", "kinase = fitted.name[fitted.name.str.startswith(\"c_k[\")].iloc[0][4:-1]\n"
           "knockout = a.predict(runs[best], kinase, project / \"report\" / f\"knockout_{kinase}.pke.zip\")\n"
           "knockout.to_csv(project / \"report\" / f\"knockout_{kinase}.csv\")\nknockout"),
    ("md", "## 7. Export and bundle\n\nSBML and PEtab for other tools, and the check of the bundle: the one file that holds the whole run."),
    ("py", "%%capture log\nfiles = a.export(runs[best], project / \"report\")"),
    ("py", "a.bundle(runs[best])"),
]


def notebook() -> str:
    cells = []
    for i, (kind, text) in enumerate(CELLS):
        cell = {"cell_type": "markdown" if kind == "md" else "code", "id": f"step-{i:02d}", "metadata": {}, "source": text.splitlines(keepends=True)}
        cells.append(cell if kind == "md" else {**cell, "execution_count": None, "outputs": []})
    return json.dumps({"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
                       "nbformat": 4, "nbformat_minor": 5}, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(0 if OUT.read_text() == notebook() else f"{OUT} is out of date: python tools/build_notebook.py")
    OUT.write_text(notebook())
