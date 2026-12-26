#!/usr/bin/env python3
"""Étude 165, calculs ajoutés APRÈS avoir vu le résultat. Exploratoires : ils ne changent aucune réponse du protocole.

    python3 -B research/2026-12-23-place-a-droite/apres_coup.py               écrit APRES_COUP.json
    python3 -B research/2026-12-23-place-a-droite/apres_coup.py --verifier    recalcule et compare

1. Sans une feuille. La réponse tient-elle si l'on retire une feuille pliée, chacune à son tour ? Et la réponse 1, si « loin du bord »
   commence à une autre limite que 50 pixels ?
2. À longueur égale. Les mêmes scores, entre derniers mots de la même page qui ont le même nombre de signes (comptés dans ZL). Et de
   combien les derniers mots en m ou g sont-ils plus larges que ceux-là ?
3. Le scribe 1 et les deux autres. Loin du bord, m et g sont-ils plus rares chez les scribes 2 et 3 que chez le 1 ? On tire les feuilles
   au sort, comme dans l'épreuve. On mélange aussi, dans chaque page, les fins des lignes comparées : ce mélange suppose que la place ne
   change rien chez aucun scribe, il ne dit donc pas si les scribes se ressemblent. « Loin » commence à 50 pixels, puis à 40 et à 60.
4. Très loin du bord. Combien de paragraphes finissent par m ou g à plus de 300 pixels du bord, et combien de mots à l'intérieur des
   lignes ? Et devant un dessin qui coupe la ligne, m et g sont-ils plus fréquents qu'ailleurs dans la ligne ?
5. Les photos. Y a-t-il un dessin au bout des lignes courtes du scribe 1 ? PHOTOS.csv donne, pour celles que montrent les images de ce
   dépôt, la distance entre la fin de la ligne et le premier dessin à sa droite, lue deux fois. Vide : aucun sur 600 pixels. Puis les
   trois réponses, sans les lignes du milieu des paragraphes qui s'arrêtent près d'un dessin.
6. Scribes simulés. Chez qui trouve-t-on nos trois réponses : indécis, autant, plus loin ? On part de deux faits connus. Les mots en
   m ou g sont un peu plus larges : 5 pixels, comme dans l'étalonnage, ou 12, comme au bout des lignes. Et ils sont plus fréquents dans
   les lignes à beaucoup de mots. Le mot de la page est pris pour le mot entier, comme dans l'étalonnage, puis pour le mot déjà
   raccourci. Le premier programme joue les scribes, avec sa propre règle."""
import csv
import json
import os
import random
import sys
from collections import defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import place as P  # noqa: E402

NOUS, MELANGES = ("indécis", "autant", "plus loin"), 4000
ECARTEE, CONCLURE = "écartée comme cause principale", P.conclure
# Détourné pour les scribes simulés seulement : « appuyée » compte ici les essais qui donnent nos trois réponses.
P.conclure = lambda *q: "appuyée" if q == NOUS else ECARTEE if CONCLURE(*q) == ECARTEE else "toujours possible"
somme = lambda c: [sum(x) for x in zip(*c)]


def reponses(r):
    return tuple(list(r["réponses"].values())[:3])


def sans_une_feuille(fiches, marques):
    """{réponses et conclusion: feuilles qu'on peut retirer sans en changer}"""
    d = defaultdict(list)
    for feuille in sorted({x["feuille"] for x in fiches if x["main"] in P.SCRIBES}):
        q = reponses(P.trois_mesures([x for x in fiches if x["feuille"] != feuille], marques))
        d[" / ".join((*q, CONCLURE(*q)))].append(feuille)
    return {q: {"feuilles": len(v), "lesquelles": v if len(v) <= 5 else "toutes les autres"} for q, v in d.items()}


def autres_limites(fiches, marques):
    """La réponse 1 si « loin du bord » commençait plus tôt ou plus tard. À partir de 75 pixels, trop peu de feuilles."""
    bords, r = {h: P.lignes_du_bord(fiches, h) for h in P.SCRIBES}, {}
    for limite in range(30, 71, 5):
        t = {n: P.taux({h: P.compter(bords[h], m, seuil=limite) for h in P.SCRIBES}) for n, m in marques.items()}
        r["à partir de %d pixels" % limite] = {"réponse 1": P.rares([x["marge"] for x in t.values()]), **t}
    return r


def par_longueur(pages):
    """Chaque page est coupée en groupes de lignes dont le dernier mot a le même nombre de signes."""
    d = defaultdict(list)
    for page, v in pages.items():
        for x in v:
            d[page, x["signes"]].append(x)
    return d


def ecart_commun(pages, marque, valeur):
    """Lignes marquées moins les autres du groupe, en pixels : moyenne des trois scribes, et chacun."""
    c = [P.par_feuille(v, valeur, marque, P.ecart_page)[0] for _, v in sorted(pages.items())]
    seuls = [P.moyenne(somme(x)) for x in c]
    r = [P.refaire(x, P.tirages(len(x), P.TIRAGES, P.GRAINE + i), P.moyenne) for i, x in enumerate(c, 1)]
    return {"valeur": round(sum(seuls) / 3, 1), "marge": P.milieu_95([sum(x) / 3 for x in zip(*r)]),
            "chaque scribe": [round(x, 1) for x in seuls]}


def a_longueur_egale(fiches, F):
    fin = lambda n, quoi: lambda x: quoi(F[n].get(x["cle"]))
    coupees = {nom: {h: par_longueur(lignes(fiches, h)) for h in P.SCRIBES} for nom, lignes in (("place", P.mesurees), ("fin", P.finies))}
    largeur = lambda x: None if x["depart"] is None else x["bout"] - x["depart"]
    r = {"m ou g, score de la place": {n: P.score_commun(coupees["place"], fin(n, P.en_mg)) for n in P.TEXTES},
         "m ou g, score de la place, chaque scribe": {n: {"scribe " + h: P.score(h, coupees["place"][h], fin(n, P.en_mg)) for h in P.SCRIBES} for n in P.TEXTES},
         "m ou g, score de la fin": {n: P.score_commun(coupees["fin"], fin(n, P.en_mg), P.la_fin) for n in P.TEXTES},
         "am contre ar et al, score de la place": {n: P.score_commun(coupees["place"], fin(n, P.am_ou_arl)) for n in P.TEXTES},
         "m ou g, largeur du dernier mot en plus, pixels": {n: ecart_commun(coupees["fin"], fin(n, P.en_mg), largeur) for n in P.TEXTES}}
    s = r["signes du dernier mot, am puis ar et al (ZL)"] = {}
    for h in P.SCRIBES:
        v = [(x["signes"], fin("ZL", P.am_ou_arl)(x)) for w in P.mesurees(fiches, h).values() for x in w]
        s["scribe " + h] = [round(sum(a) / len(a), 2) for a in ([y for y, m in v if m is q] for q in (True, False))]
    comparables = lambda pages, am: sum(sum(am(x) is True for x in w) for w in pages.values() if any(am(x) is False for x in w))
    r["mots en am comparés, puis sans égaler les longueurs"] = {n: [sum(comparables(q(h), fin(n, P.am_ou_arl)) for h in P.SCRIBES) for q in (
        coupees["place"].get, lambda h: P.mesurees(fiches, h))] for n in P.TEXTES}
    return r


def ecart_entre_scribes(fiches, marque, courte, seuil):
    """Taux du scribe 1 moins taux des scribes 2 et 3 réunis, dans les lignes que choisit « courte ». Comparées, comme dans l'épreuve, aux
    lignes suivies de la page dont le retrait est plus petit que le seuil."""
    pages = {h: [] for h in P.SCRIBES}                       # par page : la feuille, puis les fins des lignes ordinaires et des courtes
    for h in P.SCRIBES:
        for v in P.lignes_du_bord(fiches, h).values():
            v = [(x, marque(x)) for x in v if marque(x) is not None]
            autres, courtes = [m for x, m in v if x["suivie"] and x["retrait"] < seuil], [m for x, m in v if courte(x)]
            if autres and courtes:
                pages[h].append((v[0][0]["feuille"], autres, courtes))
    une = lambda autres, courtes: (sum(courtes), len(courtes) * sum(autres) / len(autres))
    reunir = lambda un, deux, trois: (un, [a + b for a, b in zip(deux, trois)])
    ecart = lambda *t: P.cent(reunir(*t)[0]) - P.cent(reunir(*t)[1])
    totaux, tires = [], []
    for h in P.SCRIBES:
        d = defaultdict(lambda: [0, 0.0])
        for feuille, *v in pages[h]:
            for i, x in enumerate(une(*v)):
                d[feuille][i] += x
        c = [x for _, x in sorted(d.items())]
        totaux.append(somme(c))
        tires.append(P.refaire(c, P.tirages(len(c), P.TIRAGES, P.GRAINE + int(h)), tuple))
    vu, alea, atteint = ecart(*totaux), random.Random(P.GRAINE), 0
    for _ in range(MELANGES):
        t = []
        for h in P.SCRIBES:
            c = []
            for _, autres, courtes in pages[h]:
                v = alea.sample(autres + courtes, len(autres) + len(courtes))
                c.append(une(v[:len(autres)], v[len(autres):]))
            t.append(somme(c))
        atteint += ecart(*t) >= vu
    dire = lambda i: {"compte": "%d pour %.1f" % tuple(reunir(*totaux)[i]), "taux": round(P.cent(reunir(*totaux)[i]), 1),
                      "marge": P.milieu_95([P.cent(reunir(*y)[i]) for y in zip(*tires)])}
    return {"scribe 1": dire(0), "scribes 2 et 3": dire(1), "écart des taux": round(vu, 1), "marge de l'écart": P.milieu_95([ecart(*y) for y in zip(*tires)]),
            "aussi grand après mélange, sur 100": round(100 * atteint / MELANGES, 1)}


def scribe_1_et_les_autres(fiches, marques):
    r = {}
    for seuil in (P.RETRAIT, 40, 60):
        suivie = lambda x: x["suivie"] and seuil <= x["retrait"] < P.AUTRE_MOT
        derniere = lambda x: x["derniere"] and x["retrait"] >= seuil
        r["à partir de %d pixels" % seuil] = {nom: {n: ecart_entre_scribes(fiches, m, courte, seuil) for n, m in marques.items()} for nom, courte in (
            ("au milieu des paragraphes", suivie), ("à la fin des paragraphes", derniere), ("les deux", lambda x: suivie(x) or derniere(x)))}
    return r


def deux_parts(d, h, ailleurs):
    """d : {feuille: [mots en m ou g, mots comptés, et les mêmes nombres ailleurs]}. « Fois plus » : la première part divisée par l'autre."""
    c = [x for _, x in sorted(d.items())]
    t, tires = somme(c), P.refaire(c, P.tirages(len(c), P.TIRAGES, P.GRAINE + int(h)), tuple)
    fois = lambda a, b, c, d: a / b / (c / d) if b and c else None
    part = lambda a, b, chiffres: {"m ou g": a, "sur": b, "sur 100": round(100 * a / b, chiffres)}
    return {**part(*t[:2], 1), "marge": P.milieu_95([P.cent(y[:2]) for y in tires]), "fois plus " + ailleurs: round(fois(*t), 1),
            "marge des fois": P.milieu_95([fois(*y) for y in tires])}, part(*t[2:], 2)


def tres_loin_du_bord(T, fiches, marques):
    """Dernières lignes de paragraphe à plus de 200, 300 ou 400 pixels du bord, et mots de l'intérieur des lignes."""
    r = {}
    for n, m in marques.items():
        for h in P.SCRIBES:
            v = r.setdefault(n, {})["scribe " + h] = {}
            for loin in (200, 300, 400):
                d, pages = defaultdict(lambda: [0, 0, 0, 0]), set()
                for x in fiches:
                    if x["main"] == h and x["derniere"] and x["retrait"] is not None and x["retrait"] > loin and m(x) is not None:
                        d[x["feuille"]][0] += m(x)
                        d[x["feuille"]][1] += 1
                        pages |= {(x["page"], x["feuille"])} if m(x) else set()
                for L in T[n]:
                    if L["main"] == h:
                        z = [P.en_mg(w) for w in L["mots"][:-1] if P.en_mg(w) is not None]
                        d[L["feuille"]][2] += sum(z)
                        d[L["feuille"]][3] += len(z)
                x, v["à l'intérieur des lignes"] = deux_parts(d, h, "qu'à l'intérieur")
                v["à plus de %d pixels" % loin] = {**x, "pages et feuilles en m ou g": [len(pages), len({f for _, f in pages})]}
    return r


def devant_un_dessin(T):
    """Mots de l'intérieur des lignes : ceux qu'un dessin suit, et les autres."""
    r = {}
    for n in P.TEXTES:
        for h in P.SCRIBES:
            d = defaultdict(lambda: [0, 0, 0, 0])
            for L in T[n]:
                for w, apres in zip(L["mots"], L["seps"]) if L["main"] == h else ():
                    if P.en_mg(w) is not None:
                        i = 0 if apres == "|" else 2
                        d[L["feuille"]][i] += P.en_mg(w)
                        d[L["feuille"]][i + 1] += 1
            devant, ailleurs = deux_parts(d, h, "qu'ailleurs dans la ligne")
            r.setdefault(n, {})["scribe " + h] = {"devant un dessin": devant, "ailleurs dans la ligne": ailleurs}
    return r


def d_apres_les_photos(fiches, marques):
    """Lignes courtes du scribe 1 visibles sur les images du dépôt. Une distance compte si les deux lectures sont d'accord."""
    par = {"%s.%s" % x["cle"]: x for x in fiches}
    with open(os.path.join(ICI, "PHOTOS.csv"), encoding="utf-8", newline="") as f:
        v = [(par[x["ligne"]], x["paragraphe"], [float(x[k]) if x[k] else 9999 for k in ("dessin_1", "dessin_2")]) for x in csv.DictReader(f)]
    assert all(x["main"] == "1" and x["retrait"] >= P.RETRAIT and x["suivie" if p == "milieu" else "derniere"] for x, p, _ in v)
    mg = lambda c: {n: sum(m(x) for x, _ in c) for n, m in marques.items()}
    attendues = {n: {} for n in marques}
    for n, m in marques.items():
        for page, w in P.lignes_du_bord(fiches, "1").items():
            z = [m(x) for x in w if x["suivie"] and x["retrait"] < P.RETRAIT and m(x) is not None]
            attendues[n][page] = sum(z) / len(z) if z else None
    gardes = (("un dessin à 60 pixels au plus", lambda d: max(d) <= 60), ("un dessin à 120 pixels au plus", lambda d: max(d) <= 120),
              ("un dessin à 300 pixels au plus", lambda d: max(d) <= 300), ("au moins 100 pixels libres", lambda d: min(d) >= 100),
              ("plus de 150 pixels libres", lambda d: min(d) > 150), ("plus de 300 pixels libres", lambda d: min(d) > 300))
    r = {}
    for nom, sorte, loin in (("au milieu des paragraphes", "milieu", 0), ("à la fin des paragraphes", "fin", 0),
                             ("à la fin des paragraphes, à plus de 300 pixels du bord", "fin", 300)):
        c = [(x, d) for x, q, d in v if q == sorte and x["retrait"] > loin]
        r[nom] = {"visibles": len(c), "en m ou g": mg(c)}
        for quoi, garde in gardes:
            w = [y for y in c if garde(y[1])]
            a = {n: [attendues[n][x["page"]] for x, _ in w] for n in marques}
            r[nom][quoi] = {"lignes": len(w), "en m ou g": mg(w), "attendues": {n: round(sum(y for y in z if y is not None), 1) for n, z in a.items()}}
    for quoi, garde in gardes[:2]:
        sans = {x["cle"] for x, q, d in v if q == "milieu" and garde(d)}
        t = P.trois_mesures([x for x in fiches if x["cle"] not in sans], marques)
        r["les trois réponses, sans les lignes du milieu qui ont " + quoi] = {
            "réponses": " / ".join((*reponses(t), CONCLURE(*reponses(t)))), "loin du bord, taux": t["loin du bord, taux"]}
    return r


def scribes_simules(fiches, F):
    connu, groupes = {"pleines": True}, P.lignes_a_redistribuer(fiches, F)
    # « entier » : le mot de la page dépassait le bord, m ou g le raccourcit et sa ligne finit plus tôt. « déjà raccourci » : le mot entier
    # dépassait de `gain` pixels de plus que celui de la page, et sa ligne finit là où elle finit sur la page.
    plus_long = lambda x, gain: {**x, "reste": (x["retrait"] if x["reste"] is None else x["reste"]) - gain}
    deja = {gain: [([plus_long(x, gain) for x in v], fins) for v, fins in groupes] for gain in (20, 30, 40)}
    cas = {("la place ne compte pas", None, "m et g plus larges de %d pixels" % large): (groupes, {**connu, "large": large}) for large in (5, 12)}
    for part, combien in ((1, "la place explique tout"), (.5, "la place explique une fin sur deux"), (.25, "la place explique une fin sur quatre")):
        for mini, mots in ((1, "mots de toute longueur"), (3, "mots de trois signes et plus"), (4, "mots de quatre signes et plus"),
                           (5, "mots de cinq signes et plus")):
            for gain in deja:
                for large in (5, 12):
                    detail = "%s, %d pixels gagnés, m et g plus larges de %d pixels" % (mots, gain, large)
                    s = {**connu, "large": large, "part": part, "mini": mini, "gênées": 1 / 2}
                    cas["le mot de la page est le mot entier", combien, detail] = groupes, {**s, "gain": gain + large}
                    cas["le mot de la page est déjà raccourci", combien, detail] = deja[gain], {**s, "gain": large}
    with Pool(3) as piscine:
        v = piscine.map(P.essayer, list(cas.values()), chunksize=1)
    r = {}
    for (facon, combien, detail), x in zip(cas, v):
        q, fin = [x[k] for k in x if k[:2] in ("1.", "2.", "3.")], x["la faute de place est"]
        d = r.setdefault(facon, {})
        (d.setdefault(combien, {}) if combien else d)[detail] = {
            "nos trois réponses": fin["appuyée"], ECARTEE: fin[ECARTEE], **{n: y[n] for n, y in zip(NOUS, q)},
            "taux": x["taux"], "score de la place": x["score de la place"], "score de la fin": x["score de la fin"]}
    return r


def main():
    T, carte = {n: P.R.lire(n) for n in P.TEXTES}, P.ouvrir_la_carte()
    fiches, F = P.mesurer_les_places(P.placer(T["ZL"], carte)), P.finales(T)
    marques = {n: (lambda n: lambda x: P.en_mg(F[n].get(x["cle"])))(n) for n in P.TEXTES}
    assert reponses(P.trois_mesures(fiches, marques)) == NOUS
    return {"sans une feuille": sans_une_feuille(fiches, marques), "avec une autre limite": autres_limites(fiches, marques),
            "à longueur égale": a_longueur_egale(fiches, F),
            "loin du bord, scribe 1 moins scribes 2 et 3": scribe_1_et_les_autres(fiches, marques),
            "très loin du bord, à la fin des paragraphes": tres_loin_du_bord(T, fiches, marques),
            "devant un dessin, dans la ligne": devant_un_dessin(T),
            "lignes courtes du scribe 1 sur les photos": d_apres_les_photos(fiches, marques),
            "scribes simulés, sur 100 essais": scribes_simules(fiches, F)}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    chemin, r = os.path.join(ICI, "APRES_COUP.json"), json.loads(json.dumps(main()))
    if sys.argv[1:]:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print("APRES_COUP.json", "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("APRES_COUP.json écrit. Nos trois réponses, sur 100 essais :")
    for facon, x in r["scribes simulés, sur 100 essais"].items():
        for combien, y in x.items() if "nos trois réponses" not in next(iter(x.values())) else ((facon, x),):
            q = [z["nos trois réponses"] for z in y.values()]
            print("  %s, %s : %s à %s" % (facon, combien, min(q), max(q)))
