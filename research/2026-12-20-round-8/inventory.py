"""Inventory only. Run with Python 3.10+ and the path to voynich_20261028/data.
No network access. Outputs UTF-8 CSV to stdout, aggregate counts to stderr.
Public sources and limitations in PROTOCOL.md. Does not score flanking words.
"""
from __future__ import annotations

import csv
import hashlib
from itertools import combinations
from collections import defaultdict
from pathlib import Path
import re
import sys

HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
EXAMPLE = ("otedy qokedy qokedy", frozenset(("f78r.7", "f108r.31")))


def read_lines(data):
    meta = {}
    panel = None
    for line in data.splitlines():
        if not line.startswith("<f"):
            continue
        tag, close, body = line.partition(">")
        if not close:
            continue
        if "," not in tag:
            panel = tag[1:]
            meta = dict(re.findall(r"\$(.)=(.)", body))
            continue
        loc, typ = tag[1:].split(",", 1)
        if len(typ) != 3 or typ[1] != "P" or not loc.partition(".")[2].isdigit():
            continue
        if panel != loc.partition(".")[0]:
            raise ValueError("Inconsistent panel at " + loc)
        hand = re.search(r"<@H=(\d)>", body)
        if hand:
            meta["H"] = hand[1]
        if meta.get("L") != "B":
            continue
        cleaned = re.sub(r"<[^>]*>", lambda m: "._." if m[0] == "<->" else "", body.lstrip())
        row = [w if re.fullmatch("[a-z]+", w) else None
               for w in re.split("[.,]", cleaned) if w]
        yield loc, meta["Q"] + meta["B"], meta.get("H", "?"), row


def inventory(lines):
    hits = defaultdict(list)
    for line, sheet, hand, row in lines:
        for idx in range(1, len(row) - 3):
            window = row[idx - 1:idx + 4]
            if all(window):
                triple = " ".join(window[1:4])
                hits[(triple, line, sheet, hand)].append(idx + 1)
    if any(len(v) != 1 for v in hits.values()):
        raise ValueError("Ambiguous occurrence within a line. Adjudicate before counting.")
    return {k: v[0] for k, v in hits.items()}


def pairs(keys, different=True):
    by_type = defaultdict(list)
    for key in sorted(keys):
        by_type[key[0]].append(key)
    for items in by_type.values():
        for a, b in combinations(items, 2):
            if a[1] != b[1] and (not different or a[2] != b[2]):
                yield a, b


def check():
    fixture = """<f1r> <! $L=B $Q=M $B=3 $H=2>
<f1r.1,+P0> aa.bb.cc.dd.ee
<f1r.2,+P0> aa.bb.<->cc.dd.ee
<f1r.3,+P0> aa.bb.cc.dd.*
<f1r.4,+P0> bb.cc.dd.ee
<f1r.5,+P0> aa.bb.cc.dd.ee
<f2r> <! $L=B $Q=M $B=4 $H=3>
<f2r.6,+P0> xx,bb.cc.dd.yy
<f3r> <! $L=A $Q=T $B=1 $H=1>
<f3r.1,+P0> aa.bb.cc.dd.ee"""
    hits = inventory(read_lines(fixture))
    assert len(hits) == 3 and set(hits.values()) == {2}
    assert len(list(pairs(hits))) == 2 and len(list(pairs(hits, False))) == 3


def main(folder):
    check()
    versions = []
    for filename, digest in HASHES.items():
        data = (folder / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit("Input SHA-256 mismatch for " + filename)
        hits = inventory(read_lines(data.decode("utf-8-sig")))
        versions.append(hits)
        print(filename, len(list(pairs(hits, False))), len(list(pairs(hits))), file=sys.stderr)
    zl, it = versions
    selection = list(pairs(zl.keys() & it.keys()))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["triplet"] + [f"{col}_{n}" for n in (1, 2)
        for col in ("ligne", "bifolio", "main", "position_ZL", "position_IT")] +
        ["exemple_etude_107"])
    for a, b in selection:
        seen = (a[0], frozenset((a[1], b[1]))) == EXAMPLE
        writer.writerow([a[0]] + [v for key in (a, b)
            for v in (*key[1:], zl[key], it[key])] + ["oui" if seen else ""])
    print("Pairs, types, bifolia, unique lines, equal-hand pairs:",
          len(selection), len({a[0] for a, b in selection}),
          len({r[2] for pair in selection for r in pair}),
          len({r[1] for pair in selection for r in pair}),
          sum(a[3] == b[3] for a, b in selection), file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 inventaire.py /path/to/voynich_20261028/data")
    main(Path(sys.argv[1]))
