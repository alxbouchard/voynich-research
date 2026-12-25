#!/usr/bin/env python3
"""Étude 171 · second programme, écrit d'après METHODS.md sans lire ligne.py, temoins.py ni regles.py.
  python3 -B recompte.py --essais   ce qu'ESSAIS.json mesure à l'intérieur des lignes et entre deux lignes qui ne se suivent pas. Les couples de deux
                                    lignes qui se suivent sont seulement comptés, sans leurs lettres. Le programme s'arrête s'il est sur le point de
                                    comparer les lettres de deux lignes voisines. Ne sont pas refaits : les livres fabriqués, les coupures tirées
                                    dans chaque ligne et ce qui passe entre deux lignes éloignées.
  python3 -B recompte.py            tout RESULTAT.json. Sans ce fichier à côté du programme, rien n'est calculé.
Les nombres sans tirage au sort doivent être égaux à 0,0001 près. Les marges viennent de tirages propres à ce programme : la borne basse publiée
doit tomber entre mes centiles 1,5 et 3,5, la borne haute entre 96,5 et 98,5. L'écart permis est de 2 centiles au lieu de 1 là où l'autre programme
a fait 2 000 tirages au lieu de 10 000 : « sans une feuille », les coupures près des bords de la ligne et la ressemblance de deux lignes.
« Au bord » : la réponse publiée n'est pas la mienne, mais la limite (0 ou 0,5) tombe entre ces mêmes centiles. D'autres tirages suffisent alors à
changer la réponse. Ce n'est pas un vrai écart. Quand j'ai plusieurs réponses possibles, une barre « / » les sépare, la mienne d'abord.
Code de sortie : 1 s'il y a un vrai écart, 0 s'il n'y en a pas, 2 s'il n'y avait rien à comparer.
Racine du dépôt : la variable DEPOT, sinon deux dossiers au-dessus de celui de ce programme. Bibliothèque standard, aucun réseau.
"""
import json, os, random, re, sys, time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from math import sqrt
from multiprocessing import Pool
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = Path(os.environ.get("DEPOT") or ICI.parent.parent)
ESSAIS = sys.argv[1:] == ["--essais"]
FICHIERS = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
SIGNE = re.compile(r"c[tkpf]h|[cs]h|.")                                    # un signe : cth ckh cph cfh ch sh, sinon une seule lettre
KT, CS = "k ou t", "ch ou sh"
CHOIX = {KT: ({"k": 0, "ckh": 0, "t": 1, "cth": 1}, {"p", "f", "cph", "cfh"}), CS: ({"ch": 0, "sh": 1}, set())}   # les lettres ; ce qui bloque
CLASSES = ("proches", "éloignés")                                          # de 1 à 3 mots d'écart, de 4 à 7
MARQUES = {"k": "1", "t": "1", "ch": "1", "sh": "1", "ckh": "2", "cth": "2"}
REPART, CONTINUE, INDECIS, SANS_OBJET = "il repart", "il continue", "indécis", "sans objet"
AUTRE, AUCUNE, OU_VOISINES = "il prend plutôt l'autre lettre", "pas de réponse commune", "il continue, ou deux lignes voisines se ressemblent"
MARGES, INTERIEUR = ("marge", "marge au bout des lignes", "marge à l'intérieur"), ("à l'intérieur", "marge à l'intérieur")
GOUT, ECARTS = "goût commun à deux lignes qui ne se suivent pas", {"2 ou 3 lignes plus loin": (2, 3), "4 à 7": range(4, 8), "8 à 14": range(8, 15)}
# Un groupe additionne des choix, des classes et des scribes.
TOUT = "1, 2 et 3"
GROUPES = {"1": (CHOIX, CLASSES, "1"), "2": (CHOIX, CLASSES, "2"), "3": (CHOIX, CLASSES, "3"),
           TOUT: (CHOIX, CLASSES, "123"), KT: ([KT], CLASSES, "123"), CS: ([CS], CLASSES, "123")}
CHEZ = {"%s, scribe %s" % (c, h): ([c], CLASSES, h) for c in CHOIX for h in "123"}   # chaque choix de chaque scribe
# Le hasard vient des lignes d places plus loin : ALENTOURS à l'intérieur des lignes, et au bout des lignes selon la sorte de coupure.
ALENTOURS = (-3, -2, 2, 3)
DISTANCES = {"bouts": (-3, -2, -1, 2, 3), "dessus": (-1,), "sans deux rangs": (-3, -1, 3), "loin": ALENTOURS}
# Un jeu : les coupures où l'on regarde ce qui passe, celles qui donnent l'habitude, et si les deux mots d'un couple doivent être différents.
DESSUS, DESSIN, ENTIERES = "comparé à la seule ligne du dessus", "par-dessus un dessin", "deux lignes qui se suivent, d'un bout à l'autre"
JEUX = {"principal": ("bouts", "dedans", False), "mots différents": ("bouts", "dedans", True), DESSUS: ("dessus", "dedans", False),
        "hasard pris sans les lignes à deux rangs": ("sans deux rangs", "dedans", False), DESSIN: ("dessins", "dedans", False),
        ENTIERES: ("entières", "elle-même", False)}
# Les coupures à l'intérieur des lignes que les essais refont : leur nom dans ESSAIS.json, et l'écart de centiles permis.
CONNUES = {"début": ("coupure à un ou deux mots du début", 2), "fin": ("coupure à un ou deux mots de la fin", 2), "dessins": (DESSIN, 1)}


# ---------------------------------------------------------------- lecture
class Ligne:
    """Une ligne de paragraphe. « page » est la liste des lignes de sa page, « rang » sa place dans cette liste."""

    def __init__(self, page, numero, main, feuille, texte):
        self.page, self.rang, self.numero, self.main, self.feuille = page, len(page), numero, main, feuille
        self.ouvre, self.ferme = "<%>" in texte, "<$>" in texte            # début et fin de paragraphe
        texte = re.sub(r"@\d+;", "*", re.sub(r"<[-~]>", "|", texte))       # un dessin sépare deux mots ; un signe rare est illisible
        texte = re.sub(r"<[^>]*>|[{}'\s]", "", texte)
        texte = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", texte)              # la première lecture de [a:b]
        morceaux = re.split(r"([.,|])", texte)
        self.mots, self.blancs = [SIGNE.findall(m) for m in morceaux[::2]], morceaux[1::2]
        self.marques = [[MARQUES.get(s, s) for s in m] for m in self.mots]  # deux mots sont « différents » s'ils le restent ainsi

    def voisine(self, d):
        """La ligne d places plus loin dans la page, si la même main l'a écrite."""
        i = self.rang + d
        return self.page[i] if 0 <= i < len(self.page) and self.page[i].main == self.main else None

    def suivie(self):
        """La ligne d'après porte-t-elle le numéro suivant, dans le même paragraphe ?"""
        s = self.voisine(1)
        return s is not None and s.numero == self.numero + 1 and not self.ferme and not s.ouvre


@lru_cache(None)
def lire(edition):
    """Les lignes de paragraphe (P0) écrites par les mains 1, 2 et 3."""
    lignes, page, main, feuille = [], [], None, None
    for brut in (DEPOT / "voynich_20261028" / "data" / FICHIERS[edition]).read_text(encoding="utf-8").split("\n"):
        balise = re.match(r"<([^>]+)>\s*(.*)", brut)
        if not balise:
            continue
        nom, texte = balise.groups()
        if "." not in nom:                                                 # en-tête de page : cahier, feuille pliée, main
            entete = dict(re.findall(r"\$(\w)=([^\s>]+)", texte))
            page, main, feuille = [], entete.get("H"), (entete.get("Q"), entete.get("B"))
            continue
        texte = re.sub(r"<!.*?>", "", texte)                               # remarques des transcripteurs
        main = (re.findall(r"<@H=(\w)>", texte) or [main])[-1]             # la main peut changer au milieu de la page
        numero, genre = re.fullmatch(r"[^.]+\.(\d+),.(\w+)", nom).groups()
        if genre == "P0" and main in ("1", "2", "3"):
            page.append(Ligne(page, int(numero), main, feuille, texte))
            lignes.append(page[-1])
    return lignes


# ---------------------------------------------------------------- porteurs, coupures et couples
@lru_cache(None)
def porteurs(l, choix):
    """Pour chaque mot de la ligne : sa lettre (0 ou 1) s'il est porteur, « bloque », ou None s'il est vide."""
    (lettres, bloquants), sortie = CHOIX[choix], []
    for i, mot in enumerate(l.mots):
        vues = [lettres[s] for s in mot if s in lettres]
        bloque = len(vues) > 1 or bloquants.intersection(mot) or "*" in mot or "?" in mot or (i == 0 and l.ouvre)
        sortie.append("bloque" if bloque else vues[0] if vues else None)
    return sortie


@lru_cache(None)
def cote(l, coupe, sens, choix):
    """Les porteurs qui comptent avant (sens -1) ou après (sens 1) la coupure placée après « coupe » mots : (mots entre les deux, lettre, mot marqué).
    Pour k ou t, seul compte le premier mot qui n'est pas vide. Sans coupure (None), tous les porteurs de la ligne comptent, à distance 0."""
    p = porteurs(l, choix)
    if coupe is None:
        return [(0, x, m) for x, m in zip(p, l.marques) if x in (0, 1)]
    suite = list(zip(p, l.marques))
    suite = [(i, x, m) for i, (x, m) in enumerate(suite[:coupe][::-1] if sens < 0 else suite[coupe:]) if x is not None]
    return [(i, x, m) for i, x, m in (suite[:1] if choix == KT else suite) if x != "bloque"]


def garder(l, o):
    """Avant la publication, les lettres de deux lignes voisines ne se comparent pas."""
    if ESSAIS and abs(l.rang - o.rang) == 1:
        raise RuntimeError("Arrêt : les lettres de deux lignes voisines allaient être comparées avant la publication.")


def compter(a, b, choix, differents, lettres):
    """Couples entre ce qui précède la coupure a et ce qui suit la coupure b : [couples, même lettre], pour les proches puis pour les éloignés.
    Sans « lettres », les couples sont seulement comptés."""
    if lettres:
        garder(a[0], b[0])
    total, avant, apres = [[0, 0], [0, 0]], cote(*a, -1, choix), cote(*b, 1, choix)
    for (i, x, m), (j, y, n) in combinations(avant, 2) if a == b and a[1] is None else product(avant, apres):
        if i + j < 7 and not (differents and m == n):                      # i + j + 1 mots d'écart
            classe = total[i + j > 2]
            classe[0] += 1
            classe[1] += lettres and x == y
    return total


def coupures(l, sorte):
    """Les coupures d'une sorte dans la ligne l. Chacune : ses deux côtés, puis les comparaisons. Un côté est (ligne, mots avant la coupure)."""
    n, s = len(l.mots), l.voisine(1)
    autour = [o for o in map(l.voisine, ALENTOURS) if o]
    if sorte in DISTANCES and l.suivie():
        comparaisons = []
        for d in DISTANCES[sorte]:
            debut, fin = l.voisine(d), s.voisine(-d)
            comparaisons += [((l, n), (debut, 0))] if debut and not debut.ouvre else []
            comparaisons += [((fin, len(fin.mots)), (s, 0))] if fin and fin.suivie() else []
        yield ((l, n), (s, 0)), comparaisons
    elif sorte == "elle-même":
        yield ((l, None), (l, None)), [((l, None), (o, None)) for o in autour]
    elif sorte == "entières" and l.suivie():
        autour_de_s = [o for o in map(s.voisine, ALENTOURS) if o]
        yield ((l, None), (s, None)), [((l, None), (o, None)) for o in autour] + [((s, None), (o, None)) for o in autour_de_s]
    for c in {"dedans": range(3, n - 2), "dessins": range(1, n), "début": range(1, min(n, 3)), "fin": range(max(1, n - 2), n)}.get(sorte, ()):
        if (l.blancs[c - 1] == "|") == (sorte == "dessins"):
            comparaisons = []
            for o in autour:
                m = len(o.mots)
                if m >= 6:                                                 # au même endroit : à la même part de la ligne, ou à autant de mots du bord
                    k = c if sorte == "début" else m - (n - c) if sorte == "fin" else min(max(int(c / n * m + 0.5), 3), m - 3)
                    comparaisons += [((l, c), (o, k)), ((o, k), (l, c))]
            yield ((l, c), (l, c)), comparaisons


def relever(edition, sorte, differents=False, lettres=(True, True)):
    """table[choix, classe, scribe][feuille] = [couples, même lettre, attendu]. Puis, par choix et par scribe, combien de coupures ont au moins
    un couple et au moins une comparaison, les deux classes mêlées. « lettres » : lit-on celles du vrai couple, et celles des comparaisons ?"""
    table, nombre = {(c, k, h): {} for c in CHOIX for k in CLASSES for h in "123"}, Counter()
    for l in lire(edition):
        for (a, b), comparaisons in coupures(l, sorte):
            for choix in CHOIX:
                vrai = compter(a, b, choix, differents, lettres[0])
                autres = [compter(*x, choix, differents, lettres[1]) for x in comparaisons]
                nombre[choix, l.main] += any(n for n, _ in vrai) and any(n for x in autres for n, _ in x)
                for i, classe in enumerate(CLASSES):
                    couples, memes = vrai[i]
                    parts = [x[i][1] / x[i][0] for x in autres if x[i][0]]
                    if couples and parts:
                        somme = table[choix, classe, l.main].setdefault(l.feuille, [0, 0, 0.0])
                        for j, v in enumerate((couples, memes, couples * sum(parts) / len(parts))):
                            somme[j] += v
    return table, nombre


def selon_le_rang(edition):
    """total[choix, j] = [couples, même lettre, attendu] pour un porteur et le j-ième après lui dans la même ligne. Dans chaque ligne des alentours,
    on prend le porteur le plus proche de la place du second, comparé au premier, et l'inverse. Place : mots avant lui / mots de la ligne."""
    total = defaultdict(lambda: [0, 0, 0.0])
    for l, choix in product(lire(edition), CHOIX):
        lignes = [l] + [o for o in map(l.voisine, ALENTOURS) if o]
        for o in lignes:
            garder(l, o)
        ici, *autour = [[(i / len(o.mots), x) for i, x in enumerate(porteurs(o, choix)) if x in (0, 1)] for o in lignes]
        for i, (p, x) in enumerate(ici):
            for j, (q, y) in enumerate(ici[i + 1:i + 6], 1):
                pareils = []
                for o, (place, lettre) in product(filter(None, autour), ((q, x), (p, y))):
                    ou, autre = min(o, key=lambda z: abs(z[0] - place))    # à égalité, le plus à gauche
                    pareils += [autre == lettre] if abs(ou - place) < 0.15 else []
                for rang in (str(j), "2 à 5")[:1 + (j > 1)] if pareils else ():
                    for k, v in enumerate((1, x == y, sum(pareils) / len(pareils))):
                        total[choix, rang][k] += v
    return total


def ressembler(edition, choix):
    """À quel point une ligne se ressemble, puis deux lignes éloignées, et ce qui reste du goût de la ligne 2 ou 3 lignes plus loin."""
    vus, parts, sommes, feuilles = {}, defaultdict(lambda: [1, 2]), {}, defaultdict(lambda: [0.0] * 8)
    for l in lire(edition):                                                # la place : 0, 1, -1, -2 pour les mots des deux bords, puis 2, 3 ou 4
        n = len(l.mots)
        places = [i if i < 2 else i - n if i >= n - 2 else 2 + int(3 * (i - 2) / (n - 4)) for i in range(n)]
        vus[l] = [((l.main, place), x) for place, x in zip(places, porteurs(l, choix)) if x in (0, 1)]
        for place, x in vus[l]:
            parts[place][0] += x
            parts[place][1] += 1
    for l, porte in vus.items():
        attendus = [parts[place][0] / parts[place][1] for place, _ in porte]
        ecarts, poids = [x - p for (_, x), p in zip(porte, attendus)], [sqrt(p * (1 - p)) for p in attendus]
        sommes[l] = sum(ecarts), sum(poids)
        for i, serie in enumerate((ecarts, poids)):                        # la ligne avec elle-même : jamais un porteur avec lui-même
            feuilles[l.main, l.feuille][i] += sum(serie) ** 2 - sum(x * x for x in serie)
    for l, (i, distances) in product(vus, enumerate(ECARTS.values(), 1)):
        for o in filter(None, map(l.voisine, distances)):
            garder(l, o)
            for j in (0, 1):
                feuilles[l.main, l.feuille][2 * i + j] += sommes[l][j] * sommes[o][j]

    def lire_sommes(tirees):
        t = [sum(x) for x in zip(*tirees)]
        meme, *autres = [a / b for a, b in zip(t[::2], t[1::2])]
        return meme, autres, (autres[0] - autres[2]) / (meme - autres[2])

    hasard, toutes = random.Random(edition + choix), list(feuilles.values())
    meme, autres, reste = lire_sommes(toutes)
    suite = [lire_sommes(hasard.choices(toutes, k=len(toutes)))[2] for _ in range(10000)]
    return {"même ligne": meme, **dict(zip(ECARTS, autres)), "part du goût de la ligne, 2 ou 3 lignes plus loin": reste, "marge": centiles(suite, 2)}


# ---------------------------------------------------------------- part qui passe, marges et réponses
def centiles(suite, bord):
    """Les centiles 2,5 et 97,5, chacun entre ses deux voisins."""
    suite = sorted(suite) or [float("nan")]                                # aucun tirage n'a d'habitude à l'intérieur : pas de marge
    return [suite[int(len(suite) * (q + d) / 100)] for q in (2.5, 97.5) for d in (-bord, 0, bord)]


def mesurer(travail):
    """Pour chaque groupe : couples, feuilles, part qui passe, habitude au bout des lignes et à l'intérieur ; pour chaque marge, mes centiles 2,5
    et 97,5, chacun entre ses deux voisins. À chaque tirage, chaque scribe garde autant de feuilles, prises au hasard avec remise."""
    graine, bouts, dedans, groupes, tirages, bord = travail
    hasard, cases, lignes = random.Random(graine), [], []
    for h in "123":                                                        # une ligne par feuille ; S - E et N - E au bout des lignes, puis dedans
        miennes = [c for c in bouts if c[2] == h]
        feuilles = dict.fromkeys(f for t in (bouts, dedans) for c in miennes for f in t[c])
        lues = {f: [t[c].get(f, (0, 0, 0)) for c in miennes for t in (bouts, dedans)] for f in feuilles}
        lignes.append([[v for n, s, e in trois for v in (s - e, n - e)] for trois in lues.values()])
        cases += miennes
    membres = {g: [i for i, c in enumerate(cases) if all(x in y for x, y in zip(c, quoi))] for g, quoi in groupes.items()}
    sortie, suites = {}, {g: ([], [], []) for g in groupes}
    for tirage in range(tirages + 1):                                      # d'abord toutes les feuilles, une fois chacune : les vrais nombres
        passe, poids, plein = [], [], []                                   # S - E, N - E, et h (N - E) : ce qui passerait si rien ne changeait
        for l in lignes:
            s = [sum(x) for x in zip(*(hasard.choices(l, k=len(l)) if tirage else l))]
            passe += s[::4]
            poids += s[1::4]
            plein += [p * a / b if b else 0 for p, a, b in zip(s[1::4], s[2::4], s[3::4])]
        for g, ou in membres.items():
            a, p, h = sum([passe[i] for i in ou]), sum([poids[i] for i in ou]), sum([plein[i] for i in ou])
            if not tirage:
                feuilles = {(cases[i][2], f): v[0] for i in ou for f, v in bouts[cases[i]].items()}
                sortie[g] = {"couples": sum(v[0] for i in ou for v in bouts[cases[i]].values()), "feuilles": len(feuilles),
                             "part qui passe": a / h if h > 0 else None,   # sans habitude à l'intérieur, pas de part
                             "au bout des lignes": a / p, "à l'intérieur": h / p}
            elif p:
                suites[g][0].extend([a / h] if h > 0 else [])              # sans habitude à l'intérieur, pas de part : tirage laissé de côté ici
                suites[g][1].append(a / p)
                suites[g][2].append(h / p)
    for g, r in sortie.items():
        r.update({nom: centiles(suite, bord) for nom, suite in zip(MARGES, suites[g])})
        r["réponse"] = repondre(r)
    return sortie


def uniques(x):
    return list(dict.fromkeys(x))


def tester(bornes, test):
    """Ce que dit un test sur une borne, puis ce qu'il dirait aux deux centiles voisins si la limite tombe entre eux."""
    avant, x, apres = bornes
    return uniques(map(test, (x, avant, apres)))


def repondre(r):
    """Les réponses possibles d'un groupe, la mienne d'abord. Les conditions sont essayées dans l'ordre de METHODS.md."""
    basse, haute, part, tests = r["marge"][:3], r["marge"][3:], r["part qui passe"] or 0, []
    tests.append(tester(r["marge à l'intérieur"][:3], lambda x: x <= 0))   # l'habitude n'est pas sûre à l'intérieur des lignes
    tests.append(tester(haute, lambda x: x < 0))                           # toute la marge est sous 0
    tests.append(tester(basse, lambda x: x > 0))                           # toute la marge est au-dessus de 0
    tests.append(tester(haute, lambda x: x < 0.5))                         # toute la marge est sous un demi
    return uniques(SANS_OBJET if nulle else AUTRE if negative else CONTINUE if part >= 0.5 and positive else REPART if dessous else INDECIS
                   for nulle, negative, positive, dessous in product(*tests))


def conclure(zl, it):
    """Pour chaque édition : les réponses possibles des groupes, et l'ensemble mesuré face à la seule ligne du dessus. Rend les réponses possibles
    de chaque groupe quand ZL et IT sont mis d'accord, puis celles de l'étude."""
    groupes = {g: uniques(a if a == b else REPART if {a, b} == {REPART, AUTRE} else INDECIS for a, b in product(zl[0][g], it[0][g])) for g in GROUPES}
    dessus, etude = [tester(r["marge"][:3], lambda x: x > 0) for _, r in (zl, it)], []
    for *valeurs, dessus_zl, dessus_it in product(*groupes.values(), *dessus):
        r = dict(zip(groupes, valeurs))
        familles = [{r[g] for g in noms} for noms in ((TOUT, "1", "2", "3"), (TOUT, KT, CS))]
        opposes = any(CONTINUE in x and x & {REPART, AUTRE} for x in familles)
        etude.append(AUCUNE if opposes else OU_VOISINES if r[TOUT] == CONTINUE and not (dessus_zl and dessus_it) else r[TOUT])
    return groupes, uniques(etude)


# ---------------------------------------------------------------- ce que chaque commande refait
def refaire_essais():
    """{chemin dans ESSAIS.json: ma valeur}. Les coupures du début et de la fin de ligne restent, elles aussi, à l'intérieur des lignes."""
    moi = {}
    for e in FICHIERS:
        (bouts, n_bouts), (dedans, n_dedans) = relever(e, "bouts", lettres=(False, False)), relever(e, "dedans")
        for c, (g, mains) in product(CHOIX, (("1", "1"), ("2", "2"), ("3", "3"), (TOUT, "123"))):
            moi["coupures", e, c, g, "bouts de ligne"], moi["coupures", e, c, g, "à l'intérieur"] = [sum(n[c, h] for h in mains) for n in (n_bouts, n_dedans)]
        sommes = {("couples et habitude", e, "%s, %s, scribe %s" % c): [sum(x) for x in zip(*t.values())] for c, t in dedans.items()}
        sommes.update({("habitude selon le rang", e) + c: x for c, x in selon_le_rang(e).items()})
        for chemin, (n, s, attendu) in sommes.items():
            moi[chemin + ("couples à l'intérieur" if chemin[0] == "couples et habitude" else "couples",)] = n
            moi.update({chemin + ("même lettre",): s / n, chemin + ("attendu",): attendu / n, chemin + ("habitude",): (s - attendu) / (n - attendu)})
        for c, t in bouts.items():
            moi["couples et habitude", e, "%s, %s, scribe %s" % c, "couples au bout des lignes"] = sum(x[0] for x in t.values())
        moi.update({(GOUT, e, c, champ): v for c in CHOIX for champ, v in ressembler(e, c).items()})
        # « Déjà su » : l'habitude à l'intérieur, pesée par les couples du bout des lignes. Le vrai couple y est compté sans que ses lettres soient lues.
        loin = relever(e, "loin", lettres=(False, True))[0]
        rendus = mesurer((e + "loin", loin, dedans, {**GROUPES, **CHEZ}, 10000, 1))
        moi.update({("déjà su", e, "habitude à l'intérieur des lignes", g, champ): r[champ] for g, r in rendus.items() for champ in INTERIEUR})
        poids = {c: rendus[c][INTERIEUR[0]] * sum(n - attendu for x, t in loin.items() if x[0] == c for n, _, attendu in t.values()) for c in CHOIX}
        moi["déjà su", e, "poids de ch ou sh face à k ou t"] = poids[CS] / poids[KT]
        for sorte, (titre, bord) in CONNUES.items():
            rendus = mesurer((e + sorte, relever(e, sorte)[0], dedans, GROUPES, 10000, bord))
            moi.update({("vraies lettres", titre, e, g, champ): v for g, r in rendus.items() for champ, v in r.items()})
    return moi


def table_seule(travail):
    return relever(*travail)[0]


def refaire_resultat():
    """{chemin dans RESULTAT.json: ma valeur}."""
    suffixes = {"": CHOIX, ", " + KT: [KT], ", " + CS: [CS]}
    groupes = {jeu: {("en plus", jeu + s): (c, CLASSES, "123") for s, c in suffixes.items()} for jeu in JEUX}
    groupes["principal"] = {**{("mesures", g): quoi for g, quoi in GROUPES.items()}, **{("en plus", g): quoi for g, quoi in CHEZ.items()},
                            **{("en plus", "porteurs " + k + s): (c, [k], "123") for k in CLASSES for s, c in suffixes.items()}}
    with Pool() as equipe:
        noms = uniques((e, sorte, differents) for e in FICHIERS for *deux, differents in JEUX.values() for sorte in deux)
        tables = dict(zip(noms, equipe.map(table_seule, noms, chunksize=1)))
        travaux = {(jeu, e): (e + jeu, tables[e, bouts, x], tables[e, dedans, x], groupes[jeu], 10000, 1)
                   for e in FICHIERS for jeu, (bouts, dedans, x) in JEUX.items()}
        # On ôte tour à tour chaque feuille de chaque scribe qui a un couple au bout d'une ligne. Une édition où elle n'en a pas garde ses réponses.
        avec = {e: uniques((c[2], f) for c, t in tables[e, "bouts", False].items() for f in t) for e in FICHIERS}
        for e in FICHIERS:
            for h, f in avec[e]:
                bouts, dessus, dedans = [{c: {g: v for g, v in t.items() if (c[2], g) != (h, f)} for c, t in tables[e, sorte, False].items()}
                                         for sorte in ("bouts", "dessus", "dedans")]
                travaux[(h, f), e] = ("%s sans %s" % (e, (h, f)), bouts, dedans, GROUPES, 2000, 2)
                travaux[(h, f), e, DESSUS] = ("%s sans %s, dessus" % (e, (h, f)), dessus, dedans, {TOUT: GROUPES[TOUT]}, 2000, 2)
        rendus = dict(zip(travaux, equipe.map(mesurer, travaux.values(), chunksize=1)))
    moi = {g + (e, champ): v for jeu in JEUX for e in FICHIERS for g, r in rendus[jeu, e].items() for champ, v in r.items()
           if (jeu, champ) != (ENTIERES, "réponse")}                       # cette part-là ne va pas de 0 à 1 : pas de réponse
    entieres = {e: ({g: rendus["principal", e]["mesures", g]["réponse"] for g in GROUPES}, rendus[DESSUS, e]["en plus", DESSUS]) for e in FICHIERS}
    reponses, moi[("réponse",)] = conclure(*entieres.values())
    moi.update({("réponses", g): r for g, r in reponses.items()})
    moi[("sans une feuille",)] = []
    for ote in uniques(avec["ZL"] + avec["IT"]):
        editions = [({g: r["réponse"] for g, r in rendus[ote, e].items()}, rendus[ote, e, DESSUS][TOUT]) if ote in avec[e] else entieres[e] for e in FICHIERS]
        moi[("sans une feuille",)].append(conclure(*editions)[1])
    return moi


# ---------------------------------------------------------------- comparaison
def aplatir(x, chemin=()):
    """{chemin: valeur}. Le compte des réponses « sans une feuille » reste d'un seul tenant."""
    if not isinstance(x, dict) or chemin == ("sans une feuille",):
        return {chemin: x}
    return {c: v for cle, y in x.items() for c, v in aplatir(y, chemin + (cle,)).items()}


def juger(chemin, la, moi):
    """« égal », « au bord » ou « diffère »."""
    if chemin[-1] in MARGES:
        return "égal" if la and all(a - 1e-4 <= x <= b + 1e-4 for x, a, b in zip(la, moi[::3], moi[2::3])) else "diffère"
    if chemin == ("sans une feuille",):                                    # combien de feuilles pour chaque réponse
        sures, possibles = Counter(r[0] for r in moi if len(r) == 1), Counter(x for r in moi for x in r)
        tient = sum(la.values()) == len(moi) and all(sures[x] <= la.get(x, 0) <= possibles[x] for x in {*la, *possibles})
        return "égal" if la == dict(Counter(r[0] for r in moi)) else "au bord" if tient else "diffère"
    if isinstance(moi, list):                                              # les réponses possibles, la mienne d'abord
        return "égal" if la == moi[0] else "au bord" if la in moi else "diffère"
    return "égal" if la == moi or isinstance(moi, float) and isinstance(la, (int, float)) and abs(la - moi) <= 1e-4 + 1e-9 else "diffère"


def montrer(chemin, moi):
    """Ma valeur, telle qu'on l'imprime."""
    if chemin == ("sans une feuille",):
        return dict(Counter(" / ".join(r) for r in moi))
    if isinstance(moi, list):
        return [round(x, 4) for x in moi[1::3]] if chemin[-1] in MARGES else " / ".join(moi)
    return "vide" if moi is None else round(moi, 4)


def comparer(la, moi):
    """Imprime, partie par partie, combien de valeurs sont égales, puis chaque écart. Rend le nombre de vrais écarts."""
    bilan, details, pires, tout = defaultdict(Counter), [], {}, Counter()
    for c in uniques([*moi, *la]):
        etat = juger(c, la[c], moi[c]) if c in la and c in moi else "diffère"
        sorte = "marges" if c[-1] in MARGES else "réponses" if c[-1] == "réponse" else "nombres"
        bilan[c[0] if len(c) < 3 else "%s, %s" % (c[0], sorte)][etat] += 1
        if etat != "égal":
            publie = "vide" if c in la and la[c] is None else la.get(c, "rien")
            details.append("  %s : %s : publié %s, ici %s" % (etat, " · ".join(c), publie, montrer(c, moi[c]) if c in moi else "rien"))
        elif sorte == "marges" and moi.get(c[:-1] + ("réponse",), [""])[0] != SANS_OBJET:
            ecart, x, y = max((abs(x - y), x, y) for x, y in zip(la[c], moi[c][1::3]))
            pires[c[-1]] = max(pires.get(c[-1], (0,)), (ecart, " · ".join(c[1:-1]), x, y))
    for partie, b in bilan.items():
        print("%s : %d sur %d" % (partie, b["égal"], sum(b.values())))
        tout += b
    for nom, (ecart, ou, x, y) in pires.items():
        print("Plus grand écart entre deux %s : %.4f (%s : publié %.4f, ici %.4f)" % (nom.replace("marge", "marges"), ecart, ou, x, y))
    print("Au total : %d valeurs comparées, %d au bord, %d vrai(s) écart(s)." % (sum(tout.values()), tout["au bord"], tout["diffère"]), *details, sep="\n")
    return tout["diffère"]


def principal():
    fichier, debut = ICI / ("ESSAIS.json" if ESSAIS else "RESULTAT.json"), time.time()
    if sys.argv[1:] and not ESSAIS:
        print(__doc__)
        return 2
    if not fichier.exists():
        print("Il n'y a pas de %s à côté de ce programme : rien n'a été calculé." % fichier.name)
        return 2
    la = aplatir(json.loads(fichier.read_text(encoding="utf-8")))
    print("%s, comparé à ce que ce programme retrouve : valeurs égales sur valeurs comparées. Une marge compte pour une valeur." % fichier.name)
    if ESSAIS:
        refaites = [titre for titre, _ in CONNUES.values()]
        la = {c: v for c, v in la.items() if c[0] not in ("livres fabriqués", ENTIERES) and (c[0] != "vraies lettres" or c[1] in refaites)}
        faux = comparer(la, refaire_essais())
        fin = "Pas refaits ici : livres fabriqués, coupures tirées dans chaque ligne, ce qui passe entre lignes éloignées"
    else:
        moi = refaire_resultat()
        faux, fin = comparer(la, moi), "Réponse de ce programme : " + montrer(("réponse",), moi[("réponse",)])
    print("%s. Temps : %.0f s." % (fin, time.time() - debut))
    return 1 if faux else 0


if __name__ == "__main__":
    sys.exit(principal())
