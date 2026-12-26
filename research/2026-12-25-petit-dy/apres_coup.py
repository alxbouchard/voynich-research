#!/usr/bin/env python3
"""Étude 170, comptes AJOUTÉS APRÈS le résultat. Ils l'éclairent, ils ne décident rien.

    python3 -B apres_coup.py               écrit APRES_COUP.json
    python3 -B apres_coup.py --verifier    recompte et compare, sans rien écrire

Mêmes textes, mêmes lignes et mêmes mots que dy.py. Bibliothèque standard, aucun réseau, quelques secondes.
"""
import json, os, random, sys
from collections import Counter, defaultdict

import dy as D

GROUPES, TIRAGES, GRAINE = {"1": "1", "2": "2", "1 et 2": "12"}, 2000, 20261225
FINS = {"e, o, ch ou sh": ("e", "o", "ch", "sh"), "y, l, n, r ou s": tuple("ylnrs"), "n, y ou m": tuple("nym"), "m ou g": ("m", "g")}
TRAITS = {"finit par m ou g": lambda w: w[-1] in ("m", "g"), "finit par dy": lambda w: w[-2:] == D.DY,
          "commence par q, ch ou sh": lambda w: w[0] in ("q", "ch", "sh"), "commence par a, d, l ou r": lambda w: w[0] in tuple("adlr")}
SORTES = ("avant dy", "derniers mots", "avant-derniers mots")


def fins(X, mains):
    """Comment finissent les mots qui décident, et les mots auxquels dy.py les compare."""
    P = {"avant dy": [], "coupés par nous": [], "coupés par nous, au bout": [], "entiers": []}
    for m in mains:
        e = D.exemples(X, m)
        P["avant dy"] += [w for _, place, w, blanc, _ in D.mots_gardes(X, m) if place == "bout" and blanc == "sûr"]
        P["coupés par nous"] += [w for _, place, w in e["coupé"] if place == "dedans"]
        P["coupés par nous, au bout"] += [w for _, place, w in e["coupé"] if place == "bout"]
        P["entiers"] += [w for _, place, w in e["entier"] if place == "bout"]
    return {nom: dict({"mots": len(M), "finissent par dy": sum(w[-2:] == D.DY for w in M)},
                      **{t: sum(w[-1] in s for w in M) for t, s in FINS.items()}) for nom, M in P.items()}


def trois_sortes(X, mains):
    """sorte → feuille → mots. Lignes d'au moins trois mots, paragraphe qui continue. Les lignes finies par « dy » ne servent pas de comparaison."""
    P = {s: defaultdict(list) for s in SORTES}
    for L in X:
        if L["main"] not in mains or not L["retour"] or len(L["mots"]) < 3:
            continue
        a, b, blanc = L["mots"][-2], L["mots"][-1], D.BLANC[L["seps"][-1]]
        if b == D.DY:
            if blanc == "sûr" and D.lisible(a):
                P["avant dy"][L["feuille"]].append(a)
            continue
        if D.lisible(b):
            P["derniers mots"][L["feuille"]].append(b)
        if D.lisible(a) and blanc != "dessin":
            P["avant-derniers mots"][L["feuille"]].append(a)
    return P


def ressemblance(X, mains):
    """Le mot placé avant ce « dy » ressemble-t-il à un dernier mot de ligne, ou à un avant-dernier ?"""
    r = {}
    for nom, F in trois_sortes(X, mains).items():
        M = [w for f in sorted(F) for w in F[f]]
        r[nom] = {"mots": len(M), "signes par mot": round(sum(map(len, M)) / len(M), 2)}
        for t, oui in TRAITS.items():                          # marge : on retire au sort des feuilles entières
            hasard, T = random.Random(GRAINE), [(sum(map(oui, F[f])), len(F[f])) for f in sorted(F)]
            tir = sorted(100 * sum(k for k, _ in c) / sum(n for _, n in c) for c in (hasard.choices(T, k=len(T)) for _ in range(TIRAGES)))
            r[nom][t] = {"nombre": sum(map(oui, M)), "pour 100": round(100 * sum(map(oui, M)) / len(M), 1),
                         "marge": [round(tir[int(TIRAGES * .025)], 1), round(tir[int(TIRAGES * .975)], 1)]}
    return r


def premier_signe(X, mains):
    """Même calcul que dy.py, sur le premier signe : quelle part de ces mots commence comme un dernier mot, plutôt que comme un avant-dernier ?"""
    tables = []
    for m in mains:
        T = defaultdict(lambda: [Counter(), Counter(), Counter()])
        for k, (_, F) in enumerate(trois_sortes(X, m).items()):
            for f, M in F.items():
                T[f][k].update(w[0] for w in M)
        tables.append(dict(T))
    r = D.mesure(tables, GRAINE)
    return {"cas": r["cas"], "part": round(100 * r["part"], 1), "marge": [round(100 * v, 1) for v in r["marge"]]}


def petits_mots(X, mains, seuil=5):
    """Les mots d'un ou deux signes au bout des lignes : combien, et combien si l'on mélangeait les mots de chaque ligne ?"""
    vu, attendu = Counter(), Counter()
    for L in X:
        if L["main"] in mains and L["retour"] and len(L["mots"]) >= 3:
            vu[L["mots"][-1]] += 1
            for w in L["mots"]:
                attendu[w] += 1 / len(L["mots"])
    return {"".join(w): {"au bout": vu[w], "attendu": round(attendu[w], 1), "fois": round(vu[w] / attendu[w], 1)}
            for w in sorted(attendu, key=lambda w: (-round(attendu[w], 6), w)) if len(w) <= 2 and D.lisible(w) and attendu[w] >= seuil}


def calculer():
    r = {"fins des mots": {}, "dernier ou avant-dernier": {}, "premier signe : comme un dernier mot, pour 100": {}, "petits mots au bout des lignes": {}}
    for t in D.R.FICHIERS:
        X = D.R.lire(t)
        for cle, f in (("fins des mots", fins), ("dernier ou avant-dernier", ressemblance), ("premier signe : comme un dernier mot, pour 100", premier_signe)):
            r[cle][t] = {g: f(X, m) for g, m in GROUPES.items()}
        r["petits mots au bout des lignes"][t] = {g: petits_mots(X, m) for g, m in {"1": "1", "2": "2", "3": "3", "1, 2 et 3": "123"}.items()}
    return json.loads(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    r, chemin = calculer(), os.path.join(D.ICI, "APRES_COUP.json")
    if sys.argv[1:]:
        with open(chemin, encoding="utf-8") as f:
            egal = json.load(f) == r
        print("APRES_COUP.json : " + ("retrouvé à l'identique" if egal else "DIFFÉRENT"))
        sys.exit(not egal)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("APRES_COUP.json écrit")
