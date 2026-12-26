#!/usr/bin/env python3
"""Exploratoire : quels couples portent le supplément du mot entier (H2 - J2) sur les pages tenues à part ?
Valeurs brutes, sans retrait de la référence mélangée : elles servent à classer les couples, pas à mesurer.
usage : python3 -B couples.py COUPLES.json"""
import collections, math, sys, json, os
SORTIE = sys.argv[1] if len(sys.argv) > 1 else "COUPLES.json"; sys.argv = [sys.argv[0]]
import decomposition as D

def contributions(pages):
    pages = [[[w for w in l if w] for l in p] for p in pages]; pages = [p for p in pages if any(p)]
    tot = collections.Counter(); occ = collections.Counter(); folios = collections.defaultdict(set)
    for tr, te, nom in ((pages[0::2], pages[1::2], 1), (pages[1::2], pages[0::2], 0)):
        uni, n, V, suiv, fin = D.apprendre(tr)
        for ip, p in enumerate(te):
            for l in p:
                for a, b in zip(l, l[1:]):
                    pu = (uni.get(b, 0) + 1) / (n + V); pj2 = D.wb(fin[2].get(a[-2:]), b, pu); ph2 = D.wb(suiv.get(a), b, pj2)
                    tot[(a, b)] += math.log2(ph2 / pj2); occ[(a, b)] += 1
    for ip, p in enumerate(pages):
        for l in p:
            for a, b in zip(l, l[1:]): folios[(a, b)].add(ip)
    k = sum(occ.values()); s = sum(tot.values())
    top = sorted(tot.items(), key=lambda x: -x[1])[:15]
    pos = sum(v for v in tot.values() if v > 0)
    return k, s / k, [(f"{a} {b}", round(v / k, 5), occ[(a, b)], len(folios[(a, b)])) for (a, b), v in top], round(sum(v for _, v in top) / pos, 3)

T = D.textes(True); out = {}
for nom in ("voynich_ZL_B", "voynich_IT_B", "fabrique_v6_B_2001", "fabrique_v7_B_2001", "voynich_ZL_A", "latin_pline16"):
    k, s, top, part = contributions(T[nom])
    out[nom] = dict(couples_testes=k, supplement_brut_moyen=round(s, 4), part_des_15_premiers=part,
                    premiers=[dict(couple=a, contribution=v, occurrences=o, pages=p) for a, v, o, p in top])
    print(f"\n== {nom}: {k} couples testés, supplément brut moyen {s:.4f} bit/mot ; les 15 premiers couples portent {part:.0%} du supplément positif")
    for c in top: print("   ", c)
json.dump(out, open(SORTIE, "w"), ensure_ascii=False, indent=1)
