#!/usr/bin/env python3
"""Étude 174, calculs ajoutés après avoir vu la réponse. Ils disent si elle est fragile ; ils ne peuvent pas la changer.

    python3 -B apres_coup.py        écrit APRES_COUP.json
"""
import math
from collections import Counter, defaultdict
from functools import lru_cache

import ordre as O

O.OUVERT = True
B = O.tout_lire()


def table(blocs, ajout, signe=False, sans=()):
    n = Counter((u, v) for _, s in blocs for u, _, v, _ in O.passages(s))

    def sens(u, v):
        t = 0.0 if {u, v} in sans else math.log((n[u, v] + ajout) / (n[v, u] + ajout))
        return (t > 1e-9) - (t < -1e-9) if signe else t
    return sens


def epreuve(place=True, **k):
    """La même épreuve avec un autre réglage. La force attendue est refaite avec ce réglage."""
    N, force = {}, {}

    def noter(blocs, sens):
        F = O.noter(list(blocs), sens)
        return F if place else {f: [x[0] + x[4]] + x[1:] for f, x in F.items()}
    for t in B:
        F = [noter(B[t][b].values(), table(B[t][a].values(), **k)) for a, b in (("1", "2"), ("2", "1"))]
        force[t] = sum(x[0] for f in F for x in f.values()) / sum(x[1] for f in F for x in f.values())
        N[t] = noter(B[t]["3"].values(), table([*B[t]["1"].values(), *B[t]["2"].values()], **k))
    o, n, f, r = O.juger(N, force)
    v = [(sum(N[t][k][0] for t in N if k in N[t]), sum(force[t] * N[t][k][1] for t in N if k in N[t])) for k in sorted(set().union(*N.values()))]
    pas = [i / 100 for i in range(-200, 401)]                               # forces que les huit feuilles n'écartent pas, à 5 % de chaque côté
    garde = [p for p in pas if O.hasard([x - p * m for x, m in v]) > O.SEUIL and O.hasard([p * m - x for x, m in v]) > O.SEUIL]
    return {"hasard du oui": round(o, 4), "force": round(f, 3), "de": garde[0], "à": garde[-1], "réponse": r}


def compter(couples, avant, apres):
    return [sum(k for (u, v), k in couples.items() if u in a and v in b) for a, b in ((avant, apres), (apres, avant))]


def dans_la_ligne(nom, main):
    """Mots voisins à l'intérieur des lignes, sauf le premier mot : (premier signe, premier signe du mot suivant)."""
    return Counter((a[0], b[0]) for x in O.R.lire(nom) if x["main"] == main for a, b, s in zip(x["mots"][1:], x["mots"][2:], x["seps"][1:])
                   if s == "." and a[0] not in O.R.DOUTEUX and b[0] not in O.R.DOUTEUX)


@lru_cache(None)
def ressemblance(a, b):
    """1 si les deux mots sont identiques, 0 si rien n'y est commun : 1 moins le nombre de retouches, rapporté au mot le plus long."""
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1):
            q.append(min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (x != y)))
        p = q
    return 1 - p[-1] / max(len(a), len(b))


def decalages(nom, main, combien=None):
    """Une ligne reprend-elle celle du dessus, décalée de quelques mots ? Ressemblance du mot k + d avec le mot k du dessus, moins celle des mots
    placés au même rang dans les autres lignes de la page. En points sur 100, avec l'erreur type entre feuilles. Jamais appelé pour le scribe 3.
    combien=1 : seulement le premier mot de la ligne du dessus."""
    G = [x for x in O.R.lire(nom) if x["main"] == main]
    net, page, r = lambda w: not O.R.DOUTEUX & set(w), defaultdict(list), {}
    for x in G:
        if not x["debut"]:
            page[x["page"]].append(x)
    for d in range(-3, 4):
        F = defaultdict(lambda: [0.0, 0])
        for a, b in zip(G, G[1:]):
            if not (b["suite"] and not a["debut"] and a["debut_net"] and b["debut_net"]):
                continue
            for k, w in enumerate(a["mots"][:combien]):
                if 0 <= k + d < len(b["mots"]) and net(w) and net(b["mots"][k + d]):
                    c = [x["mots"][k + d] for x in page[a["page"]] if x is not a and x is not b and k + d < len(x["mots"]) and net(x["mots"][k + d])]
                    if c:
                        z = F[a["feuille"]]
                        z[0] += ressemblance(w, b["mots"][k + d]) - sum(ressemblance(w, y) for y in c) / len(c); z[1] += 1
        n = sum(z[1] for z in F.values())
        if not n:
            continue
        m = sum(z[0] for z in F.values()) / n
        r["%+d" % d] = [round(100 * m, 2), round(100 * sum((z[0] - m * z[1]) ** 2 for z in F.values()) ** .5 / n, 2)]
    return r


def par_mot(nom, appris, juge):
    """Les sens appris sur les débuts de ligne se voient-ils aussi entre les deuxièmes mots de deux lignes qui se suivent, les troisièmes, les
    quatrièmes ? Même mesure que l'épreuve, place retirée. Jamais appelé pour le scribe 3."""
    blocs, prises, r = [], {f for f, _ in B[nom]["3"].values()}, {}
    for x in O.R.lire(nom):
        if x["main"] == juge and x["feuille"] not in prises:
            if not (blocs and x["suite"]):
                blocs.append([])
            blocs[-1].append(x)
    sens = O.apprendre(B[nom][appris].values())
    for k in range(4):
        P = []
        for b in blocs:
            s = [x["mots"][k][0] if x["debut_net"] and k < len(x["mots"]) and x["mots"][k][0] not in O.R.DOUTEUX else None for x in b]
            P.append((b[0]["feuille"], [(g, (min(i, 3), min(len(b) - 1 - i, 2))) for i, g in enumerate(s)][1:]))
        F = O.noter(P, sens)
        r["mot %d" % (k + 1)] = dict(pour_mille=O.total(F)["pour_mille"], hasard=round(O.hasard([F[f][0] for f in sorted(F)]), 4))
    return r


if __name__ == "__main__":
    r = {"autres réglages": {
        "celui du protocole": epreuve(ajout=2.0),
        "sans les passages entre o et q, ni entre q et ch": epreuve(ajout=2.0, sans=O.DEVINES),
        "1 ajouté à chaque compte": epreuve(ajout=1.0), "5 ajouté à chaque compte": epreuve(ajout=5.0),
        "chaque passage compte autant": epreuve(ajout=2.0, signe=True), "sans retirer la place": epreuve(place=False, ajout=2.0)}}
    for t in B:
        c = {m: Counter((u, v) for _, s in B[t][m].values() for u, _, v, _ in O.passages(s)) for m in "123"}
        l = {m: dans_la_ligne(t, m) for m in "123"}
        lots = {"o ou d, puis q": ("od", "q"), "q, puis ch ou sh": ("q", ("ch", "sh")), "q, puis y": ("q", "y"), "y, puis o ou d": ("y", "od")}
        r[t] = {nom: {"débuts de ligne": {m: compter(c[m], *g) for m in "123"}, "mots voisins dans la ligne": {m: compter(l[m], *g) for m in "123"}}
                for nom, g in lots.items()}
        r[t]["ressemblance avec la ligne du dessus, selon le décalage"] = {m: decalages(t, m) for m in "12"}
        r[t]["la même, pour le seul premier mot du dessus"] = {m: decalages(t, m, 1) for m in "12"}
        r[t]["l'ordre, mot par mot"] = {"scribe 1": par_mot(t, "2", "1"), "scribe 2": par_mot(t, "1", "2")}
    O.ranger("APRES_COUP.json", r)
