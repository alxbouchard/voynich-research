#!/usr/bin/env python3
"""Étude 173, témoins. Dans de vrais registres du Moyen Âge, le blanc du bout de la ligne suit-il la largeur du mot suivant ?

    python3 -B registres.py Database.zip labels.zip     écrit REGISTRES.json

Database.zip : 17 cartulaires des XIIe-XIVe siècles, projet HOME-Alcar (CC BY 4.0, voir METHODS.md). labels.zip : les courriers de Nuremberg de
l'étude 169, six scribes. Aucune des deux archives n'est copiée dans le dépôt. Même mesure que suivant.py. Les registres ne donnent que la
largeur des lignes : la largeur naturelle des mots vient donc du nombre de fois que chaque lettre apparaît dans chaque ligne.
Bibliothèque standard, aucun réseau.
"""
import bisect, json, os, random, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from multiprocessing import Pool
from statistics import mean, median, pstdev

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path[:0] = [ICI, os.path.join(RACINE, "research", "2026-12-25-scribes-de-nuremberg")]
import suivant as S                                                        # noqa: E402

MOT = re.compile(r"[^\W_]+(?:[’'][^\W_]+)*¬?|¬")                           # un mot de l'édition ; « ¬ » : il est coupé au bout de la ligne
FREQUENT, TOURS, CRETE, PAGE = 60, 4, 9, 6                                 # lettre vue 60 fois ; passages ; retenue ; lignes par page
TIRAGES, SCRIBES, GRAND = 2000, ("1", "2", "6", "7", "8", "9"), 2200       # scribes de Nuremberg de l'étude 169 ; lignes d'un grand registre
TRANCHES, LIVRES, PETITS = 14, 200, 400                                    # tranches de largeur ; livres tirés de chaque registre ; tirages pour chacun
ENTIERS = "sans les lignes au mot coupé"                                   # ce qui reste si l'on ôte les lignes dont le dernier mot est coupé


def page_xml(tache):
    """Un cartulaire, des pages : [(page et colonne, rang, début, bout, hauteur, mots, le dernier mot est-il coupé)]"""
    archive, noms = tache
    r = []
    with zipfile.ZipFile(archive) as z:
        for nom in noms:
            t = ET.fromstring(z.read(nom))
            q = t.tag.split("}")[0] + "}"
            for g, region in enumerate(t.iter(q + "TextRegion")):
                for k, l in enumerate(region.findall(q + "TextLine")):
                    b, u = l.find(q + "Baseline"), l.find("%sTextEquiv/%sUnicode" % (q, q))
                    texte = (u.text or "") if u is not None else ""
                    mots = [m for m in MOT.findall(texte) if m]
                    if b is None or not b.attrib.get("points") or not mots:
                        continue
                    points = [[int(float(x)) for x in p.split(",")] for p in b.attrib["points"].split()]
                    mots = [m for m in (m.strip("¬") for m in mots) if m]
                    if mots:
                        r.append(((nom.rsplit("/", 1)[1], g), k, points[0][0], points[-1][0], sum(p[1] for p in points) / len(points), mots,
                                  texte.rstrip().endswith("¬")))
    return noms[0].split("/")[1], r


def nuremberg(archive, carte):
    """Les six scribes de l'étude 169, livres 2 à 5 : une lettre, une page"""
    import nuremberg as N
    r = defaultdict(list)
    for t in N.lire(archive, (2, 3, 4, 5), carte):
        if t and t[0]["adresse"]:
            for l in N.corps(t):
                mots = [m for m in (N.signes(w, "S") for w in l["bruts"]) if m]
                if l["main"] in SCRIBES and mots:
                    r["Nuremberg N" + l["main"]].append(((l["page"], (l["livre"], l["lettre"])), l["i"], l["x0"], l["x1"], l["y"], mots, False))
    return r


def colonnes(lignes, unite):
    """Même forme que suivant.lire : [(unité, largeur moyenne d'un mot, lignes)]"""
    n = Counter(s for l in lignes for m in l[5] for s in m)
    ix = {s: i for i, s in enumerate(sorted(s for s in n if n[s] >= FREQUENT))}
    K = len(ix)                                                            # K : lettre rare ; K + 1 : blanc entre deux mots
    compte = lambda mots: Counter(ix.get(s, K) for m in mots for s in m) + Counter({K + 1: len(mots) - 1})
    X = [(compte(l[5]), l[3] - l[2]) for l in lignes]
    pages, P = defaultdict(list), [0.0] * len(X)
    for j, l in enumerate(lignes):
        pages[l[0]].append(j)
    echelle = [sum(y for _, y in X) / sum(sum(v.values()) for v, _ in X)] * len(X)
    for _ in range(TOURS):
        c = S.moindres_carres([(v, y, f) for (v, y), f in zip(X, echelle)], K + 2, CRETE * mean(echelle) ** 2)
        P = [sum(c[i] * x for i, x in v.items()) for v, _ in X]
        tout = sum(y for _, y in X) / sum(P)
        for v in pages.values():
            f = sum(X[j][1] for j in v) / sum(P[j] for j in v) if len(v) >= S.ASSEZ // 2 else tout
            for j in v:
                echelle[j] = f
    large = lambda m, j: echelle[j] * sum(c[i] * x for i, x in compte([m]).items())
    r = []
    for page, v in pages.items():
        if len(v) < PAGE:
            continue
        v.sort(key=lambda j: lignes[j][4])
        pleine, ecart = median(X[j][1] for j in v), median(lignes[b][4] - lignes[a][4] for a, b in zip(v, v[1:]))
        mot, C = mean(mean(large(m, j) for m in lignes[j][5]) for j in v), []
        for j, n in zip(v, v[1:] + [None]):
            l, m = lignes[j], lignes[n] if n is not None else None
            C.append(dict(bout=l[3], y=l[4], mots=len(l[5]), premier=large(l[5][0], j) / mot, repere=X[j][1] >= .8 * pleine, coupe=l[6],
                          suit=m is not None and m[1] > l[1] and .5 * ecart < m[4] - l[4] < 1.6 * ecart and X[j][1] >= .8 * pleine and X[n][1] >= .3 * pleine))
        r.append((unite(page), mot, C))
    return r


def comme_le_voynich(D, V, n, graine):
    """Un livre tiré d'un registre, avec les largeurs de premiers mots V du Voynich et n lignes. On tire des pages avec remise. Dans chacune, une ligne
    est gardée avec une chance égale à (part de sa largeur au Voynich / part au registre), ramenée à 1 au plus."""
    alea = random.Random(graine)
    bornes = [V[len(V) * k // TRANCHES] for k in range(1, TRANCHES)]
    ou = lambda w: bisect.bisect_right(bornes, w)
    la, ici = Counter(map(ou, V)), Counter(ou(x[1]) for x in D if V[0] <= x[1] <= V[-1])
    chance = {k: la[k] / ici[k] for k in ici}
    haut, unites, r = max(chance.values()), defaultdict(list), []
    for x in D:
        unites[x[3]].append(x)
    noms, tour = sorted(unites), 0
    while len(r) < n:
        tour += 1
        r += [(e, w, (tour, c), tour, q) for e, w, c, _, q in unites[alea.choice(noms)] if V[0] <= w <= V[-1] and alea.random() < chance[ou(w)] / haut]
    return r


def un_registre(tache):
    nom, lignes, V, n = tache
    C = colonnes(lignes, (lambda p: p[0]) if "Nuremberg" not in nom else str)
    r = {"%+d" % d: S.lien(S.paires(C, d), TIRAGES) for d in (-1, 0, 1, 2, 3)}
    D = S.paires(C, 1)
    r.update({"lignes lues": len(lignes), "bouts de ligne où le mot est coupé": sum(l[6] for l in lignes) / len(lignes), "selon le blanc": S.par_classe(D),
              "blanc, en mots": pstdev(x[0] for x in D), "premier mot, en mots": pstdev(x[1] for x in D)})

    def livres(D):
        L = [S.lien(comme_le_voynich(D, V, n, S.GRAINE + k), PETITS, k) for k in range(LIVRES)]
        return {"lien": mean(x["lien"] for x in L), "écart-type": pstdev(x["lien"] for x in L), "marges": [x["marge"] for x in L]}
    if len(D) >= GRAND:
        r["comme le Voynich"] = livres(D)
        if any(l[6] for l in lignes):
            D = S.paires([(u, m, [dict(l, suit=l["suit"] and not l["coupe"]) for l in v]) for u, m, v in C], 1)
            r[ENTIERS] = dict(S.lien(D, TIRAGES), **{"comme le Voynich": livres(D)})
    return nom, r


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    X = defaultdict(list)
    with zipfile.ZipFile(sys.argv[1]) as z:
        noms = sorted(n for n in z.namelist() if "/page/" in n and n.endswith(".xml"))
    par = defaultdict(list)
    for n in noms:
        par[n.split("/")[1]].append(n)
    lots = [(sys.argv[1], v[i:i + 25]) for v in par.values() for i in range(0, len(v), 25)]
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for nom, r in p.imap(page_xml, lots):
            X[nom] += r
        X.update(nuremberg(sys.argv[2], p.map))
        V, n = voynich()
        R = dict(p.imap_unordered(un_registre, [(nom, l, V, n) for nom, l in sorted(X.items(), key=lambda t: -len(t[1]))]))
    tels = {nom: r["comme le Voynich"] for nom, r in R.items() if "comme le Voynich" in r}
    entiers = {nom: R[nom].get(ENTIERS, R[nom])["comme le Voynich"] for nom in tels}      # Nuremberg : aucun mot coupé n'est marqué
    limites = {"%.3f" % (k / 1000): 100 * mean(mean(m[1] < k / 1000 for m in r["marges"]) for r in tels.values()) for k in range(30, 81, 5)}
    for r in [*tels.values(), *(r for r in entiers.values() if r not in tels.values())]:
        r["réponses, en %"] = {x: 100 * k / LIVRES for x, k in Counter(S.reponse({"marge": m}) for m in r.pop("marges")).items()}

    def ensemble(G, brut):
        tous = lambda f: {"moyenne": mean(map(f, G)), "le plus faible": min(map(f, G)), "le plus fort": max(map(f, G))}
        return {"lien tel quel": tous(brut), "lien, comme le Voynich": tous(lambda nom: G[nom]["lien"]),
                "réponses, en %": {x: mean(r["réponses, en %"].get(x, 0) for r in G.values()) for x in (S.OUI, S.NON, S.INDECIS, S.INVERSE)}}
    lien = lambda nom: R[nom]["+1"]["lien"]
    S.ecrire("REGISTRES.json", {"registres": R, "grands registres": dict(
        ensemble(tels, lien), nombre=len(tels), **{"« non » à tort selon la limite, en %": limites,
                                                 ENTIERS: ensemble(entiers, lambda nom: R[nom][ENTIERS]["lien"] if ENTIERS in R[nom] else lien(nom))})})


def voynich():
    """Les largeurs des premiers mots, triées, et le nombre de lignes utilisables. Aucun blanc n'est associé à un mot."""
    C = S.lire()
    return sorted(l["ZL"] for _, _, v in C for l in v if l["ZL"] and not l["ouvre"]), len(S.couples(C, 1, "rien"))


if __name__ == "__main__":
    main()
