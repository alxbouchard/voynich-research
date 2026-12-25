#!/usr/bin/env python3
"""Étude 176, calculs ajoutés APRÈS avoir vu les réponses. Ils cherchent à les casser et à dire ce qui manque. Rien ici ne peut confirmer une idée née ici.

    python3 -B apres_coup.py      écrit APRES_COUP.json (moins d'une minute)
"""
import json, os, random
from collections import Counter
from multiprocessing import Pool

import recette as X

R, O, LIVRES = X.R, X.O, 40
TOUTES = {h: [x for x in R.lire("ZL") if x["main"] == h] for h in "123"}


# ---------------------------------------------------------------- épreuve B

def paires(L, premiere=False):
    """Feuille, page, rang de la ligne du dessous (1 = deuxième ligne du paragraphe, 2, puis 3 et plus), signe du dessus, signe du dessous."""
    return [(f, page, p[0], u, v) for f, s, page in X.suites(L, premiere) for (u, _), (v, p) in zip(s, s[1:]) if u and v]


def en_deux(P, groupe=lambda p: p[1]):
    """L'épreuve B sur ces paires ; le hasard redistribue les débuts du dessous dans chaque « groupe » (la page, par défaut)."""
    r = X.juger_B([(p[0], [(p[3], None), (p[4], None)], groupe(p)) for p in P])
    return {k: r[k] for k in ("sous_long", "sous_court", "rapport", "hasard_du_oui", "reponse") if k in r}


def casser_B(n):
    """Une feuille en moins, puis au même rang dans le paragraphe."""
    r = {}
    for nom, mains, premiere in (("scribe 3", "3", False), ("scribes 4 et 5", "45", True), ("scribes 3, 4 et 5, lignes ordinaires", "345", False)):
        P = [p for h in mains for p in paires(X.lignes(n, h, True), premiere)]
        sans = {f: en_deux([p for p in P if p[0] != f]) for f in sorted({p[0] for p in P})}
        r[nom] = {"tout": en_deux(P), "au même rang, même page": en_deux(P, lambda p: "%s %d" % p[1:3]),
                  "au même rang, même feuille": en_deux(P, lambda p: "%s %d" % (p[0], p[2])),
                  "sans une feuille : réponses": dict(Counter(x["reponse"] for x in sans.values())),
                  "sans une feuille : hasard le plus grand": max(x["hasard_du_oui"] for x in sans.values())}
    return r


def court_ou_long():
    """Toutes les feuilles, ZL : un signe ouvre combien de lignes sous un signe court, sous un signe long ? Les lignes placées sous ce même signe sont ôtées."""
    r = {}
    for h, L in TOUTES.items():
        P = paires(L)
        for v in ("q", "y", "t", "o", "ch", "sh"):
            c, l = ([p[4] == v for p in P if p[3] in G and p[3] != v] for G in (X.COURTS, X.LONGS))
            r.setdefault(h, {})[v] = {"sous court": [sum(c), len(c)], "sous long": [sum(l), len(l)]}
    return r


# ---------------------------------------------------------------- épreuve A

def trier_A(n):
    """L'épreuve A quand on ôte les raccords devant « q », puis aussi ceux qui suivent « y »."""
    E, F, r = {h: X.lignes(n, h, False) for h in "12"}, {h: X.lignes(n, h, True) for h in "123"}, {}
    def passage(juge, apprend, garde):
        vus = [j for j in R.jonctions(juge) if garde(j[2], j[3])]
        a, b = (R.deux_choix(vus, t) for t in (X.table_interne(apprend), R.table_jonction(apprend)))
        return {f: a[f] + b[f] for f in a}
    for nom, garde in (("sans les mots en q", lambda a, b: b != "q"), ("sans eux ni les mots après y", lambda a, b: b != "q" and a != "y")):
        A = {h: passage(F[h], E[h], garde) for h in "12"}; A["3"] = {}
        for f in sorted({x["feuille"] for x in F["3"]}):
            A["3"].update(passage([x for x in F["3"] if x["feuille"] == f], [x for x in F["3"] if x["feuille"] != f], garde))
        z = X.juger_A(A); r[nom] = {"part": z["part"], "ic95": z["ic95"], "par scribe": {h: round(X.somme(d, X.part_du_lien), 3) for h, d in A.items()}}
    return r


def apres_y():
    """Après « y », vu sur attendu : à l'intérieur des mots, puis entre deux mots. Toutes les feuilles, ZL."""
    rapport = lambda t, b: round((t[0]["y", b] + 1) / (t[1]["y"] * t[2][b] / t[3] + 1), 2)
    return {h: {b: [rapport(X.table_interne(L), b), rapport(R.table_jonction(L), b)] for b in ("q", "ch", "sh")} for h, L in TOUTES.items()}


# ---------------------------------------------------------------- la recette

def une_recette(tache):
    """Un livre avec tous les gestes : part de l'accord que les habitudes du mot retrouvent, voisins identiques et proches ; puis un livre avec les
    dosages du scribe : sa note."""
    h, k = tache; alea = random.Random("%d après coup %s %d" % (X.GRAINE, h, k)); D = X._D
    L = X.Scribe(D["pages"][h], D["nombres"]).ecrire(alea); F = X.croiser(L)
    propre = X.noter(X.Scribe(D["pages"][h], D["propres"][h]).ecrire(alea), D["tables"][h])
    return h, [X.somme(F, lambda t: t[i] / t[i + 1]) for i in (0, 2)], propre, voisins(L)


def voisins(L):
    """Mots voisins identiques, puis proches : vus sur attendus si les mots de la page étaient mélangés (étude 163)."""
    return [X.somme(R.voisins(L, q), R.part) for q in ("identiques", "proches")]


# ---------------------------------------------------------------- règle 11 : les deux évitements suffisent-ils ?

def tirer(S, poids, meme, q_long, alea):
    """Les mêmes suites de lignes, des débuts tirés selon « poids » et refusés comme dans le geste D."""
    K, W, L = list(poids), list(poids.values()), []
    for f, s in S:
        r, avant = [], None
        for u, p in s:
            while u:
                v = alea.choices(K, W)[0]
                if not avant or not (v == avant and alea.random() < meme or v == "q" != avant and avant in X.LONGS and alea.random() < q_long):
                    break
            r.append((v if u else None, p)); avant = v if u else None
        L.append((f, r))
    return L


def ordre_des_evitements():
    """Débuts de ligne aux fréquences du scribe, avec ses deux évitements et rien d'autre : force de la règle 11."""
    S = {h: [(f, s) for f, s, _ in X.suites(L)] for h, L in TOUTES.items()}
    sens, r = {"1": O.apprendre(S["2"]), "2": O.apprendre(S["1"]), "3": O.apprendre(S["1"] + S["2"])}, {}
    def force(L, h):
        F = O.noter(L, sens[h]).values(); return sum(x[0] for x in F) / sum(x[1] for x in F)
    for h, L in TOUTES.items():
        c, l = X.q_selon_le_dessus(X.suites(L), True)
        meme, q_long, alea = 1 - X.somme(R.meme_debut(L), R.part), 1 - (l[0] / l[1]) / (c[0] / c[1]), random.Random(h)
        but = Counter(u for _, s in S[h] for u, _ in s if u); poids, N = dict(but), sum(but.values())
        for _ in range(12):                                                # les poids sont ajustés pour que les fréquences finales soient celles du scribe
            t = Counter(u for _ in range(6) for _, s in tirer(S[h], poids, meme, q_long, alea) for u, _ in s if u); n = sum(t.values())
            poids = {k: w * ((but[k] + .5) / N) / ((t[k] + .5) / n) for k, w in poids.items()}
        simule = sum(force(tirer(S[h], poids, meme, q_long, alea), h) for _ in range(100)) / 100
        r[h] = {"manuscrit": round(force(S[h], h), 3), "deux évitements": round(simule, 3)}
    return r


def main():
    with open(os.path.join(X.ICI, "ESSAIS.json"), encoding="utf-8") as f:
        nombres = json.load(f)["nombres"]
    E, F = {h: X.lignes("ZL", h, False) for h in "12"}, {h: X.lignes("ZL", h, True) for h in "123"}
    propres = {h: X.regler({h: L})[0] for h, L in F.items()}
    d = dict(pages=F, nombres=nombres, propres=propres, apprend={"1": E["2"], "2": E["1"], "3": E["1"] + E["2"]})
    X.preparer(d)
    r = {"épreuve B, " + n: casser_B(n) for n in ("ZL", "IT")}
    r["un signe sous un signe court, sous un signe long"] = court_ou_long()
    r.update({"épreuve A, " + n: trier_A(n) for n in ("ZL", "IT")}); r["après y : dans le mot, entre deux mots"] = apres_y()
    with Pool(initializer=X.preparer, initargs=(d,)) as p:
        T = p.map(une_recette, [(h, k) for h in "123" for k in range(LIVRES)], chunksize=5)
    moyenne = lambda v: sum(sorted(v)) / len(v)
    a = {h: [moyenne([t[1][i] for t in T if t[0] == h]) for i in (0, 1)] for h in F}
    r["épreuve A, livres écrits avec tous les gestes : part"] = {h: round((x - .5) / (y - .5), 3) for h, (x, y) in a.items()}
    r["mots voisins identiques, puis proches : manuscrit, recette"] = {
        h: [[round(m, 2), round(moyenne([t[3][i] for t in T if t[0] == h]), 2)] for i, m in enumerate(voisins(F[h]))] for h in F}
    note = {h: (X.noter(F[h], X._D["tables"][h]), {k: moyenne([t[2][k] for t in T if t[0] == h]) for k in T[0][2]}) for h in F}
    r["dosages comptés chez chaque scribe"] = propres
    r["avec ces dosages : manuscrit, recette, verdict"] = {
        h: {k: [round(m[k], 3), round(x[k], 3), X.verdict(k, m, x)] for k in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "11")} for h, (m, x) in note.items()}
    r["règle 11, toutes les feuilles"] = ordre_des_evitements()
    with open(os.path.join(X.ICI, "APRES_COUP.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")


if __name__ == "__main__":
    main()
