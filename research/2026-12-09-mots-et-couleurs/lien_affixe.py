#!/usr/bin/env python3
"""Un début ou une fin de mot est-il attaché à une couleur ? usage : lien_affixe.py COULEURS.json sortie.json"""
import json, os, re, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
_argv = sys.argv; sys.argv = [sys.argv[0]]
import lien as L
sys.argv = _argv
from commun import lire_ivtff

MIN_PAGES = 10; N_PERM = 2000


def pages_mots(tr):
    f = os.path.join(ICI, "../../voynich_20261028/data", dict(ZL="ZL3b-n.txt", IT="IT2a-n.txt")[tr])
    return {p["folio"]: [w for l in p["lignes"] for w in l if w] for p in lire_ivtff(f)}


def unites(w):
    return [("debut", w[:k]) for k in (1, 2, 3) if len(w) >= k] + [("fin", w[-k:]) for k in (1, 2, 3) if len(w) >= k]


def stat(R, y):
    a = R[y == 1]; b = R[y == 0]
    se = np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b)) + 1e-12
    t = (a.mean(0) - b.mean(0)) / se
    i = int(np.argmax(np.abs(t))); return abs(t[i]), i, t


def proba(R, y, st, rng, n):
    obs = stat(R, y)[0]
    nul = np.array([stat(R, L.permuter(y, st, rng))[0] for _ in range(n)])
    return float((1 + (nul >= obs - 1e-12).sum()) / (n + 1))


def main():
    coul = json.load(open(sys.argv[1])); res = {}
    rng = np.random.default_rng(20261211)
    for tr in ("ZL", "IT"):
        meta, _ = L.charger(tr); mots = pages_mots(tr)
        fol = [f for f in meta if meta[f].get("I") == "H" and f in coul and f in mots]
        voc = sorted({u for f in fol for w in mots[f] for u in unites(w)}); ix = {u: i for i, u in enumerate(voc)}
        C = np.zeros((len(fol), len(voc))); n = np.array([len(mots[f]) for f in fol], dtype=float)
        for i, f in enumerate(fol):
            for w in mots[f]:
                for u in unites(w): C[i, ix[u]] += 1
        g = (C > 0).sum(0) >= MIN_PAGES; C = C[:, g]; voc = [u for u, k in zip(voc, g) if k]
        R = C / n[:, None]
        bif = np.array([meta[f]["Q"] + "-" + meta[f]["B"] for f in fol])
        cahier = np.array([meta[f]["Q"] + "-" + meta[f].get("L", "?") for f in fol])
        for trait, s in L.SEUILS.items():
            y = np.array([int(coul[f][trait] >= s) for f in fol])
            obs, i, t = stat(R, y)
            r = dict(pages=len(fol), unites=len(voc), ecart_max=round(float(obs), 3), unite_en_tete=" ".join(voc[i]),
                     part_moyenne_avec=round(float(R[y == 1, i].mean()), 4), part_moyenne_sans=round(float(R[y == 0, i].mean()), 4),
                     p_cahier_langue=round(proba(R, y, cahier, rng, N_PERM), 4), p_bifeuillet=round(proba(R, y, bif, rng, N_PERM), 4),
                     cinq_premiers=[(" ".join(voc[j]), round(float(t[j]), 2)) for j in np.argsort(-np.abs(t))[:5]])
            if tr == "ZL":
                pu = {}
                for q, q0 in ((0.05, 0.01), (0.03, 0.01), (0.02, 0.005)):
                    det = 0
                    for _ in range(100):
                        col = rng.binomial(n.astype(int), np.where(y == 1, q, q0)) / n
                        det += proba(np.hstack([R, col[:, None]]), y, cahier, rng, 200) < 0.025
                    pu[f"{q}/{q0}"] = det / 100
                r["puissance"] = pu
            res[f"{tr}|{trait}"] = r; print(tr, trait, r, flush=True)
    json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
