"""Le vocabulaire d'une feuille suit-il plutôt le scribe ou le sujet ?"""
import collections
import itertools
import math
import random

import ivtff

NOMS = {"H1": "herbier, main 1", "H2": "herbier, main 2", "H3": "herbier, main 3",
        "H5": "herbier, main 5", "B2": "bains, main 2", "S3": "étoiles, main 3",
        "P1": "pharmacie, main 1"}


def calculer_edition(edition, mots=150, tirages=120, graine=2):
    """Unité : la feuille pliée. Tirages de taille égale parmi les mots intérieurs."""
    meta, _, lignes = ivtff.charger(edition)
    g = collections.defaultdict(list)
    for l in lignes:
        m = meta[l["page"]]
        if m.get("H") in tuple("1235") and m.get("I") in tuple("HBSP"):
            g[m["I"] + m["H"], ivtff.feuille(meta, l["page"])] += [
                x for x in ivtff.mots(l)[1:-1] if ivtff.lisible(x)]
    cles = sorted(k for k, v in g.items() if len(v) >= mots)
    rng = random.Random(graine)
    s = {p: 0.0 for p in itertools.combinations(range(len(cles)), 2)}
    for _ in range(tirages):
        c = [collections.Counter(rng.sample(g[k], mots)) for k in cles]
        c = [{x: math.sqrt(n) for x, n in v.items()} for v in c]
        for i, j in s:
            s[i, j] += sum(n * c[j].get(x, 0) for x, n in c[i].items())
    s = {p: v / mots / tirages for p, v in s.items()}
    sim = lambda i, j: s[(i, j) if i < j else (j, i)]
    ou = ivtff.grouper((k[0], i) for i, k in enumerate(cles))

    def separation(a, b):
        dedans = [sim(i, j) for x in (a, b) for i, j in itertools.combinations(x, 2)]
        entre = [sim(i, j) for i in a for j in b]
        return sum(dedans) / len(dedans) - sum(entre) / len(entre)

    def test(a, b):
        """Toutes les façons de répartir les feuilles entre les deux groupes."""
        tous = a + b
        obs = separation(a, b)
        z = [separation(list(c), [x for x in tous if x not in c])
             for c in itertools.combinations(tous, len(a))]
        return dict(feuilles=[len(a), len(b)], ecart=obs, permutations=len(z),
                    p=sum(x >= obs - 1e-12 for x in z) / len(z))

    matrice = {}
    for a, b in itertools.combinations_with_replacement(sorted(ou), 2):
        v = [sim(i, j) for i in ou[a] for j in ou[b] if i != j]
        if v:
            matrice[NOMS[a] + " / " + NOMS[b]] = sum(v) / len(v)
    return dict(
        feuilles={NOMS[k]: len(v) for k, v in sorted(ou.items())}, ressemblance=matrice,
        tests={"même main 2, herbier contre bains": test(ou["H2"], ou["B2"]),
               "même herbier B, main 2 contre mains 3 et 5": test(ou["H2"], ou["H3"] + ou["H5"]),
               "même herbier B, main 2 contre main 5": test(ou["H2"], ou["H5"]),
               "même main 3, herbier contre étoiles": test(ou["H3"], ou["S3"])})


def calculer():
    return {ed: calculer_edition(ed) for ed in ("ZL", "IT")}
