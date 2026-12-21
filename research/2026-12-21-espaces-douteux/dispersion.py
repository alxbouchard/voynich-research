#!/usr/bin/env python3
"""Exploratoire : dispersion de chaque composante sur 6 partitions aléatoires des pages (2 mélanges chacune).
usage : python3 -B dispersion.py DISPERSION.json"""
import json, random, sys
SORTIE = sys.argv[1] if len(sys.argv) > 1 else "DISPERSION.json"; sys.argv = [sys.argv[0]]
import decomposition as D
T = D.textes(False); r = random.Random(1221); out = {}
for nom, pages in T.items():
    pages = [[[w for w in l if w] for l in p] for p in pages]; pages = [p for p in pages if any(p)]
    vals = {m: [] for m in ("F", "J2", "H2", "LEX")}
    for _ in range(6):
        ix = list(range(len(pages))); r.shuffle(ix); h = len(ix) // 2; idx = (sorted(ix[:h]), sorted(ix[h:]))
        o = D.deux_sens(pages, idx=idx); z = [D.deux_sens(D.melanger(pages, r), idx=idx) for _ in range(2)]
        d = {m: o[m] - sum(x[m] for x in z) / 2 for m in ("F", "J2", "H2")}; d["LEX"] = d["H2"] - d["J2"]
        for m in vals: vals[m].append(d[m])
    out[nom] = {m: (round(min(v), 3), round(sum(v) / len(v), 3), round(max(v), 3)) for m, v in vals.items()}
    print(f"{nom:22s}", "  ".join(f"{m}={out[nom][m][1]:.3f}[{out[nom][m][0]:.3f}-{out[nom][m][2]:.3f}]" for m in vals), flush=True)
json.dump(out, open(SORTIE, "w"), indent=1)
