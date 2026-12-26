#!/usr/bin/env python3
"""`d`, `y` et `s` ouvrent 42 à 57 % des lignes, mais seulement 7 à 22 % des mots de l'intérieur : c'est la règle 4. D'où vient ce surplus ?

Trois explications, pour une ligne ouverte par x (`d`, `y` ou `s`) :
    ajouté        le scribe a mis x devant un mot ordinaire                  chedy -> dchedy
    changé        il a remplacé par x le premier signe d'un mot ordinaire    chedy -> dedy
    déjà ainsi    c'est un mot ordinaire qui commençait par x                daiin

Ce qui suit x les départage : on regarde s'il ressemble à un mot entier, à la suite d'un mot ouvert par un autre signe, ou à la suite d'un mot
ouvert par x. Les mots ordinaires sont ceux de l'intérieur des lignes, chez le même scribe, sur ses autres feuilles pliées. On cherche le mélange
des trois explications qui rend les vrais débuts de ligne les plus probables. On le ramène ensuite au surplus : les lignes ouvertes par d, y ou s
en plus de celles que donneraient les mots de l'intérieur de la page.

Bibliothèque standard seule, aucun réseau. La mesure ne tire rien au sort. Le texte est lu avec le programme de l'étude 163.

    python3 -B ajoute.py etalonner    des scribes simulés, dont on connaît le geste    -> ETALONNAGE.json   (3 à 5 minutes sur 4 cœurs)
    python3 -B ajoute.py mesurer      la réponse                                       -> RESULTAT.json     (3 secondes)
    ajouter --verifier                recalcule et compare avec le fichier enregistré

« etalonner » ne lit que l'intérieur des lignes et les pourcentages publiés par l'étude 163. Il n'utilise aucun vrai début de ligne.
"""
import difflib, hashlib, json, math, os, random, sys
from collections import Counter, defaultdict
from functools import lru_cache
from multiprocessing import Pool

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
ETUDE = "research/2026-12-22-regles-des-scribes"
sys.path.insert(0, os.path.join(RACINE, ETUDE))
import regles as R  # noqa: E402

TEXTES, SCRIBES, SIGNES = ("ZL", "IT"), ("1", "2", "3"), ("d", "y", "s")
TROIS = ("ajouté", "changé", "déjà ainsi")
ALERTES = ("restes inconnus en trop", "mots déjà connus en trop")
SURS = "espaces sûrs"          # la vérification, sans les mots voisins d'une espace douteuse ; IT n'en signale aucune
LIGNE, DESSIN = "début de ligne", "après un dessin"
POIDS = 200                    # poids de l'enchaînement habituel des signes, compté en mots, face aux suites déjà vues
PEU = 10                       # en dessous de dix mots, la page emprunte à sa feuille la part de d, y et s
TIERS, MOITIE = 100 / 3, 50    # en % du surplus
RETIRER, BLOQUER = 10, 20      # une alerte : au-delà de 10 % du surplus, on retire tout l'excès ; au-delà de 20 %, il n'y a plus de réponse
GRAINE, ESSAIS = 20261224, 40


# ------------------------------------------------------------------ 1. lire

def bon(w):
    """au moins deux signes, tous lisibles"""
    return len(w) > 1 and not set(w) & R.DOUTEUX


@lru_cache(None)
def lignes(texte, h):
    """les lignes ordinaires d'un scribe : pas la première du paragraphe, un vrai début, au moins trois mots"""
    return [L for L in R.lire(texte) if L["main"] == h and not L["debut"] and L["debut_net"] and len(L["mots"]) >= 3]


def interieurs(L, surs=False):
    """rangs des mots ordinaires : ni premier, ni dernier, ni voisin d'un dessin"""
    s = L["seps"]
    return [i for i in range(1, len(L["mots"]) - 1) if bon(L["mots"][i]) and "|" not in (s[i - 1], s[i]) and not (surs and "," in (s[i - 1], s[i]))]


def places(L, lieu):
    """rang du mot qui ouvre la ligne, ou rangs des mots qui suivent un dessin sans fermer la ligne"""
    return [0] if lieu == LIGNE else [i for i in range(1, len(L["mots"]) - 1) if L["seps"][i - 1] == "|"]


def sans_tete(L):
    """les mots de la ligne, en cachant celui qui l'ouvre et ceux qui suivent un dessin"""
    return [None if i in (0, *places(L, DESSIN)) else w for i, w in enumerate(L["mots"])]


# ------------------------------------------------------------------ 2. les trois explications

class Modele:
    """La probabilité d'une suite de signes : les suites déjà vues, complétées par l'enchaînement habituel des signes, deux à deux."""

    def __init__(self, vues):
        self.vues, self.n, self.connues, self.deux, self.un = vues, sum(vues.values()), {}, Counter(), Counter()
        for w, m in vues.items():
            for a, z in zip(("^",) + w, w + ("$",)):
                self.deux[a, z] += m
                self.un[a] += m
        self.signes = len({z for _, z in self.deux}) + 1

    def __call__(self, w):
        if w not in self.connues:
            q = 1.0
            for a, z in zip(("^",) + w, w + ("$",)):
                q *= (self.deux[a, z] + 0.1) / (self.un[a] + 0.1 * self.signes)
            self.connues[w] = (self.vues[w] + POIDS * q) / (self.n + POIDS)
        return self.connues[w]


class Terrain:
    """Un scribe dans une transcription : ses mots ordinaires, par page et par feuille pliée."""

    def __init__(self, texte, h, surs=False):
        self.surs, self.lignes, self.page, self.feuille = surs, lignes(texte, h), defaultdict(list), defaultdict(list)
        for L in self.lignes:
            m = [L["mots"][i] for i in interieurs(L, surs)]
            self.page[L["page"]] += m
            self.feuille[L["feuille"]] += m
        self.ecrits = {w for L in R.lire(texte) if L["main"] == h for i, w in enumerate(L["mots"]) if i and bon(w) and L["seps"][i - 1] != "|"
                       and not (surs and "," in L["seps"][i - 1:i + 1])}       # partout, sauf en tête de ligne et après un dessin
        self.part, self.modeles, self.habitudes, self.communs = {}, {}, {}, {}
        for L in self.lignes:
            if L["page"] not in self.part:
                m = self.page[L["page"]] if len(self.page[L["page"]]) >= PEU else self.feuille[L["feuille"]]
                self.part[L["page"]] = {x: k / len(m) for x, k in Counter(w[0] for w in m).items()}

    def modele(self, f):
        """pour chaque signe x : ajouté, changé, déjà ainsi, appris sur les autres feuilles"""
        if f not in self.modeles:
            appris = Counter(w for g, m in self.feuille.items() if g != f for w in m)
            entier, self.modeles[f] = Modele(appris), {}
            for x in SIGNES:
                meme, autre = Counter(), Counter()
                for w, k in appris.items():
                    (meme if w[0] == x else autre)[w[1:]] += k
                self.modeles[f][x] = entier, Modele(autre), Modele(meme)
        return self.modeles[f]

    def connu(self, f, x, reste):
        """ce reste est-il dans l'une des trois listes ?"""
        return any(M.vues[reste] for M in self.modele(f)[x])

    @staticmethod
    def imiter(m, x):
        """les restes qu'auraient ces mots de l'intérieur si x leur était ajouté, prenait la place de leur premier signe, ou les ouvrait déjà"""
        autres = [w for w in m if w[0] not in SIGNES]
        return autres, [w[1:] for w in autres], [w[1:] for w in m if w[0] == x]

    def habitude(self, f, x):
        """pour chaque explication, la part de restes connus parmi les mots de l'intérieur de cette feuille ; si elle n'a aucun mot de cette sorte,
        parmi ceux de toutes les feuilles du scribe"""
        if x not in self.habitudes:
            c = {g: [(sum(self.connu(g, x, r) for r in v), len(v)) for v in self.imiter(m, x)] for g, m in self.feuille.items()}
            toutes = [[sum(k) for k in zip(*v)] for v in zip(*c.values())]
            self.habitudes[x] = {g: [(k if k[1] else t) for k, t in zip(v, toutes)] for g, v in c.items()}
        return [k / max(1, n) for k, n in self.habitudes[x][f]]

    def commun(self, x, signe):
        """Quand le reste commence par ce signe : la part des mots de l'intérieur qui donneraient un mot déjà connu si x leur était ajouté,
        puis s'il prenait la place de leur premier signe. Un mot est connu si le scribe l'écrit aussi ailleurs dans ses paragraphes, n'importe où
        sauf en tête de ligne et après un dessin."""
        if x not in self.communs:
            c = defaultdict(lambda: [[0, 0], [0, 0]])
            for m in self.feuille.values():
                for k, v in enumerate((m, [w[1:] for w in m if w[0] != x])):          # les mêmes mots que dans les deux premières listes
                    for r in v:
                        c[r[0]][k][0] += (x,) + r in self.ecrits
                        c[r[0]][k][1] += 1
            self.communs[x] = {y: [n / max(1, sur) for n, sur in d] for y, d in c.items()}
        return self.communs[x].get(signe, (0.0, 0.0))

    def premiers(self, lieu):
        """les mots de tête : [(page, feuille, mot, vrai si une espace douteuse le suit)]"""
        return [(L["page"], L["feuille"], L["mots"][i], L["seps"][i] == ",") for L in self.lignes for i in places(L, lieu) if bon(L["mots"][i])]


def meler(cas, depart):
    """Les parts « ajouté » et « changé » du mélange qui rend ces mots les plus probables. cas : [(p si ajouté, p si changé, p si déjà ainsi, nombre)]"""
    n = sum(p[3] for p in cas)
    if not n:
        return 0.0, 0.0
    a, b = depart
    c = 1 - a - b
    for _ in range(2000):
        A = B = 0.0
        for p, q, r, m in cas:
            t = m / (a * p + b * q + c * r)
            A += p * t
            B += q * t
        A, B = a * A / n, b * B / n
        ecart = abs(A - a) + abs(B - b)
        a, b, c = A, B, max(0.0, 1 - A - B)
        if ecart < 1e-7:
            break
    return a, b


def compter(T, premiers):
    """Pour chaque signe : [ajoutés, changés, surplus, ouvertures, restes connus, attendus, mots lus ajoutés ou changés et déjà connus, attendus],
    en nombre de lignes, avec toutes les feuilles, puis sans chacune d'elles."""
    attendus, vus = defaultdict(lambda: dict.fromkeys(SIGNES, 0.0)), defaultdict(Counter)
    for page, f, w, douteux in premiers:
        if T.surs and douteux:
            continue
        for x in SIGNES:
            attendus[f][x] += T.part[page].get(x, 0.0)
        if w[0] in SIGNES:
            vus[f][w] += 1
    r = {}
    for x in SIGNES:
        cas = {f: [(*(M(w[1:]) for M in T.modele(f)[x]), m, w in T.ecrits, *T.commun(x, w[1])) for w, m in vus[f].items() if w[0] == x]
               for f in attendus}
        connus = {f: sum(m for w, m in vus[f].items() if w[0] == x and T.connu(f, x, w[1:])) for f in attendus}

        def sans(ote, depart):
            gardes = [f for f in attendus if f != ote]
            n = sum(c[3] for f in gardes for c in cas[f])
            a, b = meler([c[:4] for f in gardes for c in cas[f]], depart)
            restes = deja = hasard = 0.0
            for f in gardes:
                trois = T.habitude(f, x)
                for p, q, r, m, existe, u, v in cas[f]:
                    p, q, r = a * p, b * q, (1 - a - b) * r
                    restes += m * (a * trois[0] + b * trois[1] + (1 - a - b) * trois[2])
                    deja += m * (p + q) * existe / (p + q + r)
                    hasard += m * (p * u + q * v) / (p + q + r)
            return ([a * n, b * n, n - sum(attendus[f][x] for f in gardes), n, sum(connus[f] for f in gardes), restes, deja, hasard],
                    (0.97 * a + 0.01, 0.97 * b + 0.01))

        tout, proche = sans(None, (1 / 3, 1 / 3))
        r[x] = tout, {f: sans(f, proche)[0] for f in sorted(attendus)}
    return r


def quantile(n):
    """la valeur que la loi de Student à n degrés de liberté dépasse 2,5 fois sur 100 (développement de Cornish-Fisher)"""
    z = 1.959964
    return z + (z**3 + z) / (4 * n) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * n**2) + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * n**3)


def dispersion(v):
    """la variance d'un compte refait en ôtant une feuille à la fois"""
    m = sum(v) / len(v)
    return (len(v) - 1) / len(v) * sum((x - m) ** 2 for x in v)


def parts(comptes, signes=SIGNES):
    """En % du surplus, [valeur, bas, haut] : la part de chaque explication, puis les deux alertes. comptes : un résultat de « compter » par scribe."""
    def calcul(scribe=None, f=None):
        a, b, s, _, restes, prevus, deja, hasard = map(sum, zip(*(c[x][1][f] if i == scribe else c[x][0] for i, c in enumerate(comptes) for x in signes)))
        s = s or 1e-9                          # surplus exactement nul : pas de division par zéro ; la marge devient infinie plus bas
        trop = (a + b) * (deja - hasard) / (a + b - hasard) if a + b - hasard > 1e-9 else 0.0     # combien de ces mots le hasard n'explique pas
        return [100 * v / s for v in (a, b, s - a - b, prevus - restes, trop)]

    sans = [[calcul(i, f) for f in c[signes[0]][1]] for i, c in enumerate(comptes)]
    q = quantile(sum(len(v) - 1 for v in sans))
    marge = [q * math.sqrt(sum(dispersion([y[j] for y in v]) for v in sans)) for j in range(5)]
    if sum(c[x][0][2] for c in comptes for x in signes) <= 0:
        marge = [math.inf] * 5                 # pas de surplus, pas de réponse
    return {nom: [x, x - m, x + m] for nom, x, m in zip((*TROIS, *ALERTES), calcul(), marge)}


def elargir(p):
    """Un excès de plus de 10 % du surplus change les fourchettes. Les restes inconnus peuvent revenir à chaque explication : des deux côtés.
    Les mots déjà connus l'étaient sans doute déjà : ils abaissent « ajouté » et « changé », et relèvent « déjà ainsi »."""
    inconnus, connus = (p[a][0] if p[a][0] > RETIRER else 0.0 for a in ALERTES)
    return {nom: (p[nom][1] - inconnus - connus * (nom != TROIS[2]), p[nom][2] + inconnus + connus * (nom == TROIS[2])) for nom in TROIS}


def repondre(lues):
    """lues : les parts lues dans ZL et dans IT. Il faut l'accord des deux transcriptions. Au-delà de 20 % du surplus, un excès bloque la réponse :
    les trois pour les restes inconnus, celles que contredisent les mots déjà connus pour l'autre alerte."""
    r, deux = {}, [elargir(p) for p in lues]
    inconnus, connus = (max(p[a][0] for p in lues) > BLOQUER for a in ALERTES)
    for nom in TROIS:
        bas, haut = min(p[nom][0] for p in deux), max(p[nom][1] for p in deux)
        r[nom] = "surtout" if bas > MOITIE else "oui" if bas > TIERS else "non" if haut < TIERS else "indécis"
        if inconnus or connus and (r[nom] == "non") == (nom == TROIS[2]):
            r[nom] = "indécis"
    return r


def retenir(lues, sures):
    """sures : les parts lues dans ZL sans les mots voisins d'une espace douteuse. Si elles disent le contraire, la réponse est retirée."""
    dit = {"surtout": 1, "oui": 1, "non": -1, "indécis": 0}
    avis, contre = repondre(lues), repondre(sures)
    return {nom: "indécis" if dit[a] * dit[contre[nom]] < 0 else a for nom, a in avis.items()}


# ------------------------------------------------------------------ 3. des scribes simulés

@lru_cache(None)
def publie():
    with open(os.path.join(RACINE, ETUDE, "DETAIL.json"), encoding="utf-8") as f:
        return json.load(f)


def en_plus(t, h, lieu):
    """la part des mots en d, en y et en s, à cet endroit, moins leur part à l'intérieur des lignes, d'après l'étude 163"""
    bords, dessins = publie()["bords"][t + " " + h]["debut_ligne"], publie()["autour_des_dessins"][t + " " + h]
    plus = {x: bords[x][0] - bords[x][1] for x in SIGNES}
    if lieu == DESSIN:                         # elle n'y donne que le total des trois signes
        (a, b), (c, d) = dessins["dys apres_un_dessin"], dessins["dys interieur"]
        plus = {x: v * (a / b - c / d) / sum(plus.values()) for x, v in plus.items()}
    return plus


class Livre:
    """Un scribe : ses mots ordinaires tels que ZL et IT les lisent, et les places où il ouvre une ligne ou reprend après un dessin."""

    def __init__(self, h, lieu):
        self.T = {"ZL": Terrain("ZL", h), "IT": Terrain("IT", h), SURS: Terrain("ZL", h, True)}
        IT = {(L["page"], L["num"]): L for L in lignes("IT", h)}
        self.page, self.feuille, self.places = defaultdict(list), defaultdict(list), []
        for a in lignes("ZL", h):
            b = IT.get((a["page"], a["num"]))
            sb = [b["seps"][i] == "," for i in places(b, lieu)] if b else []
            for k, i in enumerate(places(a, lieu)):
                self.places.append((a["page"], a["feuille"], (a["seps"][i] == ",", sb[k] if k < len(sb) else False), b is not None))
            if b:
                ia, ib = set(interieurs(a)), set(interieurs(b))
                for quoi, i, j, k, m in difflib.SequenceMatcher(None, sans_tete(a), sans_tete(b), autojunk=False).get_opcodes():
                    if quoi == "equal" or (quoi == "replace" and j - i == m - k):
                        v = [(a["mots"][u], b["mots"][w]) for u, w in zip(range(i, j), range(k, m)) if u in ia and w in ib]
                        self.page[a["page"]] += v
                        self.feuille[a["feuille"]] += v
        self.tous = [v for m in self.page.values() for v in m]
        self.freq, self.accords, self.suite = Counter(v[0] for v in self.tous), defaultdict(Counter), defaultdict(Counter)
        for w, m in self.freq.items():
            if w[0] in SIGNES:
                self.accords[w[1]][w[0]] += m
            s = ("^", "^") + w + ("$",)
            for i in range(2, len(s)):
                self.suite[s[i - 2], s[i - 1]][s[i]] += m
        self.ailleurs = [w for L in R.lire("ZL") if L["main"] == h for w in (L["mots"][1:] if L["debut"] else L["mots"][-1:] if L["debut_net"] else ())
                         if bon(w)]
        plus, T = en_plus("ZL", h, lieu), self.T["ZL"]
        parts = {c: sum(T.part[p[0]].get(c, 0.0) for p in self.places) / len(self.places) for c in (*SIGNES, *AVEUGLES)}
        libre = 1 - sum(parts[x] for x in SIGNES)
        self.chance = {x: v / libre for x, v in plus.items()}
        # pour le geste CACHE : le signe que chaque mot en a, k ou t reçoit, et ce qui reste alors du surplus pour les autres mots
        self.recu = {c: {x: self.accords[c][x] / sum(self.accords[c].values()) for x in SIGNES} for c in AVEUGLES}
        pris = {x: sum(parts[c] * self.recu[c][x] for c in AVEUGLES) for x in SIGNES}
        self.reste = {x: max(0.0, v - pris[x]) / (libre - sum(parts[c] for c in AVEUGLES)) for x, v in plus.items()}

    def tirer(self, alea, ici, f, test, poids=None):
        """un mot ordinaire de la page, sinon de la feuille, sinon du scribe"""
        for d in (ici, self.feuille[f], self.tous):
            c = [v for v in d if test(v[0])]
            if c:
                return alea.choices(c, [poids(v[0]) for v in c])[0] if poids else alea.choice(c)

    def composer(self, alea, x=None):
        """un mot nouveau, signe après signe, d'après les deux signes d'avant"""
        while True:
            w = ["^", "^"] + ([x] if x else [])
            while w[-1] != "$" and len(w) < 14:
                c = self.suite[w[-2], w[-1]]
                w.append(alea.choices(list(c), list(c.values()))[0])
            if w[-1] == "$" and len(w) > 4 and (x or w[2] not in SIGNES):
                return (tuple(w[2:-1]),) * 2

    def regle(self, geste, premier):
        """le geste, et la chance que la ligne s'ouvre par chaque signe, quand le mot qui venait commence par ce premier signe"""
        if geste != CACHE:
            return geste, self.chance
        return ("ajouté", self.recu[premier]) if premier in AVEUGLES else ("déjà ainsi", self.reste)

    def ouvrir(self, geste, x, v, ici, f, alea):
        """Le mot de tête d'une ligne qui doit s'ouvrir par x. v : le mot ordinaire que le scribe allait écrire, lu par ZL et par IT."""
        if geste in YK_OY:                     # y ne fait pas comme d et s
            geste = YK_OY[geste][x != "y"]
        elif " feuille sur " in geste:         # « A 1 feuille sur 4, sinon B »
            un, deux = geste.split(", sinon ")
            geste = un.rsplit(" ", 4)[0] if f in self.choisies else deux
        elif ", sinon " in geste:              # « A 1 fois sur 4, sinon B »
            un, deux = geste.split(", sinon ")
            un, fois, sur = un.replace(" fois sur ", " ").rsplit(" ", 2)
            geste = un if alea.random() < int(fois) / int(sur) else deux
        elif " puis " in geste:                # « A puis B, d'une feuille à l'autre »
            geste = geste.split(",")[0].split(" puis ")[sorted(self.feuille).index(f) % 2]
        quoi, _, comment = geste.partition(", ")

        def rare(w):
            return 1 / self.freq[w]

        if quoi == "mot coupé":                # la fin d'un mot commencé sur la ligne du dessus
            w = alea.choice([w for d in (self.feuille[f], self.tous) for w in d if x in w[0][1:-1]])
            return tuple(u[u.index(x, 1):] if x in u[1:] else u for u in w)
        if comment == "suivi de ch, sh ou a":
            c = [w for w in self.feuille[f] if w[0][0] == x and w[0][1] in ("ch", "sh", "a")]
            return alea.choice(c) if c else self.tirer(alea, ici, f, lambda w: w[0] == x)
        if comment.startswith("suivi de ch ou sh"):     # peu de mots, et toujours les mêmes : ceux de sa feuille, de l'intérieur ou de tout son texte
            c = [[w for w in d if w[0][0] == x and w[0][1] in ("ch", "sh")] for d in (self.feuille[f], self.tous, [(w, w) for w in self.ailleurs])]
            return alea.choice(c[1] + c[2] if "tout son texte" in comment else c["de sa feuille" not in comment or not c[0]])
        if comment == "au reste courant":      # un mot de la feuille qui a l'air d'un signe ajouté devant un mot fréquent
            c = [w for w in self.feuille[f] if w[0][0] == x] or [w for w in self.tous if w[0][0] == x]
            return alea.choices(c, [self.freq[w[0][1:]] + 1e-9 for w in c])[0]
        if comment == "mots d'ailleurs":       # ses mots hors de l'intérieur des lignes : premières lignes des paragraphes et derniers mots
            return (alea.choice([w for w in self.ailleurs if w[0] == x]),) * 2
        if quoi == "déjà ainsi":
            poids = {"mots longs": lambda w: len(w) ** 3, "mots rares": rare}.get(comment)
            return self.composer(alea, x) if comment == "mots composés" else self.tirer(alea, ici, f, lambda w: w[0] == x, poids)
        if comment == "qo":
            v = self.tirer(alea, ici, f, lambda w: w[:2] == ("q", "o") and len(w) > 2)
            return tuple((x,) + w[2 if w[:2] == ("q", "o") else 1:] for w in v)
        if comment in ("deux signes", "petit mot collé"):
            u = self.tirer(alea, ici, f, lambda w: w[0] == x and (len(w) < 4 or comment == "deux signes"))
            return tuple((a[:2] if comment == "deux signes" else a) + b for a, b in zip(u, v))
        devant = {"o seul": ("o",), "q seul": ("q",), "l seul": ("l",), "ch ou sh": ("ch", "sh"), "l, k ou t": ("l", "k", "t"),
                  "devant a, ch ou sh": ("a", "ch", "sh"), "devant ch ou sh": ("ch", "sh"), "devant q": ("q",), "devant o": ("o",),
                  "devant a": ("a",), "devant k ou t": ("k", "t")}.get(comment)
        if devant:
            v = self.tirer(alea, ici, f, lambda w: w[0] in devant)
        elif comment == "si cela donne un mot connu":
            v = self.tirer(alea, ici, f, lambda w: w[0] not in SIGNES and (x,) + w[quoi == "changé":] in self.freq)
        elif comment == "devant ch ou sh, comme lchedy":
            v = self.tirer(alea, ici, f, lambda w: w[0] not in SIGNES and w[1] in ("ch", "sh"))
        elif comment == "si le reste est un mot connu":
            v = self.tirer(alea, ici, f, lambda w: w[0] not in SIGNES and w[1:] in self.freq)
        elif comment == "mots composés":
            v = self.composer(alea)
        elif comment in ("mots courts", "mots rares"):
            v = self.tirer(alea, ici, f, lambda w: w[0] not in SIGNES, rare if comment == "mots rares" else lambda w: 1 / len(w) ** 2)
        elif comment == "signe accordé" and self.accords[v[0][0]]:
            c = self.accords[v[0][0]]
            x = alea.choices(list(c), list(c.values()))[0]
        return tuple((x,) + w[quoi == "changé":] for w in v)

    def ecrire(self, geste, alea):
        """les mots de tête d'un livre simulé, lus par ZL et par IT"""
        livre = {t: [] for t in TEXTES}
        if " feuille sur " in geste:           # celles où il suit son premier geste, tirées au sort pour chaque livre
            k, n = (int(m.split()[-1]) for m in geste.split(", sinon ")[0].split(" feuille sur "))
            self.choisies = set(alea.sample(sorted(self.feuille), round(len(self.feuille) * k / n)))
        for p, f, douteux, dans_it in self.places:
            ici = self.page[p] if len(self.page[p]) >= PEU else self.feuille[f]
            v, u = alea.choice(ici), alea.random()
            if v[0][0] not in SIGNES:
                g, chance = self.regle(geste, v[0][0])
                for x in SIGNES:
                    if u < chance[x]:
                        v = self.ouvrir(g, x, v, ici, f, alea)
                        break
                    u -= chance[x]
            for t, w, d in zip(TEXTES, v, douteux):
                if len(w) > 1 and (t == "ZL" or dans_it):
                    livre[t].append((p, f, w, d))
        return livre


PURS = ("ajouté", "ajouté, mots courts", "ajouté, mots rares", "ajouté, mots composés", "ajouté, devant a, ch ou sh", "ajouté, signe accordé",
        "changé", "changé, o seul", "changé, ch ou sh",
        "déjà ainsi", "déjà ainsi, mots longs", "déjà ainsi, mots rares", "déjà ainsi, mots composés", "déjà ainsi, suivi de ch, sh ou a",
        "déjà ainsi, au reste courant", "mot coupé")
MOITIES = ("ajouté 1 fois sur 2, sinon déjà ainsi", "ajouté 1 fois sur 2, sinon changé", "changé 1 fois sur 2, sinon déjà ainsi")
AVEUGLES = ("a", "k", "t")     # devant ces signes, l'épreuve ne voit presque pas un signe ajouté
CACHE = "ajouté devant tous les mots en a, k ou t, et eux seuls ; sinon déjà ainsi"
YK_OY = {"y ajouté devant k ou t ; d et s ajoutés": ("ajouté, devant k ou t", "ajouté"),
         "y mis à la place de o ; d et s déjà ainsi": ("changé, o seul", "déjà ainsi")}
LCH = "changé, devant ch ou sh, comme lchedy"      # dchedy : comme si d était ajouté à chedy
MELES = MOITIES + ("ajouté 1 fois sur 4, sinon déjà ainsi", "ajouté 3 fois sur 4, sinon déjà ainsi", "ajouté puis déjà ainsi, d'une feuille à l'autre")
RETORS = ("ajouté, devant ch ou sh", "ajouté, devant q", "ajouté, devant o", "ajouté, devant a", "ajouté, devant k ou t",
          "ajouté, si cela donne un mot connu", "ajouté, deux signes", "ajouté, petit mot collé",
          "changé, q seul", "changé, qo", "changé, l seul", "changé, l, k ou t", "changé, si le reste est un mot connu",
          "changé, si cela donne un mot connu", "ajouté 1 fois sur 4, sinon changé, l, k ou t",
          "déjà ainsi, suivi de ch ou sh", "déjà ainsi, suivi de ch ou sh, de sa feuille", "déjà ainsi, suivi de ch ou sh, de tout son texte",
          "ajouté 1 fois sur 4, sinon déjà ainsi, suivi de ch ou sh, de sa feuille",
          "ajouté 1 feuille sur 4, sinon déjà ainsi, suivi de ch ou sh, de sa feuille", "ajouté, deux signes 1 feuille sur 2, sinon déjà ainsi",
          "ajouté 3 fois sur 10, sinon déjà ainsi, suivi de ch, sh ou a", "ajouté 3 fois sur 10, sinon déjà ainsi, mots rares",
          "déjà ainsi, mots d'ailleurs", CACHE, *YK_OY, LCH)
GESTES = PURS + MELES + RETORS


def simuler(cas):
    """Des livres écrits par un scribe dont on connaît le geste, puis comptés comme le vrai : [{"ZL", "IT" ou SURS: compte}]"""
    h, lieu, geste, combien = cas
    B, alea, r = Livre(h, lieu), random.Random("%d %s" % (GRAINE, cas[:3])), []
    for _ in range(combien):
        livre = B.ecrire(geste, alea)
        r.append({t: compter(T, livre["ZL" if t == SURS else t]) for t, T in B.T.items()})
    return r


def milieu(v):
    """[au milieu, 5 fois sur 100 en dessous, 5 fois sur 100 au-dessus]"""
    v = sorted(v)
    return [round(v[int(q * len(v))]) for q in (0.5, 0.05, 0.95)]


def frequences(avis):
    c = Counter(" · ".join(a[nom] for nom in TROIS) for a in avis)
    return {k: round(100 * n / len(avis), 1) for k, n in c.most_common()}


def resumer(livres):
    """livres : [{"ZL", "IT" ou SURS: parts}]"""
    avis = [(repondre([d["ZL"], d["IT"]]), retenir([d["ZL"], d["IT"]], [d[SURS]])) for d in livres]
    return {"parts lues, ZL puis IT": {nom: [milieu([d[t][nom][0] for d in livres]) for t in TEXTES] for nom in TROIS},
            "demi-fourchettes, ZL puis IT": {nom: [round(sum(d[t][nom][2] - d[t][nom][1] for d in livres) / 2 / len(livres), 1) for t in TEXTES]
                                             for nom in TROIS},
            "alertes, ZL puis IT": {nom: [milieu([d[t][nom][0] for d in livres]) for t in TEXTES] for nom in ALERTES},
            "réponses, sur 100 livres": frequences([b for _, b in avis]),
            "réponses retirées par la vérification, sur 100 livres": round(100 * sum(a != b for a, b in avis) / len(avis), 1)}


def etalonner():
    cas = [(h, lieu, g, ESSAIS) for g in GESTES for h, lieu in (*((h, LIGNE) for h in SCRIBES), ("1", DESSIN))]
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        livres = {c[:3]: r for c, r in zip(cas, bassin.map(simuler, cas, chunksize=1))}

    def scribe(h, lieu, g):
        return resumer([{t: parts([c]) for t, c in d.items()} for d in livres[h, lieu, g]])

    def signe(x, g):
        return resumer([{t: parts([d[t] for d in trois], (x,)) for t in trois[0]} for trois in zip(*(livres[h, LIGNE, g] for h in SCRIBES))])

    return {"fichiers lus": empreintes(), "livres par cas": ESSAIS,
            "colonnes": {"parts lues, alertes": "[au milieu, 5 fois sur 100 en dessous, 5 fois sur 100 au-dessus], en % du surplus",
                         "réponses": " · ".join(TROIS)},
            "effectifs": {"scribe " + h: {t: effectifs(t, h) for t in TEXTES} for h in SCRIBES},
            "1. par scribe": {"scribe " + h: {g: scribe(h, LIGNE, g) for g in GESTES} for h in SCRIBES},
            "2. par signe, scribes réunis": {x: {g: signe(x, g) for g in GESTES} for x in SIGNES},
            "3. après un dessin, scribe 1": {g: scribe("1", DESSIN, g) for g in GESTES}}


# ------------------------------------------------------------------ 4. la réponse

def empreintes():
    r = {}
    for f in (*R.FICHIERS.values(), ETUDE + "/regles.py", ETUDE + "/DETAIL.json"):
        with open(os.path.join(RACINE, f), "rb") as d:
            r[f] = hashlib.sha256(d.read()).hexdigest()
    return r


def effectifs(t, h):
    """ce qu'on sait sans lire un seul début de ligne ; les surplus viennent des pourcentages de l'étude 163"""
    T = Terrain(t, h)
    dedans, reprises = [w for m in T.page.values() for w in m], sum(len(places(L, DESSIN)) for L in T.lignes)
    plus = en_plus(t, h, LIGNE)
    return {"lignes": len(T.lignes), "feuilles": len(T.feuille), "mots de l'intérieur": len(dedans),
            "dont en d, y, s": {x: sum(w[0] == x for w in dedans) for x in SIGNES},
            "surplus attendu, en lignes": round(len(T.lignes) * sum(plus.values())),
            "dont": {x: round(len(T.lignes) * v) for x, v in plus.items()},
            "mots en a, k ou t, en % de ce surplus": round(100 * sum(w[0] in AVEUGLES for w in dedans) / len(dedans) / sum(plus.values())),
            "mots comme lchedy, en % de ce surplus":
                round(100 * sum(w[0] not in SIGNES and w[1] in ("ch", "sh") for w in dedans) / len(dedans) / sum(plus.values())),
            "mots après un dessin": reprises, "surplus attendu parmi eux": round(reprises * sum(en_plus(t, h, DESSIN).values()))}


def presenter(comptes, signes, p):
    """la mesure d'une transcription, arrondie"""
    a, b, surplus, n, *v = map(sum, zip(*(c[x][0] for c in comptes for x in signes)))
    return {"ouvertures": n, "surplus": round(surplus, 1), **{nom: [round(z, 1) for z in q] for nom, q in p.items()},
            "restes connus, vus puis attendus": [round(100 * x / n, 1) for x in v[:2]],
            "mots déjà connus, vus puis attendus": [round(100 * x / (a + b), 1) if a + b > 0.05 else 0.0 for x in v[2:]]}


def conclure(m, mains, lieu, signes=SIGNES):
    """la mesure, la vérification, puis la réponse retenue. m : ce que « un_scribe » a compté"""
    comptes = {t: [m[h, t][lieu] for h in mains] for t in (*TEXTES, SURS)}
    lues = {t: parts(c, signes) for t, c in comptes.items()}
    clair, deux = {t: presenter(c, signes, lues[t]) for t, c in comptes.items()}, [lues[t] for t in TEXTES]
    return {**{t: clair[t] for t in TEXTES}, "réponses lues": repondre(deux), SURS + ", dans ZL": clair[SURS], "réponses sans eux": repondre([lues[SURS]]),
            "réponses retenues": retenir(deux, [lues[SURS]])}


SORTES = {"a": ("a",), "ch ou sh": ("ch", "sh"), "cth, ckh, cph ou cfh": ("cth", "ckh", "cph", "cfh"), "k ou t": ("k", "t"), "p ou f": ("p", "f"),
          "o": ("o",), "q": ("q",), "l ou r": ("l", "r"), "e": ("e",), "a, k ou t ensemble": AVEUGLES, "d, y ou s": SIGNES}


def melange(T, compte, f, w, ote=None):
    """les chances que ce mot de tête soit ajouté, changé ou déjà ainsi, d'après les parts lues"""
    a, b, _, n = (compte[w[0]][1][ote] if ote else compte[w[0]][0])[:4]
    v = [s * M(w[1:]) for s, M in zip((a / n, b / n, 1 - (a + b) / n), T.modele(f)[w[0]])]
    return [x / sum(v) for x in v]


def avec_marge(calcul, feuilles):
    """calcul(feuille ôtée ou None) -> nombre ; renvoie [valeur, demi-fourchette]"""
    v = [calcul(f) for f in feuilles]
    return [round(calcul(None), 1), round(quantile(len(v) - 1) * math.sqrt(dispersion(v)), 1)]


def manquants(T, premiers, compte):
    """Par sorte de mot, d'après son premier signe : combien manquent en tête de ligne, et combien se retrouvent derrière un signe ajouté."""
    feuilles, r = sorted({p[1] for p in premiers}), {}

    def surplus(ote):
        return sum((compte[x][1][ote] if ote else compte[x][0])[2] for x in SIGNES)

    for sorte, signes in SORTES.items():
        def absents(ote):
            return 100 * sum(sum(T.part[p].get(c, 0.0) for c in signes) - (w[0] in signes) for p, f, w, _ in premiers if f != ote) / surplus(ote)

        def derriere(ote):
            return 100 * sum(melange(T, compte, f, w, ote)[0] for _, f, w, _ in premiers if f != ote and w[0] in SIGNES and w[1] in signes) / surplus(ote)

        r[sorte] = {"attendus": round(sum(T.part[p].get(c, 0.0) for p, _, _, _ in premiers for c in signes), 1),
                    "vus": sum(w[0] in signes for _, _, w, _ in premiers), "manquants": avec_marge(absents, feuilles),
                    "derrière un signe ajouté": avec_marge(derriere, feuilles), "écart": avec_marge(lambda ote: absents(ote) - derriere(ote), feuilles)}
    return r


def exemples(T, premiers, compte, combien=25):
    """les mots de tête en d, y ou s les plus fréquents, et l'explication qui leur va"""
    c, dedans = defaultdict(list), Counter(w for m in T.page.values() for w in m)
    for _, f, w, _ in premiers:
        if w[0] in SIGNES:
            c[w].append(melange(T, compte, f, w))
    return [["".join(w), len(v), dedans[w], dedans[w[1:]], *(round(100 * sum(z) / len(v)) for z in zip(*v))]
            for w, v in sorted(c.items(), key=lambda t: (-len(t[1]), t[0]))[:combien]]


def seuls(T):
    """les mots d'un seul signe lisible : en tête de ligne, puis à l'intérieur"""
    tete = Counter(L["mots"][0][0] for L in T.lignes if len(L["mots"][0]) == 1 and not set(L["mots"][0]) & R.DOUTEUX)
    dedans = Counter(w[0] for L in T.lignes for w in L["mots"][1:-1] if len(w) == 1 and not set(w) & R.DOUTEUX)
    return {x: [tete[x], dedans[x]] for x in sorted(set(tete) | set(dedans), key=lambda x: (-tete[x], x))}


def un_scribe(cas):
    """tous les comptes d'un scribe, dans ZL, dans IT ou dans ZL sans les espaces douteuses"""
    h, t = cas
    T, r = Terrain("ZL" if t == SURS else t, h, t == SURS), {}
    for lieu in (LIGNE, DESSIN):
        r[lieu] = compter(T, T.premiers(lieu))
    if t != SURS:
        p, c = T.premiers(LIGNE), r[LIGNE]
        lues = {x: parts([c], (x,)) for x in SIGNES}
        r["autres"] = {"par signe": {x: {nom: [round(z, 1) for z in lues[x][nom]] for nom in TROIS} for x in SIGNES},
                       "mots manquants et retrouvés": manquants(T, p, c), "mots de tête": exemples(T, p, c),
                       "mots d'un seul signe : [en tête, à l'intérieur]": seuls(T)}
    return r


def mesurer():
    cas = [(h, t) for t in (*TEXTES, SURS) for h in SCRIBES]
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        m = dict(zip(cas, bassin.map(un_scribe, cas, chunksize=1)))
    return {"fichiers lus": empreintes(),
            "colonnes": {"parts et alertes": "[valeur, bas, haut], en % du surplus", "restes connus": "en % des ouvertures",
                         "mots déjà connus": "en % des mots lus ajoutés ou changés",
                         "mots manquants et retrouvés": "attendus et vus : nombre de mots ; le reste : [valeur, demi-fourchette], en % du surplus",
                         "mots de tête": "[mot, en tête, à l'intérieur, sans son premier signe à l'intérieur, % ajouté, % changé, % déjà ainsi]"},
            "1. par scribe": {"scribe " + h: conclure(m, h, LIGNE) for h in SCRIBES},
            "2. par signe, scribes réunis": {x: conclure(m, SCRIBES, LIGNE, (x,)) for x in SIGNES},
            "3. après un dessin, scribe 1": conclure(m, "1", DESSIN),
            "sans réponse": {"après un dessin, scribe 2": {t: conclure(m, "2", DESSIN)[t] for t in TEXTES},
                             **{"scribe " + h: {t: m[h, t]["autres"] for t in TEXTES} for h in SCRIBES}}}


def texte(r, marge="", pris=0):
    """du JSON court et lisible : ce qui tient sur une ligne y reste"""
    ligne = json.dumps(r, ensure_ascii=False)
    if not isinstance(r, (dict, list)) or len(marge) + pris + len(ligne) < 150:
        return ligne
    if isinstance(r, list):
        corps, (ouvre, ferme) = [texte(v, marge + " ") for v in r], "[]"
    else:
        cles = {k: json.dumps(k, ensure_ascii=False) + ": " for k in r}
        corps, (ouvre, ferme) = [cles[k] + texte(v, marge + " ", len(cles[k])) for k, v in r.items()], "{}"
    return ouvre + "\n" + ",\n".join(marge + " " + x for x in corps) + "\n" + marge + ferme


if __name__ == "__main__":
    faire = {"etalonner": (etalonner, "ETALONNAGE.json"), "mesurer": (mesurer, "RESULTAT.json")}
    if len(sys.argv) < 2 or sys.argv[1] not in faire or sys.argv[2:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    calcul, fichier = faire[sys.argv[1]]
    chemin, r = os.path.join(os.environ.get("SORTIE") or ICI, fichier), texte(calcul()) + "\n"
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = f.read() == r
        print(fichier, "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(r)
    print(fichier, "écrit")
