"""Pinned reading of the two IVTFF editions. No dependence on code from PR 7."""
from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
OUT = HERE / "resultats"
DATA = HERE.parents[1] / "voynich_20261028/data"
FILES = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5")
}
if not __debug__:
    raise RuntimeError("Run without -O")


def write(name, rows):
    rows = list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def getfile(ed):
    name, pin = FILES[ed]
    buf = (DATA / name).read_bytes()
    assert sha256(buf).hexdigest() == pin
    return buf


@dataclass(slots=True)
class Line:
    loc: str
    row: int
    page: str
    hand: str
    sheet: str
    section: str
    lang: str
    code: str
    raw: str
    par: int = 0
    same: bool = False
    first: str = ""
    last: str = ""

    @property
    def starts(self):
        return "<%>" in self.raw

    @property
    def ends(self):
        return "<$>" in self.raw

    @property
    def why(self):
        if self.code[1:] != "P0":
            return "not_P0"
        if self.same:
            return "shared_line"
        if not self.par:
            return "unpaired"
        if self.hand not in ("1", "2", "3", "4", "5"):
            return "unknown_hand"
        return "admissible"


def fields(raw, policy="strict"):
    # Never skip over a damaged field to find a more convenient word.
    clean = re.sub(r"<![^>]*>|<@.=[^>]*>|<%>|<\$>", "", raw)
    assert "/" not in clean
    clean = re.sub(r"\[[^\]]*\]|\{[^}]*\}", "?", clean)
    if policy == "split":
        clean = clean.replace(",", ".")
    elif policy == "join":
        clean = clean.replace(",", "")
    else:
        assert policy == "strict"
    return [s if re.fullmatch("[a-z]+", s) else "" for s in re.split(r"\.|<[-~]>", clean)]


def read(ed, policy="strict"):
    rows = []
    paragraph = None
    for n, raw in enumerate(getfile(ed).decode("latin1").splitlines(), 1):
        if not raw or raw.startswith("#"):
            continue
        m = re.match(r"^<(f\w+)>\s+<!(.*?)>", raw)
        if m:
            assert paragraph is None
            page = m[1]
            meta = dict(re.findall(r"\$(.)=(.)", m[2]))
            continue
        m = re.match(r"^<(f\w+)\.(\w+),(.)(\w\w)>\s*(.*)$", raw)
        if not m:
            assert raw.isspace(), (n, raw[:48])
            continue
        assert page == m[1]
        body = m[5].strip()
        meta.update(re.findall(r"<@(.)=(.)>", body))
        if meta.get("L") not in ("A", "B"):
            continue
        item = Line(page+"."+m[2], n, page, meta.get("H","?"), meta.get("Q","?")+meta.get("B","?"),
                    meta.get("I","?"), meta["L"], m[3]+m[4], body)
        if m[3] == "=":
            assert rows and rows[-1].page == page
            rows[-1].same = item.same = True
        if m[4][0] == "P":
            if item.starts:
                assert paragraph is None
                paragraph = n
            item.par = paragraph or 0
            if item.ends:
                assert paragraph is not None
                paragraph = None
            parts = fields(body, policy)
            item.first, item.last = parts[0], parts[-1]
        rows.append(item)
    assert paragraph is None
    assert len({x.loc for x in rows}) == len(rows)
    return rows


def sequences(rows, lang):
    # Split before filtering to avoid bridging an intervening locus.
    groups = groupby(rows, lambda r: (r.page, r.hand, r.par, r.why, r.lang))
    return [list(g) for key, g in groups if key[3:] == ("admissible", lang)]


def retained(rows, lang):
    return [seq for seq in sequences(rows, lang) if len(seq) >= 4]


def eligible(a,b):
    return len(a) >= 3 and len(b) >= 3 and a != b


def hit(a,b):
    return int(eligible(a,b) and a[-2:] == b[-2:])


def score(seq):
    return sum(hit(x.last,y.first) for x,y in zip(seq,seq[1:]))


def inventory(ed, rows, lang):
    counts = Counter(x.why for x in rows if x.lang==lang and x.code[1]=="P")
    seq = sequences(rows,lang)
    chosen = retained(rows,lang)
    assert sum(map(len,seq)) == counts["admissible"]
    return dict(edition=ed,currier=lang,prose=sum(counts.values()),
                other_P=counts["not_P0"],shared=counts["shared_line"],unpaired=counts["unpaired"],
                hand_unknown=counts["unknown_hand"],admissible=counts["admissible"],
                short_runs=len(seq)-len(chosen),short_rows=sum(len(g) for g in seq if len(g)<4),
                runs=len(chosen),lines=sum(map(len,chosen)),distinct_pars=len({g[0].par for g in chosen}),
                page_sides=len({g[0].page for g in chosen}),sheets=len({g[0].sheet for g in chosen}),
                junctions=sum(len(g)-1 for g in chosen),quads=sum(len(g)//4 for g in chosen))


if __name__ == "__main__":
    assert fields("<%>abc<->def.ghi,tuv<$>") == ["abc","def",""]
    assert fields("abc<~>def.g[c:k]or.?") == ["abc","def","",""]
    assert fields("<@H=2>{sh}o.ody") == ["","ody"]
    inv = []
    for ed in FILES:
        rows = read(ed)
        index = {x.loc:x for x in rows}
        assert index["f75r.26"].par != index["f75r.27"].par
        assert index["f115r.12"].hand == "2" and index["f115r.13"].hand == "3"
        assert index["f1r.5"].same and index["f1r.6"].same
        inv.extend(inventory(ed, rows, lang) for lang in ("B","A"))
    write("inventory",inv)
    print((OUT/"inventory.csv").read_text())
