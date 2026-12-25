#!/usr/bin/env python3
"""Étude 171. À chaque ligne, le scribe repart-il de zéro ?

Deux habitudes, vues à l'intérieur des lignes. Pour k ou t, il répète souvent sa dernière lettre. Pour ch ou sh, son goût dure quelques mots.
Le programme mesure quelle part de ces habitudes passe au début de la ligne suivante : 0, il repart de zéro ; 1, le bout de ligne ne change rien.

Bibliothèque standard, aucun réseau. Lit les transcriptions ZL et IT avec le programme de l'étude 163.
    python3 -B ligne.py --essais    cas dont on connaît la réponse ; aucune fin de ligne n'y est comparée à la ligne suivante ; écrit ESSAIS.json
    python3 -B ligne.py             l'épreuve, une fois le protocole publié ; écrit RESULTAT.json
"""
import json, math, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles as R                                                         # lecture des lignes, des scribes et des feuilles

# choix : première lettre, seconde lettre, signes qui interdisent de se prononcer, et « seule la dernière lettre compte »
CHOIX = {"k ou t": (("k", "ckh"), ("t", "cth"), ("p", "f", "cph", "cfh"), True), "ch ou sh": (("ch",), ("sh",), (), False)}
SCRIBES, GROUPES = "123", {"1, 2 et 3": "123", "1": "1", "2": "2", "3": "3"}
CLASSES = {"proches": (1, 3), "éloignés": (4, 7)}                          # écart en mots entre deux porteurs ; chaque classe a son propre étalon
PORTEE, BORD = 7, 3                                                        # écart le plus grand ; coupures à 3 mots au moins des bords
AUTOUR, AUTOUR_DEDANS = (-3, -2, -1, 2, 3), (-3, -2, 2, 3)                 # lignes de comparaison ; au bord, la vraie suite est +1
TIRAGES, GRAINE, MOITIE = 10000, 20261225, .5
REPART, CONTINUE, INDECIS, SANS, OPPOSES = "il repart", "il continue", "indécis", "sans objet", "pas de réponse commune"
AUTRE, VOISINES = "il prend plutôt l'autre lettre", "il continue, ou deux lignes voisines se ressemblent"
DESSUS, BOUT_A_BOUT = "comparé à la seule ligne du dessus", "deux lignes qui se suivent, d'un bout à l'autre"
SANS_DEUX = "hasard pris sans les lignes à deux rangs"                     # en vers rimés, ces lignes-là se ressemblent plus que les autres


# ---------------------------------------------------------------- les porteurs

def etat(w, choix):
    """0 ou 1 : la lettre choisie ; None : ce mot n'a pas à choisir ; « x » : on ne peut pas se prononcer."""
    a, b, bloque, _ = CHOIX[choix]
    if set(w) & R.DOUTEUX or set(w) & set(bloque):
        return "x"
    n = sum(s in a or s in b for s in w)
    return None if n == 0 else "x" if n > 1 else int(any(s in b for s in w))


def reste(w):
    """Le mot sans sa lettre, pour repérer deux mots identiques à cette lettre près."""
    return tuple("·" if s in ("k", "t", "ch", "sh") else "c·h" if s in ("ckh", "cth") else s for s in w)


class Texte:
    """Les porteurs d'un choix, numérotés. Les lettres sont à part : on peut les remplacer par des lettres fabriquées."""
    def __init__(self, nom, choix):
        self.dernier, self.lettres, self.lieu, self.mot, self.lignes, self.page = CHOIX[choix][3], [], [], [], [], {}
        rang = Counter()
        for L in R.lire(nom):
            if L["main"] not in SCRIBES:
                continue
            e = [etat(w, choix) for w in L["mots"]]
            if L["debut"]:
                e[0] = "x"                                                 # le premier mot du paragraphe suit la règle 7
            r, s = rang[L["page"]], []
            rang[L["page"]] += 1
            for i, x in enumerate(e):
                if x in (0, 1):
                    s.append(len(self.lettres))
                    self.lettres.append(x)
                    self.lieu.append((L["page"], r, i, len(e), L["main"]))
                    self.mot.append(L["mots"][i])
                else:
                    s.append(x)
            l = dict(page=L["page"], r=r, suite=s, main=L["main"], feuille=L["feuille"], debut=L["debut"], retour=L["retour"], seps=L["seps"])
            self.lignes.append(l)
            self.page[L["page"], r] = l

    def voisine(self, l, d):
        m = self.page.get((l["page"], l["r"] + d))
        return m if m and m["main"] == l["main"] else None

    def cote(self, l, c, sens):
        """Porteurs avant (-1) ou après (1) la coupure c : [(numéro, mots entre lui et la coupure)]. Pour k ou t, le plus proche seulement."""
        r, s = [], l["suite"]
        for k in range(min(PORTEE, c if sens < 0 else len(s) - c)):
            x = s[c - 1 - k if sens < 0 else c + k]
            if x not in (None, "x"):
                r.append((x, k))
            if self.dernier and x is not None:
                break
        return r


def couples(G, D):
    """Porteurs de part et d'autre d'une coupure : [(avant, après, écart en mots)]. Deux mots côte à côte ont un écart de 1."""
    return [(x, y, a + b + 1) for x, a in G for y, b in D if a + b < PORTEE]


def bords(T, autour=AUTOUR, pas=1):
    """Fin d'une ligne et début de la ligne « pas » plus bas : (scribe, feuille, couples, couples de comparaison). Aucune lettre n'est lue ici.
    Fins de paragraphe et débuts de paragraphe sont toujours écartés."""
    fin = {id(l): T.cote(l, len(l["suite"]), -1) if l["retour"] else [] for l in T.lignes}
    debut, r = {id(l): [] if l["debut"] else T.cote(l, 0, 1) for l in T.lignes}, []
    for l in T.lignes:
        n = T.voisine(l, pas)
        P = couples(fin[id(l)], debut[id(n)]) if n else []
        if P:
            Q = []
            for d in autour:
                m, o = T.voisine(l, d), T.voisine(l, pas - d)
                Q += [couples(fin[id(l)], debut[id(m)])] if m else []
                Q += [couples(fin[id(o)], debut[id(n)])] if o else []
            ajouter(r, l, P, Q)
    return r


def ajouter(r, l, P, Q):
    Q = [q for q in Q if q]
    if P and Q:
        r.append((l["main"], l["feuille"], P, Q))


def coupure(c, n, k):
    """La même place, dans une ligne de k mots."""
    return min(max(int(c / n * k + .5), BORD), k - BORD)


def dedans(T, ou="milieu"):
    """La même chose autour des coupures à l'intérieur des lignes : au milieu, à un ou deux mots du début ou de la fin, ou sur un dessin."""
    r = []
    for l in T.lignes:
        n = len(l["suite"])
        places = {"milieu": (BORD, n - BORD + 1), "dessin": (1, n), "début": (1, min(3, n)), "fin": (max(1, n - 2), n)}
        for c in range(*places[ou]):
            if (l["seps"][c - 1] == "|") != (ou == "dessin"):
                continue
            G, D, Q = T.cote(l, c, -1), T.cote(l, c, 1), []
            for d in AUTOUR_DEDANS:
                m = T.voisine(l, d)
                if m and len(m["suite"]) >= 2 * BORD:
                    N = len(m["suite"])
                    k = c if ou == "début" else N - n + c if ou == "fin" else coupure(c, n, N)
                    Q += [couples(G, T.cote(m, k, 1)), couples(T.cote(m, k, -1), D)]
            ajouter(r, l, couples(G, D), Q)
    return r


def entieres(T, pas):
    """Deux lignes comparées d'un bout à l'autre (pas = 0 : la ligne avec elle-même)."""
    r, X = [], {id(l): [x for x in l["suite"] if x not in (None, "x")] for l in T.lignes}
    tous = lambda l, m: [(x, y, 1) for x in X[id(l)] for y in X[id(m)] if x != y]
    for l in T.lignes:
        n = T.voisine(l, pas)
        if n and (pas != 1 or l["retour"]):
            Q = [tous(o, m) for o in ((l, n) if pas else (l,)) for m in (T.voisine(o, d) for d in AUTOUR_DEDANS) if m]
            ajouter(r, l, tous(l, n), Q)
    return r


def filtrer(cas, garde):
    r = []
    for m, f, P, Q in cas:
        ajouter(r, {"main": m, "feuille": f}, [c for c in P if garde(*c)], [[c for c in q if garde(*c)] for q in Q])
    return r


# ---------------------------------------------------------------- l'habitude, et la part qui passe

def compter(cas, choix, V, ferme=False):
    """((choix, classe), scribe, feuille) → [couples de même lettre, même lettre attendue, couples]. ferme : les lettres des vrais couples ne sont pas
    comparées ; on fait comme s'ils suivaient le hasard."""
    S = defaultdict(lambda: [0.0, 0.0, 0])
    for m, f, P, Q in cas:
        for classe, (a, b) in CLASSES.items():
            p = [(x, y) for x, y, e in P if a <= e <= b]
            q = [z for z in ([V[x] == V[y] for x, y, e in q if a <= e <= b] for q in Q) if z] if p else ()
            if q:
                s, attendu = S[(choix, classe), m, f], len(p) * sum(sum(z) / len(z) for z in q) / len(q)
                s[0] += attendu if ferme else sum(V[x] == V[y] for x, y in p)
                s[1] += attendu
                s[2] += len(p)
    return dict(S)


def habitude(t):
    """Part des cas où la lettre semble reprise sans nouveau choix : 0 au hasard, 1 si elle l'est toujours."""
    return (t[0] - t[1]) / (t[2] - t[1]) if t[2] > t[1] else None


def somme(L):
    return [sum(z) for z in zip(*L)] or [0.0, 0.0, 0]


def mesure(B, D, scribes, graine, tirages=TIRAGES):
    """B : comptes au bout des lignes ; D : comptes à l'intérieur. Marges : on retire au sort des feuilles entières, chez chaque scribe."""
    groupes, F = sorted({k[0] for S in (B, D) for k in S}), {m: sorted({k[2] for S in (B, D) for k in S if k[1] == m}) for m in scribes}
    vide = (0.0, 0.0, 0)
    X = {m: [[S.get((c, m, f), vide)[i] for c in groupes for S in (B, D) for i in range(3)] for f in F[m]] for m in scribes}

    def valeurs(T):
        """(part qui passe, habitude au bout, habitude à l'intérieur) ; l'intérieur est ramené au même mélange de scribes, de choix et d'écarts"""
        gagne = attendu = place = 0.0
        for i in range(0, 6 * len(groupes), 6):
            for m in scribes:
                b, h = T[m][i:i + 3], habitude(T[m][i + 3:i + 6])
                if h is not None and b[2]:
                    gagne += b[0] - b[1]
                    attendu += (b[2] - b[1]) * h
                    place += b[2] - b[1]
        return (gagne / attendu if attendu > 0 else None, gagne / place, attendu / place) if place else None

    r = {"couples": sum(v[2] for k, v in B.items() if k[1] in scribes), "feuilles": len({k[1:] for k in B if k[1] in scribes})}
    v = valeurs({m: somme(X[m]) for m in scribes if X[m]}) if all(X.values()) else None
    if not v:
        return dict(r, réponse=SANS)
    r["part qui passe"], r["au bout des lignes"], r["à l'intérieur"] = v
    alea = random.Random(graine)
    T = [valeurs({m: somme(alea.choices(X[m], k=len(X[m]))) for m in scribes}) for _ in range(tirages)]
    marge = lambda L: [L[int(.025 * len(L))], L[min(len(L) - 1, int(.975 * len(L)))]] if L else None
    r["marge à l'intérieur"] = marge(sorted(t[2] for t in T if t))
    r["marge au bout des lignes"] = marge(sorted(t[1] for t in T if t))
    r["marge"] = marge(sorted(t[0] for t in T if t and t[0] is not None))
    r["réponse"] = lire(r)
    return r


def lire(r):
    if not r["marge"] or r["marge à l'intérieur"][0] <= 0:
        return SANS                                                        # pas d'habitude sûre à l'intérieur : rien ne peut passer
    bas, haut = r["marge"]
    return AUTRE if haut < 0 else CONTINUE if bas > 0 and r["part qui passe"] >= MOITIE else REPART if haut < MOITIE else INDECIS


def accord(reponses):
    """Ce que ZL et IT disent tous les deux. « Il repart » et « il prend plutôt l'autre lettre » ont un point commun : l'habitude ne passe pas."""
    r = set(reponses)
    return r.pop() if len(r) == 1 else REPART if r == {REPART, AUTRE} else INDECIS


def conclure(dit, dessus):
    """La réponse de l'étude. Il n'y en a pas si l'ensemble, un scribe ou une habitude dit « il continue » et un autre le contraire.
    dessus : l'habitude passe-t-elle encore si l'on compare à la seule ligne du dessus ? Sinon, deux lignes voisines se ressemblent peut-être."""
    r = dit["1, 2 et 3"]
    for k in (tuple(SCRIBES), tuple(CHOIX)):
        avis = {dit[g] for g in k} | {r}
        if CONTINUE in avis and avis & {REPART, AUTRE}:
            return OPPOSES
    return VOISINES if r == CONTINUE and not dessus else r


def positive(m):
    return bool(m.get("marge")) and m["marge"][0] > 0


# ---------------------------------------------------------------- les essais : des livres fabriqués

def place(i, n):
    return "1er" if i == 0 else "2e" if i == 1 else "dernier" if i == n - 1 else "avant-dernier" if i == n - 2 else "tiers %d" % (3 * (i - 2) // (n - 4))


def selon_la_place(T):
    """Pour chaque porteur, la part de la seconde lettre à cette place de la ligne, chez ce scribe."""
    n = defaultdict(lambda: [1, 2])
    for v, (_, _, i, k, m) in zip(T.lettres, T.lieu):
        n[m, place(i, k)][0] += v
        n[m, place(i, k)][1] += 1
    return [n[m, place(i, k)][0] / n[m, place(i, k)][1] for _, _, i, k, m in T.lieu]


def penchant(T, fort):
    """Le penchant de chaque porteur pour la seconde lettre : sa place, son scribe, la tendance des lignes proches (sauf les 3 mots de chaque bord)"""
    p, milieu, pente, sortie = selon_la_place(T), defaultdict(list), {}, []
    for v, q, (page, r, i, k, m) in zip(T.lettres, p, T.lieu):
        if BORD <= i < k - BORD:
            milieu[page].append((r, v, q))
    for q, (page, r, i, k, m) in zip(p, T.lieu):
        if (page, r) not in pente:
            g = [(math.exp(-((o - r) / 4) ** 2 / 2), v, q) for o, v, q in milieu[page]]
            pente[page, r] = sum(w * (v - z) for w, v, z in g) / (sum(w * z * (1 - z) for w, v, z in g) + 1.5)
        sortie.append(math.log(q / (1 - q)) + fort * pente[page, r])
    return sortie


# vérité : part des bouts de ligne où rien ne change, pour k ou t, puis pour ch ou sh (un nombre, ou un nombre par scribe) ; force de la tendance
# de la page ; ressemblance de deux lignes voisines (négative : la nouvelle ligne prend le goût contraire)
REPARTIR, CONTINUER = "il repart toujours de zéro", "le bout de ligne ne change jamais rien"
VERITES = {REPARTIR: (0, 0, 1, 0), "rien ne change une fois sur quatre": (.25, .25, 1, 0), "rien ne change une fois sur deux": (.5, .5, 1, 0),
           "rien ne change trois fois sur quatre": (.75, .75, 1, 0), CONTINUER: (1, 1, 1, 0),
           "il continue pour k ou t, il repart pour ch ou sh": (1, 0, 1, 0), "il repart pour k ou t, il continue pour ch ou sh": (0, 1, 1, 0),
           "seul le scribe 1 continue": ({"1": 1}, {"1": 1}, 1, 0), "seul le scribe 2 continue": ({"2": 1}, {"2": 1}, 1, 0),
           "seul le scribe 3 continue": ({"3": 1}, {"3": 1}, 1, 0), "il repart, et la tendance de la page est deux fois plus forte": (0, 0, 2, 0),
           "il repart, mais deux lignes voisines se ressemblent un peu": (0, 0, 1, .4),
           "il repart, mais deux lignes voisines se ressemblent beaucoup": (0, 0, 1, .7),
           "la nouvelle ligne prend le goût contraire": (0, 0, 1, -.7)}
OUTILS, ENTIERES = {}, {}


def outils(nom):
    if nom not in OUTILS:
        OUTILS[nom] = {}
        for c in CHOIX:
            T = Texte(nom, c)
            D = dedans(T)
            S = compter(D, c, T.lettres)
            force, n = {m: habitude(somme(v for k, v in S.items() if k[1:2] == (m,) and k[0][1] == "proches")) for m in SCRIBES}, defaultdict(list)
            for v, (_, _, _, _, m) in zip(T.lettres, T.lieu):
                n[m].append(v)
            hasard = {m: sum(v) * (len(v) - sum(v)) / len(v) ** 2 for m, v in n.items()}
            OUTILS[nom][c] = T, bords(T), bords(T, (-1,)), D, {f: penchant(T, f) for f in (1, 2)}, force, hasard
    return OUTILS[nom]


def fabriquer(T, p, force, hasard, garde, proches, alea):
    """Les mots et les places du manuscrit ; seules les lettres sont tirées au sort. Chaque ligne a son goût ; pour k ou t, il compte pour
    trois dixièmes de l'habitude, et la reprise de la dernière lettre pour le reste. garde : part des bouts de ligne où rien ne change."""
    V, gout, avant, garde = [None] * len(p), 0.0, None, garde if isinstance(garde, dict) else dict.fromkeys(SCRIBES, garde)
    for l in T.lignes:
        f, s = force[l["main"]], l["suite"]
        ecart, reprise = (math.sqrt(.3 * f / hasard[l["main"]]), .7 * f) if T.dernier else (math.sqrt(f / hasard[l["main"]]), 0)
        suite = l["r"] > 0 and alea.random() < garde.get(l["main"], 0)
        change = alea.randint(1, max(1, len(s) - 1)) if suite else 0       # si rien ne change au bout de la ligne, le goût change plus loin
        if not suite:
            avant = None
        for i, x in enumerate(s):
            if i == change:
                gout = proches * gout + math.sqrt(1 - proches ** 2) * alea.gauss(0, ecart) if l["r"] else alea.gauss(0, ecart)
            if x == "x":
                avant = None
            elif x is not None:
                V[x] = V[avant] if avant is not None and alea.random() < reprise else int(alea.random() < 1 / (1 + math.exp(-p[x] - gout)))
                avant = x
    return V


def essai(tache):
    """Des livres dont on connaît la vérité : les mesures de chaque groupe, et celle qui compare à la seule ligne du dessus."""
    nom, vrai, fois, graine = tache
    alea, r = random.Random("%s %s %s" % (GRAINE + graine, nom, vrai)), []
    kt, chsh, fort, proches = VERITES[vrai]
    for i in range(fois):
        B, H, D = {}, {}, {}
        for (c, (T, b, h, d, p, force, hasard)), garde in zip(outils(nom).items(), (kt, chsh)):
            V = fabriquer(T, p[fort], force, hasard, garde, proches, alea)
            for S, cas in ((B, b), (H, h), (D, d)):
                S.update(compter(cas, c, V))
        r.append(({g: mesure(b, d, s, i, 200) for g, (b, d, s) in decoupes(B, D).items()}, mesure(H, D, SCRIBES, i, 200)))
    return r


def bout_a_bout(tache):
    """La mesure « d'un bout à l'autre » n'a pas les mêmes repères que les autres : ce qu'elle donne si rien ne passe, et si rien ne change."""
    nom, vrai, fois, graine = tache
    alea, r = random.Random("%s %s %s bout à bout" % (GRAINE + graine, nom, vrai)), []
    if nom not in ENTIERES:
        ENTIERES[nom] = {c: [entieres(o[0], pas) for pas in (1, 0)] for c, o in outils(nom).items()}
    for i in range(fois):
        B, D = {}, {}
        for (c, (T, _, _, _, p, force, hasard)), garde in zip(outils(nom).items(), VERITES[vrai]):
            V = fabriquer(T, p[1], force, hasard, garde, 0, alea)
            for S, cas in zip((B, D), ENTIERES[nom][c]):
                S.update(compter(cas, c, V))
        r.append(mesure(B, D, SCRIBES, i, 2)["part qui passe"])
    return r


def decoupes(B, D):
    """Les réponses que l'étude donne : tout ensemble, chaque scribe, chaque habitude."""
    r = {g: (B, D, s) for g, s in GROUPES.items()}
    r.update((c, (seulement(B, c), seulement(D, c), SCRIBES)) for c in CHOIX)
    return r


def seulement(S, quoi):
    """Les comptes d'un seul choix, ou d'une seule classe d'écart."""
    return {k: v for k, v in S.items() if quoi in k[0]}


def vraies_lettres(tache):
    """Réponse connue, avec les vraies lettres. « loin » : deux lignes qui ne se suivent pas, à une distance de 4 à 12 lignes, vers le haut ou le bas.
    « coupée » : une coupure au hasard dans chaque ligne, traitée comme un bout de ligne. « début », « fin » : à un ou deux mots du bord.
    « dessin » : les mots séparés par un dessin."""
    nom, quoi, n = tache
    B, D, alea = {}, {}, random.Random("%s %s %s" % tache)
    for c in CHOIX:
        T = Texte(nom, c)
        d = dedans(T)
        if quoi == "loin":
            b = bords(T, (n - 2, n - 1, n + 1, n + 2), n)
        elif quoi == "coupée":
            par = defaultdict(list)
            for k in d:
                par[T.lieu[k[2][0][0]][:2]].append(k)
            b = [alea.choice(k) for k in par.values()]
        else:
            b = dedans(T, quoi)
        B.update(compter(b, c, T.lettres))
        D.update(compter(d, c, T.lettres))
    return {g: mesure(b, d, s, GRAINE, {"coupée": 200, "dessin": TIRAGES}.get(quoi, 2000)) for g, (b, d, s) in decoupes(B, D).items()}


def deja_su(nom):
    """Ce que l'on sait avant l'épreuve : l'habitude à l'intérieur des lignes, et ce que chaque choix pèse au bout des lignes. Là, on compte les couples
    sans comparer leurs lettres, et le hasard ne vient que des lignes à deux ou trois rangs."""
    B, D = {}, {}
    for c in CHOIX:
        T = Texte(nom, c)
        B.update(compter(bords(T, AUTOUR_DEDANS), c, T.lettres, True))
        D.update(compter(dedans(T), c, T.lettres))
    groupes = dict(decoupes(B, D), **{"%s, scribe %s" % (c, m): (seulement(B, c), seulement(D, c), m) for c in CHOIX for m in SCRIBES})
    r = {g: {k: v for k, v in mesure(b, d, s, GRAINE).items() if k in ("à l'intérieur", "marge à l'intérieur")} for g, (b, d, s) in groupes.items()}
    poids = {c: 0.0 for c in CHOIX}
    for c, e in {k[0] for k in B}:
        for m in SCRIBES:
            b, d = (somme(v for k, v in S.items() if k[:2] == ((c, e), m)) for S in (B, D))
            poids[c] += habitude(d) * (b[2] - b[1])
    return {"habitude à l'intérieur des lignes": r, "poids de ch ou sh face à k ou t": poids["ch ou sh"] / poids["k ou t"]}


def distances(nom):
    """À l'intérieur des lignes : l'habitude entre un porteur et le suivant, le deuxième, etc. C'est ainsi qu'on a vu que les deux habitudes diffèrent."""
    r = {}
    for c in CHOIX:
        T = Texte(nom, c)
        S = defaultdict(lambda: [0.0, 0.0, 0])
        X = {id(l): [(i / len(l["suite"]), x) for i, x in enumerate(l["suite"]) if x not in (None, "x")] for l in T.lignes}

        def pres(m, u):
            """Le porteur de la ligne m le plus proche de la place u."""
            o = min(X[id(m)], key=lambda z: abs(z[0] - u), default=(9, None))
            return o[1] if abs(o[0] - u) < .15 else None
        for l in T.lignes:
            P, V = X[id(l)], [m for m in (T.voisine(l, d) for d in AUTOUR_DEDANS) if m]
            for i, (u, x) in enumerate(P):
                for j, (v, y) in enumerate(P[i + 1:i + 6], 1):
                    q = [T.lettres[x] == T.lettres[o] for o in (pres(m, v) for m in V) if o is not None]
                    q += [T.lettres[y] == T.lettres[o] for o in (pres(m, u) for m in V) if o is not None]
                    if q:
                        for k in ("%d" % j,) + (("2 à 5",) if j > 1 else ()):
                            s = S[k]
                            s[0] += T.lettres[x] == T.lettres[y]
                            s[1] += sum(q) / len(q)
                            s[2] += 1
        r[c] = {k: {"couples": s[2], "même lettre": s[0] / s[2], "attendu": s[1] / s[2], "habitude": habitude(s)} for k, s in S.items()}
    return r


def gouts(nom):
    """Deux mots d'une même page ont-ils la même lettre plus que ne le veut leur place ? 0 : hasard ; 1 : toujours. Dans la même ligne, ou dans deux
    lignes éloignées ; jamais dans deux lignes qui se suivent."""
    r, ECARTS = {}, {"même ligne": (0,), "2 ou 3 lignes plus loin": (2, 3), "4 à 7": range(4, 8), "8 à 14": range(8, 15)}
    for c in CHOIX:
        T, S, F = Texte(nom, c), {}, defaultdict(lambda: {k: [0.0, 0.0] for k in ECARTS})
        p = selon_la_place(T)
        for l in T.lignes:
            z = [(T.lettres[x] - p[x], math.sqrt(p[x] * (1 - p[x]))) for x in l["suite"] if x not in (None, "x")]
            S[id(l)] = [sum(e for e, _ in z), sum(w for _, w in z), sum(e * e for e, _ in z), sum(w * w for _, w in z)]
        for l in T.lignes:
            e, w, e2, w2 = S[id(l)]
            for k, D in ECARTS.items():
                for d in D:
                    m = T.voisine(l, d)
                    if m:
                        t = F[l["main"], l["feuille"]][k]
                        t[0] += e * S[id(m)][0] if d else e * e - e2
                        t[1] += w * S[id(m)][1] if d else w * w - w2

        def valeur(L):
            v = {k: sum(f[k][0] for f in L) / sum(f[k][1] for f in L) for k in ECARTS}
            fond = v["8 à 14"]
            return v, (v["2 ou 3 lignes plus loin"] - fond) / (v["même ligne"] - fond)
        L, alea = list(F.values()), random.Random(GRAINE)
        t = sorted(valeur(alea.choices(L, k=len(L)))[1] for _ in range(2000))
        v, reste_t_il = valeur(L)
        r[c] = dict(v, **{"part du goût de la ligne, 2 ou 3 lignes plus loin": reste_t_il, "marge": [t[50], t[1950]]})
    return r


def en_une(tache):
    quoi, a = tache
    return tache, {"essai": essai, "bout à bout": bout_a_bout, "vraies": vraies_lettres, "distances": distances, "goûts": gouts,
                   "déjà su": deja_su}[quoi](a)


def essais(coeurs):
    noms, r = list(R.FICHIERS), {"coupures": {}, "couples et habitude": {}, "habitude selon le rang": {}, "livres fabriqués": {}, "vraies lettres": {}}
    r[BOUT_A_BOUT], r["goût commun à deux lignes qui ne se suivent pas"], r["déjà su"] = {}, {}, {}
    AU_BORD = {"début": "coupure à un ou deux mots du début", "fin": "coupure à un ou deux mots de la fin", "dessin": "par-dessus un dessin"}
    taches = [(quoi, nom) for quoi in ("distances", "goûts", "déjà su") for nom in noms]
    taches += [("vraies", (nom, quoi, 0)) for nom in noms for quoi in AU_BORD]
    taches += [("vraies", (nom, "loin", n)) for nom in noms for n in range(-12, 13) if abs(n) > 3]
    taches += [("vraies", (nom, "coupée", n)) for nom in noms for n in range(20)]
    taches += [("essai", (nom, vrai, 5, g)) for vrai in VERITES for nom in noms for g in range(10)]
    taches += [("bout à bout", (nom, vrai, 5, g)) for vrai in (REPARTIR, CONTINUER) for nom in noms for g in range(4)]
    N, W, F, E = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(dict)), defaultdict(Counter), defaultdict(list)
    with Pool(coeurs) as p:
        for (quoi, a), v in p.imap_unordered(en_une, taches):
            if quoi == "distances":
                r["habitude selon le rang"][a] = v
            elif quoi == "goûts":
                r["goût commun à deux lignes qui ne se suivent pas"][a] = v
            elif quoi == "déjà su":
                r["déjà su"][a] = v
            elif quoi == "vraies" and a[1] in AU_BORD:
                r["vraies lettres"].setdefault(AU_BORD[a[1]], {})[a[0]] = v
            elif quoi == "vraies":
                for g in v:
                    W[a[1], a[0]][g][a[2]] = v[g]
            elif quoi == "bout à bout":
                E[a[1]] += v
            else:
                for m, h in v:
                    for g in m:
                        N[a[1]][g].append(m[g])
                    F[a[1]][conclure({g: x["réponse"] for g, x in m.items()}, positive(h))] += 1
    for nom in noms:
        for c in CHOIX:
            T = Texte(nom, c)
            b, d = bords(T), dedans(T)
            r["coupures"].setdefault(nom, {})[c] = {
                g: {"bouts de ligne": sum(k[0] in s for k in b), "à l'intérieur": sum(k[0] in s for k in d)} for g, s in GROUPES.items()}
            B, D = compter(b, c, [0] * len(T.lettres)), compter(d, c, T.lettres)    # au bout des lignes : des lettres toutes pareilles, pour compter
            for e in CLASSES:
                for m in SCRIBES:
                    t = somme(v for k, v in D.items() if k[0][1] == e and k[1] == m)
                    r["couples et habitude"].setdefault(nom, {})["%s, %s, scribe %s" % (c, e, m)] = {
                        "couples au bout des lignes": somme(v for k, v in B.items() if k[0][1] == e and k[1] == m)[2],
                        "couples à l'intérieur": t[2], "même lettre": t[0] / t[2], "attendu": t[1] / t[2], "habitude": habitude(t)}

    def bilan(L):
        v, h = (sorted(m[k] for m in L if m.get(k) is not None) for k in ("part qui passe", "à l'intérieur"))
        return dict(Counter(m["réponse"] for m in L), fois=len(L), médiane=v[len(v) // 2], étendue=[v[int(.16 * len(v))], v[int(.84 * len(v))]],
                    **{"habitude à l'intérieur, médiane": h[len(h) // 2]})
    for vrai, G in N.items():
        r["livres fabriqués"][vrai] = dict({g: bilan(L) for g, L in G.items()}, **{"réponse de l'étude": dict(F[vrai])})
    for vrai, L in E.items():
        L.sort()
        r[BOUT_A_BOUT][vrai] = {"fois": len(L), "médiane": L[len(L) // 2], "étendue": [L[int(.16 * len(L))], L[int(.84 * len(L))]]}
    for quoi, k in (("loin", "deux lignes qui ne se suivent pas"), ("coupée", "lignes coupées par nous")):
        W2 = {nom: W[quoi, nom] for nom in noms}
        r["vraies lettres"][k] = {nom: {g: bilan(L.values()) for g, L in G.items()} for nom, G in W2.items()}
        dit = [{g: accord(W2[nom][g][n]["réponse"] for nom in noms) for g in W2[noms[0]]} for n in W2[noms[0]]["1, 2 et 3"]]
        r["vraies lettres"][k]["même réponse dans ZL et IT"] = dict(
            {g: dict(Counter(d[g] for d in dit)) for g in dit[0]}, **{"réponse de l'étude": dict(Counter(conclure(d, True) for d in dit))})
        r["vraies lettres"][k]["couples"] = {nom: sorted(m["couples"] for m in G["1, 2 et 3"].values()) for nom, G in W2.items()}
    return r


# ---------------------------------------------------------------- l'épreuve

def une(tache):
    cle, B, D, s, tirages = tache
    return cle, mesure(B, D, s, GRAINE, tirages)


def epreuve(coeurs):
    taches, noms, M = [], list(R.FICHIERS), {}
    for nom in noms:
        T = {c: Texte(nom, c) for c in CHOIX}

        def tout(f):
            r = {}
            for c in CHOIX:
                r.update(compter(f(T[c]), c, T[c].lettres))
            return r
        B, D, H = tout(bords), tout(dedans), tout(lambda T: bords(T, (-1,)))
        for g, (b, d, s) in decoupes(B, D).items():
            taches.append((("réponses", g, nom), b, d, s, TIRAGES))
        for c in CHOIX:
            for m in SCRIBES:
                taches.append((("en plus", "%s, scribe %s" % (c, m), nom), seulement(B, c), seulement(D, c), m, TIRAGES))
        autres = lambda T: lambda x, y, e: reste(T.mot[x]) != reste(T.mot[y])
        V = {"mots différents": (tout(lambda T: filtrer(bords(T), autres(T))), tout(lambda T: filtrer(dedans(T), autres(T)))),
             DESSUS: (H, D), "par-dessus un dessin": (tout(lambda T: dedans(T, "dessin")), D), SANS_DEUX: (tout(lambda T: bords(T, (-3, -1, 3))), D),
             BOUT_A_BOUT: (tout(lambda T: entieres(T, 1)), tout(lambda T: entieres(T, 0)))}
        V.update(("porteurs " + e, (seulement(B, e), seulement(D, e))) for e in CLASSES)
        for quoi, (b, d) in V.items():
            for g, (b, d, s) in decoupes(b, d).items():
                if g in ("1, 2 et 3",) + tuple(CHOIX):
                    taches.append((("en plus", quoi if g not in CHOIX else quoi + ", " + g, nom), b, d, s, TIRAGES))
        for f in sorted({k[1:] for k in B}):                                # sans la feuille f de ce scribe : toute l'étude est refaite
            b, d, h = ({k: v for k, v in S.items() if k[1:] != f} for S in (B, D, H))
            for g, (b, d, s) in dict(decoupes(b, d), **{DESSUS: (h, d, SCRIBES)}).items():
                taches.append((("sans une feuille", (f, g), nom), b, d, s, TIRAGES // 5))
    with Pool(coeurs) as p:
        for (partie, quoi, nom), m in p.imap_unordered(une, taches, chunksize=2):
            M.setdefault(partie, {}).setdefault(quoi, {})[nom] = m
    entier, S = dict(M["réponses"], **{DESSUS: M["en plus"][DESSUS]}), M["sans une feuille"]

    def reponses(m):
        dit = {g: accord(m[g][nom]["réponse"] for nom in noms) for g in M["réponses"]}
        return conclure(dit, all(positive(m[DESSUS][nom]) for nom in noms)), dit
    reponse, dit = reponses(entier)
    sans = Counter(reponses({g: dict(m, **S[f, g]) for g, m in entier.items()})[0] for f in {f for f, _ in S})
    for quoi, m in M["en plus"].items():
        for v in m.values() if quoi.startswith(BOUT_A_BOUT) else ():
            del v["réponse"]                                               # les limites 0 et 0,5 n'ont pas de sens pour cette mesure
    return {"réponse": reponse, "réponses": dit, "mesures": M["réponses"], "en plus": M["en plus"], "sans une feuille": dict(sans)}


def ranger(o):
    if isinstance(o, dict):
        return {str(k): ranger(o[k]) for k in sorted(o, key=str)}
    if isinstance(o, (list, tuple)):
        return [ranger(x) for x in o]
    return round(o, 4) if isinstance(o, float) else o


def main():
    a = sys.argv[1:]
    if a not in ([], ["--essais"]):
        sys.exit(__doc__)
    coeurs = min(4, os.cpu_count() or 1)
    nom, r = ("ESSAIS.json", essais(coeurs)) if a else ("RESULTAT.json", epreuve(coeurs))
    with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
        json.dump(ranger(r), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(nom, "écrit")


if __name__ == "__main__":
    main()
