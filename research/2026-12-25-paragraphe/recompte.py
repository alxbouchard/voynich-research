#!/usr/bin/env python3
"""Étude 178. Second programme : il relit lui-même les deux transcriptions et refait toutes les pesées, sans rien prendre à paragraphe.py.

    python3 -B recompte.py    comparé à RESULTAT.json

Il part de METHODS.md. Il compare les lignes mot à mot, morceau à morceau, au lieu de compter des morceaux ; il cherche les lignes lointaines dans un
index ; il calcule lui-même la loi de Student.
"""
import importlib.util, json, math, os, sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
SCRIBES, NOMS = "123", {"mots": (3, True), "habitudes": (2, False)}


def lecteur():
    """Le lecteur du second programme de l'étude 176, écrit sans regarder celui du premier."""
    s = importlib.util.spec_from_file_location("recompte_176", os.path.join(RACINE, "research", "2026-12-25-recette", "recompte.py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def student(n, seuil=.975):
    """Le nombre que la loi de Student à n degrés de liberté dépasse une fois sur quarante : intégrale par trapèzes, puis dichotomie."""
    c = math.exp(math.lgamma((n + 1) / 2) - math.lgamma(n / 2)) / math.sqrt(n * math.pi)
    def aire(x, pas=4000):
        f = [(1 + (x * i / pas) ** 2 / n) ** (-(n + 1) / 2) for i in range(pas + 1)]
        return .5 + c * x / pas * (sum(f) - (f[0] + f[-1]) / 2)
    bas, haut = 0., 50.
    while haut - bas > 1e-7:
        m = (bas + haut) / 2
        bas, haut = (m, haut) if aire(m) < seuil else (bas, m)
    return bas


class Ligne:
    def __init__(s, x):
        s.page, s.feuille, s.debut, s.suite, s.mots = x["page"], x["feuille"], x["debut"], x["suite"], []
        m, b = x["mots"], x["blancs"]
        for i, w in enumerate(m):
            if i in (0, len(m) - 1) or "|" in (b[i - 1], b[i]) or "?" in w:
                continue
            w = w[1:] if len(w) > 2 and w[0] == "q" and w[1] == "o" else w
            if len(w) >= 3:
                s.mots.append(["<"] + w + [">"])

    def couper(s, n):
        return [" ".join(w[i:i + n]) for w in s.mots for i in range(len(w) - n + 1)]


def ranger(L):
    """Pages, puis numéro de chaîne, numéro de paragraphe sûr, place dans le paragraphe, moitié du paragraphe."""
    P = defaultdict(list)
    for x in L:
        P[x["page"]].append(Ligne(x))
    for l in P.values():
        chaine = sur = 0
        for avant, x, apres in zip([None] + l, l, l[1:] + [None]):
            if x.debut:
                sur += 1
            if x.debut or avant is None or not x.suite:
                chaine += 1; membres = []
            membres.append(x); x.chaine, x.sur, x.freres = chaine, sur, membres
            x.place = 1 if x.debut else 3 if apres is None or apres.debut else 2
        for x in l:
            x.haut = x.freres.index(x) < math.ceil((len(x.freres) - 1) / 2) if len(x.freres) >= 6 else None
    return list(P.values())


def vrai(x, y):
    return "même" if x.chaine == y.chaine else "autre" if x.sur != y.sur else "?"


def temoin(x, y):
    return "?" if x.chaine != y.chaine or x.haut is None else "même" if x.haut == y.haut else "autre"


def pesees(P, n, rares, cote):
    """Liste des pesées : feuille, puis ressemblance vue et attendue avec la ligne du même paragraphe, vue et attendue avec l'autre."""
    index, nombre, total = defaultdict(lambda: defaultdict(int)), defaultdict(int), defaultdict(int)
    for l in P:
        for x in l:
            x.m = x.couper(n)
            for m in x.m:
                index[m][x.place, x.feuille] += 1; nombre[x.place, x.feuille] += 1; total[m] += 1
    poids = {m: 1 / k if rares else 1 for m, k in total.items()}
    def pareil(x, y):
        return sum(poids[a] for a in x.m for b in y.m if a == b)
    def lointain(x, place):
        vus = sum(poids[a] * k for a in x.m for (p, f), k in index[a].items() if p == place and f != x.feuille)
        return vus / max(1, sum(k for (p, f), k in nombre.items() if p == place and f != x.feuille))
    r = []
    for l in P:
        for i, x in enumerate(l):
            attendu = {}
            for d in range(1, 9):
                if i < d or i + d >= len(l):
                    break
                y, z = l[i - d], l[i + d]; c = cote(x, y), cote(x, z)
                if sorted(c) != ["autre", "même"] or not (x.m and y.m and z.m):
                    continue
                if c[0] == "autre":
                    y, z = z, y
                for v in (y, z):
                    if v.place not in attendu:
                        attendu[v.place] = lointain(x, v.place)
                a, b = len(y.m), len(z.m); s = a + b
                r.append((x.feuille, pareil(x, y) * b / s, a * b / s * attendu[y.place], pareil(x, z) * a / s, a * b / s * attendu[z.place]))
    return r


def bilan(mots, habitudes):
    """Mêmes nombres que « juger » dans l'autre programme."""
    F = sorted({x[0] for x in mots}); n = len(F); t = student(n - 1)
    def sommes(p, sans=None):
        return [math.fsum(x[i] for x in p if x[0] != sans) for i in (1, 2, 3, 4)]
    def marge(f):
        v = [f(sommes(mots, s), sommes(habitudes, s)) for s in F]; m = sum(v) / n
        return f(sommes(mots), sommes(habitudes)), t * math.sqrt((n - 1) / n * sum((x - m) ** 2 for x in v))
    log = lambda a: math.log(a[0] / a[1]) - math.log(a[2] / a[3])
    r, dr = marge(lambda a, b: log(a)); h, dh = marge(lambda a, b: log(b)); k, dk = marge(lambda a, b: log(b) - .3 * log(a))
    p, dp = marge(lambda a, b: a[2] / a[3] - 1 - .5 * (a[0] / a[1] - 1)); s = sommes(mots)
    return {"pesées": len(mots), "feuilles": n, "même paragraphe": s[0] / s[1], "autre paragraphe": s[2] / s[3], "rapport": math.exp(r),
            "de": math.exp(r - dr), "à": math.exp(r + dr), "habitudes": math.exp(h), "habitudes, de": math.exp(h - dh), "habitudes, à": math.exp(h + dh),
            "le paragraphe compte": r > dr, "plus de la moitié passe": p > dp, "moitié": [p, dp],
            "sorte": "habitudes" if k > dk else "mots" if k < -dk else "indécis", "sorte, nombre": [k, dk]}


def reunir(d):
    """Les scribes ensemble : chacun pèse selon son nombre de pesées."""
    r = []
    for h, p in d.items():
        k = len(p) / math.fsum(x[2] + x[4] for x in p); r += [((h, x[0]), *(k * v for v in x[1:])) for x in p]
    return r


def main():
    lire, r = lecteur().lire, {}
    for nom in ("ZL", "IT"):
        L = lire(nom); P = {h: ranger([x for x in L if x["scribe"] == h]) for h in SCRIBES}
        V = {(q, c): {h: pesees(P[h], *NOMS[q], f) for h in SCRIBES} for q in NOMS for c, f in (("vrai", vrai), ("témoin", temoin))}
        r[nom] = {"tous": bilan(*(reunir(V[q, "vrai"]) for q in NOMS)), "témoin, fausses frontières": bilan(*(reunir(V[q, "témoin"]) for q in NOMS)),
                  **{"scribe " + h: bilan(*(V[q, "vrai"][h] for q in NOMS)) for h in SCRIBES}}
    return r


def reponses(r):
    """Une réponse doit être vraie dans les deux transcriptions. Si les fausses frontières font pencher la balance, la réponse principale est « indécis »."""
    d = {}
    for q in r["ZL"]:
        a, b = r["ZL"][q], r["IT"][q]
        c, p = (a[k] and b[k] for k in ("le paragraphe compte", "plus de la moitié passe"))
        d[q] = {"réponse": {(1, 0): "elle s'arrête", (1, 1): "elle s'arrête en partie", (0, 1): "elle passe", (0, 0): "indécis"}[int(c), int(p)],
                "ce qui change": None if not c else a["sorte"] if a["sorte"] == b["sorte"] else "indécis"}
    a, b = (r[n]["témoin, fausses frontières"] for n in ("ZL", "IT"))
    if min(a["de"], b["de"]) > 1 or max(a["à"], b["à"]) < 1:
        d["tous"] = {"réponse": "indécis", "ce qui change": None, "raison": "les fausses frontières la font pencher"}
    return d


def comparer(a, b, ou=""):
    if isinstance(b, dict):
        return [x for k in b for x in comparer(a[k], b[k], ou + " · " + k)]
    if isinstance(b, list):
        return [x for i, y in enumerate(b) for x in comparer(a[i], y, ou)]
    return [(ou, a, b, a == b if b is None or isinstance(b, (bool, str)) else abs(a - b) <= 2e-4 * max(1, abs(b)))]


if __name__ == "__main__":
    with open(os.path.join(ICI, "RESULTAT.json"), encoding="utf-8") as f:
        lui = json.load(f)
    moi = main(); moi["réponses"] = reponses(moi); v = comparer(moi, lui)
    for ou, a, b, ok in v:
        if not ok:
            print("différent :", ou, a, b)
    print("%d valeurs comparées, %d différentes" % (len(v), sum(not x[3] for x in v)))
    sys.exit(any(not x[3] for x in v))
