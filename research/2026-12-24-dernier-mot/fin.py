#!/usr/bin/env python3
"""`m` ou `g` ferme 14 à 30 % des lignes, mais moins de 2 % des mots de l'intérieur : c'est la règle 5. La place change-t-elle la fin du mot, ou le mot ?

Question 1 : le mot est-il à sa place ? Dans ce manuscrit, le premier signe d'un mot suit la fin du mot d'avant (règle 2) et les habitudes de la page.
Si le scribe n'a touché qu'à la fin de son mot, le début doit encore suivre les deux, comme à l'intérieur des lignes. S'il a pris un mot tout prêt,
sans regarder, non.

Question 2 : si la fin a changé, qu'est-ce que `am` a remplacé ? On regarde ce qui le précède.
    r, l ou n     le début d'un mot en ar, al, ain...      okar -> okam       `m` remplace `r`, `l` ou `n`
    y             un mot en y, sans son y                  chedy -> chedam    `am` remplace `y`
    mot entier    un mot entier                            chol -> cholam     `am`, ou `dam`, a été ajouté
    autre         un mot sans sa fin, ou coupé en route    qokeedy -> qokam   `am` remplace autre chose

Les mots ordinaires sont ceux de l'intérieur des lignes, chez le même scribe. Bibliothèque standard seule, aucun réseau. La mesure ne tire rien au sort.
Le texte est lu avec le programme de l'étude 163.

    python3 -B fin.py etalonner    des scribes simulés, dont on connaît le geste    -> ETALONNAGE.json
    python3 -B fin.py mesurer      la réponse                                       -> RESULTAT.json
    ajouter --verifier             recalcule et compare avec le fichier enregistré

« etalonner » ne lit que l'intérieur des lignes, et deux comptes déjà publiés : la part des lignes en `m` ou `g` (étude 163), et la part de `am` parmi
elles (issue 14). Il n'utilise aucun vrai dernier mot. DEPOT : une autre copie du dépôt à lire. SORTIE : un autre dossier où écrire.
"""
import difflib, hashlib, json, math, os, random, sys
from collections import Counter, defaultdict
from functools import lru_cache
from multiprocessing import Pool
from operator import mul

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
ETUDE = "research/2026-12-22-regles-des-scribes"
sys.path.insert(0, os.path.join(RACINE, ETUDE))
import regles as R  # noqa: E402

TEXTES, SCRIBES, MG = ("ZL", "IT"), ("1", "2", "3"), ("m", "g")
SURS = "espaces sûrs"          # la vérification, sans les mots voisins d'un espace douteux ; IT n'en signale aucun
AVANT, PAGE = "mot d'avant", "page"
EN_MG, AUTRES = "mots en m ou g", "autres derniers mots"
OUI, NON, ON_NE_SAIT = "à sa place", "pas à sa place", "indécis"
LECTURE = {(OUI, OUI): "mot à sa place", (OUI, NON): "mot accordé à son voisin", (NON, OUI): "mot de la page", (NON, NON): "mot pris"}
CHOISI, A_PART = "mot choisi pour sa place", "mot à part"
QUATRE = ("r, l ou n", "y", "mot entier", "autre")
VOISIN, FEUILLE = 20, 100      # poids, en mots, de l'habitude générale face aux mots déjà vus après cette fin, ou sur la feuille
FEUILLET = 50                  # poids, en mots, de l'habitude de la feuille face aux mots déjà vus sur la page
POIDS = 200                    # poids de l'enchaînement habituel des signes, compté en mots, face aux débuts déjà vus
MOITIE, TIERS = 50, 100 / 3
RARE = 0.05                    # un premier signe est rare s'il ouvre moins de 5 % des mots de l'intérieur
GRAINE, ESSAIS = 20261225, 40


# ------------------------------------------------------------------ 1. lire

def bon(w):
    """au moins deux signes, tous lisibles"""
    return len(w) > 1 and not set(w) & R.DOUTEUX


@lru_cache(None)
def lignes(texte, h):
    """les lignes ordinaires d'un scribe : pas la première du paragraphe, un vrai début, au moins trois mots"""
    return [L for L in R.lire(texte) if L["main"] == h and not L["debut"] and L["debut_net"] and len(L["mots"]) >= 3]


def suivie(L):
    """une autre ligne du même paragraphe la suit"""
    return L["retour"] and L["fin_nette"]


def finale(w):
    """(ce qui précède, voyelle, dernier signe) si le mot finit par a ou o, puis des i s'il y en a, puis r, l, n ou m"""
    if w[-1] not in ("r", "l", "n", "m"):
        return None
    j = len(w) - 2
    while j >= 0 and w[j] == "i":
        j -= 1
    return (w[:j], w[j], w[-1]) if j >= 0 and w[j] in ("a", "o") else None


def devant_am(w):
    """ce qui précède am, ou None si le mot ne finit pas ainsi"""
    f = finale(w)
    return f[0] if f and f[1:] == ("a", "m") else None


def sans_fin(w):
    """le mot sans sa fin : a ou o, des i et r, l ou n ; ou y, et le d qui le précède ; ou o, s ou d ; puis les e qui restent"""
    f = finale(w)
    if f:
        w = f[0]
    elif w[-1] == "y":
        w = w[:-2] if w[-2:-1] == ("d",) else w[:-1]
    elif w[-1] in ("o", "s", "d"):
        w = w[:-1]
    while w and w[-1] == "e":
        w = w[:-1]
    return w


class Terrain:
    """Un scribe dans une transcription. Une place : (page, feuille pliée, ligne, dernier signe du mot d'avant)."""

    def __init__(self, texte, h, surs=False, caches=(), sans=None):
        """caches : les (ligne, rang) des mots de l'intérieur qui jouent les derniers mots ; ils ne comptent plus parmi les mots ordinaires.
        sans : une feuille laissée de côté"""
        self.surs, self.lignes = surs, [L for L in lignes(texte, h) if L["feuille"] != sans]
        self.rangs = [(k, i) for k, L in enumerate(self.lignes) for i in range(1, len(L["mots"]) - 1) if (k, i) not in caches and bon(L["mots"][i])
                      and "|" not in L["seps"][i - 1:i + 1] and not (surs and "," in L["seps"][i - 1:i + 1])]
        self.dedans = [(self.place(k, i), self.lignes[k]["mots"][i]) for k, i in self.rangs]
        self.compte, self.suite = defaultdict(Counter), defaultdict(Counter)
        for (p, f, k, e), w in self.dedans:
            for x in (None, f, p, k):                    # tout le texte, la feuille, la page, la ligne ; None parmi les signes : tous les mots
                self.compte[x][w[0]] += 1
                self.compte[x][None] += 1
            if e not in R.DOUTEUX:
                for x in (None, f):
                    self.suite[x][e, w[0]] += 1
                    self.suite[x][e, None] += 1
        self.signes, self.vues, self.etalons, self.listes = len({w[0] for _, w in self.dedans}), {}, {}, None

    def place(self, k, i):
        L = self.lignes[k]
        return L["page"], L["feuille"], k, L["mots"][i - 1][-1]

    def utile(self, k, i):
        """ce mot peut servir de dernier mot : lisible, sans dessin juste avant, après un mot dont le dernier signe est lisible"""
        L = self.lignes[k]
        s = L["seps"][i - 1]
        return bon(L["mots"][i]) and s != "|" and L["mots"][i - 1][-1] not in R.DOUTEUX and not (self.surs and s == ",")

    def etalon(self, indice):
        """ce que les mots de l'intérieur gardent du lien prévu, avec toutes les feuilles (None), puis sans chacune : c'est ce qui vaudra 100"""
        if indice not in self.etalons:
            self.etalons[indice] = {f: rapport(*x) for f, x in notes(self, self.lisibles(), indice).items()}
        return self.etalons[indice]

    def lisibles(self):
        """les mots de l'intérieur dont le mot d'avant finit par un signe lisible"""
        return [x for x in self.dedans if x[0][3] not in R.DOUTEUX]

    def rare(self, b):
        return self.compte[None][b] < RARE * self.compte[None][None]

    def derniers(self):
        """les vrais derniers mots des lignes suivies d'une autre"""
        r = [(k, len(L["mots"]) - 1) for k, L in enumerate(self.lignes) if suivie(L)]
        return [(self.place(k, i), self.lignes[k]["mots"][i]) for k, i in r if self.utile(k, i)]


# ------------------------------------------------------------------ 2. le mot est-il à sa place ?

def attente(T, indice, place, b):
    """De combien de fois ce premier signe est plus attendu à cette place qu'ailleurs chez ce scribe : après cette fin de mot, ou sur cette page.
    « Ailleurs » : ses autres feuilles pliées."""
    p, f, k, e = place
    tout, F, P, L = (T.compte[x] for x in (None, f, p, k))
    q = (tout[b] - F[b] + 0.5) / (tout[None] - F[None] + 0.5 * T.signes)
    if indice == AVANT:                                  # appris sur les autres feuilles
        return ((T.suite[None][e, b] - T.suite[f][e, b]) / q + VOISIN) / (T.suite[None][e, None] - T.suite[f][e, None] + VOISIN)
    sur_la_feuille = ((F[b] - L[b]) / q + FEUILLE) / (F[None] - L[None] + FEUILLE)          # sans les mots de la même ligne
    return ((P[b] - L[b]) / q + FEUILLET * sur_la_feuille) / (P[None] - L[None] + FEUILLET)


def notes(T, mots, indice):
    """La note d'un premier signe à une place va de -1/2 (jamais attendu) à 1/2 ; 0 veut dire « attendu comme ailleurs ».
    Pour un groupe de mots : (la somme des notes au-dessus de la moyenne de ses places, la même somme si chaque place avait tiré son premier signe
    d'après les habitudes, parmi ceux du groupe), avec toutes les feuilles (None), puis sans chacune d'elles."""
    signes, groupes = sorted({w[0] for _, w in mots}), {}
    for place, w in mots:                                # les places de même attente : même feuille et même fin avant elles, ou même ligne
        groupes.setdefault((place[1], place[3 if indice == AVANT else 2]), (place, Counter()))[1][w[0]] += 1
    cas = []
    for cle, (place, c) in groupes.items():
        vue = T.vues.setdefault((indice, cle), {})
        for b in signes:
            if b not in vue:
                vue[b] = attente(T, indice, place, b)
        cas.append((cle[0], sum(c.values()), [vue[b] for b in signes], [c[b] for b in signes]))
    par = defaultdict(lambda: [0.0] * (2 + 4 * len(signes)))                 # par feuille : places, notes ; puis par signe : mots, prévus, notes, produits
    for (f, n, a, c), chances_ici in zip(cas, tirer(cas)):
        x = par[f]
        x[0] += n
        for j, (y, p, m) in enumerate(zip(a, chances_ici, c)):
            note = y / (y + 1) - 0.5
            x[1] += m * note
            for k, q in enumerate((m, n * p, n * note, n * p * note), 2 + 4 * j):
                x[k] += q
    tout, r = [sum(x) for x in zip(*par.values())], {None: (0.0, 0.0)}
    for f in (None, *sorted(par)) if mots else ():
        n, vu, *s = [x - y for x, y in zip(tout, par[f])] if f else tout
        attendu = 0.0
        if f is None or len(par) > 1:
            for j in range(0, len(s), 4):
                m, prevus, note, produit = s[j:j + 4]
                vu -= m * note / n
                attendu += produit - prevus * note / n
        r[f] = vu, attendu
    return r


def tirer(cas):
    """La chance de chaque premier signe à chaque place : son attente à cette place, fois un poids propre au signe. Les poids sont ceux qui font prévoir
    chaque signe autant de fois qu'on le voit dans le groupe."""
    vus = [sum(x) for x in zip(*(c for _, _, _, c in cas))]
    poids = [m / sum(vus) for m in vus]
    for _ in range(10000):
        prevus = [0.0] * len(vus)
        for _, n, a, _ in cas:
            t = n / sum(map(mul, poids, a))
            for j, y in enumerate(a):
                prevus[j] += t * y
        avant, poids = poids, [m / x for m, x in zip(vus, prevus)]
        if all(abs(x / y - 1) < 1e-10 for x, y in zip(poids, avant)):
            break
    return [[x * y / t for x, y in zip(poids, a)] for _, _, a, _ in cas for t in [sum(map(mul, poids, a))]]


def rapport(vu, prevu):
    return vu / prevu if prevu > 1e-9 else math.inf


def liens(T, mots, indice):
    """les mêmes sommes ; la seconde devient ce qu'on verrait si ces mots tenaient à leur place comme ceux de l'intérieur"""
    e = T.etalon(indice)
    return {f: (vu, prevu * e.get(f, e[None])) for f, (vu, prevu) in notes(T, mots, indice).items()}


def quantile(n):
    """la valeur que la loi de Student à n degrés de liberté dépasse 2,5 fois sur 100 (développement de Cornish-Fisher)"""
    z = 1.959964
    return z + (z**3 + z) / (4 * n) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * n**2) + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * n**3)


def dispersion(v):
    """la variance d'un compte refait en ôtant une feuille à la fois"""
    m = sum(v) / len(v)
    return (len(v) - 1) / len(v) * sum((x - m) ** 2 for x in v)


def fourchette(calcul, feuilles):
    """calcul(scribe, feuille ôtée) -> nombre ; feuilles : celles de chaque scribe. Renvoie [valeur, bas, haut] ; un nombre infini s'écrira null."""
    x, sans = calcul(None, None), [[calcul(i, f) for f in v] for i, v in enumerate(feuilles)]
    if min(map(len, sans)) < 2 or not all(math.isfinite(y) for v in [[x], *sans] for y in v):
        return [x, -math.inf, math.inf]
    m = quantile(sum(len(v) - 1 for v in sans)) * math.sqrt(sum(dispersion(v) for v in sans))
    return [x, x - m, x + m]


def part_du_lien(groupe):
    """groupe : les liens de ces mots, pour chaque scribe. Renvoie [valeur, bas, haut] : 100 s'ils tiennent à leur place comme un mot de l'intérieur,
    0 s'ils n'y tiennent pas."""
    def part(i, f):
        return 100 * rapport(*map(sum, zip(*(g.get(f, g[None]) if s == i else g[None] for s, g in enumerate(groupe)))))

    return fourchette(part, [sorted(f for f in g if f) for g in groupe])


def repondre_place(lues):
    """lues : les parts lues dans ZL et dans IT. Il faut leur accord. Et pour « pas à sa place », il faut que les autres derniers mots, eux, y soient."""
    bas, haut = min(p[EN_MG][1] for p in lues), max(p[EN_MG][2] for p in lues)
    if bas > MOITIE:
        return OUI
    return NON if haut < MOITIE and all(MOITIE < p[AUTRES][0] < math.inf for p in lues) else ON_NE_SAIT


# ------------------------------------------------------------------ 3. qu'y a-t-il devant am ?

class Liste:
    """La probabilité d'un début de mot : les débuts déjà vus sur les autres feuilles, complétés par l'enchaînement habituel des signes, deux à deux."""

    def __init__(self, vus):
        """vus : {feuille: nombre de fois où chaque début y est vu}"""
        self.vus, self.deux, self.un, self.connus = vus, defaultdict(Counter), defaultdict(Counter), {}
        for f, c in list(vus.items()):
            for w, m in c.items():
                for a, z in zip(("^",) + w, w + ("$",)):
                    self.deux[f][a, z] += m
                    self.un[f][a] += m
        for t in (self.vus, self.deux, self.un):
            tout = Counter()
            for c in t.values():
                tout.update(c)
            t[None] = tout
        self.n = {f: sum(c.values()) for f, c in vus.items()}
        self.signes = len({z for _, z in self.deux[None]}) + 1

    def __call__(self, f, w):
        if (f, w) not in self.connus:
            q = 1.0
            for a, z in zip(("^",) + w, w + ("$",)):
                q *= (self.deux[None][a, z] - self.deux[f][a, z] + 0.1) / (self.un[None][a] - self.un[f][a] + 0.1 * self.signes)
            self.connus[f, w] = (self.vus[None][w] - self.vus[f][w] + POIDS * q) / (self.n[None] - self.n.get(f, 0) + POIDS)
        return self.connus[f, w]


def chances(T, f, x):
    """La probabilité de ce début, d'après les autres feuilles, si c'est : le début d'un mot en a + r, l ou n ; un mot en y sans son y ; un mot entier ;
    un mot entier suivi de d ; un mot sans sa fin ; un mot coupé n'importe où"""
    if not T.listes:
        c = [defaultdict(Counter) for _ in range(5)]
        for (_, g, _, _), w in T.dedans:
            if w[-1] in MG:
                continue
            v = finale(w)
            if v and v[1] == "a":
                c[0][g][v[0]] += 1
            if w[-1] == "y":
                c[1][g][w[:-1]] += 1
            c[2][g][w] += 1
            c[3][g][sans_fin(w)] += 1
            for i in range(1, len(w)):
                c[4][g][w[:i]] += 1
        T.listes = [Liste(v) for v in c]
    rln, y, entier, sans, coupe = T.listes
    return rln(f, x), y(f, x), entier(f, x), entier(f, x[:-1]) if x[-1:] == ("d",) and len(x) > 2 else 1e-12, sans(f, x), coupe(f, x)


def meler(cas):
    """Le mélange qui rend ces débuts les plus probables. cas : [(les six probabilités, nombre)].
    C'est le sommet d'une fonction concave ; la méthode des points intérieurs y mène en une quinzaine de pas, et on s'arrête à un dix-milliardième."""
    p, m = zip(*cas)
    n, k = sum(m), len(p[0])
    a, z = [1 / k] * k, [1.0] * k                        # les parts, et la force qui empêche chacune de passer sous zéro
    for _ in range(200):
        t = [1 / sum(map(mul, a, x)) for x in p]
        r = [list(map(mul, c, t)) for c in zip(*p)]
        g = [sum(map(mul, x, m)) / n - 1 for x in r]
        ecart = sum(map(mul, a, z))
        if ecart < 1e-10 and max(abs(x + y) for x, y in zip(g, z)) < 1e-8:
            break
        vise = ecart / k / 10
        A = [[sum(map(mul, x, y)) / n for y in r] for x in (list(map(mul, c, m)) for c in r)]
        d = [x + vise / y for x, y in zip(g, a)]
        for i in range(k):
            A[i][i] += z[i] / a[i]
        for i in range(k):                               # élimination de Gauss
            for j in range(i + 1, k):
                q = A[j][i] / A[i][i]
                A[j] = [x - q * y for x, y in zip(A[j], A[i])]
                d[j] -= q * d[i]
        for i in reversed(range(k)):
            d[i] = (d[i] - sum(A[i][j] * d[j] for j in range(i + 1, k))) / A[i][i]
        e = [vise / x - y - y * w / x for x, y, w in zip(a, z, d)]
        pas = min([1.0] + [-0.95 * x / y for x, y in (*zip(a, d), *zip(z, e)) if y < 0])
        a, z = [x + pas * y for x, y in zip(a, d)], [x + pas * y for x, y in zip(z, e)]
    return [x / sum(a) for x in a]


def devant(T, mots):
    """les quatre parts, en % des mots en am, avec leur fourchette"""
    vus = defaultdict(Counter)
    for place, w in mots:
        if devant_am(w) is not None:
            vus[place[1]][devant_am(w)] += 1
    if len(vus) < 2:
        return {nom: [math.inf, -math.inf, math.inf] for nom in QUATRE}        # trop peu de mots : rien n'est mesuré
    cas, sans = {f: [(chances(T, f, x), m) for x, m in sorted(c.items())] for f, c in sorted(vus.items())}, {}
    for ote in (None, *cas):
        a = meler([y for f, v in cas.items() if f != ote for y in v])
        sans[ote] = [100 * a[0], 100 * a[1], 100 * (a[2] + a[3]), 100 * (a[4] + a[5])]
    return {nom: fourchette(lambda i, f, j=j: sans[f][j], [list(cas)]) for j, nom in enumerate(QUATRE)}


def repondre_devant(lues):
    r = {}
    for nom in QUATRE:
        bas, haut = min(p[nom][1] for p in lues), max(p[nom][2] for p in lues)
        r[nom] = "surtout" if bas > MOITIE else "oui" if bas > TIERS else "non" if haut < TIERS else ON_NE_SAIT
    return r


def retenir(avis, contre):
    """la vérification sans les espaces douteux : si elle dit le contraire, la réponse est retirée"""
    dit = {"surtout": 1, "oui": 1, OUI: 1, "non": -1, NON: -1, ON_NE_SAIT: 0}
    return ON_NE_SAIT if dit[avis] * dit[contre] < 0 else avis


def lire_derniers(T, mots):
    """tout ce qu'on mesure sur ces derniers mots, pour un scribe et une transcription"""
    deux = [x for x in mots if x[1][-1] in MG], [x for x in mots if x[1][-1] not in MG]
    return {**{i: [liens(T, v, i) for v in deux] for i in (AVANT, PAGE)}, "devant": devant(T, deux[0])}


# ------------------------------------------------------------------ 4. des scribes simulés

RLN, Y, ENTIER, DAM = "r, l ou n remplacé", "y remplacé", "mot entier puis am", "mot entier puis dam"
SANS, COUPE = "mot sans sa fin puis am", "mot coupé puis am"
RESERVE, DE_FEUILLE, PETITE, REPETE = "réserve", "réserve de sa feuille", "petite réserve", "réserve, le même mot sur toute la page"
DE_PAGE, ACCORDE, INVENTE = "mot pris sur la page", "mot accordé au voisin", "mot inventé puis am"
DEBUT, MIEUX, REGLE = "un signe devant, et r, l ou n remplacé", "réserve, le mieux placé de trois mots", "am après y, dam ailleurs"
EN_O, SANS_O = "r, l, n ou y remplacé dans un mot en o", "r, l, n ou y remplacé dans un autre mot"
OL, OL_LONG = "ol ou or remplacé par am", "ol ou or remplacé par am, sauf dans les mots ol et or"
DY, EDY = "dy remplacé par am", "edy remplacé par am"
COURTS, PAGES, APRES_Y, UNE_SUR_DEUX = "mots courts surtout", "certaines pages surtout", "après y surtout", "une feuille sur deux"
PURS, RETORS = (RLN, Y, ENTIER, DAM, SANS, COUPE, RESERVE, DE_FEUILLE, PETITE, REPETE, DE_PAGE, ACCORDE, INVENTE, DEBUT, MIEUX, REGLE), (OL, OL_LONG, DY, EDY)
GESTES = {**{g: ({g: 1}, None) for g in PURS},                       # {nom: ({geste: part}, où le scribe le fait)}
          "3/4 r, l ou n, 1/4 réserve": ({RLN: 3, RESERVE: 1}, None), "1/2 r, l ou n, 1/2 réserve": ({RLN: 1, RESERVE: 1}, None),
          "1/4 r, l ou n, 3/4 réserve": ({RLN: 1, RESERVE: 3}, None), "1/2 r, l ou n, 1/2 y": ({RLN: 1, Y: 1}, None),
          "1/2 r, l ou n, 1/2 mot entier": ({RLN: 1, ENTIER: 1}, None), "1/2 r, l ou n, 1/2 mot coupé": ({RLN: 1, COUPE: 1}, None),
          "1/2 r, l ou n, 1/2 mot sans sa fin": ({RLN: 1, SANS: 1}, None), "r, l ou n ou réserve, une feuille sur deux": ({RLN: 1, RESERVE: 1}, UNE_SUR_DEUX),
          "r, l, n ou y remplacé, sept fois sur dix dans un mot en o": ({EN_O: 7, SANS_O: 3}, None),
          "r, l, n ou y remplacé, seulement dans les mots en o": ({EN_O: 1}, None),
          **{g: ({g: 1}, None) for g in RETORS},
          **{g + ", " + ou: ({g: 1}, ou) for g in (RLN, RESERVE) for ou in (COURTS, PAGES, APRES_Y) if (g, ou) != (RESERVE, COURTS)}}
DEPLACES = {g + " ; un autre dernier mot sur deux est pris au hasard": (*GESTES[g], 0.5) for g in (RLN, "1/2 r, l ou n, 1/2 réserve", RESERVE)}
UN_SEUL = {"r, l ou n remplacé, sauf le scribe %s : réserve" % h: h for h in SCRIBES}        # un scribe ne fait pas comme les deux autres


@lru_cache(None)
def part_publiee(h):
    """la part des derniers mots en m ou g chez ce scribe, d'après l'étude 163 (ZL)"""
    with open(os.path.join(RACINE, ETUDE, "REGLES.json"), encoding="utf-8") as f:
        x = json.load(f)["tableau"]["ZL"][h]["fin_de_ligne_mg"]
    return x["cas"] / x["sur"]


@lru_cache(None)
def reperer(h):
    """Pour chaque ligne lue par ZL et par IT : (vrai si une autre la suit, ses mots de l'intérieur). Un mot : (sa place dans ZL, sa place dans IT,
    lu par ZL, lu par IT). Le dernier mot de la ligne est caché."""
    T, r = {t: Terrain(t, h) for t in TEXTES}, []
    dedans = {t: set(T[t].rangs) for t in TEXTES}
    IT = {(L["page"], L["num"]): k for k, L in enumerate(T["IT"].lignes)}
    for k, a in enumerate(T["ZL"].lignes):
        if (a["page"], a["num"]) in IT:
            j = IT[a["page"], a["num"]]
            b, v = T["IT"].lignes[j], []
            for quoi, i, x, m, y in difflib.SequenceMatcher(None, a["mots"][:-1], b["mots"][:-1], autojunk=False).get_opcodes():
                if quoi == "equal" or quoi == "replace" and x - i == y - m:
                    v += [((k, s), (j, t), a["mots"][s], b["mots"][t]) for s, t in zip(range(i, x), range(m, y))
                          if (k, s) in dedans["ZL"] and (j, t) in dedans["IT"]]
            r.append((suivie(a) and suivie(b), v))
    return r


def changer(w, geste, v, hasard):
    """le mot que ce geste met à la place de w, avec la voyelle v devant m ; None s'il ne s'applique pas à ce mot"""
    f, am = finale(w), (v, "m")
    if geste in (RLN, OL, OL_LONG):
        am, avant = (am, v) if geste == RLN else (("a", "m"), "o")
        return f[0] + am if f and f[2] != "m" and f[1] == avant and (f[0] or geste != OL_LONG) else None
    if geste == DEBUT:                                   # d, y ou s devant, comme en tête de ligne (règle 4)
        w = changer(w, RLN, v, hasard)
        return w and ("dys"[int(3 * hasard)],) + w
    if geste == Y:
        return w[:-1] + am if w[-1] == "y" else None
    if geste in (DY, EDY):
        return (w[:-2] if geste == DY else sans_fin(w)) + am if w[-3 if geste == EDY else -2:] in (("d", "y"), ("e", "d", "y")) and len(w) > 3 else None
    if geste == COUPE:
        return w[:1 + int(hasard * (len(w) - 1))] + am
    return {ENTIER: w, DAM: w + ("d",), SANS: sans_fin(w)}[geste] + am


class Livre:
    """Un scribe simulé, lu par ZL et par IT. Dans chaque ligne, un mot de l'intérieur tiré au sort joue le dernier mot : il est à sa vraie place, après son
    vrai voisin et sur sa vraie page. Il ne compte plus parmi les mots ordinaires. Puis le scribe fait son geste sur une partie de ces mots."""

    def __init__(self, h, numero):
        self.alea, reperes = random.Random("%d %s %d" % (GRAINE, h, numero)), reperer(h)
        possibles = [[x for x in v if x[2][-1] not in MG] for ok, v in reperes if ok]
        self.bouts = [self.alea.choice(v) for v in possibles if v]
        zl, it = {x[0] for x in self.bouts}, {x[1] for x in self.bouts}
        self.T = {"ZL": Terrain("ZL", h, False, zl), "IT": Terrain("IT", h, False, it), SURS: Terrain("ZL", h, True, zl)}
        self.reste, self.combien = [x for _, v in reperes for x in v if x[0] not in zl], round(len(self.bouts) * part_publiee(h))
        self.lieu = {x[0]: self.T["ZL"].place(*x[0]) for x in self.reste + self.bouts}
        self.en_m = [x for x in self.reste if x[2][-1] in MG]
        self.sans_mg = [x for x in self.reste if x[2][-1] not in MG and x[3][-1] not in MG]
        petits = Counter(x[2] for x in self.en_m if devant_am(x[2]) is not None).most_common(5)
        self.petits = [((), (), w, w) for w, n in petits for _ in range(n)]
        self.suite = defaultdict(Counter)
        for x in self.reste:
            for a, z in zip(("^",) + x[2], x[2] + ("$",)):
                self.suite[a][z] += 1

    def composer(self):
        """un mot nouveau, signe après signe"""
        while True:
            w = ["^"]
            while w[-1] != "$" and len(w) < 12:
                w += self.alea.choices(list(self.suite[w[-1]]), list(self.suite[w[-1]].values()))
            if w[-1] == "$" and len(w) > 3:
                return tuple(w[1:-1])

    def mot(self, geste, v, x):
        """ce que le scribe écrit à la place du mot x, lu par ZL et par IT ; None si son geste ne s'applique pas à ce mot"""
        page, feuille, _, avant = self.lieu[x[0]]
        if geste == INVENTE:
            return (self.composer() + (v, "m"),) * 2
        if geste in (RESERVE, DE_FEUILLE, PETITE):       # un mot en m ou g de l'intérieur ; ou l'un des cinq mots en am les plus fréquents
            d = self.petits if geste == PETITE else [y for y in self.en_m if self.lieu[y[0]][1] == feuille] if geste == DE_FEUILLE else self.en_m
            return self.alea.choice(d)[2:] if d else None                         # certaines feuilles n'en ont aucun à l'intérieur de leurs lignes
        if geste == MIEUX:                               # celui dont le premier signe est le plus attendu là, d'après les deux indices
            return max((self.alea.choice(self.en_m) for _ in range(3)),
                       key=lambda y: math.prod(attente(self.T["ZL"], i, self.lieu[x[0]], y[2][0]) for i in (AVANT, PAGE)))[2:]
        if geste == REGLE:
            return (("a", "m") if avant == "y" else ("d", "a", "m"),) * 2
        if geste == REPETE:
            return self.repetes.setdefault(page, self.alea.choice(self.en_m)[2:])
        if geste in (DE_PAGE, ACCORDE):                  # un autre mot que celui qui devait venir, de la même page ou après la même fin de mot
            c = [y for y in self.reste if self.lieu[y[0]][0 if geste == DE_PAGE else 3] == (page if geste == DE_PAGE else avant) and changer(y[2], RLN, v, 0)]
            if not c:
                return None
            geste, x = RLN, self.alea.choice(c)
        if geste in (EN_O, SANS_O):
            if (x[2][0] == "o") != (geste == EN_O):
                return None
            geste = RLN if finale(x[2]) else Y
        hasard = self.alea.random()
        un = changer(x[2], geste, v, hasard)
        return (un, changer(x[3], geste, v, hasard) or un) if un else None        # s'il ne s'applique pas au mot lu par IT, IT lit comme ZL

    def ecrire(self, parts, ou, hasard=0):
        """Les derniers mots du livre : {texte: [(place, mot)]}. Quand le geste écrit la fin, sept mots sur dix finissent par am, comme dans le manuscrit.
        hasard : la part des autres derniers mots remplacés par un mot de l'intérieur tiré au sort"""
        alea, ecrits, self.repetes = self.alea, {}, {}
        de_page = defaultdict(lambda: alea.lognormvariate(0, 1.5))
        poids = {COURTS: lambda x: len(x[2]) ** -3, PAGES: lambda x: de_page[self.lieu[x[0]][0]],
                 APRES_Y: lambda x: 6 if self.lieu[x[0]][3] == "y" else 1}.get(ou, lambda x: 1)
        ordre = sorted(self.bouts, key=lambda x: alea.random() ** (1 / poids(x)), reverse=True)
        feuilles = sorted({self.lieu[x[0]][1] for x in self.bouts})
        premieres = set(alea.sample(feuilles, len(feuilles) // 2))
        reste = Counter((alea.choices(list(parts), list(parts.values()))[0], "a" if i < 0.7 * self.combien else "o") for i in range(self.combien))
        for x in ordre:
            essais = [g for g, n in reste.items() if n and (ou != UNE_SUR_DEUX or (g[0] == RLN) == (self.lieu[x[0]][1] in premieres))]
            for g in alea.sample(essais, len(essais)):
                m = self.mot(*g, x)
                if m:
                    ecrits[x[0]] = m
                    reste[g] -= 1
                    break
        if hasard:
            ecrits.update({x[0]: alea.choice(self.sans_mg)[2:] for x in self.bouts if x[0] not in ecrits and alea.random() < hasard})
        r = {}
        for t, T in self.T.items():
            n = int(t == "IT")
            r[t] = [(T.place(*x[n]), w) for x in self.bouts for w in [ecrits.get(x[0], x[2:])[n]] if T.utile(*x[n]) and len(w) > 1]
        return r


GROUPES = {**{"scribe " + h: (h,) for h in SCRIBES}, "les trois ensemble": SCRIBES}


def tout_lire(lus):
    """lus : {scribe: ce que donne « lire_derniers »}. Les parts de chaque question, par scribe, puis les trois ensemble pour la première."""
    return {**{(nom, i): {qui: part_du_lien([lus[h][i][j] for h in mains]) for j, qui in enumerate((EN_MG, AUTRES))}
               for nom, mains in GROUPES.items() for i in (AVANT, PAGE)},
            **{("scribe " + h, "devant"): lus[h]["devant"] for h in SCRIBES}}


def simuler(numero):
    """un livre par scribe, réécrit avec chaque geste, puis lu comme le vrai : {geste: {"ZL", "IT" ou SURS: parts}}"""
    livres, lus = {h: Livre(h, numero) for h in SCRIBES}, {}
    for g, v in {**GESTES, **DEPLACES}.items():
        ecrits = {h: L.ecrire(*v) for h, L in livres.items()}
        lus[g] = {t: {h: lire_derniers(L.T[t], ecrits[h][t]) for h, L in livres.items()} for t in (*TEXTES, SURS)}
    for g, seul in UN_SEUL.items():
        lus[g] = {t: {h: lus[RESERVE if h == seul else RLN][t][h] for h in SCRIBES} for t in (*TEXTES, SURS)}
    return {g: {t: tout_lire(v[t]) for t in v} for g, v in lus.items()}


def repondre(lus, cle):
    """lus : {"ZL", "IT" ou SURS: parts}. La réponse retenue à une question, ou les quatre réponses pour ce qui précède am."""
    deux, sures = [lus[t][cle] for t in TEXTES], [lus[SURS][cle]]
    if cle[1] != "devant":
        return retenir(repondre_place(deux), repondre_place(sures))
    avis, contre = repondre_devant(deux), repondre_devant(sures)
    return {nom: retenir(avis[nom], contre[nom]) for nom in QUATRE}


def ensemble(lus, nom):
    """Les deux indices lus ensemble : il faut que les deux soient nets. CHOISI : ces mots vont mieux à leur place que ceux de l'intérieur,
    et les autres derniers mots n'en font pas autant. A_PART : ils vont à rebours des habitudes, donc d'après une règle à eux."""
    dit = tuple(repondre(lus, (nom, i)) for i in (AVANT, PAGE))
    mieux, autres = (min(lus[t][nom, i][qui][1] for t in TEXTES for i in (AVANT, PAGE)) > 100 for qui in (EN_MG, AUTRES))
    if dit == (OUI, OUI) and mieux and not autres:
        return CHOISI
    if dit == (NON, NON) and max(lus[t][nom, AVANT][EN_MG][2] for t in TEXTES) < 0:
        return A_PART
    return LECTURE.get(dit, ON_NE_SAIT)


def milieu(v, places=(0.5, 0.05, 0.95)):
    """[la valeur du milieu, celle que 2 livres sur 40 n'atteignent pas, celle qu'un livre sur 40 dépasse]"""
    v = [sorted(v)[int(q * len(v))] for q in places]
    return [round(x) if math.isfinite(x) else None for x in v]


def resumer(livres, cle, nom):
    """livres : [{"ZL", "IT" ou SURS: parts}]. nom : la part à résumer"""
    v = {t: [d[t][cle][nom] for d in livres] for t in TEXTES}
    centre = {t: sorted(x for x, _, _ in v[t])[len(livres) // 2] for t in TEXTES}
    avis = [r if isinstance(r, str) else r[nom] for r in (repondre(d, cle) for d in livres)]
    return [*(milieu([x for x, _, _ in v[t]]) for t in TEXTES), [milieu([(h - b) / 2 for _, b, h in v[t]], (0.5,))[0] for t in TEXTES],
            [round(100 * sum(b - 1e-9 <= centre[t] <= h + 1e-9 for _, b, h in v[t]) / len(livres)) for t in TEXTES],
            sur_cent(avis)]


def sur_cent(avis):
    """combien de livres sur 100 reçoivent chaque réponse"""
    c = Counter(avis)
    return {k: round(100 * n / sum(c.values())) for k, n in c.most_common()}


def gestes(nom):
    return (*GESTES, *DEPLACES, *(UN_SEUL if len(GROUPES[nom]) > 1 else ()))


def etalonner():
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        livres = bassin.map(simuler, range(ESSAIS), chunksize=1)
        temoins = dict(zip(SCRIBES, bassin.map(temoin, SCRIBES)))
    temoins = {t: tout_lire({h: temoins[h][t] for h in SCRIBES}) for t in TEXTES}
    return {"fichiers lus": empreintes(), "livres par geste": ESSAIS,
            "colonnes": ["part lue dans ZL : [au milieu ; 2 livres sur 40 sont en dessous ; un livre sur 40 est au-dessus]", "la même dans IT",
                         "demi-fourchette, ZL puis IT", "fourchettes qui contiennent la valeur du milieu, sur 100 livres, ZL puis IT",
                         "réponses retenues, sur 100 livres"],
            "effectifs": {"scribe " + h: effectifs(h) for h in SCRIBES},
            "témoin : les mots en m ou g de l'intérieur": {quoi: {nom: {t: arrondir(temoins[t][nom, i]) for t in TEXTES} for nom, i in CLES if i == quoi}
                                                         for quoi in (AVANT, PAGE, "devant")},
            **{"1. à sa place ? " + i: {nom: {g: resumer([d[g] for d in livres], (nom, i), EN_MG) for g in gestes(nom)} for nom in GROUPES}
               for i in (AVANT, PAGE)},
            "1. les trois ensemble, part des autres derniers mots : [au milieu dans ZL, dans IT]": {i: {
                g: [milieu([d[g][t]["les trois ensemble", i][AUTRES][0] for d in livres], (0.5,))[0] for t in TEXTES] for g in (RLN, *DEPLACES)}
                for i in (AVANT, PAGE)},
            "1. les deux indices ensemble": {nom: {g: sur_cent(ensemble(d[g], nom) for d in livres) for g in gestes(nom)} for nom in GROUPES},
            "2. devant am": {"scribe " + h: {g: {nom: resumer([d[g] for d in livres], ("scribe " + h, "devant"), nom) for nom in QUATRE} for g in GESTES}
                             for h in SCRIBES}}


def temoin(h):
    """La même mesure sur les mots en m ou g de l'intérieur, comparés aux avant-derniers mots. Ils ne comptent plus parmi les mots ordinaires."""
    r = {}
    for t in TEXTES:
        T = Terrain(t, h)
        en_m = {(k, i) for k, i in T.rangs if T.lignes[k]["mots"][i][-1] in MG and T.utile(k, i)}
        autres = {(k, i) for k, i in T.rangs if suivie(T.lignes[k]) and i == len(T.lignes[k]["mots"]) - 2 and T.utile(k, i)}
        T = Terrain(t, h, False, en_m | autres)
        r[t] = lire_derniers(T, [(T.place(k, i), T.lignes[k]["mots"][i]) for k, i in sorted(en_m | autres)])
    return r


# ------------------------------------------------------------------ 5. la réponse

CLES = [*((nom, i) for i in (AVANT, PAGE) for nom in GROUPES), *(("scribe " + h, "devant") for h in SCRIBES)]
GENRES = {"am": lambda w: devant_am(w) is not None, "autres mots en m": lambda w: w[-1] == "m" and devant_am(w) is None, "g": lambda w: w[-1] == "g"}


def lire_vrais(cas):
    """ce qu'on mesure sur les vrais derniers mots d'un scribe, sans l'une de ses feuilles (None : avec toutes)"""
    h, sans = cas
    T = {t: Terrain("ZL" if t == SURS else t, h, t == SURS, (), sans) for t in (*TEXTES, SURS)}
    return {t: lire_derniers(x, x.derniers()) for t, x in T.items()}


def mesurer():
    feuilles = {h: {L["feuille"] for t in TEXTES for L in lignes(t, h)} for h in SCRIBES}
    cas = [(h, f) for h in SCRIBES for f in (None, *sorted(feuilles[h]))]
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        lus = dict(zip(cas, bassin.map(lire_vrais, cas, chunksize=1)))

    def parts(f):                                        # une feuille partagée est ôtée à tous les scribes qui y ont écrit
        return {t: tout_lire({h: lus[h, f if f in feuilles[h] else None][t] for h in SCRIBES}) for t in (*TEXTES, SURS)}

    entier, r = parts(None), {}
    sans = {f: parts(f) for f in sorted(set().union(*feuilles.values()))}
    for nom, i in CLES:
        dit = repondre(entier, (nom, i))
        autres = {f: repondre(p, (nom, i)) for f, p in sans.items() if any(f in feuilles[h] for h in GROUPES[nom])}
        contraires = {"scribes qui disent le contraire": [h for h in SCRIBES if {dit, repondre(entier, ("scribe " + h, i))} == {OUI, NON}]
                      } if len(GROUPES[nom]) > 1 else {}
        r.setdefault("2. devant am" if i == "devant" else "1. à sa place ? " + i, {})[nom] = {
            "réponse": dit, **contraires, **{t: arrondir(entier[t][nom, i]) for t in entier},
            "la réponse change si on ôte la feuille": {f: x if isinstance(x, str) else {k: v for k, v in x.items() if v != dit[k]}
                                                       for f, x in autres.items() if x != dit}}
    return {"fichiers lus": empreintes(), "effectifs": {"scribe " + h: effectifs(h, True) for h in SCRIBES},
            "1. les deux indices ensemble": {nom: ensemble(entier, nom) for nom in GROUPES}, **r, "sans réponse": sans_reponse()}


def sans_reponse():
    """des comptes pour comprendre, sans règle de décision"""
    genres, fins, mots, debuts, rares = {}, {}, {}, {}, {}
    T = {(t, h): Terrain(t, h) for t in TEXTES for h in SCRIBES}
    bouts = {c: x.derniers() for c, x in T.items()}
    for nom, garde in GENRES.items():
        genres[nom] = {t: {"mots": sum(garde(w) for h in SCRIBES for _, w in bouts[t, h]), **arrondir(
            {i: part_du_lien([liens(T[t, h], [x for x in bouts[t, h] if garde(x[1])], i) for h in SCRIBES]) for i in (AVANT, PAGE)})} for t in TEXTES}
    for (t, h), x in T.items():
        trois = {"mots de l'intérieur": x.dedans, "derniers mots en m ou g": [y for y in bouts[t, h] if y[1][-1] in MG],
                 "autres derniers mots": [y for y in bouts[t, h] if y[1][-1] not in MG]}
        debuts.setdefault("scribe " + h, {})[t] = {nom: [y for apres_y in (True, False) for v in [[w[0] == "q" for p, w in groupe if p[3] not in R.DOUTEUX
                                                         and (p[3] == "y") == apres_y]] for y in (sum(v), len(v))] for nom, groupe in trois.items()}
        rares.setdefault("scribe " + h, {})[t] = {nom: [round(100 * sum(x.rare(w[0]) for _, w in groupe) / max(1, len(groupe)), 1),
                                                        sum(x.compte[None][w[0]] < 10 for _, w in groupe)] for nom, groupe in trois.items()}
        c = defaultdict(Counter)
        for k, L in enumerate(x.lignes):
            for i in range(1, len(L["mots"])):
                loin = len(L["mots"]) - 1 - i
                if x.utile(k, i) and (loin or suivie(L) or L["fin"]):
                    c["intérieur" if loin > 1 else "avant-dernier" if loin else "dernier" if suivie(L) else "dernier du paragraphe"][fin(L["mots"][i])] += 1
        fins.setdefault("scribe " + h, {})[t] = {ou: {"mots": sum(n.values()), **{f: round(100 * n[f] / sum(n.values()), 1) for f in FINS}}
                                                 for ou, n in sorted(c.items())}
    for h in SCRIBES:
        c, dedans = Counter(w for _, w in bouts["ZL", h] if w[-1] in MG), Counter(w for _, w in T["ZL", h].dedans)
        cousins = Counter()                              # par début et voyelle, les mots de l'intérieur en r, l ou n
        for w, n in dedans.items():
            if finale(w) and w[-1] != "m":
                cousins[finale(w)[:2]] += n
        mots["scribe " + h] = {"".join(w): [n, dedans[w], *([cousins[f[:2]], dedans[f[0] + ("y",)], dedans[f[0]]] if f else [])]
                               for w, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:12] for f in [finale(w)]}
    return {"à sa place ? par genre de mot": genres, "les débuts en q : [après y, sur, après une autre fin, sur]": debuts,
            "les mots dont le premier signe est rare, en %, puis presque absent, en nombre": rares, "fins selon la place, en %": fins,
            "les derniers mots en m ou g les plus fréquents dans ZL : [au bout ; à l'intérieur : lui-même, avec r, l ou n, avec y, sans sa fin]": mots}


FINS = ("ain, an", "ar", "al", "or, ol, on", "y", "am", "autres m, g", "autres")


def fin(w):
    """la fin d'un mot, parmi FINS"""
    f = finale(w)
    if f and f[2] != "m":
        return "or, ol, on" if f[1] == "o" else {"n": "ain, an", "r": "ar", "l": "al"}[f[2]]
    return "y" if w[-1] == "y" else "am" if devant_am(w) is not None else "autres m, g" if w[-1] in MG else "autres"


def arrondir(p):
    return {nom: [round(x, 1) + 0.0 if math.isfinite(x) else None for x in v] for nom, v in p.items()}


def empreintes():
    r = {}
    for f in (*R.FICHIERS.values(), ETUDE + "/regles.py", ETUDE + "/REGLES.json"):
        with open(os.path.join(RACINE, f), "rb") as d:
            r[f] = hashlib.sha256(d.read()).hexdigest()
    return r


def effectifs(h, bouts=False):
    """ce qu'on sait sans lire un seul dernier mot ; puis, pour la réponse, les derniers mots mesurés"""
    r = {}
    for t in TEXTES:
        T = Terrain(t, h)
        r[t] = {"lignes suivies d'une autre": sum(map(suivie, T.lignes)), "feuilles": len({L["feuille"] for L in T.lignes if suivie(L)}),
                "pages": len({L["page"] for L in T.lignes if suivie(L)}), "mots de l'intérieur": len(T.dedans),
                "dont en m ou g": sum(w[-1] in MG for _, w in T.dedans),
                "ce qu'ils gardent du lien prévu, en % : [tous, ceux dont le premier signe est rare]": {
                    i: [round(100 * x, 1) for x in (T.etalon(i)[None], rapport(*notes(T, [x for x in T.lisibles() if T.rare(x[1][0])], i)[None]))]
                    for i in (AVANT, PAGE)}}
        if bouts:
            v = [w for _, w in T.derniers()]
            r[t].update({"derniers mots mesurés": len(v), "derniers mots en m ou g": sum(w[-1] in MG for w in v),
                         "derniers mots en am": sum(devant_am(w) is not None for w in v)})
    return r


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
