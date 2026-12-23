#!/usr/bin/env python3
"""Essais ajoutés APRÈS le résultat de l'épreuve « Où s'applique la règle 6 ? ». Exploratoires : ils ne changent pas le verdict.

Après un dessin
1. Sans la paire de f53r, déjà publiée par l'étude 92.
2. Avec les huit paires écartées d'avance, où un signe isolé de la marge sépare deux lignes voisines (f11v et f49v).
3. Sans une feuille pliée, chacune à son tour.
4. Combien de répétitions ferait un scribe simulé qui évite comme au début de la ligne ? Et s'il n'évitait pas « ch » ?
5. Combien de paires l'épreuve laisse-t-elle de côté, parce qu'un dessin de plus coupe une ligne ? Aucun signe comparé.
Au milieu de la ligne
6. Le verdict verrait-il un évitement faible, si les lignes voisines se ressemblent autant que le disent les mots décalés ?
D'une ligne à la suivante
7. Un ordre entre les débuts de ligne, vu en préparant l'épreuve : y puis d, d puis q, q puis y. Chez les scribes 1 et 2.
   Du scribe 3, on lit seulement les signes présents sur chaque page. Ces passages n'y sont ni comptés ni affichés. L'ordre de
   ses lignes n'est pourtant pas neuf : l'étude 163 en a publié un score global (« lignes_de_suite » dans DETAIL.json).

    python3 -B apres_coup.py [--verifier]     -> APRES_COUP.json     (une minute)
"""
import json, math, os, random, sys
from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import Pool

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import dessus as X  # noqa: E402

RONDE = ("y", "d", "q")
RONDES = [r for x in combinations(X.FREQUENTS, 3) for r in (x, x[::-1])]


def lire(fichier):
    with open(os.path.join(ICI, fichier), encoding="utf-8") as f:
        return json.load(f)


def deux(f):
    """Une mesure dans ZL et dans IT, avec leur verdict commun."""
    r = {n: f(n) for n in X.TEXTES}
    return {**r, "verdict": X.commun([r[n]["marge"] for n in X.TEXTES])}


# ------------------------------------------------------------------ après un dessin

def sans_f53r(P):
    return {page: [p[0], p[1], [x for x in p[2] if (page, x) != ("f53r", (6, 7))]] for page, p in P.items()}


def avec_signe_en_marge(P, lignes):
    """Ajoute les paires de lignes voisines du même paragraphe que sépare le numéro d'un signe isolé."""
    P = {page: [p[0], p[1], list(p[2])] for page, p in P.items()}
    for a, b in zip(lignes, lignes[1:]):
        voisines = a["page"] == b["page"] and not (b["suite"] or b["debut"] or a["fin"])
        if voisines and all(x["num"] in P.get(x["page"], [0, {}])[1] for x in (a, b)):
            P[a["page"]][2] = sorted(P[a["page"]][2] + [(a["num"], b["num"])])
    return P


def une_feuille_de_moins(E):
    entier, c, r = deux(lambda n: X.mesure(E[n]))["verdict"], Counter(), {}
    for f in sorted({p[0] for n in X.TEXTES for p in E[n].values() if p[2]}):
        m = deux(lambda n: X.mesure({k: p for k, p in E[n].items() if p[0] != f}))
        c[m["verdict"]] += 1
        if m["verdict"] != entier:
            r[f] = {"verdict": m["verdict"], "marges": {n: m[n]["marge"] for n in X.TEXTES}}
    return {"verdict avec toutes les feuilles": entier, "verdicts": dict(sorted(c.items())), "feuilles qui le changent": r}


def coupees_plusieurs_fois(lignes):
    """Paires de lignes ordinaires qui se suivent, toutes deux coupées par un dessin, dont l'une au moins l'est plusieurs fois."""
    n, avant = 0, 0
    for L in lignes:
        c = 0 if L["debut"] else L["seps"].count("|")
        n += bool(L["suite"] and avant and c and avant + c > 2)
        avant = c
    return n


def ecrire(alea, U, force):
    """Une écriture simulée, comptée dans ZL et dans IT : répétitions par signe, et répétitions attendues."""
    f = {g: force[X.famille(g)] for u in U for j in u[3] for g in j}
    v, e = [Counter(), Counter()], [0.0, 0.0]
    for u in U:
        for k, p in enumerate(X.lire_ecriture(u, X.reecrire(alea, u[3], u[4], f))):
            v[k] += X.vus(p)
            e[k] += sum(X.attendus(p).values())
    return v, e


def repetitions(tache):
    """Scribe simulé après un dessin : fait-il jamais autant de répétitions que le manuscrit, dans ZL et dans IT à la fois ?"""
    U, force, vrai, essais = tache
    alea, tout = random.Random(X.GRAINE), []
    for _ in range(essais):
        tout.append(ecrire(alea, U, force)[0])
    autant = lambda f: sum(all(f(v[k]) >= f(vrai[k]) for k in (0, 1)) for v in tout)
    moyenne = {n: round(sum(sum(v[k].values()) for v in tout) / essais, 1) for k, n in enumerate(X.TEXTES)}
    return {"essais": essais, "répétitions en moyenne": moyenne,
            "essais qui en font autant que le manuscrit": autant(lambda c: sum(c.values())),
            "essais qui répètent autant « o »": autant(lambda c: c["o"])}


# ------------------------------------------------------------------ au milieu de la ligne

def ressemblance(U, but, tours=10, essais=16):
    """Force commune à tous les signes qui donne en moyenne, sans évitement, le score `but` : celui des mots décalés."""
    alea, c, somme = random.Random(X.GRAINE), 0.0, 0.0
    for t in range(tours):
        s = 0.0
        for _ in range(essais):
            v, e = ecrire(alea, U, defaultdict(lambda: c))
            s += sum(sum(v[k].values()) / e[k] for k in (0, 1)) / 2 / essais
        c += but - s
        somme += c / (tours - 4) if t >= 4 else 0
    return somme


# ------------------------------------------------------------------ d'une ligne à la suivante

def debuts(lignes, h):
    """Débuts de ligne du scribe h : {page: [feuille, {ligne: signe}, paires de lignes qui se suivent]}."""
    return X.departs(X.scribe(lignes, h), lambda L: X.signe(L, "debut"))


def rangs(lignes):
    """Rang de chaque ligne dans son paragraphe. Un morceau écrit à la suite, sur la même rangée, garde le rang."""
    r, k, a = {}, 0, None
    for L in lignes:
        meme = a and L["page"] == a["page"] and not L["debut"]
        k = k + (L["debut_net"] or L["num"] != a["num"] + 1) if meme else 1
        r[L["page"], L["num"]] = k
        a = L
    return r


def sens(T, a, b, c):
    """Passages dans le sens a, b, c, a et passages dans l'autre sens."""
    t = ((a, b), (b, c), (c, a))
    return sum(T[x] for x in t), sum(T[x[::-1]] for x in t)


def ecart(T, r):
    a, b = sens(T, *r)
    return a - b


def part_de_la_place(P, rang):
    """Écart moyen de la ronde si l'on échangeait les débuts des lignes de même rang dans leur paragraphe (calcul exact)."""
    c, r = defaultdict(Counter), 0.0
    for page, (_, s, paires) in P.items():
        for x in {x for p in paires for x in p}:
            c[rang[page, x]][s[x]] += 1
    p = {k: {g: x[g] / sum(x.values()) for g in RONDE} for k, x in c.items()}
    for page, (_, _, paires) in P.items():
        for a, b in paires:
            u, v = p[rang[page, a]], p[rang[page, b]]
            r += sum(u[g] * v[k] - u[k] * v[g] for g, k in zip(RONDE, RONDE[1:] + RONDE[:1]))
    return round(r, 1)


def ronde(lignes, h, tirages=4999):
    """Si aucun sens n'était préféré, retourner l'ordre des lignes d'une feuille entière ne changerait rien. On retourne donc des
    feuilles au hasard. Comme la ronde a été choisie après coup, on compare aussi à la plus nette des 70 rondes de trois signes."""
    P, F = debuts(lignes, h), defaultdict(Counter)
    for f, s, paires in P.values():
        F[f].update((s[a], s[b]) for a, b in paires)
    T, ici, alea, meme, mieux = sum(F.values(), Counter()), RONDES.index(RONDE), random.Random(X.GRAINE), 0, 0
    tous, colonnes = [ecart(T, r) for r in RONDES], [[ecart(t, r) for t in F.values()] for r in RONDES]
    for _ in range(tirages):
        s = [1 if alea.random() < 0.5 else -1 for _ in F]
        t = [sum(x * y for x, y in zip(c, s)) for c in colonnes]
        meme += t[ici] >= tous[ici]
        mieux += max(t) >= tous[ici]
    (pour, contre), e, premiere = sens(T, *RONDE), colonnes[ici], max(range(70), key=tous.__getitem__)
    return {"dans le sens": pour, "dans l'autre": contre, "écart": tous[ici],
            "détail": {a + " puis " + b: [T[a, b], T[b, a]] for a, b in zip(RONDE, RONDE[1:] + RONDE[:1])},
            "écart dû à la place dans le paragraphe": part_de_la_place(P, rangs(lignes)),
            "feuilles pour, contre, à égalité": [sum(x > 0 for x in e), sum(x < 0 for x in e), sum(x == 0 for x in e)],
            "rang de cette ronde parmi les 70": 1 + sum(x > tous[ici] for x in tous),
            "la plus nette des 70": {"signes": ", ".join(RONDES[premiere]), "écart": tous[premiere]},
            "feuilles retournées au hasard, même ronde aussi nette": round((meme + 1) / (tirages + 1), 4),
            "feuilles retournées au hasard, l'une des 70 aussi nette": round((mieux + 1) / (tirages + 1), 4)}


def au_hasard(lignes, h):
    """Passages entre y, d et q, les deux sens réunis, si les débuts de chaque page étaient redistribués au hasard."""
    r = 0
    for _, s, paires in debuts(lignes, h).values():
        n, c = len(s), Counter(s.values())
        if paires:
            r += len(paires) * sum(2 * c[a] * c[b] for a, b in combinations(RONDE, 2)) / (n * (n - 1))
    return round(r)


def calculer():
    T = {n: X.R.lire(n) for n in X.TEXTES}
    un, E = {n: X.scribe(T[n], "1") for n in X.TEXTES}, X.deux_endroits(T, X.placer(T), "1")
    apres, milieu = (E[q] for q in X.ENDROITS)
    force, decales = lire("ETALONNAGE.json")["force réglée au début de la ligne"], "au milieu, mots décalés de deux à quatre signes"
    plus = {n: avec_signe_en_marge(apres[n], un[n]) for n in X.TEXTES}
    A, M = X.reunir(apres["ZL"], apres["IT"]), X.reunir(milieu["ZL"], milieu["IT"])
    vrai = [sum((X.vus(p) for p in apres[n].values()), Counter()) for n in X.TEXTES]
    but = sum(lire("RESULTAT.json")["mesures secondaires"][decales][n]["score"] for n in X.TEXTES) / 2
    attire = ressemblance(M, but)
    faible = {nom: {f: math.log((k - 1 + math.exp(x)) / k) + attire for f, x in force.items()}
              for nom, k in (("une fois sur quatre", 4), ("une fois sur trois", 3), ("une fois sur deux", 2))}
    faible = {"n'évite rien": {f: attire for f in force}, **faible}
    with Pool(3) as piscine:
        s = piscine.map_async(repetitions, [(A, force, vrai, 1000), (A, {**force, "ch": 0.0}, vrai, 1000)], chunksize=1)
        m = piscine.map_async(X.essayer, [(M, f, 200, None) for f in faible.values()], chunksize=1)
        s, m = s.get(), m.get()
    return {
        "après un dessin": {
            "sans la paire de f53r": deux(lambda n: X.mesure(sans_f53r(apres[n]))),
            "avec les huit paires qu'un signe en marge sépare": {
                **deux(lambda n: X.mesure(plus[n])),
                "paires ajoutées": {n: ["%s, %d et %d" % (k, *x) for k, p in plus[n].items() for x in p[2]
                                        if x not in apres[n][k][2]] for n in X.TEXTES},
                "répétitions ajoutées": {n: X.mesure(plus[n])["vus"] - X.mesure(apres[n])["vus"] for n in X.TEXTES},
                "avec le hasard de la règle 6": deux(lambda n: X.mesure(plus[n], X.attendus_regle6))},
            "sans une feuille": une_feuille_de_moins(apres),
            "scribe simulé, évite comme au début de la ligne": s[0], "scribe simulé, de même sauf ch": s[1],
            "paires laissées de côté, une ligne coupée plusieurs fois": {n: coupees_plusieurs_fois(un[n]) for n in X.TEXTES}},
        "au milieu": {
            "sans une feuille": une_feuille_de_moins(milieu),
            "scribes simulés, lignes voisines ressemblantes": {"score visé sans évitement": round(but, 2), **dict(zip(faible, m))}},
        "ronde y, d, q des débuts de ligne": {"%s, scribe %s" % (n, h): ronde(T[n], h) for n in X.TEXTES for h in "12"},
        "passages entre y, d et q attendus par hasard": {"%s, scribe %s" % (n, h): au_hasard(T[n], h) for n in X.TEXTES for h in "123"}}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    r = json.loads(json.dumps(calculer()))
    if sys.argv[1:]:
        ok = lire("APRES_COUP.json") == r
        print("APRES_COUP.json", "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(os.path.join(ICI, "APRES_COUP.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("APRES_COUP.json écrit")
