"""Deux feuillets d'une même feuille pliée partagent-ils plus de mots que deux feuillets voisins ?"""
import collections
from fractions import Fraction
import math
import random

import ivtff

LATIN = "voynich_phase28/data/source_texts/latin.txt"
AUTRES = ("face à face, autre feuille", "feuillet voisin, autre feuille", "autre paire")
MEME = "même feuille pliée"


def textes(edition):
    """Mots intérieurs de chaque page. Premier et dernier mot de ligne retirés."""
    meta, _, lignes = ivtff.charger(edition)
    info, page = {}, collections.defaultdict(list)
    for p, m in meta.items():
        k = ivtff.FOLIO.match(p)
        if k:
            info.setdefault((int(k[1]), k[2]), m)
    for l in lignes:
        k = ivtff.FOLIO.match(l["page"])
        if k:
            page[int(k[1]), k[2]] += [g for g in ivtff.mots(l)[1:-1] if ivtff.lisible(g)]
    return info, page


def verser_latin(info, page, ordre):
    """Même mise en page remplie de latin, dans l'ordre du livre ou feuille par feuille."""
    source = iter(ivtff.temoin(LATIN))
    cles = sorted(page)
    if ordre == "feuille":
        cles.sort(key=lambda k: (info[k]["Q"], info[k].get("B", ""), k))
    return {k: [next(source) for _ in page[k]] for k in cles}


def traits(mots, unite):
    if unite == "mots":
        return collections.Counter(mots)
    c = collections.Counter()
    for m in mots:
        m = "^" + m + "$"
        c.update(m[i:i + 3] for i in range(len(m) - 2))
    return c


def classe(a, b, info):
    (f, s), (g, t) = sorted((a, b))
    if f == g:
        return "recto et verso du même feuillet"
    if info[a].get("B") == info[b].get("B"):
        return "centre du cahier" if g == f + 1 else MEME
    if g == f + 1:
        return AUTRES[0] if (s, t) == ("v", "r") else AUTRES[1]
    return AUTRES[2]


def moyenne(v):
    return sum(v) / len(v) if v else None


def mesurer(info, page, unite="mots", tirages=4999, graine=1, details=False):
    pages = [k for k in sorted(page) if len(page[k]) >= 30
             and info[k].get("H") in tuple("1235") and info[k]["Q"] in "ABCDEFGMT"]
    compte = {k: traits(page[k], unite) for k in pages}
    total = collections.Counter()
    for c in compte.values():
        total.update(c)
    vecteur = {}
    for k, c in compte.items():
        v = {x: math.sqrt(n) for x, n in c.items() if total[x] >= 2}
        norme = math.sqrt(sum(x * x for x in v.values()))
        vecteur[k] = {x: n / norme for x, n in v.items()}
    strate = {k: info[k]["Q"] + info[k]["H"] for k in pages}
    paires = [(a, b) for j, b in enumerate(pages) for a in pages[:j] if strate[a] == strate[b]]
    y = [sum(n * vecteur[b].get(x, 0) for x, n in vecteur[a].items()) for a, b in paires]
    # Retirer la moyenne de chaque strate cahier x main et l'effet de la longueur des deux pages.
    ln = {k: math.log(len(page[k])) for k in pages}
    u = [ln[a] + ln[b] for a, b in paires]
    v = [ln[a] * ln[b] for a, b in paires]
    for col in (y, u, v):
        m = {s: moyenne(x) for s, x in ivtff.grouper(
            (strate[p[0]], z) for p, z in zip(paires, col)).items()}
        col[:] = [z - m[strate[p[0]]] for p, z in zip(paires, col)]
    uu, vv, uv = (sum(p * q for p, q in zip(*c)) for c in ((u, u), (v, v), (u, v)))
    uy, vy = (sum(p * q for p, q in zip(*c)) for c in ((u, y), (v, y)))
    d = uu * vv - uv * uv
    bu, bv = (uy * vv - vy * uv) / d, (vy * uu - uy * uv) / d
    y = [z - bu * p - bv * q for z, p, q in zip(y, u, v)]
    m = moyenne(y)
    ecart_type = math.sqrt(sum((z - m) ** 2 for z in y) / len(y))
    y = [z / ecart_type for z in y]

    lab = [classe(a, b, info) for a, b in paires]
    groupes = ivtff.grouper(zip(lab, range(len(paires))))
    ici = {"tout": lambda a, b: True,
           "herbier seul": lambda a, b: info[a].get("I") == info[b].get("I") == "H",
           "herbier, main 1": lambda a, b: info[a].get("I") == info[b].get("I") == "H"
           and info[a]["H"] == "1",
           "sans les cahiers M et T": lambda a, b: info[a]["Q"] not in "MT"}
    for q in sorted({info[k]["Q"] for k in pages}):
        ici["sans le cahier " + q] = lambda a, b, q=q: info[a]["Q"] != q
    choix = {}
    for nom, f in ici.items():
        r = [i for i, p in enumerate(paires) if f(*p)]
        choix[nom] = ([i for i in r if lab[i] == MEME], [i for i in r if lab[i] in AUTRES])

    # Hasard : redistribuer les feuillets entiers entre les places d'une même strate.
    table = {}
    for (a, b), z in zip(paires, y):
        table[a, b] = table[b, a] = z
    feuillets = {s: sorted({k[0] for k in v}) for s, v in
                 ivtff.grouper((strate[k], k) for k in pages).items()}
    rng = random.Random(graine)
    hasard, depasse_choix = collections.defaultdict(list), collections.Counter()
    obs = {c: moyenne([y[i] for i in r]) for c, r in groupes.items()}

    def contraste(valeurs, deux):
        a, b = ([valeurs[i] for i in r if valeurs[i] is not None] for r in deux)
        return moyenne(a) - moyenne(b)

    obs_choix = {c: contraste(y, r) for c, r in choix.items()}
    for _ in range(tirages):
        vers = {}
        for s in sorted(feuillets):
            m = feuillets[s][:]
            rng.shuffle(m)
            vers.update({(s, a): b for a, b in zip(feuillets[s], m)})
        place = {k: (vers[strate[k], k[0]], k[1]) for k in pages}
        z = [table.get((place[a], place[b])) for a, b in paires]
        for c, r in groupes.items():
            hasard[c].append(moyenne([z[i] for i in r if z[i] is not None]))
        for c, r in choix.items():
            depasse_choix[c] += contraste(z, r) >= obs_choix[c] - 1e-12
    sortie = dict(pages=len(pages), paires=len(paires), tirages=tirages, classes={
        c: dict(n=len(r), ecart=obs[c]) for c, r in groupes.items()})
    for c, x in sortie["classes"].items():
        if not c.startswith("recto"):                   # les deux faces d'un feuillet restent ensemble
            x.update(p=(sum(h >= obs[c] - 1e-12 for h in hasard[c]) + 1) / (tirages + 1),
                     hasard_95=ivtff.quantiles(hasard[c]))
    if details:
        sortie["meme_feuille_moins_autres_feuilles"] = {
            c: dict(ecart=obs_choix[c], p=(depasse_choix[c] + 1) / (tirages + 1),
                    n=[len(x) for x in choix[c]]) for c in choix}
        strates = {}
        for s in sorted(set(strate.values())):
            r = [i for i, p in enumerate(paires) if strate[p[0]] == s]
            deux = [i for i in r if lab[i] == MEME], [i for i in r if lab[i] in AUTRES]
            if all(deux):
                strates[s] = dict(ecart=contraste(y, deux), n=[len(x) for x in deux])
        sortie["par_cahier_et_main"] = strates
        faces = ivtff.grouper((paires[i][0][1] != paires[i][1][1], y[i]) for i in groupes[MEME])
        sortie["face_ouverte"] = {"même face de la feuille dépliée": moyenne(faces[True]),
                                  "faces opposées": moyenne(faces[False])}
    return sortie


def mains(edition="ZL"):
    """Combien de feuilles des cahiers D à G sont d'une seule main ? Hasard exact par appariement."""
    meta = ivtff.charger(edition)[0]
    main = {}
    for p, m in meta.items():
        k = ivtff.FOLIO.match(p)
        if k and m["Q"] in "DEFG":
            main[m["Q"], m["B"], int(k[1])] = m["H"]
    f = ivtff.grouper(((q, b), h) for (q, b, _), h in main.items())
    impair = lambda n: math.prod(range(1, n, 2))           # appariements possibles de n feuillets
    hasard = Fraction(1)
    for q in "DEFG":
        c = collections.Counter(h for (x, _, _), h in main.items() if x == q)
        hasard *= Fraction(math.prod(impair(n) for n in c.values()), impair(sum(c.values())))
    return dict(feuilles=len(f), une_seule_main=sum(len(set(v)) == 1 for v in f.values()),
                hasard=float(hasard), une_chance_sur=round(1 / hasard))


def calculer():
    r = {}
    for ed in ("ZL", "IT"):
        info, page = textes(ed)
        r[ed + ", mots"] = mesurer(info, page, details=True)
        r[ed + ", suites de trois signes"] = mesurer(info, page, "trois signes")
    info, page = textes("ZL")
    for ordre in ("livre", "feuille"):
        r[f"latin, copié dans l'ordre : {ordre}"] = mesurer(info, verser_latin(info, page, ordre))
    r["feuilles d'une seule main, cahiers D à G"] = mains()
    return r
