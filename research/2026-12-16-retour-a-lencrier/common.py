"""Shared deterministic TSV helpers. No network or image dependencies."""
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
IN = BASE / "entrees"
OUT = BASE / "resultats"
PRIMARY = ("pa3", "pa4", "pa5", "pa6", "pa7", "pa13", "br93")
CAL = "pa7G"
KEYS = {
    "reference.tsv": "520bf46877278efcc3f8813f5635d5ca64661587508904c0be0e244595125fcc",
    "brushkey.tsv": "66c1d9d2b054a48aeaf3154c9666342d61628e6c423458d90539cb5f43caf2b8",
}


def require(condition, note):
    if not condition:
        raise ValueError(note)


def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path, ints=(), floats=()):
    with path.open(encoding="utf-8", newline="") as f:
        items = list(csv.DictReader(f, delimiter="\t"))
    for r in items:
        for name in ints:
            r[name] = int(r[name])
        for name in floats:
            r[name] = float(r[name])
    return items


def groups(items, *fields):
    by = defaultdict(list)
    for r in items:
        k = tuple(r[f] for f in fields)
        by[k[0] if len(k) == 1 else k].append(r)
    return dict(by)


def render(records):
    require(records, "empty table")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(records[0]), delimiter="\t", lineterminator="\n")
    w.writeheader()
    for r in records:
        require(list(r) == w.fieldnames, "inconsistent fields")
        w.writerow(r)
    return buf.getvalue().encode()


def table(path, records, check=False):
    data = render(records)
    if check:
        require(path.read_bytes() == data, f"replay differs from {path.name}")
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as f:
            f.write(data)


def read_pen(root):
    return rows(root / "profils.tsv",
                ("part", "row", "left", "right", "used", "pixels", "n", "keep"),
                ("yc", "pitch", "background", "depth"))


def read_brush(root):
    return rows(root / "pinceau.tsv", ("column", "index", "unsure", "top", "bottom"),
                ("depth", "thickness"))
