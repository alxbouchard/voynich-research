#!/usr/bin/env python3
"""Étalonnage de l'étude 169 : que répond l'épreuve quand on connaît déjà la bonne réponse ?

    python3 -B etalonnage.py --poemes                deux poèmes du dépôt, puis les mêmes coupés trois mots plus loin que le bout du vers
    python3 -B etalonnage.py --fabriques LIVRE_2     cent bureaux fabriqués à partir du livre 2, déjà ouvert (dossier, ou labels.zip)
    python3 -B etalonnage.py --cachees LIVRE_2       cinq habitudes que l'épreuve seule ne voit pas, ajoutées au livre 2

Les trois écrivent dans ETALONNAGE.json, après epreuve.py --reperes. Les livres 3 à 5 ne servent pas. Bibliothèque standard.

UN BUREAU FABRIQUÉ compte six scribes de la taille attendue dans les livres fermés. Leurs lettres sont tirées au sort, avec remise, parmi
celles du livre 2. Deux copies d'une même lettre ne vont jamais dans la même vue. Les lettres de N1 sont essayées avec les habitudes de N7,
N2 et N6, et celles de N7, N2 et N6 avec les habitudes de N1 : une lettre essayée n'a jamais servi à apprendre. Pour le lien entre deux
mots, on apprend dix fois 2 500 lignes, comme l'épreuve. Pour les autres règles, une fois suffit.

  sans règle       les mots mélangés à l'intérieur de chaque lettre ; pour la règle 1, les signes mélangés à l'intérieur de chaque mot
  règles plantées  le texte sans règle, plus chaque règle à la force du scribe le moins marqué du Voynich ; pour la règle 3, le vrai texte
                   où les signes qui ouvrent les lignes d'une lettre ont été échangés entre eux
  livre 2          le vrai texte
  recoupé          le vrai texte, mots dans le même ordre, coupé ailleurs, à une largeur comptée en signes. Le mot à cheval sur la marge est
                   gardé 85 fois sur 100, sinon reporté : cela redonne la longueur des premiers et des derniers mots du vrai texte.
"""
import gzip, math, os, random, re, statistics, sys
from array import array
from collections import Counter
from multiprocessing import Pool

import epreuve as E
import nuremberg as N

ESSAIS, TIRAGES, GRAINE = 100, 1000, 20261225            # l'épreuve tire les vues 10 000 fois ; ici, 1 000 fois, mais pour cent bureaux
# scribe, lignes de corps attendues dans les livres fermés, lignes par vue (supposées pour N9 et N8)
SCRIBES = (("N9", 11900, 30), ("N1", 8500, 30), ("N7", 5100, 30), ("N8", 1300, 20), ("N2", 900, 15), ("N6", 550, 11))
NOMS = [s for s, _, _ in SCRIBES] + ["les six"]
GARDE = 0.85

# Règles plantées : signes de Nuremberg à peu près aussi rares, ailleurs, que les favoris du scribe le moins marqué du Voynich. Les nombres
# sont ses gains, en points ; seul leur rapport compte, car leur somme est ramenée à l'effet de ce scribe.
FORCE_LIEN, FORCE_EVITE = 0.42, 0.30                     # règles 2 et 6, réglées d'avance ; l'effet obtenu est dans la sortie
OUVRE, FERME = {"f": 1, "J": 1, "m": 1}, {"g": 9.15, "i": 2.50}
PARAGRAPHE = {"c": 58.5, "w": 11.7, "T": 6.5, "K": 1.2}

MACER = "research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
DANTE = "artifacts/compressed/aafa15bbc0644dac7680ce3d0e4494b99775fbc83394cb7ad88145a0f8d6b31e.gz"


# ------------------------------------------------------------------ les poèmes

def mots(texte):
    """Lettres seules, en minuscules, comme la version L."""
    return [s for s in (N.signes([(c, False, False, False) for c in w], "L") for w in texte.split()) if s]


def macer():
    """Un vers = une ligne ; une plante = un paragraphe, une page et une unité."""
    r = {}
    with open(os.path.join(E.RACINE, MACER), encoding="utf-8") as f:
        next(f)
        for x in f:
            c = x.rstrip("\n").split("\t"); r.setdefault(int(c[0]), []).append(mots(c[6]))
    return list(r.values())


def dante():
    """La Divine Comédie, première des deux copies du fichier. Un vers = une ligne ; un chant = un paragraphe, une page et une unité."""
    r = []
    with gzip.open(os.path.join(E.RACINE, DANTE), "rt", encoding="utf-8") as f:
        for x in map(str.strip, f):
            if re.fullmatch(r"Canto [IVXLC]+", x):
                r.append([])
            elif x and r and x.upper() not in ("INFERNO", "PURGATORIO", "PARADISO"):
                r[-1].append(mots(x))
    assert sum(map(len, r[:100])) == 14233
    return r[:100]


def couper_plus_loin(P, k=3):
    """Le même poème, mots dans le même ordre, coupé k mots après la fin de chaque vers."""
    r = []
    for V in P:
        W, b, n = [w for v in V for w in v], [0], 0
        for v in V[:-1]:
            n += len(v)
            if n + k < len(W):
                b.append(n + k)
        r.append([W[i:j] for i, j in zip(b, b[1:] + [len(W)])])
    return r


def en_lignes(P):
    return [dict(unite=u, page=u, main="", par=u, debut=i == 0, fin=i == len(V) - 1, net0=True, net1=True, mots=m, sur=[True] * (len(m) - 1),
                 suite=i > 0, retour=i < len(V) - 1) for u, V in enumerate([m for m in V if m] for V in P) for i, m in enumerate(V)]


def poemes(repere):
    M, D = macer(), dante()
    T = {"Macer": M, "Macer, coupé trois mots plus loin": couper_plus_loin(M), "Dante": D, "Dante, coupé trois mots plus loin": couper_plus_loin(D)}
    with Pool() as p:
        R = dict(zip(T, p.map(E.chez_soi, [en_lignes(P) for P in T.values()], chunksize=1)))
    for nom, r in R.items():
        r["verdicts"] = {k: E.juger(k, r["mesures"], repere) for k in E.REGLES}
        print("\n%s : %d lignes, %d parties" % (nom, r["lignes"], r["unites"]))
        for k, v in r["verdicts"].items():
            x = r["mesures"][E.REGLES[k]]; print("  règle %s  %-14s %6.1f %s" % (k, v, x["effet"], x["ic95"]))
    E.ranger("ETALONNAGE.json", poemes=R)


# ------------------------------------------------------------------ la matière

def matiere(source):
    """Lettres du livre 2 écrites par N1, N7, N2 ou N6. « nets » dit de chaque mot s'il est intact, « rang » compte les pages."""
    T = N.lire(source, ("2",))
    X, nets = [L for L in N.lignes(T, "S") if L["main"] in E.OUVERTS], {}
    for t in T:
        for L in N.corps(t):
            W = [(N.signes(w, "S"), N.net(w)) for w in L["bruts"]]
            nets.setdefault((L["livre"], L["lettre"]), []).append([x for x in W if x[0]])
    r = []
    for P in E.paragraphes(X):
        Y = [W for W in nets[P[0]["par"]] if W]
        assert [len(L["mots"]) for L in P] == [len(W) for W in Y], "mots différents de ceux de nuremberg.lignes"
        rang, page = 0, P[0]["page"]
        for L, W in zip(P, Y):
            rang += L["page"] != page; page = L["page"]
            L.update(rang=rang, nets=[n for _, n in W], mots=[m or ("…",) for m in L["mots"]])      # un mot illisible devient un signe à part
        r.append(P)
    return r


def camp(P):
    return int(P[0]["main"] != "N1")


def tirage(rng, lettres):
    """Six scribes : (vue, lettre, côté de la vue). Une vue ne tient que des lettres d'un même camp, toutes différentes."""
    r = []
    for s, (_, taille, par_vue) in enumerate(SCRIBES):
        lignes, vues, ouverte = 0, 0, {}
        while lignes < taille:
            k = int(rng.random() * len(lettres)); c = camp(lettres[k])
            v = ouverte.get(c)
            if v is None or v[1] >= par_vue or k in v[2]:
                v = ouverte[c] = [(s, 2 * vues + c), 0, []]; vues += 1
            r.append((v[0], k, len(v[2]) % 2))
            v[1] += len(lettres[k]); v[2].append(k); lignes += len(lettres[k])
    return r


def placer(P, unite, cote, par, mots, nets=None):
    """Recopie les lignes d'une lettre à une autre place, avec d'autres mots. Les marques des lignes ne changent pas."""
    r = [dict(L, unite=unite, page=(unite, (cote + L["rang"]) % 2), par=par, mots=M, sur=[True] * (len(M) - 1)) for L, M in zip(P, mots)]
    for L, n in zip(r, nets or ()):
        L["net0"], L["net1"] = n[0], n[-1]
    return r


# --------------------------------------------------------- les textes fabriqués

def melanger(P, rng):
    W = [w for L in P for w in L["mots"]]
    rng.shuffle(W)
    i, r = 0, []
    for L in P:
        n = len(L["mots"]); r.append(W[i:i + n]); i += n
    return r


def ranger_signes(w, rng, rang, force):
    """Règle 1 : les signes du mot sont mélangés ; avec la probabilité « force », ils sont rangés dans un ordre fixe."""
    w = list(w)
    if rng.random() < force:
        w.sort(key=rang.__getitem__)
    else:
        rng.shuffle(w)
    return tuple(w)


def familles(compte, rng):
    """Partage des signes en deux familles de même poids."""
    r, poids, S = {}, [0, 0], sorted(compte)
    rng.shuffle(S)
    for x in sorted(S, key=lambda x: -compte[x]):
        k = int(poids[1] < poids[0]); r[x] = k; poids[k] += compte[x]
    return r


def enchainer(M, rng, debut, fin, force):
    """Règle 2 : les mots de la lettre sont repris un par un. Avec la probabilité « force », le mot suivant est pris exprès dans la
    famille de débuts qui répond à la famille de la fin du mot d'avant."""
    tas = [[], []]
    for L in M:
        for w in L:
            tas[debut[w[0]]].append(w)
    r = []
    for L in M:
        avant, ligne = None, []
        for _ in L:
            k = int(rng.random() * (len(tas[0]) + len(tas[1])) >= len(tas[0]))
            if avant is not None and rng.random() < force and tas[avant]:
                k = avant
            w = tas[k].pop(); ligne.append(w); avant = fin[w[-1]]
        r.append(ligne)
    return r


def choisir(rng, poids):
    x = rng.random() * sum(poids.values())
    for s, p in poids.items():
        x -= p
        if x < 0:
            break
    return s


def pose(gains, parts, but, ailleurs=1.0):
    """Chance de poser un signe favori, et poids de chaque signe, pour que la part des favoris monte de « but » points.
    parts : part de chaque signe dans le texte sans règle ; ailleurs : ce qu'il en reste aux places comparées."""
    B, g = sum(parts[x] for x in gains), sum(gains.values())
    p = (but / 100 - (1 - ailleurs) * B) / (1 - B)
    return p, {x: max(0.0, v / g * but / 100 + (p - (1 - ailleurs)) * parts[x]) for x, v in gains.items()}


def ouvrir(w, x):
    """Premier signe remplacé (ajouté si le mot n'en a qu'un, pour ne pas toucher à sa fin)."""
    return (x,) + (w[1:] if len(w) > 1 else w)


def fermer(w, x):
    return (w[:-1] if len(w) > 1 else w) + (x,)


def planter(P, M, rng, q):
    """Règles 4, 5 et 7 dans un texte mélangé. q : place -> (chance de poser un favori, poids des favoris)."""
    r = []
    for L, W in zip(P, M):
        W, p = list(W), "paragraphe" if L["debut"] else "ouvre"
        if rng.random() < q[p][0]:
            W[0] = ouvrir(W[0], choisir(rng, q[p][1]))
        if L["retour"] and rng.random() < q["ferme"][0]:
            W[-1] = fermer(W[-1], choisir(rng, q["ferme"][1]))
        r.append(W)
    return r


def eviter(P, M, rng, force):
    """Règle 6 : quand une ligne s'ouvre comme celle du dessus, avec la probabilité « force », on échange son premier mot avec celui d'une
    ligne plus basse qui s'ouvre autrement. Rend chaque ligne réduite à son premier mot : le reste ne sert pas à cette règle."""
    r, i = [[W[0]] for W in M], 0
    while i < len(P):
        j = i + 1
        if not P[i]["debut"] and P[i]["net0"]:
            while j < len(P) and P[j]["suite"] and P[j]["net0"]:
                j += 1
            for k in range(i + 1, j):
                x = r[k - 1][0][0]
                if r[k][0][0] == x and rng.random() < force:
                    autres = [m for m in range(k + 1, j) if r[m][0][0] != x]
                    if autres:
                        m = autres[int(rng.random() * len(autres))]
                        r[k], r[m] = r[m], r[k]
        i = j
    return r


def arreter(P, rng):
    """Règle 3 : les signes d'ouverture des lignes d'une lettre sont échangés entre eux, au hasard. Dans les lignes, aucun raccord ne bouge."""
    M = [list(L["mots"]) for L in P]
    I = [i for i, L in enumerate(P) if L["net0"] and not L["debut"]]
    S = [M[i][0][0] for i in I]
    rng.shuffle(S)
    for i, x in zip(I, S):
        M[i][0] = ouvrir(M[i][0], x)
    return M


def recouper(P, rng):
    """Mêmes mots, même ordre, même nombre de lignes. Chaque coupure avance dans la ligne suivante, de la même part de cette ligne pour toute
    la lettre (entre un quart et trois quarts, une place par signe et une par blanc)."""
    f = .25 + .5 * rng.random()
    W = [(w, n) for L in P for w, n in zip(L["mots"], L["nets"])]
    n = [len(L["mots"]) for L in P] + [0]
    fins, c = [0], 0
    for i, (a, b) in enumerate(zip(n, n[1:])):
        c += a
        k = c
        if b > 1:
            reste = f * sum(len(w) + 1 for w, _ in W[c:c + b])
            while reste >= len(W[k][0]) + 1:
                reste -= len(W[k][0]) + 1; k += 1
            k += rng.random() < GARDE
        fins.append(max(fins[-1] + 1, min(k, len(W) - (len(P) - 1 - i))))
    M = [W[a:b] for a, b in zip(fins, fins[1:])]
    return [[w for w, _ in L] for L in M], [[x for _, x in L] for L in M]


# ------------------------------------------------------------ mesurer un texte

def compter(X, tables):
    """Comptes d'epreuve.py, vue par vue, sauf la règle 1 et le lien. Un camp est mesuré avec les habitudes de l'autre."""
    U = {}
    for c in (0, 1):
        Y = [L for L in X if L["unite"][1] % 2 == c]
        U.update(E.par_unite([E.mesurer(dict(paires={}, raccords=[], lignes=Y, par=E.paragraphes(Y)), tables[1 - c])]))
    return U


def lier(X):
    """La table « lien » d'epreuve.apprendre : (fin d'un mot, début du suivant) à l'intérieur des lignes."""
    ab, a_, b_ = Counter((u[-1], v[0]) for L in X for u, v in zip(L["mots"], L["mots"][1:])), Counter(), Counter()
    for (a, b), n in ab.items():
        a_[a] += n; b_[b] += n
    return ab, a_, b_, sum(a_.values())


class Liens:
    """Dix tables apprises, et la devinette d'epreuve.mesurer moyennée sur les dix. Chaque couple de raccords n'est jugé qu'une fois."""

    def __init__(self, tables):
        self.tables, self.notes, self.vus = tables, {}, {}

    def note(self, a, b):
        """La note d'un raccord dans chacune des dix tables."""
        x = self.notes.get((a, b))
        if x is None:
            x = self.notes[a, b] = [math.log2((c[a, b] + 1) / (A[a] * B[b] / n + 1)) for c, A, B, n in self.tables]
        return x

    def compter(self, Y, U):
        for jeu, u, *x in E.apparies(Y):
            a, b, a2, b2 = x = tuple(x)
            g = self.vus.get(x)
            if g is None:
                N4 = zip(self.note(a, b), self.note(a2, b2), self.note(a, b2), self.note(a2, b))
                g = self.vus[x] = sum(E.gagne(p + q, r + s) for p, q, r, s in N4) / len(self.tables)
            y = U.setdefault(u, {"voisins": [0.0, 0.0], "retour": [0.0, 0.0]})[jeu]
            y[0] += g; y[1] += 1


def raccorder(X, liens):
    U = {}
    for c in (0, 1):
        liens[1 - c].compter([L for L in X if L["unite"][1] % 2 == c], U)
    return U


def etaler(V, plan):
    """Comptes d'une copie de chaque lettre -> comptes des vues, selon le tirage."""
    par_lettre, U = {u[0]: x for u, x in V.items()}, {}
    for u, k, _ in plan:
        x = par_lettre.get(k)
        if x is not None:
            U[u] = {c: [a + b for a, b in zip(v, x[c])] for c, v in U[u].items()} if u in U else x
    return U


def intervalles(graine, textes):
    """Effet et intervalle d'epreuve.bilan pour chaque mesure de chaque texte, chez chacun des six scribes puis chez les six réunis.
    textes : texte -> mesure -> (comptes par vue, nom de la mesure dans ces comptes). Un même tirage de vues sert à tous les textes. Pour aller
    vite, les comptes d'une vue, au milliardième près, sont rangés côte à côte dans un seul grand entier : une addition les ajoute tous."""
    colonnes = [(nom, m, i) for nom, S in textes.items() for m in S for i in range(4 if m.startswith("favori") else 2)]
    vues, rangees = sorted(set().union(*(C for S in textes.values() for C, _ in S.values()))), {}
    for u in vues:
        t = array("Q")
        for nom, m, i in colonnes:
            C, mesure = textes[nom][m]
            t.append(round(C[u][mesure][i] * 2 ** 30) if u in C else 0)
        rangees[u] = int.from_bytes(t.tobytes(), sys.byteorder)

    def defaire(x):
        t = array("Q"); t.frombytes(x.to_bytes(8 * len(colonnes), sys.byteorder))
        return t
    r, garde = {nom: [] for nom in textes}, (E.JEUX, E.PLACES)
    for s in list(range(len(SCRIBES))) + [None]:
        V, hasard = [rangees[u] for u in vues if s is None or u[0] == s], random.Random(graine)
        sommes = [defaire(sum(V))] + [defaire(sum([V[int(hasard.random() * len(V))] for _ in V])) for _ in range(TIRAGES)]
        for nom, S in textes.items():
            E.JEUX, E.PLACES = tuple(j for j in garde[0] if j in S), tuple(p for p in garde[1] if "favori " + p in S)      # les mesures utiles
            ou = {m: [k for k, c in enumerate(colonnes) if c[:2] == (nom, m)] for m in S}
            vrai, *tires = (E.effets({m: t[k[0]:k[-1] + 1] for m, k in ou.items()}) for t in sommes)
            b = {}
            for k, x in vrai.items():
                y = sorted(e[k] for e in tires if k in e)
                sur = len(V) >= 4 and len(y) >= .95 * TIRAGES
                b[k] = dict(effet=round(x, 2), ic95=[round(y[int(.025 * len(y))], 2), round(y[min(len(y) - 1, int(.975 * len(y)))], 2)] if sur else None)
            r[nom].append(b)
    E.JEUX, E.PLACES = garde
    return r


# --------------------------------------------------------------------- un essai

_M = {}


def preparer(source, repere):
    """Une fois par processus : les lettres, les parts des signes, les chances de poser chaque favori."""
    L = matiere(source)
    W = [w for P in L for x in P for w in x["mots"]]
    debut, fin = Counter(w[0] for w in W), Counter(w[-1] for w in W)
    part, rng = lambda c, G: {x: c[x] / len(W) for x in G}, random.Random("%d familles" % GRAINE)
    signes = sorted(set().union(*W)); rng.shuffle(signes)
    q = dict(ouvre=pose(OUVRE, part(debut, OUVRE), repere["4"]), ferme=pose(FERME, part(fin, FERME), repere["5"]))
    q["paragraphe"] = pose(PARAGRAPHE, part(debut, PARAGRAPHE), repere["7"], 1 - q["ouvre"][0])
    _M.update(L=L, debut=familles(debut, rng), fin=familles(fin, rng), rang={x: i for i, x in enumerate(signes)}, q=q, force1=repere["1"] / 50)


def textes():
    """Chaque texte : une fonction (lettre, hasard) -> mots de ses lignes, et au besoin l'état de chaque mot."""
    signes = lambda force: lambda P, a: ([[ranger_signes(w, a, _M["rang"], force) for w in L["mots"]] for L in P],)
    return dict(
        nul=lambda P, a: (melanger(P, a),),
        plante=lambda P, a: (planter(P, enchainer(melanger(P, a), a, _M["debut"], _M["fin"], FORCE_LIEN), a, _M["q"]),),
        tel=lambda P, a: ([L["mots"] for L in P],), marge=recouper,
        signes=signes(0.0), ranges=signes(_M["force1"]),
        ouvertures=lambda P, a: ([W[:1] for W in melanger(P, a)],), evite=lambda P, a: (eviter(P, melanger(P, a), a, FORCE_EVITE),),
        arret=lambda P, a: (arreter(P, a),))


def copies(g):
    """Pour quatre essais : une copie de chaque lettre, ses comptes, et les habitudes apprises (2 500 lignes, comme l'épreuve)."""
    if _M.get("groupe") == g:
        return _M["copies"]
    L, F, V, T = _M["L"], textes(), {}, {}
    camps = [[k for k in range(len(L)) if camp(L[k]) == c] for c in (0, 1)]

    def liens(nom, c):
        """Dix fois 2 500 lignes du camp c : lettres tirées avec remise, comme dans un bureau de six scribes, et fabriquées à neuf."""
        a, r = random.Random("%d liens %d %s %d" % (GRAINE, g, nom, c)), []
        for _ in range(E.TIRAGES_APPRIS):
            X = []
            while len(X) < E.APPRIS:
                P = L[camps[c][int(a.random() * len(camps[c]))]]
                X += [dict(mots=M) for M in F[nom](P, a)[0]]
            r.append(lier(X))
        return Liens(r)
    for nom in ("nul", "plante", "tel", "marge", "signes", "ranges"):
        a = random.Random("%d copie %d %s" % (GRAINE, g, nom))
        X = [x for k in range(len(L)) for x in placer(L[k], (k, camp(L[k])), 0, k, *F[nom](L[k], a))]
        t = [E.apprendre(E.tirer([x for x in X if x["unite"][1] == c], "%d apprises %d %s %d" % (GRAINE, g, nom, c))) for c in (0, 1)]
        if nom in ("signes", "ranges"):
            V[nom] = {}
            for c in (0, 1):
                P = E.preparer([x for x in X if x["unite"][1] == c])
                V[nom].update(E.par_unite([E.mesurer(dict(P, raccords=[], lignes=[], par=[]), t[1 - c])]))
            continue
        V[nom], T[nom], T[nom + " liens"] = compter(X, t), t, [liens(nom, c) for c in (0, 1)]
        for u, x in raccorder(X, T[nom + " liens"]).items():
            V[nom][u].update(x)
    _M.update(groupe=g, copies=(V, T))
    return V, T


def essai(r):
    L, F, (V, T) = _M["L"], textes(), copies(r // 4)
    plan = tirage(random.Random("%d tirage %d" % (GRAINE, r)), L)
    U = {nom: etaler(x, plan) for nom, x in V.items()}

    def neuf(nom):
        """Règles 3 et 6, dont l'intervalle est large : chaque lettre tirée est fabriquée à neuf."""
        a = random.Random("%d neuf %d %s" % (GRAINE, r, nom))
        return [x for i, (u, k, cote) in enumerate(plan) for x in placer(L[k], u, cote, i, *F[nom](L[k], a))]
    N3, P3 = raccorder(neuf("nul"), T["nul liens"]), raccorder(neuf("arret"), T["tel liens"])
    N6, P6 = compter(neuf("ouvertures"), T["nul"]), compter(neuf("evite"), T["nul"])
    f, lien = lambda C, *mesures: {m: (C, m) for m in mesures}, ("voisins", "retour")
    ligne = ("favori ouvre", "favori ferme", "ferme")
    return intervalles(GRAINE + r, {
        "sans règle": {**f(U["signes"], "ordre"), **f(N3, *lien), **f(N6, "meme"), **f(U["nul"], *ligne, "favori paragraphe")},
        "règles plantées": {**f(U["ranges"], "ordre"), **f(P6, "meme"), **f(U["plante"], "voisins", *ligne, "favori paragraphe")},
        "arrêt planté": f(P3, *lien),
        "livre 2": f(U["tel"], *lien, "meme", *ligne, "favori paragraphe"),
        "recoupé": f(U["marge"], *lien, "meme", *ligne)})


# --------------------------------------------------------------------- le bilan

def controler():
    """Les raccourcis de ce programme donnent-ils les mêmes nombres qu'epreuve.py ? La table du lien, la devinette et l'intervalle."""
    A, B = ([x for P in _M["L"] if camp(P) == c for x in P] for c in (0, 1))
    T = [E.tirer(B, k) for k in range(2)] + [B[:900]]
    vrai, mien = E.par_unite([E.mesurer(dict(paires={}, raccords=E.apparies(A), lignes=[], par=[]), E.apprendre(t)) for t in T]), {}
    Liens([lier(t) for t in T]).compter(A, mien)
    assert all(abs(x - y) < 1e-9 for u in vrai for j in ("voisins", "retour") for x, y in zip(vrai[u][j], mien.get(u, {}).get(j, (0, 0)))), "devinette"
    vues, garde = {(0, u): x for u, x in E.par_unite([E.mesurer(E.preparer(A), E.apprendre(T[0]))]).items()}, E.TIRAGES
    E.TIRAGES = TIRAGES
    b, m = E.bilan(vues, GRAINE), intervalles(GRAINE, {"tel": {m: (vues, m) for m in vues[min(vues)]}})["tel"][0]
    E.TIRAGES = garde
    assert set(m) == set(b) and all(m[k] == {c: b[k][c] for c in ("effet", "ic95")} for k in m), "intervalles"


def resumer(essais, repere):
    """Texte -> règle -> scribe : réponses sur tous les essais, effet moyen, écart-type d'un essai à l'autre, demi-marge moyenne."""
    seconde, r = E.limite_seconde("ferme"), {}      # la seconde mesure de la règle 5, sans signes favoris
    for nom in essais[0]:
        juges = {k: (m, lambda b, k=k: E.juger(k, b, repere)) for k, m in E.REGLES.items() if m in essais[0][nom][0]}
        if "ferme" in essais[0][nom][0]:
            juges["5, seconde mesure"] = "ferme", lambda b: ("retrouvée" if b["ferme"]["ic95"][0] > seconde else
                                                             "non retrouvée" if b["ferme"]["ic95"][1] < seconde else "indécise")
        for k, (m, juge) in juges.items():
            for i, s in enumerate(NOMS):
                X = [e[nom][i] for e in essais]
                Y = [b[m] for b in X]
                r.setdefault(nom, {}).setdefault(k, {})[s] = dict(
                    Counter(juge(b) for b in X), effet=round(statistics.mean(y["effet"] for y in Y), 2),
                    ecart_type=round(statistics.stdev(y["effet"] for y in Y), 2),
                    demi_marge=round(statistics.mean((y["ic95"][1] - y["ic95"][0]) / 2 for y in Y), 2))
    return r


def fabriques(source, repere):
    preparer(source, repere); controler()
    with Pool(initializer=preparer, initargs=(source, repere)) as p:
        essais = p.map(essai, range(ESSAIS), chunksize=4)
    R = resumer(essais, repere)
    for nom, S in R.items():
        print("\n%s, %d essais. Réponses : retrouvée / non retrouvée / indécise ou sans objet, puis effet moyen" % (nom, ESSAIS))
        print("%-20s" % "" + "".join("%20s" % s for s in NOMS))
        for k, x in S.items():
            c = [(b.get("retrouvée", 0), b.get("non retrouvée", 0), b.get("indécise", 0) + b.get("sans objet", 0), b["effet"]) for b in x.values()]
            print("%-20s" % ("règle " + k)[:20] + "".join("%20s" % ("%d/%d/%d  %.1f" % y) for y in c))
    S = [dict(scribe=s, lignes=n, lignes_par_vue=v) for s, n, v in SCRIBES]
    note = "Scribes fabriqués avec des lignes du livre 2. N9 et N8 n'y sont que des noms et des tailles. Aucune ligne des livres fermés."
    E.ranger("ETALONNAGE.json", bureaux_fabriques=dict(note=note, essais=ESSAIS, scribes=S, reponses=R))


# --------------------------------------------------------- habitudes cachées

def ajouter(X, qui, place, signe, part):
    """Ces scribes ouvrent, ou ferment, cette part de leurs lignes par un signe de plus."""
    a, r = random.Random(GRAINE), []
    for L in X:
        M = list(L["mots"])
        if L["main"] in qui and len(M) >= 3 and a.random() < part:
            if place == "ouvre" and L["net0"] and not L["debut"] and M[0]:
                M[0] = (signe,) + M[0]
            if place == "ferme" and L["net1"] and L["retour"] and M[-1]:
                M[-1] += (signe,)
        r.append(dict(L, mots=M))
    return r


def avant_petits_mots(X, part, portee=3):
    """Mêmes mots, même ordre. Quand un petit mot courant en v ou en d est à trois mots au plus de la marge, la ligne est coupée juste avant lui,
    dans cette part des cas."""
    a, X, n = random.Random(GRAINE), [dict(L) for L in X], Counter("".join(w) for L in X for w in E.dedans(L))
    petits = {w for w, k in n.items() if w[0] in "vd" and len(w) <= 4 and k >= 40}
    for A, B in zip(X, X[1:]):
        if A["retour"] and B["suite"]:
            W, c = A["mots"] + B["mots"], len(A["mots"])
            k = [k for k in range(max(3, c - portee), min(len(W) - 3, c + portee) + 1) if W[k] and "".join(W[k]) in petits]
            if k and a.random() < part:
                c = min(k, key=lambda k: abs(k - c))
                A.update(mots=W[:c], net1=True, sur=[True] * (c - 1)); B.update(mots=W[c:], net0=True, sur=[True] * (len(W) - c - 1))
    return X


def eviter_seul(X, main):
    """Ce scribe n'ouvre plus deux lignes de suite par le même signe, tant qu'il lui reste une ligne plus basse avec qui échanger."""
    a, r = random.Random(GRAINE), []
    for P in E.paragraphes(X):
        T = eviter(P, [L["mots"] for L in P], a, 1.0) if {L["main"] for L in P} == {main} else [L["mots"][:1] for L in P]
        r += [dict(L, mots=t + L["mots"][1:]) for L, t in zip(P, T)]
    return r


def cachees(source, repere):
    X, mains = E.nuremberg(source, ("2",)), E.OUVERTS
    S, V, R = X["S"], X["V"], {}
    essais = {
        "livre 2": X,
        "règle 4 : N1 seul ouvre 60 lignes sur 100 par J": dict(S=ajouter(S, {"N1"}, "ouvre", "J", .60)),
        "règle 4 : les quatre coupent la ligne juste avant un petit mot en v ou en d, 35 fois sur 100": dict(S=avant_petits_mots(S, .35)),
        "règle 5 : N7 seul ferme 30 lignes sur 100 par g": dict(S=ajouter(S, {"N7"}, "ferme", "g", .30)),
        "règle 5 : les quatre ferment 12 lignes sur 100 par un trait": dict(S=S, V=ajouter(V, set(mains), "ferme", "=", .12)),
        "règle 6 : N2 seul évite le même signe": dict(S=eviter_seul(S, "N2"))}
    for nom, Y in essais.items():
        B, H = E.lancer(Y, mains, bureau=True), E.habitudes(Y["S"], mains)
        R[nom] = dict(reponses={r: x["réponse"] for r, x in E.verdicts(B["S"], repere).items() if r in "3456"},
                      manque={r: E.conclure(r, B, H, repere, E.BUREAU) for r in "3456"})
        print("\n%s" % nom)
        for r in "3456":
            print("  règle %s  %-16s %s" % (r, R[nom]["reponses"][r], "non, il manque " + " ; ".join(R[nom]["manque"][r]) if R[nom]["manque"][r] else "oui"))
    E.ranger("ETALONNAGE.json", habitudes_cachees=R)


if __name__ == "__main__":
    if sys.argv[1:] == ["--poemes"]:
        poemes(E.limites())
    elif len(sys.argv) == 3 and sys.argv[1] == "--fabriques":
        fabriques(sys.argv[2], E.limites())
    elif len(sys.argv) == 3 and sys.argv[1] == "--cachees":
        cachees(sys.argv[2], E.limites())
    else:
        sys.exit(__doc__)
