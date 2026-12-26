#!/usr/bin/env python3
"""Étude 166, essais ajoutés APRÈS le résultat. Ils sont exploratoires et ne changent aucune réponse du protocole.

A. LA DISTANCE. Chaque ligne est rangée selon son écart avec la ligne du dessus, en interlignes ordinaires de la page : jusqu'à 1,25, jusqu'à 2, plus loin.
   Combien de p et f parmi les grandes lettres, sous le texte du dessus puis après sa fin ? Et combien de t parmi les k et t ?
   On donne aussi ce que ferait le hasard si, dans chaque ligne, les mêmes lettres étaient redistribuées entre les mêmes places. Après la fin de la ligne
   du dessus, reste-t-il du texte plus haut ? Et, dans les lignes ordinaires, de combien t, p et f montent plus haut que les k de leur ligne.
B. LA FRAGILITÉ. La question 1, sans une ligne, sans une page, puis sans une feuille pliée. Elles quittent le compte mais peuvent encore prêter, comme
   dans le protocole.
C. D'AUTRES FAÇONS DE COMPTER. Question 2 : p et f séparés. Questions 1 et 2 : un témoin, la place au-dessous de la ligne, qui ne sert à rien à une lettre
   qui monte. Elle est mesurée comme celle du dessus, sur les mêmes lignes et les mêmes lettres, queues mises à part. Puis avec elles, au-dessus.
   Question 3 : d'autres classes de place. Et, sous le texte, là où la place dépasse 1,5, combien de p et f dans les autres lignes de chaque scribe,
   et chez les scribes simulés de l'étalonnage ?
   Question 4 a : d'où vient le surplus des mots, et résiste-t-il aux conditions de la question 1 ?
D. L'ARRÊT NET. À rang égal depuis le début du paragraphe, un mot encore sur la première ligne porte-t-il plus souvent p ou f qu'un mot déjà passé à la
   deuxième ? Un texte versé d'un modèle aux lignes différentes ne montrerait pas d'arrêt au bout de la ligne. cph et cfh comptent avec p et f.
E. LES QUEUES. t et cth ont une boucle à gauche. k et ckh n'en ont qu'à droite. Quand la queue d'un y, d'un q ou d'un m descend de la ligne du dessus,
   tombe-t-elle aussi souvent sur eux que sur les autres lettres ? Lignes ordinaires, sous du texte, premier mot exclu.
   1. L'indice : combien de fois une queue tombe sur la moitié gauche de la lettre, contre les autres lettres de la même ligne. 100 = autant qu'elles.
      Une zone témoin, plus loin à droite, montre ce que donne la même mesure là où rien ne gêne.
   2. Le profil : le même indice, de 15 en 15 pixels à gauche et à droite du milieu de la lettre.
   3. k et t ensemble : si le scribe écrivait k à la place de t, ou si les transcripteurs prenaient ce t pour un k, l'ensemble resterait à 100.
   Le premier est aussi refait avec les seuls mots que la carte situe, pour t.
   4. Les mots jumeaux : le même mot avec k ou avec t, comme okaiin et otaiin. Où tombent les queues ? Chaque paire de mots pèse ab/(a + b).

    python3 -B apres_coup.py               calcule et écrit APRES_COUP.json (une minute environ)
    python3 -B apres_coup.py --verifier    recalcule et compare

Bibliothèque standard seule, aucun réseau. Lignes, positions, textes et règle de décision viennent de dessus.py."""
import json, os, random, sys
from collections import Counter, defaultdict
from math import ceil, comb, fsum
from multiprocessing import Pool
from statistics import mean, median

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import dessus as D

PRES, LOIN = 1.25, 2.0                   # interlignes : la limite de 1,25 était déjà dans dessus.py (« écrites plus bas »), 2 est le plafond du protocole
CLASSES = ("toutes", "proche", "moyenne", "loin")
DESSUS, TEMOIN = (-35, 5), (40, 80)      # où tombe la queue, en pixels depuis le milieu de la lettre : sur sa moitié gauche, puis plus loin à droite
CASES = [(g, g + 15) for g in range(-128, 120, 15)]
AUTOUR = [(-115, -75), (-75, -35), (-35, 5), (5, 35), (35, 75), (75, 115)]
TIRAGES = 2000
QUEUES = {"q", "y", "m", "g", "j"}


# ------------------------------------------------------------------ A. la distance

def ranger(B, L):
    e = B.ecart(L)
    return "proche" if e <= PRES else "moyenne" if e <= LOIN else "loin"


def ou(B, L, x):
    """« sous » le texte de la ligne du dessus, ou « après » sa fin, à 8 pixels près. None : avant son début."""
    return "sous" if B.couvre(L, x) else "après" if x > B.pages[L["page"]][L["k"] - 1]["droit"] + D.MARGE else None


def distances(cas):
    """{classe : lignes, feuilles, puis pour p et f, et pour t : [trouvés, sur combien] sous le texte et après sa fin}, l'écart en points entre ces deux
    parts, avec sa fourchette sur les feuilles, et le hasard dans la ligne."""
    hs, sorte, texte = cas
    B, r = D.livre(), {}
    for classe in CLASSES:
        ls = [L for h in hs for L in B.choisir(h, sorte) if classe in ("toutes", ranger(B, L))]
        x = {"lignes": len(ls), "feuilles": len({(L["main"], L["feuille"]) for L in ls})}
        for nom, cherche, parmi in (("p et f parmi k, t, p, f", D.PF, D.PF + D.KT), ("t parmi k et t", ("t",), D.KT)):
            total, lignes, feuilles = {"sous": [0, 0], "après": [0, 0]}, [], defaultdict(lambda: [0] * 4)
            for L in ls:
                n = {"sous": [0, 0], "après": [0, 0]}
                for place, s in ((ou(B, L, x), s) for x, s, _, _ in D.lettres(L, texte)):
                    if place and s in parmi:
                        n[place][0] += s in cherche
                        n[place][1] += 1
                for c in n:
                    total[c] = [a + b for a, b in zip(total[c], n[c])]
                lignes.append((n["sous"][0], n["sous"][0] + n["après"][0], n["sous"][1], n["sous"][1] + n["après"][1]))
                cle = L["main"], L["feuille"]
                feuilles[cle] = [a + b for a, b in zip(feuilles[cle], n["sous"] + n["après"])]
            x[nom] = {**total, "après moins sous, en points": points([v for _, v in sorted(feuilles.items())]), "dans la ligne": hasard(lignes)}
        r[classe] = x
    return cas, r


def points(feuilles):
    """feuilles : [[trouvés sous le texte, sur combien, trouvés après sa fin, sur combien]]. Part après moins part sous, et sa fourchette."""
    ecart = lambda t: 100 * t[2] / t[3] - 100 * t[0] / t[1] if t[1] and t[3] else None
    vrai, alea, r = ecart([sum(c) for c in zip(*feuilles)]) if feuilles else None, random.Random(1), []
    if vrai is None or len(feuilles) < 4:
        return None
    for _ in range(TIRAGES):
        x = ecart([sum(c) for c in zip(*(feuilles[int(alea.random() * len(feuilles))] for _ in feuilles))])
        if x is not None:
            r.append(x)
    return [round(vrai, 1) + 0.0, [round(x, 1) + 0.0 for x in bornes(r)]]


def plus_haut(h):
    """Premières lignes, grandes lettres après la fin de la ligne du dessus : à combien d'interlignes est le premier texte plus haut ? D'après la même
    règle que la place : il passe au-dessus de la lettre, à 8 pixels près, sur la même photo."""
    B, n = D.livre(), Counter()
    for L in B.choisir(h, "première"):
        for x, s, _, rangs in D.lettres(L, "ZL"):
            if ou(B, L, x) == "après":
                e = [(D.ligne(L, x, rangs) - D.ligne(U, x)) / B.interligne[L["page"]] for U in B.pages[L["page"]][:L["k"] - 1]
                     if U["photo"] == L["photo"] and U["gauche"] - D.MARGE <= x <= U["droit"] + D.MARGE]
                n["aucun" if not e else "jusqu'à 1,25" if e[-1] <= PRES else "jusqu'à 2" if e[-1] <= LOIN else "jusqu'à 3" if e[-1] <= 3 else "plus loin"] += 1
    return h, {c: n[c] for c in ("jusqu'à 1,25", "jusqu'à 2", "jusqu'à 3", "plus loin", "aucun")}


def hasard(lignes):
    """lignes : [(trouvés sous le texte, trouvés, lettres sous le texte, lettres)]. Lignes qui ont les deux sortes de lettres et de places, trouvés sous
    le texte, attendus si les lettres étaient redistribuées dans leur ligne, chances sur 1 000 000 d'en trouver aussi peu."""
    utiles, d = [t for t in lignes if 0 < t[1] < t[3] and 0 < t[2] < t[3]], {0: 1.0}
    for _, r, c, n in utiles:
        e = defaultdict(float)
        for k in range(max(0, r + c - n), min(r, c) + 1):
            for s, p in d.items():
                e[s + k] += p * comb(c, k) * comb(n - c, r - k) / comb(n, r)
        d = e
    vu = sum(t[0] for t in utiles)
    return {"lignes": len(utiles), "sous": vu, "attendu": round(fsum(r * c / n for _, r, c, n in utiles), 1),
            "sur un million": round(1e6 * fsum(p for s, p in d.items() if s <= vu), 1)}


def monter(h):
    """Lignes ordinaires, haut de la boîte du mot au-dessus de la ligne d'écriture : de combien, en %, t puis p et f dépassent les k de la même ligne.
    On compare deux moyennes de hauteurs. Une moyenne de rapports, ligne par ligne, serait gonflée quand une ligne n'a qu'un k."""
    B, r = D.livre(), {}
    for nom, lettres in (("t", ("t",)), ("p et f", D.PF)):
        f, n = defaultdict(lambda: [0.0, 0.0]), 0
        for L in B.choisir(h, "ordinaire"):
            v = D.hauteurs(L)
            a, k = [y for s, _, _, y in v if s in lettres], [y for s, _, _, y in v if s == "k"]
            if a and k:
                p, m = len(a) * len(k) / (len(a) + len(k)), fsum(k) / len(k)
                n += 1
                f[L["feuille"]][0] += p * fsum(a) / len(a)
                f[L["feuille"]][1] += p * m
        v, alea = [x for _, x in sorted(f.items())], random.Random(1)
        moyenne = lambda x: 100 * (fsum(a for a, _ in x) / fsum(b for _, b in x) - 1)
        tires = bornes([moyenne([v[int(alea.random() * len(v))] for _ in v]) for _ in range(TIRAGES)])
        r[nom] = {"lignes": n, "plus haut que k, en %": round(moyenne(v), 1), "fourchette": [round(x, 1) for x in tires]}
    return h, r


def limites(h):
    """D'autres limites que 1,25 : combien de k, de t, puis de p et f, sous le texte et après sa fin, dans les premières lignes écrites au plus à cette
    distance de la précédente."""
    B, r = D.livre(), {}
    for limite in (1.0, 1.1, 1.2, 1.25, 1.3, 1.4, 1.5):
        n = {"sous": Counter(), "après": Counter()}
        for L in B.choisir(h, "première"):
            if B.ecart(L) <= limite:
                for x, s, _, _ in D.lettres(L, "ZL"):
                    if ou(B, L, x):
                        n[ou(B, L, x)]["pf" if s in D.PF else s] += 1
        r["jusqu'à %s" % str(limite).replace(".", ",")] = {c: [x["k"], x["t"], x["pf"]] for c, x in n.items()}
    return h, r


# ------------------------------------------------------------------ B. la fragilité

def terrains(h):
    """{(texte, prêteuses de la même feuille ?) : [(page, ligne, fiche)]}, comme à la question 1."""
    B, r = D.livre(), {}
    for proches in (False, True):
        T = D.Terrain(B, h, "première", proches=proches)
        for t in D.TEXTES:
            r[t, proches] = [(L["page"], L["num"], f) for L in T.lignes for f in D.Terrain.comparer(seule(T, L), D.choix, t)]
    return r


def seule(T, L):
    """Le même terrain, où une seule ligne répond. Les autres prêtent toujours."""
    U = object.__new__(D.Terrain)
    U.__dict__.update(T.__dict__, lignes=[L])
    return U


def sans(cas):
    """La réponse à la question 1 du scribe h sans une ligne ("ligne", page, numéro), sans une page, sans une feuille, ou telle quelle ()."""
    h, quoi, fiches = cas
    reste = {c: [f for page, num, f in x if quoi not in (("ligne", page, num), ("page", page), ("feuille", f[0]))] for c, x in fiches.items()}
    v = {c: D.surplus(x, D.GRAINE + int(h)) for c, x in reste.items()}
    reponse = D.ensemble([D.confirmer(D.repondre(v[t, False], D.MOITIE["premières lignes", h]), v[t, True]) for t in D.TEXTES])
    a, b = v["ZL", False], v["ZL", True]
    nom = "%s ligne %s" % quoi[1:] if quoi[:1] == ("ligne",) else " ".join(quoi)
    return {"sans": nom, "propre": a["propre"], "fourchette": a["fourchette"], "tirages": a["tirages aussi bons sur 1000"],
            "tirages, même feuille": b.get("tirages aussi bons sur 1000"), "réponse": reponse}


# ------------------------------------------------------------------ C. d'autres façons de compter

class Autour(D.Terrain):
    """Le témoin. Les lignes suivies d'une ligne ordinaire, et leurs lettres qui passent aussi au-dessus d'elle. cote : « dessus », la place du protocole,
    ou « dessous », la même mesure entre la ligne et la suivante, qui n'était pas encore écrite. Dans les deux cas, la ligne de la lettre est mesurée sans
    son mot, et la voisine sans ses mots à moins de 40 pixels. Les queues sont laissées de côté, sauf si queues vaut « oui » : au-dessus seulement."""

    def __init__(self, B, h, sorte, cote, queues="non"):
        super().__init__(B, h, sorte, queues=queues)
        self.cote, self.suite = cote, {}
        for L in self.lignes:
            v = B.pages[L["page"]]
            if L["k"] + 1 < len(v) and v[L["k"] + 1]["photo"] == L["photo"] and B.sorte(v[L["k"] + 1]) == "ordinaire":
                self.suite[id(L)] = v[L["k"] + 1]
        self.lignes = [L for L in self.lignes if id(L) in self.suite]
        self.preteuses = {id(L): [E for E in self.preteuses[id(L)] if id(E) in self.suite] for L in self.lignes}

    def entre(self, E, x):
        """x est-il sous la ligne E et au-dessus de la suivante ?"""
        N = self.suite[id(E)]
        return self.livre.couvre(N, x) and N["gauche"] - D.MARGE <= x <= N["droit"] + D.MARGE

    def dessous(self, E, x, rangs=()):
        if not self.entre(E, x) or self.couvert and not self.livre.couvre(E, x):
            return None
        N = self.suite[id(E)]
        voisins = [i for i, (_, a, z, _) in enumerate(N["situes"]) if a - 40 <= x <= z + 40]
        return min(D.PLAFOND, (D.ligne(N, x, voisins) - D.ligne(E, x, rangs)) / self.livre.interligne[E["page"]])

    def places(self, L, x, rangs):
        if self.cote == "dessus":
            return super().places(L, x, rangs)
        cle = id(L), x, rangs
        if cle not in self.memoire:
            bloc = lambda E: self.livre.bloc[E["page"], E["photo"]]      # la même position relative, comme dans le protocole
            g, d = bloc(L)
            f = lambda E: x if (E["page"], E["photo"]) == (L["page"], L["photo"]) else bloc(E)[0] + (x - g) * (bloc(E)[1] - bloc(E)[0]) / (d - g)
            self.memoire[cle] = self.dessous(L, x, rangs), [self.dessous(E, f(E)) for E in self.preteuses[id(L)]]
        return self.memoire[cle]

    def visibles(self, L, points):
        return [c for c in super().visibles(L, points) if self.entre(L, c[0])]


def court(r):
    return {"surplus propre": r["propre"], "fourchette": r["fourchette"], "tirages sur 1000": r.get("tirages aussi bons sur 1000"), "lignes": r["lignes"]}


def mots(oui):
    """Les mots que « oui » choisit, contre tous les autres mots de la ligne."""
    return lambda L, texte: [((a + z) / 2, rangs, oui(w)) for w, a, z, rangs in L[texte] if rangs]


def devant(lettres):
    return lambda w: any(s in lettres and t in D.CH for s, t in zip(w, w[1:]))


def mesures(L, texte):
    """Question 4 a avec les seuls mots que la carte situe. Les autres sont placés entre leurs voisins."""
    return [c for c in D.mots(L, texte) if all(L["situes"][i][3] for i in c[1])]


QUESTION_4A = {
    "telle quelle": (D.mots, {}), "pch et fch contre tous les autres mots": (mots(devant(D.PF)), {}),
    "kch et tch contre tous les autres mots": (mots(devant(D.KT)), {}),
    "tous les mots en ch ou sh contre les autres": (mots(lambda w: bool(set(w) & set(D.CH))), {}), "mots situés seulement": (mesures, {}),
    "emprunter à la même feuille": (D.mots, {"proches": True}), "sous le texte seulement": (D.mots, {"couvert": True})}


def moins(a, b):
    """L'écart entre deux surplus, avec sa fourchette sur les feuilles."""
    n = defaultdict(lambda: [0.0] * 4)
    for i, fiches in enumerate((a, b)):
        for feuille, p, vrai, faux in fiches:
            n[feuille][2 * i] += vrai - mean(faux)
            n[feuille][2 * i + 1] += p
    comptes = [c for _, c in sorted(n.items())]
    ecart = lambda c: 100 * (c[0] / c[1] - c[2] / c[3]) if c[1] and c[3] else None
    tires = D.P.refaire(comptes, D.P.tirages(len(comptes), TIRAGES, D.GRAINE), ecart)
    return [round(ecart([sum(c) for c in zip(*comptes)]), 1) + 0.0, D.P.milieu_95(tires)]


def autrement(cas):
    """Une autre façon de compter, chez un scribe : des fiches pour la question 4 a, un surplus pour la question 2, trois pour le témoin."""
    question, nom, h = cas
    B = D.livre()
    if question == "4 a":
        camps, options = QUESTION_4A[nom]
        T = D.Terrain(B, h, "première", **options)
        return cas, {t: T.comparer(camps, t) for t in D.TEXTES}
    camps = D.parmi(lambda L, s, i: s != ("f" if "p seul" in nom else "p" if "f seul" in nom else None))
    if question == "témoin":
        sorte, r = "première" if "première" in nom else "ordinaire", {}
        T = {"dessus": Autour(B, h, sorte, "dessus"), "dessous": Autour(B, h, sorte, "dessous"),
             "dessus, queues comptées": Autour(B, h, sorte, "dessus", "oui")}
        paires = [[(a, b) for x, rangs, _ in T["dessus"].visibles(L, camps(L, "ZL"))
                   for a, b in [[T[c].places(L, x, rangs)[0] for c in ("dessus", "dessous")]] if b is not None] for L in T["dessus"].lignes]
        for t in D.TEXTES:
            f = {c: x.comparer(camps, t) for c, x in T.items()}
            r[t] = {**{"au-" + c: court(D.surplus(x, D.GRAINE + int(h))) for c, x in f.items()},
                    "au-dessus moins au-dessous": moins(f["dessus"], f["dessous"]),
                    "au-dessus, queues comptées, moins au-dessous": moins(f["dessus, queues comptées"], f["dessous"])}
        ecarts = [(a - mean(u for u, _ in v), b - mean(u for _, u in v)) for v in paires if len(v) > 1 for a, b in v]
        xy, xx, yy = (fsum(e[i] * e[j] for e in ecarts) for i, j in ((0, 1), (0, 0), (1, 1)))
        return cas, {**r, "corrélation des deux places, d'une grande lettre à l'autre de la ligne, ZL": round(xy / (xx * yy) ** 0.5, 2) + 0.0}
    T, r = D.Terrain(B, h, "ordinaire", **{"queues": "non"} if "sans les queues" in nom else {}), {}
    for t in D.TEXTES:
        repond = [L for L in T.lignes if D.Terrain.comparer(seule(T, L), camps, t)]
        r[t] = {**court(D.surplus(T.comparer(camps, t), D.GRAINE + int(h))),
                "lettres comparées à k et t": sum(oui for L in repond for *_, oui in T.visibles(L, camps(L, t)))}
    return cas, r


QUESTION_2 = ("p seul", "f seul", "p et f, sans les queues", "p seul, sans les queues")
TEMOINS = [(h, "premières lignes, p et f") for h in "123"] + [("3", "lignes ordinaires, p et f"), ("3", "lignes ordinaires, p seul")]
DECOUPAGES = {"du protocole": (0.85, 1.0, 1.2, 1.5), "de 0,1 en 0,1": (0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5),
              "de 0,15 en 0,15": (0.75, 0.9, 1.05, 1.2, 1.35, 1.5), "de 0,25 en 0,25": (0.75, 1.0, 1.25, 1.5),
              "trois classes": (0.9, 1.2, 1.5), "deux classes": (1.0, 1.5), "jusqu'à 1,4": (0.85, 1.0, 1.2, 1.4), "jusqu'à 1,7": (0.85, 1.0, 1.2, 1.5, 1.7)}


def places_du_3(_):
    """Question 3, scribe 3, avec d'autres classes de place. Les classes au-delà de la dernière borne ne sont pas comparées, comme dans le protocole."""
    B, r = D.livre(), {}
    T = {s: D.Terrain(B, "3", s) for s in ("première", "ordinaire")}
    P = {(s, t): D.places_connues(T[s], t) for s in T for t in D.TEXTES}
    garde = D.CLASSES, D.COMPAREES
    for nom, bornes_ in DECOUPAGES.items():
        D.CLASSES, D.COMPAREES = bornes_ + (99.0,), len(bornes_)
        v = {t: D.a_place_egale(P["première", t], P["ordinaire", t], D.GRAINE + 3) for t in D.TEXTES}
        r[nom] = {**{t: [x["fois plus"], x["fourchette"]] for t, x in v.items()}, "réponse": D.ensemble([D.juger_a_place_egale(x) for x in v.values()])}
    D.CLASSES, D.COMPAREES = garde
    return r


def au_large(h):
    """Sous le texte, là où la place dépasse 1,5 : combien de p et f parmi les grandes lettres des lignes ordinaires, et combien en attendrait-on si, à
    place égale, de 0,1 en 0,1, ils y étaient aussi fréquents que dans les premières lignes du même scribe ? Les endroits sans texte au-dessus sont laissés
    de côté : la carte ne montre pas les dessins, et il lui manque des mots. La fourchette de l'écart vient des feuilles."""
    B, r = D.livre(), {}
    for t in D.TEXTES:
        n = defaultdict(lambda: defaultdict(lambda: [0, 0]))      # {feuille : {(sorte, classe de place) : [p et f, grandes lettres]}}
        for sorte in ("première", "ordinaire"):
            for L in D.Terrain(B, h, sorte).lignes:
                for x, s, _, rangs in D.lettres(L, t):
                    place = B.place(L, x, rangs) if s in D.PF + D.KT and B.couvre(L, x) else 0
                    if place > 1.5:
                        c = n[L["feuille"]][sorte, 6 if place >= D.PLAFOND else ceil(round(10 * (place - 1.5), 9))]
                        c[0] += s in D.PF
                        c[1] += 1

        def compter(feuilles):
            c = defaultdict(lambda: [0, 0])
            for f in feuilles:
                for k, v in n[f].items():
                    c[k] = [a + b for a, b in zip(c[k], v)]
            v = [(c["ordinaire", i], c["première", i]) for i in range(1, 7) if c["ordinaire", i][1] and c["première", i][1]]
            return sum(o[0] for o, _ in v), sum(o[1] for o, _ in v), fsum(o[1] * p[0] / p[1] for o, p in v), [sum(p[i] for _, p in v) for i in (0, 1)]

        feuilles, alea = sorted(n), random.Random(1)
        vus, sur, attendus, premieres = compter(feuilles)
        tires = [compter([feuilles[int(alea.random() * len(feuilles))] for _ in feuilles]) for _ in range(TIRAGES)]
        ecarts = bornes([100 * (a - c) / b for a, b, c, _ in tires if b])
        r[t] = {"p et f": vus, "grandes lettres": sur, "attendus": round(attendus, 1), "premières lignes, mêmes places, [p et f, grandes lettres]": premieres,
                "écart en points": round(100 * (vus - attendus) / sur, 1), "fourchette": [round(x, 1) for x in ecarts]}
    return h, r


def au_large_simule(h):
    """Combien de p et f aux mêmes endroits chez les scribes simulés de l'étalonnage, question 3 ? Ils voient la vraie place, et leurs lettres sont rangées
    selon la place mesurée. Dans les lignes ordinaires, une grande place mesurée est souvent une erreur : un scribe qui ne suit que la place y met donc
    peu de p et de f. On relit les essais de dessus.py en remplaçant un instant son calcul par ce compte."""
    B, vus = D.livre(), []
    large = [place > 1.5 and dessous for _, places, _, couvert, *_ in D.placer(D.Terrain(B, h, "ordinaire"), D.ou_les_lettres)
             for place, dessous in zip(places, couvert)]

    def compter(_, ordinaires, *__):
        vus.append(sum(pf for (_, pf, _), ici in zip(ordinaires, large) if ici))
        return {"fois plus": 1.0, "fourchette": [1.0, 1.0]}

    garde, D.a_place_egale = D.a_place_egale, compter
    try:
        noms = list(D.simuler_a_place_egale(h, B, random.Random(1)))
    finally:
        D.a_place_egale = garde
    n = len(vus) // len(noms)
    essais = {nom: vus[i * n:(i + 1) * n] for i, nom in enumerate(noms)}
    return h, {nom: {"p et f, en moyenne": round(fsum(v) / n, 1), "95 essais sur 100": bornes(v)} for nom, v in essais.items()}


# ------------------------------------------------------------------ D. l'arrêt net

def arret(cas):
    """Les paragraphes dont les deux premières lignes se suivent. Premier mot de chaque ligne exclu, comme partout. haut : seulement en haut de la page,
    où personne n'a eu à choisir où commençait le paragraphe. Les bouts des deux lignes ne sont comparés que sur une même photo, et si une troisième ligne
    suit : sinon la deuxième est la dernière du paragraphe, souvent plus courte."""
    h, texte, haut = cas
    B, textes = D.livre(), {n: {(L["page"], L["num"]): L for L in v} for n, v in D.livre().textes.items()}
    pf, seuls = lambda w: any(set(s) & set("pf") for s in w), lambda w: any(s in D.PF for s in w)       # avec ou sans cph et cfh
    bouts, rangs, marge, n, purs = defaultdict(lambda: [0] * 4), defaultdict(lambda: defaultdict(lambda: [0] * 4)), [], 0, [0, 0]
    for v in B.pages.values():
        for a, b, c in zip(v, v[1:], v[2:] + [None]):
            if not (a["main"] == b["main"] == h and a["ouvre"] and b["ouvre"] is False) or haut and a["k"]:
                continue
            x, y = ([w for w, _ in D.P.mots_entiers(textes[texte][L["page"], L["num"]])] for L in (a, b))
            n += 1
            purs = [purs[0] + sum(map(seuls, x[1:][-2:])), purs[1] + sum(map(seuls, y[1:3]))]
            for w in x[1:][-2:]:
                bouts[a["feuille"]][0] += pf(w)
                bouts[a["feuille"]][1] += 1
            for w in y[1:3]:
                bouts[a["feuille"]][2] += pf(w)
                bouts[a["feuille"]][3] += 1
            for i, w in enumerate(x):
                if i:
                    rangs[a["feuille"]][i][0] += pf(w)
                    rangs[a["feuille"]][i][1] += 1
            for i, w in enumerate(y):
                if i:
                    rangs[a["feuille"]][len(x) + i][2] += pf(w)
                    rangs[a["feuille"]][len(x) + i][3] += 1
            if c is not None and c["ouvre"] is False and a["photo"] and a["photo"] == b["photo"]:
                marge.append((a["droit"] - b["droit"]) / D.SIGNE[h])
    feuilles, alea = sorted(rangs), random.Random(1)

    def parts(fs):
        t = [sum(bouts[f][i] for f in fs) for i in range(4)]
        e = defaultdict(lambda: [0] * 4)
        for f in fs:
            for i, c in rangs[f].items():
                e[i] = [p + q for p, q in zip(e[i], c)]
        e = [(min(c[1], c[3]), c[0] / c[1], c[2] / c[3]) for c in e.values() if c[1] >= 5 and c[3] >= 5]
        poids = sum(p for p, *_ in e)
        egal = [100 * sum(p * c[j] for p, *c in e) / poids for j in (0, 1)] if poids else [None, None]
        return [100 * t[0] / t[1], 100 * t[2] / t[3], *egal], t

    vrai, compte = parts(feuilles)
    tires = [parts([feuilles[int(alea.random() * len(feuilles))] for _ in feuilles])[0] for _ in range(TIRAGES // 2)]
    marge.sort()
    un = lambda x: round(x, 1) + 0.0
    dire = lambda i: None if vrai[i] is None else [un(vrai[i]), [un(x) for x in bornes([t[i] for t in tires if t[i] is not None])]]
    quoi = ("au bout de la première ligne", "au début de la suivante", "à rang égal, première ligne", "à rang égal, ligne suivante")
    return cas, {
        "paragraphes": n, "deux derniers mots de la première ligne, [avec p ou f, mots]": compte[:2], "deux mots de la ligne suivante, de même": compte[2:],
        "en %": {q: dire(i) for i, q in enumerate(quoi)},
        "p et f seuls, sans cph ni cfh, en %": [un(100 * purs[0] / compte[1]), un(100 * purs[1] / compte[3])],
        "bout de la première ligne moins bout de la deuxième, en signes": {
            "lignes": len(marge), "médiane": un(median(marge)), "la moitié entre": [un(marge[len(marge) // 4]), un(marge[3 * len(marge) // 4])],
            "à un signe près, en %": round(100 * sum(abs(x) <= 1 for x in marge) / len(marge))}}


# ------------------------------------------------------------------ E. les queues

def famille(s):
    """ckh, cth, cph, cfh portent la même grande lettre que k, t, p, f. Les suites de e ou de i comptent ensemble."""
    if len(s) > 1 and set(s) & set("ktpf"):
        return "c%sh" % next(x for x in s if x in "ktpf")
    return "e" if set(s) == {"e"} else "i" if set(s) == {"i"} else s


def lignes(B, h, situes=False):
    """Les lignes ordinaires d'un scribe : feuille, transcription, queues du dessus, et mots, chacun avec ses signes, puis ceux qui sont sous le texte.
    situes : seulement les mots que la carte situe."""
    for L in B.choisir(h, "ordinaire"):
        U = B.pages[L["page"]][L["k"] - 1]
        q = [a + (j + 0.5) / len(w) * (z - a) for w, a, z, _ in U["situes"] for j, s in enumerate(w) if s in QUEUES]
        for t in D.TEXTES:
            mots = [[(s, a + (j + 0.5) / len(w) * (z - a)) for j, s in enumerate(w)] for w, a, z, rangs in L[t]
                    if rangs and (not situes or all(L["situes"][i][3] for i in rangs))]
            yield L["feuille"], t, q, [(w, [(famille(s), x) for s, x in w if B.couvre(L, x)]) for w in mots]


def touche(q, x, zone):
    return any(zone[0] <= u - x < zone[1] for u in q)


def bornes(v):
    v = sorted(v)
    return [v[int(0.025 * len(v))], v[int(0.975 * len(v))]]


def indice(ls, dedans, zone):
    """Une ligne compte si elle a des lettres étudiées et d'autres. Rend 100 fois le rapport des deux parts, et sa fourchette sur les feuilles."""
    f = defaultdict(lambda: [0.0, 0.0])
    for feuille, q, mots in ls:
        v = [lettre for _, w in mots for lettre in w]
        a, c = [x for s, x in v if dedans(s)], [x for s, x in v if not dedans(s)]
        if a and c:
            p = len(a) * len(c) / (len(a) + len(c))
            f[feuille][0] += p * sum(touche(q, x, zone) for x in a) / len(a)
            f[feuille][1] += p * sum(touche(q, x, zone) for x in c) / len(c)
    v = [x for _, x in sorted(f.items())]
    total = [sum(x) for x in zip(*v)]
    if not v or not total[1]:
        return None
    alea, r = random.Random(1), []
    for _ in range(TIRAGES):
        s = [sum(x) for x in zip(*(v[int(alea.random() * len(v))] for _ in v))]
        if s[1]:
            r.append(100 * s[0] / s[1])
    return [round(100 * total[0] / total[1]), [round(x) for x in bornes(r)]]


def jumeaux(ls):
    """{mot sans sa grande lettre : {feuille : {"k" ou "t" : [mots, puis combien ont une queue dans chaque zone]}}}"""
    r = defaultdict(lambda: defaultdict(lambda: {s: [0] * (1 + len(AUTOUR)) for s in "kt"}))
    for feuille, q, mots in ls:
        for w, sous in mots:
            g = [j for j, (s, _) in enumerate(w) if s in ("k", "t")]
            if len(g) == 1 and not any(set(s) & set("pf") for s, _ in w) and w[g[0]] in sous:
                s, x = w[g[0]]
                n = r["".join("*" if j == g[0] else c for j, (c, _) in enumerate(w))][feuille][s]
                n[0] += 1
                for i, zone in enumerate(AUTOUR):
                    n[1 + i] += touche(q, x, zone)
    return {w: {f: {s: list(v) for s, v in d.items()} for f, d in x.items()} for w, x in r.items()}


def peser(par, fois):
    """Part des mots en t, puis en k, avec une queue dans chaque zone. par : {scribe : jumeaux}, fois : combien de fois compte chaque feuille."""
    r, total, n = [[0.0, 0.0] for _ in AUTOUR], 0.0, [0, 0, 0]
    for h, x in par.items():
        for d in x.values():
            s = {c: [sum(fois[h, f] * v[c][i] for f, v in d.items()) for i in range(1 + len(AUTOUR))] for c in "tk"}
            if s["t"][0] and s["k"][0]:
                p = s["t"][0] * s["k"][0] / (s["t"][0] + s["k"][0])
                total, n = total + p, [n[0] + 1, n[1] + s["t"][0], n[2] + s["k"][0]]
                for i in range(len(AUTOUR)):
                    for j, c in enumerate("tk"):
                        r[i][j] += p * s[c][1 + i] / s[c][0]
    return n, [[100 * a / total, 100 * b / total] for a, b in r] if total else None


def comparer_jumeaux(par):
    """Écart entre les mots en t et les mêmes mots en k, zone par zone, avec sa fourchette sur les feuilles de chaque scribe."""
    feuilles = {h: sorted({f for d in x.values() for f in d}) for h, x in par.items()}
    n, vrai = peser(par, Counter({(h, f): 1 for h, x in feuilles.items() for f in x}))
    alea, ecarts = random.Random(1), [[] for _ in AUTOUR]
    for _ in range(TIRAGES // 4):
        _, v = peser(par, Counter((h, x[int(alea.random() * len(x))]) for h, x in sorted(feuilles.items()) for _ in x))
        for e, (a, b) in zip(ecarts, v):
            e.append(a - b)
    zones = [{"zone": z, "t": round(a, 1), "k": round(b, 1), "écart": round(a - b, 1) + 0.0, "fourchette": [round(x, 1) + 0.0 for x in bornes(e)]}
             for z, (a, b), e in zip(AUTOUR, vrai, ecarts)]
    return {"paires": n[0], "mots en t": n[1], "mots en k": n[2], "zones": zones}


def un_scribe(h):
    B = D.livre()
    ls = {t: [] for t in D.TEXTES}
    for feuille, t, q, mots in lignes(B, h):
        ls[t].append((feuille, q, mots))
    r = {"indice": {}, "k et t": {}, "profil": {}, "jumeaux": {}, "situés": {
        t: indice([(f, q, mots) for f, u, q, mots in lignes(B, h, True) if u == t], lambda x: x == "t", DESSUS) for t in D.TEXTES}}
    for t in D.TEXTES:
        n = Counter(s for _, _, mots in ls[t] for _, w in mots for s, _ in w)
        r["indice"][t] = {s: {"lettres": n[s], "dessus": indice(ls[t], lambda x: x == s, DESSUS), "témoin": indice(ls[t], lambda x: x == s, TEMOIN)}
                          for s in sorted(n, key=lambda s: (-n[s], s)) if n[s] >= 90}
        r["k et t"][t] = indice(ls[t], lambda x: x in ("k", "t"), DESSUS)
        r["jumeaux"][t] = jumeaux(ls[t])
    for s in ("t", "cth", "k", "ckh"):
        r["profil"][s] = [indice(ls["ZL"], lambda x: x == s, c)[0] for c in CASES]
    return h, r


# ------------------------------------------------------------------ tout

def calculer():
    nom = lambda hs: "scribe " + hs if len(hs) == 1 else "scribes 1 et 2" if hs == "12" else "les trois"
    with Pool() as p:
        a = p.map(distances, [(hs, sorte, t) for sorte in ("première", "ordinaire") for hs in ("12", "1", "2", "3") for t in D.TEXTES], 1)
        hauteurs, autres, dessus = ({nom(h): x for h, x in p.map(f, "123", 1)} for f in (monter, limites, plus_haut))
        fiches = dict(zip("12", p.map(terrains, "12")))
        cas = [(h, quoi, fiches[h]) for h in "12" for quoi in [()] + sorted({("ligne", x, y) for v in fiches[h].values() for x, y, _ in v}) + sorted(
            {("page", x) for v in fiches[h].values() for x, *_ in v}) + sorted({("feuille", f[0]) for v in fiches[h].values() for *_, f in v})]
        b = list(zip(cas, p.map(sans, cas, 1)))
        essais = [("2", x, "3") for x in QUESTION_2] + [("témoin", x, h) for h, x in TEMOINS] + [("4 a", x, h) for x in QUESTION_4A for h in "12"]
        c = dict(p.map(autrement, essais, 1))
        egal, large, faux = p.map(places_du_3, [0])[0], dict(p.map(au_large, "123", 1)), dict(p.map(au_large_simule, "123", 1))
        net = p.map(arret, [(h, t, haut) for haut in (False, True) for h in "123" for t in D.TEXTES], 1)
        par = dict(p.map(un_scribe, "123"))
        groupes = [(t, hs) for t in D.TEXTES for hs in ("1", "2", "3", "123")]
        d = p.map(comparer_jumeaux, [{h: par[h]["jumeaux"][t] for h in hs} for t, hs in groupes], 1)
    distance, deux, stop = {}, {t: {} for t in D.TEXTES}, {}
    for (hs, sorte, t), x in a:
        distance.setdefault("lignes ordinaires" if sorte[0] == "o" else "premières lignes", {}).setdefault(nom(hs), {})[t] = x
    for (t, hs), x in zip(groupes, d):
        deux[t][nom(hs)] = x
    for (h, t, haut), x in net:
        stop.setdefault("haut des pages" if haut else "tous les paragraphes", {}).setdefault(nom(h), {})[t] = x
    sens = lambda h: [t - fsum(g) / len(g) for *_, (_, _, t, g) in fiches[h]["ZL", False]]
    fragile = {nom(h): {"telle quelle": next(x for c, x in b if c[:2] == (h, ())),
                        "lignes au-dessus de 0, au-dessous (ZL)": [sum(x > 0 for x in sens(h)), sum(x < 0 for x in sens(h))],
                        "la réponse change": [x for c, x in b if c[0] == h and c[1] and x["réponse"] != "oui"],
                        "essais": {"une " + q: sum(c[0] == h and c[1][:1] == (q,) for c, _ in b) for q in ("ligne", "page", "feuille")}}
               for h in "12"}
    surplus = lambda x, hs, t: court(D.surplus([f for h in hs for f in c["4 a", x, h][t]], D.GRAINE))
    return {"étude": 166, "statut": "ajouté après le résultat, exploratoire",
            "A. la distance": {**distance, "premières lignes, d'autres limites, ZL : [k, t, p et f]": autres,
                               "premières lignes, après la fin de la ligne du dessus : interlignes jusqu'au premier texte plus haut": dessus,
                               "hauteur, lignes ordinaires": hauteurs},
            "B. la question 1, sans une ligne, sans une page ou sans une feuille": fragile,
            "C. d'autres façons de compter": {
                "question 2, scribe 3": {x: c["2", x, "3"] for x in QUESTION_2},
                "témoin, la place au-dessous": {"scribe %s, %s" % (h, x): c["témoin", x, h] for h, x in TEMOINS},
                "question 3, scribe 3, fois plus": egal,
                "question 3, sous le texte, place au-dessus de 1,5": {nom(h): {**x, "scribes simulés": faux[h]} for h, x in large.items()},
                "question 4 a": {x: {nom(hs): {t: surplus(x, hs, t) for t in D.TEXTES} for hs in ("12", "1", "2")} for x in QUESTION_4A}},
            "D. l'arrêt net": stop,
            "E. les queues": {
                "zones, en pixels depuis le milieu de la lettre": {"dessus": DESSUS, "témoin": TEMOIN},
                "1. indice, 100 = comme les autres lettres de la ligne": {nom(h): x["indice"] for h, x in par.items()},
                "1 bis. t, avec les seuls mots que la carte situe": {nom(h): x["situés"] for h, x in par.items()},
                "2. profil, ZL": {"cases": CASES, **{nom(h): x["profil"] for h, x in par.items()}},
                "3. k et t ensemble": {nom(h): x["k et t"] for h, x in par.items()},
                "4. mots jumeaux, % avec une queue dans la zone": deux}}


def main():
    if sys.argv[1:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    f = os.path.join(ICI, "APRES_COUP.json")
    r = json.loads(json.dumps(calculer(), ensure_ascii=False))
    if "--verifier" in sys.argv:
        ok = json.load(open(f, encoding="utf-8")) == r
        print("APRES_COUP.json", "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(f, "w", encoding="utf-8") as s:
        json.dump(r, s, ensure_ascii=False, indent=1)
        s.write("\n")
    print("APRES_COUP.json écrit")


if __name__ == "__main__":
    main()
