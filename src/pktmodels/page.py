"""The live results page of a run: `<run>/page/`, one entry per shown table or figure, with save buttons.

Files: `index.html` (static; it polls `results.json` every second), `results.json` (one entry per result: n, kind,
name, caption, files, pickled), per figure `NN.png` (300 dpi) and `NN.fig.pickle` (to save it later), per table
`NN.csv` (all rows) and `NN.html` (the first 50, as the report shows them). The buttons save to `<run>/saved/`:
figures as PDF, PNG or SVG at 1200 dpi, tables as CSV or XLSX.

`Server` serves the folder on 127.0.0.1 only, under a random token (`http://127.0.0.1:<port>/<token>/`), and answers
only requests for its own host, so neither another user of the machine nor a web page can read it. While the script runs it is a daemon thread of the script; after it
ends, `pkt-models page [RUN]` serves the same folder again, and saves figures from their pickles. Only serve run
folders you made: a pickle is code.
"""
from __future__ import annotations

import json
import mimetypes
import os
import pickle
import secrets
import shutil
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FIGURE_FORMATS = ("pdf", "png", "svg")
TABLE_FORMATS = ("csv", "xlsx")

INDEX = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>results</title><style>
body{font:14px/1.45 system-ui,sans-serif;max-width:1100px;margin:1.5em auto;padding:0 1em;color:#222}
h2{font-size:1.1em;margin:1.6em 0 .2em;border-bottom:1px solid #ddd}.cap{color:#666;font:12px monospace}
img{max-width:100%}table{border-collapse:collapse;font-size:12px;margin:.5em 0}
td,th{border:1px solid #ddd;padding:2px 6px;text-align:right}th{background:#f4f4f4}.note{color:#666;font-size:12px}
button{margin:.3em .3em 0 0}.said{color:#666;font-size:12px}#state{color:#a33;font-size:12px}
</style></head><body><h1>results</h1><p id="state"></p><div id="list"></div><script>
const seen = new Set(), list = document.getElementById("list"), state = document.getElementById("state");
async function save(n, fmt, said) {
  try {
    const r = await fetch(`save?n=${n}&fmt=${fmt}`, {method: "POST"}), got = await r.json();
    said.textContent = got.path ? `saved: ${got.path}` : `not saved: ${got.error}`;
  } catch (e) { said.textContent = "the script has ended; `pkt-models page` to save"; }
}
async function poll() {
  try {
    const r = await fetch("results.json", {cache: "no-store"}), entries = await r.json();
    state.textContent = "";
    for (const e of entries) {
      if (seen.has(e.n)) continue;
      seen.add(e.n);
      const div = document.createElement("div"), nn = String(e.n).padStart(2, "0");
      div.innerHTML = `<h2></h2><div class="cap"></div><div class="body"></div><div class="buttons"></div><div class="said"></div>`;
      div.querySelector("h2").textContent = e.name;
      div.querySelector(".cap").textContent = e.caption || "";
      const body = div.querySelector(".body"), said = div.querySelector(".said");
      if (e.kind === "figure") body.innerHTML = `<img src="${nn}.png" alt="">`;
      else body.innerHTML = await (await fetch(`${nn}.html`)).text();
      for (const fmt of (e.kind === "figure" ? ["pdf", "png", "svg"] : ["csv", "xlsx"])) {
        const b = document.createElement("button");
        b.textContent = fmt.toUpperCase();
        b.onclick = () => save(e.n, fmt, said);
        div.querySelector(".buttons").appendChild(b);
      }
      list.appendChild(div);
    }
  } catch (e) { state.textContent = "the script has ended; `pkt-models page` to save"; }
}
poll(); setInterval(poll, 1000);
</script></body></html>
"""


class Page:
    """The page folder of one run; reopened later (no live figures) it saves from the pickles."""

    def __init__(self, folder):
        self.folder = Path(folder)
        self.live: dict[int, object] = {}
        manifest = self.folder / "results.json"
        self.entries: list[dict] = json.loads(manifest.read_text()) if manifest.is_file() else []

    def _start(self) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        if not (self.folder / "index.html").is_file():
            (self.folder / "index.html").write_text(INDEX, encoding="utf-8")

    def _add(self, entry: dict) -> None:
        self.entries.append(entry)
        tmp = self.folder / f".results-{os.getpid()}.json"
        tmp.write_text(json.dumps(self.entries, indent=1), encoding="utf-8")
        os.replace(tmp, self.folder / "results.json")

    def add_figure(self, n: int, name: str, caption: str, fig) -> None:
        from pktmodels.view import SHOW_DPI
        self._start()
        nn = f"{n:02d}"
        fig.savefig(self.folder / f"{nn}.png", dpi=SHOW_DPI)
        try:
            data = pickle.dumps(fig)
            (self.folder / f"{nn}.fig.pickle").write_bytes(data)
            pickled = True
        except Exception:                                  # an artist that cannot be pickled: saved only while live
            pickled = False
        self.live[n] = fig
        self._add({"n": n, "kind": "figure", "name": name, "caption": caption, "pickled": pickled,
                   "files": [f"{nn}.png", *([f"{nn}.fig.pickle"] if pickled else [])]})

    def add_table(self, n: int, name: str, caption: str, df) -> None:
        from pktmodels import report
        self._start()
        nn = f"{n:02d}"
        df.to_csv(self.folder / f"{nn}.csv", index=False)
        df.to_pickle(self.folder / f"{nn}.df.pickle")         # the values as they are, for .xlsx later
        self.live[n] = df
        (self.folder / f"{nn}.html").write_text(report._table(df), encoding="utf-8")
        self._add({"n": n, "kind": "table", "name": name, "caption": caption, "pickled": False,
                   "files": [f"{nn}.csv", f"{nn}.html", f"{nn}.df.pickle"]})

    def save(self, n: int, fmt: str) -> Path:
        """Entry `n` saved to `<run>/saved/NN_<name>.<fmt>`: a figure at 1200 dpi, a table in full."""
        import pandas as pd
        from pktmodels.runs import stem
        from pktmodels.view import SAVE_DPI
        entry = next((e for e in self.entries if e["n"] == n), None)
        if entry is None:
            raise ValueError(f"no result {n} on this page")
        formats = FIGURE_FORMATS if entry["kind"] == "figure" else TABLE_FORMATS
        if fmt not in formats:
            raise ValueError(f"{fmt!r}: a {entry['kind']} saves as {', '.join(formats)}")
        nn = f"{n:02d}"
        saved = os.path.realpath(self.folder.parent / "saved")
        target = os.path.realpath(os.path.join(saved, f"{nn}_{stem(entry['name'])}.{fmt}"))
        if not target.startswith(saved + os.sep):           # the request names n and fmt: never write elsewhere
            raise ValueError(f"result {n} would be saved outside {saved}")
        out = Path(target)
        out.parent.mkdir(parents=True, exist_ok=True)
        if entry["kind"] == "figure":
            fig = self.live.get(n)
            if fig is None:
                if not entry["pickled"]:
                    raise LookupError("save needs the script running (this figure could not be kept)")
                fig = pickle.loads((self.folder / f"{nn}.fig.pickle").read_bytes())
            fig.savefig(out, dpi=SAVE_DPI)
        elif fmt == "csv":
            shutil.copyfile(self.folder / f"{nn}.csv", out)           # byte for byte: what was shown
        else:
            df = self.live.get(n)
            if df is None:
                df = pd.read_pickle(self.folder / f"{nn}.df.pickle")
            df.to_excel(out, index=False)
        return out


class Server:
    """The page on http://127.0.0.1:<port>/ (0: a free port): `start()` in a daemon thread, or `serve_forever()`."""

    def __init__(self, page: Page, port: int = 0):
        self.page, self.port = page, port
        self.token = secrets.token_urlsafe(16)
        self._httpd: ThreadingHTTPServer | None = None

    def _bind(self) -> str:
        page, prefix = self.page, f"/{self.token}/"
        hosts: set[str] = set()

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, code, body: bytes, ctype: str):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _ours(self):
                """The path under the token, or None (then answered); only this server's own host."""
                if self.headers.get("Host", "") not in hosts:
                    self._send(403, b"forbidden", "text/plain")
                    return None
                path = urllib.parse.urlparse(self.path).path
                if not path.startswith(prefix):
                    self._send(404, b"not found", "text/plain")
                    return None
                return path[len(prefix):]

            def do_GET(self):
                rel = self._ours()
                if rel is None:
                    return
                try:
                    rel = urllib.parse.unquote(rel).lstrip("/") or "index.html"
                    root = page.folder.resolve()
                    file = (root / rel).resolve()
                    ok = file.is_relative_to(root) and file.is_file()
                except (ValueError, OSError):
                    ok = False
                if not ok:
                    return self._send(404, b"not found", "text/plain")
                ctype = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
                self._send(200, file.read_bytes(), ctype)

            def do_POST(self):
                rel = self._ours()
                if rel is None:
                    return
                if rel != "save":
                    return self._send(404, b"not found", "text/plain")
                query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                try:
                    out = page.save(int(query.get("n", [""])[0]), query.get("fmt", [""])[0])
                    self._send(200, json.dumps({"path": str(out)}).encode(), "application/json")
                except (ValueError, LookupError) as e:
                    self._send(400, json.dumps({"error": str(e)}).encode(), "application/json")
                except Exception as e:                       # a figure that cannot be loaded or drawn
                    self._send(500, json.dumps({"error": f"{type(e).__name__}: {e}"}).encode(), "application/json")

        class Quiet(ThreadingHTTPServer):
            daemon_threads = True

            def handle_error(self, request, client_address):
                pass                                          # a dropped connection: nothing into the console

        self._httpd = Quiet(("127.0.0.1", self.port), Handler)
        port = self._httpd.server_address[1]
        hosts.update({f"127.0.0.1:{port}", f"localhost:{port}"})
        return f"http://127.0.0.1:{port}{prefix}"

    def start(self) -> str:
        url = self._bind()
        threading.Thread(target=self._httpd.serve_forever, daemon=True, name="pktmodels-page").start()
        return url

    def serve_forever(self) -> None:
        url = self._bind()
        print(f"results page: {url}  ({self.page.folder}; Ctrl+C stops)", flush=True)
        try:
            self._httpd.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            self._httpd.server_close()

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None


def run_folder(run=None) -> Path:
    """A run folder given on the command line; default `<cwd>/.run/pktmodels/latest` (or `latest.txt`)."""
    from pktmodels.runs import SUBDIR
    folder = Path(run) if run else Path.cwd() / SUBDIR / "latest"
    if not folder.exists() and folder.name == "latest" and (folder.parent / "latest.txt").is_file():
        folder = folder.parent / (folder.parent / "latest.txt").read_text().strip()
    if not (folder / "page").is_dir():
        raise FileNotFoundError(f"{folder}: no results page (a run of a Study with show= including 'page')")
    return folder
