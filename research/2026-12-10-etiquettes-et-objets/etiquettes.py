#!/usr/bin/env python3
"""Une étiquette dépend-elle de l'objet dessiné à côté ? usage : etiquettes.py sortie.json"""
import collections, json, os, re, sys
import numpy as np
from scipy.stats import fisher_exact, hypergeom
ICI = os.path.dirname(os.path.abspath(__file__))
COMPARAISONS = dict(pharmaceutique=(("Lc",), ("Lf",), "P"), astronomique=(("Ls",), ("L0", "La"), "AC"), balneaire=(("Ln",), ("Lt",), "B"))
N_PERM = 5000; MIN_ETIQ = 5


def lire(tr):
    f = os.path.join(ICI, "../../voynich_20261028/data", dict(ZL="ZL3b-n.txt", IT="IT2a-n.txt")[tr])
    sec = {}; out = []
    for l in open(f, encoding="latin-1"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", l)
        if m:
            sec[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2))).get("I", "?"); continue
        m = re.match(r"<(f\w+)\.(\d+\w*),.(L\w)>\s*(.*)", l)
        if not m: continue
        t = re.sub(r"<[^>]*>", "", m.group(4)); t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", "").replace(",", ".").replace("!", "").replace("%", "")
        mots = [w for w in re.split(r"[.\s]+", t) if w]
        if not mots or not all(re.fullmatch(r"[a-z]+", w) for w in mots): continue
        out.append(dict(page=m.group(1), section=sec.get(m.group(1), "?"), type=m.group(3), mots=mots))
    return out


def unites(e):
    w = e["mots"][0]
    return {("mot", w)} | {("debut", w[:k]) for k in (1, 2, 3) if len(w) >= k} | {("fin", w[-k:]) for k in (1, 2, 3) if len(w) >= k}


def stat(X, y):
    n = len(y); K = int(y.sum()); m = X.sum(0); k = X.T @ y
    p = np.minimum(1, 2 * np.minimum(hypergeom.sf(k - 1, n, K, m), hypergeom.cdf(k, n, K, m)))
    i = int(np.argmin(p)); return -np.log10(p[i]), i, p


def permuter(y, pages, rng):
    z = y.copy()
    for s in np.unique(pages):
        i = np.where(pages == s)[0]; z[i] = y[rng.permutation(i)]
    return z


def proba(X, y, pages, rng, n):
    obs = stat(X, y)[0]
    nul = np.array([stat(X, permuter(y, pages, rng))[0] for _ in range(n)])
    return float((1 + (nul >= obs - 1e-12).sum()) / (n + 1))


def main():
    rng = np.random.default_rng(20261212); res = {}
    for tr in ("ZL", "IT"):
        E = lire(tr)
        for nom, (ta, tb, secs) in COMPARAISONS.items():
            e = [x for x in E if x["section"] in secs and x["type"] in ta + tb]
            par = collections.defaultdict(set)
            for x in e: par[x["page"]].add(x["type"] in ta)
            e = [x for x in e if len(par[x["page"]]) == 2]
            y = np.array([float(x["type"] in ta) for x in e]); pages = np.array([x["page"] for x in e])
            voc = sorted({u for x in e for u in unites(x)})
            X = np.array([[u in unites(x) for u in voc] for x in e], dtype=float)
            g = X.sum(0) >= MIN_ETIQ; X = X[:, g]; voc = [u for u, k in zip(voc, g) if k]
            obs, i, p = stat(X, y)
            r = dict(etiquettes=len(e), pages=len(set(pages)), premiere_sorte=int(y.sum()), unites=len(voc),
                     unite_en_tete=" ".join(voc[i]), porteuses_premiere_sorte=int(X[:, i] @ y), porteuses_autre=int(X[:, i] @ (1 - y)),
                     p=round(proba(X, y, pages, rng, N_PERM), 4),
                     cinq_premieres=[(" ".join(voc[j]), int(X[:, j] @ y), int(X[:, j] @ (1 - y)), round(float(p[j]), 5)) for j in np.argsort(p)[:5]])
            for cle, v in (("signes", np.array([sum(map(len, x["mots"])) for x in e], float)), ("mots", np.array([len(x["mots"]) for x in e], float))):
                d = v[y == 1].mean() - v[y == 0].mean()
                nul = np.array([(lambda z: v[z == 1].mean() - v[z == 0].mean())(permuter(y, pages, rng)) for _ in range(N_PERM)])
                r["longueur_" + cle] = dict(premiere_sorte=round(float(v[y == 1].mean()), 2), autre=round(float(v[y == 0].mean()), 2),
                                            p=round(float((1 + (np.abs(nul) >= abs(d) - 1e-12).sum()) / (N_PERM + 1)), 4))
            if tr == "ZL":
                petit = 1.0 if y.sum() <= len(y) / 2 else 0.0; pu = {}
                for p1, p0 in ((0.4, 0.05), (0.25, 0.05), (0.15, 0.03)):
                    det = 0
                    for _ in range(200):
                        col = (rng.random(len(y)) < np.where(y == petit, p1, p0)).astype(float)
                        det += proba(np.hstack([X, col[:, None]]), y, pages, rng, 300) < 0.0167
                    pu[f"{p1}/{p0}"] = det / 200
                r["puissance"] = pu
            res[f"{tr}|{nom}"] = r; print(tr, nom, r, flush=True)
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
