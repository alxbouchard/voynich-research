#!/usr/bin/env python3
"""Étude 180. Second programme : il relit lui-même les deux transcriptions et refait toutes les pesées, sans rien prendre à feuille_ou_cahier.py.

    python3 -B recompte.py    comparé à RESULTAT.json

Il part de METHODS.md. Il range les morceaux de chaque page dans l'ordre et compare les pages deux à deux comme deux listes triées. Pour le repère, il
additionne page par page tout ce qui se trouve ailleurs, au lieu de retrancher d'un total. Il calcule lui-même la loi de Student.
"""
import importlib.util, json, math, os, sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
REUNIS = {"tous les scribes": ("scribe 1, plantes", "scribe 2, plantes", "scribe 3, étoiles", "scribe 2, bains"), "scribe 1": ("scribe 1, plantes",),
          "scribe 2": ("scribe 2, plantes", "scribe 2, bains"), "scribe 3": ("scribe 3, étoiles",)}
CADRANS = {"principal": (2, lambda k: 1 / math.sqrt(k)), "mots": (3, lambda k: 1 / k), "habitudes": (2, lambda k: 1)}
REGARD = "tous les scribes, pages en regard"


def programme(nom, dossier):
    s = importlib.util.spec_from_file_location(nom + dossier[:10].replace("-", ""), os.path.join(RACINE, "research", dossier, nom + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


AVANT = programme("recompte", "2026-12-26-page-tournee")                     # second programme de l'étude 179 : les pages, par scribe et par sorte
student, comparer = AVANT.AVANT.student, AVANT.AVANT.comparer                # second programme de l'étude 178


class Page:
    def __init__(s, nom, lignes, n):
        s.feuillet, s.face, s.feuille = nom[1:-1], nom[-1], lignes[0].feuille; s.par_place = defaultdict(lambda: defaultdict(int)); s.tout = []
        for x in lignes:
            for m in x.couper(n):
                s.par_place[x.place][m] += 1; s.tout.append(m)
        s.tout.sort(); s.nombre = {o: sum(d.values()) for o, d in s.par_place.items()}


def commun(a, b, w):
    """Deux listes triées : pour chaque morceau présent des deux côtés, son poids fois le nombre de couples."""
    i = j = 0; t = []
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            i += 1
        elif a[i] > b[j]:
            j += 1
        else:
            m = a[i]; x = y = 0
            while i < len(a) and a[i] == m:
                i += 1; x += 1
            while j < len(b) and b[j] == m:
                j += 1; y += 1
            t.append(w[m] * x * y)
    return math.fsum(t)


def pesees(lignes, n, poids, regard):
    """Liste des pesées : feuille, puis vu et attendu pour l'autre moitié, pour les voisins et pour l'autre face."""
    P = {p: Page(p, l, n) for p, l in lignes.items()}; total = defaultdict(int)
    for q in P.values():
        for m in q.tout:
            total[m] += 1
    w = {m: poids(k) for m, k in total.items()}; simples = [q for q in P.values() if q.feuillet.isdigit()]; deja, r = {}, []

    def attendu(a, b):
        t = []
        for o, k in b.nombre.items():
            cle = id(a), o, a.feuille, b.feuille
            if cle not in deja:
                la = [q for q in P.values() if q.feuille not in (a.feuille, b.feuille) and o in q.nombre]
                vus = math.fsum(w[m] * sum(q.par_place[o].get(m, 0) for q in la) for m in a.tout)
                deja[cle] = vus / sum(q.nombre[o] for q in la)
            t.append(k * deja[cle])
        return math.fsum(t)

    def cote(A, B):
        """Vu et attendu par morceau de la page compagne, et le nombre de ces morceaux."""
        c = [(a, b) for a in A for b in B if a is not b]; s = sum(len(b.tout) for _, b in c)
        return (math.fsum(commun(a.tout, b.tout, w) for a, b in c) / s, math.fsum(attendu(a, b) for a, b in c) / s, s) if s else (0, 0, 0)

    for k in sorted({int(q.feuillet) for q in simples}):
        moi = [q for q in simples if int(q.feuillet) == k]; f = moi[0].feuille
        autre = [q for q in simples if q.feuille == f and int(q.feuillet) != k]
        pres = [q for q in simples if abs(int(q.feuillet) - k) == 1 and q.feuille[0] == f[0] and q.feuille != f]
        if not autre or not pres or abs(int(autre[0].feuillet) - k) == 1:
            continue
        en_regard = lambda a: [b for b in pres if b.face != a.face and int(b.feuillet) - k == {"r": -1, "v": 1}[a.face]]
        essais = [([a], [b for b in autre if b.face != a.face], en_regard(a)) for a in moi] if regard else [(moi, autre, pres)]
        for A, M, V in essais:
            m, v, e = cote(A, M), cote(A, V), cote(A, moi)
            if m[2] and v[2]:
                h = 1 / (1 / m[2] + 1 / v[2]); r.append((f, h * m[0], h * m[1], h * v[0], h * v[1], h * e[0], h * e[1]))
    return r


def ensemble(d):
    """Des groupes réunis : chacun pèse selon son nombre de pesées."""
    r = []
    for g, p in d.items():
        k = len(p) / math.fsum(x[2] + x[4] for x in p); r += [((g, x[0]), *(k * v for v in x[1:])) for x in p]
    return r


def bilan(V):
    """Mêmes nombres que « juger » dans l'autre programme. V : les pesées de chaque cadran."""
    F = sorted({x[0] for x in V["principal"]}); n = len(F); t = student(n - 1)
    def marge(f, c="principal"):
        def valeur(sans=None):
            return f(*(math.fsum(x[i] for x in V[c] if x[0] != sans) for i in range(1, 7)))
        v = [valeur(s) for s in F]; m = sum(v) / n
        return valeur(), t * math.sqrt((n - 1) / n * sum((x - m) ** 2 for x in v))
    trois = lambda x, d: [math.exp(x), math.exp(x - d), math.exp(x + d)]
    contre = lambda c: trois(*marge(lambda a, b, c, d, e, f: math.log(a / b) - math.log(c / d), c))
    r = contre("principal"); envers = trois(*marge(lambda a, b, c, d, e, f: math.log(e / f)))
    p, d = marge(lambda a, b, c, d, e, f: a / b - .5 * e / f - .5)
    return {"pesées": len(V["principal"]), "feuilles": n, "autre moitié": trois(*marge(lambda a, b, c, d, e, f: math.log(a / b))),
            "voisins": trois(*marge(lambda a, b, c, d, e, f: math.log(c / d))), "autre face": envers, "rapport": r, "pli": [p, d],
            "la feuille l'emporte": r[1] > 1, "le livre l'emporte": r[2] < 1,
            "plus de la moitié passe le pli": p > d, "plus de la moitié s'arrête au pli": p < -d,
            "part qui passe le pli": list(marge(lambda a, b, c, d, e, f: (a / b - 1) / (e / f - 1))) if envers[1] > 1 else None,
            "cadran des mots": contre("mots"), "cadran des habitudes": contre("habitudes")}


def main():
    r = {}
    for nom in ("ZL", "IT"):
        L = AVANT.pages(nom); V = {(c, s): {g: pesees(L[g], *CADRANS[c], s) for g in L} for c in CADRANS for s in (False, True)}
        r[nom] = {q: bilan({c: ensemble({g: V[c, False][g] for g in l}) for c in CADRANS}) for q, l in REUNIS.items()}
        r[nom][REGARD] = bilan({c: ensemble(V[c, True]) for c in CADRANS})
    return r


def reponses(r):
    """Une réponse doit être vraie dans les deux transcriptions."""
    d = {}
    for q in r["ZL"]:
        feuille, livre, passe = (r["ZL"][q][k] and r["IT"][q][k] for k in ("la feuille l'emporte", "le livre l'emporte", "plus de la moitié passe le pli"))
        d[q] = "cahier assemblé" if livre else "indécis" if not feuille else "feuille par feuille" if passe else "la feuille l'emporte"
    return d


if __name__ == "__main__":
    with open(os.path.join(ICI, "RESULTAT.json"), encoding="utf-8") as f:
        lui = json.load(f)
    moi = main(); moi["réponses"] = reponses(moi); v = comparer(moi, lui)
    for ou, a, b, ok in v:
        if not ok:
            print("différent :", ou, a, b)
    print("%d valeurs comparées, %d différentes" % (len(v), sum(not x[3] for x in v)))
    sys.exit(any(not x[3] for x in v))
