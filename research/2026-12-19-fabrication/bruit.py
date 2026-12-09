#!/usr/bin/env python3
"""Bruit de chaque mesure sur 30 tirages du procédé (version 3). usage : bruit.py sortie.json"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
_a = sys.argv; sys.argv = [sys.argv[0]]
import fabriquer3 as F3
import batterie as B
sys.argv = _a
B.N_MEL = 15
ref = json.load(open(os.path.join(ICI, "REFERENCES.json"))); formes = json.load(open(os.path.join(ICI, "FORMES.json")))
res = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
for L, f in (("B", "REGLAGES3.json"), ("A", "REGLAGES3_A.json")):
    R = json.load(open(os.path.join(ICI, f))); tir = res.get(L, {}).get("tirages", [])
    for g in range(101 + len(tir), 131):
        tir.append(F3.mesurer(L, R, g)); res[L] = dict(tirages=tir); json.dump(res, open(sys.argv[1], "w"))
    bilan = {}
    for m in tir[0]:
        if m == "mots": continue
        v = sorted(t[m] for t in tir)
        if m == "mots_existants": zl = it = formes[L]["reference_mots_d_une_moitie_presents_dans_l_autre"]
        elif m == "formes_existantes": zl = it = formes[L]["reference_formes"]
        else: zl, it = ref[f"voynich_ZL_{L}"][m], ref[f"voynich_IT_{L}"][m]
        bilan[m] = dict(min=v[0], mediane=v[15], max=v[-1], voynich_ZL=zl, voynich_IT=it, ecart_ZL=not v[0] <= zl <= v[-1], ecart_IT=not v[0] <= it <= v[-1])
    res[L]["bilan"] = bilan; json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    print(L)
    for m, b in bilan.items(): print("  ", m.ljust(32), b["min"], b["mediane"], b["max"], "| ZL", b["voynich_ZL"], "IT", b["voynich_IT"], "| ÉCART" if b["ecart_ZL"] else "")
