"""tools/run_my_study.py --summary: each line of the example with its time and what it returned, for CI's job summary."""
import importlib.util, sys
from pktmodels.util import ROOT

sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location("run_my_study", ROOT / "tools" / "run_my_study.py")
rms = importlib.util.module_from_spec(spec); spec.loader.exec_module(rms)

LINES = [
    {"n": 1, "code": "study = Study('studies/il2')", "seconds": 0.4, "returned": None, "wrote": 2},
    {"n": 2, "code": "study.model.fit(starts=4)\n# more", "seconds": 312.0, "returned": "View",
     "wrote": 120},
]


def test_the_summary_lists_each_line_with_its_time_and_result():
    md = rms.summary_md(LINES, {"phoskintime": "0.8.0"}, {"results": (120, 13 * 2 ** 20)}, failed=None)
    assert "| 2 | `study.model.fit(starts=4)` | 312.0 | View | 120 |" in md
    assert "| phoskintime | 0.8.0 |" in md and "| results | 120 | 13.0 MB |" in md
    assert "ran top to bottom" in md and "5.2 min" in md


def test_a_failed_line_is_named_in_the_summary():
    md = rms.summary_md(LINES, {}, {}, failed=(2, "RuntimeError: no libxml2.so.2"))
    assert "stopped at line 2" in md and "RuntimeError: no libxml2.so.2" in md and "ran top to bottom" not in md


def test_a_pipe_or_backtick_in_the_code_keeps_the_table():
    md = rms.summary_md([{"n": 1, "code": "x = a | b  # `c`", "seconds": 0, "returned": None, "wrote": 0}],
                        {}, {}, failed=None)
    assert "| 1 | `x = a \\| b  # 'c'` |" in md


def test_a_stand_in_run_says_so():
    assert "on stand-ins (not fits)" in rms.summary_md(LINES, {}, {}, failed=None, real=False)
