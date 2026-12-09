#!/usr/bin/env python3
"""Répétition d'un mot à distance 1, 2, 3, rapportée au hasard dans la page. usage : repetition.py dossier_travail sortie.json"""
import collections, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
from commun import lire_ivtff, normaliser
N = 9000

def rapports(pages):
    out = {}
    for d in (1, 2, 3):
        obs = att = 0.0
        for p in pages:
            p = [w for w in p if w]; n = len(p)
            if n <= d + 1: continue
            obs += sum(p[i] == p[i + d] for i in range(n - d))
            c = collections.Counter(p); att += (n - d) * sum(k * (k - 1) for k in c.values()) / (n * (n - 1))
        out[f"d{d}"] = dict(observe=int(obs), attendu=round(att, 2), rapport=round(obs / att, 3) if att else None)
    return out

def tronquer(pages):
    out, t = [], 0
    for p in pages:
        if t >= N: break
        out.append(p); t += len(p)
    return out

def texte(chemin):
    m = [w for w in map(normaliser, open(chemin, encoding="utf-8", errors="ignore").read().split()) if w]
    if len(m) < N + 400: return None
    m = m[400:400 + N]                      # saute l'en-tête
    return [m[i:i + 150] for i in range(0, N, 150)]

def main():
    T, sortie = sys.argv[1:3]; res = dict(panel={}, voynich={}, generateur={})
    for lg, d in (("latin", "dl/lat"), ("italien", "dl/ita")):
        for f in sorted(os.listdir(os.path.join(T, d))):
            p = texte(os.path.join(T, d, f))
            if p: res["panel"][f"{lg}:{f[:-4]}"] = rapports(p)
    p = texte(os.path.join(RACINE, "voynich_phase2/data/dante.txt"))
    res["panel"]["italien:dante"] = rapports(p)
    for tr, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pages = lire_ivtff(os.path.join(RACINE, "voynich_20261028/data", f))
        for L in "AB":
            pl = [[w for l in pg["lignes"] for w in l] for pg in pages if pg["langue"] == L]
            res["voynich"][f"{tr}_{L}"] = rapports(tronquer(pl)); res["voynich"][f"{tr}_{L}_entier"] = rapports(pl)
    lignes = [l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    res["generateur"]["timm"] = rapports(tronquer([[w for l in lignes[i:i + 30] for w in l] for i in range(0, len(lignes), 30)]))
    r1 = sorted((v["d1"]["rapport"], k) for k, v in res["panel"].items())
    res["bilan"] = dict(textes=len(r1), d1_min=r1[0], d1_max=r1[-1], d1_mediane=r1[len(r1) // 2][0],
                        d2_max=max(v["d2"]["rapport"] for v in res["panel"].values()), d3_max=max(v["d3"]["rapport"] for v in res["panel"].values()))
    json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
    print(res["bilan"]); print("cinq plus hauts d1:", r1[-5:])
    for k, v in {**res["voynich"], **res["generateur"]}.items(): print(k, {d: (x["observe"], x["attendu"], x["rapport"]) for d, x in v.items()})

if __name__ == "__main__":
    main()
