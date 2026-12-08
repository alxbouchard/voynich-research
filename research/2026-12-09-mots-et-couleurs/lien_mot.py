#!/usr/bin/env python3
"""Un mot est-il attaché à une couleur ? Plus petite probabilité de Fisher parmi les mots, comparée au hasard.
usage : lien_mot.py COULEURS.json sortie.json"""
import json, os, sys
import numpy as np
from scipy.stats import hypergeom
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import lien as L
sys.argv = _argv

def stat(X, y):
    """-log10 de la plus petite probabilité unilatérale, et indice du mot."""
    n = len(y); K = int(y.sum()); m = X.sum(0); k = X.T @ y
    p = hypergeom.sf(k - 1, n, K, m)
    i = int(np.argmin(p)); return -np.log10(p[i]), i

def tester(X, y, strates, rng, n=2000):
    obs, i = stat(X, y); out = dict(stat=round(float(obs), 3), indice=i)
    for nom, st in strates.items():
        nul = np.array([stat(X, L.permuter(y, st, rng))[0] for _ in range(n)])
        out["p_" + nom] = round(float((1 + (nul >= obs - 1e-12).sum()) / (n + 1)), 4)
    return out

def main():
    coul = json.load(open(sys.argv[1])); res = {}
    rng = np.random.default_rng(20261210)
    for tr in ("ZL", "IT"):
        meta, pages = L.charger(tr)
        fol = [f for f in meta if meta[f].get("I") == "H" and f in coul and f in pages]
        voc = sorted({w for f in fol for w in pages[f]})
        X = np.array([[w in pages[f] for w in voc] for f in fol], dtype=float)
        g = X.sum(0) >= 5; X = X[:, g]; voc = [w for w, k in zip(voc, g) if k]
        bif = np.array([meta[f]["Q"] + "-" + meta[f]["B"] for f in fol])
        cahier = np.array([meta[f]["Q"] + "-" + meta[f].get("L", "?") for f in fol])
        strates = dict(cahier_langue=cahier, bifeuillet=bif)
        for trait, s in L.SEUILS.items():
            y = np.array([float(coul[f][trait] >= s) for f in fol])
            r = tester(X, y, strates, rng)
            i = r.pop("indice"); r["mot_en_tete"] = voc[i]
            r["pages_du_mot"] = int(X[:, i].sum()); r["dont_avec_trait"] = int(X[:, i] @ y); r["pages_avec_trait"] = int(y.sum()); r["pages"] = len(y)
            n = len(y); K = int(y.sum()); p = hypergeom.sf(X.T @ y - 1, n, K, X.sum(0))
            r["cinq_premiers"] = [(voc[j], int(X[:, j].sum()), int(X[:, j] @ y), round(float(p[j]), 5)) for j in np.argsort(p)[:5]]
            if tr == "ZL":
                pu = {}
                for p1, p0 in ((0.6, 0.1), (0.4, 0.1), (0.3, 0.05)):
                    det = 0
                    for _ in range(100):
                        col = (rng.random(n) < np.where(y == 1, p1, p0)).astype(float)
                        X2 = np.hstack([X, col[:, None]]); obs = stat(X2, y)[0]
                        nul = np.array([stat(X2, L.permuter(y, cahier, rng))[0] for _ in range(200)])
                        det += (1 + (nul >= obs - 1e-12).sum()) / 201 < 0.025
                    pu[f"{p1}/{p0}"] = det / 100
                r["puissance"] = pu
            res[f"{tr}|{trait}"] = r; print(tr, trait, r, flush=True)
    json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
