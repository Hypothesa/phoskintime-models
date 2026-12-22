"""`pkt-models fetch --api` against a fake local server that answers like ChronosPTM API 1.1: /health, /studies and
/visualize?key= (invented numbers)."""
import json, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import pandas as pd, pytest
from tests.studykit import mapper
from pktmodels import weave
from pktmodels import chronos, cli, pack
from pktmodels.util import ROOT

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"
KEY = "Synthetic2026_demo"
NAME = f"{KEY}: Invented series"


def study(i, p, **kw):
    """The study that ChronosPTM API 1.1 would return for pack `p`."""
    m = json.loads((p / "metadata.json").read_text())
    return {"id": i, "name": m["study_name"], "disease_doid": m["disease_doid"], "condition": m["condition"],
            "metadata": {k: m[k] for k in ("license", "doi", "source", "baseline_time", "units")}, **chronos.options_of(m), **kw}


def served_records(s, recs):
    """The records as /visualize serves them for study `s`: with its id and key."""
    return [{**r, "study_id": s["id"], "study_key": s["key"]} for r in recs]


@pytest.fixture(autouse=True)
def no_ptmweave(monkeypatch):
    monkeypatch.setattr(weave, "mapper", lambda *a: mapper)


@pytest.fixture
def served(tmp_path):
    p = pack.pack(CSV, tmp_path / "packs", KEY, "Fig. 1", "D-right", "Invented series", uniprot="P42229",
                  gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")
    studies = [study(3, p, name=f"{KEY}_second: Invented series", key=f"{KEY}_second"), study(7, p)]
    # exact False: a server that answers with near misses, which the kit must refuse itself
    server = {"exact": True, "health": {"status": "ok", "api_version": "1.1", "mode": "local"}}
    records, seen = {7: chronos.emulate_etl(p)}, []

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urllib.parse.urlparse(self.path); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}; seen.append((u.path, q))
            if u.path == "/health":
                reply = server["health"]
            elif u.path == "/api/v1/studies":
                key = q["key"]
                reply = [s for s in studies if s["name"] == key or s["name"].startswith(f"{key}:") or not server["exact"]]
            else:
                hit = [s for s in studies if s["key"] == q["key"]]
                reply = served_records(hit[0], records.get(hit[0]["id"], [])) if len(hit) == 1 else []
                if u.path == "/api/v1/records":          # API 1.2: other field names, every replicate
                    reply = [{**r, "protein": r["uniprot_id"], "gene": r["gene_name"], "residue": r["residue"][0],
                              "position": int(r["residue"][1:]), "ptm": "phospho", "time": r["time_value"], "value": r["log2fc"],
                              "condition": r["condition_id"], "replicate": "1", "entity_kind": "ptm_site"} for r in reply]
            body = json.dumps(reply).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)

        def log_message(self, *a): pass
    srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}"

    def refused(match):
        with pytest.raises(chronos.StudyMismatch, match=match):
            cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "x")])
        assert not (tmp_path / "x").exists()
    yield p, url, seen, studies, records, server, refused
    srv.shutdown(); srv.server_close()


def test_study_is_found_by_key_and_gives_the_emulated_rows_with_a_real_source(served, tmp_path):
    p, url, seen, *_ = served
    assert cli.main(["fetch", "--pack", str(p), "--api", url + "/", "--out", str(tmp_path / "api")]) == 0
    assert cli.main(["fetch", "--pack", str(p), "--emulate", "--out", str(tmp_path / "emu")]) == 0
    assert seen == [("/health", {}), ("/api/v1/studies", {"key": KEY}), ("/api/v1/visualize", {"key": KEY})]
    a, b = (pd.read_csv(tmp_path / d / "long.csv") for d in ("api", "emu"))
    pd.testing.assert_frame_equal(a, b, rtol=1e-12)
    ref, emu = (json.loads((tmp_path / d / "data_ref.json").read_text()) for d in ("api", "emu"))
    assert (ref["source"], ref["emulated"], ref["via"]) == ("chronosptm", False, "api")
    assert (ref["author_year"], ref["study_id"], ref["study_name"]) == (KEY, 7, NAME)
    assert (ref["api_version"], ref["api_mode"], ref["impute"], ref["time_unit"], ref["baseline_time"]) == ("1.1", "local", False, "hours", 0.0)
    assert (emu["api_version"], emu["impute"], ref["conditions"], ref["errors"]["n_values"]) == (None, False, [], 0)
    assert emu["study_id"] is None and emu["study_name"] is None
    assert "note" not in ref and ref["times"] == [0.0, 0.25, 1.0, 2.0, 3.0]


def test_unknown_key_is_refused_and_no_records_are_read(served):
    _, _, seen, studies, *_, refused = served
    del studies[1]
    refused(f"expected one study with key '{KEY}', ChronosPTM returned 0")
    assert [path for path, _ in seen] == ["/health", "/api/v1/studies"]


def test_two_studies_with_the_key_are_refused(served):
    p, *_, studies, _, _, refused = served
    studies.append(study(9, p))
    refused("returned 2")


def test_a_near_miss_key_in_the_reply_is_refused(served):
    """Even if the server's lookup were not exact: alone, or next to the right study."""
    *_, studies, _, server, refused = served
    server["exact"] = False
    refused(f"returned 2: .*{KEY}_second")
    del studies[1]
    refused(f"returned 1: .*{KEY}_second")


def test_a_name_that_is_only_the_key_is_accepted(served):
    p, url, _, studies, *_ = served
    studies[1]["name"] = KEY
    assert chronos.fetch_study(url, p)[1]["id"] == 7


def test_another_description_under_the_same_key_is_refused(served):
    *_, studies, _, _, refused = served
    studies[1]["name"] = f"{KEY}: Another series"
    refused("differs from the pack: name: ")


@pytest.mark.parametrize("short,long", [
    ("Synthetic2026_demo", "Synthetic2026_demo2"),
    ("Vujanac2026_F1Dr_Treg_IL2pulse", "Vujanac2026_F1Dr_Treg_IL2pulse_antiIL2")], ids=["shared prefix", "baseline vs anti-IL-2"])
@pytest.mark.parametrize("order", [1, -1])
def test_two_keys_that_share_a_prefix_each_get_their_own_study(served, tmp_path, short, long, order):
    """Real key names in the second case, invented numbers in both. The two studies differ in nothing but the key."""
    _, url, _, studies, records, *_ = served
    packs = {k: pack.pack(CSV, tmp_path / "two", k, "Fig. 1", "D-right", "Invented series", uniprot="P42229", gene="STAT5A",
                          ptm="pY694", doi="10.0000/synthetic") for k in (short, long)}
    both = [study(1, packs[short]), study(2, packs[long])]
    records.update({1: chronos.emulate_etl(packs[short]), 2: chronos.emulate_etl(packs[long])})
    studies[:] = both[::order]
    assert [chronos.fetch_study(url, packs[k])[1]["id"] for k in (short, long)] == [1, 2]
    studies[:] = both[1:]                                                                    # only the longer key is stored
    with pytest.raises(chronos.StudyMismatch, match="returned 0"):
        chronos.fetch_study(url, packs[short])


@pytest.mark.parametrize("field,other", [("condition", "another condition"), ("condition", None), ("disease_doid", "DOID:0")])
def test_different_provenance_is_refused(served, field, other):
    *_, studies, _, _, refused = served
    studies[1][field] = other
    refused(f"differs from the pack: {field}: ChronosPTM has {other!r}")


@pytest.mark.parametrize("field,other", [("license", "CC-BY-4.0"), ("doi", "10.0000/other"), ("baseline_time", 0.25), ("units", "%"),
                                         ("source", {"figure": "Fig. 9"}), ("license", None), ("baseline_time", None)])
def test_different_or_empty_metadata_is_refused(served, field, other):
    *_, studies, _, _, refused = served
    studies[1]["metadata"][field] = other
    refused(f"differs from the pack: {field}: ChronosPTM has ")


def test_another_curated_csv_is_refused(served):
    *_, studies, _, _, refused = served
    studies[1]["metadata"]["source"] = {**studies[1]["metadata"]["source"], "csv_sha256": "0" * 64}
    refused("differs from the pack: source: ")


@pytest.mark.parametrize("reply", [None, {}, dict.fromkeys(("license", "doi", "source", "baseline_time", "units")), "no metadata field"],
                         ids=["null", "empty", "null fields, as ChronosPTM answers", "absent"])
def test_missing_metadata_is_refused(served, reply):
    _, _, seen, studies, _, _, refused = served
    studies[1]["metadata"] = reply
    if reply == "no metadata field":
        del studies[1]["metadata"]
    refused("license: ChronosPTM has None.*doi: .*source: .*baseline_time: .*units: ChronosPTM has None")
    assert [path for path, _ in seen] == ["/health", "/api/v1/studies"]


@pytest.mark.parametrize("field", ["license", "doi", "source", "baseline_time", "units"])
def test_one_missing_metadata_field_is_refused_even_if_the_pack_lacks_it_too(served, field):
    p, *_, studies, _, _, refused = served
    del studies[1]["metadata"][field]
    refused(f"{field}: ChronosPTM has None")
    meta = json.loads((p / "metadata.json").read_text()); del meta[field]
    (p / "metadata.json").write_text(json.dumps(meta))
    refused(f"{field}: ChronosPTM has None, the pack None")


@pytest.mark.parametrize("change", [{"residue": "S1"}, {"gene_name": "OTHER"}, {"uniprot_id": "X00000"},
                                    {"modification_type": "Other"}, {"time_value": 99.0}])
def test_records_of_something_else_are_refused(served, change):
    *_, records, _, refused = served
    records[7][0].update(change)
    refused("not those of the pack")


def test_missing_or_extra_records_are_refused(served):
    *_, records, _, refused = served
    extra = records[7] + records[7][:1]
    records[7] = extra; refused("5 records for 4 expected")
    records[7] = extra[:3]; refused("3 records for 4 expected")
    records[7] = []; refused("0 records for 4 expected")


def test_pack_whose_name_does_not_carry_its_key_is_refused(served):
    p, _, seen, *_, refused = served
    meta = json.loads((p / "metadata.json").read_text()); meta["study_name"] = "Invented series"
    (p / "metadata.json").write_text(json.dumps(meta))
    refused("does not start with its study key")
    assert seen == []


def test_fetch_without_a_source_and_the_old_numeric_id_are_usage_errors(served, tmp_path):
    p, url, seen, *_ = served
    for extra in ([], ["--api", url, "--study-id", "7"]):
        with pytest.raises(SystemExit):
            cli.main(["fetch", "--pack", str(p), "--out", str(tmp_path / "x"), *extra])
    assert seen == [] and not (tmp_path / "x").exists()
