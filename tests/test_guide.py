"""The guide cannot drift from the released versions: its project is built and fitted, its notebook executed, and every example
on its pages run. Invented data; two small fits, about a minute."""
import json, os, re, subprocess, sys, tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, pytest
from pktmodels.util import ROOT

GUIDE, PAGES = ROOT / "examples" / "guide", sorted((ROOT / "docs" / "guide").glob("*.md"))
# no GLIBC_TUNABLES: phoskintime 0.7.1 needed it to start a fit, 0.7.2 does not (GAPS P-7)
ENV = {**{k: v for k, v in os.environ.items() if k != "GLIBC_TUNABLES"}, "MPLBACKEND": "Agg", "PYTHONWARNINGS": "ignore"}
# what a page must print: an example that runs but finds nothing would otherwise pass
PRINTS = {"paper": ["inhibits_KINA", "no_effect"], "data": ["log2_fc", "ligand_inhibitor", "ok"], "network": ["enzyme->site", "P00004", "no network: True"],
          "mechanism": [*(f"{f} True" for f in ("distributive", "sequential", "combinatorial", "saturation")), "primed: True"],
          "fit": ["bounds: True", "pooling: True", "latent: True"], "results": ["c_k[P00002]", "profiles: 0", "'schema': '1.7'"],
          "predict": ["knockout", "dose_response", "without data:", "early", "late", "['petab', 'sbml']"]}


def blocks(page: Path, language: str) -> list[str]:
    """Fenced blocks, those inside a tab too."""
    found = re.findall(rf"^( *)```{language}\n(.*?)^\1```", page.read_text(), re.S | re.M)
    return [re.sub(rf"^{indent}", "", text, flags=re.M) for indent, text in found]


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    folder = tmp_path_factory.mktemp("guide") / "project"
    for command in ([GUIDE / "make_study.py", folder], [folder / "analysis.py"]):
        done = subprocess.run([sys.executable, *map(str, command)], cwd=folder.parent, env=ENV, capture_output=True, text=True, timeout=600)
        assert done.returncode == 0, done.stderr[-3000:]
    return folder


@pytest.fixture(scope="module")
def ran(project):
    """Every page's Python blocks as one program, each in its own process, as a notebook would run them."""
    def one(page):
        code = "\n".join(blocks(page, "python"))
        if not code:
            return None
        program = "import sys; exec(compile(sys.argv[1], sys.argv[2], 'exec'), {'__name__': 'page'})"
        return subprocess.run([sys.executable, "-c", program, code, page.name], cwd=project, capture_output=True, text=True, timeout=600,
                              env={**ENV, "PYTHONPATH": str(project)})
    with ThreadPoolExecutor(3) as pool:
        return dict(zip((p.stem for p in PAGES), pool.map(one, PAGES)))


def test_the_script_finds_the_hypothesis_the_data_were_made_with(project):
    table = pd.read_csv(project / "report" / "hypotheses.csv")
    assert list(table.hypothesis) == ["inhibits_KINA", "no_effect"] and table.delta_AIC[1] > 10
    assert set(table.observations) == {96}                    # the 16 baseline values are 1 by construction and are not counted


def test_the_script_writes_its_report(project):
    report = project / "report"
    assert (report / "fit.png").stat().st_size > 10_000 and (report / "petab" / "problem.yaml").is_file() and list((report / "sbml").glob("*.xml"))
    knockout = pd.read_csv(report / "knockout_P00002.csv")
    late = knockout[knockout.time == 20]
    assert len(late) == 2 and (late["knockout_P00002"] < late["timecourse"]).all()


def test_the_notebook_runs_and_is_built_from_its_source(project):
    import nbformat
    from nbclient import NotebookClient
    assert subprocess.run([sys.executable, ROOT / "tools" / "build_notebook.py", "--check"]).returncode == 0
    book = nbformat.read(project / "analysis.ipynb", as_version=4)
    NotebookClient(book, timeout=600, resources={"metadata": {"path": str(project)}}).execute()
    shown = json.dumps([c.get("outputs") for c in book.cells])
    assert "inhibits_KINA" in shown and "image/png" in shown and "knockout_P00002" in shown


@pytest.mark.parametrize("page", [p.stem for p in PAGES])
def test_the_python_on_the_page_runs(ran, page):
    done = ran[page]
    if done is None:
        assert page not in PRINTS
        return
    assert done.returncode == 0, done.stderr[-3000:]
    assert [text for text in PRINTS[page] if text not in done.stdout] == [], done.stdout[-3000:]


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_the_toml_on_the_page_parses(page):
    for text in blocks(page, "toml"):
        tomllib.loads(text)


HELP = {}
SEPARATE = ("kinopt", "tfopt", "ptmcurve", "uvx", "cargo", "pip", "git", "cd", "uv")      # tools/check_guide_tools.py runs the first two


def commands():
    for page in PAGES:
        for text in blocks(page, "bash"):
            for line in text.replace("\\\n", " ").splitlines():
                words = line.split("#")[0].split()
                if words and words[0] not in SEPARATE:
                    yield pytest.param(words, id=f"{page.stem}: {' '.join(words[:3])}")


@pytest.mark.parametrize("words", commands())
def test_the_commands_on_the_page_exist(words):
    """Each command and each of its options is in the installed program's own help. The command itself is not run."""
    depth = {"phoskintime": 3, "ptmweave": 2, "pkt-models": 2}[words[0]]
    command = tuple(words[:depth])
    if command not in HELP:
        done = subprocess.run([str(Path(sys.executable).parent / words[0]), *command[1:], "--help"], env={**ENV, "COLUMNS": "200"}, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr[-800:]
        HELP[command] = re.sub(r"\x1b\[[0-9;]*m", "", done.stdout)          # on GitHub the help is coloured, inside option names too
    assert [w for w in words if w.startswith("-") and w not in HELP[command]] == []


def test_aic_of_a_run_with_one_condition_equals_phoskintimes(tmp_path):
    """`analysis.compare` exists only because `api.compare_runs` refuses several conditions (GAPS P-22). Here both must agree.
    With the guide's four starts: whether one single start converges within its budget depends on the processor."""
    code = f"""
import sys; sys.path.insert(0, {str(GUIDE)!r})
from pathlib import Path
import analysis, make_study as m
from phoskintime import study
from phoskintime.networkmodel.run import api
sheets = {{k: v[v.condition == "ligand"].drop(columns="condition") if k in ("phospho", "protein", "mrna") else v for k, v in m.data_sheets("").items() if k != "conditions"}}
run = Path(study.run(m.make_study(Path("one"), sheets=sheets), Path("run").resolve()))
ours, theirs = analysis.compare({{"one": run}}).iloc[0], api.compare_runs([run]).iloc[0]
assert (ours.observations, ours.parameters) == (theirs.n, theirs.k), (ours, theirs)
assert abs(ours.AIC - theirs.AIC) < 1e-6
"""
    done = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=ENV, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-3000:]
