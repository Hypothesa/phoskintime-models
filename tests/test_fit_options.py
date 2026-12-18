"""Optional [fit] keys of the run spec: observation_model (with its priors file) and initial_condition_policy."""
import copy, tomllib
import pandas as pd, pytest
from pktmodels import build
from pktmodels.util import ROOT

SPEC = ROOT / "runs" / "vujanac2026_treg_il2_pulse.toml"
TIMES = [0.0, 15.0, 60.0, 120.0, 180.0]
SITES = pd.DataFrame([{"GeneID": "STAT5A", "Psite": "Y_694", "x1": 1.0, "x2": 5.0, "x3": 4.0, "x4": 3.0, "x5": 2.0}])  # invented


def _build(tmp_path, monkeypatch, name, **fit):
    """Build in its own folder under the same relative path, so that outputs can be compared byte by byte."""
    spec = copy.deepcopy(build.load_run(SPEC))
    for k in ("observation_model", "initial_condition_policy"):
        spec["fit"].pop(k, None)
    spec["fit"].update(fit)
    cwd = tmp_path / name; cwd.mkdir(); monkeypatch.chdir(cwd)
    build.build_project(spec, SITES, TIMES, "proj")
    return cwd / "proj"


def _files(p):
    return {str(f.relative_to(p)): f.read_bytes() for f in p.rglob("*") if f.is_file()}


def _net(p):
    return tomllib.loads((p / "config.toml").read_text())["networkmodel"]


def test_missing_keys_equal_the_explicit_defaults_byte_for_byte(tmp_path, monkeypatch):
    plain = _build(tmp_path, monkeypatch, "plain")
    explicit = _build(tmp_path, monkeypatch, "explicit", observation_model="linear_fc_mse", initial_condition_policy="data")
    assert _files(plain) == _files(explicit)
    assert sorted(_files(plain)) == ["config.toml", "data/kinase_net.csv", "data/ms.csv", "data/tf_net.csv",
                                     "priors_lognormal.toml", "stat5_pulse.toml"]
    net = _net(plain)
    assert (net["observation_model"], net["prior_file"], net["initial_condition_policy"]) == \
        ("linear_fc_mse", "priors_lognormal.toml", "data")


def test_model_defaults_changes_only_the_policy_line(tmp_path, monkeypatch):
    plain = _build(tmp_path, monkeypatch, "plain")
    p = _build(tmp_path, monkeypatch, "md", initial_condition_policy="model_defaults")
    a, b = ((x / "config.toml").read_text().splitlines() for x in (plain, p))
    assert [(x, y) for x, y in zip(a, b, strict=True) if x != y] == \
        [('initial_condition_policy = "data"', 'initial_condition_policy = "model_defaults"')]


def test_log_option_writes_the_likelihood_priors_and_passes_validation(tmp_path, monkeypatch):
    from pktmodels.pkt import api as _api; api = _api()
    p = _build(tmp_path, monkeypatch, "log", observation_model="log_fc_gaussian")
    net = _net(p)
    assert (net["observation_model"], net["prior_file"]) == ("log_fc_gaussian", "priors_likelihood.toml")
    priors = tomllib.loads((p / "priors_likelihood.toml").read_text())
    assert priors["global"]["mode"] == "likelihood" and not (p / "priors_lognormal.toml").exists()
    rep = api.validate_inputs(p / "config.toml")
    assert rep.ok is True, rep.errors


@pytest.mark.parametrize("key, bad", [("observation_model", "log"), ("observation_model", ""),
                                      ("initial_condition_policy", "steady_state_all"), ("initial_condition_policy", 0.01)])
def test_other_values_raise_a_clear_error_and_write_nothing(tmp_path, monkeypatch, key, bad):
    with pytest.raises(ValueError, match=rf"\[fit\] {key} must be one of"):
        _build(tmp_path, monkeypatch, "bad", **{key: bad})
    assert not (tmp_path / "bad" / "proj").exists()


def test_logfc_spec_differs_from_the_linear_spec_only_in_run_id_and_observation_model():
    lin, log = build.load_run(SPEC), build.load_run(SPEC.with_name("vujanac2026_treg_il2_pulse_logfc.toml"))
    assert (lin["fit"].pop("observation_model"), log["fit"].pop("observation_model")) == ("linear_fc_mse", "log_fc_gaussian")
    assert lin["run"].pop("id") != log["run"].pop("id")
    assert lin == log


def test_exports_default_to_none_and_the_library_reads_it(tmp_path, monkeypatch):
    """phoskintime 0.7.1 writes every export after a run unless told otherwise; the kit writes exports = "none"."""
    from pktmodels.pkt import api as _api; api = _api()
    p = _build(tmp_path, monkeypatch, "plain")
    assert _net(p)["exports"] == "none"
    assert api.load_config(p / "config.toml")["exports"] == "none"
    assert api.validate_inputs(p / "config.toml").ok is True


@pytest.mark.parametrize("value", ["all", "standards", "webapp", "standards,webapp"])
def test_exports_from_the_spec_change_only_that_line(tmp_path, monkeypatch, value):
    plain = _build(tmp_path, monkeypatch, "plain")
    p = _build(tmp_path, monkeypatch, "x", exports=value)
    a, b = ((x / "config.toml").read_text().splitlines() for x in (plain, p))
    assert [(x, y) for x, y in zip(a, b, strict=True) if x != y] == [('exports = "none"', f'exports = "{value}"')]


@pytest.mark.parametrize("bad", ["sbml", "webapp,pdf", ""])
def test_other_exports_raise_a_clear_error(tmp_path, monkeypatch, bad):
    with pytest.raises(ValueError, match=r"\[fit\] exports must be"):
        _build(tmp_path, monkeypatch, "bad", exports=bad)
    assert not (tmp_path / "bad" / "proj").exists()
