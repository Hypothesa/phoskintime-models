"""`pkt-models fetch --api` against a fake local server that answers like ChronosPTM's /api/v1/visualize (invented numbers)."""
import json, threading, urllib.error, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import pandas as pd, pytest
from pktmodels import chronos, cli, pack
from pktmodels.util import ROOT

CSV = ROOT / "tests" / "fixtures" / "synthetic_series.csv"


@pytest.fixture
def served(tmp_path):
    p = pack.pack(CSV, tmp_path / "packs", "Synthetic2026_demo", "Fig. 1", "D-right", "Invented series", uniprot="P42229",
                  gene="STAT5A", ptm="pY694", doi="10.0000/synthetic")
    records, seen = {7: chronos.emulate_etl(p), 8: []}, []

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query); seen.append((u.path, q))
            ok = u.path == "/api/v1/visualize" and q.get("study_id", [""])[0].isdigit()
            body = json.dumps(records.get(int(q["study_id"][0]), []) if ok else {"detail": "invalid"}).encode()
            self.send_response(200 if ok else 422); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)

        def log_message(self, *a): pass
    srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield p, f"http://127.0.0.1:{srv.server_port}", seen
    srv.shutdown(); srv.server_close()


def test_api_fetch_gives_the_same_rows_as_the_emulation_but_a_real_source(served, tmp_path):
    p, url, seen = served
    assert cli.main(["fetch", "--pack", str(p), "--api", url + "/", "--study-id", "7", "--out", str(tmp_path / "api")]) == 0
    assert cli.main(["fetch", "--pack", str(p), "--emulate", "--out", str(tmp_path / "emu")]) == 0
    assert seen == [("/api/v1/visualize", {"study_id": ["7"]})]
    a, b = (pd.read_csv(tmp_path / d / "site_rows.csv") for d in ("api", "emu"))
    pd.testing.assert_frame_equal(a, b, rtol=1e-12)
    ref = json.loads((tmp_path / "api" / "data_ref.json").read_text())
    assert (ref["source"], ref["emulated"], ref["via"], ref["study_id"]) == ("chronosptm", False, "api", 7)
    assert "emulation_note" not in ref and ref["times_min"] == [0.0, 15.0, 60.0, 120.0, 180.0]


def test_unknown_study_and_missing_id_fail_and_write_nothing(served, tmp_path):
    p, url, _ = served
    with pytest.raises(ValueError, match="no records"):
        cli.main(["fetch", "--pack", str(p), "--api", url, "--study-id", "8", "--out", str(tmp_path / "x")])
    with pytest.raises(urllib.error.HTTPError, match="422"):
        cli.main(["fetch", "--pack", str(p), "--api", url, "--out", str(tmp_path / "x")])
    assert not (tmp_path / "x").exists()
