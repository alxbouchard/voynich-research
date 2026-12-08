#!/usr/bin/env python3
"""Tests du zodiaque. usage : test_anneaux.py sortie.json [ANNOTATIONS.json]"""
import collections, json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, "../2026-12-10-etiquettes-et-objets"))
_a = sys.argv; sys.argv = [sys.argv[0], "x"]
import etiquettes as T
sys.argv = _a
import zodiaque as Z
N = 5000


def tester(e, y, rng, puissance=True, seuil=0.025):
    y = np.array(y, float); pages = np.array([x["page"] for x in e])
    voc = sorted({u for x in e for u in T.unites(x)})
    X = np.array([[u in T.unites(x) for u in voc] for x in e], dtype=float)
    g = X.sum(0) >= 5; X = X[:, g]; voc = [u for u, k in zip(voc, g) if k]
    obs, i, p = T.stat(X, y)
    r = dict(etiquettes=len(e), pages=len(set(pages)), premiere_sorte=int(y.sum()), unites=len(voc),
             unite_en_tete=" ".join(voc[i]), porteuses_premiere_sorte=int(X[:, i] @ y), porteuses_autre=int(X[:, i] @ (1 - y)),
             p=round(T.proba(X, y, pages, rng, N), 4),
             cinq_premieres=[(" ".join(voc[j]), int(X[:, j] @ y), int(X[:, j] @ (1 - y)), round(float(p[j]), 5)) for j in np.argsort(p)[:5]])
    v = np.array([sum(map(len, x["mots"])) for x in e], float); d = v[y == 1].mean() - v[y == 0].mean()
    nul = np.array([(lambda z: v[z == 1].mean() - v[z == 0].mean())(T.permuter(y, pages, rng)) for _ in range(N)])
    r["longueur_signes"] = dict(premiere_sorte=round(float(v[y == 1].mean()), 2), autre=round(float(v[y == 0].mean()), 2),
                                p=round(float((1 + (np.abs(nul) >= abs(d) - 1e-12).sum()) / (N + 1)), 4))
    if puissance:
        petit = 1.0 if y.sum() <= len(y) / 2 else 0.0; pu = {}
        for p1, p0 in ((0.4, 0.05), (0.25, 0.05), (0.15, 0.03)):
            det = 0
            for _ in range(200):
                col = (rng.random(len(y)) < np.where(y == petit, p1, p0)).astype(float)
                det += T.proba(np.hstack([X, col[:, None]]), y, pages, rng, 300) < seuil
            pu[f"{p1}/{p0}"] = det / 200
        r["puissance"] = pu
    return r


def garder_pages_mixtes(e, y):
    par = collections.defaultdict(set)
    for x, v in zip(e, y): par[x["page"]].add(v)
    k = [i for i, x in enumerate(e) if len(par[x["page"]]) == 2]
    return [e[i] for i in k], [y[i] for i in k]


def main():
    rng = np.random.default_rng(20261213); res = {}
    E = [x for x in Z.lire() if x["lisible"] and x["anneau"] != "centre"]
    res["A_anneau_interieur"] = tester(E, [x["anneau"] == "interieur" for x in E], rng)
    joint = [dict(x, mots=["".join(x["mots"])]) for x in E]
    res["A_espaces_joints"] = tester(joint, [x["anneau"] == "interieur" for x in joint], rng, puissance=False)
    t = [x for x in E if x["page"] == "f72r1"]
    res["A_f72r1_tonneaux"] = dict(interieur=[" ".join(x["mots"]) for x in t if x["anneau"] == "interieur"],
                                   exterieur=[" ".join(x["mots"]) for x in t if x["anneau"] != "interieur"])
    if len(sys.argv) > 2:
        ann = json.load(open(sys.argv[2])); cle = {(a["page"], a["locus"]): a for a in ann["figures"]}
        for trait in ann["traits"]:
            e = [x for x in E if (x["page"], x["locus"]) in cle and cle[(x["page"], x["locus"])].get(trait) in (0, 1)]
            y = [cle[(x["page"], x["locus"])][trait] for x in e]
            e, y = garder_pages_mixtes(e, y)
            res["B_" + trait] = tester(e, y, rng)
    for k, v in res.items(): print(k, v, flush=True)
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
