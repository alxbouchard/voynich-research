#!/usr/bin/env python3
"""Énumérations, tables et listes à formules : trois mesures. usage : listes.py dossier_travail sortie.json"""
import collections, json, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
from commun import lire_ivtff, normaliser


def romain(n):
    if n == 0: return "n"
    out = ""
    for v, s in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v: out += s; n -= v
    return out


def table_fabriquee():
    mois = "ianuarius februarius martius aprilis maius iunius iulius augustus september october nouember december".split()
    pages = []; jour = 0
    for an in range(4):
        for m in range(12):
            lignes = []
            for q in range(1, 31):
                lon = jour * 0.98565; deg = int(lon) % 30; minu = int((lon - int(lon)) * 60); lune = int(jour % 29.53) + 1
                lignes.append([romain(q), mois[m], romain(deg), romain(minu), romain(lune)]); jour += 1
            pages.append(lignes)
    return pages


def chaines(pages, r, n=500):
    def stat(pp):
        P = [(p[i][0], p[i + 1][0]) for p in pp for i in range(len(p) - 1) if p[i] and p[i + 1] and p[i][0] and p[i + 1][0]]
        c = collections.Counter(P); return sum(1 for x in P if c[x] >= 2) / max(1, len(P)), len(P)
    obs, np_ = stat(pages); nul = []
    for _ in range(n):
        nul.append(stat([r.sample(p, len(p)) for p in pages])[0])
    m = sum(nul) / n
    return dict(paires=np_, observe=round(obs, 4), hasard=round(m, 4), rapport=round(obs / m, 2) if m else None, p=round((1 + sum(x >= obs for x in nul)) / (n + 1), 4))


def vertical(pages, r, n=500):
    def stat(pp):
        return sum(1 for p in pp for i in range(len(p) - 1) for j in range(min(5, len(p[i]), len(p[i + 1]))) if p[i][j] and p[i][j] == p[i + 1][j])
    obs = stat(pages); nul = []
    for _ in range(n):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]; r.shuffle(mots); it = iter(mots); mp.append([[next(it) for _ in l] for l in p])
        nul.append(stat(mp))
    m = sum(nul) / n
    return dict(observe=obs, hasard=round(m, 2), rapport=round(obs / m, 2) if m else None, p=round((1 + sum(x >= obs for x in nul)) / (n + 1), 4))


def suites(pages, r, n=200):
    def stat(pp):
        seqs = [[w for l in p for w in l if w] for p in pp]
        c = collections.Counter(tuple(s[i:i + 3]) for s in seqs for i in range(len(s) - 2))
        tot = sum(len(s) for s in seqs); pris = 0
        for s in seqs:
            m = [False] * len(s)
            for i in range(len(s) - 2):
                if c[tuple(s[i:i + 3])] >= 2: m[i] = m[i + 1] = m[i + 2] = True
            pris += sum(m)
        return pris / tot
    obs = stat(pages); nul = []
    for _ in range(n):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]; r.shuffle(mots); mp.append([mots])
        nul.append(stat(mp))
    m = sum(nul) / n
    return dict(observe=round(obs, 4), hasard=round(m, 4), rapport=round(obs / m, 2) if m else None, p=round((1 + sum(x >= obs for x in nul)) / (n + 1), 4))


def mesurer(pages):
    r = random.Random(20261218)
    pages = [[l for l in p if l] for p in pages]; pages = [p for p in pages if len(p) >= 2]
    return dict(mots=sum(len(l) for p in pages for l in p), lignes=sum(len(p) for p in pages),
                chaines_debuts_de_ligne=chaines(pages, r), alignement_vertical=vertical(pages, r), suites_repetees=suites(pages, r))


def prose(chemin, n=9000, par_ligne=9, par_page=30, sauter=400):
    m = [w for w in map(normaliser, open(chemin, encoding="utf-8", errors="ignore").read().split()) if w][sauter:sauter + n]
    l = [m[i:i + par_ligne] for i in range(0, len(m), par_ligne)]
    return [l[i:i + par_page] for i in range(0, len(l), par_page)]


def main():
    T, sortie = sys.argv[1:3]; S = {}
    S["table_fabriquee"] = table_fabriquee()
    S["liste_caton"] = prose(os.path.join(T, "dl/lat/cato_cato.agri.txt"))
    S["liste_columelle12"] = prose(os.path.join(T, "dl/lat/columella_columella.rr12.txt"))
    S["prose_pline16"] = prose(os.path.join(RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), sauter=0)
    tl = [l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    S["generateur_timm"] = [tl[i:i + 30] for i in range(0, len(tl), 30)]
    for tr, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pages = lire_ivtff(os.path.join(RACINE, "voynich_20261028/data", f))
        for L in "AB": S[f"voynich_{tr}_{L}"] = [p["lignes"] for p in pages if p["langue"] == L]
    res = {}
    for k, v in S.items():
        res[k] = mesurer(v); json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
        x = res[k]; print(k, x["mots"], "| chaînes", x["chaines_debuts_de_ligne"]["rapport"], x["chaines_debuts_de_ligne"]["p"],
                          "| vertical", x["alignement_vertical"]["rapport"], x["alignement_vertical"]["p"],
                          "| suites", x["suites_repetees"]["observe"], x["suites_repetees"]["rapport"], x["suites_repetees"]["p"], flush=True)


if __name__ == "__main__":
    main()
