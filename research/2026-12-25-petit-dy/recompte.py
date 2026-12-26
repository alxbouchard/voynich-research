#!/usr/bin/env python3
"""Étude 170 · second programme, écrit d'après METHODS.md, sans rien reprendre de dy.py ni de regles.py.
  python3 -B recompte.py --essais   places et références, comparées à ESSAIS.json. Les mots gardés sont effacés dès la lecture.
  python3 -B recompte.py            tout RESULTAT.json : mots, cas, parts, marges, réponses, décision. Les tirages sont ceux de ce programme.
Un « mot gardé » est le mot écrit juste avant un « dy » isolé, sur la même ligne. Il n'entre dans aucune référence.
« Au bord » : la marge s'arrête si près de la moitié que d'autres tirages suffisent à changer la réponse. Ce n'est pas un vrai écart.
Le programme finit avec le code 1 s'il y a un vrai écart, 0 sinon.
Racine du dépôt : la variable DEPOT, sinon deux dossiers au-dessus de celui de ce programme. Bibliothèque standard, aucun réseau.
"""
import json, os, random, re, struct, sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import product
from multiprocessing import Pool
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = Path(os.environ.get("DEPOT") or ICI.parent.parent)
FICHIERS = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
SIGNE = re.compile(r"c[tkpf]h|[cs]h|.")                                    # un signe : cth ckh cph cfh ch sh, sinon une seule lettre
DY = ("d", "y")
BLANCS = {".": "sûr", ",": "douteux", "|": "dessin"}
LECTURES = ("dernier signe", "n, y ou m", "vu ailleurs")
ORIGINES = {"mots en -dy pris dans la ligne": "dedans", "mots en -dy pris au bout": "bout"}
GROUPES = {"1": "1", "2": "2", "3": "3", "1 et 2": "12", "1, 2 et 3": "123"}
QUATRE = [(e, l, "bout", "sûr", "mots en -dy pris dans la ligne") for e in FICHIERS for l in LECTURES[:2]]  # les quatre calculs de la décision
DEJA_LUS = {"f15r.5", "f18v.7", "f56r.17", "f100v.16"}                     # les lignes des quatre mots que le dépôt citait déjà
COUPE, ENTIER, INDECIS, PEU = "surtout coupé", "surtout entier", "indécis", "trop peu de cas"
AUCUNE = "aucune : les deux scribes s'opposent"
TIRAGES, BORD = 10000, 0.01                                                # deux séries de tirages se valent à 1 % des tirages près


# ---------------------------------------------------------------- lecture
def lire(edition, effacer):
    """Lignes de paragraphe (P0) d'une transcription. Avec effacer, chaque mot gardé devient None avant tout autre usage."""
    lignes, page, main, feuille = [], None, None, None
    for brut in (DEPOT / "voynich_20261028" / "data" / FICHIERS[edition]).read_text(encoding="utf-8").split("\n"):
        balise = re.match(r"<([^>]+)>\s*(.*)", brut)
        if not balise:
            continue
        nom, texte = balise.groups()
        if "." not in nom:                                                 # en-tête de page : cahier, feuille pliée, main
            entete = dict(re.findall(r"\$(\w)=([^\s>]+)", texte))
            page, main, feuille = nom, entete.get("H"), (entete.get("Q"), entete.get("B"))
            continue
        numero, repere, genre = re.fullmatch(r"[^.]+\.(\d+),(.)(\w+)", nom).groups()
        texte = re.sub(r"<!.*?>", "", texte)                               # remarques des transcripteurs
        main = (re.findall(r"<@H=(\w)>", texte) or [main])[-1]
        if genre != "P0":
            continue
        ouvre, ferme = "<%>" in texte, "<$>" in texte                      # début et fin de paragraphe
        texte = re.sub(r"<[-~]>", "|", texte)                              # un dessin coupe la ligne
        texte = re.sub(r"[{}']|<[^>]*>", "", re.sub(r"@\d+;", "*", texte))  # un signe rare compte comme illisible
        while "[" in texte:                                                # la première lecture de [a:b]
            texte = re.sub(r"\[([^\[\]:]*):[^\[\]]*\]", r"\1", texte)
        morceaux = re.split(r"([.,|])", texte)
        mots = [tuple(SIGNE.findall(m)) for m in morceaux[::2]]
        isoles = {i for i, m in enumerate(mots) if m == DY}
        gardes = {i - 1 for i in isoles if i}
        mots = [None if effacer and i in gardes else m for i, m in enumerate(mots)]
        lignes.append({"page": page, "numero": int(numero), "repere": repere, "main": main, "feuille": feuille, "ouvre": ouvre, "ferme": ferme,
                       "mots": mots, "blancs": [BLANCS[b] for b in morceaux[1::2]], "isoles": isoles, "gardes": gardes, "suivie": False})
    for a, b in zip(lignes, lignes[1:]):                                   # la ligne d'après continue-t-elle le même paragraphe ?
        a["suivie"] = (a["page"], a["main"], a["numero"] + 1) == (b["page"], b["main"], b["numero"]) and not (
            a["ferme"] or b["ouvre"] or b["repere"] == "=")
    return lignes


def lisible(mot):
    return not set(mot) & set("*?")


# ---------------------------------------------------------------- comptes
def relever(lignes, sauf=()):
    """Places des « dy » isolés ; liste des cas, hors des lignes de « sauf » (vide si les mots gardés sont effacés) ;
    formes[scribe][feuille][famille] ; vus[scribe][feuille], tous les mots lisibles. Aucun mot gardé dans les références ni dans « vus »."""
    places, cas = defaultdict(Counter), defaultdict(list)
    formes, vus = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter))), defaultdict(lambda: defaultdict(Counter))
    for l in lignes:
        mots, main, ici, lieu = l["mots"], l["main"], formes[l["main"]][l["feuille"]], "%s.%d" % (l["page"], l["numero"])
        for i, mot in enumerate(mots):
            place = "dedans" if i < len(mots) - 1 else "bout" if l["suivie"] else None
            blanc = l["blancs"][i - 1] if i else None
            if i and place and i in l["isoles"]:
                places[main]["%s, blanc %s" % (place, blanc)] += 1
                avant = mots[i - 1]
                if avant and lisible(avant) and blanc != "dessin" and lieu not in sauf:
                    ici["cas", place, blanc][avant] += 1
                    cas[main].append((lieu, "".join(avant), place, blanc))
            if i in l["gardes"] or not lisible(mot):
                continue
            vus[main][l["feuille"]][mot] += 1
            if place and len(mot) > 2 and mot[-2:] == DY:
                ici["coupé, " + place][mot[:-2]] += 1
            if place and i and blanc != "dessin" and mot[0] == "d" and mot != DY and lisible(mots[i - 1]):
                ici["entier, " + place][mots[i - 1]] += 1
    return places, cas, formes, vus


def classer(formes, vus, lecture):
    """tables[scribe][feuille][famille] : combien de mots dans chaque classe. La classe est le dernier signe ; ou bien « n, y ou m » ou un autre
    signe ; ou bien ce que le même scribe écrit le plus souvent hors de la feuille : cette forme seule, ou collée à dy."""
    def classe(forme, total, feuille):
        if lecture == "dernier signe":
            return forme[-1]
        if lecture == "n, y ou m":
            return "n, y ou m" if forme[-1] in ("n", "y", "m") else "autre signe"
        seul, colle = (total[x] - feuille[x] for x in (forme, forme + DY))
        return "seul" if seul > colle else "collé à dy" if colle > seul else "ni l'un ni l'autre"
    tables = {}
    for main, feuilles in formes.items():
        total, tables[main] = sum(vus[main].values(), Counter()), {}
        for feuille, familles in feuilles.items():
            table = tables[main][feuille] = defaultdict(Counter)
            for famille, compte in familles.items():
                for forme, n in compte.items():
                    table[famille][classe(forme, total, vus[main][feuille])] += n
    return tables


# ---------------------------------------------------------------- part, marge et réponse
def part(termes, coupes=50):
    """Le x entre 0 et 1 où la somme de c·log(x·p + (1 - x)·q) est la plus grande. Sa pente ne fait que baisser : on coupe l'intervalle
    en deux, « coupes » fois, du côté où elle change de signe. La première coupe dit déjà si x dépasse la moitié."""
    bas, haut = 0.0, 1.0
    for _ in range(coupes):
        x = (bas + haut) / 2
        bas, haut = (x, haut) if sum([c * (p - q) / (x * p + (1 - x) * q) for c, p, q in termes]) > 0 else (bas, x)
    return bas


def tirer(feuilles, hasard):
    """Rend d'abord le compte de toutes les feuilles, puis ceux des tirages : à chacun, autant de feuilles qu'il y en a, prises au hasard avec
    remise. Un compte est une liste de (cas, p, q), un par classe qui a un cas. S ne compte que les classes présentes dans le tirage."""
    classes = sorted(set().union(*(compte for f in feuilles for compte in f)))
    # Une feuille tient dans un seul grand nombre, 32 bits par compte : additionner ces nombres, c'est additionner les feuilles.
    paquets = [sum(f[j][classe] << 32 * (3 * i + j) for i, classe in enumerate(classes) for j in range(3)) for f in feuilles]
    for k in range(1 + TIRAGES):
        total = sum(hasard.choices(paquets, k=len(paquets)) if k else paquets)
        trois = [t for t in struct.iter_unpack("<3I", total.to_bytes(12 * len(classes), "little")) if t != (0, 0, 0)]
        a, b = sum([t[1] for t in trois]) + len(trois) / 2, sum([t[2] for t in trois]) + len(trois) / 2
        yield [(t[0], (t[1] + 0.5) / a, (t[2] + 0.5) / b) for t in trois if t[0]]


def mesurer(travail):
    """travail : un nom, qui fixe les tirages, et les feuilles de chaque scribe. Rend, pour chaque groupe de ces scribes, les cas, les feuilles
    où il y en a, la part, les parts tirées et les réponses possibles : la mienne, puis l'autre si la marge s'arrête tout près de la moitié."""
    (quoi, nom), scribes = travail
    comptes = zip(*[tirer(feuilles, random.Random(repr((quoi, nom, h)))) for h, feuilles in scribes.items()])
    vrai, sortie = dict(zip(scribes, next(comptes))), {}
    for groupe, membres in GROUPES.items():
        if set(membres) <= set(scribes):
            avec = [f[0] for h in membres for f in scribes[h] if f[0]]
            sortie[groupe] = {"cas": sum(sum(f.values()) for f in avec), "feuilles": len(avec), "réponse": [PEU]}
            if avec:
                sortie[groupe]["part"] = part([t for h in membres for t in vrai[h]])
    parts = {groupe: [] for groupe, r in sortie.items() if r["cas"] >= 10 and r["feuilles"] >= 4}
    for tirage in comptes if parts else ():
        tirage = dict(zip(scribes, tirage))
        for groupe, liste in parts.items():
            termes = [t for h in GROUPES[groupe] for t in tirage[h]]
            if termes:                                                     # un tirage sans aucun cas est laissé de côté
                liste.append(part(termes, 15 if quoi == "tout" else 1))
    for groupe, liste in parts.items():                                    # 97,5 % des tirages d'un côté : toute la marge y est
        dessus = sum(x >= 0.5 for x in liste) / len(liste)
        cote, surete = (COUPE, dessus) if dessus > 0.5 else (ENTIER, 1 - dessus)
        reponses = [cote, INDECIS] if surete >= 0.975 else [INDECIS, cote]
        sortie[groupe]["réponse"] = reponses if abs(surete - 0.975) <= BORD else reponses[:1]
        if quoi == "tout":
            sortie[groupe]["marge"] = sorted(liste)
    return sortie


def issues(regle, *choix):
    """Tout ce que la règle peut rendre quand chaque réponse au bord peut basculer. D'abord ce qu'elle rend avec mes réponses."""
    return list(dict.fromkeys(regle(reponses) for reponses in product(*choix)))


def commune(quatre):
    """La réponse que les quatre calculs donnent tous."""
    return PEU if PEU in quatre else quatre[0] if len(set(quatre)) == 1 else INDECIS


def decider(calculs, principale):
    """Les décisions possibles, pour chaque scribe et pour les deux. Réponse principale : deux scribes opposés n'en ont pas de commune."""
    d = {groupe: issues(commune, *(c[groupe]["réponse"] for c in calculs)) for groupe in ("1 et 2", "1", "2")}
    if principale:
        d["1 et 2"] = issues(lambda r: AUCUNE if {r[1], r[2]} == {COUPE, ENTIER} else r[0], d["1 et 2"], d["1"], d["2"])
    return d


def calculer():
    """Refait tout RESULTAT.json et rend {chemin: valeur}."""
    tables, travaux, moi = {}, {}, {}
    for edition in FICHIERS:
        lignes = lire(edition, effacer=False)
        for sauf in ((), DEJA_LUS):
            _, cas, formes, vus = relever(lignes, sauf)
            tables.update({(edition, lecture, len(sauf)): classer(formes, vus, lecture) for lecture in LECTURES})     # 0 ou 4 mots ôtés
            if not sauf:
                moi.update(Counter(("mots", edition, h) + mot for h in "123" for mot in cas[h]))

    def ajouter(quoi, nom, scribes, sauf=(), otee=None):
        """Un travail de plus : pour chaque feuille de chaque scribe, les cas, les mots coupés et les mots entiers."""
        edition, lecture, place, blanc, origine = nom
        cles, table = (("cas", place, blanc), "coupé, " + ORIGINES[origine], "entier, " + place), tables[edition, lecture, len(sauf)]
        travaux[quoi, nom] = {h: [[t.get(c, Counter()) for c in cles] for f, t in table[h].items() if (h, f) != otee] for h in scribes}
    for nom in product(FICHIERS, LECTURES, ("bout", "dedans"), ("sûr", "douteux"), ORIGINES):
        ajouter("tout", nom, "123")
    # On ôte tour à tour chaque feuille qui a un cas de la décision dans l'une des deux éditions, avec ses cas et ses références.
    otees = list(dict.fromkeys((h, f) for h in "12" for e, l, *_ in QUATRE for f, t in tables[e, l, 0][h].items() if ("cas", "bout", "sûr") in t))
    for nom in QUATRE:
        ajouter("mots", nom, "12", sauf=DEJA_LUS)
        for otee in otees:
            ajouter(otee, nom, "12", otee=otee)
    with Pool() as equipe:
        rendus = dict(zip(travaux, equipe.map(mesurer, travaux.items(), chunksize=1)))
    moi.update({("mesures",) + nom + (groupe, champ): valeur for (quoi, nom), sortie in rendus.items() if quoi == "tout"
                for groupe, r in sortie.items() for champ, valeur in r.items()})
    d = {quoi: decider([rendus[quoi, nom] for nom in QUATRE], quoi == "tout") for quoi in ["tout", "mots"] + otees}
    for groupe in ("1 et 2", "1", "2"):
        moi["décision", groupe, "réponse"], moi["décision", groupe, "sans les mots déjà lus"] = d["tout"][groupe], d["mots"][groupe]
        moi["décision", groupe, "sans une feuille"] = [d[otee][groupe] for otee in otees if otee[0] in GROUPES[groupe]]
    return moi


# ---------------------------------------------------------------- comparaison
def aplatir(objet, chemin=()):
    """{chemin: valeur}. Le compte des réponses « sans une feuille » reste d'un seul tenant."""
    if not isinstance(objet, dict) or chemin[-1:] == ("sans une feuille",):
        return {chemin: objet}
    return {c: v for cle, valeur in objet.items() for c, v in aplatir(valeur, chemin + (cle,)).items()}


def juger(champ, la, moi):
    """Compare ce qui est publié à ma valeur : « égal », « au bord » ou « diffère »."""
    if champ == "part":
        return "égal" if abs(la - moi) <= 1e-4 + 1e-9 else "diffère"
    if champ == "marge":                                                   # ses bornes laissent-elles 2,5 % de mes tirages de chaque côté ?
        rangs = [(bisect_left(moi, x - 1e-4) / len(moi), bisect_right(moi, x + 1e-4) / len(moi)) for x in la]
        return "égal" if all(a - BORD <= vise <= b + BORD for (a, b), vise in zip(rangs, (0.025, 0.975))) else "diffère"
    if champ == "sans une feuille":                                        # combien de feuilles pour chaque réponse
        sures, toutes = Counter(r[0] for r in moi if len(r) == 1), Counter(x for r in moi for x in r)
        tient = sum(la.values()) == len(moi) and all(sures[x] <= la.get(x, 0) <= toutes[x] for x in set(la) | set(toutes))
        return "égal" if la == dict(Counter(r[0] for r in moi)) else "au bord" if tient else "diffère"
    if isinstance(moi, list):                                              # les réponses possibles, la mienne d'abord
        return "égal" if la == moi[0] else "au bord" if la in moi else "diffère"
    return "égal" if la == moi else "diffère"


def montrer(champ, moi):
    """Ma valeur, telle qu'on l'imprime à côté de ce qui est publié."""
    if isinstance(moi, list) and champ == "marge":
        return [round(moi[int(q * len(moi))], 4) for q in (0.025, 0.975)]
    if isinstance(moi, list):
        return dict(Counter(" ou ".join(r) for r in moi)) if champ == "sans une feuille" else " ou ".join(moi)
    return "rien" if moi is None else round(moi, 4) if isinstance(moi, float) else moi


def comparer(la, moi, tout_dire):
    """Imprime, sorte par sorte, combien de valeurs sont égales, puis chaque écart. Rend le nombre de vrais écarts."""
    bilan, ecarts = defaultdict(Counter), Counter()
    for c in dict.fromkeys(list(moi) + list(la)):
        etat = juger(c[-1], la[c], moi[c]) if la.get(c) is not None and c in moi else "diffère"
        sorte = c[0] + ", " + c[-1] if c[0] in ("mesures", "décision") else c[0]
        bilan[sorte][etat] += max(la.get(c, 0), moi.get(c, 0)) if sorte == "mots" else 1
        if etat != "égal":                                                 # en mode --essais, le détail pourrait renseigner sur les mots gardés
            valeurs = " : publié %s, ici %s" % (la.get(c, "rien"), montrer(c[-1], moi.get(c))) if tout_dire else ""
            ecarts["  %s : %s%s" % (etat, " · ".join(c if tout_dire else c[:4]), valeurs)] += 1
    for sorte, b in bilan.items():
        print("%s : %d égaux sur %d%s." % (sorte.capitalize(), b["égal"], sum(b.values()), ", %d au bord" % b["au bord"] if b["au bord"] else ""))
    print(*["%s (%d)" % e if e[1] > 1 else e[0] for e in ecarts.items()] or ["Aucun écart."], sep="\n")
    return sum(b["diffère"] for b in bilan.values())


def essais():
    publie, ici = json.loads((ICI / "ESSAIS.json").read_text(encoding="utf-8")), {}
    for edition in FICHIERS:
        places, _, formes, vus = relever(lire(edition, effacer=True))
        ici.update({("places", edition, h, place): n for h in "123" for place, n in places[h].items()})
        tables = {lecture: classer(formes, vus, lecture) for lecture in LECTURES}
        for h, lecture, famille in product("123", LECTURES, ("coupé, bout", "coupé, dedans", "entier, bout", "entier, dedans")):
            compte = sum((t[famille] for t in tables[lecture][h].values() if famille in t), Counter())
            ici.update({("références", edition, h, lecture, famille, classe): n for classe, n in compte.items()})
    return comparer(aplatir({"places": publie["places"], "références": publie["references"]}), ici, tout_dire=False)


def resultat():
    publie, moi = json.loads((ICI / "RESULTAT.json").read_text(encoding="utf-8")), calculer()
    mots = Counter(("mots", e, h, m["lieu"], m["mot"], m["place"], m["blanc"]) for e, x in publie.pop("mots").items() for h, l in x.items() for m in l)
    ecarts = comparer({**mots, **aplatir(publie)}, moi, tout_dire=True)
    for groupe in ("1 et 2", "1", "2"):
        detail = " ; ".join("%s, %s : %s" % (nom[0], nom[1], moi[("mesures",) + nom + (groupe, "réponse")][0]) for nom in QUATRE)
        print("Décision de ce programme, %s : %s (%s)" % (groupe, moi["décision", groupe, "réponse"][0], detail))
    return ecarts


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--essais"]):
        sys.exit(__doc__)
    sys.exit(1 if (essais() if sys.argv[1:] else resultat()) else 0)
