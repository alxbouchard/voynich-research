"""Inventaire de faisabilité. Aucun score de raccord, aucun rapprochement de mots.
Python 3.10 ou supérieur, bibliothèque standard, aucune demande réseau.
Exemple : python3 -I -B inventaire.py /chemin/du/depot > paires.csv
"""
import csv
import re
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED = {
    "voynich_20261028/data/ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "voynich_20261028/data/IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "research/2026-12-20-round-8/inventory.csv": "1d1f06a1db35aaaf85cf44daa503fbe8dd94145ccd124dc114d96d76b7173172",
}


def read(root, filename):
    data = (root / filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != EXPECTED[filename]:
        raise ValueError("Source différente de la version inventoriée " + filename)
    return data.decode("utf-8-sig").splitlines()


def enough(raw):
    # Keep boundaries, without concatenating across drawings or uncertain fields.
    line = re.sub(r"<[^>]*>", lambda m: "._." if m[0] in ("<->", "<~>") else "", raw)
    fields = re.split(r"[.\s]", line.strip())
    return len(fields) >= 5 and all(re.fullmatch(r"[a-z]+", x) for x in fields[1:4])


def paragraphs(lines):
    """Only endpoints, layout and legibility are retained."""
    panel, meta, start = "", {}, None
    result = set()
    for line in lines:
        if not line.startswith("<f"):
            continue
        header = re.match(r"^<(f\d+[rv]\d*)>\s*<!([^>]*)>", line)
        if header:
            panel, start = header[1], None
            meta = dict(re.findall(r"\$([A-Z])=([^ >]+)", header[2]))
            continue
        m = re.match(r"^<(f\d+[rv]\d*)\.(\d+),([+*@])P0>\s*(.*)$", line)
        if not m or m[1] != panel:
            start = None
            continue
        raw = re.sub(r"<![^>]*>", "", m[4]).strip()
        change = re.search(r"<@H=(\d)>", raw)
        if change:
            meta["H"] = change[1]
        attrs = tuple(meta.get(y, "?") for y in "QLBHI")
        n = int(m[2])
        if "<%>" in raw:
            start, first_ok, initial_attrs = n, enough(raw), attrs
        elif start is None or n != prev + 1 or m[3] != "+" or attrs != initial_attrs:
            start = None
            continue
        prev = n
        if "<$>" in raw:
            if (n - start >= 2 and first_ok and enough(raw) and attrs[1] == "B"
                    and "?" not in attrs[:4] and attrs[3] in ("1", "2", "3", "4", "5")):
                result.add((panel, start, n, *attrs))
            start = None
    return result


def inventory(root):
    zl, it, r8 = (read(root, s) for s in EXPECTED)
    common = paragraphs(zl) & paragraphs(it)
    strata = defaultdict(list)
    for panel, a, b, quire, lang, bi, hand, ill in common:
        strata[panel, quire + bi, hand, ill, b - a + 1].append((a, b))
    out = []
    covered = set()
    for key, limits in sorted(strata.items(), key=lambda obj: (
            int(re.match(r"f(\d+)", obj[0][0])[1]), obj[0])):
        panel, sheet, hand, ill, length = key
        ordered = sorted(limits)
        for (a, b), (c, d) in zip(ordered[::2], ordered[1::2]):
            assert b < c and b - a == d - c == length - 1
            addresses = {panel + "." + str(i) for x, y in [(a, b), (c, d)]
                         for i in range(x, y+1)}
            assert not covered.intersection(addresses)
            covered.update(addresses)
            out.append((len(out)+1, panel, sheet, hand, ill, length, a, b, c, d))
    words = [r for r in csv.DictReader(r8) if r["exemple_etude_107"] != "oui"]
    included = {r["triplet"] for r in words
                if r["ligne_1"] in covered and r["ligne_2"] in covered}
    sheets = Counter(z[2] for z in out)
    stats = (len(common), len(out), len({z[1] for z in out}), len(sheets),
             sum(n for s, n in sheets.items() if s.startswith("T")),
             len({r["triplet"] for r in words}), len(included))
    print("Admissibles, paires, panneaux, bifeuillets, paires T, types R8, types R8 avec paire couverte",
          stats, file=sys.stderr)
    if stats != (175, 42, 25, 12, 34, 33, 1):
        raise ValueError("Décompte différent du relevé de faisabilité")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["paire", "panneau", "bifeuillet", "main", "illustration",
                     "lignes_par_paragraphe", "debut_A", "fin_A", "debut_B", "fin_B"])
    writer.writerows(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage : python3 -I -B inventaire.py /chemin/du/depot")
    inventory(Path(sys.argv[1]))
