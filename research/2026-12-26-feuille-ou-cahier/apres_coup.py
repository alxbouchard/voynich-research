#!/usr/bin/env python3
"""Étude 180. Calculs choisis après avoir vu la réponse : essayer de la casser, puis la comprendre. Ils ne prouvent rien.

    python3 -B apres_coup.py    écrit APRES_COUP.json (moins d'une minute sur quatre cœurs)

CASSER : retirer une feuille à la fois, retirer le scribe 1, confondre les signes qu'un lecteur peut prendre l'un pour l'autre.
COMPRENDRE : six autres balances, avec les mêmes pesées. Les voisins ressemblent-ils plus au feuillet que l'autre moitié de leur propre feuille ? Que le
reste du cahier ? Deux pages qui se font face, plus que les autres ? Et dans la feuille, deux pages du même côté, plus que deux pages dos à dos ?
Des livres simulés, 40 par façon d'écrire, disent à quoi s'attendre.
"""
import importlib.util, json, math, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("feuille_ou_cahier", os.path.join(ICI, "feuille_ou_cahier.py"))
E = importlib.util.module_from_spec(s); sys.modules["feuille_ou_cahier"] = E; s.loader.exec_module(E)
CONFONDUS = {"a": "o", "sh": "ch", "s": "r", "t": "k", "p": "k", "f": "k", "cth": "ckh", "cph": "ckh", "cfh": "ckh", "g": "m"}         # étude 179
FACONS = [(E.FEUILLE, None), (E.LIVRET, "moyenne"), (E.SUITE, "moyenne"), (E.PLAT, "moyenne"), (E.CAHIER, "moyenne"), (E.MELANGE, "moyenne"),
          ("habitudes fixes", None)]
BALANCES = ("voisins, contre l'autre moitié de leur feuille", "voisins, contre le reste du cahier", "pages qui se font face, contre l'autre page du voisin",
            "même côté de la feuille, contre dos à dos", "la même, pages du dedans", "la même, pages du dehors")
SERIES = [(b, b, tuple(E.NOMS)) for b in BALANCES] + [(BALANCES[0] + ", " + s, BALANCES[0], l) for s, l in E.GROUPES.items() if len(l) < len(E.NOMS)]
AUTRES = tuple(g for g in E.NOMS if g != ("1", "H"))


def unites(F, balance):
    """Comme dans l'épreuve : (pages pesées, premières compagnes, secondes compagnes, pages du même feuillet)."""
    f = {k: l[0][0]["feuille"] for k, l in F.items()}; dos = lambda pg: pg[0]["page"][-1]; pages = lambda q: [b for j in q for b in F[j]]; r = []
    moitie = {k: next((j for j in F if j != k and f[j] == f[k]), None) for k in F}; i = BALANCES.index(balance)
    for k in F:
        v = [j for j in (k - 1, k + 1) if j in F and f[j][0] == f[k][0] and f[j] != f[k]]; m = moitie[k]
        if not m or abs(m - k) == 1:
            continue                                                         # le milieu du cahier n'est pas pesé, comme dans l'épreuve
        if i == 0:
            r.append((F[k], pages(j for j in v if moitie[j]), pages(moitie[j] for j in v if moitie[j]), F[k]))
        elif i == 1:
            r.append((F[k], pages(v), pages(j for j in F if f[j][0] == f[k][0] and f[j] not in {f[k], *(f[n] for n in v)}), F[k]))
        for a in F[k] if i > 1 else ():
            l = [j for j in v if (j > k) == (dos(a) == "v")] if i == 2 else [m] if i == 3 or ((k < m) == (dos(a) == "v")) == (i == 4) else []
            r.append(([a], [b for b in pages(l) if dos(b) != dos(a)], [b for b in pages(l) if dos(b) == dos(a)], F[k]))
    return [u for u in r if u[1] and u[2]]


def comprendre(D):
    """Pour chaque balance, cadran principal, tous les scribes réunis : les deux ressemblances et leur rapport, avec les marges. La première balance est
    donnée aussi pour chaque scribe."""
    F = {g: E.feuillets(P) for g, P in D.items()}; C = {g: E.compter(P, 2) for g, P in D.items()}; r = {}
    trois = lambda x, d: [math.exp(v) for v in (x, x - d, x + d)]
    for nom, b, l in SERIES:
        U = {g: unites(F[g], b) for g in l}; S = E.reunir({g: E.peser(C[g], U[g], .5) for g in l if U[g]})
        r[nom] = {"pesées": sum(t[6] for t in S.values()), "feuilles": len(S), **{n: trois(*E.marge(h, S)) for n, h in (
            ("première", lambda t: math.log(t[0] / t[1])), ("seconde", lambda t: math.log(t[2] / t[3])),
            ("rapport", lambda t: math.log(t[0] * t[3] / (t[1] * t[2]))))}}
    return r


def casser(D):
    """L'épreuve elle-même, sans une feuille, sans le scribe 1, puis en confondant des signes."""
    P = lambda D, l=tuple(E.NOMS): {c: E.reunir({g: E.peser(E.compter(D[g], n), E.unites(E.feuillets(D[g])), p) for g in l}) for c, (n, p) in E.CADRANS.items()}
    S = P(D); lr = lambda t: math.log(t[0] * t[3] / (t[1] * t[2])); sans = {}
    for f in S["principal"]:
        j = E.juger({c: {k: t for k, t in S[c].items() if k != f} for c in S})
        sans["scribe %s, feuille %s" % (f[0][0], f[1])] = [*j["rapport"], j["pli"][0] - j["pli"][1]]
    Z = {g: {q: [dict(x, mots=[tuple(CONFONDUS.get(a, a) for a in w) for w in x["mots"]]) for x in pg] for q, pg in Q.items()} for g, Q in D.items()}
    return {"feuilles qui penchent vers l'autre moitié": [sum(lr(t) > 0 for t in S["principal"].values()), len(S["principal"])],
            "sans une feuille : rapport et marges, puis bas de la marge du pli": sans, "sans le scribe 1": E.juger(P(D, AUTRES)),
            "signes confondus": E.juger(P(Z)), "signes confondus, scribe 1": E.juger(P(Z, (("1", "H"),)))}


def essai(t):
    facon, allure, k = t; alea = random.Random("après coup %d %s" % (E.GRAINE, t))
    return t, comprendre({g: E.main_inventee(P, g, E._D["mains"][g], facon, allure, alea) for g, P in E._D["pages"]["ZL"].items()})


def main():
    r = {n: {"casser": casser(D), "comprendre": comprendre(D)} for n, D in ((n, E.B.pages(n)) for n in E.R.FICHIERS)}; v = defaultdict(list)
    with Pool(initializer=E.preparer, initargs=(None,)) as p:
        for (f, a, _), j in p.imap(essai, [(f, a, k) for f, a in FACONS for k in range(E.LIVRES)], chunksize=4):
            v[f + (", allure " + a if a else "")].append(j)
    resume = lambda l: {"première": sum(j["première"][0] for j in l) / len(l), "seconde": sum(j["seconde"][0] for j in l) / len(l),
                        "rapport, du plus petit au plus grand": [f(j["rapport"][0] for j in l) for f in (min, max)],
                        "sûrement plus": sum(j["rapport"][1] > 1 for j in l), "sûrement moins": sum(j["rapport"][2] < 1 for j in l)}
    r["livres simulés"] = {b: {f: resume([j[b] for j in l]) for f, l in v.items()} for b, *_ in SERIES}
    return E.A.arrondi(r)


if __name__ == "__main__":
    r = main()
    with open(os.path.join(ICI, "APRES_COUP.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print("APRES_COUP.json écrit")
