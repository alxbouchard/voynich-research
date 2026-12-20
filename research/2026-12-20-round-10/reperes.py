"""Inventory only. Consult README.md. Python 3.10+, standard library, offline."""
import csv
import json
import re
import sys
from collections import Counter
from hashlib import sha256
from io import StringIO
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
PIN = {
    "voynich_20261028/data/ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "voynich_20261028/data/IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "research/2026-12-12-unites-de-lecture/images/panneaux.json": "09904ad0de7046ea107ddab0456ea65c0b54d2d192f4b7912787909e8d5c6e80",
    "research/2026-12-12-unites-de-lecture/images/coupures/all.csv": "478e7f805d4d1f244a536b3029b431a95df0d16558fa11f5380130036789b44b",
    "research/2026-12-14-place-du-mot/resultats/06-mesures/observations.csv": "7b78da925c73ce6b1402e9c602a5b9370655823cf9d0d777450b3b01541efdb2",
    "sources/yale.csv": "ab66a3bbe434782bd5034797c0231a6b0bfc4dc184ee16cf8e2c8af55563791f",
}

def checked(file):
    data = (ROOT / file).read_bytes()
    if sha256(data).hexdigest() != PIN[file]:
        raise ValueError("Check input version: " + file)
    return data.decode("utf-8")

def pick(s):
    if "<%>" in s or s.count("<->") != 1:
        return None
    post = re.sub(r"<[^>]*>", "", s.split("<->")[1])
    words = tuple(w for w in re.split(r"[.,]",post) if w)
    if len(words) >= 2 and all(re.fullmatch(r"[a-z]+", w) for w in words[:2]):
        return words[:2]

def records(raw):
    result = {}
    for text in raw.splitlines():
        m = re.match(r"^<(f\w+\.\d+),[+=@*]P0>[ \t]*(.*)", text)
        if not m:
            continue
        locus, s = m.groups()
        pair = pick(s)
        if pair:
            if locus in result:
                raise ValueError(locus)
            result[locus] = pair
    return result

def inventory(data, key):
    rows = list(csv.DictReader(StringIO(data)))
    table = {r[key]: r for r in rows}
    assert len(rows) == len(table)
    return table

def main():
    assert pick("x<->k.yy") == ("k","yy")
    for s in ("<%>x<->k.yy","x<->k.??","x<->k","x<->k.yy<->k.yy"):
        assert pick(s) is None
    zl, it, geo, gap, site, scans = map(checked, PIN)
    a, b = records(zl), records(it)
    pairs = {k:v for k,v in a.items() if b.get(k) == v}
    panels = json.loads(geo)
    images = inventory(scans, "oid")
    gaps = inventory(gap, "key")
    measured = inventory(site, "key")
    selected = {}
    for key, row in gaps.items():
        loc = row["locus"]
        if loc not in pairs:
            continue
        assert loc not in selected
        assert row["status"] == "place" and row["other_breaks"] == "0"
        assert row["wave"] == "--"
        assert row["right"] == pairs[loc][0]
        assert pick(row["ZL_raw"]) == pairs[loc] == pick(row["IT_raw"])
        panel = panels[row["page"]]
        oid = panel["scan"].split(".")[0]
        img = images[oid]
        assert img["sha256"] == panel["sha256"] and img["jpeg"] == panel["url"]
        assert img["jpeg"] == f"https://collections.library.yale.edu/iiif/2/{oid}/full/full/0/default.jpg"
        x, y = int(row["right_x"]), int(row["y"])
        assert 0 <= x < int(img["width"]) and 0 <= y < int(img["height"])
        m = measured.get(key)
        if m:
            assert m["locus"] == loc and m["H_eva"] == pairs[loc][0] and m["oid"] == oid
        selected[loc] = dict(ligne=loc, panneau=row["page"], bifeuillet=row["sheet"],
                             repere=key, debut_droit_x=x, centre_moyen_y=y,
                             mesure_corps_91=int(bool(m and m["E"])), yale=img["jpeg"])
    assert len(pairs) == 263
    print("Lignes concordantes", len(pairs))
    print("Repères liés", len(selected))
    print("Panneaux", len({r['panneau'] for r in selected.values()}))
    print("Bifeuillets", len({r['bifeuillet'] for r in selected.values()}))
    print("Mesure au niveau du corps disponible",sum(r['mesure_corps_91'] for r in selected.values()))
    print("Sans correspondance dans cet inventaire", len(pairs) - len(selected))
    print("Ancien codage du dessin", sorted(Counter(gaps[r['repere']]['both'] for r in selected.values()).items()))
    with OUT.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=tuple(next(iter(selected.values()))),lineterminator="\n")
        writer.writeheader()
        writer.writerows(selected.values())

if __name__ == "__main__":
    main()
