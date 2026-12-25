#!/usr/bin/env python3
"""Étude 177. Second programme : il relit lui-même les deux transcriptions et recompte, avec d'autres ciseaux, sans rien prendre à inventer.py.

    python3 -B recompte.py --essais    feuilles d'étude, comparées à ESSAIS.json
    python3 -B recompte.py             feuilles fermées et scribe 3, comparés à RESULTAT.json

SES CISEAUX : il choisit au hasard deux endroits de la page où la main est dans le même état, et il échange les deux fins de mots. Il recommence des
milliers de fois. L'autre programme tire directement, au hasard, un texte entier. Les moyennes doivent se rejoindre.
"""
import importlib.util, itertools, json, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
GRANDES = {"p", "t", "k", "f", "cph", "cth", "ckh", "cfh"}
TIRAGES, FAUX = 40, 40


def lecteur():
    """Le lecteur du second programme de l'étude 176, écrit sans regarder celui du premier."""
    s = importlib.util.spec_from_file_location("recompte_176", os.path.join(RACINE, "research", "2026-12-25-recette", "recompte.py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def ordinaires(L):
    """Page par page, (ligne, mot) : les mots lisibles, ni premiers ni derniers, hors première ligne de paragraphe, loin d'un dessin ; « qok » devient « ok »."""
    P, feuille = defaultdict(list), {}
    for n, x in enumerate(L):
        feuille[x["page"]] = x["feuille"]
        for i in range(1, len(x["mots"]) - 1):
            w = x["mots"][i]
            if not x["debut"] and "?" not in w and x["blancs"][i - 1] != "|" and x["blancs"][i] != "|":
                P[x["page"]].append((n, w[1:] if w[:2] == ["q", "o"] and len(w) > 2 else w))
    return P, feuille


def etat(w, i):
    """L'état de la main au rang i du mot : les deux derniers signes, et si une grande lettre est déjà passée."""
    return tuple((["<", "<"] + w[:i])[-2:]), any(a in GRANDES for a in w[:i])


def echanges(mots, alea, tours):
    """Les ciseaux : prendre au hasard deux endroits de la page où la main est dans le même état, échanger les deux fins de mots, recommencer.
    « tours » : nombre d'échanges tentés pour chaque signe de la page. Rend le texte obtenu après chaque tour."""
    suite, meme, debuts = [], defaultdict(list), []                         # suite[x] = (signe écrit à l'endroit x, endroit d'après)
    for w in mots:
        debuts.append(len(suite))
        for i, a in enumerate(w + ["."]):
            meme[etat(w, i)].append(len(suite)); suite.append((a, len(suite) + 1))
    groupes = [l for l in meme.values() if len(l) > 1]; poids = list(itertools.accumulate(map(len, groupes)))
    for n in tours:
        for l in alea.choices(groupes, cum_weights=poids, k=n * len(suite)) if groupes else ():
            a, b = l[int(alea.random() * len(l))], l[int(alea.random() * len(l))]
            if a == b or any(y in chemin(suite, x) for x, y in ((a, b), (b, a))):     # deux endroits du même mot : rien
                continue
            suite[a], suite[b] = suite[b], suite[a]
        yield [tuple(suite[x][0] for x in chemin(suite, d)[:-1]) for d in debuts]


def chemin(suite, x):
    """Les endroits par où passe la main, de x à la fin du mot."""
    r = [x]
    while suite[x][0] != ".":
        x = suite[x][1]; r.append(x)
    return r


def differents(textes):
    return sum(len(set(t)) for t in textes), len(set().union(*textes))


def un_signe(a, b):
    """Peut-on passer de l'un à l'autre en ajoutant, retirant ou remplaçant un seul signe ?"""
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    a, b = sorted((a, b), key=len)
    return len(b) == len(a) + 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def paires(rangs, textes):
    r = [0, 0]
    for R, T in zip(rangs, textes):
        par = defaultdict(list)
        for n, w in zip(R, T):
            if len(w) > 2:
                par[n].append(w)
        for n, l in par.items():
            autres = [(u, v) for i, u in enumerate(l) for v in l[i + 1:]] + [(u, v) for d in (1, 2) for u in l for v in par.get(n + d, [])]
            r[0] += sum(u == v for u, v in autres); r[1] += sum(un_signe(u, v) for u, v in autres if u != v)
    return r


def inventer(P, feuille, part, alea):
    """Son propre faux livre : habitudes de la feuille, plus une part de mots recopiés dans la page."""
    suite = defaultdict(list)
    for p, l in P.items():
        for _, w in l:
            for i, a in enumerate(w + ["."]):
                suite[feuille[p], etat(w, i)].append(a)
    r = {}
    for p, l in P.items():
        page = []
        for n, _ in l:
            if page and alea.random() < part:
                w = alea.choice(page)[1]
            else:
                w = []
                while True:
                    a = alea.choice(suite[feuille[p], etat(w, len(w))])
                    if a == ".":
                        break
                    w = w + [a]
            page.append((n, w))
        r[p] = page
    return r


def travail(t):
    nom, h, P, feuille, part, k = t
    alea = random.Random("%s %s %s %d" % (nom, h, part, k)); P = {p: [(n, list(w)) for n, w in l] for p, l in P.items()}
    if part is not None:
        P = inventer(P, feuille, part, alea)
    pages, rangs = [[w for _, w in l] for l in P.values()], [[n for n, _ in l] for l in P.values()]
    v = differents([[tuple(w) for w in l] for l in pages]); n = 10 if part is None else 3
    s = list(zip(*(echanges(l, alea, [4] + [2] * (n - 1)) for l in pages)))
    F = [differents(x) for x in s]
    return t[:2] + (part,), [[100 * (f[i] / v[i] - 1) for f in F] for i in (0, 1)], [paires(rangs, x) for x in s] if part is None else None


# ---------------------------------------------------------------- comparaison

ECARTS = [0, 0]


def verifier(quoi, moi, lui, marge=1e-9):
    ECARTS[0] += 1; loin = abs(moi - lui) > marge; ECARTS[1] += loin
    if loin or marge > 1e-3:
        print("%-9s %-62s %9.2f %9.2f   marge %.2f" % ("DIFFÉRENT" if loin else "ok", quoi, moi, lui, marge))


def marge(v, n_lui):
    """Quatre fois le hasard de la différence entre sa moyenne et la nôtre."""
    m = sum(v) / len(v); e = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** .5
    return m, 4 * e * (1 / len(v) + 1 / n_lui) ** .5


def main():
    essais = "--essais" in sys.argv; R = lecteur()
    with open(os.path.join(ICI, "ESSAIS.json" if essais else "RESULTAT.json"), encoding="utf-8") as f:
        J = json.load(f)
    T = {n: R.lire(n) for n in R.TEXTES}; E = R.partage(T["ZL"]); taches, reel = [], {}
    choix = lambda n, h: [x for x in T[n] if x["scribe"] == h and (h in E and x["feuille"] in E[h]) == essais]
    for n in T:
        for h in "12" if essais else "123":
            P, feuille = ordinaires(choix(n, h)); reel[n, h] = P
            taches += [(n, h, P, feuille, None, k) for k in range(TIRAGES // 10)] + [(n, h, P, feuille, p, k) for p in (0, .1) for k in range(FAUX)]
    A, D = defaultdict(lambda: [[], []]), defaultdict(list)
    with Pool() as p:
        for t, x, d in p.imap_unordered(travail, taches):
            for i in (0, 1):
                A[t][i] += x[i] if t[2] is None else [sum(x[i]) / len(x[i])]
            D[t[:2]] += d or []
    for (n, h), P in sorted(reel.items()):
        lui = J["copie, liste, écho"]["scribe %s, %s" % (h, n)]; nom = "scribe %s, %s, " % (h, n)
        mots = [[tuple(w) for _, w in l] for l in P.values()]; v = differents(mots)
        verifier(nom + "mots", sum(map(len, mots)), lui["vrai texte"]["mots"])
        for i, ou in enumerate(("par page", "en tout")):
            verifier(nom + "mots différents " + ou, v[i], lui["vrai texte"][ou]["vrai"])
            m, e = marge(A[n, h, None][i], 100); verifier(nom + "ajout des ciseaux, %s, en %%" % ou, m, lui["vrai texte"][ou]["ajout"], e)
        for part, k in ((0, "sans_copie"), (.1, "dix_sur_cent")):
            m, e = marge(A[n, h, part][0], 100); verifier(nom + "ajout par page, %d mots recopiés sur 100" % (100 * part), m, lui["A"][k], e)
        vrai = paires([[i for i, _ in l] for l in P.values()], mots)
        for i, q in enumerate(("identiques", "à un signe près")):
            verifier(nom + "paires " + q, vrai[i], lui["D"][q]["vrai"])
            m, e = marge([x[i] for x in D[n, h]], 200); verifier(nom + "paires %s, après les ciseaux" % q, m, lui["D"][q]["ciseaux"], e)
    for h, l in J["feuilles jugées, puis « ailleurs »"].items():
        L = [x for x in T["ZL"] if x["scribe"] == h]; s = Counter()
        lis = lambda F: [tuple(w) for x in L if x["feuille"] in F for w in x["mots"] if "?" not in w]
        for juge, ailleurs in l:
            M, autres = lis(juge), set(lis(ailleurs)); c = Counter(M)
            s.update({"mots différents": len(c) / len(l), "part écrite une seule fois": sum(k == 1 for k in c.values()) / len(c) / len(l),
                      "mots qui existent ailleurs": sum(k for w, k in c.items() if w in autres) / len(M) / len(l),
                      "mots différents qui existent ailleurs": len(set(c) & autres) / len(c) / len(l),
                      "part des dix plus fréquents": sum(sorted(c.values())[-10:]) / len(M) / len(l)})
        for k, z in s.items():
            verifier("scribe %s, vocabulaire du manuscrit, %s" % (h, k), z, J["vocabulaire"][h]["manuscrit"][k], 6e-5)
    print("%d valeurs comparées, %d différentes" % tuple(ECARTS))
    sys.exit(ECARTS[1] > 0)


if __name__ == "__main__":
    main()
