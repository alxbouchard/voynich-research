#!/usr/bin/env python3
"""Étude 179. Calculs choisis après avoir vu la réponse : essayer de la casser, puis la comprendre. Ils ne prouvent rien.

    python3 -B apres_coup.py --recueils DOSSIER    écrit APRES_COUP.json (environ deux minutes sur quatre cœurs)
"""
import builtins, importlib.util, json, math, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("page_tournee", os.path.join(ICI, "page_tournee.py"))
P = importlib.util.module_from_spec(s); sys.modules["page_tournee"] = P; s.loader.exec_module(P)
A, TEXTES = P.A, tuple(P.R.FICHIERS)
GROUPES = {**P.GROUPES, **{n: (g,) for g, n in P.NOMS.items()}}
CONFONDUS = {"a": "o", "sh": "ch", "s": "r", "t": "k", "p": "k", "f": "k", "cth": "ckh", "cph": "ckh", "cfh": "ckh", "g": "m"}
LIVRES = [(n, True) for n in ("Macer", "Pline", "recettes de Munich")] + [("à chaque page", 1), ("à chaque page", .7), ("moitié page, moitié feuillet", 1),
                                                                      ("à chaque feuillet", 1), ("peu à peu", 1), ("recopie sur la page", 1)]


def reunir(D, l):
    """Les scribes réunis, comme dans l'épreuve, sans les feuilles qui n'ont aucune pesée."""
    D = {g: {f: t for f, t in D[g].items() if t[4]} for g in l}
    return A.ensemble({g: S for g, S in D.items() if S})


def trois(r, d):
    return [math.exp(r), math.exp(r - d), math.exp(r + d)]


def marge(f, *S):
    """f appliquée aux totaux de plusieurs balances, et sa marge : la même feuille est retirée partout à la fois."""
    F = sorted({k for s in S for k in s}, key=str); n = len(F)
    v = lambda sans=None: f(*([sum(t[i] for k, t in s.items() if k != sans) for i in range(5)] for s in S))
    J = [v(k) for k in F]; m = sum(J) / n
    return v(), A.T95[min(n, len(A.T95)) - 1] * math.sqrt((n - 1) / n * sum((j - m) ** 2 for j in J))


def feuillets(Q, couples=None, cadran="principal"):
    return {g: P.peser(couples(p) if couples else P.feuillets(p)[0], list(p.values()), *P.CADRANS[cadran]) for g, p in Q.items()}


def rapports(D, noms=("plantes", "sans plante", "scribe 1, plantes")):
    return {n: trois(*A.sans_une(A.rapport, reunir(D, GROUPES[n]))) for n in noms}


def distances(Q, de, a):
    """La même balance, limitée à certaines distances."""
    P.range = lambda *x: builtins.range(max(1, de), min(x[1], a + 1)) if len(x) == 2 and x[0] == 1 else builtins.range(*x)
    D = feuillets(Q); del P.range
    return rapports(D)


def casser(nom):
    Q = P.pages(nom); D = feuillets(Q); r = {}
    face = lambda i, l: trois(*A.sans_une(lambda t: math.log(t[i] / t[i + 1]), reunir(D, l)))
    r["chaque face, avec sa marge"] = {n: {"même face": face(0, l), "autre face": face(2, l)} for n, l in GROUPES.items()}
    r["feuillets qui penchent vers la même face"] = {}
    for g, p in Q.items():
        un = [t for c in P.feuillets(p)[0] for t in P.peser([c], list(p.values()), *P.CADRANS["principal"]).values() if t[4]]
        r["feuillets qui penchent vers la même face"][P.NOMS[g]] = [sum(A.rapport(t) > 0 for t in un), len(un)]
    r["sans une feuille pliée, du plus petit au plus grand rapport"] = {}
    for n in ("plantes", "sans plante", "scribe 1, plantes"):
        S = reunir(D, GROUPES[n]); v = [A.rapport([sum(t[i] for k, t in S.items() if k != f) for i in range(5)]) for f in S]
        r["sans une feuille pliée, du plus petit au plus grand rapport"][n] = [math.exp(min(v)), math.exp(max(v))]
    r["à ces distances"] = {"%d à %d lignes" % d: distances(Q, *d) for d in ((1, 4), (5, 8), (9, 14))}
    coupe = {q: feuillets(Q, lambda p, c=c: P.coupees(p, c)) for q, c in (("au milieu", False), ("à un paragraphe", True))}
    ecart = lambda n, C: trois(*marge(lambda a, b: A.rapport(a) - A.rapport(b), reunir(D, GROUPES[n]), reunir(C, GROUPES[n])))
    r["feuillet comparé à une page coupée"] = {n: {q: ecart(n, C) for q, C in coupe.items()} for n in ("plantes", "sans plante", "scribe 1, plantes")}
    (a, da), (b, db) = (A.sans_une(A.rapport, D[g]) for g in (("1", "H"), ("2", "H")))
    r["plantes : scribe 1 comparé au scribe 2"] = trois(a - b, math.hypot(da, db))
    r["mots battus, place exacte dans la ligne"] = {}
    v = [rapports(battus(Q, "%s %d" % (nom, k))) for k in range(20)]
    for n in v[0]:
        r["mots battus, place exacte dans la ligne"][n] = {"rapport moyen de 20": sum(x[n][0] for x in v) / 20, "le plus grand": max(x[n][0] for x in v)}
    for p in (pg for q in Q.values() for pg in q.values()):
        for x in p:
            x["mots"] = [tuple(CONFONDUS.get(c, c) for c in w) for w in x["mots"]]
    r["signes faciles à confondre réunis"] = rapports(feuillets(Q)); r["autres hauteurs"] = {}
    for h in (1, 4, 6, 12, 16):
        P.HAUTEURS = h; r["autres hauteurs"][str(h)] = rapports(feuillets(P.pages(nom)))
    P.HAUTEURS = 1; Q = P.pages(nom)
    r["repère pris dans le même cahier"] = {P.NOMS[g]: meme_cahier(Q[g]) for g in (("1", "H"), ("3", "S"))}
    return nom, r


def meme_cahier(p):
    """Le repère vient des autres feuilles du même cahier, à la même place dans le paragraphe (trop peu de lignes pour garder aussi la hauteur)."""
    C, S = defaultdict(list), {}
    for pg in p.values():
        C[pg[0]["feuille"][0]].append(pg)
    for q, l in C.items():
        f = [c for c in P.feuillets(p)[0] if c[0][0]["feuille"][0] == q]
        if f and len({pg[0]["feuille"] for pg in l}) > 1:
            S.update({k: t for k, t in P.peser(f, l, *P.CADRANS["principal"]).items() if t[4]})
    face = lambda i: trois(*A.sans_une(lambda t: math.log(t[i] / t[i + 1]), S))
    return {"feuilles": len(S), "même face": face(0), "autre face": face(2), "rapport": trois(*A.sans_une(A.rapport, S))}


def fragile(_):
    """Les réponses de l'épreuve tiennent-elles quand on retire une feuille pliée ?"""
    S = {n: {c: feuillets(Q, cadran=c) for c in P.CADRANS} for n, Q in ((n, P.pages(n)) for n in TEXTES)}; r = {q: Counter() for q in P.GROUPES}
    r["la part qui s'arrête, avec ou sans plante"] = Counter(); r["plantes, les habitudes changent"] = Counter()
    for g, f in [(g, f) for g, x in S["ZL"]["principal"].items() for f, t in x.items() if t[4]]:
        sans = lambda x, h: {k: t for k, t in x.items() if (h, k) != (g, f)}
        J = [{q: P.juger({c: A.ensemble({h: sans(S[n][c][h], h) for h in l}) for c in P.CADRANS}) for q, l in P.GROUPES.items()} for n in TEXTES]
        r["la part qui s'arrête, avec ou sans plante"][P.comparer(*((j["plantes"], j["sans plante"]) for j in J))[0]] += 1
        for q, l in P.GROUPES.items():
            r[q][P.reponse(*(j[q] for j in J))["réponse"]] += g in l
        r["plantes, les habitudes changent"][str(P.reponse(*(j["plantes"] for j in J))["les habitudes changent"])] += g[1] == "H"
    return "une feuille pliée retirée : combien de fois chaque réponse", {q: {k: v for k, v in c.items() if v} for q, c in r.items()}


def battus(Q, graine):
    """Les vrais mots changent de page au hasard, mais gardent leur rang depuis le début et depuis la fin de la ligne : la mise en page ne change pas."""
    D = {}
    for g, p in Q.items():
        alea = random.Random("179 battus %s %s" % (graine, g)); pots = defaultdict(list); F, S = P.feuillets(p)
        ou = lambda x, j: (x["place"], min(j, 4), min(x["n"] - 1 - j, 4))
        for x in (x for pg in p.values() for x in pg):
            for j, w in zip(x["ok"], x["mots"]):
                pots[ou(x, j)].append(w)
        for l in pots.values():
            alea.shuffle(l)
        l = [[dict(x, mots=[pots[ou(x, j)].pop() for j in x["ok"]]) for x in pg] for pg in [pg for c in F for pg in c] + S]
        D[g] = P.peser(list(zip(l[:2 * len(F):2], l[1:2 * len(F):2])), l, *P.CADRANS["principal"])
    return D


def preparer(dossier):
    """Les mêmes livres et textes simulés que dans les essais, dans les seules pages de plantes."""
    P.preparer(dossier); P._D["pages"] = {n: {g: p for g, p in q.items() if g[1] == "H"} for n, q in P._D["pages"].items()}
    P.GROUPES = {"plantes": P.GROUPES["plantes"]}


def livre(t):
    j = P.essai(t)[1]["plantes"]
    return t[:2], j["rapport"][0], j["cadran des mots"][0], j["cadran des habitudes"][0]


if __name__ == "__main__":
    with open(os.path.join(ICI, "RESULTAT.json"), encoding="utf-8") as f:
        lui = json.load(f)
    baisse, mots = min(lui[n]["plantes"]["rapport"][0] for n in TEXTES), max(lui[n]["plantes"]["cadran des mots"][2] for n in TEXTES)
    r, L = {}, defaultdict(list)
    with Pool(3) as p:
        reste = p.apply_async(fragile, (0,)); r.update(p.map(casser, TEXTES)); r.update([reste.get()])
    with Pool(initializer=preparer, initargs=(sys.argv[sys.argv.index("--recueils") + 1],)) as p:
        for q, *v in p.imap(livre, [(n, c, k) for n, c in LIVRES for k in range(P.LIVRES)], chunksize=4):
            L[q].append(v)
    r["ce qui change, dans les pages de plantes"] = {"baisse au moins égale à": baisse, "mots, au plus": mots, "sur 40 textes": {}}
    for (n, c), l in L.items():
        g = [x for x in l if x[0] >= baisse]
        r["ce qui change, dans les pages de plantes"]["sur 40 textes"][n + (", un chapitre par page" if c is True else ", plus faible" if c < 1 else "")] = {
            "baissent autant": len(g), "et leurs mots changent aussi peu": sum(x[1] <= mots for x in g)}
    with open(os.path.join(ICI, "APRES_COUP.json"), "w", encoding="utf-8") as f:
        json.dump(A.arrondi(r), f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps(A.arrondi(r), ensure_ascii=False, indent=1))
