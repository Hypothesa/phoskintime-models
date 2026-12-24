"""pktmodels.Study: each method returns what the tool's own function returns on the same invented input.

phoskintime's study folders, `study.map_ids` (`ptmweave map` with an invented mapping table, offline), the model
families and ptmweave's build output format are the released ones. The tools' Python classes are the stand-ins of
tests/standins.py until they are released; nothing here is a fit."""
import json, os, shutil, subprocess, sys
from pathlib import Path

import pandas as pd
import pytest
from matplotlib.figure import Figure

from pktmodels import Study, pkt, tools
from pktmodels.names import Names
from pktmodels.view import NotForThis, View
from pktmodels.util import ROOT
from tests import standins

RAW = ROOT / "examples" / "raw"
SITE, KINASE = "STAT5A Y694", "JAK1"
SITE_ID, KINASE_ID = "P42229-Y-694-phospho", "P23458"


@pytest.fixture(autouse=True)
def stand_ins(monkeypatch):
    monkeypatch.setenv("MPLBACKEND", "Agg")
    monkeypatch.setenv("PATH", f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}")
    standins.install()
    yield
    standins.remove()


def calls(tool, method):
    return [c for c in standins.CALLS if c[0] == tool and c[1] == method]


@pytest.fixture
def study(tmp_path):
    """The example's study with its three layers (invented data)."""
    s = Study(tmp_path / "il2", title="IL-2", mapping=RAW / "mapping.csv", offline=True)
    s.data.add("phospho", RAW / "sites.txt", design=RAW / "design.tsv", baseline=0)
    s.data.add("conditions", RAW / "conditions.csv")
    s.data.add("protein", RAW / "protein.csv", unit="min", values="linear_fc")
    s.data.add("mrna", RAW / "rna.csv", unit="h", values="linear_fc")
    return s


@pytest.fixture
def built(study):
    study.network.build()
    return study


# ---- View ------------------------------------------------------------------------------------------------------------
def test_a_view_has_its_four_words_and_says_when_one_makes_no_sense(tmp_path):
    df = pd.DataFrame({"a": [3, 2, 1], "b": ["x", "y", "z"]})
    v = View("t", table=lambda: df)
    assert v.table().equals(df) and v.table(top=2).equals(df.head(2))
    for suffix in (".csv", ".tsv", ".xlsx", ".json", ".html", ".md"):
        assert v.save(tmp_path / f"t{suffix}").stat().st_size > 0
    assert pd.read_csv(tmp_path / "t.csv").equals(df)
    with pytest.raises(NotForThis, match=r"^t is a table, not a figure; use \.table\(\) or \.save\(\)$"):
        v.plot()
    with pytest.raises(NotForThis, match="unknown suffix"):
        v.save(tmp_path / "t.docx")
    assert "3 rows, 2 columns" in v.summary(print_it=False)
    f = View("f", plot=lambda top=10: Figure())
    assert isinstance(f.plot(), Figure) and f.save(tmp_path / "f.svg").stat().st_size > 0
    with pytest.raises(NotForThis, match="f is a figure, not a table"):
        f.table()
    t = View("e", text=lambda: "# eq\n")
    assert t.save(tmp_path / "e.md").read_text() == "# eq\n" and str(t) == "# eq\n"


# ---- folder, data, ids, names --------------------------------------------------------------------------------------
def test_a_new_folder_is_made_by_study_init_and_an_existing_one_opened(tmp_path):
    s = Study(tmp_path / "s", title="My study")
    ref = tmp_path / "ref"
    pkt.study().init(ref, name="My study")
    assert (s.root / "config.toml").read_text() == (ref / "config.toml").read_text()
    assert sorted(p.name for p in s.root.iterdir()) == sorted(p.name for p in ref.iterdir())
    again = Study(tmp_path / "s")
    assert again.title == "My study"


def test_data_add_writes_the_sheet_and_meta_row_as_study_init_lays_them_out(study):
    book = pd.read_excel(study.data.path, sheet_name=None, dtype=object)
    init = Study(study.root.parent / "empty").data.path
    headers = {k: list(v.columns) for k, v in pd.read_excel(init, sheet_name=None).items()}
    assert list(book) == list(headers)
    for layer in ("mrna", "protein", "phospho"):
        named = [c for c in headers[layer] if c != "0"]
        cols = list(book[layer].columns)
        assert [c for c in cols if c in named] == [c for c in named if c in cols]
        assert cols[:len([c for c in cols if c in named])] == [c for c in cols if c in named]
    protein = pd.read_csv(RAW / "protein.csv", dtype=object)
    assert (book["protein"].astype(str).to_numpy() == protein.astype(str).to_numpy()).all()   # values as they are
    mrna = book["mrna"]
    assert list(mrna.columns) == ["protein", "gene", "condition", "replicate", "0", "0.25", "0.5", "1"]
    meta = book["meta"].set_index("sheet")
    assert meta.loc["protein", "time_unit"] == "min" and meta.loc["mrna", "time_unit"] == "h"
    assert meta.loc["phospho", "value_type"] == "log2_intensity" and meta.loc["mrna", "value_type"] == "linear_fc"
    assert float(meta.loc["phospho", "baseline"]) == 0.0 and pd.isna(meta.loc["protein", "baseline"])
    (file, out), kw = calls("ptmcurve", "convert")[0][2], calls("ptmcurve", "convert")[0][3]
    assert Path(file) == RAW / "sites.txt" and kw == {"design": RAW / "design.tsv"}
    converted = pd.read_csv(out)
    assert set(book["phospho"]["position"].astype(int)) == set(converted["position"])
    cell = book["phospho"].query("position == '694' and replicate == '2'")["15"].iloc[0]
    assert float(cell) == converted.query("position == 694 and sample == 'IL2_15min_2'")["value"].iloc[0]  # unchanged


def test_data_add_takes_nothing_for_granted(study, tmp_path):
    with pytest.raises(ValueError, match="give unit= and values="):
        study.data.add("protein", RAW / "protein.csv")
    with pytest.raises(Exception, match="unknown value_type 'fold'"):           # phoskintime's own spelling check
        study.data.add("protein", RAW / "protein.csv", unit="min", values="fold")
    twice = tmp_path / "twice.csv"
    pd.concat([pd.read_csv(RAW / "rna.csv")] * 2).to_csv(twice, index=False)
    with pytest.raises(ValueError, match="second value"):
        study.data.add("mrna", twice, unit="h", values="linear_fc")
    with pytest.raises(ValueError, match="layer 'rna'"):
        study.data.add("rna", RAW / "rna.csv", unit="h", values="linear_fc")


def test_the_baseline_is_the_user_s_choice_of_phoskintime_s_two_forms(study):
    from phoskintime.study.convert import ConvertError
    with pytest.raises(ConvertError, match=r"value_type 'log2_intensity' needs a baseline \(a time, or \"first\"\)"):
        study.data.add("phospho", RAW / "sites.txt", design=RAW / "design.tsv")    # phoskintime's refusal, unchanged
    before = study.data.sheets()["phospho"]
    with pytest.raises(ConvertError, match="baseline 'start' is not a time or \"first\""):
        study.data.add("phospho", RAW / "sites.txt", design=RAW / "design.tsv", baseline="start")
    assert study.data.sheets()["phospho"].equals(before)                           # nothing written on a refusal
    for form, want in ((0, 0.0), ("first", "first")):
        study.data.add("phospho", RAW / "sites.txt", design=RAW / "design.tsv", baseline=form)
        got = study.data.meta().set_index("sheet").loc["phospho", "baseline"]
        assert (float(got) if want != "first" else got) == want
    study.data.add("protein", RAW / "protein.csv", unit="min", values="linear_fc")   # fold changes need none
    from pktmodels import registry
    assert 'baseline="first"' in study.help(print_it=False)


def test_ids_are_mapped_by_phoskintime_and_mapped_again_only_when_the_data_change(study):
    first = study.ids()
    assert first == {"entities": 7, "ok": 7, "not_ok": {}}
    assert study.ids() is None
    study.data.add("protein", RAW / "protein.csv", unit="min", values="linear_fc")    # the same sheet: kept
    assert study.ids() is None
    assert study.ids(again=True)["ok"] == 7


def test_names_resolve_in_one_place(built):
    n = Names(built.root)
    assert n.resolve(SITE) == n.resolve("STAT5A_Y694") == n.resolve("stat5a pY694") == n.resolve(SITE_ID) == SITE_ID
    assert n.resolve(KINASE) == n.resolve(KINASE_ID) == KINASE_ID
    assert n.label(SITE_ID) == "STAT5A Y694" and n.to_engine(SITE_ID) == ("P42229", "Y_694")
    with pytest.raises(KeyError, match=r"'STAT5A Y695' is not an entity.*closest: STAT5A Y694"):
        n.resolve("STAT5A Y695")
    with pytest.raises(KeyError, match="not an entity"):
        n.resolve(KINASE, kind="site")


def test_a_protein_only_in_the_network_has_a_name(built, monkeypatch):
    nodes = pd.read_parquet(built.root / "network" / "nodes.parquet")
    extra = nodes.iloc[[0]].assign(id="Q00001", kind="protein", uniprot="Q00001", gene="KINX", residue=None,
                                   position=None, ptm=None, in_input=False)
    pd.concat([nodes, extra]).to_parquet(built.root / "network" / "nodes.parquet")
    assert built.resolve("KINX") == "Q00001"


def test_from_chronosptm_writes_the_layers_fetch_writes(tmp_path):
    from tests.studykit import records
    mapping = tmp_path / "m.csv"
    pd.DataFrame({"uniprot": ["P42229"], "gene": ["STAT5A"]}).to_csv(mapping, index=False)
    s = Study(tmp_path / "c", mapping=mapping, offline=True)
    s.data.from_chronosptm("Synthetic2026_demo", records=records())
    fetched = s.root / ".pktmodels" / "fetched" / "Synthetic2026_demo" / "data.xlsx"
    want = pd.read_excel(fetched, sheet_name="phospho", dtype=object)
    assert s.data.sheets()["phospho"].equals(want)
    meta = s.data.meta().set_index("sheet")
    assert (meta.loc["phospho", "time_unit"], meta.loc["phospho", "value_type"]) == ("h", "log2_fc")


def test_data_coverage_is_a_table_and_a_figure(study):
    cov = study.data.table()
    assert set(cov["layer"]) == {"mrna", "protein", "phospho"} and (cov["measured"] <= cov["times"]).all()
    assert isinstance(study.data.plot(), Figure)


def test_data_coverage_figure_says_which_colour_is_measured(study):
    """Measured cells in the docs' teal, missing ones light grey, and a legend: a full sheet is not a black block."""
    from matplotlib.colors import to_hex
    fig = study.data.plot()
    for ax in fig.axes:
        cmap = ax.images[0].cmap
        assert to_hex(cmap(1.0)) == "#0f6f67" and to_hex(cmap(0.0)) == "#eeeeee"
    assert [t.get_text() for t in fig.legends[0].get_texts()] == ["measured", "missing"]
    for ax in fig.axes:                        # a row per sheet row: replicates are named, not repeated
        names = [t.get_text() for t in ax.get_yticklabels()]
        assert len(names) == len(set(names)), names


# ---- curves ----------------------------------------------------------------------------------------------------------
def test_curves_are_ptmcurve_smooth_of_the_converted_table(study):
    study.curves.fit(seed=3)
    (source, out), kw = calls("ptmcurve", "smooth")[0][2:]
    assert source == study.root / "sources" / "phospho.instrument.txt" and kw["seed"] == 3 and kw["design"].name == "phospho.design.tsv"
    ids = pd.read_csv(kw["id_map"])
    assert SITE_ID in set(ids["id"])                                  # ptmweave map --key site_id
    bundle = standins.Bundle(out)
    assert study.curves.table().equals(bundle.curves)
    mine = study.curves.table(site=SITE)
    assert set(mine["site_id"]) == {"P42229_Y694"}
    assert list(study.curves.velocity.table().columns) == ["site_id", "condition", "time", "velocity_mean", "velocity_sd"]
    stats = bundle.stats
    assert study.curves.changing(q=0.05).table().equals(
        stats[stats.q_mod_f <= 0.05].sort_values("q_mod_f").reset_index(drop=True))
    for fig in (study.curves.plot(SITE), study.curves.velocity.plot(SITE)):
        assert isinstance(fig, Figure)


def test_curves_say_when_there_is_nothing_to_draw(study):
    with pytest.raises(RuntimeError, match=r"call study.curves.fit\(\) first"):
        study.curves.table()


# ---- network ---------------------------------------------------------------------------------------------------------
def test_network_build_calls_ptmweave_build_on_the_data_ids(study):
    study.network.build(predicted=True, expand="upstream:1")
    (entities,), kw = calls("ptmweave", "build")[0][2:]
    assert kw == {"sources": ["omnipath", "kinase_library"], "expand": "upstream:1", "mapping": RAW / "mapping.csv"}
    ent = pd.read_csv(entities, dtype=str, keep_default_na=False)
    assert list(ent.columns) == ["uniprot", "gene", "residue", "position", "ptm"] and len(ent) == 7
    pw = tools.get("ptmweave")
    net = pw.read(study.root / "network")
    assert study.network.table().equals(net.edges)
    assert study.network.regulators(SITE).table().equals(net.regulators(SITE_ID))
    around = study.network.around(KINASE)
    assert around.table().equals(net.around(KINASE_ID).edges)
    assert around.network().manifest["filters"]["after_build"][-1] == {"around": KINASE_ID, "depth": 1}
    assert isinstance(around.plot(), Figure)
    assert study.network.summary(print_it=False) == net.summary(print_it=False)


def test_a_tool_release_without_the_method_says_which_is_needed(built, monkeypatch):
    import types
    standins.remove()
    tools.use("phoskintime", types.SimpleNamespace(__name__="phoskintime"))     # a release before 0.7.6
    with pytest.raises(tools.ToolMissing, match=r"has no Model; install phoskintime >= 0.7.6"):
        built.model.m
    tools.use("ptmweave", types.SimpleNamespace(Network=type("Network", (), {}), read=None))   # a release before 0.3.1
    with pytest.raises(tools.ToolMissing, match=r"ptmweave has no Network.regulators; install ptmweave >= 0.3.1"):
        built.network.regulators(SITE)


# ---- KinOpt, TFOpt ---------------------------------------------------------------------------------------------------
def test_kinases_are_kinopt_on_the_folder(built):
    built.kinases.fit(lambdas=0.1)
    assert calls("kinopt", "fit")[0][3] == {"lambdas": 0.1}
    k = standins.KinOpt(built.root)
    assert built.kinases.activity.table().equals(k.activity())
    assert built.kinases.contributions.table(site=SITE).equals(k.contributions(SITE_ID))
    assert built.kinases.contributions.table().equals(k.contributions())
    assert built.kinases.knockouts.table().equals(k.knockouts())
    assert built.kinases.fragile.table().equals(k.fragile())
    assert built.kinases.tables().keys() == k.tables().keys()
    for fig in (built.kinases.activity.plot(top=10), built.kinases.contributions.plot(SITE), built.kinases.knockouts.plot()):
        assert isinstance(fig, Figure)
    assert built.kinases.results_dir == built.root / "results_kinopt"
    with pytest.raises(NotForThis, match="fragile targets is a table"):
        built.kinases.fragile.plot()


def test_tfs_are_tfopt_on_the_folder(built):
    built.tfs.fit()
    t = standins.TFOpt(built.root)
    assert built.tfs.load.table().equals(t.load())
    assert built.tfs.contributions.table(target="CISH").equals(t.contributions("Q9NSE2"))
    assert built.tfs.knockouts.table().equals(t.knockouts())
    assert isinstance(built.tfs.load.plot(top=10), Figure) and isinstance(built.tfs.diagram.plot(), Figure)


# ---- the model -------------------------------------------------------------------------------------------------------
@pytest.fixture
def fitted(built):
    built.model.fit(likelihood="log_fc_gaussian")
    return built


def test_the_model_is_phoskintime_model_on_the_folder(fitted):
    assert calls("phoskintime", "fit")[0][3] == {"likelihood": "log_fc_gaussian", "posterior": None, "priors": None}
    m = standins.Model(fitted.root)
    assert fitted.model.run_dir == m.run_dir
    assert fitted.model.parameters.table().equals(m.parameters())
    assert fitted.model.trajectories.table().equals(m.trajectories())
    assert fitted.model.steady_state.table().equals(m.steady_state())
    assert fitted.model.sensitivity.table(site=SITE).equals(m.sensitivity("X_P42229_Y_694"))
    assert fitted.model.equations.text() == m.equations() and fitted.model.explain().text() == m.explain()
    fitted.model.plot(site=SITE), fitted.model.plot(site=KINASE), fitted.model.sensitivity.plot(SITE)
    assert [c[3] for c in calls("phoskintime", "plot_fit")] == [{"layer": None, "site": "Y_694"},
                                                                {"layer": None, "site": "P23458"}]
    assert calls("phoskintime", "plot_sensitivity")[0][2] == ("X_P42229_Y_694",)


def test_the_lab_gives_phoskintime_its_own_ids(fitted):
    lab = fitted.model.lab
    for view in (lab.knockout(KINASE), lab.inhibit(KINASE, 0.8), lab.knockdown("STAT5A", 0.5),
                 lab.dose_response(KINASE), lab.pulse(KINASE, off=30, tau=5), lab.cut(KINASE, SITE)):
        assert isinstance(view.plot(SITE), Figure) and view.table().equals(view.result.trajectories)
    got = {c[1]: c[3] for c in standins.CALLS if c[1].startswith("lab.")}
    assert got["lab.knockout"] == {"target": KINASE_ID} and got["lab.knockdown"] == {"target": "P42229", "fraction": 0.5}
    assert got["lab.pulse"] == {"target": KINASE_ID, "off": 30, "tau": 5}
    assert got["lab.cut"] == {"kinase": KINASE_ID, "site": "P42229_Y_694"}
    with pytest.raises(TypeError):
        lab.pulse(KINASE)                                                    # off and tau have no default
    assert lab.next_experiment().table().equals(standins.Model(fitted.root).lab.next_experiment())


def test_steps_are_skipped_when_nothing_changed_and_run_with_again(fitted, capsys):
    run = fitted.model.run_dir
    fitted.model.fit(likelihood="log_fc_gaussian")
    assert fitted.model.run_dir == run and "model: skipped" in capsys.readouterr().out
    fitted.model.fit(likelihood="log_fc_gaussian", again=True)
    assert fitted.model.run_dir != run
    run = fitted.model.run_dir
    fitted.model.fit(likelihood="log_fc_gaussian", posterior="laplace")          # other settings: runs
    assert fitted.model.run_dir != run
    run = fitted.model.run_dir
    (fitted.root / "priors_lognormal.toml").write_text("# changed\n")             # a file it reads changed: runs
    fitted.model.fit(likelihood="log_fc_gaussian", posterior="laplace")
    assert fitted.model.run_dir != run


def test_fit_takes_priors_by_name_and_runner_options_by_keyword(built):
    from pktmodels import pkt
    built.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml", fit_evaluations_per_parameter=500)
    got = calls("phoskintime", "fit")[-1][3]
    assert got["priors"] == Path(pkt.shipped_file("priors_likelihood.toml"))          # PhosKinTime's own file
    assert got["extra_args"] == ["--fit-evaluations-per-parameter", "500"]
    own = built.root / "priors_mine.toml"
    own.write_text(Path(pkt.shipped_file("priors_likelihood.toml")).read_text())
    built.model.fit(priors="priors_mine.toml")
    assert calls("phoskintime", "fit")[-1][3]["priors"] == own                         # the study's own file
    (built.root / "priors_likelihood.toml").write_text(own.read_text())
    with pytest.raises(ValueError, match="both the study's"):                         # GAPS P-23: never silently
        built.model.fit(priors="priors_likelihood.toml")
    with pytest.raises(FileNotFoundError, match="not a file PhosKinTime ships"):
        built.model.fit(priors="nowhere.toml")


def test_rivals_are_fitted_with_the_study_model_s_settings(built):
    built.model.fit(likelihood="log_fc_gaussian", priors="priors_likelihood.toml", fit_evaluations_per_parameter=500)
    study_fit = calls("phoskintime", "fit")[-1][3]
    rivals = built.rivals("sequential")
    rivals.fit()
    rival_fit = calls("phoskintime", "fit")[-1]
    assert Path(rival_fit[2][0]).name == "sequential" and rival_fit[3] == study_fit


def test_the_conditions_sheet_is_written_as_given(study, tmp_path):
    book = pd.read_excel(study.data.path, sheet_name=None, dtype=object)
    assert list(book["conditions"]["condition"]) == ["IL2"]
    assert book["conditions"].iloc[0]["description"].startswith("invented")
    bad = tmp_path / "bad.csv"
    bad.write_text("condition,colour\nIL2,red\n")
    with pytest.raises(ValueError, match=r"not \['colour'\]"):
        study.data.add("conditions", bad)


def test_rivals_change_only_the_reactions(fitted):
    import tomllib
    rivals = fitted.rivals("sequential", "saturation")
    presets = pkt.api().presets()
    own = tomllib.loads((fitted.root / "mechanism.toml").read_text())
    for family in ("sequential", "saturation"):
        folder = rivals.folder / family
        mech = tomllib.loads((folder / "mechanism.toml").read_text())
        preset = tomllib.loads(presets[family].read_text())
        assert mech["observables"] == own["observables"]
        assert {k: v for k, v in mech.items() if k != "observables"} == {k: v for k, v in preset.items() if k != "observables"}
        for same in ("config.toml", "data.xlsx", "ids.csv", "network/edges.parquet"):
            assert (folder / same).read_bytes() == (fitted.root / same).read_bytes()
    rivals.fit()
    models = [standins.Model(fitted.root), *(standins.Model(rivals.folder / f) for f in ("sequential", "saturation"))]
    assert rivals.table().equals(standins.compare(models))
    assert isinstance(rivals.plot(SITE), Figure)
    with pytest.raises(KeyError, match="api.presets"):
        fitted.rivals("no_such_family")


def test_gaps_are_the_ude_correction_of_the_run(fitted):
    fitted.gaps.fit(steps=10)
    assert calls("phoskintime_ude", "from_run")[0][2][0] == fitted.model.run_dir
    assert calls("phoskintime_ude", "fit")[0][3] == {"steps": 10}
    result = standins.UDE(None).fit("*", steps=10)
    assert fitted.gaps.table().equals(result.reactions) and isinstance(fitted.gaps.plot(top=10), Figure)
    fitted.gaps.result = None                                                    # a new session: from the saved files
    assert fitted.gaps.table().equals(result.reactions) and isinstance(fitted.gaps.plot(top=1), Figure)
    assert calls("phoskintime_ude", "from_run")[0][3] == {"project_dir": fitted.root}
    fitted.gaps.fit(steps=10, again=True)                                       # the export is there: from_petab
    assert len(calls("phoskintime_ude", "from_run")) == 1 and len(calls("phoskintime_ude", "from_petab")) == 1


def test_report_export_bundle(fitted, tmp_path):
    fitted.kinases.fit()
    fitted.kinases.activity.table(), fitted.kinases.activity.plot()
    html = fitted.report(tmp_path / "r.html").read_text()
    assert "kinase activity" in html and "data:image/png;base64" in html and "Stand-ins" in html
    assert "phoskintime-models" in html and "data.xlsx" in html
    from pktmodels.util import sha256_file
    assert sha256_file(fitted.root / "data.xlsx") in html
    out = fitted.export(tmp_path / "x")
    assert (out / "report.html").is_file() and list((out / "tables").glob("*.csv")) and list((out / "figures").glob("*.pdf"))
    assert (out / "model" / "STAND_IN.txt").is_file()
    assert fitted.bundle().is_file() and fitted.explore() == 0


def _png_size(path):
    import struct
    return struct.unpack(">II", Path(path).read_bytes()[16:24])


def test_a_relative_save_lands_in_the_study_s_run(fitted):
    p = fitted.model.equations.save("eq.md")
    assert p == fitted.run.folder / "eq.md" and p.is_file()


def test_figures_are_saved_at_1200_dpi(fitted, tmp_path):
    fitted.kinases.fit()
    p = fitted.kinases.activity.save(tmp_path / "a.png")
    fig = fitted.kinases.activity.plot()
    assert _png_size(p) == (round(fig.get_figwidth() * 1200), round(fig.get_figheight() * 1200))


def test_pdf_and_svg_save_and_dpi_can_be_given(fitted, tmp_path):
    fitted.kinases.fit()
    a = fitted.kinases.activity
    assert a.save(tmp_path / "a.pdf").stat().st_size > 0 and a.save(tmp_path / "a.svg").stat().st_size > 0
    fig = a.plot()
    assert _png_size(a.save(tmp_path / "s.png", dpi=72)) == (round(fig.get_figwidth() * 72),
                                                              round(fig.get_figheight() * 72))


def test_jpg_still_saves(fitted, tmp_path):
    fitted.kinases.fit()
    assert fitted.kinases.activity.save(tmp_path / "a.jpg").stat().st_size > 0


def test_report_export_and_bundle_default_into_the_run(fitted):
    fitted.kinases.fit()
    fitted.kinases.activity.plot()
    run = fitted.run.folder
    assert fitted.report("r.html") == run / "r.html"
    out = fitted.export("x")
    assert out == run / "x" and list((out / "figures").glob("*.pdf")) and not list((out / "figures").glob("*.png"))
    assert list((fitted.export("y", figures="png") / "figures").glob("*.png"))
    assert fitted.bundle().is_relative_to(run)


# ---- the example and the docs page ----------------------------------------------------------------------------------
def test_the_example_runs_top_to_bottom_as_written(tmp_path):
    env = {**os.environ, "MPLBACKEND": "Agg", "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"}
    done = subprocess.run([sys.executable, ROOT / "tools" / "run_my_study.py", tmp_path / "run"], env=env,
                          capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-3000:]
    assert "my_study: ran top to bottom" in done.stdout
    again = subprocess.run([sys.executable, ROOT / "tools" / "run_my_study.py", tmp_path / "run"], env=env,
                           capture_output=True, text=True, timeout=600)
    assert again.returncode == 0 and again.stdout.count("skipped") >= 8, again.stdout[-2000:]


def test_the_script_in_the_example_is_the_script_of_the_docs_page():
    page = (ROOT / "docs" / "python.md").read_text()
    script = (ROOT / "examples" / "my_study.py").read_text()
    body = script[script.index("from pktmodels import Study"):]
    assert body.strip() in page


def test_curves_of_a_plain_sheet_get_its_canonical_ids_and_its_declared_units(tmp_path):
    s = Study(tmp_path / "p", mapping=RAW / "mapping.csv", offline=True)
    sheet = tmp_path / "phospho.csv"
    pd.DataFrame([{"protein": "P42229", "gene": "STAT5A", "residue": "Y", "position": 694, "ptm": "phospho",
                   "condition": "IL2", "replicate": "1", "0": 0.0, "15": 1.0, "30": 1.5}]).to_csv(sheet, index=False)
    s.data.add("phospho", sheet, unit="min", values="log2_fc")
    s.curves.fit()
    (source, out), kw = calls("ptmcurve", "smooth")[0][2:]
    assert (kw["value_type"], kw["time_unit"]) == ("log2_fc", "min")         # the meta row, passed as it is
    long = pd.read_csv(source, dtype=str)
    assert list(long.columns) == ["site_id", "condition", "replicate", "time", "value"]
    assert set(long["site_id"]) == {SITE_ID} and sorted(long["value"].astype(float)) == [0.0, 1.0, 1.5]
