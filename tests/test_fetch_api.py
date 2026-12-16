"""`pkt-models fetch --api` against a fake local server that answers like ChronosPTM's /search and /visualize (invented numbers)."""
import json, re, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import pandas as pd, pytest
from pktmodels import chronos, cli, pack
from pktmodels.util import ROOT

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"
KEY = "Synthetic2026_demo"
NAME = f"{KEY}: Invented series"


def study(i, name, **kw):
    return {"id": i, "name": name, "disease_doid": "Unknown", "condition": "Invented series", **kw}


@pytest.fixture
def served(tmp_path):
    p = pack.pack(CSV, tmp_path / "packs", KEY, "Fig. 1", "D-right", "Invented series", uniprot="P42229",
                  gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")
    # A longer key and one that only matches because "_" is a wildcard in the real search: both come before the right study
    studies = [study(3, f"{KEY}_second: Invented series"), study(4, "Synthetic2026xdemo: Invented series"), study(7, NAME)]
    records, seen = {7: chronos.emulate_etl(p)}, []

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urllib.parse.urlparse(self.path); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}; seen.append((u.path, q))
            if u.path == "/api/v1/search" and q.get("category") == "study":        # SQL: name ILIKE %q%
                like = re.escape(q["q"]).replace("_", ".")
                reply = [s for s in studies if re.search(like, s["name"], re.I)]
            else:
                reply = records.get(int(q["study_id"]), [])
            body = json.dumps(reply).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)

        def log_message(self, *a): pass
    srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}"

    def refused(match):
        with pytest.raises(chronos.StudyMismatch, match=match):
            cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "x")])
        assert not (tmp_path / "x").exists()
    yield p, url, seen, studies, records, refused
    srv.shutdown(); srv.server_close()


def test_study_is_found_by_key_and_gives_the_emulated_rows_with_a_real_source(served, tmp_path):
    p, url, seen, *_ = served
    assert cli.main(["fetch", "--pack", str(p), "--api", url + "/", "--out", str(tmp_path / "api")]) == 0
    assert cli.main(["fetch", "--pack", str(p), "--emulate", "--out", str(tmp_path / "emu")]) == 0
    assert seen == [("/api/v1/search", {"category": "study", "q": KEY}), ("/api/v1/visualize", {"study_id": "7"})]
    a, b = (pd.read_csv(tmp_path / d / "site_rows.csv") for d in ("api", "emu"))
    pd.testing.assert_frame_equal(a, b, rtol=1e-12)
    ref, emu = (json.loads((tmp_path / d / "data_ref.json").read_text()) for d in ("api", "emu"))
    assert (ref["source"], ref["emulated"], ref["via"]) == ("chronosptm", False, "api")
    assert (ref["author_year"], ref["study_id"], ref["study_name"]) == (KEY, 7, NAME)
    assert emu["study_id"] is None and emu["study_name"] is None
    assert "emulation_note" not in ref and ref["times_min"] == [0.0, 15.0, 60.0, 120.0, 180.0]


def test_only_similar_keys_are_refused_and_no_records_are_read(served):
    _, _, seen, studies, _, refused = served
    del studies[2]
    refused(f"0 studies with study key '{KEY}'.*{KEY}_second")
    assert [path for path, _ in seen] == ["/api/v1/search"]


def test_two_studies_of_the_same_name_are_refused(served):
    *_, studies, _, refused = served
    studies.append(study(9, NAME))
    refused("2 studies with study key")


def test_a_name_that_is_only_the_key_is_accepted(served):
    p, url, _, studies, *_ = served
    studies[2]["name"] = KEY
    assert chronos.fetch_study(url, p)[1]["id"] == 7


def test_another_description_under_the_same_key_is_refused(served):
    *_, studies, _, refused = served
    studies[2]["name"] = f"{KEY}: Another series"
    refused("differs from the pack: name: ")


@pytest.mark.parametrize("short,long", [
    ("Synthetic2026_demo", "Synthetic2026_demo2"),
    ("Vujanac2026_F1Dr_Treg_IL2pulse", "Vujanac2026_F1Dr_Treg_IL2pulse_antiIL2")], ids=["shared prefix", "baseline vs anti-IL-2"])
@pytest.mark.parametrize("order", [1, -1])
def test_two_keys_that_share_a_prefix_each_get_their_own_study(served, tmp_path, short, long, order):
    """Real key names in the second case, invented numbers in both. The two studies differ in nothing but the key."""
    _, url, _, studies, records, _ = served
    packs = {k: pack.pack(CSV, tmp_path / "two", k, "Fig. 1", "D-right", "Invented series", uniprot="P42229", gene="STAT5A",
                          ptm="pY694", doi="10.0000/synthetic") for k in (short, long)}
    both = [study(1, f"{short}: Invented series"), study(2, f"{long}: Invented series")]
    records.update({1: chronos.emulate_etl(packs[short]), 2: chronos.emulate_etl(packs[long])})
    studies[:] = both[::order]
    assert len(chronos._get(url, "search", {"category": "study", "q": short}, 5)) == 2      # the search alone is ambiguous
    assert [chronos.fetch_study(url, packs[k])[1]["id"] for k in (short, long)] == [1, 2]
    studies[:] = both[1:]                                                                    # only the longer key is stored
    with pytest.raises(chronos.StudyMismatch, match="0 studies with study key"):
        chronos.fetch_study(url, packs[short])


@pytest.mark.parametrize("field,other", [("condition", "another condition"), ("condition", None), ("disease_doid", "DOID:0")])
def test_different_provenance_is_refused(served, field, other):
    *_, studies, _, refused = served
    studies[2][field] = other
    refused(f"differs from the pack: {field}: ChronosPTM has {other!r}")


@pytest.mark.parametrize("change", [{"residue": "S1"}, {"gene_name": "OTHER"}, {"uniprot_id": "X00000"},
                                    {"modification_type": "Other"}, {"time_value": 99.0}])
def test_records_of_something_else_are_refused(served, change):
    *_, records, refused = served
    records[7][0].update(change)
    refused("not those of the pack")


def test_missing_or_extra_records_are_refused(served):
    *_, records, refused = served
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
