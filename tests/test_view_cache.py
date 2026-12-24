"""The session cache: a View of a step is computed once and reused until a step finishes or the data change."""
import os, time

import pandas as pd
import pytest

from pktmodels import Study


class Owner:
    """A step as the cache sees it: the files whose change means "compute again"."""

    def __init__(self, files):
        self.files = files

    def _fingerprint_files(self):
        return self.files


@pytest.fixture
def setup(tmp_path):
    s = Study(tmp_path / "s")
    steps = tmp_path / "steps.json"
    steps.write_text("{}")
    calls = []

    def table():
        calls.append(1)
        return pd.DataFrame({"a": [1, 2, 3]})
    return s, Owner([steps, tmp_path / "data.xlsx"]), table, calls, steps


def _touch(path):
    path.write_text(path.read_text() + " ") if path.exists() else path.write_text("x")
    t = time.time() + 5
    os.utime(path, (t, t))


def test_a_second_call_does_not_recompute(setup):
    s, owner, table, calls, _ = setup
    s.view("t", owner=owner, table=table).table()
    s.view("t", owner=owner, table=table).table()
    assert len(calls) == 1


def test_a_finished_step_or_new_data_recomputes(setup, tmp_path):
    s, owner, table, calls, steps = setup
    s.view("t", owner=owner, table=table).table()
    _touch(steps)
    s.view("t", owner=owner, table=table).table()
    assert len(calls) == 2
    _touch(tmp_path / "data.xlsx")
    s.view("t", owner=owner, table=table).table()
    assert len(calls) == 3


def test_editing_a_returned_table_does_not_change_the_cache(setup):
    s, owner, table, calls, _ = setup
    df = s.view("t", owner=owner, table=table).table()
    df.loc[0, "a"] = 99
    assert s.view("t", owner=owner, table=table).table().loc[0, "a"] == 1 and len(calls) == 1


def test_views_of_two_owners_with_one_name_are_kept_apart(setup):
    s, owner, table, calls, _ = setup
    other = Owner(owner.files)
    s.view("model fit", owner=owner, table=table).table()
    s.view("model fit", owner=other, table=table).table()
    assert len(calls) == 2


def test_options_are_part_of_the_key(setup):
    s, owner, _, _, _ = setup
    seen = []

    def table(site=None):
        seen.append(site)
        return pd.DataFrame({"site": [site]})
    v = s.view("t", owner=owner, table=table)
    assert v.table(site="A").site[0] == "A" and v.table(site="B").site[0] == "B" and v.table(site="A").site[0] == "A"
    assert seen == ["A", "B"]


def test_a_view_without_owner_is_not_cached(setup):
    s, _, table, calls, _ = setup
    s.view("t", table=table).table()
    s.view("t", table=table).table()
    assert len(calls) == 2


def test_summary_uses_the_cached_table(setup):
    s, owner, table, calls, _ = setup
    v = s.view("t", owner=owner, table=table)
    v.table()
    assert "3 rows" in v.summary(print_it=False) and len(calls) == 1


def test_figures_are_cached_as_the_same_object(setup):
    from matplotlib.figure import Figure
    s, owner, _, _, _ = setup
    made = []

    def plot(top=10):
        made.append(top)
        return Figure()
    a = s.view("f", owner=owner, plot=plot).plot()
    b = s.view("f", owner=owner, plot=plot).plot()
    assert a is b and made == [10]
