#!/usr/bin/env python3
"""Étude 175, calculs faits APRÈS avoir vu la réponse. Ils ne changent pas la décision : ils cherchent d'où vient la petite ressemblance qui reste.

    python3 -B apres_coup.py        écrit APRES_COUP.json en quelques secondes
"""
import random
from collections import Counter, defaultdict

import dessus as D

D.OUVERT = True
LOIN = 6                                                                   # témoins à six lignes ou plus, pour comparer les distances 1 à 5 entre elles
T = {t: D.trois_scribes(t) for t in ("ZL", "IT")}


def distance(blocs, choix, e, mesure=D.reste):
    """Comme « comparer », pour deux lignes d'un même paragraphe à e lignes de distance. Témoins à LOIN lignes ou plus sur la page, sinon sur la feuille."""
    page, feuille, L = defaultdict(list), defaultdict(list), []
    for k, (f, s) in enumerate(blocs):
        for g, m, _ in s:
            if m:
                page[g, m[0]].append((len(L), m)); feuille[f, m[0]].append((len(L), m))
            L.append((k, f, g, m))
    F = defaultdict(lambda: [0.0, 0.0, 0, 0, 0.0])
    for i, ((k, f, g, a), (q, _, _, b)) in enumerate(zip(L, L[e:])):
        if not (a and b and k == q and choix(a, b)):
            continue
        for lots, c in ((page, g), (feuille, f)):
            t = [mesure(a, m) for j, m in lots[c, b[0]] if abs(j - i) >= LOIN]
            t += [mesure(m, b) for j, m in lots[c, a[0]] if abs(j - i - e) >= LOIN]
            if len(t) > 1:
                break
        if t:
            c, x, z = sum(t) / len(t), mesure(a, b), F[f]
            z[0] += x - c; z[1] += 1 - c; z[2] += 1; z[3] += x == 1; z[4] += sum(y == 1 for y in t) / len(t)
    return dict(F)


def trois(choix, calcul):
    """Les trois scribes, moyenne de ZL et d'IT : {feuille : sommes}."""
    return D.reunir(*({f: z for m in "123" for f, z in calcul(T[t][0][m], choix(T[t][1][m])).items()} for t in T))


def identique(a, b):
    return float(D.reste(a, b) == 1)


def ecart_des_sens():
    """Part dans le sens habituel moins part dans l'autre sens, avec les mêmes feuilles gardées à pile ou face des deux côtés."""
    H, A = trois(D.habituel, D.comparer), trois(D.autre, D.comparer)
    alea, F, tirages = random.Random(D.GRAINE), sorted(set(H) | set(A)), []

    def part(X, garde):
        return sum(X[f][0] for f in garde if f in X) / sum(X[f][1] for f in garde if f in X)
    for _ in range(20000):
        garde = [f for f in F if alea.random() < .5]
        tirages.append(part(H, garde) - part(A, garde))
    tirages.sort()
    return dict(différence=round(part(H, F) - part(A, F), 4), de=round(tirages[1000], 4), à=round(tirages[19000], 4))


def sans_une_feuille():
    """La part quand on ôte une feuille, la plus basse et la plus haute ; les réponses, une feuille ôtée à la fois ; les tirages qui atteignent la limite."""
    F = trois(D.neuf, D.comparer)
    p = {f: sum(z[0] for g, z in F.items() if g != f) / sum(z[1] for g, z in F.items() if g != f) for f in F}
    rep = [D.decider({g: z for g, z in F.items() if g != f}, tirages=2000) for f in F]
    return dict({"sans la feuille " + f: round(p[f], 4) for f in (min(p, key=p.get), max(p, key=p.get))},
                **{"réponses sans une feuille": dict(Counter(x["réponse"] for x in rep)), "borne haute la plus grande": max(x["à"] for x in rep),
                   "tirages sur 20 000 qui atteignent la limite": sum(x >= D.LIMITE for x in D.lecture(F)[1])})


if __name__ == "__main__":
    r = {"A. selon la distance entre les deux lignes, début différent": {
            "%d ligne%s" % (e, "s" * (e > 1)): D.lecture(trois(lambda s: D.change, lambda b, c: distance(b, c, e)))[0] for e in range(1, 6)},
         "B. restes identiques seulement, sens habituel, une ligne": D.lecture(trois(D.habituel, lambda b, c: distance(b, c, 1, identique)))[0],
         "C. sens habituel moins autre sens": ecart_des_sens(),
         "D. solidité": sans_une_feuille()}
    D.ranger("APRES_COUP.json", r)
    for k, v in r.items():
        print(k, v)
