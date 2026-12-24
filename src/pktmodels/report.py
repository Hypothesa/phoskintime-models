"""`Study.report(file)`: one self-contained HTML file with the session's tables and figures, the sha256 of the study's
files and the versions of the tools. Nothing is computed here: the tables and figures are those the session showed."""
from __future__ import annotations

import base64
import html
import io
import platform
from datetime import datetime, timezone
from pathlib import Path

from pktmodels import steps as S, tools
from pktmodels.view import SHOW_DPI

#: rows of a table written into the report (the whole table is in `Study.export`'s tables/)
MAX_ROWS = 50
STYLE = """body{font:14px/1.45 system-ui,sans-serif;max-width:1100px;margin:2em auto;padding:0 1em;color:#222}
h1{font-size:1.6em}h2{font-size:1.15em;margin-top:2em;border-bottom:1px solid #ddd}
table{border-collapse:collapse;font-size:12px;margin:.5em 0}td,th{border:1px solid #ddd;padding:2px 6px;text-align:right}
th{background:#f4f4f4}img{max-width:100%}.note{color:#666;font-size:12px}code{font-size:12px}"""


def _figure(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=SHOW_DPI)
    return f'<img alt="" src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">'


def _table(df) -> str:
    more = f'<p class="note">first {MAX_ROWS} of {len(df)} rows</p>' if len(df) > MAX_ROWS else ""
    return df.head(MAX_ROWS).to_html(index=False, border=0, float_format=lambda v: f"{v:.4g}") + more


def write(study, file) -> Path:
    """Write the report of `study`'s session to `file` (HTML); returns its Path."""
    file = Path(file)
    parts = [f"<h1>{html.escape(study.title)}</h1>",
             f'<p class="note">{html.escape(str(study.root))}; written {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC '
             "by pktmodels.Study</p>"]
    standins = [n for n in tools.TOOLS if n in tools._OVERRIDES]
    if standins:
        parts.append(f"<p><b>Stand-ins</b> were used for {', '.join(standins)}: the results below are not fits of "
                     "the tools themselves.</p>")
    if not study.shown:
        parts.append("<p>No table or figure was shown in this session.</p>")
    seen = set()
    for kind, name, obj in study.shown:
        key = (kind, name, id(obj))
        if key in seen:
            continue
        seen.add(key)
        parts.append(f"<h2>{html.escape(name)}</h2>")
        parts.append(_table(obj) if kind == "table" else _figure(obj))
    versions = [("phoskintime-models", _own()), *((n, tools.version(n)) for n in tools.TOOLS),
                ("python", platform.python_version())]
    parts.append("<h2>Tools</h2><table><tr><th>tool</th><th>version</th></tr>"
                 + "".join(f"<tr><td>{n}</td><td>{html.escape(v)}</td></tr>" for n, v in versions) + "</table>")
    files = S.files_sha256([study.root])
    parts.append("<h2>Files of the study folder (sha256)</h2><table><tr><th>file</th><th>sha256</th></tr>"
                 + "".join(f"<tr><td>{html.escape(Path(p).relative_to(study.root).as_posix())}</td>"
                           f"<td><code>{h}</code></td></tr>" for p, h in files.items()) + "</table>")
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(study.title)}</title>"
                    f"<style>{STYLE}</style></head><body>{''.join(parts)}</body></html>", encoding="utf-8")
    print(f"report: {file}", flush=True)
    return file


def _own() -> str:
    from pktmodels import __version__
    return __version__
