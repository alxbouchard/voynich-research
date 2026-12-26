#!/usr/bin/env python3
"""Étude 176. Second programme : il relit lui-même les deux transcriptions et recompte les épreuves A et B, sans rien prendre à recette.py ni à regles.py.

    python3 -B recompte.py --essais    feuilles d'étude, comparées à ESSAIS.json
    python3 -B recompte.py             feuilles fermées, comparées à RESULTAT.json
"""
import json, math, os, random, re, sys
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
TEXTES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
GROUPES = ("cth", "ckh", "cph", "cfh", "ch", "sh")
COURT, LONG = "o d s ch sh".split(), "q y t k p f cth ckh cph cfh".split()


def decouper(mot):
    r, i = [], 0
    while i < len(mot):
        g = next((g for g in GROUPES if mot.startswith(g, i)), mot[i])
        r.append(g); i += len(g)
    return r


def nettoyer(t):
    """Première lecture des passages incertains ; un dessin devient « | » ; les autres remarques disparaissent ; un caractère rare devient « ? »."""
    t = t.replace("<->", "|").replace("<~>", "|")
    while "<" in t:
        a = t.index("<"); t = t[:a] + t[t.index(">", a) + 1:]
    while "[" in t:
        a, b = t.index("["), t.index("]")
        t = t[:a] + t[a + 1:b].split(":")[0] + t[b + 1:]
    t = re.sub("@[0-9]+;", "?", t).replace("*", "?")
    return "".join(c for c in t if c not in "{}' \t")


def lire(nom):
    """Lignes de paragraphe : page, feuille pliée, scribe, suite ou non de la ligne d'avant, vrai début de ligne ou non, mots, blancs nets entre mots."""
    r, page, feuille, scribe, avant = [], None, None, None, None
    with open(os.path.join(RACINE, TEXTES[nom]), encoding="utf-8") as f:
        for l in f:
            if not l.startswith("<f"):
                continue
            tete, _, corps = l.partition(">"); tete = tete[1:]
            if "." not in tete:                                            # en-tête de page
                v = dict(x[1:].split("=") for x in corps.split("<!")[1].split(">")[0].split() if x.startswith("$")) if "<!" in corps else {}
                page, feuille, scribe, avant = tete, v.get("Q", "?") + v.get("B", tete), v.get("H"), None
                continue
            place, genre = tete.split(",")[1][0], tete.split(",")[1][1:]
            num = int(tete.split(".")[1].split(",")[0])
            if "<@H=" in corps:
                scribe = corps.split("<@H=")[1][0]
            debut, fin = "<%>" in corps, "<$>" in corps
            texte = nettoyer(corps.strip()); mots, blancs, m, dernier = [], [], "", None
            for c in texte + ".":
                if c in ".,|":
                    if m:
                        if mots:
                            blancs.append(dernier)
                        mots.append(decouper(m)); m, dernier = "", c
                    elif dernier is not None and "., |".index(c) > "., |".index(dernier):
                        dernier = c
                else:
                    m += c
            if not mots:
                avant = None
                continue
            x = dict(page=page, feuille=feuille, scribe=scribe, genre=genre, num=num, fin=fin, debut=debut, vrai_debut=place != "=", mots=mots, blancs=blancs)
            x["suite"] = bool(genre == "P0" and avant and avant["genre"] == "P0" and place in "+*" and not debut and not avant["fin"]
                              and avant["num"] + 1 == num and avant["scribe"] == scribe)
            if genre == "P0":
                r.append(x)
            avant = x
    return r


def partage(lignes_zl):
    alea, E = random.Random(176), {}
    for h in "12":
        n = Counter(x["feuille"] for x in lignes_zl if x["scribe"] == h)
        F = sorted(n); alea.shuffle(F); F = sorted(F, key=lambda f: -n[f])
        E[h] = set(F[0::4]) | set(F[3::4])
    return E


# ---------------------------------------------------------------- épreuve A

def tables(L):
    dedans, entre = Counter(), Counter()
    for x in L:
        for w in x["mots"]:
            if "?" not in w:
                dedans.update(zip(w, w[1:]))
        for a, b, s in zip(x["mots"], x["mots"][1:], x["blancs"]):
            if s == "." and a[-1] != "?" and b[0] != "?":
                entre[a[-1], b[0]] += 1
    r = []
    for c in (dedans, entre):
        g, d, n = Counter(), Counter(), sum(c.values())
        for (a, b), k in c.items():
            g[a] += k; d[b] += k
        r.append(lambda a, b, c=c, g=g, d=d, n=n: math.log((c[a, b] + 1) / (g[a] * d[b] / n + 1)))
    return r


def comparer(L, deux):
    """Deux raccords de la même page, pris dans l'ordre et sans mot commun : l'appariement réel est-il mieux noté que l'autre ?"""
    r, attente = {}, {}
    for x in L:
        for i, s in enumerate(x["blancs"]):
            a, b = x["mots"][i][-1], x["mots"][i + 1][0]
            if s != "." or "?" in (a, b):
                continue
            p = attente.get(x["page"])
            if p is None:
                attente[x["page"]] = (x["num"], i, a, b)
            elif not (p[0] == x["num"] and i == p[1] + 1):
                del attente[x["page"]]
                z = r.setdefault(x["feuille"], [0, 0, 0])
                z[0] += 1
                for k, t in enumerate(deux, 1):
                    e = t(p[2], p[3]) + t(a, b) - t(p[2], b) - t(a, p[3])
                    z[k] += .5 if abs(e) < 1e-9 else float(e > 0)
    return r


def epreuve_A(juges, apprend):
    """juges : lignes d'un scribe ; apprend : lignes d'étude, ou None quand chaque feuille est jugée avec les autres."""
    if apprend is not None:
        return comparer(juges, tables(apprend))
    r = {}
    for f in {x["feuille"] for x in juges}:
        r.update(comparer([x for x in juges if x["feuille"] == f], tables([x for x in juges if x["feuille"] != f])))
    return r


def resume_A(F):
    n, a, b = (sum(v[i] for v in F.values()) for i in range(3))
    return dict(essais=n, mot=round(a / n, 4), vrais=round(b / n, 4), part=round((a / n - .5) / (b / n - .5), 3))


# ---------------------------------------------------------------- épreuve B

def epreuve_B(L, premiere, tirages=2000):
    """Lignes en « q » sous un signe long, lignes sous un signe long, lignes en « q » sous un signe court, lignes sous un signe court ; hasard du oui."""
    couples, page = [], []
    for u, x in zip([None] + L, L):
        if u and x["suite"] and u["vrai_debut"] and x["vrai_debut"] and (premiere or u["suite"]):
            a, b = u["mots"][0][0], x["mots"][0][0]
            if a != "?" and b != "?" and a != "q" and a in COURT + LONG:
                couples.append((a in LONG, b == "q")); page.append(x["page"])
    c = Counter(couples)
    vu = [c[True, True], c[True, True] + c[True, False], c[False, True], c[False, True] + c[False, False]]
    alea, k = random.Random(1), 0
    rang = {}
    for i, p in enumerate(page):
        rang.setdefault(p, []).append(i)
    for _ in range(tirages):
        t = 0
        for I in rang.values():
            q = [couples[i][1] for i in I]; alea.shuffle(q)
            t += sum(1 for i, v in zip(I, q) if v and couples[i][0])
        k += t <= vu[0]
    return vu, round((k + 1) / (tirages + 1), 4)


# ---------------------------------------------------------------- comparaison

ECARTS = [0, 0]


def verifier(quoi, moi, lui, marge=1e-9):
    ECARTS[0] += 1
    if abs(moi - lui) > marge:
        ECARTS[1] += 1; print("DIFFÉRENT", quoi, moi, lui)


def main():
    essais = "--essais" in sys.argv
    with open(os.path.join(ICI, "ESSAIS.json" if essais else "RESULTAT.json"), encoding="utf-8") as f:
        J = json.load(f)
    T = {n: lire(n) for n in TEXTES}; E = partage(T["ZL"])
    if essais:
        for h in "12":
            verifier("feuilles d'étude", sorted(E[h]) == J["feuilles d'étude"][h], True)
    for n, L in T.items():
        par = {h: [x for x in L if x["scribe"] == h] for h in "12345"}
        etude = {h: [x for x in par[h] if x["feuille"] in E[h]] for h in "12"}
        ferme = {h: [x for x in par[h] if h not in E or x["feuille"] not in E[h]] for h in par}
        A = J["épreuve A, feuilles d'étude"][n] if essais else J["épreuve A, " + n]
        tout = {}
        for h in "12" if essais else "123":
            F = epreuve_A(etude[h], None) if essais else epreuve_A(ferme[h], etude.get(h)); tout.update({(h, f): v for f, v in F.items()})
            s, lui = resume_A(F), A["par scribe"][h]; print(n, "A, scribe", h, s)
            for moi, k in (("essais", "essais"), ("mot", "habitudes du mot"), ("vrais", "vrais raccords"), ("part", "part")):
                verifier("A %s %s %s" % (n, h, k), s[moi], lui[k], 1.1e-3 if k == "part" else 1.1e-4)
        s = resume_A(tout); print(n, "A, ensemble", s); verifier("A %s ensemble" % n, s["part"], A["part"], 1.1e-3)
        B = J["épreuve B, feuilles d'étude"][n] if essais else J["épreuve B, " + n]
        lots = {h: etude[h] for h in "12"} if essais else {
            "scribes 4 et 5": ferme["4"] + ferme["5"], "scribe 3": ferme["3"], "scribe 4": ferme["4"], "scribe 5": ferme["5"],
            "scribe 1, déjà vu": ferme["1"], "scribe 2, déjà vu": ferme["2"]}
        for nom, X in lots.items():
            for premiere, k in ((False, "lignes ordinaires"), (True, "avec la première ligne")):
                vu, p = epreuve_B(X, premiere); lui = B[nom][k]; print(n, "B,", nom, "|", k, vu, "hasard", p)
                for i, z in enumerate(lui["sous_long"] + lui["sous_court"]):
                    verifier("B %s %s %s %d" % (n, nom, k, i), vu[i], z)
                if "hasard_du_oui" in lui:
                    e = lui["hasard_du_oui"]                                # calcul exact là-bas, 2 000 tirages ici : quatre écarts-types de marge
                    verifier("B %s %s %s hasard" % (n, nom, k), p, e, 4 * math.sqrt(e * (1 - e) / 2000) + .002)
    print("%d valeurs comparées, %d différentes" % tuple(ECARTS))
    sys.exit(ECARTS[1] > 0)


if __name__ == "__main__":
    main()
