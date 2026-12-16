"""What the run card says about where the data came from and what was assumed."""
import json
import pytest
from pktmodels import build
from tests.test_registry import CLOSED, EMULATED, REAL, SPEC, repo  # noqa: F401  (fixture)


def _card(repo, **kw):
    return json.loads(repo.register("private", CLOSED, **kw).read_text())


@pytest.mark.parametrize("ref, kind", [
    (REAL, "real ChronosPTM (API)"), (EMULATED, "emulated, not served by ChronosPTM"),
    ({**REAL, "via": "records file"}, "records file stated to be ChronosPTM output"),
    ({"source": "chronosptm", "via": "emulated ETL (offline)"}, "emulated, not served by ChronosPTM"), ({}, "unknown")])
def test_card_names_the_data_source(repo, ref, kind):
    assert _card(repo, ref=ref)["data_source"]["kind"] == kind


def test_card_states_the_drive_is_assumed_not_measured(repo):
    d = build.load_run(SPEC)["prescribed"]["drive"]
    assert _card(repo)["drive_assumption"] == {"statement": "assumed, not measured", "kind": "exp_decay", "k_per_min": d["k_per_min"], "note": d["note"]}


def test_card_carries_observation_model_and_starting_fraction_policy(repo):
    c = _card(repo)
    assert c["observation_model"] == "linear_fc_mse"
    assert c["starting_fraction"] == {"initial_condition_policy": "model_defaults", "statement": "assumed, not measured"}
