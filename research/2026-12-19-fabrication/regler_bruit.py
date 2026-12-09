#!/usr/bin/env python3
"""Règle la version 3 sur le bruit mesuré, puis évalue sur 30 tirages neufs.
usage : regler_bruit.py chercher N sortie.json | evaluer REGLAGES.json sortie.json"""
import json, os, random, statistics, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
_a = sys.argv; sys.argv = [sys.argv[0]]
import fabriquer3 as F3
import fabriquer2 as F2
import batterie as B
sys.argv = _a
bruit = json.load(open(os.path.join(ICI, "BRUIT.json")))["B"]
CIBLE = {m: b["voynich_ZL"] for m, b in bruit["bilan"].items()}
SD = {m: max(1e-6, statistics.pstdev(t[m] for t in bruit["tirages"])) for m in CIBLE}

def cout(m):
    return sum(((m[k] - CIBLE[k]) / SD[k]) ** 2 for k in CIBLE)

if sys.argv[1] == "chercher":
    n = int(sys.argv[2]); r = random.Random(20261225); B.N_MEL = 8
    best = json.load(open(os.path.join(ICI, "REGLAGES3.json"))); m = F3.mesurer("B", best, 1); cb = cout(m); journal = [dict(reglages=best, cout=round(cb, 1))]
    print(0, round(cb, 1), flush=True)
    for t in range(1, n):
        R = F2.varier(best, r); m = F3.mesurer("B", R, 1); c = cout(m)
        if c < cb: best, cb = R, c
        journal.append(dict(reglages=R, cout=round(c, 1))); json.dump(dict(meilleur=best, cout=round(cb, 1), essais=journal), open(sys.argv[3], "w"), indent=1)
        print(t, round(c, 1), "meilleur", round(cb, 1), flush=True)
else:
    R = json.load(open(sys.argv[2])); B.N_MEL = 15; tir = []
    for g in range(201, 231):
        tir.append(F3.mesurer("B", R, g))
    bilan = {}
    for k in CIBLE:
        v = sorted(t[k] for t in tir); bilan[k] = dict(min=v[0], mediane=v[15], max=v[-1], voynich_ZL=CIBLE[k], ecart=not v[0] <= CIBLE[k] <= v[-1])
        print(k.ljust(32), v[0], v[15], v[-1], "| ZL", CIBLE[k], "| ÉCART" if bilan[k]["ecart"] else "")
    json.dump(dict(reglages=R, tirages=tir, bilan=bilan), open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
    print(sum(b["ecart"] for b in bilan.values()), "écarts sur", len(bilan))
