#!/usr/bin/env python3
"""Second programme de l'étude 166, « la place au-dessus » : un recompte indépendant.

Écrit d'après METHODS.md seul, sans voir le premier programme. Bibliothèque standard, aucun réseau.

    python3 -B recompte.py                  recalcule et compare avec RESULTAT.json, à côté
    python3 -B recompte.py --json FICHIER   écrit ses propres résultats
    --tout                                  continue même si le contrôle échoue (copies d'essai)
"""
import csv, gzip, hashlib, json, os, random, re, sys
from bisect import bisect_left
from collections import defaultdict, namedtuple
from functools import lru_cache
from itertools import combinations
from math import exp, sqrt
from multiprocessing import Pool
from operator import add
from statistics import median

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(DEPOT, "research/2026-12-22-regles-des-scribes"))
import regles  # noqa: E402  le lecteur commun des transcriptions

CARTE = "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
ETUDE_146 = "research/2026-12-15-blanc-au-dessus/resultats/observations.csv"
DEUX = "ZL", "IT"
TIRAGES, GRAINE = 10000, 40816                              # une autre graine que le premier programme
RIEN = 1e-9                                                 # une limite comprise le reste malgré les arrondis du calcul
LARGEUR = {"1": 37, "2": 32, "3": 31, "4": 33, "5": 33}     # d'un signe, quand la ligne n'en dit rien
PF, KT, PIEDS = ("p", "f"), ("k", "t"), ("cph", "cfh", "ckh", "cth")

# Les noms du premier programme
Q1, Q1B, Q2 = "1. premières lignes", "1 bis. premières lignes, sous le texte seulement", "2. lignes ordinaires"
Q3, Q4, Q5 = "3. à place égale", "4. les mots, scribes 1 et 2 réunis", "5. la hauteur"
MOTS_A = "les mots en k, t, p ou f devant ch ou sh"
MOTS_B = "les autres mots contre ceux en kch et tch, sans les mots en p ou f"
PRINCIPAL, SOUS, MEME_FEUILLE = "p et f contre k et t", "sous le texte seulement", "emprunter à la même feuille"
SANS_TEXTE, PLUS_BAS = "même sans texte au-dessus", "sans les lignes écrites plus bas"
HAUTEUR, HAUTEUR_PIED = "hauteur", "hauteur, depuis le bas du mot"
BONS, A_DROITE = "tirages aussi bons sur 1000", "p et f plus à droite que k et t"

# Les scribes jugés et leurs deux limites : « oui » si la marge est au-dessus de la première, « non » si elle est au-dessous de la seconde.
# La seconde est la moitié de ce qu'on attend ; à la question 3, les deux ont été choisies sur des scribes simulés.
LIMITES = {Q1: {"scribe 1": (0, 6.5), "scribe 2": (0, 7)}, Q1B: {"scribe 2": (0, 3.5)}, Q2: {"scribe 2": (0, 2.5), "scribe 3": (0, 2.5)},
           Q3: {"scribe 3": (4, 5)}, Q4: {MOTS_A: (0, 3.5), MOTS_B: (0, 3)}, Q5: {"scribe 1": (0, 7), "scribe 2": (0, 6.5)}}
OUI_NON = {Q3: ("la place de la lettre ne suffit pas", "la place de la lettre pourrait suffire")}
NON_JUGE = "non jugé : on ne pourrait pas trancher"


# ------------------------------------------------------------ positions et ligne d'écriture

def mediane_ponderee(couples):
    """Première valeur triée où la somme des poids atteint la moitié du total, à un milliardième près."""
    couples = sorted(couples)
    moitie, somme = sum(p for _, p in couples) / 2, 0
    for valeur, poids in couples:
        somme += poids
        if somme >= moitie * (1 - 1e-9):
            return valeur


def classe(mot):
    """Classe de queue d'un mot : ce qui y descend sous la ligne. Les morceaux s'ajoutent : « q », « qy », « mY »…"""
    c = "q" if "q" in mot else ""
    for bas, a_la_fin, ailleurs in (({"m", "g", "j"}, "m", "M"), ({"y"}, "y", "Y")):
        c += a_la_fin if mot[-1] in bas else ailleurs if bas & set(mot) else ""
    return c or "-"


def lisibles(mot):
    return re.sub("[^a-z]", "", "".join(mot))


def recoller(L):
    """Mots entiers (une virgule ne sépare pas), et ce qui précède chacun : un point, ou « | » pour un dessin."""
    mots, avant = [L["mots"][0]], [None]
    for s, m in zip(L["seps"], L["mots"][1:]):
        if s == ",":
            mots[-1] += m
        else:
            mots.append(m)
            avant.append(s)
    return mots, avant


class Ligne:
    """Une ligne de ZL sur sa photographie, en pixels, y vers le bas."""

    def __init__(self, L, it, coupee, carte):
        self.page, self.main, self.feuille = L["page"], L["main"], L["feuille"]
        self.textes = {"ZL": recoller(L), "IT": it and recoller(it)}
        self.mots = self.textes["ZL"][0]
        self.classes = [(self.main, classe(m)) for m in self.mots]
        self.sorte = self.etat = None           # ni l'un ni l'autre si ZL et IT ne s'accordent pas, ou si un autre texte coupe la page
        if it and it["debut"] == L["debut"] and not coupee:
            self.etat = "ouvre" if L["debut"] else "continue"
        vus = [carte.get("%s.%d.w%d" % (L["page"], L["num"], n + 1)) for n in range(len(self.mots))]
        vus = [v if v and lisibles(v["eva"]) == lisibles(m) else None for v, m in zip(vus, self.mots)]
        photos = {v["image"] for v in vus if v}
        self.photo = photos.pop() if len(photos) == 1 else None
        self.boites = [v and v["ink"] for v in vus]
        if self.photo:
            self.etendre()

    def etendre(self):
        """Bords de tous les mots : ceux de la carte, sinon des bords estimés."""
        B, n = self.boites, [len(m) for m in self.mots]
        signe = [(b[2] - b[0]) / k for b, k in zip(B, n) if b and k >= 3]
        signe = median(signe) if len(signe) >= 3 else LARGEUR[self.main]
        blanc = [b[0] - a[2] for a, b in zip(B, B[1:]) if a and b and 0 <= b[0] - a[2] < 4 * signe]
        blanc = median(blanc) if len(blanc) >= 3 else 0.9 * signe
        self.bords = [(b[0], b[2]) if b else None for b in B]
        situes = [i for i, b in enumerate(B) if b]
        x = B[situes[0]][0]
        for i in range(situes[0] - 1, -1, -1):
            x -= blanc + n[i] * signe
            self.bords[i] = (x, x + n[i] * signe)
        for a, b in zip(situes, situes[1:] + [len(B)]):
            x, f = B[a][2], 1
            if a + 1 < b < len(B):      # entre deux mots situés, un seul facteur pour que tout tienne
                f = (B[b][0] - x) / (signe * sum(n[a + 1:b]) + blanc * (b - a))
            for i in range(a + 1, b):
                x += f * (blanc + n[i] * signe)
                self.bords[i] = (x - f * n[i] * signe, x)
        self.gauche, self.droite = self.bords[0][0], self.bords[-1][1]

    def bord(self, i, j):
        """Bord gauche du signe j du mot i ; avec j + 0,5, le milieu du signe."""
        g, d = self.bords[i]
        return g + j / len(self.mots[i]) * (d - g)

    def points(self, queue, flou, premiere=False):
        """Un point par mot situé : milieu, bas sans la queue habituelle, poids, numéro du mot."""
        B = [((b[0] + b[2]) / 2, b[3], c, i) for i, (b, c) in enumerate(zip(self.boites, self.classes)) if b]
        P = [(x, y - queue.get(c, 0), 1 / max(3, flou.get(c, 8)), i) for x, y, c, i in B if c[1] == "-" or not premiere]
        return P or [(x, y - 15, 0.1, i) for x, y, _, i in B]

    def tirer(self, P):
        """La ligne droite : pente et hauteur, par médianes pondérées. La distance entre deux points est prise en x."""
        pentes = [((b[1] - a[1]) / (b[0] - a[0]), abs(b[0] - a[0]) * min(a[2], b[2]))
                  for a, b in combinations(P, 2) if abs(b[0] - a[0]) > 100]
        self.pente, X = 0, [p[0] for p in P]
        if len(pentes) >= 3:
            borne = 0.05 if max(X) - min(X) > 400 else 0.03
            self.pente = max(-borne, min(borne, mediane_ponderee(pentes)))
        self.hauteur = mediane_ponderee([(y - self.pente * x, poids) for x, y, poids, _ in P])

    def droit(self, x):
        return self.pente * x + self.hauteur

    def ecriture(self, x, sans=(), dessus=False):
        """La ligne d'écriture en x, sans les mots `sans` ; `dessus` : sans ses mots à 40 pixels de x."""
        haut = bas = 0
        for i, xm, poids, e, g, d in self.appuis:
            u = (x - xm) / 200
            if -3 < u < 3 and i not in sans and not (dessus and g <= x <= d):
                k = poids * exp(-u * u / 2)
                haut += k * e
                bas += k
        return self.pente * x + self.hauteur + haut / (bas + 0.1)

    def couvre(self, x):
        return self.gauche - 8 - RIEN <= x <= self.droite + 8 + RIEN


def ajuster(lignes):
    """Trois passes : la ligne droite de chaque ligne, puis la queue habituelle de chaque classe de mots."""
    queue, flou = {}, {}
    for passe in range(3):
        restes = defaultdict(list)
        for L in lignes:
            L.tirer(L.points(queue, flou, passe == 0))
            for b, c in zip(L.boites, L.classes):
                if b:
                    restes[c].append(b[3] - L.droit((b[0] + b[2]) / 2))
        brut = {c: median(r) for c, r in restes.items() if len(r) >= 15}
        flou = {c: 1.4826 * median(abs(v - m) for v in restes[c]) for c, m in brut.items()}
        queue = {c: m - brut.get((c[0], "-"), 0) for c, m in brut.items()}
    for L in lignes:
        L.appuis = []
        for x, y, poids, i in L.points(queue, flou):
            e = y - L.droit(x)
            L.appuis.append((i, x, poids * 14 / max(14, abs(e)), e, L.bords[i][0] - 40 - RIEN, L.bords[i][1] + 40 + RIEN))
        L.queue_du_mot = [queue.get(c, 0) for c in L.classes]
        L.queues = [(L.bord(i, j + 0.5), queue.get((L.main, "m" if s in "mgj" else s), 0))
                    for i, m in enumerate(L.mots) for j, s in enumerate(m) if s in ("q", "y", "m", "g", "j")]


def distance(A, B):
    """Longueur couverte par les deux lignes, et écart entre elles au milieu."""
    g, d = max(A.gauche, B.gauche), min(A.droite, B.droite)
    return d - g, B.ecriture((g + d) / 2) - A.ecriture((g + d) / 2)


def mettre_en_page(pages):
    """Interligne de chaque page ; puis, pour chaque ligne, sa sorte, les lignes du dessus et le bloc de texte."""
    ecarts = defaultdict(list)
    for page, lignes in pages.items():
        for A, B in zip(lignes, lignes[1:]):    # deux lignes P0 qui se suivent, la seconde sans début ni dans ZL ni dans IT
            if A.photo and A.photo == B.photo and B.etat == "continue":
                commun, e = distance(A, B)
                if commun > 100 and 25 < e < 200:
                    ecarts[page].append(e)
    for page, lignes in pages.items():
        meme_main = [e for p, autres in pages.items() if autres[0].main == lignes[0].main for e in ecarts[p]]
        interligne = median(ecarts[page] if len(ecarts[page]) >= 4 else meme_main)
        for n, L in enumerate(lignes):
            if L.photo:
                avant, voisines = lignes[n - 1] if n else None, [P for P in lignes if P.photo == L.photo]
                L.interligne, L.dessus = interligne, [P for P in reversed(lignes[:n]) if P.photo == L.photo]
                L.bloc = (sorted(P.gauche for P in voisines)[len(voisines) // 4], sorted(P.droite for P in voisines)[3 * len(voisines) // 4])
                if avant and avant.photo == L.photo:
                    L.sorte = {"ouvre": "première", "continue": "ordinaire"}.get(L.etat)
                    commun, e = distance(avant, L)
                    L.plus_bas = commun > 0 and e > 1.25 * interligne
                elif L.etat == "ouvre" and (not avant or avant.photo):
                    L.sorte = "haut"


# ------------------------------------------------------------ les deux transcriptions

# Une grande lettre, ou un mot entier (signe = None) pris en son milieu. `touche` : les mots de ZL à cet endroit.
Objet = namedtuple("Objet", "x signe devant mot touche situe dessin")


def aligner(a, b):
    """Pour chaque signe de b, le numéro du signe de a placé en face, ou None ; le moins de changements."""
    if a == b:
        return list(range(len(a)))
    D = [list(range(len(b) + 1))]
    for i, s in enumerate(a, 1):
        haut, r = D[-1], [i]
        for j, t in enumerate(b, 1):
            r.append(min(haut[j - 1] + (s != t), haut[j] + 1, r[j - 1] + 1))
        D.append(r)
    i, j, face = len(a), len(b), [None] * len(b)
    while i and j:
        if D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
            face[j] = i
        elif D[i][j] == D[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return face


def poser(L, mots, avant):
    """Les mots d'une transcription sur la ligne L : chacun va du premier au dernier signe de ZL placé en face des siens."""
    ou = [(i, j) for i, m in enumerate(L.mots) for j in range(len(m))]
    face, n, objets = aligner(sum(L.mots, ()), sum(mots, ())), 0, []
    for k, (m, s) in enumerate(zip(mots, avant)):
        f = [ou[c] for c in face[n:n + len(m)] if c is not None]
        n += len(m)
        if f and k:                             # le premier mot de la ligne ne compte pas
            g, d = L.bord(*f[0]), L.bord(f[-1][0], f[-1][1] + 1)
            touche = {i for i, _ in f}
            mot = m, touche, all(L.boites[i] for i in touche), s == "|"
            objets += [Objet(g + (j + 0.5) / len(m) * (d - g), c, m[j + 1:j + 2] in (("ch",), ("sh",)), *mot)
                       for j, c in enumerate(m) if c in PF + KT + PIEDS]
            objets.append(Objet((g + d) / 2, None, None, *mot))
    return objets


def coupees():
    """Les lignes P0 de ZL qu'un titre, une ligne centrée ou un autre texte de type P sépare de celle d'avant, ou du haut de la page."""
    r, coupe = set(), False
    with open(os.path.join(DEPOT, regles.FICHIERS["ZL"]), encoding="utf-8") as f:
        for brut in f.read().splitlines():
            lieu = regles.LOCUS.match(brut)
            if not lieu:
                coupe = coupe and not regles.PAGE.match(brut)
            elif lieu.group(4) == "P0":
                if coupe:
                    r.add((lieu.group(1), int(lieu.group(2))))
                coupe = False
            else:
                coupe = coupe or lieu.group(4)[0] == "P"
    return r


@lru_cache(None)
def toutes_les_lignes():
    with gzip.open(os.path.join(DEPOT, CARTE), "rt", encoding="utf-8") as f:
        carte = json.load(f)[1]
    it, coupe, pages = {(L["page"], L["num"]): L for L in regles.lire("IT")}, coupees(), defaultdict(list)
    for L in regles.lire("ZL"):
        cle = L["page"], L["num"]
        pages[L["page"]].append(Ligne(L, it.get(cle), cle in coupe, carte))
    ajuster([L for lignes in pages.values() for L in lignes if L.photo])
    mettre_en_page(pages)
    utiles = [L for lignes in pages.values() for L in lignes if L.sorte]
    for L in utiles:
        L.objets = {nom: poser(L, *L.textes[nom]) for nom in DEUX}
    return utiles


def lignes_de(main, sorte):
    return [L for L in toutes_les_lignes() if L.main == main and L.sorte == sorte]


@lru_cache(None)
def pages_ouvertes():
    """Les 21 pages du scribe 3 que l'étude 146 a déjà ouvertes."""
    with open(os.path.join(DEPOT, ETUDE_146), encoding="utf-8", newline="") as f:
        return {l["page"] for l in csv.DictReader(f)}


# ------------------------------------------------------------ la place au-dessus

def regarder(L, x, sans=()):
    """Au-dessus de x, en interlignes : l'écart entre les deux lignes (None si rien ne couvre x), la plus longue queue à 35 pixels
    au plus, la plus longue de 35 à 100. Et : la ligne d'avant couvre-t-elle x ?"""
    y, sous = L.ecriture(x, sans), L.dessus[0].couvre(x)
    for P in L.dessus:
        if P.couvre(x):
            e = y - P.ecriture(x, dessus=True)
            if e >= 15 - RIEN:
                pres = loin = 0
                for xq, q in P.queues:
                    if abs(xq - x) <= 35 + RIEN:
                        pres = max(pres, q)
                    elif abs(xq - x) <= 100 + RIEN:
                        loin = max(loin, q)
                return e / L.interligne, pres / L.interligne, loin / L.interligne, sous
    return None, 0, 0, sous


def place(vue, plafond=2):
    return plafond if vue[0] is None else min(plafond, vue[0] - vue[1])


def contre(un, deux, garde=lambda o: True):
    """Genre d'une lettre : 0 si elle est dans `un`, 1 si elle est dans `deux`, None si elle ne compte pas."""
    return lambda o: None if o.signe is None or not garde(o) else 0 if o.signe in un else 1 if o.signe in deux else None


def avant_ch(mot, signes):
    return any(a in signes and b in ("ch", "sh") for a, b in zip(mot, mot[1:]))


def mots_a(o):
    return None if o.signe else int(not avant_ch(o.mot, PF + KT))


def mots_b(o):
    return None if o.signe or {"p", "f", "cph", "cfh"} & set(o.mot) else int(avant_ch(o.mot, KT))


# Une mesure : le genre des lettres (ou des mots), la place, « sous le texte seulement », de combien la place doit changer dans
# une ligne pour qu'elle compte ou prête, et `ensemble` : la ligne M peut-elle prêter à L ? (Si c'est non pour L et L, L est écartée.)
Mesure = namedtuple("Mesure", "genre place sous seuil ensemble", defaults=(place, False, 0.05, lambda L, M: True))
pf_kt = contre(PF, KT)
LETTRES = {
    "devant ch": Mesure(contre(PF, KT, lambda o: o.devant)),
    "ailleurs": Mesure(contre(PF, KT, lambda o: not o.devant)),
    "p seul contre k et t": Mesure(contre(("p",), KT)),
    "t contre k": Mesure(contre(("t",), ("k",))),
    "cph et cfh contre ckh et cth": Mesure(contre(PIEDS[:2], PIEDS[2:])),
    "mots situés seulement": Mesure(contre(PF, KT, lambda o: o.situe)),
    "sans les mots qui suivent un dessin": Mesure(contre(PF, KT, lambda o: not o.dessin)),
    PLUS_BAS: Mesure(pf_kt, ensemble=lambda L, M: not L.plus_bas and not M.plus_bas),       # elles ne prêtent pas non plus
    "sans compter les queues": Mesure(pf_kt, lambda v: 2 if v[0] is None else min(2, v[0])),
    "plafond 1,5": Mesure(pf_kt, lambda v: place(v, 1.5)),
    "plafond 3": Mesure(pf_kt, lambda v: place(v, 3)),
    "même les lignes où la place ne change pas": Mesure(pf_kt, seuil=-1),                   # elles prêtent aussi
    "sous le texte, queues seules": Mesure(pf_kt, lambda v: 1 - v[1], True),
    "sous le texte, queues d'à côté": Mesure(pf_kt, lambda v: 1 - v[2], True),
    SOUS: Mesure(pf_kt, sous=True),
    MEME_FEUILLE: Mesure(pf_kt, ensemble=lambda L, M: L.feuille == M.feuille),
    SANS_TEXTE: Mesure(pf_kt)}
# Pour les hauteurs, qui ne comparent pas deux genres, seule la place sert.
MOTS_ET_HAUTEURS = {MOTS_A: Mesure(mots_a), MOTS_B: Mesure(mots_b), HAUTEUR: Mesure(None), HAUTEUR_PIED: Mesure(None)}
MESURES = {PRINCIPAL: Mesure(pf_kt), **LETTRES, **MOTS_ET_HAUTEURS}
AUTRES = {"première": [m for m in LETTRES if m not in (PLUS_BAS, SANS_TEXTE)], "ordinaire": [m for m in LETTRES if m not in (SOUS, MEME_FEUILLE)]}


def mesures(nom, sorte):
    """Toutes les mesures dans ZL ; dans IT, celles des questions."""
    if nom == "ZL":
        return [PRINCIPAL, *AUTRES[sorte], *(MOTS_ET_HAUTEURS if sorte == "première" else ())]
    return [PRINCIPAL, SOUS, MEME_FEUILLE, MOTS_A, MOTS_B] if sorte == "première" else [PRINCIPAL]


# ------------------------------------------------------------ une ligne : le vrai et l'emprunté

# Un surplus moyen et une pente sont des fractions. Un nombre complexe, haut + bas·i, en garde les deux termes : on les
# additionne d'un coup, par ligne, par feuille ou par tirage. `surplus` et `pente` rendent la fonction qui, des places, tire ce nombre.

def fraction(z):
    return z.real / z.imag if z.imag else None


def surplus(choix, seuil):
    """Place moyenne du premier genre moins celle du second, en centièmes d'interligne, pesée par ab/(a + b)."""
    un, deux = ([i for i, genre in choix if genre == k] for k in (0, 1))
    if not un or not deux:
        return None
    poids = len(un) * len(deux) / (len(un) + len(deux))

    def calcul(places):
        a, b = [places[i] for i in un], [places[i] for i in deux]
        if max(a + b) - min(a + b) > seuil:         # sinon la ligne ne dit rien
            return complex(100 * poids * (sum(a) / len(a) - sum(b) / len(b)), poids)
    return calcul


def pente(groupes):
    """Produits hauteur × place, et carrés de la place, autour des moyennes de chaque groupe."""
    def calcul(places):
        z = 0j
        for g in groupes:
            m = sum(places[i] for i, _ in g) / len(g)
            z += complex(sum((h - 100) * (places[i] - m) for i, h in g), sum((places[i] - m) ** 2 for i, _ in g))
        return z
    return calcul if groupes else None


def hauteurs(L, objets, du_pied):
    """Question 5 : par lettre, au moins deux fois dans la ligne, ses hauteurs en % de leur moyenne."""
    groupes = defaultdict(list)
    for i, o in enumerate(objets):
        if o.signe in PF + KT and o.situe and sum(s in PF + KT + PIEDS for s in o.mot) == 1:
            n, = o.touche
            bas = L.boites[n][3] - L.queue_du_mot[n] if du_pied else L.ecriture(o.x, o.touche)
            h = bas - L.boites[n][1]
            if 20 < h < 200:
                groupes[o.signe].append((i, h))
    return [[(i, 100 * h * len(g) / sum(h for _, h in g)) for i, h in g] for g in groupes.values() if len(g) > 1]


def comparer(L, preteuses, nom, titres):
    """{mesure: (feuille, vrai, [emprunté à chaque ligne qui peut prêter])}, pour les mesures où cette ligne peut répondre."""
    objets, cas = L.objets[nom], {}
    vues = [regarder(L, o.x, o.touche) for o in objets]
    for titre in titres:
        m = MESURES[titre]
        sous = m.sous or L.sorte == "ordinaire" and titre != SANS_TEXTE      # les lignes ordinaires : toujours sous le texte, sauf ici
        if m.genre:
            choix = [(i, m.genre(o)) for i, o in enumerate(objets) if vues[i][3] or not sous]
            choix = [(i, g) for i, g in choix if g is not None]
            calcul = surplus(choix, m.seuil)
        else:
            groupes = hauteurs(L, objets, titre == HAUTEUR_PIED)
            choix, calcul = sum(groupes, []), pente(groupes)
        vrai = calcul and calcul([m.place(v) for v in vues])
        if vrai is not None and m.ensemble(L, L):
            cas[titre] = m, sous, [i for i, _ in choix], calcul, vrai, []
    utiles, (g, d) = {i for c in cas.values() for i in c[2]}, L.bloc
    for M in preteuses if cas else ():
        if M is not L:
            g2, d2 = M.bloc
            la = {i: regarder(M, objets[i].x if M.bloc == L.bloc else g2 + (objets[i].x - g) * (d2 - g2) / (d - g)) for i in utiles}
            for m, sous, choix, calcul, _, prets in cas.values():
                if m.ensemble(L, M) and not (sous and not all(la[i][3] for i in choix)):
                    z = calcul({i: m.place(la[i]) for i in choix})
                    if z is not None:
                        prets.append(z)
    return {titre: (L.feuille, vrai, prets) for titre, (_, _, _, _, vrai, prets) in cas.items() if prets}


@lru_cache(None)
def comparaisons(nom, main, sorte, ouvertes):
    """Les lignes d'un scribe, mesure par mesure : celles des 21 pages ouvertes, ou toutes les autres."""
    lignes, r = lignes_de(main, sorte), defaultdict(list)
    for L in lignes:
        if (L.page in pages_ouvertes()) == ouvertes:
            preteuses = lignes if sorte == "première" else [M for M in lignes if M.page == L.page and M.photo == L.photo]
            for m, c in comparer(L, preteuses, nom, mesures(nom, sorte)).items():
                r[m].append(c)
    return r


# ------------------------------------------------------------ marges, tirages, réponses

def arrondi(x, decimales=1):
    return None if x is None else round(x, decimales) + 0.0


class Marge(list):
    """Les deux bornes d'une marge. `jeu` : de combien une autre graine pourrait déplacer chacune."""


def fourchette(F, valeur, nom, decimales=1):
    """Marge : des feuilles pliées entières, tirées au sort avec remise. Rien à moins de quatre feuilles."""
    if len(F) < 4:
        return None
    S, alea = [F[f] for f in sorted(F)], random.Random("%d %s" % (GRAINE, nom))
    sommes = [[0] * TIRAGES for _ in S[0]]
    for _ in S:                                     # une feuille de plus dans chacun des tirages
        tirees = alea.choices(S, k=TIRAGES)
        sommes = [[x + feuille[j] for x, feuille in zip(somme, tirees)] for j, somme in enumerate(sommes)]
    v = sorted(x for x in map(valeur, zip(*sommes)) if x is not None)
    if not v:
        return None
    rangs, k = (int(0.025 * len(v)), int(0.975 * len(v))), int(4 * sqrt(2 * 0.025 * 0.975 * len(v)))
    marge = Marge(arrondi(v[r], decimales) for r in rangs)
    marge.jeu = [max(v[r] - v[max(r - k, 0)], v[min(r + k, len(v) - 1)] - v[r]) for r in rangs]    # 4 écarts-types
    return marge


def propre(t):
    vrai, emprunte = fraction(t[0]), fraction(t[1])
    return None if vrai is None or emprunte is None else vrai - emprunte


def bilan(cas, nom):
    """Vrai, emprunté, propre, marge et tirages. À moins de quatre feuilles, seulement les comptes.
    « Sans une feuille » : ses lignes ne sont plus dans la somme, mais elles prêtent encore aux autres."""
    r = dict.fromkeys(("lignes", "feuilles", "propre", "fourchette", "vrai", "emprunté", BONS, "sans une feuille, de"))
    F = defaultdict(lambda: [0, 0])
    for feuille, vrai, prets in cas:
        F[feuille][0] += vrai
        F[feuille][1] += sum(prets) / len(prets)
    r["lignes"], r["feuilles"] = len(cas), len(F)
    tout = [sum(c) for c in zip(*F.values())]
    if len(F) >= 4 and propre(tout) is not None:
        vrai, alea, sommes = fraction(tout[0]), random.Random("%d tirages %s" % (GRAINE, nom)), [0] * TIRAGES
        for _, _, prets in cas:
            sommes = list(map(add, sommes, alea.choices(prets, k=TIRAGES)))
        bons = sum(z.imag != 0 and fraction(z) >= vrai - 1e-9 for z in sommes)
        moins_une = [x for x in (propre([t - x for t, x in zip(tout, f)]) for f in F.values()) if x is not None]
        r["propre"], r["vrai"], r["emprunté"] = map(arrondi, (propre(tout), vrai, fraction(tout[1])))
        r["fourchette"], r[BONS] = fourchette(F, propre, nom), arrondi(1000 * (bons + 1) / (TIRAGES + 1))
        r["sans une feuille, de"] = [arrondi(min(moins_une)), arrondi(max(moins_une))]
    return r


def reponse(question, qui, x):
    """La réponse que donnent les chiffres arrondis de x. Les conditions sont lues dans l'ordre, la première remplie l'emporte.
    ZL et IT doivent dire la même chose ; la question 5 n'a que ZL."""
    if qui not in LIMITES[question]:
        return NON_JUGE
    (limite_oui, limite_non), (oui, non), dites = LIMITES[question][qui], OUI_NON.get(question, ("oui", "non")), set()
    for n in DEUX:
        if n in x:
            marge, bons = x[n]["fourchette"], x[n].get(BONS, 0)                 # pas de tirages à la question 3
            meme = x[MEME_FEUILLE][n][BONS] if MEME_FEUILLE in x else 0         # question 1 : quand la même feuille prête seule
            if not marge:
                dites.add("abstention")                                         # moins de quatre feuilles
            elif marge[0] > limite_oui and bons < 25:
                dites.add("indécis" if meme is None or meme >= 25 else oui)
            else:
                dites.add(non if marge[1] < limite_non else "indécis")
    return dites.pop() if len(dites) == 1 else "indécis"


# ------------------------------------------------------------ question 3 et autres mesures

def fois_plus(t):
    """p et f trouvés dans les premières lignes, sur ceux qu'on attend d'après les lignes ordinaires à place égale."""
    trouves = attendus = 0
    for c in range(0, 8, 2):                        # les quatre premières classes de place
        if t[c + 13]:
            trouves += t[c]
            attendus += t[c + 1] * t[c + 12] / t[c + 13]
    return trouves / attendus if attendus else None


def a_place_egale(nom, main):
    """Question 3. Par feuille : [p et f, grandes lettres] dans six classes de place, premières lignes puis ordinaires."""
    F = defaultdict(lambda: [0] * 24)
    for k, sorte in ((0, "première"), (12, "ordinaire")):
        for L in lignes_de(main, sorte):
            for o in L.objets[nom]:
                if o.signe in PF + KT:
                    p = place(regarder(L, o.x, o.touche))
                    c = k + 2 * (5 if p == 2 else bisect_left((0.85, 1, 1.2, 1.5), p))
                    F[L.feuille][c] += o.signe in PF
                    F[L.feuille][c + 1] += 1
    t = [sum(c) for c in zip(*F.values())]
    paires, marge = [t[i:i + 2] for i in range(0, 24, 2)], fourchette(F, fois_plus, "place égale %s %s" % (nom, main), 2)
    return {"feuilles": len(F), "premières lignes, [p et f, grandes lettres] par classe de place": paires[:6],
            "lignes ordinaires, de même": paires[6:], "fois plus": marge and arrondi(fois_plus(t), 2), "fourchette": marge}


def compte(lettres):
    return [sum(o.signe in PF for o in lettres), sum(o.signe in PF + KT for o in lettres)]


def plus_a_droite(nom, main, sorte):
    """De combien p et f sont plus à droite que k et t, en % de la longueur de la ligne. Toutes les lignes de cette sorte servent."""
    F, n = defaultdict(lambda: [0]), 0
    for L in lignes_de(main, sorte):
        a, b = ([o.x for o in L.objets[nom] if o.signe in genre] for genre in (PF, KT))
        if a and b:
            poids, n = len(a) * len(b) / (len(a) + len(b)), n + 1
            F[L.feuille][0] += complex(100 * poids * (sum(a) / len(a) - sum(b) / len(b)) / (L.droite - L.gauche), poids)
    marge = fourchette(F, lambda t: fraction(t[0]), "à droite %s %s %s" % (nom, main, sorte))
    return {"lignes": n, "écart": marge and arrondi(fraction(sum(f[0] for f in F.values()))), "fourchette": marge}


def fin_du_dessus(nom, main):
    """p et f parmi les grandes lettres des premières lignes, sous la ligne d'avant et au-delà de sa fin."""
    lettres = [(o, L.dessus[0]) for L in lignes_de(main, "première") for o in L.objets[nom]]
    return {"sous le texte": compte([o for o, P in lettres if P.couvre(o.x)]),
            "au-delà de la fin": compte([o for o, P in lettres if o.x > P.droite and not P.couvre(o.x)])}


# ------------------------------------------------------------ le tout, par deux processus

def controle(nom):
    """Les premières lignes des 21 pages ouvertes du scribe 3 ; elles empruntent à toutes celles de ce scribe."""
    cas = comparaisons(nom, "3", "première", True)
    demandees = [PRINCIPAL, MEME_FEUILLE, SOUS, MOTS_A, MOTS_B] + (["devant ch", "ailleurs", HAUTEUR, HAUTEUR_PIED] if nom == "ZL" else [])
    return {m: bilan(cas[m], "contrôle %s %s" % (nom, m)) for m in demandees}


def le_reste(part):
    """Une part des autres mesures : {(transcription, scribes, sorte de lignes ou question, mesure): résultat}."""
    r = {}
    for nom, sorte in part:
        demandes = [(main, m) for main in "123" for m in mesures(nom, sorte)]
        demandes += [("12", m) for m in (MOTS_A, MOTS_B) if sorte == "première"]
        for mains, m in demandes:
            cas = [c for main in mains for ouvertes in (True, False) for c in comparaisons(nom, main, sorte, ouvertes)[m]]
            r[nom, mains, sorte, m] = bilan(cas, "%s %s %s %s" % (nom, sorte, mains, m))
        for main in "123":
            r[nom, main, sorte, "à droite"] = plus_a_droite(nom, main, sorte)
            if sorte == "première":
                r[nom, main, "fin"] = fin_du_dessus(nom, main)
                r[nom, main, "haut"] = compte([o for L in lignes_de(main, "haut") for o in L.objets[nom]])
                r[nom, main, "haut", "à droite"] = plus_a_droite(nom, main, "haut")
            else:
                r[nom, main, Q3] = a_place_egale(nom, main)
    return r


def sans_feuille(r):
    return {k: v for k, v in r.items() if k != "sans une feuille, de"}


def calculer(tout):
    """Tous les résultats, sous les mêmes noms que le premier programme."""
    s = {"fichiers lus": {}}
    for chemin in (*regles.FICHIERS.values(), CARTE, ETUDE_146):
        with open(os.path.join(DEPOT, chemin), "rb") as f:
            s["fichiers lus"][chemin] = hashlib.sha256(f.read()).hexdigest()
    with Pool(1) as pool1, Pool(1) as pool2:        # chacun garde en mémoire les lignes qu'il a déjà comparées pour le contrôle
        attendus = pool1.apply_async(controle, ("ZL",)), pool2.apply_async(controle, ("IT",))
        c = dict(zip(DEUX, (a.get() for a in attendus)))
        principal, meme = ({n: c[n][m] for n in DEUX} for m in (PRINCIPAL, MEME_FEUILLE))
        reussi = reponse(Q1, "scribe 1", {**principal, MEME_FEUILLE: meme}) == "oui"        # même règle ; la limite du « non » n'y sert pas
        k = s["contrôle, scribe 3"] = {PRINCIPAL: principal, MEME_FEUILLE: meme, "réussi": reussi}
        if not reussi and not tout:
            return s
        attendus = (pool1.apply_async(le_reste, ([("ZL", "première")],)),
                    pool2.apply_async(le_reste, ([("IT", "première"), ("IT", "ordinaire"), ("ZL", "ordinaire")],)))
        r = {cle: x for a in attendus for cle, x in a.get().items()}

    def zl_it(*cle):
        return {n: r[(n, *cle)] for n in DEUX}
    k[SOUS], k["devant ch, puis ailleurs"] = {n: c[n][SOUS] for n in DEUX}, [c["ZL"]["devant ch"], c["ZL"]["ailleurs"]]
    k.update({m: {n: c[n][m] for n in DEUX} for m in (MOTS_A, MOTS_B)})
    k.update({m: sans_feuille(c["ZL"][m]) for m in (HAUTEUR, HAUTEUR_PIED)})
    for q in (Q1, Q1B, Q2, Q3, Q4, Q5, "autres mesures"):
        s[q] = {}
    for h in "12":
        s[Q1]["scribe " + h] = {**zl_it(h, "première", PRINCIPAL), MEME_FEUILLE: zl_it(h, "première", MEME_FEUILLE)}
        s[Q5]["scribe " + h] = {"ZL": sans_feuille(r["ZL", h, "première", HAUTEUR])}
    s[Q1B]["scribe 2"] = zl_it("2", "première", SOUS)
    s[Q4] = {m: zl_it("12", "première", m) for m in (MOTS_A, MOTS_B)}
    for h in "123":
        s[Q2]["scribe " + h], s[Q3]["scribe " + h] = zl_it(h, "ordinaire", PRINCIPAL), zl_it(h, Q3)
        courts = {sorte: {"[surplus propre, fourchette, tirages sur 1000, lignes]":
                          {m: [r["ZL", h, sorte, m][v] for v in ("propre", "fourchette", BONS, "lignes")] for m in AUTRES[sorte]},
                          A_DROITE: zl_it(h, sorte, "à droite")} for sorte in AUTRES}
        courts["première"]["selon la fin de la ligne du dessus, [p et f, grandes lettres]"] = zl_it(h, "fin")
        a = s["autres mesures"]["scribe " + h] = {
            "premières lignes": courts["première"], "lignes ordinaires": courts["ordinaire"],
            "lignes du haut de la page": {n: {"[p et f, grandes lettres]": r[n, h, "haut"], A_DROITE: r[n, h, "haut", "à droite"]} for n in DEUX},
            "les mots, ce scribe seul": {m: zl_it(h, "première", m) for m in (MOTS_A, MOTS_B)},
            "la hauteur, depuis le bas du mot": sans_feuille(r["ZL", h, "première", HAUTEUR_PIED])}
        if h == "3":
            a["la hauteur, toutes ses premières lignes"] = sans_feuille(r["ZL", h, "première", HAUTEUR])
            a["premières lignes, toutes"] = zl_it(h, "première", PRINCIPAL)
    for q in LIMITES:
        for qui, x in s[q].items():
            x["réponse"] = reponse(q, qui, x)
    return s


# ------------------------------------------------------------ comparaison avec le premier programme

def aplatir(x, chemin="", jeu=0):
    """Toutes les valeurs d'un résultat : (chemin, (valeur, jeu du hasard))."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from aplatir(v, "%s > %s" % (chemin, k) if chemin else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from aplatir(v, "%s > %d" % (chemin, i), x.jeu[i] if isinstance(x, Marge) else 0)
    else:
        yield chemin, (x, jeu)


def accord(chemin, a, b, jeu, hasard=True):
    """Deux valeurs s'accordent-elles ? Ce qui est tiré au sort a droit à la tolérance fixe de la méthode ou, si elle est trop
    étroite pour deux graines différentes, à quatre écarts-types de la différence entre deux passages (sauf si `hasard` est faux)."""
    if chemin.endswith("réussi"):
        return (a in (True, "oui")) == b
    if not all(isinstance(v, (int, float)) for v in (a, b)) or all(isinstance(v, int) for v in (a, b)):
        return a == b                               # comptes, réponses, valeurs absentes
    permis = 0.01 if chemin.endswith("fois plus") else 0.1
    if re.search(r"sur 1000$|lignes\] > [^>]+ > 2$", chemin):
        permis, jeu = 5, 4 * sqrt(2 * b * (1000 - b) / TIRAGES)
    elif re.search(r"fourchette > \d$|lignes\] > [^>]+ > 1 > \d$", chemin):
        permis = 0.05 * abs(a) if Q3 in chemin else 1 if "hauteur" in chemin else 0.5
    return abs(a - b) <= (max(permis, jeu) if hasard else permis) + 1e-9


def au_bord(chemin, ecarts, premier):
    """La réponse ne diffère-t-elle que parce qu'une borne ou un nombre de tirages tombe d'un côté ou de l'autre d'une limite, dans les
    tolérances ? Il faut que tous les chiffres de la question s'accordent et que la réponse du premier programme suive bien des siens."""
    if not chemin.endswith("réponse") or any(k != chemin and k.startswith(chemin[:-len("réponse")]) for k in ecarts):
        return False
    question, qui, _ = chemin.split(" > ")
    un = premier[question][qui]
    return un["réponse"] == reponse(question, qui, un)


def confronter(premier, second):
    """Affiche le nombre de valeurs comparées, les réponses au bord d'une limite et chaque écart ; rend vrai si tout s'accorde."""
    a, b, rien = dict(aplatir(premier)), dict(aplatir(second)), ("absent", 0)
    ecarts = [k for k in {**a, **b} if k not in a or k not in b or not accord(k, a[k][0], *b[k])]
    bords = [k for k in ecarts if k in a and k in b and au_bord(k, ecarts, premier)]
    ecarts = [k for k in ecarts if k not in bords]
    larges = sum(accord(k, a[k][0], *b[k]) and not accord(k, a[k][0], *b[k], hasard=False) for k in a if k in b)
    print("%d valeurs comparées, %d écarts" % (len(a.keys() & b.keys()), len(ecarts)))
    print("%d marges ou tirages dépassent la tolérance fixe, mais pas le jeu du hasard entre deux graines" % larges)
    for k in bords + ecarts:
        if k in bords:
            print("  réponse au bord d'une limite : celle du premier programme compte")
        print("  %s : premier %s, second %s" % (k, a.get(k, rien)[0], b.get(k, rien)[0]))
    print("ÉCART" if ecarts else "D'ACCORD")
    return not ecarts


def montrer(s):
    """Affiche les réponses principales."""
    c = s["contrôle, scribe 3"]
    blocs = [("contrôle, scribe 3 : " + ("réussi" if c["réussi"] else "échoué"), c[PRINCIPAL])]
    blocs += [("%s, %s : %s" % (q, k, x["réponse"]), x) for q in (Q1, Q1B, Q2, Q3, Q4, Q5) for k, x in s.get(q, {}).items()]
    for titre, x in blocs:
        print(titre)
        for n in DEUX:
            if n in x:
                print("   %s : %s, marge %s" % (n, x[n].get("propre", x[n].get("fois plus")), x[n]["fourchette"]))
    if Q1 not in s:
        print("Le contrôle a échoué : rien d'autre n'est calculé.")


def main(args):
    tout, chemin = "--tout" in args, os.path.join(ICI, "RESULTAT.json")
    if "--json" in args:
        sortie = args[args.index("--json") + 1]
        s = calculer(tout)
        with open(sortie, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
            f.write("\n")
        return montrer(s)
    if not os.path.exists(chemin):
        print("RESULTAT.json n'est pas là : rien à comparer. Mes réponses :")
        return montrer(calculer(tout))
    with open(chemin, encoding="utf-8") as f:
        premier = json.load(f)
    second = calculer(tout or Q1 in premier)        # si le premier est allé au bout, on y va aussi pour comparer
    montrer(second)
    return int(not confronter(premier, second))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
