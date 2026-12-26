#!/usr/bin/env python3
"""Exploratoire. D'où vient la dépendance entre mots voisins, mesurée sur des pages tenues à part ?
Reprend exactement la mesure de ../2027-01-02-signes-interchangeables/fusion.py (gain prédictif,
lissage de Witten-Bell, moins le même gain sur des mots mélangés dans chaque page) et la décompose :
F (mesure de l'étude), J1 et J2 (seule fin du mot précédent, 1 ou 2 caractères), H1 et H2 (mot entier par-dessus).
usage : python3 -B decomposition.py DECOMPOSITION.json [rapide]"""
import collections, json, math, os, random, sys, time

ICI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(ICI, "../.."))
FAB = os.path.join(REPO, "research/2026-12-19-fabrication")
sys.path.insert(0, FAB)
_a = sys.argv; sys.argv = [sys.argv[0]]; os.environ.setdefault("SECTION", "A")
import batterie as B          # noqa: E402  (insère aussi message-ou-generateur dans sys.path)
import fabriquer4 as F4       # noqa: E402
import fabriquer3 as F3       # noqa: E402
sys.argv = _a
from commun import normaliser  # noqa: E402

N_MEL = 5          # mélanges pour la référence, comme fusion.py
N_PART = 4         # partitions aléatoires supplémentaires des pages (question 1)
MODELES = ("F", "J1", "J2", "H1", "H2")


def un_pres(a, b):
    """0 si identiques, 1 si à une opération près (caractères), 2 sinon."""
    if a == b: return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > 1: return 2
    if la == lb: return 1 if sum(x != y for x, y in zip(a, b)) == 1 else 2
    if la > lb: a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]: i += 1
    return 1 if a[i:] == b[i + 1:] else 2


def table(c):
    return (c, sum(c.values()), len(c)) if c else None


def wb(t, b, base):
    if t is None: return base
    c, tot, typ = t; lam = tot / (tot + typ)
    return lam * c.get(b, 0) / tot + (1 - lam) * base


def apprendre(train):
    uni = collections.Counter(); suiv = collections.defaultdict(collections.Counter)
    fin = {k: collections.defaultdict(collections.Counter) for k in (1, 2)}
    for p in train:
        for l in p:
            uni.update(l)
            for a, b in zip(l, l[1:]):
                suiv[a][b] += 1
                for k in (1, 2): fin[k][a[-k:]][b] += 1
    return (uni, sum(uni.values()), len(uni) + 1, {a: table(c) for a, c in suiv.items()},
            {k: {e: table(c) for e, c in fin[k].items()} for k in (1, 2)})


def gains(train, test, attribuer=False):
    uni, n, V, suiv, fin = apprendre(train)
    g = dict.fromkeys(MODELES, 0.0); k = 0
    par_classe = {m: [0.0, 0.0, 0.0] for m in ("F", "H2", "J2")}; n_classe = [0, 0, 0]
    for p in test:
        for l in p:
            for a, b in zip(l, l[1:]):
                pu = (uni.get(b, 0) + 1) / (n + V)
                ta = suiv.get(a)
                pj1 = wb(fin[1].get(a[-1:]), b, pu); pj2 = wb(fin[2].get(a[-2:]), b, pu)
                v = dict(F=wb(ta, b, pu), J1=pj1, J2=pj2, H1=wb(ta, b, pj1), H2=wb(ta, b, pj2))
                for m in MODELES: g[m] += math.log2(v[m] / pu)
                if attribuer:
                    c = un_pres(a, b); n_classe[c] += 1
                    for m in par_classe: par_classe[m][c] += math.log2(v[m] / pu)
                k += 1
    out = {m: g[m] / k for m in MODELES}
    if attribuer:
        out["classes"] = {m: [x / k for x in par_classe[m]] for m in par_classe}
        out["n_classes"] = n_classe
    return out, k


def deux_sens(pp, attribuer=False, idx=None):
    if idx is None: tr, te = pp[0::2], pp[1::2]
    else: tr, te = [pp[i] for i in idx[0]], [pp[i] for i in idx[1]]
    (x, kx), (y, ky) = gains(tr, te, attribuer), gains(te, tr, attribuer)
    out = {m: (x[m] + y[m]) / 2 for m in MODELES}
    if attribuer:
        out["classes"] = {m: [(u + v) / 2 for u, v in zip(x["classes"][m], y["classes"][m])] for m in x["classes"]}
        nc = [u + v for u, v in zip(x["n_classes"], y["n_classes"])]; out["part_paires"] = [c / sum(nc) for c in nc]
    return out


def melanger(pages, r):
    mp = []
    for p in pages:
        mots = [w for l in p for w in l]; r.shuffle(mots); it = iter(mots); mp.append([[next(it) for _ in l] for l in p])
    return mp


def etudier(pages, r, n_part):
    pages = [[[w for w in l if w] for l in p] for p in pages]; pages = [p for p in pages if any(p)]
    obs = deux_sens(pages, attribuer=True); nul = dict.fromkeys(MODELES, 0.0)
    for _ in range(N_MEL):
        z = deux_sens(melanger(pages, r))
        for m in MODELES: nul[m] += z[m] / N_MEL
    res = {m: round(obs[m] - nul[m], 4) for m in MODELES}
    res["nul"] = {m: round(nul[m], 4) for m in MODELES}
    res["classes_brutes"] = {m: [round(x, 4) for x in v] for m, v in obs["classes"].items()}
    res["part_paires_identiques_un_pres_autres"] = [round(x, 4) for x in obs["part_paires"]]
    res["mots"] = sum(len(l) for p in pages for l in p); res["pages"] = len(pages)
    # Question 1 : dispersion selon la partition des pages (mesure F seule, 2 mélanges)
    parts = []
    for _ in range(n_part):
        ix = list(range(len(pages))); r.shuffle(ix); h = len(ix) // 2; idx = (sorted(ix[:h]), sorted(ix[h:]))
        o = deux_sens(pages, idx=idx)["F"]
        z = sum(deux_sens(melanger(pages, r), idx=idx)["F"] for _ in range(2)) / 2
        parts.append(round(o - z, 4))
    res["F_partitions_aleatoires"] = parts
    return res


def textes(rapide):
    T = {}
    for tr in ("ZL", "IT"):
        for L in "AB": T[f"voynich_{tr}_{L}"] = B.voynich(tr, L)
    graines = (2001,) if rapide else (2001, 2002, 2003)
    for v in (6, 7):
        R = json.load(open(os.path.join(FAB, f"REGLAGES{v}_A.json")))
        for L in "AB":
            mep, reserve, V, marques = F4.section(L, R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(reserve))
            for g in graines: T[f"fabrique_v{v}_{L}_{g}"] = F4.fabriquer(mep, reserve, R, marques, g)
    tl = [l.split() for l in open(os.path.join(REPO, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    T["timm"] = [tl[i:i + 30] for i in range(0, len(tl), 30)]
    pl = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(REPO, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    pl = [l for l in pl if l]; T["latin_pline16"] = [pl[i:i + 30] for i in range(0, len(pl), 30)]
    nb = [l.split() for l in open(os.path.join(REPO, "voynich_20261028/controls/generated/naibbe_ciphertext.txt")) if l.strip()]
    T["naibbe_pline16"] = [nb[i:i + 10] for i in range(0, len(nb), 10)]
    return T


def main():
    rapide = len(sys.argv) > 2 and sys.argv[2] == "rapide"
    r = random.Random(20261221); res = {}; t0 = time.time()
    for nom, pages in textes(rapide).items():
        res[nom] = etudier(pages, r, 0 if rapide else N_PART)
        x = res[nom]
        print(f"{nom:24s} F={x['F']:.3f} J1={x['J1']:.3f} J2={x['J2']:.3f} H2={x['H2']:.3f} H2-J2={x['H2'] - x['J2']:+.3f} "
              f"parts={x['F_partitions_aleatoires']} paires(=,1,autres)={x['part_paires_identiques_un_pres_autres']} "
              f"[{time.time() - t0:.0f}s]", flush=True)
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
