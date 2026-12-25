#!/usr/bin/env python3
"""Étude 176. La recette : un scribe imaginaire qui ne connaît que quatre gestes. Combien des onze règles retrouve-t-il ?

La recette a été réglée sur la moitié des feuilles des scribes 1 et 2 (« feuilles d'étude »). Le reste est « fermé » : l'autre moitié, le scribe 3 et,
pour une question, les scribes 4 et 5.
Bibliothèque standard, aucun réseau. ZL et IT sont lues avec le programme de l'étude 163, l'ordre des débuts est noté avec celui de l'étude 174.
    python3 -B recette.py --essais     feuilles d'étude : les nombres de la recette, sa note, et ce que les deux épreuves peuvent voir ; écrit ESSAIS.json
    python3 -B recette.py              feuilles fermées, une fois le protocole publié ; écrit RESULTAT.json
    python3 -B recette.py --page f76r  montre une page écrite par la recette (texte seul)
"""
import json, math, os, random, statistics, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path[:0] = [os.path.join(RACINE, "research", d) for d in ("2026-12-22-regles-des-scribes", "2026-12-25-ordre-des-debuts")]
import regles as R, ordre as O, detail as T                                # noqa: E402

GRAINE, LIVRES, SANS = 176, 100, 40                                         # livres écrits par la recette ; livres écrits sans un des gestes
GRANDES, PETITS = ("p", "t", "k", "f"), ("q", "d", "y", "s")               # grandes lettres du paragraphe ; petits signes de la marge
COURTS, LONGS = {"o", "d", "s", "ch", "sh"}, {"q", "y", "t", "k", "p", "f", "cth", "ckh", "cph", "cfh"}
DYS, MG, PTKF, PF = {"d", "y", "s"}, {"m", "g"}, {"p", "t", "k", "f"}, {"p", "f", "cph", "cfh"}
AGRANDI = {"k": ("p", "f"), "t": ("p", "f"), "ckh": ("cph", "cfh"), "cth": ("cph", "cfh")}
TOUS = "EQMDBP"                                                            # les gestes, un par lettre ; voir la classe Scribe
BROUILLE = dict(zip(("y", "n", "l", "r", "s", "o", "d", "m"), ("n", "l", "r", "y", "o", "d", "m", "s")))
OUI, NON, INDECIS = "oui", "non", "indécis"
net = lambda w: not R.DOUTEUX & set(w)


# ---------------------------------------------------------------- feuilles d'étude et feuilles fermées

def feuilles_d_etude():
    """La moitié des feuilles des scribes 1 et 2, tirée au sort parmi des feuilles de même taille."""
    alea, E = random.Random(176), {}
    for h in "12":
        n = Counter(x["feuille"] for x in R.lire("ZL") if x["main"] == h)
        F = sorted(n); alea.shuffle(F); F.sort(key=lambda f: -n[f])
        E[h] = {f for i, f in enumerate(F) if i % 4 in (0, 3)}
    return E


ETUDE = feuilles_d_etude()


def lignes(nom, h, ferme):
    return [x for x in R.lire(nom) if x["main"] == h and (h in ETUDE and x["feuille"] in ETUDE[h]) != ferme]


# ---------------------------------------------------------------- la recette

def ordinaires(x):
    """Mots de l'intérieur d'une ligne ordinaire, loin d'un dessin : ni premier, ni dernier, ni première ligne de paragraphe."""
    return [] if x["debut"] else [w for i, w in enumerate(x["mots"]) if 0 < i < len(x["mots"]) - 1 and "|" not in x["seps"][i - 1:i + 1] and net(w)]


def largeur(x):
    return sum(map(len, x["mots"])) + len(x["mots"]) - 1


def habitudes(mots):
    """À l'intérieur des mots, le signe b suit-il volontiers le signe a ? Vu sur attendu ; 1 = ni plus ni moins que par hasard."""
    c, f, g = Counter(), Counter(), Counter()
    for w in mots:
        for a, b in zip(w, w[1:]):
            c[a, b] += 1; f[a] += 1; g[b] += 1
    n = sum(f.values())
    return lambda a, b: (c[a, b] + 1) / (f[a] * g[b] / n + 1)


class Scribe:
    """Il a sous les yeux un texte à remplir : pages, lignes, nombre de mots, dessins, paragraphes. Il prend ses mots dans ceux de la même feuille."""

    def __init__(s, modele, nombres, gestes=TOUS, brouille=False):
        s.modele, s.n, s.g = modele, nombres, gestes
        s.petits, stock = defaultdict(Counter), defaultdict(list)
        for x in modele:
            for w in ordinaires(x):
                stock[x["feuille"]].append(w[1:] if w[:2] == ("q", "o") and len(w) > 2 else w)   # le « q » n'est pas dans le stock : c'est un geste
                if len(w) > 1 and w[0] in PETITS:
                    s.petits[w[1]][w[0]] += 1                                       # petits signes habituels devant chaque signe
        tous = [w for v in stock.values() for w in v]
        va = habitudes(tous); s.va, s.stock, s.poids = va, {None: s.ranger(tous)}, {}
        if brouille:                                                       # témoin : un accord tout aussi fort, mais étranger aux habitudes du mot
            s.va = lambda a, b: va(BROUILLE.get(a, a), b)
        s.stock.update({f: s.ranger(v) for f, v in stock.items() if len(v) >= 40})
        pages = defaultdict(list)
        for x in modele:
            if x["retour"]:
                pages[x["page"]].append(largeur(x))
        s.pleine = [x["retour"] or (x["page"] in pages and largeur(x) >= .85 * statistics.median(pages[x["page"]])) for x in modele]

    @staticmethod
    def ranger(mots):
        d = defaultdict(list)
        for w in mots:
            d[w[0]].append(w)
        return dict(d)

    def mot(s, feuille, gauche, alea):
        """Un mot du stock. S'il y a un signe juste à gauche. Geste E : le premier signe du mot le suit comme il le suivrait à l'intérieur d'un mot.
        Geste Q : devant un mot en « o », il glisse ou non un « q », bien plus souvent après « y »."""
        f = feuille if feuille in s.stock else None
        if (f, gauche) not in s.poids:
            s.poids[f, gauche] = [len(v) * (s.va(gauche, a) if gauche and "E" in s.g and not (a == "o" and "Q" in s.g) else 1) for a, v in s.stock[f].items()]
        w = alea.choice(s.stock[f][alea.choices(list(s.stock[f]), s.poids[f, gauche])[0]])
        if gauche and "Q" in s.g and w[0] == "o" and alea.random() < s.n["q après y" if gauche == "y" else "q ailleurs"]:
            w = ("q",) + w
        return w

    def ouvrir(s, feuille, dessus, alea):
        """Geste M : un petit signe devant le premier mot. Geste D : si ce début ne va pas sous le signe du dessus, il prend un autre mot."""
        while True:
            w = s.mot(feuille, None, alea); c = s.petits.get(w[0])
            if c and alea.random() < s.n["petit signe"]:
                w = (alea.choices(list(c), list(c.values()))[0],) + w
            if "D" not in s.g or dessus is None or alea.random() >= s.n["regarde"] or not (w[0] == dessus or w[0] == "q" and dessus in LONGS):
                return w

    def ecrire(s, alea):
        r, avant = [], None
        for x, pleine in zip(s.modele, s.pleine):
            mots, n, f = [], len(x["mots"]), x["feuille"]
            for i in range(n):
                gauche = mots[-1][-1] if i and x["seps"][i - 1] != "|" else None
                if i == 0 and x["debut_net"] and x["debut"] and "P" in s.g:
                    w = s.mot(f, None, alea)
                    if w[0] not in PTKF and alea.random() < s.n["grande lettre"]:
                        w = (alea.choice(GRANDES),) + w
                elif i == 0 and x["debut_net"] and not x["debut"] and "M" in s.g:
                    w = s.ouvrir(f, avant["mots"][0][0] if avant and x["suite"] else None, alea)
                else:
                    w = s.mot(f, gauche, alea)
                if x["debut"] and i and "P" in s.g:
                    w = tuple(alea.choice(AGRANDI[a]) if a in AGRANDI and alea.random() < s.n["agrandit"] else a for a in w)
                if i == n - 1 and i and pleine and "B" in s.g and alea.random() < s.n["m au bout"]:
                    w = s.finir(w)
                mots.append(w)
            avant = dict(x, mots=mots, seps=[a if a == "|" else "." for a in x["seps"]]); r.append(avant)
        return r

    @staticmethod
    def finir(w):
        """`daiin` devient `dam`, `chol` devient `chom`, `chedy` devient `chedam`."""
        v = list(w[:-1])
        while v and v[-1] == "i":
            v.pop()
        return tuple(v if v and v[-1] in ("a", "o") else v + ["a"]) + ("m",)


def regler(par_scribe):
    """Les sept nombres de la recette, comptés sur les feuilles d'étude ; la même valeur pour tous : la moyenne des scribes 1 et 2."""
    N = defaultdict(list)
    for h, L in sorted(par_scribe.items()):
        s = Scribe(L, None); c = defaultdict(lambda: [0, 0])
        mots = [w for d in [s.stock[None]] for v in d.values() for w in v]
        def ajoute(k, vrai):
            c[k][0] += vrai; c[k][1] += 1
        for w in mots:
            ajoute("petit", w[0] in PETITS); ajoute("grande", w[0] in PTKF); ajoute("mg", w[-1] in MG)
        for x, pleine in zip(L, s.pleine):
            a, z = x["mots"][0], x["mots"][-1]
            for u, v, sep in zip(x["mots"], x["mots"][1:], x["seps"]):
                if sep != "|" and net(u) and net(v) and not x["debut"] and (v[0] == "o" or v[:2] == ("q", "o")):
                    ajoute("q après y" if u[-1] == "y" else "q ailleurs", v[0] == "q")
            if pleine and x["fin_nette"] and net(z):
                ajoute("bout", z[-1] in MG)
            if x["debut_net"] and net(a):
                ajoute("tête du paragraphe" if x["debut"] else "tête de ligne", a[0] in (PTKF if x["debut"] else PETITS))
            for w in x["mots"][1:] if x["debut"] else []:
                for g in w:
                    if g in AGRANDI or g in PF:
                        ajoute("première ligne", g in PF)
        p = {k: a / b for k, (a, b) in c.items()}
        en_plus = lambda avec, sans: (p[avec] - p[sans]) / (1 - p[sans])
        court, long_ = q_selon_le_dessus(suites(L))
        N["q après y"].append(p["q après y"]); N["q ailleurs"].append(p["q ailleurs"])
        N["petit signe"].append(en_plus("tête de ligne", "petit")); N["grande lettre"].append(en_plus("tête du paragraphe", "grande"))
        N["m au bout"].append(en_plus("bout", "mg")); N["agrandit"].append(p["première ligne"])
        N["regarde"].append(1 - (somme(R.meme_debut(L), R.part) + (long_[0] / long_[1]) / (court[0] / court[1])) / 2)
    return {k: round(sum(v) / len(v), 3) for k, v in N.items()}, {k: [round(x, 3) for x in v] for k, v in N.items()}


# ---------------------------------------------------------------- mesures

def somme(d, f):
    v = list(d.values())
    return f([sum(x[i] for x in v) for i in range(len(v[0]))]) if v else None


def suites(L, premiere=False):
    """Paragraphes : (feuille, [(premier signe ou None, place)], page), sans leur première ligne, comme dans l'étude 174. « premiere » : avec elle."""
    B = []
    for x in L:
        if B and x["suite"]:
            B[-1].append(x)
        else:
            B.append([x])
    r = []
    for b in B:
        s = [(x["mots"][0][0] if x["debut_net"] and x["mots"][0][0] not in R.DOUTEUX else None, (min(i, 3), min(len(b) - 1 - i, 2)))
             for i, x in enumerate(b)][0 if premiere else 1:]
        if len(s) > 1:
            r.append((b[0]["feuille"], s, b[0]["page"]))
    return r


def q_selon_le_dessus(S, sans_q=False):
    """Lignes ouvertes par « q », lignes en tout : sous un signe court, puis sous un signe long."""
    c, l = [0, 0], [0, 0]
    for _, s, _ in S:
        for (u, _), (v, _) in zip(s, s[1:]):
            if u and v and not (sans_q and u == "q"):
                z = c if u in COURTS else l if u in LONGS else [0, 0]
                z[1] += 1; z[0] += v == "q"
    return c, l


def apprendre(L):
    """Ce qu'il faut savoir d'autres pages pour noter un texte : ordre des signes, raccords, sens des débuts."""
    return R.table_ordre(L), R.table_jonction(L), O.apprendre([(f, s) for f, s, _ in suites(L)])


def noter(L, tables):
    """Force de chaque règle ; 0 = la règle n'existe pas. La règle 10 est à part. La règle 3 garde le raccord brut d'une ligne à la suivante."""
    ordre, raccord, sens = tables
    F = O.noter([(f, s) for f, s, _ in suites(L)], sens)
    c, l = q_selon_le_dessus(suites(L))
    r = {"1": somme(R.ordre(L, ordre), R.part) - .5, "2": somme(R.deux_choix(R.jonctions(L), raccord), R.part) - .5,
         "3": somme(R.deux_choix(R.retours(L), raccord), R.part) - .5, "4": somme(R.debut_de_ligne(L, DYS), R.ecart),
         "5": somme(R.fin_de_ligne(L, MG, "milieu"), R.ecart), "6": 1 - somme(R.meme_debut(L), R.part), "7": somme(R.debut_de_paragraphe(L, PTKF), R.ecart),
         "8": somme(R.premiere_ligne(L, PF), R.ecart), "9": somme(R.fin_de_ligne(L, MG, "cloture"), R.ecart),
         "11": sum(x[0] for x in F.values()) / sum(x[1] for x in F.values()),
         "q après y": somme(R.apres(R.jonctions(L), {"y"}, {"q"}), R.ecart), "premier mot plus long": somme(R.longueur(L, "premier"), R.ecart),
         "dernier mot plus court": -somme(R.longueur(L, "dernier"), R.ecart), "q sous un signe court": c[0] / c[1], "q sous un signe long": l[0] / l[1]}
    return r


def legendes(h, nombres=None):
    """Règle 10 : part des légendes d'un mot qui commencent par « o », par « q », moins la même part dans les paragraphes de la même page."""
    toutes = [x for x in R.lire("ZL") if x["main"] == h]
    leg, mots, _, _ = T.pres_des_dessins("ZL", toutes)
    page, r, alea = T.par_page(mots), {}, random.Random("légendes" + h)
    leg = [x for x in leg if x[2] == h and x[0] in page]
    s = Scribe(toutes, nombres) if nombres else None
    for g in ("o", "q"):
        a = sum(sum(s.mot(f, None, alea)[0] == g for _ in range(LIVRES)) / LIVRES if s else w[0] == g for _, f, _, w in leg) / len(leg)
        b = sum(sum(w[0] == g for w in page[p]) / len(page[p]) for p, *_ in leg) / len(leg)
        r["10, " + g] = a - b
    return r, len(leg), len({x[1] for x in leg})


# ---------------------------------------------------------------- épreuve A : les habitudes du mot passent-elles par-dessus le blanc ?

def table_interne(L):
    """La même table que R.table_jonction, mais comptée entre deux signes voisins À L'INTÉRIEUR des mots."""
    c, f, g = Counter(), Counter(), Counter()
    for x in L:
        for w in x["mots"]:
            if net(w):
                for a, b in zip(w, w[1:]):
                    c[a, b] += 1; f[a] += 1; g[b] += 1
    return c, f, g, sum(f.values())


def passage(juge, apprend, connus=()):
    """Par feuille : [retrouvés avec les habitudes du mot, essais, retrouvés avec les vrais raccords, essais].
    « connus » : on laisse de côté deux mots voisins qui, collés, font un mot connu, comme `or aiin` et `oraiin`."""
    vus = [j for j in R.jonctions(juge) if not connus or j[0]["mots"][j[1]] + j[0]["mots"][j[1] + 1] not in connus]
    a, b = (R.deux_choix(vus, t) for t in (table_interne(apprend), R.table_jonction(apprend)))
    return {f: a[f] + b[f] for f in a}


def part_du_lien(t):
    x, y = t[0] / t[1] - .5, t[2] / t[3] - .5
    return x / y if y > 0 else None


def juger_A(par_scribe):
    """Les feuilles des trois scribes ensemble. Oui : au moins la moitié du lien, et sûrement plus du quart. Non : sûrement moins de la moitié."""
    F = {(h, f): v for h, d in par_scribe.items() for f, v in d.items()}
    p, ic = somme(F, part_du_lien), R.intervalle(F, part_du_lien, GRAINE)
    return dict(part=round(p, 3), ic95=[round(x, 3) for x in ic] if ic else None,
                reponse=INDECIS if ic is None else OUI if p >= .5 and ic[0] > .25 else NON if ic[1] < .5 else INDECIS)


# ---------------------------------------------------------------- épreuve B : « q » en tête de ligne, sous un signe court ou long

def loi(pages, cible):
    """Chance exacte de voir 0, 1, 2… lignes en « q » sous un signe long, si les « q » de chaque page tombent au hasard sur ses lignes, l'un après
    l'autre. « cible » : chance d'une ligne sous un signe long, quand celle d'une ligne sous un signe court vaut 1."""
    total = [1.0]
    for v in pages:
        longs, courts, p = sum(l for l, _ in v), sum(not l for l, _ in v), [1.0]
        for k in range(sum(q for _, q in v)):
            n = [0.0] * (len(p) + 1)
            for j, x in enumerate(p):
                a, b = cible * max(longs - j, 0), max(courts - (k - j), 0)
                if x and a + b:
                    n[j + 1] += x * a / (a + b); n[j] += x * b / (a + b)
            p = n
        t = [0.0] * (len(total) + len(p) - 1)
        for i, x in enumerate(total):
            for j, y in enumerate(p):
                t[i + j] += x * y
        total = t
    return total


def juger_B(S, sans_q=True):
    """Le hasard : les débuts du dessous sont redistribués dans la page. « sans_q » : on laisse de côté les lignes placées sous un « q », car on
    savait déjà que « q » y revient peu (règle 6).
    Oui : rare par hasard, et au moins deux fois moins de « q » sous un signe long. Non : sûrement plus de la moitié."""
    P = defaultdict(list)
    for _, s, page in S:
        for (u, _), (v, _) in zip(s, s[1:]):
            if u and v and not (sans_q and u == "q") and u in COURTS | LONGS:
                P[page].append((u in LONGS, v == "q"))
    P = [v for _, v in sorted(P.items())]
    n = [sum(l for v in P for l, _ in v), sum(not l for v in P for l, _ in v)]
    vus = [sum(q for v in P for l, q in v if l), sum(q for v in P for l, q in v if not l)]
    r = dict(sous_long=[vus[0], n[0]], sous_court=[vus[1], n[1]], rapport=None, reponse=INDECIS)
    if n[0] and n[1] and sum(vus):
        r["rapport"] = x = round((vus[0] / n[0]) / (vus[1] / n[1]), 3) if vus[1] else None
        a, b = math.fsum(loi(P, 1)[:vus[0] + 1]), math.fsum(loi(P, .5)[vus[0]:])
        r["hasard_du_oui"], r["hasard_du_non"] = round(a, 5), round(b, 5)
        r["reponse"] = OUI if a <= .05 and x is not None and x <= .5 else NON if b <= .05 else INDECIS
    return r


def tirer_B(S, taille, monde, alea):
    """Un petit livre fait de pages d'étude tirées au sort. « vrai » : telles quelles. « rien » : les débuts du dessous sont redistribués dans la page.
    « règle 6 » : de même, mais jamais « q » sous « q »."""
    P = defaultdict(list)
    for f, s, page in S:
        P[page].append((f, s))
    r, n, k = [], 0, 0
    while n < taille:
        page = alea.choice(sorted(P)); k += 1
        for f, s in P[page]:
            s = s[:taille - n + 1] if n < taille else []
            r.append((f, s, "%s %d" % (page, k))); n += len(O.passages(s))
    if monde == "vrai":
        return r
    paires = defaultdict(list)
    for f, s, page in r:
        for (u, _), (v, _) in zip(s, s[1:]):
            if u and v:
                paires[page].append([u, v])
    for v in paires.values():
        libres = [x for x in v if monde == "rien" or x[0] != "q"]
        bas = [x[1] for x in libres]; alea.shuffle(bas)
        for x, b in zip(libres, bas):
            x[1] = b
    return [(page, [(x[0], (1, 1)), (x[1], (1, 1))], page) for page, v in paires.items() for x in v]


# ---------------------------------------------------------------- calculs

TAILLES = {"scribes 4 et 5": (98, True), "scribe 3": (607, False)}          # couples de lignes, comptés sans lire un signe ; avec la première ligne ou non
MONDES = {"vrai": "comme chez les scribes 1 et 2", "rien": "sans la règle", "règle 6": "seulement : jamais « q » sous « q »"}
VARIANTES = {"tous les gestes": TOUS, "sans E": "QMDBP", "sans Q": "EMDBP", "sans M": "EQBP", "sans D": "EQMBP", "sans B": "EQMDP", "sans P": "EQMDB"}
_D = {}


def preparer(d):
    """Chaque processus apprend lui-même les tables : sur un Mac, elles ne passent pas de l'un à l'autre."""
    _D.update(d); _D["scribe"] = {}; _D["tables"] = {h: apprendre(L) for h, L in d["apprend"].items()}


def un_livre(tache):
    """Un texte écrit par la recette sur les pages d'un scribe, puis noté."""
    h, nom, k = tache
    if (h, nom) not in _D["scribe"]:
        _D["scribe"][h, nom] = Scribe(_D["pages"][h], _D["nombres"], VARIANTES[nom])
    return h, nom, noter(_D["scribe"][h, nom].ecrire(random.Random("%d %s %s %d" % (GRAINE, h, nom, k))), _D["tables"][h])


def un_temoin_A(tache):
    """L'épreuve A sur des livres écrits par la recette : l'accord suit les habitudes du mot, ou d'autres habitudes tout aussi fortes."""
    brouille, k = tache; alea = random.Random("%d A %s %d" % (GRAINE, brouille, k))
    r = {}
    for h, L in _D["pages"].items():
        r[h] = croiser(Scribe(L, _D["nombres"], "EMDBP", brouille).ecrire(alea))
    return brouille, juger_A(r)["reponse"]


def un_temoin_B(tache):
    nom, monde, k = tache; alea = random.Random("%d B %s %s %d" % (GRAINE, nom, monde, k))
    taille, premiere = TAILLES[nom]
    return nom, monde, juger_B(tirer_B(_D["suites"][premiere]["12"[k % 2]], taille, monde, alea))["reponse"]


def croiser(L, connus=()):
    """Épreuve A pour un scribe dont on n'a qu'un lot de feuilles : chaque feuille est jugée avec les habitudes de toutes les autres."""
    r = {}
    for f in sorted({x["feuille"] for x in L}):
        r.update(passage([x for x in L if x["feuille"] == f], [x for x in L if x["feuille"] != f], connus))
    return r


def detailler_A(A):
    vrais = lambda t: t[2] / t[3]
    un = lambda h, d: {**juger_A({h: d}), "habitudes du mot": round(somme(d, R.part), 4), "vrais raccords": round(somme(d, vrais), 4),
                       "essais": sum(v[1] for v in d.values())}
    return {**juger_A(A), "par scribe": {h: un(h, d) for h, d in A.items()}}


def detailler_B(L):
    """Lignes ordinaires seules, puis avec le couple première ligne, deuxième ligne ; chaque fois sans puis avec les lignes placées sous un « q »."""
    noms = {False: "lignes ordinaires", True: "avec la première ligne"}
    return {noms[p] + ("" if sans_q else ", lignes sous « q » comprises"): juger_B(suites(L, p), sans_q=sans_q) for p in noms for sans_q in (True, False)}


def noter_la_recette(p, pages):
    v = defaultdict(list)
    taches = [(h, nom, k) for h in sorted(pages) for nom in VARIANTES for k in range(LIVRES if nom == "tous les gestes" else SANS)]
    for h, nom, r in p.imap_unordered(un_livre, taches, chunksize=10):
        v[h, nom].append(r)
    moyenne = lambda x: {k: round(sum(sorted(r[k] for r in x)) / len(x), 4) for k in x[0]}
    return {h: {"manuscrit": {k: round(x, 4) for k, x in noter(pages[h], _D["tables"][h]).items()}, **{nom: moyenne(v[h, nom]) for nom in VARIANTES}}
            for h in sorted(pages)}


def verdict(regle, m, r):
    """Ce que la recette fait d'une règle : m dans le manuscrit, r dans la recette (deux dictionnaires de forces)."""
    if regle == "3":
        return "retrouvée" if verdict("2", m, r) == "retrouvée" and abs(r["3"]) <= .03 else "ratée"
    if m[regle] <= .02:
        return "contredite" if r[regle] > .05 else "absente des deux"
    x = r[regle] / m[regle]
    return "ratée" if x <= .1 else "trop faible" if x < .5 else "retrouvée" if x <= 2 else "trop forte"


def bilan_10(nombres):
    r = {}
    for h in "12":
        m, n, f = legendes(h); q, _, _ = legendes(h, nombres)
        r[h] = {"légendes": n, "feuilles": f, "manuscrit": {k: round(v, 3) for k, v in m.items()}, "recette": {k: round(v, 3) for k, v in q.items()}}
    return r


def verdicts(regles):
    return {h: {k: verdict(k, x["manuscrit"], x["tous les gestes"]) for k in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "11")} for h, x in regles.items()}


def vrais_textes():
    """L'épreuve A sur de vrais textes : prose latine, poème latin, poème italien. Une page sur deux apprend, l'autre juge, puis l'inverse."""
    sys.path.insert(1, os.path.join(RACINE, "research", "2026-12-25-scribes-de-nuremberg"))
    import comparer as C, etalonnage as E
    en_lignes = lambda P: C.assembler([(i, "f%d" % i, [(k == 0, [tuple(m) for m in v if m]) for k, v in enumerate(V)]) for i, V in enumerate(P)])
    r = {}
    for nom, L in (("Pline, prose latine", C.pline()), ("Macer, poème latin", en_lignes(E.macer())), ("Divine Comédie, vers", en_lignes(E.dante()))):
        g = {f: i % 2 for i, f in enumerate(sorted({x["feuille"] for x in L}))}
        F = {}
        for m in (0, 1):
            F.update(passage([x for x in L if g[x["feuille"]] == m], [x for x in L if g[x["feuille"]] != m]))
        r[nom] = {"habitudes du mot": round(somme(F, R.part), 3), "vrais raccords": round(somme(F, lambda t: t[2] / t[3]), 3),
                  "part": round(somme(F, part_du_lien), 3)}
    return r


def essais():
    E = {n: {h: lignes(n, h, False) for h in "12"} for n in ("ZL", "IT")}
    nombres, detail = regler(E["ZL"])
    S = {premiere: {h: suites(E["ZL"][h], premiere) for h in "12"} for premiere in (False, True)}
    d = dict(pages=E["ZL"], nombres=nombres, apprend={"1": E["ZL"]["2"], "2": E["ZL"]["1"]}, suites=S)
    preparer(d)
    r = {"feuilles d'étude": {h: sorted(ETUDE[h]) for h in "12"}, "nombres": nombres, "nombres, scribe 1 puis scribe 2": detail}
    with Pool(initializer=preparer, initargs=(d,)) as p:
        r["règles"] = noter_la_recette(p, E["ZL"])
        a = Counter(p.imap_unordered(un_temoin_A, [(b, k) for b in (False, True) for k in range(LIVRES)], chunksize=5))
        b = Counter(p.imap_unordered(un_temoin_B, [(t, m, k) for t in TAILLES for m in MONDES for k in range(200)], chunksize=10))
    r["verdicts"] = verdicts(r["règles"])
    r["épreuve A, feuilles d'étude"] = {n: detailler_A({h: croiser(E[n][h]) for h in "12"}) for n in E}
    r["épreuve A, vrais textes"] = vrais_textes()
    r["épreuve A, livres écrits par la recette, sur %d" % LIVRES] = {
        nom: {y: a[x, y] for y in (OUI, NON, INDECIS)} for x, nom in ((False, "accord selon les habitudes du mot"), (True, "accord étranger à ces habitudes"))}
    r["épreuve B, feuilles d'étude"] = {n: {h: detailler_B(E[n][h]) for h in "12"} for n in E}
    r["épreuve B, petits livres, sur 200"] = {"%s, %s" % (t, MONDES[m]): {y: b[t, m, y] for y in (OUI, NON, INDECIS)} for t in TAILLES for m in MONDES}
    return r


def accord(deux):
    """La réponse n'est donnée que si ZL et IT disent la même chose."""
    return deux[0]["reponse"] if deux[0]["reponse"] == deux[1]["reponse"] else INDECIS


def epreuve():
    with open(os.path.join(ICI, "ESSAIS.json"), encoding="utf-8") as f:
        nombres = json.load(f)["nombres"]                                  # figés avec le protocole
    E = {n: {h: lignes(n, h, False) for h in "12"} for n in ("ZL", "IT")}
    F = {n: {h: lignes(n, h, True) for h in "123"} for n in ("ZL", "IT")}
    r = {}
    d = dict(pages=F["ZL"], nombres=nombres, apprend={"1": E["ZL"]["2"], "2": E["ZL"]["1"], "3": E["ZL"]["1"] + E["ZL"]["2"]})
    preparer(d)
    for n in F:
        connus = {w for x in R.lire(n) for w in x["mots"]}
        for nom, k in (("", ()), (", sans les mots qui se collent", connus)):
            r["épreuve A, " + n + nom] = detailler_A({"1": passage(F[n]["1"], E[n]["1"], k), "2": passage(F[n]["2"], E[n]["2"], k), "3": croiser(F[n]["3"], k)})
        quatre, cinq = lignes(n, "4", True), lignes(n, "5", True)
        r["épreuve B, " + n] = {"scribes 4 et 5": detailler_B(quatre + cinq), "scribe 3": detailler_B(F[n]["3"]), "scribe 4": detailler_B(quatre),
                                "scribe 5": detailler_B(cinq), "scribe 1, déjà vu": detailler_B(F[n]["1"]), "scribe 2, déjà vu": detailler_B(F[n]["2"])}
    r["réponses"] = {"A": accord([r["épreuve A, " + n] for n in F]),
                     "B, scribes 4 et 5": accord([r["épreuve B, " + n]["scribes 4 et 5"]["avec la première ligne"] for n in F]),
                     "B, scribe 3": accord([r["épreuve B, " + n]["scribe 3"]["lignes ordinaires"] for n in F])}
    with Pool(initializer=preparer, initargs=(d,)) as p:
        r["règles"] = noter_la_recette(p, F["ZL"])
    r["règle 10"] = bilan_10(nombres)
    r["verdicts"] = verdicts(r["règles"])
    for h, x in r["règle 10"].items():
        r["verdicts"][h]["10"] = verdict("o", {"o": x["manuscrit"]["10, o"]}, {"o": x["recette"]["10, o"]})
    return r


def ranger(nom, r):
    with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")


if __name__ == "__main__":
    if "--page" in sys.argv:
        page = sys.argv[sys.argv.index("--page") + 1]
        with open(os.path.join(ICI, "ESSAIS.json"), encoding="utf-8") as f:
            nombres = json.load(f)["nombres"]
        h = next(x["main"] for x in R.lire("ZL") if x["page"] == page)
        for x in Scribe([x for x in R.lire("ZL") if x["main"] == h], nombres).ecrire(random.Random(GRAINE)):
            if x["page"] == page:
                print(("\n" if x["debut"] else "") + "".join("".join(w) + ("   " if s == "|" else " ") for w, s in zip(x["mots"], x["seps"] + [""])))
    elif "--essais" in sys.argv:
        ranger("ESSAIS.json", essais())
    else:
        r = epreuve(); ranger("RESULTAT.json", r); print(r["réponses"])
