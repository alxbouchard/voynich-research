#!/usr/bin/env python3
"""Étude 171, repères. Dans de vrais textes, quelle part de ce qu'une lettre doit aux précédentes passe à la ligne suivante ?

    python3 -B temoins.py labels.zip     de vrais textes, et le Voynich entre lignes qui ne se suivent pas ; écrit TEMOINS.json
    python3 -B temoins.py --voynich      la même mesure sur le Voynich, une fois le protocole publié ; écrit TOUTES.json

labels.zip est l'archive de l'étude 169, jamais copiée dans le dépôt (voir METHODS.md). De la prose : les courriers des trois scribes de
Nuremberg qui ont le plus écrit. Des vers : la Divine Comédie, et le poème de Macer. Même mesure que ligne.py, étendue à tous les couples de
lettres fréquentes, avec une coupure au hasard par ligne. Deux façons de compter : le mot le plus proche, comme pour k ou t ; tous les mots,
comme pour ch ou sh. Neuf dixièmes du texte choisissent les couples où une lettre appelle, ou évite, la même lettre ; le dernier dixième mesure
la part qui passe. On tourne dix fois. Bibliothèque standard, aucun réseau.
"""
import json, os, random, sys
from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import Pool
from operator import mul

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path[:0] = [ICI, os.path.join(RACINE, "research", "2026-12-25-scribes-de-nuremberg")]
import ligne as A                                                          # noqa: E402

LETTRES, SEUIL, PLIS, TIRAGES = 16, .03, 10, 400                           # signes les plus fréquents ; habitude minimale ; dixièmes ; tirages
LIGNE = {"p", "f", "cph", "cfh", "m", "g"}                                 # signes du Voynich qui dépendent de la ligne (règles 5 et 8) : écartés
FACONS = {"le mot le plus proche, comme pour k ou t": True, "tous les mots, comme pour ch ou sh": False}
TEXTES, SEPT = {}, 2 ** A.PORTEE - 1                                       # nom → pages, chacune une liste de lignes
# Un côté d'une coupure tient en sept bits : le premier est le mot le plus proche. COUPLES[classe][avant << 7 | après] : nombre de couples de mots.
COUPLES = [[sum(1 for i in range(7) if g >> i & 1 for j in range(7) if d >> j & 1 and a <= i + j + 1 <= b) for g in range(128) for d in range(128)]
           for a, b in A.CLASSES.values()]


def places(L, a, b):
    """Où sont, dans la ligne, la première lettre, la seconde, et les mots où l'on ne peut pas choisir : illisibles, deux lettres à la fois, ou
    premier du paragraphe. En bits, lus vers la droite, puis vers la gauche."""
    droite, gauche, dernier = [0, 0, 0], [0, 0, 0], len(L["mots"]) - 1
    for i, w in enumerate(L["mots"]):
        if w is None or i == 0 and L["debut"]:
            k = 2
        else:
            x, y = w.count(a), w.count(b)
            if not x + y:
                continue
            k = 2 if x + y > 1 else 1 if y else 0
        droite[k] |= 1 << i
        gauche[k] |= 1 << dernier - i
    return droite, gauche


def cote(p, mots, proche):
    """Les sept mots qui suivent les premiers « mots », dans ce sens : (première lettre, seconde lettre)"""
    z, u, x = p[0] >> mots & SEPT, p[1] >> mots & SEPT, p[2] >> mots & SEPT
    if proche:
        x = (z | u | x) & -(z | u | x)                                     # le premier mot qui n'est pas vide
        return z & x, u & x
    return z, u


def noter(S, unite, G, D, comparaisons):
    """Gain et place à gagner, pour les deux classes d'écart."""
    if not (G[0] | G[1]) or not (D[0] | D[1]):
        return
    for classe, T in enumerate(COUPLES):
        meme = T[G[0] << 7 | D[0]] + T[G[1] << 7 | D[1]]
        n = meme + T[G[0] << 7 | D[1]] + T[G[1] << 7 | D[0]]
        if n:
            q = []
            for g, d in comparaisons:
                m = T[g[0] << 7 | d[0]] + T[g[1] << 7 | d[1]]
                k = m + T[g[0] << 7 | d[1]] + T[g[1] << 7 | d[0]]
                if k:
                    q.append(m / k)
            if q:
                e, s = sum(q) / len(q), S[classe][unite]
                s[0] += meme - n * e
                s[1] += n * (1 - e)


def un_couple(tache):
    """(suite, façon) → pour chaque classe d'écart, unité → [gain, place à gagner] à l'intérieur des lignes, puis d'une ligne à une autre.
    suites : nom → (combien de lignes plus bas : 1 pour la vraie ligne suivante ; lignes de comparaison)"""
    nom, a, b, suites, toutes = tache
    alea, rien, vide = random.Random("%s %s %s" % (nom, a, b)), (0, 0), lambda: [defaultdict(lambda: [0.0, 0.0]) for _ in A.CLASSES]
    dedans, bout = {f: vide() for f in FACONS}, {(s, f): vide() for s in suites for f in FACONS}
    for P in TEXTES[nom]:
        X, n, L_ = [places(L, a, b) for L in P], len(P), [len(L["mots"]) for L in P]
        C = [range(A.BORD, k - A.BORD + 1) for k in L_]
        C = [c if toutes or not c else [alea.choice(c)] for c in C]
        for f, proche in FACONS.items():
            fin = [cote(x[1], 0, proche) if L["retour"] else rien for x, L in zip(X, P)]
            debut = [rien if L["debut"] else cote(x[0], 0, proche) for x, L in zip(X, P)]
            for i, L in enumerate(P):
                u, k = L["unite"], L_[i]
                for q, (s, autour) in suites.items():
                    if i + s < n:
                        noter(bout[q, f], u, fin[i], debut[i + s], [(fin[i], debut[i + d]) for d in autour if 0 <= i + d < n]
                              + [(fin[i + s - d], debut[i + s]) for d in autour if 0 <= i + s - d < n])
                V = [i + d for d in A.AUTOUR_DEDANS if 0 <= i + d < n and L_[i + d] >= 2 * A.BORD]
                for c in C[i]:
                    G, D, J = cote(X[i][1], k - c, proche), cote(X[i][0], c, proche), [(v, A.coupure(c, k, L_[v])) for v in V]
                    noter(dedans[f], u, G, D, [(G, cote(X[v][0], j, proche)) for v, j in J] + [(cote(X[v][1], L_[v] - j, proche), D) for v, j in J])
    return tache, {(s, f): [{u: d.get(u, [0.0, 0.0]) + b.get(u, [0.0, 0.0]) for u in {**d, **b}} for d, b in zip(dedans[f], v)] for (s, f), v in bout.items()}


def bilan(D, graine):
    """D : un dictionnaire unité → comptes par couple de lettres et par classe d'écart"""
    alea = random.Random(graine)
    U = sorted({u for S in D for u in S}, key=str)
    alea.shuffle(U)
    colonnes, retenues = [], 0
    for S in D:
        v = [S.get(u, (0.0,) * 4) for u in U]
        tout, signe = [sum(z) for z in zip(*v)], []
        for p in range(PLIS):                                              # les neuf autres dixièmes disent si l'habitude existe, et dans quel sens
            g, place = (tout[i] - sum(x[i] for x in v[p::PLIS]) for i in (0, 1))
            signe.append(0 if abs(g) <= SEUIL * place else 1 if g > 0 else -1)
        retenues += sum(map(abs, signe)) / PLIS
        if any(signe):
            colonnes.append([[x[i] * (abs(signe[j % PLIS]) if i % 2 else signe[j % PLIS]) for j, x in enumerate(v)] for i in range(4)])

    def valeur(poids):
        gagne = attendu = place = 0.0
        for c in colonnes:
            a, b, g, p = [sum(map(mul, poids, x)) for x in c]
            if b > 0:
                gagne, attendu, place = gagne + g, attendu + a / b * p, place + p
        return gagne / attendu if attendu > 0 else None, attendu / place, gagne / place

    def tirage():
        n = Counter(alea.choices(range(len(U)), k=len(U)))
        return [n[i] for i in range(len(U))]
    v = valeur([1] * len(U))
    m = sorted(x for x in (valeur(tirage())[0] for _ in range(TIRAGES)) if x is not None)
    return {"habitudes retenues": round(retenues), "à l'intérieur": v[1], "au bout des lignes": v[2], "part qui passe": v[0],
            "marge": [m[int(.025 * len(m))], m[int(.975 * len(m)) - 1]]}


def voynich():
    X = {}
    for nom in A.R.FICHIERS:
        X["Voynich, " + nom] = [dict(page=(L["page"], L["main"]), unite=L["feuille"] + L["main"], retour=L["retour"], debut=L["debut"],
                                     mots=[None if set(w) & A.R.DOUTEUX else w for w in L["mots"]]) for L in A.R.lire(nom) if L["main"] in A.SCRIBES]
    return X


def mesurer(X, suites):
    """X : nom → lignes ; suites : nom → les suites de lignes à mesurer (voir un_couple)"""
    taches, R = [], defaultdict(list)
    for nom, T in X.items():
        P = defaultdict(list)
        for L in T:
            P[L["page"]].append(L)
        TEXTES[nom] = list(P.values())
        f = Counter(s for L in T for w in L["mots"] if w for s in set(w) - (LIGNE if "Voynich" in nom else set()))
        lettres = [s for s, _ in sorted(f.items(), key=lambda z: (-z[1], z[0]))[:LETTRES]]
        taches += [(nom, a, b, suites[nom], "Voynich" in nom) for a, b in combinations(lettres, 2) if .2 < f[a] / (f[a] + f[b]) < .8]
    with Pool(min(4, os.cpu_count() or 1), partager, (TEXTES,)) as p:
        for (nom, _, _, _, _), S in p.imap(un_couple, taches, chunksize=2):
            for (q, f), v in S.items():
                R[nom + q, f] += v
        r = defaultdict(dict)
        for (nom, f), b in zip(R, p.starmap(bilan, [(S, A.GRAINE) for S in R.values()], chunksize=1)):
            r[nom][f] = b
    return r


def partager(T):
    TEXTES.update(T)


SUITE = {"": (1, A.AUTOUR), ", " + A.SANS_DEUX: (1, (-3, -1, 3))}
LOIN = {", %d lignes plus bas" % s: (s, (s - 2, s - 1, s + 1, s + 2)) for s in range(4, 9)}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--voynich":
        X, fichier = voynich(), "TOUTES.json"
        r = mesurer(X, dict.fromkeys(X, SUITE))
    else:
        import etalonnage as E, nuremberg as N
        L = N.lignes(N.lire(sys.argv[1], (2, 3, 4, 5)), "L")
        X, fichier = {"prose, scribe %s de Nuremberg" % m: [l for l in L if l["main"] == m] for m in ("N9", "N1", "N7")}, "TEMOINS.json"
        D = E.dante()
        X["vers, Dante"], X["vers, Dante, recoupé trois mots plus loin"] = E.en_lignes(D), E.en_lignes(E.couper_plus_loin(D))
        X["vers, Macer"] = E.en_lignes(E.macer())
        suites = dict.fromkeys(X, SUITE)
        for nom, T in voynich().items():
            X[nom], suites[nom] = T, LOIN
        r = mesurer(X, suites)
    with open(os.path.join(ICI, fichier), "w", encoding="utf-8") as f:
        json.dump(A.ranger(r), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(fichier, "écrit")


if __name__ == "__main__":
    main()
