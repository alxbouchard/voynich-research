#!/usr/bin/env python3
"""Mesures qu'une substitution mot à mot ne peut pas améliorer : ordre des mots, ressemblance des voisins, début de ligne.

Chaque source est tronquée à environ 9 000 mots pour que les estimations soient comparables.

usage : mesures.py dossier_travail sortie.json
"""
import collections, json, math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, ICI)
from commun import lire_ivtff, normaliser

N_MEL = 10


def info_mutuelle(paires):
    n = len(paires); ab = collections.Counter(paires)
    a = collections.Counter(x for x, _ in paires); b = collections.Counter(y for _, y in paires)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def lev(a, b):
    if a == b: return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def ressemblance(paires):
    return sum(1 - lev(a, b) / max(len(a), len(b)) for a, b in paires) / len(paires)


def paires_de(blocs):
    return [(b[i], b[i + 1]) for b in blocs for i in range(len(b) - 1) if b[i] and b[i + 1]]


def js(p, q):
    cles = set(p) | set(q); sp = sum(p.values()); sq = sum(q.values()); d = 0
    for k in cles:
        a = p[k] / sp; b = q[k] / sq; m = (a + b) / 2
        if a: d += a / 2 * math.log2(a / m)
        if b: d += b / 2 * math.log2(b / m)
    return d


def debut_ligne(pages):
    prem = collections.Counter(l[0][0] for p in pages for l in p if l and l[0])
    autres = collections.Counter(w[0] for p in pages for l in p for w in l[1:] if w)
    return js(prem, autres)


def mesurer(pages, lignes_reelles):
    """pages : liste de pages, chacune liste de lignes, chacune liste de mots."""
    r = random.Random(7)
    blocs = [[w for l in p for w in l] for p in pages]
    P = paires_de(blocs)
    im, rs, dl, reps = [], [], [], []
    for _ in range(N_MEL):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]; r.shuffle(mots)
            it = iter(mots); mp.append([[next(it) for _ in l] for l in p])
        Q = paires_de([[w for l in p for w in l] for p in mp])
        im.append(info_mutuelle(Q)); rs.append(ressemblance(Q)); dl.append(debut_ligne(mp))
        reps.append(sum(a == b for a, b in Q) / len(Q))
    moy = lambda v: sum(v) / len(v)
    o = dict(mots=sum(len(b) for b in blocs), types=len({w for b in blocs for w in b if w}),
             ordre_bits=round(info_mutuelle(P) - moy(im), 4),
             ressemblance_voisins=round(ressemblance(P) - moy(rs), 4))
    rep = lambda Q: sum(a == b for a, b in Q) / len(Q)
    o["repetition_immediate"] = round(rep(P), 4)
    o["repetition_attendue"] = round(moy(reps), 4)
    if lignes_reelles:
        o["debut_de_ligne_bits"] = round(debut_ligne(pages) - moy(dl), 4)
    return o


def paginer(lignes, n=30):
    return [lignes[i:i + n] for i in range(0, len(lignes), n)]


def main():
    T, sortie = sys.argv[1:3]
    S = {}
    pline = [[normaliser(w) for w in l.split()] for l in open(os.path.join(RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    S["latin_pline16"] = (paginer([[w for w in l if w] for l in pline if any(l)]), False)
    dante = open(os.path.join(RACINE, "voynich_phase2/data/dante.txt"), encoding="utf-8").read().split()[20000:55000]
    dante = [w for w in map(normaliser, dante) if w]
    S["italien_dante"] = (paginer([dante[i:i + 9] for i in range(0, len(dante), 9)]), False)
    for nom, f in (("naibbe_pline16", os.path.join(RACINE, "voynich_20261028/controls/generated/naibbe_ciphertext.txt")),
                   ("naibbe_dante", os.path.join(T, "naibbe_dante_fin.txt"))):
        S[nom] = (paginer([l.split() for l in open(f) if l.strip()]), False)
    S["timm"] = (paginer([l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]), True)
    pages = lire_ivtff(os.path.join(RACINE, "voynich_20261028/data/ZL3b-n.txt"))
    for L in "AB":
        S["voynich_ZL_" + L] = ([p["lignes"] for p in pages if p["langue"] == L], True)
    def tronquer(pages, n=9000):
        out, t = [], 0
        for p in pages:
            if t >= n: break
            out.append(p); t += sum(len(l) for l in p)
        return out
    res = {k: mesurer(tronquer(v[0]), v[1]) for k, v in S.items()}
    json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
    for k, v in res.items(): print(k, v)


if __name__ == "__main__":
    main()
