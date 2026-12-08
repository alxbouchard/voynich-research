#!/usr/bin/env python3
"""Les mots d'une page prédisent-ils la couleur de sa plante ? usage : lien.py COULEURS.json sortie.json [ZL|IT]"""
import collections, json, os, re, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
from commun import lire_ivtff

SEUILS = dict(bleu=0.0003, rouge=0.0010)
N_PERM = 2000
MIN_PAGES = 5


def charger(tr):
    f = os.path.join(ICI, "../../voynich_20261028/data", dict(ZL="ZL3b-n.txt", IT="IT2a-n.txt")[tr])
    meta = {}
    for l in open(f, encoding="latin-1"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", l)
        if m:
            meta[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
    pages = {p["folio"]: {w for l in p["lignes"] for w in l if w} for p in lire_ivtff(f)}
    return meta, pages


def gain(X, y, groupes):
    """Gain moyen en bits par page, bifeuillets retirés ensemble."""
    tot = 0.0
    for g in np.unique(groupes):
        te = groupes == g; tr = ~te
        Xt, yt = X[tr], y[tr]
        garde = Xt.sum(0) >= MIN_PAGES
        n1 = yt.sum(); n0 = len(yt) - n1
        p1 = (Xt[yt == 1][:, garde].sum(0) + 0.5) / (n1 + 1); p0 = (Xt[yt == 0][:, garde].sum(0) + 0.5) / (n0 + 1)
        prior = (n1 + 0.5) / (len(yt) + 1)
        Xe = X[te][:, garde]
        l1 = np.log(prior) + Xe @ np.log(p1) + (1 - Xe) @ np.log(1 - p1)
        l0 = np.log(1 - prior) + Xe @ np.log(p0) + (1 - Xe) @ np.log(1 - p0)
        post = 1 / (1 + np.exp(np.clip(l0 - l1, -50, 50)))
        post = np.clip(post, 1e-4, 1 - 1e-4)
        ye = y[te]
        tot += np.sum(np.log2(np.where(ye == 1, post, 1 - post)) - np.log2(np.where(ye == 1, prior, 1 - prior)))
    return tot / len(y)


def permuter(y, strates, rng):
    z = y.copy()
    for s in np.unique(strates):
        i = np.where(strates == s)[0]; z[i] = y[rng.permutation(i)]
    return z


def tester(X, y, bif, strates, rng, n=N_PERM):
    obs = gain(X, y, bif)
    out = dict(gain_bits=round(float(obs), 4))
    for nom, st in strates.items():
        nul = np.array([gain(X, permuter(y, st, rng), bif) for _ in range(n)])
        out["p_" + nom] = round(float((1 + (nul >= obs).sum()) / (n + 1)), 4)
        out["hasard_moyen_" + nom] = round(float(nul.mean()), 4)
    return out


def main():
    coul = json.load(open(sys.argv[1])); sortie = sys.argv[2]; tr = sys.argv[3] if len(sys.argv) > 3 else "ZL"
    meta, pages = charger(tr)
    fol = [f for f in meta if meta[f].get("I") == "H" and f in coul and f in pages]
    voc = sorted({w for f in fol for w in pages[f]}); ix = {w: i for i, w in enumerate(voc)}
    X = np.zeros((len(fol), len(voc)))
    for i, f in enumerate(fol):
        for w in pages[f]: X[i, ix[w]] = 1
    bif = np.array([meta[f]["Q"] + "-" + meta[f]["B"] for f in fol])
    cahier = np.array([meta[f]["Q"] + "-" + meta[f].get("L", "?") for f in fol])
    strates = dict(cahier_langue=cahier, bifeuillet=bif)
    rng = np.random.default_rng(20261209)
    res = dict(transcription=tr, pages=len(fol), bifeuillets=len(set(bif)), mots=len(voc),
               tailles_bifeuillets=dict(collections.Counter(collections.Counter(bif).values())))
    for trait, s in SEUILS.items():
        y = np.array([int(coul[f][trait] >= s) for f in fol])
        r = tester(X, y, bif, strates, rng); r["pages_avec_trait"] = int(y.sum())
        if tr == "ZL":
            puissance = {}
            for p1, p0 in ((0.6, 0.1), (0.4, 0.1), (0.3, 0.05)):
                det = 0
                for k in range(40):
                    col = (rng.random(len(y)) < np.where(y == 1, p1, p0)).astype(float)
                    X2 = np.hstack([X, col[:, None]])
                    obs = gain(X2, y, bif)
                    nul = np.array([gain(X2, permuter(y, cahier, rng), bif) for _ in range(200)])
                    det += (1 + (nul >= obs).sum()) / 201 < 0.025
                puissance[f"{p1}/{p0}"] = det / 40
            r["puissance"] = puissance
        res[trait] = r
        print(trait, r, flush=True)
    yL = np.array([int(meta[f].get("L") == "B") for f in fol])
    res["controle_langue_currier"] = tester(X, yL, bif, dict(toutes_pages=np.zeros(len(fol))), rng, 500)
    res["controle_langue_currier"]["pages_B"] = int(yL.sum())
    print("langue", res["controle_langue_currier"])
    json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
