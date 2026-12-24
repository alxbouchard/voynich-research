#!/usr/bin/env python3
"""`p` et `f` viennent surtout dans la première ligne des paragraphes : c'est la règle 8. Vont-ils là où il y a de la place au-dessus ?

La place au-dessus d'un point va de la ligne d'écriture de la ligne du dessus à celle du mot, moins la queue qui descend là. Elle est comptée
en interlignes ordinaires de la page. Le SURPLUS compare deux sortes de lettres ou de mots dans une même ligne : combien de place l'une a-t-elle
de plus que l'autre, en moyenne ? On refait le calcul en mettant au-dessus la ligne d'un autre paragraphe, et on retire ce surplus « emprunté ».
Le reste est le surplus PROPRE : il vient de la vraie ligne du dessus, pas d'une habitude de position. Une ligne ne compte que si la place y change.

1. PREMIÈRES LIGNES : p et f ont-ils plus de place que k et t ? (scribes 1 et 2 ; le 3 est déjà ouvert, il sert de contrôle)
   1 bis. La même question sous le texte seulement : est-ce la place, ou le fait de n'avoir rien au-dessus ? (scribe 2)
2. LIGNES ORDINAIRES : la même question, sous le texte seulement. (scribes 2 et 3)
3. À PLACE ÉGALE : la place au-dessus de la lettre donnerait-elle à elle seule aussi peu de p et f dans les lignes ordinaires ? (scribe 3)
4. LES MOTS : la place attire-t-elle les mots en k, t, p ou f devant ch ou sh, quelle que soit la lettre ? Et là où il y a de la place, les mots
   en kch et tch manquent-ils, comme si p n'était qu'un k plus haut ? (scribes 1 et 2 réunis)
5. LA HAUTEUR : la même lettre monte-t-elle plus haut là où il y a de la place ? (scribes 1 et 2)
L'étalonnage montre qu'on ne pourrait pas trancher pour le scribe 1 à la question 2, ni pour les scribes 1 et 2 à la question 3 : leurs chiffres
sont donnés sans réponse.

Bibliothèque standard seule, aucun réseau. Le texte est lu avec le programme de l'étude 163, les positions avec celui de l'étude 165.
La carte des mots est celle de Ryan Allen (CC BY 4.0).

    python3 -B dessus.py etalonner    mesure de la place, contrôle sur le scribe 3, scribes simulés    -> ETALONNAGE.json
    python3 -B dessus.py mesurer      la réponse                                                       -> RESULTAT.json
    ajouter --verifier                recalcule et compare avec le fichier déjà enregistré

« etalonner » ne dit rien de la réponse. Chez les scribes 1 et 2, et dans les lignes ordinaires du 3, il sait où sont les grandes lettres et
lesquelles se ressemblent dans une ligne, mais il ne dit jamais lesquelles ont le plus de place. Il lit les hauteurs sans les comparer à la place.
"""
import csv, hashlib, json, math, os, random, sys
from collections import defaultdict
from functools import lru_cache
from multiprocessing import Pool
from statistics import mean, median, pstdev

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-23-place-a-droite"))
import place as P  # noqa: E402

R, TEXTES, SCRIBES = P.R, ("ZL", "IT"), ("1", "2", "3")
GRAINE, TIRAGES = 20261224, 10000
PF, KT, CH = ("p", "f"), ("k", "t"), ("ch", "sh")
PLAFOND = 2.0                  # interlignes : au-delà, plus de place ne compte plus (choisi sur le scribe 3)
RARE = 25                      # « oui » demande moins de 25 tirages de lignes empruntées sur 1 000 qui font aussi bien
SIGNE = {"1": 37.0, "2": 32.0, "3": 31.0, "4": 33.0, "5": 33.0}   # pixels : largeur d'un signe quand la ligne n'en dit rien (1 à 3 : étude 165)
VOISIN, RAYON, MARGE = 200.0, 35.0, 8.0     # pixels : portée d'un mot sur la ligne d'écriture, d'une queue, débord d'une ligne
VARIE = 0.05                   # interligne : une ligne ne compte que si la place y change de plus que cela, d'une lettre à l'autre
# Scribes simulés. Les trois pentes redonnent, sur les 21 pages ouvertes du scribe 3, ce qu'on y a mesuré.
LETTRES, MOTS, HAUTEUR = 3.0, 1.4, 19.0     # par interligne de place : score des lettres, score des mots, hauteur en %
NUS = 0.75                     # de même, score des mots en kch et tch parmi les mots sans p ni f
ASSEZ = 1.75                   # interlignes : au-delà, plus de place n'attire plus de p ni de f chez le scribe simulé
PART = {"1": 0.37, "2": 0.34, "3": 0.24}    # part de p et f parmi les grandes lettres des premières lignes, comptée sur une copie aux mots mélangés
AILLEURS = {"1": 36, "2": 86, "3": 75}      # nombre de p et f dans les lignes ordinaires, compté de même
PART_DES_MOTS, DONT_PF = 0.18, 0.6          # part des mots qui portent k, t, p ou f devant ch ou sh, et part de p et f parmi ces lettres
SANS_TEXTE = 1.33              # score de plus là où rien n'est écrit au-dessus : 238 p et f sur 676 grandes lettres, contre 104 sur 826 sous le texte
DISPERSION = {"1": 12.0, "2": 17.5, "3": 17.0}      # écart-type, en %, des hauteurs d'une même lettre dans une ligne (voir l'étalonnage)
# La limite du « non » : la moitié de ce qu'on attend si le lien est le même que chez le scribe 3, arrondie au demi-point.
MOITIE = {("premières lignes", "1"): 6.5, ("premières lignes", "2"): 7, ("sous le texte seulement", "1"): 0.5, ("sous le texte seulement", "2"): 3.5,
          ("lignes ordinaires", "1"): 1, ("lignes ordinaires", "2"): 2.5, ("lignes ordinaires", "3"): 2.5,
          ("les mots", "12"): 3.5, ("la forme seule", "12"): 3, ("la hauteur", "1"): 7, ("la hauteur", "2"): 6.5}
SOUS, FEUILLE = "sous le texte seulement", "emprunter à la même feuille"
INSUFFISANT, SUFFISANT = 4.0, 5.0           # à place mesurée égale : au-dessus de 4 fois, elle ne suffit pas ; sous 5 fois, elle pourrait suffire
JUGES = {"2": "23", "3": "3"}  # scribes jugés aux questions 2 et 3 ; pour les autres, on ne pourrait pas trancher
ESSAIS, PETITS = 600, 400      # scribes simulés : nombre d'essais, et de tirages de feuilles à chaque essai


# ------------------------------------------------------------------ 1. où sont les mots

def situer(L, carte):
    """La photo de la ligne et ses mots : (signes, gauche, droite, boîte ou None). Un mot absent de la carte est placé entre ses voisins, ou au bout."""
    b = P.boites(L, carte)
    photos = {c["image"] for _, _, c in b if c}
    if len(photos) != 1:                                    # aucun mot sur la carte, ou une ligne à cheval sur deux photos
        return None, []
    mots, boite = [w for w, _, _ in b], [c["ink"] if c else None for _, _, c in b]
    ok = [i for i, q in enumerate(boite) if q]
    v = [(boite[i][2] - boite[i][0]) / len(mots[i]) for i in ok if len(mots[i]) >= 3]
    signe = median(v) if len(v) >= 3 else SIGNE[L["main"]]
    v = [boite[i + 1][0] - boite[i][2] for i in ok if i + 1 in ok and 0 <= boite[i + 1][0] - boite[i][2] < 4 * signe]
    blanc = median(v) if len(v) >= 3 else 0.9 * signe
    r = [(mots[i], float(q[0]), float(q[2]), q) if q else None for i, q in enumerate(boite)]
    for a, z in zip(ok, ok[1:]):                            # entre deux mots connus : largeurs ordinaires, étirées ou serrées pour tenir
        if z == a + 1:
            continue
        f = (boite[z][0] - boite[a][2]) / (blanc + sum(signe * len(mots[k]) + blanc for k in range(a + 1, z)))
        x = boite[a][2]
        for k in range(a + 1, z):
            r[k] = (mots[k], x + blanc * f, x + (blanc + signe * len(mots[k])) * f, None)
            x = r[k][2]
    for k in range(ok[0] - 1, -1, -1):
        r[k] = (mots[k], r[k + 1][1] - blanc - signe * len(mots[k]), r[k + 1][1] - blanc, None)
    for k in range(ok[-1] + 1, len(mots)):
        r[k] = (mots[k], r[k - 1][2] + blanc, r[k - 1][2] + blanc + signe * len(mots[k]), None)
    return photos.pop(), r


def queues_du_mot(w):
    """Ce qui peut descendre sous la ligne : q, puis m, g ou j (au bout, ou ailleurs), puis y (au bout, ou ailleurs)."""
    m = "m" if w[-1] in ("m", "g", "j") else "M" if set(w) & {"m", "g", "j"} else ""
    y = "y" if w[-1] == "y" else "Y" if "y" in w else ""
    return ("q" if "q" in w else "") + m + y or "-"


# ------------------------------------------------------------------ 2. la ligne d'écriture

def mediane_ponderee(v):
    v, total, s = sorted(v), sum(p for _, p in v), 0.0
    for x, p in v:
        s += p
        if s >= total / 2 * (1 - 1e-9):                     # un milliardième de tolérance : sinon les égalités dépendent de la version de Python
            return x


def droite(b):
    """Droite par des points (x, y, poids) : médiane pondérée des pentes, puis des hauteurs."""
    m, pentes = 0.0, [((y2 - y1) / (x2 - x1), abs(x2 - x1) * min(p1, p2)) for i, (x1, y1, p1) in enumerate(b) for x2, y2, p2 in b[i + 1:] if abs(x2 - x1) > 100]
    if len(pentes) >= 3:
        borne = 0.05 if max(x for x, _, _ in b) - min(x for x, _, _ in b) > 400 else 0.03
        m = max(-borne, min(borne, mediane_ponderee(pentes)))
    return m, mediane_ponderee([(y - m * x, p) for x, y, p in b])


def ligne(L, x, sans=(), moitie=None):
    """Hauteur de la ligne d'écriture en x : la droite, corrigée par les mots voisins. Les mots de rang « sans » ne comptent pas.
    moitie : ne garder que les mots de rang pair (0) ou impair (1), pour mesurer l'erreur."""
    points = [q for q in L["points"] if q[3] % 2 == moitie] if moitie is not None else L["points"]
    m, c = L["droite"] if moitie is None or not points else droite([(a, y, p) for a, y, p, _ in points])
    s = p = 0.0
    for a, y, poids, i in points:
        u = (a - x) / VOISIN
        if i in sans or abs(u) >= 3:
            continue
        ecart = y - m * a - c
        k = poids * math.exp(-u * u / 2) * (14 / abs(ecart) if abs(ecart) > 14 else 1)
        s, p = s + k * ecart, p + k
    return m * x + c + s / (p + 0.1)


def poser(lignes):
    """Longueur habituelle des queues de chaque scribe, puis ligne d'écriture de chaque ligne. Trois passages."""
    queue, flou = defaultdict(dict), defaultdict(dict)
    pour = lambda L, tour: [((a + z) / 2, q[3] - queue[L["main"]].get(c, 0.0), 1 / max(3.0, flou[L["main"]].get(c, 8.0)), i)
                            for i, (w, a, z, q) in enumerate(L["situes"]) if q for c in [queues_du_mot(w)] if tour or c == "-"]
    for tour in range(3):
        restes = defaultdict(list)
        for L in lignes:
            bas = [(a, y, p) for a, y, p, _ in pour(L, tour)] or [((a + z) / 2, q[3] - 15.0, 0.1) for w, a, z, q in L["situes"] if q]
            L["droite"] = m, c = droite(bas)
            for w, a, z, q in L["situes"]:
                if q:
                    restes[L["main"], queues_du_mot(w)].append(q[3] - m * (a + z) / 2 - c)
        for (h, c), v in restes.items():
            if len(v) >= 15:
                queue[h][c] = median(v)
                flou[h][c] = 1.4826 * median(abs(x - queue[h][c]) for x in v)
        for h, q in queue.items():
            zero = q.get("-", 0.0)
            for c in q:
                q[c] -= zero
    for L in lignes:
        L["points"] = pour(L, 1)
        L["queues"] = [(a + (j + 0.5) / len(w) * (z - a), queue[L["main"]].get(s if s in "qy" else "m", 0.0))
                       for w, a, z, _ in L["situes"] for j, s in enumerate(w) if s in ("q", "y", "m", "g", "j")]
        L["gauche"], L["droit"] = L["situes"][0][1], L["situes"][-1][2]
    return queue


def interlignes(pages):
    """Écart médian entre deux lignes ordinaires de la page (quatre couples au moins), sinon celui du scribe."""
    tous, haut = defaultdict(list), {}
    for page, lignes in pages.items():
        v = []
        for a, b in zip(lignes, lignes[1:]):
            if a["photo"] and a["photo"] == b["photo"] and b["ouvre"] is False:
                g, d = max(a["gauche"], b["gauche"]), min(a["droit"], b["droit"])
                e = ligne(b, (g + d) / 2) - ligne(a, (g + d) / 2)
                if d - g > 100 and 25 < e < 200:
                    v.append(e)
        tous[lignes[0]["main"]] += v
        haut[page] = median(v) if len(v) >= 4 else None
    scribe = {h: median(v) for h, v in tous.items() if v}
    return {p: e or scribe.get(pages[p][0]["main"]) for p, e in haut.items()}, scribe


# ------------------------------------------------------------------ 3. la place au-dessus

def separees():
    """Les lignes devant lesquelles ZL note un titre, une ligne centrée ou un autre texte (genre P, mais pas P0) : il n'est pas dans les lignes du dessus."""
    r, autre = set(), False
    with open(os.path.join(RACINE, R.FICHIERS["ZL"]), encoding="utf-8") as f:
        for brut in f:
            m = R.LOCUS.match(brut)
            if m:
                page, num, _, genre, _ = m.groups()
                if genre == "P0" and autre:
                    r.add((page, int(num)))
                autre = genre[0] == "P" and genre != "P0" or autre and genre != "P0"
            elif R.PAGE.match(brut):
                autre = False
    return r


class Livre:
    """Les lignes situées, page par page, et la place au-dessus de chaque point."""

    def __init__(self):
        carte, self.pages = P.ouvrir_la_carte(), defaultdict(list)
        self.textes = {n: R.lire(n) for n in TEXTES}
        autre, coupees = {(L["page"], L["num"]): L for L in self.textes["IT"]}, separees()
        for L in self.textes["ZL"]:
            L["photo"], L["situes"] = situer(L, carte)
            e = autre.get((L["page"], L["num"]))
            # la ligne ouvre-t-elle un paragraphe ? None : ZL et IT ne sont pas d'accord, ou un autre texte la sépare de la ligne du dessus
            L["ouvre"] = L["debut"] if e and e["debut"] == L["debut"] and (L["page"], L["num"]) not in coupees else None
            self.pages[L["page"]].append(L)
        for lignes in self.pages.values():
            for k, L in enumerate(lignes):
                L["k"] = k
        self.lignes = [L for v in self.pages.values() for L in v if L["photo"]]
        self.queue = poser(self.lignes)
        self.interligne, self.scribe = interlignes(self.pages)
        self.bloc = {}
        for page, photo in {(L["page"], L["photo"]) for L in self.lignes}:
            g, d = (sorted(L[bout] for L in self.pages[page] if L["photo"] == photo) for bout in ("gauche", "droit"))
            self.bloc[page, photo] = g[len(g) // 4], d[3 * len(d) // 4]
        for L in self.lignes:                               # les mots de chaque transcription : (signes, gauche, droite, rangs des mots de ZL)
            L["ZL"] = [(w, a, z, (i,)) for i, (w, a, z, _) in enumerate(L["situes"])][1:]
            L["IT"] = preter(L, autre.get((L["page"], L["num"])))[1:]

    def couvre(self, L, x):
        """La ligne juste au-dessus passe-t-elle au-dessus de x ?"""
        U = self.pages[L["page"]][L["k"] - 1] if L["k"] else {"photo": None}
        return U["photo"] == L["photo"] and U["gauche"] - MARGE <= x <= U["droit"] + MARGE

    def place(self, L, x, sans=(), queues="oui", plafond=PLAFOND, moitie=None):
        """Place au-dessus de x. S'il n'y a rien au-dessus, c'est le plafond.
        queues : « oui », on retire la plus longue de celles qui tombent là ; « non », on les oublie. « seules » : elles seules comptent,
        l'écart entre les lignes est oublié ; « à côté » : de même, avec celles qui tombent un peu plus loin."""
        y, v = ligne(L, x, sans, moitie), self.pages[L["page"]]
        for U in reversed(v[:L["k"]]):
            if U["photo"] == L["photo"] and U["gauche"] - MARGE <= x <= U["droit"] + MARGE:
                e = y - ligne(U, x, [i for i, (_, a, z, _) in enumerate(U["situes"]) if a - 40 <= x <= z + 40], moitie)
                if e >= 15:
                    pres, loin = {"oui": (-1.0, RAYON), "seules": (-1.0, RAYON), "à côté": (RAYON, 100.0), "non": (-1.0, -1.0)}[queues]
                    q, il = max([q for a, q in U["queues"] if pres < abs(a - x) <= loin], default=0.0), self.interligne[L["page"]]
                    return min(plafond, ((il if queues in ("seules", "à côté") else e) - q) / il)
        return 1.0 if queues in ("seules", "à côté") else plafond

    def ecart(self, L):
        """Écart avec la ligne du dessus, en interlignes, au milieu de ce que les deux lignes couvrent."""
        U = self.pages[L["page"]][L["k"] - 1]
        m = (max(L["gauche"], U["gauche"]) + min(L["droit"], U["droit"])) / 2
        return (ligne(L, m) - ligne(U, m)) / self.interligne[L["page"]]

    def plus_bas(self, L):
        """Écrite à plus de 1,25 interligne sous la ligne du dessus, là où les deux se couvrent ?"""
        U = self.pages[L["page"]][L["k"] - 1]
        return max(L["gauche"], U["gauche"]) < min(L["droit"], U["droit"]) and self.ecart(L) > 1.25

    def sorte(self, L):
        """« première » : elle ouvre un paragraphe sous un autre. « ordinaire » : elle continue le sien. « haut » : aucun texte au-dessus dans la page.
        None : le début du paragraphe est douteux, ou la ligne du dessus n'est pas la bonne, ou n'est pas sur la carte."""
        U = self.pages[L["page"]][L["k"] - 1] if L["k"] else None
        if L["ouvre"] is None or U and not U["photo"]:
            return None
        if U is None or U["photo"] != L["photo"]:
            return "haut" if L["ouvre"] else None
        return "première" if L["ouvre"] else "ordinaire"

    def choisir(self, h, sorte):
        return [L for L in self.lignes if L["main"] == h and self.sorte(L) == sorte]


def preter(L, autre):
    """Les mots d'IT, situés d'après ceux de ZL : les signes des deux lignes sont alignés un à un, au moindre nombre de changements."""
    if autre is None:
        return []
    a = [(s, g + (d - g) * j / len(w), g + (d - g) * (j + 1) / len(w), i) for i, (w, g, d, _) in enumerate(L["situes"]) for j, s in enumerate(w)]
    mots = [w for w, _ in P.mots_entiers(autre)]
    b = [s for w in mots for s in w]
    cout = [[i + j for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cout[i][j] = min(cout[i - 1][j - 1] + (a[i - 1][0] != b[j - 1]), cout[i - 1][j] + 1, cout[i][j - 1] + 1)
    ou, i, j = [None] * len(b), len(a), len(b)
    while i and j:
        if cout[i][j] == cout[i - 1][j - 1] + (a[i - 1][0] != b[j - 1]):
            i, j = i - 1, j - 1
            ou[j] = i
        elif cout[i][j] == cout[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    r, j = [], 0
    for w in mots:
        k = [a[o] for o in ou[j:j + len(w)] if o is not None]
        r.append((w, k[0][1], k[-1][2], tuple(sorted({o[3] for o in k}))) if k else (w, None, None, ()))
        j += len(w)
    return r


# ------------------------------------------------------------------ 4. les deux camps d'une ligne

def lettres(L, texte):
    """k, t, p et f simples, premier mot exclu : (où, lettre, signes suivants, rangs du mot)."""
    return [(a + (j + 0.5) / len(w) * (z - a), s, w[j + 1:j + 3], rangs) for w, a, z, rangs in L[texte] if rangs for j, s in enumerate(w) if s in PF + KT]


def choix(L, texte):
    """Questions 1 et 2 : p et f contre k et t."""
    return [(x, rangs, s in PF) for x, s, _, rangs in lettres(L, texte)]


def devant_ch(L, texte):
    """Seulement les grandes lettres suivies de ch ou sh."""
    return [(x, rangs, s in PF) for x, s, suite, rangs in lettres(L, texte) if suite[:1] in (("ch",), ("sh",))]


def ailleurs(L, texte):
    return [(x, rangs, s in PF) for x, s, suite, rangs in lettres(L, texte) if suite[:1] not in (("ch",), ("sh",))]


def grand_k(w):
    """Un mot où k, t, p ou f précède ch ou sh. Récrire p en k et f en t n'y change rien."""
    return any(s in PF + KT and t in CH for s, t in zip(w, w[1:]))


def mots(L, texte):
    """Question 4 : les mots en k, t, p ou f devant ch ou sh contre les autres mots de la ligne. Un mot est situé en son milieu."""
    return [((a + z) / 2, rangs, grand_k(w)) for w, a, z, rangs in L[texte] if rangs]


def mots_sans_pf(L, texte):
    """Question 4, seconde comparaison, sans les mots en p ou f : les autres mots ont-ils plus de place que ceux qui portent k ou t devant ch ou sh ?
    Si seule la forme de la lettre suit la place, oui : là où il y a de la place, leur k est devenu p."""
    return [((a + z) / 2, rangs, not grand_k(w)) for w, a, z, rangs in L[texte] if rangs and not any(set(s) & set(PF) for s in w)]


# ------------------------------------------------------------------ 5. le surplus

class Terrain:
    """Des lignes d'un scribe, chacune avec les lignes qui peuvent lui prêter leur ligne du dessus. Garde les places déjà calculées."""

    def __init__(self, livre, h, sorte, couvert=None, proches=False, seuil=VARIE, serrees=False, **options):
        """couvert : ne garder que les lettres qui ont du texte juste au-dessus, sous la vraie ligne comme sous les lignes prêtées. C'est la règle des
        lignes ordinaires : deux lignes voisines finissent souvent au même endroit, et pas celles qu'on emprunte plus loin dans la page.
        proches : n'emprunter qu'aux lignes de la même feuille pliée. seuil : de combien la place doit changer dans la ligne.
        serrees : retirer les lignes écrites plus bas que les autres sous celle du dessus. Elles ne prêtent pas non plus.
        Une ligne ordinaire n'emprunte jamais qu'à sa page."""
        couvert = sorte == "ordinaire" if couvert is None else couvert
        self.livre, self.h, self.sorte, self.couvert, self.seuil, self.options = livre, h, sorte, couvert, seuil, options
        self.lignes = [L for L in livre.choisir(h, sorte) if not serrees or not livre.plus_bas(L)]
        self.memoire = {}
        groupe = lambda L: (L["page"], L["photo"]) if sorte == "ordinaire" else L["feuille"] if proches else h
        groupes = defaultdict(list)
        for L in self.lignes:
            groupes[groupe(L)].append(L)
        self.preteuses = {id(L): [E for E in groupes[groupe(L)] if E is not L] for L in self.lignes}

    def places(self, L, x, rangs):
        """La vraie place, puis celles que donneraient les lignes prêteuses. Les pages n'ont pas la même largeur : on garde la position relative."""
        cle = id(L), x, rangs
        if cle not in self.memoire:
            bloc = lambda E: self.livre.bloc[E["page"], E["photo"]]
            g, d = bloc(L)
            f = lambda E: x if (E["page"], E["photo"]) == (L["page"], L["photo"]) else bloc(E)[0] + (x - g) * (bloc(E)[1] - bloc(E)[0]) / (d - g)
            self.memoire[cle] = self.livre.place(L, x, rangs, **self.options), [
                self.livre.place(E, f(E), **self.options) if not self.couvert or self.livre.couvre(E, f(E)) else None for E in self.preteuses[id(L)]]
        return self.memoire[cle]

    def visibles(self, L, points):
        return [c for c in points if not self.couvert or self.livre.couvre(L, c[0])] if self.preteuses[id(L)] else []

    def comparer(self, camps, texte):
        """Une fiche par ligne qui a les deux camps : (feuille, poids, surplus pondéré, surplus empruntés pondérés)."""
        fiches = []
        for L in self.lignes:
            v, p = peser(self.visibles(L, camps(L, texte)))
            s = [self.places(L, x, rangs) for x, rangs, _ in v]
            faux = [sum(k * e for (_, _, k), e in zip(v, places)) for places in a_preter(s, self.seuil)]
            if faux:
                fiches.append((L["feuille"], p, sum(k * vraie for (_, _, k), (vraie, _) in zip(v, s)), faux))
        return fiches


def a_preter(s, seuil=VARIE):
    """s : pour chaque lettre de la ligne, sa vraie place et les places empruntées. Si la place ne change pas d'une lettre à l'autre, la ligne ne
    peut rien dire. Sinon, on ne lui prête que les lignes du dessus qui font aussi changer la place aux mêmes endroits."""
    change = lambda v: None not in v and max(v) - min(v) > seuil
    return [v for v in zip(*(e for _, e in s)) if change(v)] if s and change([p for p, _ in s]) else []


def peser(camps):
    """Le coefficient de chaque lettre dans le surplus de la ligne, et le poids de la ligne : a × b / (a + b), pour a lettres d'un camp et b de l'autre."""
    a = sum(1 for *_, y in camps if y)
    b = len(camps) - a
    if not a or not b:
        return [], 0.0
    return [(x, rangs, b / (a + b) if y else -a / (a + b)) for x, rangs, y in camps], a * b / (a + b)


def centiemes(x):
    return round(100 * x, 1) + 0.0


def surplus(fiches, graine):
    """Surplus vrai, emprunté et propre, en centièmes d'interligne. Fourchette : feuilles tirées au sort. Tirages : une prêteuse au sort par ligne."""
    r = {"lignes": len(fiches), "feuilles": len({f for f, *_ in fiches}), "propre": None, "fourchette": None}
    if r["feuilles"] < R.MIN_FEUILLES:
        return r
    poids, vrai = sum(p for _, p, _, _ in fiches), sum(t for _, _, t, _ in fiches)
    feuilles = defaultdict(lambda: [0.0, 0.0])
    for f, p, t, g in fiches:
        feuilles[f][0] += t - mean(g)
        feuilles[f][1] += p
    comptes = [c for _, c in sorted(feuilles.items())]
    emprunte = sum(mean(g) for *_, g in fiches)
    alea = random.Random(graine)
    mieux = sum(sum(g[int(alea.random() * len(g))] for *_, g in fiches) >= vrai - 1e-9 for _ in range(TIRAGES))
    sans = [100 * (vrai - emprunte - c[0]) / (poids - c[1]) for c in comptes]
    r.update({"vrai": centiemes(vrai / poids), "emprunté": centiemes(emprunte / poids), "propre": centiemes((vrai - emprunte) / poids),
              "fourchette": P.milieu_95(P.refaire(comptes, P.tirages(len(comptes), TIRAGES, graine), P.cent)),
              "tirages aussi bons sur 1000": round(1000 * (mieux + 1) / (TIRAGES + 1), 1),
              "sans une feuille, de": [round(min(sans), 1) + 0.0, round(max(sans), 1) + 0.0]})
    return r


def repondre(r, limite):
    """oui : la fourchette est au-dessus de zéro et moins de 25 tirages sur 1 000 font aussi bien. non : elle est toute sous la moitié de l'attendu."""
    if not r["fourchette"]:
        return "abstention"
    if r["fourchette"][0] > 0 and r["tirages aussi bons sur 1000"] < RARE:
        return "oui"
    return "non" if r["fourchette"][1] < limite else "indécis"


def confirmer(reponse, feuille):
    """Question 1 : un « oui » demande en plus moins de 25 tirages sur 1 000 quand on n'emprunte qu'à la même feuille. Sinon, une habitude propre à
    quelques feuilles suffirait. La fourchette de ce second calcul est donnée, mais ne compte pas."""
    return "indécis" if reponse == "oui" and not (feuille["fourchette"] and feuille["tirages aussi bons sur 1000"] < RARE) else reponse


def ensemble(reponses):
    """Les deux transcriptions doivent donner la même réponse."""
    return reponses[0] if len(set(reponses)) == 1 else "indécis"


# ------------------------------------------------------------------ 6. la hauteur

def hauteurs(L, pied=False):
    """[(lettre, où, rang, hauteur)] : du haut de la boîte à la ligne d'écriture. Mots situés qui n'ont qu'une grande lettre, simple. Premier mot exclu.
    pied : partir plutôt du bas du mot lui-même, sans sa queue. L'erreur de la ligne d'écriture n'entre plus à la fois dans la hauteur et dans la place."""
    r, bas = [], {i: y for _, y, _, i in L["points"]}
    for i, (w, a, z, q) in enumerate(L["situes"]):
        grandes = [j for j, s in enumerate(w) if set(s) & set("ktpf")]
        if i and q and len(grandes) == 1 and w[grandes[0]] in PF + KT:
            x = a + (grandes[0] + 0.5) / len(w) * (z - a)
            h = (bas[i] if pied else ligne(L, x, (i,))) - q[1]
            if 20 < h < 200:
                r.append((w[grandes[0]], x, (i,), h))
    return r


def groupes_de_hauteurs(L, pied=False):
    """La même lettre au moins deux fois dans la ligne : hauteurs en % de leur moyenne."""
    d = defaultdict(list)
    for s, x, rangs, h in hauteurs(L, pied):
        d[s].append((x, rangs, h))
    return [[(x, rangs, 100 * h / mean(h for *_, h in v) - 100) for x, rangs, h in v] for v in d.values() if len(v) > 1]


def centrer(v):
    m = sum(v) / len(v)
    return [x - m for x in v]


def pentes(terrain, pied=False):
    """Une fiche par ligne : (feuille, [produit, carré] vrais, [[produit, carré] pour chaque ligne prêteuse])."""
    fiches = []
    for L in terrain.lignes:
        vrai, faux = [0.0, 0.0], [[0.0, 0.0] for _ in terrain.preteuses[id(L)]]
        for v in groupes_de_hauteurs(L, pied):
            s, y = [terrain.places(L, x, rangs) for x, rangs, _ in v], centrer([h for *_, h in v])
            for t, c in [(vrai, [p for p, _ in s])] + list(zip(faux, zip(*(e for _, e in s)))):
                c = centrer(c)
                t[0] += sum(map(float.__mul__, y, c))
                t[1] += sum(map(float.__mul__, c, c))
        if vrai[1] or any(t[1] for t in faux):
            fiches.append((L["feuille"], vrai, faux))
    return fiches


def monter(fiches, graine):
    """Hauteur gagnée, en %, par interligne de place en plus : vraie, empruntée, propre."""
    r = {"lignes": len(fiches), "feuilles": len({f for f, *_ in fiches}), "propre": None, "fourchette": None}
    if r["feuilles"] < R.MIN_FEUILLES:
        return r
    feuilles = defaultdict(lambda: [0.0] * 4)
    for f, vrai, faux in fiches:
        for i, x in enumerate((*vrai, mean(t[0] for t in faux), mean(t[1] for t in faux))):
            feuilles[f][i] += x
    comptes = [c for _, c in sorted(feuilles.items())]
    propre = lambda t: t[0] / t[1] - t[2] / t[3] if t[1] and t[3] else None
    total = [sum(c) for c in zip(*comptes)]
    alea, mieux = random.Random(graine), 0
    for _ in range(TIRAGES):
        t = [faux[int(alea.random() * len(faux))] for *_, faux in fiches]
        mieux += sum(x for x, _ in t) / sum(y for _, y in t) >= total[0] / total[1] - 1e-9
    r.update({"vrai": round(total[0] / total[1], 1) + 0.0, "emprunté": round(total[2] / total[3], 1) + 0.0, "propre": round(propre(total), 1) + 0.0,
              "fourchette": P.milieu_95(P.refaire(comptes, P.tirages(len(comptes), TIRAGES, graine), propre)),
              "tirages aussi bons sur 1000": round(1000 * (mieux + 1) / (TIRAGES + 1), 1)})
    return r


# ------------------------------------------------------------------ 7. à place égale

CLASSES = (0.85, 1.0, 1.2, 1.5, PLAFOND - 1e-9, 99.0)      # interlignes : bornes hautes de chaque classe de place
COMPAREES = 4                                              # au-delà de 1,5 interligne, les lignes ordinaires n'ont presque plus rien


def tableau(places):
    """[(place, est-ce p ou f, feuille)] -> par feuille : [p et f, grandes lettres] de chaque classe de place."""
    d = defaultdict(lambda: [[0, 0] for _ in CLASSES])
    for s, y, f in places:
        c = next(i for i, z in enumerate(CLASSES) if s <= z)
        d[f][c][0] += y
        d[f][c][1] += 1
    return d


def fois_plus(premieres, ordinaires):
    """Nombre de p et f des premières lignes, divisé par celui qu'on attendrait si, à place égale, elles étaient comme les lignes ordinaires."""
    couples = [c for c in zip(premieres[:COMPAREES], ordinaires[:COMPAREES]) if c[1][1]]
    attendu = sum(n * p / m for (_, n), (p, m) in couples)
    return sum(p for (p, _), _ in couples) / attendu if attendu else None


def a_place_egale(P1, P2, graine, combien=TIRAGES):
    A, B = tableau(P1), tableau(P2)
    feuilles = sorted(set(A) | set(B))
    vide, plat = [[0, 0] for _ in CLASSES], lambda t: [x for c in t for x in c]
    comptes = [plat(A.get(f, vide)) + plat(B.get(f, vide)) for f in feuilles]
    n = 2 * len(CLASSES)
    couples = lambda t: [t[i:i + 2] for i in range(0, n, 2)]
    calcul = lambda t: fois_plus(couples(t[:n]), couples(t[n:]))
    total = [sum(c) for c in zip(*comptes)]
    x = calcul(total)
    return {"feuilles": len(feuilles), "premières lignes, [p et f, grandes lettres] par classe de place": couples(total[:n]),
            "lignes ordinaires, de même": couples(total[n:]),
            "fois plus": None if x is None else round(x, 2), "fourchette": P.milieu_95(P.refaire(comptes, P.tirages(len(comptes), combien, graine), calcul), 2)}


# ------------------------------------------------------------------ 8. scribes simulés

def preparer(terrain, points):
    """Pour chaque ligne : feuille, vraies places, moyenne et covariance des places empruntées, rangs des lettres gardées. None si elle ne compte pas."""
    r = []
    for L in terrain.lignes:
        v = [(x, rangs, i) for i, (x, rangs) in enumerate(points(L))]
        if v:
            garde = terrain.visibles(L, v)
            s = [terrain.places(L, x, rangs) for x, rangs, _ in garde]
            e = list(zip(*a_preter(s)))                     # les places empruntées, lettre par lettre
            if e:
                m, n = [mean(a) for a in e], len(e[0])
                cov = [[sum(map(float.__mul__, a, b)) / n - m[i] * m[j] for j, b in enumerate(e)] for i, a in enumerate(e)]
            r.append((L["feuille"], [p for p, _ in s], m, cov, [i for *_, i in garde]) if e else None)
    return r


ou_les_lettres = lambda L: [(x, rangs) for x, _, _, rangs in lettres(L, "ZL")]
ou_les_mots = lambda L: [((a + z) / 2, rangs) for _, a, z, rangs in L["ZL"]]
logistique = lambda x: 1 / (1 + math.exp(-x)) if x > -700 else 0.0


def varier(lignes):
    """[[valeurs d'une ligne]] -> moyenne, variance d'une ligne à l'autre, variance dans la ligne."""
    n, k = sum(map(len, lignes)), len(lignes)
    moyenne = sum(map(sum, lignes)) / n
    dans = sum((x - mean(v)) ** 2 for v in lignes for x in v) / (n - k)
    entre = sum(len(v) * (mean(v) - moyenne) ** 2 for v in lignes) / (k - 1)
    return moyenne, max(0.0, (entre - dans) * (k - 1) / (n - sum(len(v) ** 2 for v in lignes) / n)), dans


@lru_cache(maxsize=None)
def fiabilite(h, sorte):
    """L'écart mesuré entre deux lignes varie plus que le vrai, car la mesure se trompe. Deux moitiés des mots donnent la taille de cette erreur, sous
    le texte. Les queues sont mises à part : elles n'ont pas cette erreur. Rend l'écart moyen, puis la part réelle de sa variation d'une ligne à
    l'autre et dans la ligne, puis l'écart-type de ce qui reste inconnu."""
    B, mesures, erreurs = livre(), [], []
    for L in B.choisir(h, sorte):
        v = [[B.place(L, x, rangs, "non", moitie=i) for i in (None, 0, 1)] for x, rangs in ou_les_mots(L) if B.couvre(L, x)]
        v = [(m, (a - b) / 2) for m, a, b in v if max(m, a, b) < PLAFOND]
        if v:
            mesures.append([m for m, _ in v])
            erreurs.append([e for _, e in v])
    moyenne, *tout = varier(mesures)
    _, *faux = varier(erreurs)
    reel = [max(0.0, 1 - f / t) if t else 0.0 for f, t in zip(faux, tout)]
    return moyenne, reel, [math.sqrt(f * r) for f, r in zip(faux, reel)]


def placer(terrain, points):
    """Pour chaque ligne, toutes ses lettres (ou ses mots) : feuille, places mesurées, position dans la ligne (0 à 1), texte juste au-dessus ou non,
    vraies places les plus probables, et ce qui reste inconnu de celles-ci, pour la ligne puis pour la lettre. Sans texte au-dessus, la place est sûre."""
    B, r = terrain.livre, []
    moyenne, (entre, dans), flou = fiabilite(terrain.h, terrain.sorte)
    for L in terrain.lignes:
        v = points(L)
        if v:
            places, ecarts = ([B.place(L, x, rangs, queues) for x, rangs in v] for queues in ("oui", "non"))
            w = [e for x, rangs in ou_les_mots(L) if B.couvre(L, x) for e in [B.place(L, x, rangs, "non")] if e < PLAFOND]
            centre, couvert = mean(w) if w else moyenne, [B.couvre(L, x) for x, _ in v]
            vraies = [m if e >= PLAFOND or not c else moyenne + entre * (centre - moyenne) + dans * (e - centre) - (e - m)
                      for m, e, c in zip(places, ecarts, couvert)]
            r.append((L["feuille"], places, [(x - L["gauche"]) / (L["droit"] - L["gauche"]) for x, _ in v], couvert, vraies, flou))
    return r


def feuilles_courtes(terrains):
    """Les feuilles où la ligne du dessus finit le plus tôt, en moyenne : la moitié des lignes environ."""
    fin = defaultdict(list)
    for T in terrains:
        for L in T.lignes:
            g, d = T.livre.bloc[L["page"], L["photo"]]
            fin[L["feuille"]].append(min(1.0, (T.livre.pages[L["page"]][L["k"] - 1]["droit"] - g) / (d - g)))
    milieu = median(mean(v) for v in fin.values() for _ in v)
    return {f for f, v in fin.items() if mean(v) < milieu}


def scores(toutes, alea, pente, plafond=ASSEZ, penche=lambda feuille: 0.0, bombe=0.0, ecart_type=0.9, libre=0.0):
    """Un score par lettre : la vraie place, que le scribe voit, la position, un écart par ligne et par feuille. La chance d'être p ou f en dépend.
    libre : ce qu'on ajoute là où rien n'est écrit juste au-dessus."""
    f, r = defaultdict(lambda: alea.gauss(0, 0.3)), []
    for feuille, _, position, couvert, vraies, (ligne_, lettre) in toutes:
        e, decalage = f[feuille] + alea.gauss(0, ecart_type), alea.gauss(0, ligne_)
        vue = [plafond if x >= PLAFOND else min(plafond, x + decalage + alea.gauss(0, lettre)) for x in vraies]
        r.append([e + pente * x + penche(feuille) * (q - 0.5) - bombe * (q - 0.5) ** 2 + (0.0 if dessous else libre)
                  for x, q, dessous in zip(vue, position, couvert)])
    return r


def regler(calcul, voulu, bas=-60.0, haut=30.0, tours=25):
    """Le réglage qui donne la valeur voulue. calcul est croissant."""
    for _ in range(tours):
        m = (bas + haut) / 2
        bas, haut = (bas, m) if calcul(m) > voulu else (m, haut)
    return (bas + haut) / 2


def juger(prep, tirage, graine):
    """Surplus propre, fourchette et tirages, comme « surplus », mais le hasard des lignes empruntées est remplacé par sa loi normale.
    tirage : pour chaque lettre, son camp (vrai ou faux), ou None si elle ne compte pas."""
    feuilles, vrai, emprunte, variance, poids = defaultdict(lambda: [0.0, 0.0]), 0.0, 0.0, 0.0, 0.0
    for fiche, y in zip(prep, tirage):
        if fiche is None:
            continue
        f, places, m, cov, garde = fiche
        y = [y[i] for i in garde]
        a, b = y.count(True), y.count(False)
        if a and b:
            c = [0.0 if q is None else b / (a + b) if q else -a / (a + b) for q in y]
            t, g = sum(map(float.__mul__, c, places)), sum(map(float.__mul__, c, m))
            vrai, emprunte, poids = vrai + t, emprunte + g, poids + a * b / (a + b)
            variance += sum(ci * sum(map(float.__mul__, c, l)) for ci, l in zip(c, cov))
            feuilles[f][0] += t - g
            feuilles[f][1] += a * b / (a + b)
    if len(feuilles) < R.MIN_FEUILLES:
        return {"propre": None, "fourchette": None}
    comptes = list(feuilles.values())
    z = (vrai - emprunte) / math.sqrt(variance) if variance > 0 else 0.0
    return {"propre": 100 * (vrai - emprunte) / poids, "fourchette": P.milieu_95(P.refaire(comptes, P.tirages(len(comptes), PETITS, graine), P.cent)),
            "tirages aussi bons sur 1000": 500 * math.erfc(z / math.sqrt(2))}


def simuler_la_hauteur(terrain, alea, combien=ESSAIS):
    """Vraies positions, hauteurs inventées : une pente, plus la dispersion réelle de la même lettre dans une ligne, mesurée sans regarder la place."""
    produit = lambda a, b: sum(map(float.__mul__, a, b))
    lignes = []
    for L in terrain.lignes:
        v = []
        for groupe in groupes_de_hauteurs(L):
            s = [terrain.places(L, x, rangs) for x, rangs, _ in groupe]
            e = [centrer(c) for c in zip(*(empruntees for _, empruntees in s))]
            v.append((centrer([vraie for vraie, _ in s]), mean(produit(c, c) for c in e), e))
        if v:
            lignes.append((L["feuille"], v))
    essais = {}
    propre = lambda t: t[0] / t[1] - t[2] / t[3] if t[1] and t[3] else None
    for nom, pente in ((NUL, 0.0), (MOINS, HAUTEUR / 2), (COMME, HAUTEUR)):
        essais[nom] = []
        for _ in range(combien):
            fiches, variance = defaultdict(lambda: [0.0] * 4), 0.0
            for f, v in lignes:
                empruntes = [0.0] * len(v[0][2])
                for s, carre, e in v:
                    y = [pente * x + alea.gauss(0, DISPERSION[terrain.h]) for x in s]
                    g = [produit(y, c) for c in e]
                    empruntes = list(map(float.__add__, empruntes, g))
                    for i, x in enumerate((produit(y, s), produit(s, s), mean(g), carre)):
                        fiches[f][i] += x
                variance += pstdev(empruntes) ** 2
            comptes = list(fiches.values())
            t = [sum(c) for c in zip(*comptes)]
            z = (t[0] / t[1] * t[3] - t[2]) / math.sqrt(variance)
            essais[nom].append({"propre": propre(t), "fourchette": P.milieu_95(P.refaire(comptes, P.tirages(len(comptes), PETITS, GRAINE), propre)),
                                "tirages aussi bons sur 1000": 500 * math.erfc(z / math.sqrt(2))})
    return essais


def simuler_a_place_egale(h, B, alea):
    """La place seule, réglée pour donner les deux totaux connus, avec une chance de p et f qui monte peu à peu ou d'un coup, à partir d'un seuil ;
    puis la place et la première ligne. Le scribe voit la vraie place ; on classe ses lettres selon la place mesurée."""
    un, deux = (placer(Terrain(B, h, sorte), ou_les_lettres) for sorte in ("première", "ordinaire"))
    n, r = sum(len(x[1]) for x in un), {}

    def total(prep, pente, bombe=0.0):
        e = [x for i in range(10) for v in scores(prep, random.Random(i), pente, bombe=bombe) for x in v]
        return lambda m: sum(logistique(m + x) for x in e) / 10

    def constantes(pente, bombe=0.0):
        """Les deux constantes qui donnent les deux totaux, pour cette pente. bombe : le goût des premières lignes pour leur milieu."""
        return regler(total(un, pente, bombe), PART[h] * n), regler(total(deux, pente), AILLEURS[h])

    def ecart(pente):
        a, b = constantes(pente)
        return b - a

    for nom in (SEULE, SEUIL, PLUS):
        pente, bombe, part = regler(ecart, 0.0, 0.0, 40.0, 12) if nom == SEULE else 20.0 if nom == SEUIL else LETTRES, 4.0 if nom == PLUS else 0.0, 1.0
        if nom == SEUIL:                                    # une seule constante, et une part de p et f qui n'est jamais dépassée
            a, b = total(un, pente), total(deux, pente)
            base1 = base2 = regler(lambda m: b(m) / a(m), AILLEURS[h] / (PART[h] * n), -45.0, -5.0)
            part = PART[h] * n / a(base1)
        else:
            base1, base2 = constantes(pente, bombe)
        valeurs = []
        for _ in range(ESSAIS // 2):
            P1, P2 = ([(place, alea.random() < part * logistique(base + x), f) for (f, places, *_), v in zip(prep, scores(prep, alea, pente, bombe=c))
                       for place, x in zip(places, v)] for prep, base, c in ((un, base1, bombe), (deux, base2, 0.0)))
            e = a_place_egale(P1, P2, GRAINE, PETITS)
            valeurs.append((e["fois plus"], *e["fourchette"]))
        r[nom] = {"pente": round(pente, 1), "fois plus, en moyenne": round(mean(v for v, _, _ in valeurs if v is not None), 2),
                  "au milieu de 95 essais sur 100": P.milieu_95([v for v, _, _ in valeurs], 2),
                  "la place de la lettre ne suffit pas": round(100 * mean(bas > INSUFFISANT for _, bas, _ in valeurs)),
                  "la place de la lettre pourrait suffire": round(100 * mean(haut < SUFFISANT and bas <= INSUFFISANT for _, bas, haut in valeurs))}
    return r


def compter_les_reponses(essais, limite):
    r = [confirmer(repondre(e, limite), e["feuille"]) if "feuille" in e else repondre(e, limite) for e in essais]
    propre = mean(e["propre"] for e in essais if e["propre"] is not None)
    return {"propre, en moyenne": round(propre, 1) + 0.0, **{q: round(100 * r.count(q) / len(r)) for q in ("oui", "non", "indécis")},
            "fourchettes qui contiennent cette moyenne": round(100 * mean(bool(f) and f[0] <= propre <= f[1] for f in (e["fourchette"] for e in essais)))}


NUL = "la place ne compte pas"                             # les scribes simulés
DROITE, GAUCHE = NUL + ", et ils penchent à droite", NUL + ", et ils penchent à gauche"
COURTES = DROITE + " là où la ligne du dessus est courte"
TEXTE = "seul compte d'avoir ou non du texte au-dessus"
MOINS, COMME = "deux fois moins que chez le scribe 3", "comme chez le scribe 3"
FORME = "seule la forme de la lettre suit la place"
SEULE, SEUIL, PLUS = "la place seule", "la place seule, à partir d'un seuil", "la place et la première ligne"


@lru_cache(maxsize=1)
def livre():
    return Livre()


def tirer(scores_, base, alea):
    return [[alea.random() < logistique(base + x) for x in v] for v in scores_]


def simuler_les_choix(terrains, points, sorte, voulu, alea, cas=None, combien=ESSAIS, feuilles=()):
    """Les scribes simulés des questions 1, 2 et 4. voulu : combien de lettres du premier camp ils écrivent, en moyenne,
    ou quelle part des lettres ou des mots s'il ne dépasse pas 1.
    feuilles : les mêmes lignes, qui n'empruntent qu'à leur feuille (question 1)."""
    prep, seconde, toutes = ([x for T in quels for x in f(T, points)] for f, quels in ((preparer, terrains), (preparer, feuilles), (placer, terrains)))
    courtes, n = feuilles_courtes(terrains), sum(len(x[1]) for x in toutes)
    if points is ou_les_mots:
        pente, usage, forme = MOTS, 0.6, {"plafond": PLAFOND, "ecart_type": 0.5}
    else:
        pente, usage, forme = LETTRES, 0.0, {"bombe": 4.0 if sorte == "première" else 0.0}
    essais = {}
    rien = lambda f: 0
    for nom, p, penche, libre in ((NUL, 0, rien, 0), (DROITE, 0, lambda f: 3, 0), (GAUCHE, 0, lambda f: -3, 0), (COURTES, 0, lambda f: 3 * (f in courtes), 0),
                                  (TEXTE, 0, rien, SANS_TEXTE), (MOINS, pente / 2, rien, 0), (COMME, pente, rien, 0)):
        if cas and nom not in cas or libre and (sorte != "première" or points is ou_les_mots):
            continue
        f = {**forme, "libre": libre, "penche": lambda feuille, penche=penche: usage + penche(feuille)}
        echantillon = [x for _ in range(5) for v in scores(toutes, alea, p, **f) for x in v]
        base = regler(lambda m: sum(logistique(m + x) for x in echantillon) / 5, voulu if voulu > 1 else voulu * n)
        essais[nom] = []
        for _ in range(combien):
            y = tirer(scores(toutes, alea, p, **f), base, alea)
            essais[nom].append({**juger(prep, y, GRAINE), **({"feuille": juger(seconde, y, GRAINE)} if seconde else {})})
    return essais


def simuler_la_forme(terrains, alea, cas=None, combien=ESSAIS):
    """Question 4, seconde comparaison. FORME : les mots en k, t, p ou f devant ch ou sh sont mis sans égard à la place, puis p et f y remplacent
    k et t là où il y en a. NUL : ils les remplacent n'importe où. COMME : de plus, les mots en kch et tch vont eux-mêmes là où il y a de la place."""
    prep, toutes = ([x for T in terrains for x in f(T, ou_les_mots)] for f in (preparer, placer))
    n, essais = sum(len(x[1]) for x in toutes), {}
    comme_mots, comme_lettres = {"plafond": PLAFOND, "ecart_type": 0.5, "penche": lambda f: 0.6}, {"bombe": 4.0}
    for nom, p, q in ((NUL, 0.0, 0.0), (FORME, 0.0, LETTRES), (COMME, NUS, 0.0)):
        if cas and nom not in cas:
            continue
        un, deux = (regler(lambda m: sum(logistique(m + x) for x in e) / 5, part * n)
                    for pente, forme, part in ((p, comme_mots, PART_DES_MOTS), (q, comme_lettres, DONT_PF))
                    for e in [[x for _ in range(5) for v in scores(toutes, alea, pente, **forme) for x in v]])
        essais[nom] = []
        for _ in range(combien):
            classe, pf = tirer(scores(toutes, alea, p, **comme_mots), un, alea), tirer(scores(toutes, alea, q, **comme_lettres), deux, alea)
            essais[nom].append(juger(prep, [[None if a and b else not a for a, b in zip(*v)] for v in zip(classe, pf)], GRAINE))
    return essais


def simuler(cas):
    """Une question, un scribe : chaque sorte de scribe simulé, ESSAIS fois."""
    quoi, h = cas
    B, alea = livre(), random.Random("%s %s %d" % (quoi, h, GRAINE))
    if quoi == "à place égale":
        return simuler_a_place_egale(h, B, alea)
    if quoi == "la hauteur":
        essais = simuler_la_hauteur(Terrain(B, h, "première"), alea)
    elif quoi == "la forme seule":
        essais = simuler_la_forme([Terrain(B, s, "première") for s in h], alea)
    elif quoi == "les mots":
        essais = simuler_les_choix([Terrain(B, s, "première") for s in h], ou_les_mots, "première", PART_DES_MOTS, alea)
    elif quoi == "lignes ordinaires":
        essais = simuler_les_choix([Terrain(B, h, "ordinaire")], ou_les_lettres, "ordinaire", AILLEURS[h], alea)
    elif quoi == SOUS:
        essais = simuler_les_choix([Terrain(B, h, "première", couvert=True)], ou_les_lettres, "première", PART[h], alea)
    else:
        proches = [Terrain(B, h, "première", proches=True)]
        essais = simuler_les_choix([Terrain(B, h, "première")], ou_les_lettres, "première", PART[h], alea, feuilles=proches)
    attendu = mean(e["propre"] for e in essais[FORME if quoi == "la forme seule" else COMME] if e["propre"] is not None)
    return {"moitié de l'attendu": round(attendu / 2, 1), "limite du non": MOITIE[cas],
            **{nom: compter_les_reponses(v, MOITIE[cas]) for nom, v in essais.items()}}


# ------------------------------------------------------------------ 9. étalonner

OUVERTES = "research/2026-12-15-blanc-au-dessus/resultats/observations.csv"


LISTES = {"les mots en k, t, p ou f devant ch ou sh": mots, "les autres mots contre ceux en kch et tch, sans les mots en p ou f": mots_sans_pf}


def fichiers_lus():
    with open(os.path.join(RACINE, OUVERTES), "rb") as f:
        return {**P.empreintes(), OUVERTES: hashlib.sha256(f.read()).hexdigest()}


def pages_ouvertes(B, **options):
    """Les premières lignes du scribe 3 sur les 21 pages où l'étude 146 a déjà comparé p, f, k et t à la fin de la ligne du dessus."""
    with open(os.path.join(RACINE, OUVERTES), encoding="utf-8") as f:
        pages = {r["page"] for r in csv.DictReader(f)}
    T = Terrain(B, "3", "première", **options)
    T.lignes = [L for L in T.lignes if L["page"] in pages]
    return T


def controle(B):
    """Le scribe 3 sur ses 21 pages : ce qu'on y sait déjà doit ressortir, avec la règle de la question 1."""
    T = pages_ouvertes(B)
    r, feuille, sous = ({n: surplus(X.comparer(choix, n), GRAINE) for n in TEXTES}
                        for X in (T, pages_ouvertes(B, proches=True), pages_ouvertes(B, couvert=True)))
    return {"p et f contre k et t": r, FEUILLE: feuille, "réussi": all(confirmer(repondre(r[n], 0), feuille[n]) == "oui" for n in TEXTES), SOUS: sous,
            "devant ch, puis ailleurs": [surplus(T.comparer(c, "ZL"), GRAINE) for c in (devant_ch, ailleurs)],
            **{nom: {n: surplus(T.comparer(camps, n), GRAINE) for n in TEXTES} for nom, camps in LISTES.items()},
            "hauteur": monter(pentes(T), GRAINE), "hauteur, depuis le bas du mot": monter(pentes(T, True), GRAINE)}


def prevoir(B):
    """Question 3 : combien de p et f auraient les lignes ordinaires du scribe 3, si chaque place en amenait autant que dans ses premières lignes déjà
    ouvertes ? On y compte toutes les grandes lettres ensemble, sans regarder lesquelles sont p et f."""
    toutes = [0] * len(CLASSES)
    for L in B.choisir("3", "ordinaire"):
        for x, rangs in ou_les_lettres(L):
            toutes[next(i for i, z in enumerate(CLASSES) if B.place(L, x, rangs) <= z)] += 1
    ouvertes = [[x for c in t for x in c] for _, t in sorted(tableau(places_connues(pages_ouvertes(B), "ZL")).items())]
    calcul = lambda t: sum(toutes[c] * t[2 * c] / t[2 * c + 1] for c in range(COMPAREES) if t[2 * c + 1])
    total = [sum(c) for c in zip(*ouvertes)]
    f = P.refaire(ouvertes, P.tirages(len(ouvertes), TIRAGES, GRAINE), calcul)
    return {"pages ouvertes, [p et f, grandes lettres] par classe de place": [total[i:i + 2] for i in range(0, len(total), 2)],
            "attendus dans les lignes ordinaires": round(calcul(total)), "fourchette": P.milieu_95(f, 0), "comptés sur une copie mélangée": AILLEURS["3"],
            "fois": round(calcul(total) / AILLEURS["3"], 1), "fourchette, en fois": P.milieu_95([x / AILLEURS["3"] for x in f])}


VERIFIER = ("p et f", "p et f, " + SOUS, "les mots", "les mots sans p ni f", "la hauteur")


def verifier_un_scribe_simule(quoi, combien=200):
    """Sur les 21 pages ouvertes, le scribe simulé « comme chez le scribe 3 » donne-t-il ce qu'on y mesure ? Surplus propre (ou pente), en moyenne."""
    T, alea = pages_ouvertes(livre(), couvert=quoi.endswith(SOUS)), random.Random("%s %d" % (quoi, GRAINE))
    if quoi == "la hauteur":
        essais = simuler_la_hauteur(T, alea, combien)
    elif quoi == "les mots sans p ni f":
        essais = simuler_la_forme([T], alea, (COMME,), combien)
    elif quoi == "les mots":
        essais = simuler_les_choix([T], ou_les_mots, "première", PART_DES_MOTS, alea, (COMME,), combien)
    else:
        part = mean(s in PF for L in T.lignes for _, s, _, _ in lettres(L, "ZL"))
        essais = simuler_les_choix([T], ou_les_lettres, "première", part, alea, (COMME,), combien)
    return round(mean(e["propre"] for e in essais[COMME]), 1)


def decrire(h):
    """La mesure de la place, sans dire quelle lettre est écrite."""
    B, r = livre(), {}
    for sorte in ("première", "ordinaire", "haut"):
        lignes = B.choisir(h, sorte)
        v = [(L, x, rangs) for L in lignes for x, rangs in ou_les_lettres(L)]
        r[sorte] = {"lignes": len(lignes), "feuilles": len({L["feuille"] for L in lignes}), "grandes lettres": len(v),
                    "grandes lettres de mots absents de la carte, %": round(100 * mean(any(L["situes"][i][3] is None for i in rangs) for L, _, rangs in v))}
        if sorte == "haut":
            continue
        s, demi, utiles, ecarts = [B.place(*q) for q in v], [], defaultdict(list), defaultdict(list)
        for (L, x, rangs), place in zip(v, s):
            if sorte == "première" or B.couvre(L, x):
                utiles[id(L)].append(place)
            a, b = (B.place(L, x, rangs, moitie=i) for i in (0, 1))
            if a < PLAFOND and b < PLAFOND:
                demi.append((a - b) / 2)
        for L in lignes:
            ecarts[L["feuille"]].append(B.ecart(L))
        e = [ecarts[f] for f in sorted(ecarts)]
        moyenne, reel, _ = fiabilite(h, sorte)
        r[sorte].update({
            "sous le texte, sans les queues : écart moyen, puis part réelle de sa variation, d'une ligne à l'autre et dans la ligne": [
                round(x, 2) for x in (moyenne, *reel)],
            "lignes où la place change d'une grande lettre à l'autre": sum(max(p) - min(p) > VARIE for p in utiles.values()),
            "grandes lettres, par classe de place": [sum(a < x <= b for x in s) for a, b in zip((-99.0,) + CLASSES, CLASSES)],
            "erreur, d'après deux moitiés des mots": round(pstdev(demi), 2),
            "écart médian avec la ligne du dessus, en interlignes": [
                round(median(x for w in e for x in w), 2),
                P.milieu_95([median(x for i in t for x in e[i]) for t in P.tirages(len(e), 2000, GRAINE)], 2)],
            "lignes à plus de 4 interlignes sous celle du dessus": sum(x > 4 for w in e for x in w)})
    q = [y for L in B.choisir(h, "première") for v in groupes_de_hauteurs(L) for y in (x * math.sqrt(len(v) / (len(v) - 1)) for *_, x in v)]
    r.update({"interligne ordinaire, en pixels": round(B.scribe[h], 1),
              "queues, en pixels": {c: round(x) for c, x in sorted(B.queue[h].items()) if c in ("q", "y", "m", "qy")},
              "hauteur d'une même lettre dans la ligne, écart-type en %": round(pstdev(q), 1),
              "mots situés sur la photo, %": round(100 * mean(q is not None for L in B.lignes if L["main"] == h for *_, q in L["situes"]))})
    return r


def etalonner():
    cas = [(q, h) for q, mains in (("lignes ordinaires", "321"), ("la hauteur", "21"), ("à place égale", "321"), ("premières lignes", "21"),
                                   (SOUS, "21")) for h in mains] + [("les mots", "12"), ("la forme seule", "12")]
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        accord, mesure = bassin.map_async(verifier_un_scribe_simule, VERIFIER, chunksize=1), bassin.map_async(decrire, SCRIBES, chunksize=1)
        simules = dict(zip(cas, bassin.map(simuler, cas, chunksize=1)))
        accord, mesure = dict(zip(VERIFIER, accord.get())), {"scribe " + h: x for h, x in zip(SCRIBES, mesure.get())}
    for q, h in cas:
        if (q, h) in MOITIE and MOITIE[q, h] != math.floor(2 * simules[q, h]["moitié de l'attendu"] + 0.5) / 2:
            print("À revoir : la limite du « non »,", q, h, MOITIE[q, h], "pour une moitié de", simules[q, h]["moitié de l'attendu"])
    B, nom = livre(), lambda h: "scribe " + h if len(h) == 1 else "scribes 1 et 2"
    return {"fichiers lus": fichiers_lus(), "mesure": mesure, "contrôle, scribe 3": controle(B),
            "question 3, ce que les pages ouvertes du scribe 3 laissent prévoir": prevoir(B),
            "scribes simulés comme le scribe 3, sur les pages du contrôle : surplus propre, en moyenne": accord,
            "scribes simulés": {q: {nom(h): simules[q, h] for x, h in sorted(cas) if x == q}
                                for q in ("premières lignes", SOUS, "lignes ordinaires", "à place égale", "les mots", "la forme seule", "la hauteur")}}


# ------------------------------------------------------------------ 10. mesurer

def places_connues(T, texte):
    """[(place, est-ce p ou f, feuille)] pour toutes les grandes lettres du terrain."""
    return [(T.livre.place(L, x, rangs), s in PF, L["feuille"]) for L in T.lignes for x, s, _, rangs in lettres(L, texte)]


SANS = "non jugé : on ne pourrait pas trancher"


def juger_a_place_egale(r):
    if r["fourchette"][0] > INSUFFISANT:
        return "la place de la lettre ne suffit pas"
    return "la place de la lettre pourrait suffire" if r["fourchette"][1] < SUFFISANT else "indécis"


def pencher(lignes, texte):
    """p et f sont-ils plus à droite que k et t dans la ligne ? En centièmes de sa longueur, même calcul que le surplus vrai."""
    feuilles, n = defaultdict(lambda: [0.0, 0.0]), 0
    for L in lignes:
        v, poids = peser(choix(L, texte))
        if v:
            n += 1
            feuilles[L["feuille"]][0] += sum(k * x for x, _, k in v) / (L["droit"] - L["gauche"])
            feuilles[L["feuille"]][1] += poids
    comptes = [c for _, c in sorted(feuilles.items())]
    if len(comptes) < R.MIN_FEUILLES:
        return {"lignes": n, "écart": None, "fourchette": None}
    return {"lignes": n, "écart": round(P.cent([sum(c) for c in zip(*comptes)]), 1) + 0.0,
            "fourchette": P.milieu_95(P.refaire(comptes, P.tirages(len(comptes), TIRAGES, GRAINE), P.cent))}


def au_bout(B, lignes, texte):
    """[p et f, grandes lettres] : sous la ligne du dessus, puis au-delà de sa fin, à 8 pixels près. L'étude 146 écartait 60 pixels de chaque côté."""
    r = {"sous le texte": [0, 0], "au-delà de la fin": [0, 0]}
    for L in lignes:
        U = B.pages[L["page"]][L["k"] - 1]
        for x, s, _, _ in lettres(L, texte):
            ou = "sous le texte" if B.couvre(L, x) else "au-delà de la fin" if x > U["droit"] + MARGE else None
            if ou:
                r[ou][0] += s in PF
                r[ou][1] += 1
    return r


def croisees(L, texte):
    return [(a + (j + 0.5) / len(w) * (z - a), rangs, s in ("cph", "cfh"))
            for w, a, z, rangs in L[texte] if rangs for j, s in enumerate(w) if s in ("cph", "cfh", "ckh", "cth")]


def parmi(garder):
    """p et f contre k et t, sans les lettres que garder(ligne, lettre, rang du mot) refuse."""
    return lambda L, texte: [(x, rangs, s in PF) for x, s, _, rangs in lettres(L, texte) if garder(L, s, rangs[0])]


# La même comparaison avec d'autres lettres, puis avec une autre mesure de la place.
AUTRES_LETTRES = {
    "devant ch": devant_ch, "ailleurs": ailleurs, "p seul contre k et t": parmi(lambda L, s, i: s != "f"),
    "t contre k": lambda L, texte: [(x, rangs, s == "t") for x, s, _, rangs in lettres(L, texte) if s in KT], "cph et cfh contre ckh et cth": croisees,
    "mots situés seulement": parmi(lambda L, s, i: L["situes"][i][3]),
    "sans les mots qui suivent un dessin": parmi(lambda L, s, i: P.mots_entiers(L)[i][1] != "|")}
PARTOUT = {
    "sans compter les queues": {"queues": "non"}, "plafond 1,5": {"plafond": 1.5}, "plafond 3": {"plafond": 3.0},
    "même les lignes où la place ne change pas": {"seuil": -1.0},
    "sous le texte, queues seules": {"couvert": True, "queues": "seules"}, "sous le texte, queues d'à côté": {"couvert": True, "queues": "à côté"}}
AUTRES_PLACES = {"première": {**PARTOUT, SOUS: {"couvert": True}, FEUILLE: {"proches": True}},
                 "ordinaire": {**PARTOUT, "même sans texte au-dessus": {"couvert": False}, "sans les lignes écrites plus bas": {"serrees": True}}}


def resumer(r):
    return [r["propre"], r["fourchette"], r.get("tirages aussi bons sur 1000"), r["lignes"]]


def mesurer_un(cas):
    """Tout ce qui se mesure sur une sorte de lignes d'un scribe, ou une seule des autres mesures de la place."""
    h, sorte, quoi = cas
    B, graine = livre(), GRAINE + int(h)
    if quoi:
        T = Terrain(B, h, sorte, **AUTRES_PLACES[sorte][quoi])
        return {n: surplus(T.comparer(choix, n), graine) for n in (TEXTES if quoi in (SOUS, FEUILLE) else ("ZL",))}
    if sorte == "haut":
        lignes = B.choisir(h, sorte)
        camp = {n: [s in PF for L in lignes for _, s, _, _ in lettres(L, n)] for n in TEXTES}
        return {n: {"[p et f, grandes lettres]": [sum(v), len(v)], "p et f plus à droite que k et t": pencher(lignes, n)} for n, v in camp.items()}
    T = Terrain(B, h, sorte)
    r = {"surplus": {n: surplus(T.comparer(choix, n), graine) for n in TEXTES}, "places": {n: places_connues(T, n) for n in TEXTES},
         "autres lettres": {nom: resumer(surplus(T.comparer(camps, "ZL"), graine)) for nom, camps in AUTRES_LETTRES.items()},
         "autres mesures": {"p et f plus à droite que k et t": {n: pencher(T.lignes, n) for n in TEXTES}}}
    if sorte == "première":
        r["mots"] = {nom: {n: T.comparer(camps, n) for n in TEXTES} for nom, camps in LISTES.items()}
        r["hauteur"], r["pied"] = (monter(pentes(T, pied), graine) for pied in (False, True))
        r["autres mesures"]["selon la fin de la ligne du dessus, [p et f, grandes lettres]"] = {n: au_bout(B, T.lignes, n) for n in TEXTES}
    return r


def mesurer():
    B = livre()
    r = {"fichiers lus": fichiers_lus(), "contrôle, scribe 3": controle(B)}
    if not r["contrôle, scribe 3"]["réussi"]:
        return {**r, "réponse": "abstention : le contrôle échoue"}
    cas = [(h, sorte, "") for sorte in ("première", "ordinaire") for h in "321"]
    cas += [(h, sorte, quoi) for sorte in ("première", "ordinaire") for h in "321" for quoi in AUTRES_PLACES[sorte]]
    cas += [(h, "haut", "") for h in SCRIBES]
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        m = dict(zip(cas, bassin.map(mesurer_un, cas, chunksize=1)))

    def conclure(textes, limite):
        return {**textes, "réponse": ensemble([repondre(textes[n], limite) for n in TEXTES])}

    r["1. premières lignes"] = {}
    for h in "12":
        x, y = m[h, "première", ""]["surplus"], m[h, "première", FEUILLE]
        reponses = [confirmer(repondre(x[n], MOITIE["premières lignes", h]), y[n]) for n in TEXTES]
        r["1. premières lignes"]["scribe " + h] = {**x, FEUILLE: y, "réponse": ensemble(reponses)}
    r["1 bis. premières lignes, sous le texte seulement"] = {"scribe 2": conclure(m["2", "première", SOUS], MOITIE[SOUS, "2"])}
    r["2. lignes ordinaires"] = {"scribe " + h: conclure(m[h, "ordinaire", ""]["surplus"], MOITIE["lignes ordinaires", h]) if h in JUGES["2"] else
                                 {**m[h, "ordinaire", ""]["surplus"], "réponse": SANS} for h in SCRIBES}
    r["3. à place égale"] = {}
    for h in SCRIBES:
        x = {n: a_place_egale(m[h, "première", ""]["places"][n], m[h, "ordinaire", ""]["places"][n], GRAINE + int(h)) for n in TEXTES}
        r["3. à place égale"]["scribe " + h] = {**x, "réponse": ensemble([juger_a_place_egale(v) for v in x.values()]) if h in JUGES["3"] else SANS}
    r["4. les mots, scribes 1 et 2 réunis"] = {
        nom: conclure({n: surplus([f for h in "12" for f in m[h, "première", ""]["mots"][nom][n]], GRAINE) for n in TEXTES}, MOITIE[quoi, "12"])
        for nom, quoi in zip(LISTES, ("les mots", "la forme seule"))}
    r["5. la hauteur"] = {"scribe " + h: {"ZL": v, "réponse": repondre(v, MOITIE["la hauteur", h])} for h in "12" for v in [m[h, "première", ""]["hauteur"]]}

    def autres(h, sorte):
        v = {**m[h, sorte, ""]["autres lettres"], **{q: resumer(m[h, sorte, q]["ZL"]) for q in AUTRES_PLACES[sorte]}}
        return {"[surplus propre, fourchette, tirages sur 1000, lignes]": v, **m[h, sorte, ""]["autres mesures"]}

    r["autres mesures"] = {"scribe " + h: {
        "premières lignes": autres(h, "première"), "lignes ordinaires": autres(h, "ordinaire"), "lignes du haut de la page": m[h, "haut", ""],
        "les mots, ce scribe seul": {nom: {n: surplus(v[n], GRAINE) for n in TEXTES} for nom, v in m[h, "première", ""]["mots"].items()},
        "la hauteur, depuis le bas du mot": m[h, "première", ""]["pied"]} for h in SCRIBES}
    r["autres mesures"]["scribe 3"]["la hauteur, toutes ses premières lignes"] = m["3", "première", ""]["hauteur"]
    r["autres mesures"]["scribe 3"]["premières lignes, toutes"] = m["3", "première", ""]["surplus"]
    return r


if __name__ == "__main__":
    faire = {"etalonner": (etalonner, "ETALONNAGE.json"), "mesurer": (mesurer, "RESULTAT.json")}
    if len(sys.argv) < 2 or sys.argv[1] not in faire or sys.argv[2:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    calcul, fichier = faire[sys.argv[1]]
    chemin, r = os.path.join(ICI, fichier), json.loads(json.dumps(calcul()))
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print(fichier, "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(fichier, "écrit")
