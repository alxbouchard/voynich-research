"""Build the R22 availability frame. Only local indexed tables, no network."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "2026-12-14-manuscrits-apparentes"
LEAVES = HERE.parent / "2026-12-15-feuilles-et-ombelles"
KEY = "R22-20261228"
FILES = {
    BASE / "catalogues/external.csv": "a1719ab0c86b1c4088672c8b15189e443a56a268ad4378beb00c9c74af5a7806",
    BASE / "catalogues/hash-external.csv": "4dfdec63df9f45b92759fd6f3e4f104bd065f94af91340fd645142ed1ff0b587",
    BASE / "resultats-complets/pilot.csv": "20ad137200e2c50a81e7046af68880051c85e64ed14bfebebd0ee9c8266eadb0",
    BASE / "resultats-complets/reserved.csv": "c47fe3f26e8f71020626683ae2329d5571bbe52c98c06f482d7f40c4e90d0d5d",
    LEAVES / "resultats/sujets.csv": "fa7fd9b41b0a69651e851e3bce35dc6c795ed6d6fb31e9dfdc928667a2d215eb",
}
READERS = ("A", "B")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(fields.split())
        out.writerows(rows)


def order(seq, purpose):
    def sortkey(s):
        return hashlib.sha256(f"{KEY}|{purpose}|{s}".encode("ascii")).digest()
    return sorted(seq, key=sortkey)


def load():
    for path, sha in FILES.items():
        check(digest(path) == sha, f"Changed source: {path.name}")
    external, hashes, pilot, reserved, s138 = [read(p) for p in FILES]
    sha = {r["item"]: r for r in hashes}

    def subset(book):
        data = [r for r in external if r["book"] == book
                and r["status"] == "available" and r["match"]]
        result = {r["match"]: dict(r, **{k: sha[r["item"]][k]
                  for k in ("sha256", "width", "height")}) for r in data}
        check(len(data) == len(result), "Ambiguous catalogue key")
        return result

    vienna, naples = subset("jac"), subset("nap")
    s90 = {k for r in pilot + reserved for k in r["sequence"].split()}
    used = s90 | {r["subject"] for r in s138}
    exposed = {naples[k]["label"] for k in used & naples.keys()}
    common = vienna.keys() & naples.keys()
    left = common - used
    reserve = sorted((k for k in left if naples[k]["label"] not in exposed), key=int)
    check((len(vienna), len(naples), len(common), len(left), len(reserve)) ==
          (383, 405, 350, 202, 132), "Population changed")
    check(Counter(Counter(naples[k]["label"] for k in reserve).values()) ==
          {1: 11, 2: 44, 3: 11}, "Unexpected NAP page blocks")
    selected = list(vienna.values()) + [naples[k] for k in reserve]
    images = {r["item"]: r for r in selected}
    check(len(images) == len({r["sha256"] for r in selected}) == 515, "Duplicate")
    return vienna, naples, reserve, images


def all_orders():
    images = load()[3]
    return {a: order(images, "screen-" + a) for a in READERS}


def validate_files(folder):
    images = load()[3]
    for item, record in images.items():
        f = folder / (item + ".jpg")
        check(f.is_file() and digest(f) == record["sha256"], "Missing/changed " + item)
    return len(images)
