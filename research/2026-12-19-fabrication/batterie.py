#!/usr/bin/env python3
"""Batterie de mesures sur un texte donné comme pages -> lignes -> mots. Aucune ne suppose un sens.
usage : batterie.py sortie.json   (calcule Voynich, générateur de Timm et Pline)"""
import collections, json, math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
from commun import lire_ivtff, normaliser
N_MEL = 30


def lev(a, b):
    if a == b: return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def js(p, q):
    sp, sq = sum(p.values()), sum(q.values()); d = 0
    for k in set(p) | set(q):
        a, b = p[k] / sp, q[k] / sq; m = (a + b) / 2
        if a: d += a / 2 * math.log2(a / m)
        if b: d += b / 2 * math.log2(b / m)
    return d


def melanger(pages, r):
    out = []
    for p in pages:
        mots = [w for l in p for w in l]; r.shuffle(mots); it = iter(mots); out.append([[next(it) for _ in l] for l in p])
    return out


def brutes(pages):
    """Mesures qui se comparent à un mélange des mots dans chaque page."""
    paires = [(l[i], l[i + 1]) for p in pages for l in p for i in range(len(l) - 1)]
    d = {}
    d["repetition"] = sum(a == b for a, b in paires)
    d["ressemblance"] = sum(1 - lev(a, b) / max(len(a), len(b)) for a, b in paires) / len(paires)
    d["debut_ligne"] = js(collections.Counter(l[0][0] for p in pages for l in p), collections.Counter(w[0] for p in pages for l in p for w in l[1:]))
    d["fin_ligne"] = js(collections.Counter(l[-1][-1] for p in pages for l in p if len(l) > 1), collections.Counter(w[-1] for p in pages for l in p for w in l[:-1]))
    d["vertical"] = sum(1 for p in pages for i in range(len(p) - 1) for j in range(min(5, len(p[i]), len(p[i + 1]))) if p[i][j] == p[i + 1][j])
    seqs = [[w for l in p for w in l] for p in pages]
    c = collections.Counter(tuple(s[i:i + 3]) for s in seqs for i in range(len(s) - 2)); pris = 0
    for s in seqs:
        m = [False] * len(s)
        for i in range(len(s) - 2):
            if c[tuple(s[i:i + 3])] >= 2: m[i] = m[i + 1] = m[i + 2] = True
        pris += sum(m)
    d["suites"] = pris / sum(len(s) for s in seqs)
    return d, paires


def sens(paires, r):
    c = collections.Counter((a, b) for a, b in paires if a != b)
    couples = {tuple(sorted(k)) for k in c}; g = [k for k in couples if c[k] + c[(k[1], k[0])] >= 5]
    tot = sum(c[k] + c[(k[1], k[0])] for k in g)
    if not tot: return 0.0
    ind = sum(abs(c[k] - c[(k[1], k[0])]) for k in g) / tot; ns = [c[k] + c[(k[1], k[0])] for k in g]; t = []
    for _ in range(300):
        t.append(sum(abs(2 * sum(r.random() < 0.5 for _ in range(n)) - n) for n in ns) / tot)
    return ind - sum(t) / len(t)


def mesurer(pages, graine=1):
    r = random.Random(graine)
    pages = [[[w for w in l if w] for l in p] for p in pages]; pages = [[l for l in p if l] for p in pages]; pages = [p for p in pages if len(p) >= 2]
    obs, paires = brutes(pages); nul = collections.defaultdict(float)
    for _ in range(N_MEL):
        b, _p = brutes(melanger(pages, r))
        for k, v in b.items(): nul[k] += v / N_MEL
    mots = [w for p in pages for l in p for w in l]; c = collections.Counter(mots)
    car = collections.Counter(); bi = collections.Counter()
    for w in mots:
        s = "^" + w
        for i in range(1, len(s)): bi[s[i - 1], s[i]] += 1; car[s[i - 1]] += 1
    h2 = -sum(n / sum(bi.values()) * math.log2(n / car[a]) for (a, b), n in bi.items())
    return {
        "mots": len(mots),
        "repetition_immediate_rapport": round(obs["repetition"] / nul["repetition"], 3),
        "ressemblance_voisins_ecart": round(obs["ressemblance"] - nul["ressemblance"], 4),
        "debut_de_ligne_bits": round(obs["debut_ligne"] - nul["debut_ligne"], 4),
        "fin_de_ligne_bits": round(obs["fin_ligne"] - nul["fin_ligne"], 4),
        "alignement_vertical_rapport": round(obs["vertical"] / nul["vertical"], 3),
        "suites_repetees_rapport": round(obs["suites"] / nul["suites"], 3),
        "sens_ordre_des_mots_ecart": round(sens(paires, r), 4),
        "types_par_mot": round(len(c) / len(mots), 4),
        "part_mots_uniques": round(sum(1 for v in c.values() if v == 1) / len(c), 4),
        "longueur_moyenne": round(sum(map(len, mots)) / len(mots), 3),
        "entropie_signe_suivant_bits": round(h2, 3),
    }


def voynich(tr, L):
    f = dict(ZL="ZL3b-n.txt", IT="IT2a-n.txt")[tr]
    return [p["lignes"] for p in lire_ivtff(os.path.join(RACINE, "voynich_20261028/data", f)) if p["langue"] == L]


if __name__ == "__main__":
    res = {}
    for tr in ("ZL", "IT"):
        for L in "AB": res[f"voynich_{tr}_{L}"] = mesurer(voynich(tr, L))
    tl = [l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    res["generateur_timm"] = mesurer([tl[i:i + 30] for i in range(0, len(tl), 30)])
    pl = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    pl = [l for l in pl if l]; res["latin_pline16"] = mesurer([pl[i:i + 30] for i in range(0, len(pl), 30)])
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    cles = [k for k in res["voynich_ZL_A"] if k != "mots"]
    print("mesure".ljust(34), *[k[-9:].rjust(10) for k in res])
    for m in cles: print(m.ljust(34), *[str(res[k][m]).rjust(10) for k in res])
