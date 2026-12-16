"""A stub .pkt.zip that records what a real bundle does about its identity: run folder name and the ms.csv it was fitted to.
Invented numbers; not a fit."""
import hashlib, json, zipfile
import pandas as pd

TIMES = [0.0, 15.0, 60.0, 120.0, 180.0]


def rows(*values, gene="STAT5A", psite="Y_694"):
    return pd.DataFrame([{"GeneID": gene, "Psite": psite, **{f"x{i + 1}": v for i, v in enumerate(values)}}])


SITES = rows(1.0, 5.0, 4.0, 3.0, 2.0)


def write(path, spec, site_rows=SITES, times=TIMES, *, run_id=None, drive_data=None, folder="/somewhere"):
    from pktmodels import build
    ms = build.input_table(spec, site_rows, times, drive_data)[0].to_csv(index=False).encode()
    name = f"{run_id or spec['run']['id']}.pkt"
    manifest = {"inputs": [{"name": "ms.csv", "sha256": hashlib.sha256(ms).hexdigest(), "copied": True, "path": "provenance/inputs/02_ms.csv"}]}
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(f"{name}/manifest.json", json.dumps(manifest))
        z.writestr(f"{name}/provenance/metadata.json", json.dumps({"output_directory": f"{folder}/runs/{run_id or spec['run']['id']}"}))
        z.writestr(f"{name}/provenance/inputs/02_ms.csv", ms)
    return path
