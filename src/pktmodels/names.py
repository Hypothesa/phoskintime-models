"""Names of a study's entities, resolved in one place: "STAT5A Y694", "JAK1" and canonical ids all work.

The canonical id is ptmweave's (`P42229` for a protein, `P42229-Y-694-phospho` for a site). The names come from the
study's `ids.csv` (what `ptmweave map` wrote for the data's entities, through `phoskintime study map`), and, for the
proteins that are in the network but not in the data (a kinase, a TF), from the network's node table (`nodes.parquet`), which
ptmweave writes with the same ids and gene names. Nothing is guessed: a name that matches nothing, or more than one
entity, raises `KeyError` with the closest matches.

Each tool is then given its own id: `to_engine` gives PhosKinTime's (`P42229`, `Y_694`; `phoskintime.study.ids`).
"""
from __future__ import annotations

import difflib
import re
from pathlib import Path

import pandas as pd

COLUMNS = ["id", "kind", "accession", "gene", "residue", "position", "ptm", "source"]
#: "STAT5A Y694", "STAT5A_Y694", "STAT5A-pY694", "P42229 Y694 phospho"
_SITE = re.compile(r"^(?P<who>[^\s_]+?)[\s_-]+p?(?P<residue>[A-Z])(?P<position>[1-9][0-9]*)(?:[\s_-]+(?P<ptm>[a-z]+))?$")


def _str(v) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NA:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip()


def network_nodes(root: Path) -> Path | None:
    """The network's node table: ptmweave writes nodes.parquet (nodes.csv with `write(csv=True)`)."""
    return next((p for p in (root / "network" / "nodes.parquet", root / "network" / "nodes.csv") if p.is_file()), None)


def read_table(study_dir) -> pd.DataFrame:
    """One row per known entity: the study's ids.csv (status ok), then the network's nodes not already listed."""
    root = Path(study_dir)
    rows = []
    ids = root / "ids.csv"
    if ids.is_file():
        t = pd.read_csv(ids, dtype=str, keep_default_na=False)
        for r in t.to_dict("records"):
            if r.get("status", "ok") != "ok" or not r.get("id"):
                continue
            rows.append({"id": r["id"], "kind": "site" if _str(r.get("residue")) else "protein",
                         "accession": _str(r.get("accession")) or r["id"].split("-")[0], "gene": _str(r.get("gene")),
                         "residue": _str(r.get("residue")), "position": _str(r.get("position")),
                         "ptm": _str(r.get("ptm")), "source": "ids.csv"})
    nodes = network_nodes(root)
    if nodes is not None:
        t = (pd.read_parquet(nodes) if nodes.suffix == ".parquet" else pd.read_csv(nodes, dtype=str)).astype(object)
        for r in t.where(t.notna(), "").to_dict("records"):
            rows.append({"id": r["id"], "kind": r.get("kind", ""), "accession": _str(r.get("uniprot")),
                         "gene": _str(r.get("gene")), "residue": _str(r.get("residue")),
                         "position": _str(r.get("position")), "ptm": _str(r.get("ptm")),
                         "source": f"network/{nodes.name}"})
    df = pd.DataFrame(rows, columns=COLUMNS)
    return df.drop_duplicates("id", keep="first").reset_index(drop=True)


class Names:
    """The names of one study folder. The table is read again when ids.csv or the network changes."""

    def __init__(self, study_dir):
        self.root = Path(study_dir)
        self._stamp, self._df = None, None

    def _files_stamp(self):
        return tuple((p.stat().st_mtime_ns, p.stat().st_size) if p is not None and p.is_file() else None
                     for p in (self.root / "ids.csv", network_nodes(self.root)))

    @property
    def table(self) -> pd.DataFrame:
        stamp = self._files_stamp()
        if self._df is None or stamp != self._stamp:
            self._df, self._stamp = read_table(self.root), stamp
        return self._df

    def resolve(self, name, kind: str | None = None) -> str:
        """The canonical id of `name` (a canonical id, "GENE RESIDUEPOSITION", a gene or an accession).

        Args:
            kind: "site" or "protein" to accept only that kind.

        Raises:
            KeyError: no entity, or several, by that name; the message lists the closest names.
        """
        text = _str(name)
        df = self.table
        if kind is not None:
            df = df[df["kind"] == kind]
        hit = df[df["id"] == text]
        if len(hit) == 1:
            return text
        m = _SITE.match(text)
        if m:
            who, residue, position = m["who"], m["residue"], m["position"]
            hit = df[((df["gene"].str.upper() == who.upper()) | (df["accession"] == who)) & (df["residue"] == residue)
                     & (df["position"] == position)]
            if m["ptm"]:
                hit = hit[hit["ptm"] == m["ptm"]]
        else:
            hit = df[(df["kind"] == "protein") & ((df["gene"].str.upper() == text.upper()) | (df["accession"] == text))]
        if len(hit) == 1:
            return hit["id"].iloc[0]
        if len(hit) > 1:
            raise KeyError(f"{text!r} names {len(hit)} entities: {', '.join(hit['id'])}; give the canonical id")
        raise KeyError(self._unknown(text, df))

    def _unknown(self, text: str, df: pd.DataFrame) -> str:
        labels = {**{i: i for i in df["id"]}, **{self.label(i): i for i in df["id"]}}
        close = difflib.get_close_matches(text, list(labels), n=5, cutoff=0.4)
        nodes = network_nodes(self.root)
        where = "ids.csv" + (f" and network/{nodes.name}" if nodes is not None else "")
        if df.empty:
            return f"{text!r}: the study has no names yet (no {where}); add data and map its ids first"
        return f"{text!r} is not an entity of this study ({where})" + \
            (f"; closest: {', '.join(f'{c} ({labels[c]})' if c != labels[c] else c for c in close)}" if close else "")

    def label(self, entity_id: str) -> str:
        """The readable name of a canonical id: "STAT5A Y694", "JAK1" (the id itself without a gene)."""
        row = self.table[self.table["id"] == entity_id]
        if row.empty:
            return entity_id
        r = row.iloc[0]
        who = r["gene"] or r["accession"] or entity_id
        return f"{who} {r['residue']}{r['position']}" if r["residue"] else who

    def to_engine(self, entity_id: str) -> tuple[str, str]:
        """PhosKinTime's ids of a canonical id: (protein, psite), psite "" for a protein (`study.ids.to_engine`)."""
        from pktmodels import pkt
        return pkt.study_ids().to_engine(entity_id)
