#!/usr/bin/env python3
"""Des comptes ajoutés après le résultat, pour voir s'il tient et ce qu'il ne dit pas. Ils ne décident rien.
Ils reprennent les lignes, les mots, la mesure et les scribes simulés de fin.py. DEPOT et SORTIE : comme dans fin.py.

    python3 -B apres_coup.py               écrit APRES_COUP.json
    python3 -B apres_coup.py --verifier    recalcule et compare avec le fichier enregistré
"""
import csv, difflib, math, os, random, re, sys, unicodedata
from collections import Counter, defaultdict
from itertools import combinations, product
from multiprocessing import Pool

sys.dont_write_bytecode = True
import fin as F  # noqa: E402

TROIS, DEUX, DEDANS = "les trois ensemble", (F.AVANT, F.PAGE), "à l'intérieur des lignes"
DERNIERS = {F.EN_MG: lambda w: w[-1] in F.MG, F.AUTRES: lambda w: w[-1] not in F.MG}
REGLAGES = {"habitudes plus lisses": (40, 200, 100), "habitudes plus fines": (10, 50, 25)}
SANS = {"sans dam ni am": lambda w: "".join(w) not in ("dam", "am"), "sans les mots en q": lambda w: w[0] != "q",
        "seulement les mots en m": lambda w: w[-1] == "m", "seulement les mots d'au moins cinq signes": lambda w: len(w) > 4,
        "seulement les mots de deux à quatre signes": lambda w: len(w) < 5}
DEBUTS = {"q, ch, sh": ("q", "ch", "sh"), "q": ("q",), "ch, sh": ("ch", "sh"), "a, d, l, r": ("a", "d", "l", "r")}
FINS = {"ain, ar, al": ("ain, an", "ar", "al"), "ain": ("ain, an",), "ar": ("ar",), "al": ("al",), "or, ol, on": ("or, ol, on",), "y": ("y",), "am": ("am",),
        "autres m, g": ("autres m, g",)}
POEME = "research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
LIGNES = F.lignes


def avec_marge(par, calcul):
    """par : {feuille : compte}. Ce que donne le calcul sur la somme des comptes, avec sa fourchette, en ôtant une feuille à la fois"""
    tout = sum(par.values(), Counter())
    return arrondir(F.fourchette(lambda i, f: calcul(tout - par[f] if f else tout), [sorted(par)]))


def arrondir(v):
    return [round(x, 1) + 0.0 if math.isfinite(x) else None for x in v]


# ------------------------------------------------------------------ 1. un compte simple

def favorises(T, mots, indice):
    """pour chaque mot, les premiers signes que sa place favorise : plus attendus là qu'ailleurs, d'après le même calcul que fin.py"""
    signes, vus = sorted({w[0] for _, w in mots}), {}
    for p, _ in mots:
        cle = p[1], p[3 if indice == F.AVANT else 2]
        if cle not in vus:
            vus[cle] = {b for b in signes if F.attente(T, indice, p, b) > 1}
        yield vus[cle]


def compte_simple(T, mots, indice):
    """les mots dont la place favorise le premier signe ; le même compte, en moyenne, si l'on mêlait leurs premiers signes ; les mots"""
    c, bons = Counter(w[0] for _, w in mots), list(favorises(T, mots, indice))
    return [sum(w[0] in x for (_, w), x in zip(mots, bons)), sum(c[b] for x in bons for b in x) / len(mots), len(mots)]


def au_plus_pres(T, mots, indice):
    """Le même écart, mais chaque mot n'est comparé qu'aux autres mots du groupe lus sur sa page (mot d'avant) ou sur sa feuille pliée (page).
    {feuille : compte}. Un mot seul sur sa page ou sur sa feuille est laissé de côté."""
    ou, par, r = 0 if indice == F.AVANT else 1, defaultdict(Counter), defaultdict(Counter)
    for p, w in mots:
        par[p[ou]][w[0]] += 1
    for (p, w), x in zip(mots, favorises(T, mots, indice)):
        c, n = par[p[ou]], sum(par[p[ou]].values()) - 1
        if n:
            r[p[1]].update({"mots": 1, "vus": w[0] in x, "autres": (sum(c[b] for b in x) - (w[0] in x)) / n})
    return r


def comptes_simples(T, bouts):
    r, pres = {}, {}
    for i, t in product(DEUX, F.TEXTES):
        for nom in (DEDANS, *DERNIERS):
            g = {h: T[t, h].lisibles() if nom == DEDANS else bouts[t, h, nom] for h in F.SCRIBES}
            v = {"scribe " + h: compte_simple(T[t, h], g[h], i) for h in F.SCRIBES}
            v[TROIS] = [sum(x) for x in zip(*v.values())]
            for qui, (vus, meles, n) in v.items():
                r.setdefault(i, {}).setdefault(nom, {}).setdefault(qui, {})[t] = [round(100 * vus / n, 1), round(100 * meles / n, 1), n]
            if nom != DEDANS:
                par = {(h, f): c for h in F.SCRIBES for f, c in au_plus_pres(T[t, h], g[h], i).items()}
                pres.setdefault(i, {}).setdefault(nom, {})[t] = avec_marge(par, lambda c: 100 * (c["vus"] - c["autres"]) / c["mots"])
    return r, pres


# ------------------------------------------------------------------ 2. les premiers signes, et 3. les fins

def debuts(T, bouts):
    """sur 100 derniers mots : ceux qui commencent ainsi ; ceux qu'on attendrait, d'après les mots de l'intérieur qui suivent la même fin de mot,
    sur les autres feuilles du scribe"""
    r = {}
    for nom, t in product(DERNIERS, F.TEXTES):
        for qui, mains in F.GROUPES.items():
            vus, prevus, n = Counter(), Counter(), 0
            for h in mains:
                S = T[t, h].suite
                for (_, f, _, e), w in bouts[t, h, nom]:
                    m = S[None][e, None] - S[f][e, None]
                    n += m > 0
                    for k, signes in DEBUTS.items() if m else ():
                        vus[k] += w[0] in signes
                        prevus[k] += sum(S[None][e, b] - S[f][e, b] for b in signes) / m
            r.setdefault(nom, {}).setdefault(qui, {})[t] = {k: [round(100 * vus[k] / n), round(100 * prevus[k] / n)] for k in DEBUTS}
    return r


def debuts_de_parents(T, bouts):
    """Les derniers mots en am ou om, sur 100 : [vus ; attendus d'après tous les mots de l'intérieur ; attendus d'après ceux qui finissent par la même
    voyelle, puis r, l ou n ; écart avec ces derniers ; bas ; haut]. Attendus : comme dans debuts"""
    r = {}
    for t in F.TEXTES:
        par = {k: defaultdict(Counter) for k in DEBUTS}
        for h in F.SCRIBES:
            S = {o: defaultdict(Counter) for o in ("a", "o")}
            for (_, f, _, e), w in T[t, h].lisibles():
                if F.finale(w) and w[-1] != "m":
                    for x in (None, f):
                        S[F.finale(w)[1]][x].update([(e, w[0]), (e, None)])
            for (_, f, _, e), w in (x for x in bouts[t, h, F.EN_MG] if F.finale(x[1])):
                tous, memes = T[t, h].suite, S[F.finale(w)[1]]
                n, m = (c[None][e, None] - c[f][e, None] for c in (tous, memes))
                for k, signes in DEBUTS.items() if n and m else ():
                    a, b = (sum(c[None][e, x] - c[f][e, x] for x in signes) for c in (tous, memes))
                    par[k][h, f].update({"mots": 1, "vus": w[0] in signes, "tous": a / n, "memes": b / m})
        for k, v in par.items():
            c = sum(v.values(), Counter())
            r.setdefault(t, {})[k] = [round(100 * c[x] / c["mots"]) for x in ("vus", "tous", "memes")] + avec_marge(
                v, lambda c: 100 * (c["vus"] - c["memes"]) / c["mots"])
    return r


def fins_par_place(T):
    """{place : {feuille : fins des mots}}. Les trois premières places sont celles de RESULTAT.json."""
    r = defaultdict(lambda: defaultdict(Counter))
    for k, L in enumerate(T.lignes):
        for i in (i for i in range(1, len(L["mots"])) if T.utile(k, i)):
            loin, x = len(L["mots"]) - 1 - i, Counter([F.fin(L["mots"][i]), "mots"])
            if loin < 2 and (loin or F.suivie(L) or L["fin"]):
                r["avant-dernier" if loin else "dernier" if F.suivie(L) else "dernier du paragraphe"][L["feuille"]] += x
            if loin and L["seps"][i] == "|":
                r["avant un dessin"][L["feuille"]] += x
    return r


def ecart(r, a, b, fins):
    """la part de ces fins à la place a, moins leur part à la place b, en points"""
    par = {f: Counter({(ou, k): r[ou][f][k] for ou in (a, b) for k in (*fins, "mots")}) for f in {*r[a], *r[b]}}
    return avec_marge(par, lambda c: 100 * (sum(c[a, k] for k in fins) / c[a, "mots"] - sum(c[b, k] for k in fins) / c[b, "mots"]))


def fins(T):
    r = {}
    for h, t in product(F.SCRIBES, F.TEXTES):
        x, v = fins_par_place(T[t, h]), {}
        for a, b in (("dernier", "avant-dernier"), ("dernier du paragraphe", "dernier"), ("avant un dessin", "avant-dernier")):
            if sum(c["mots"] for c in x[a].values()) > 100:
                v[a + " moins " + b] = {k: ecart(x, a, b, f) for k, f in FINS.items()}
        r.setdefault("scribe " + h, {})[t] = v
    return r


# ------------------------------------------------------------------ 4. deux petits mots écrits sans blanc ?

def seuls(T):
    """les mots d'au moins deux signes, finis par r ou l, que ce scribe écrit à l'intérieur de ses lignes"""
    return {w for _, w in T.dedans if w[-1] in ("r", "l")}


def colle(w, connus):
    """le premier de deux mots collés : un mot connu en r ou l, puis am, ar, al, ain... ; None sinon"""
    f = F.finale(w) if F.bon(w) else None
    return f[0] if f and f[1] == "a" and f[0] in connus else None


def colles(T):
    """Après un mot connu en r ou l, la petite suite am, ar, al, ain... : [collée à lui ; collée ou séparée ; en % ; bas ; haut], selon la place"""
    connus, r = seuls(T), {}
    for L in T.lignes:
        m, n = L["mots"], len(L["mots"])
        for i in range(1, n):
            f, loin = F.finale(m[i]) if F.bon(m[i]) else None, n - 1 - i
            ou = "ailleurs dans la ligne" if loin else "au bout" if F.suivie(L) else "au bout du paragraphe" if L["fin"] else None
            un = colle(m[i], connus) is not None
            if ou and f and f[1] == "a" and (un or not f[0] and m[i - 1] in connus and L["seps"][i - 1] != "|"):
                for quoi in ("", ", am seul" if f[2] == "m" else ", sans am"):
                    r.setdefault(ou + quoi, defaultdict(Counter))[L["feuille"]].update({"deux": 1, "un": un})
    return {c: [sum(x["un"] for x in v.values()), sum(x["deux"] for x in v.values()), *avec_marge(v, lambda c: F.rapport(100 * c["un"], c["deux"]))]
            for c, v in sorted(r.items())}


def couper(L, connus):
    """la même ligne, avec un espace dans les mots collés"""
    mots, seps = [], []
    for w, s in zip(L["mots"], [*L["seps"], None]):
        x = colle(w, connus)
        mots += [x, w[len(x):]] if x else [w]
        seps += [".", s] if x else [s]
    return dict(L, mots=mots, seps=seps[:-1])


# ------------------------------------------------------------------ 5. l'épreuve refaite autrement

def epreuve(T, garde=lambda w: True, am=False):
    """les deux parts du lien ; puis, devant am, la part « r, l ou n » et la part « mot entier »"""
    d, r = {c: [x for x in v.derniers() if x[1][-1] in F.MG and garde(x[1])] for c, v in T.items()}, {}
    mains = [h for h in F.SCRIBES if ("ZL", h) in T]
    for t in F.TEXTES:
        g = {(h, i): F.liens(T[t, h], d[t, h], i) for h, i in product(mains, DEUX)}
        for nom, v in {**{"scribe " + h: [h] for h in mains}, TROIS: mains}.items():
            x = {i: arrondir(F.part_du_lien([g[h, i] for h in v])) for i in DEUX}
            if am and len(v) == 1:
                x.update({"devant am, " + q: arrondir(y) for q, y in F.devant(T[t, v[0]], d[t, v[0]]).items() if q in ("r, l ou n", "mot entier")})
            r.setdefault(nom, {})[t] = x
    return r


def terrains(sauf=None):
    return {(t, h): F.Terrain(t, h) for t, h in product(F.TEXTES, F.SCRIBES) if h != sauf}


def refaire(comment):
    """une façon de refaire l'épreuve ; chacune dans son processus, car elle change les réglages ou les lignes de fin.py"""
    if comment == POEME:
        return vers()
    if comment in REMISES:
        return remettre(*REMISES[comment])
    if comment == "coupés":
        connus = {c: seuls(x) for c, x in terrains().items()}
        F.lignes = lambda t, h: [couper(L, connus[t, h]) for L in LIGNES(t, h)]
        return epreuve(terrains(), am=True)
    if comment in REGLAGES:
        F.VOISIN, F.FEUILLE, F.FEUILLET = REGLAGES[comment]
    return epreuve(terrains(comment), SANS.get(comment, lambda w: True))[TROIS]


# ------------------------------------------------------------------ 6. des scribes simulés de plus

DEUX_MOTS, DEBUT_AUSSI, TIRAGES = "réserve, le mieux placé de deux mots", "r, l ou n remplacé, et parfois le début", 100
# combien de mots le scribe compare ; d'après quels indices il choisit ; les prend-il parmi ceux de la même feuille pliée ?
REMISES = {"les vrais mots": (0, DEUX, False), "le mieux placé de deux mots": (2, DEUX, False), "le mieux placé de trois mots": (3, DEUX, False),
           "le mieux placé de trois mots, d'après le seul mot d'avant": (3, DEUX[:1], False),
           "le mieux placé de trois mots de la même feuille, d'après le seul mot d'avant": (3, DEUX[:1], True)}
AU_MILIEU = "les trois ensemble, au milieu : [mot d'avant dans ZL ; dans IT ; page dans ZL ; dans IT]"


class Livre(F.Livre):
    changes = 0                                          # les mots dont le début a changé

    def mot(self, geste, v, x):
        if geste == DEUX_MOTS:
            return max((self.alea.choice(self.en_m) for _ in range(2)),
                       key=lambda y: math.prod(F.attente(self.T["ZL"], i, self.lieu[x[0]], y[2][0]) for i in DEUX))[2:]
        m = super().mot(F.RLN, v, x)                     # six fois sur dix, q tombe, et ch ou sh devient d, a ou l : ce qu'on voit au bout des lignes
        if m and m[0][0] in ("q", "ch", "sh") and self.alea.random() < 0.6:
            neuf = () if m[0][0] == "q" else (self.alea.choice("dal"),)
            m = tuple(neuf + w[1:] if len(w) > 2 else w for w in m)
            self.changes += 1
        return m


def simuler(numero):
    livres, r = {h: Livre(h, numero) for h in F.SCRIBES}, {}
    for g in (DEUX_MOTS, DEBUT_AUSSI):
        ecrits = {h: L.ecrire({g: 1}, None) for h, L in livres.items()}
        lus = {t: F.tout_lire({h: F.lire_derniers(L.T[t], ecrits[h][t]) for h, L in livres.items()}) for t in (*F.TEXTES, F.SURS)}
        r[g] = {"dit": {nom: F.ensemble(lus, nom) for nom in F.GROUPES}, "rln": {h: F.repondre(lus, ("scribe " + h, "devant"))["r, l ou n"] for h in F.SCRIBES},
                "parts": [lus[t][TROIS, i][F.EN_MG][0] for i in DEUX for t in F.TEXTES],
                "changés": 100 * sum(L.changes for L in livres.values()) / sum(L.combien for L in livres.values())}
    return r


def remettre(combien, selon, voisins):
    """Aux vraies places, d'autres mots de la vraie liste des derniers mots en m ou g de ce scribe : à chaque place, le mieux placé de deux, ou de trois,
    tirés au sort, d'après les deux transcriptions. Seules comptent les lignes qu'elles finissent toutes deux par m ou g. Avec 0, les vrais mots.
    voisins : les mots viennent de la même feuille ; un mot seul sur sa feuille y reste"""
    T, lus, alea = terrains(), {t: {} for t in F.TEXTES}, random.Random("%d %d" % (F.GRAINE, combien))
    bouts = {c: {(p[0], x.lignes[p[2]]["num"]): (p, w) for p, w in x.derniers()} for c, x in T.items()}
    mg = {c: {l: x for l, x in v.items() if x[1][-1] in F.MG} for c, v in bouts.items()}
    en_mg = {h: [(x, mg["IT", h][l]) for l, x in mg["ZL", h].items() if l in mg["IT", h]] for h in F.SCRIBES}
    for t, i in product(F.TEXTES, DEUX):
        autres = [F.liens(T[t, h], [x for x in bouts[t, h].values() if x[1][-1] not in F.MG], i) for h in F.SCRIBES]
        lus[t][TROIS, i] = {F.AUTRES: F.part_du_lien(autres)}
    dits, parts = [], []
    for _ in range(TIRAGES if combien else 1):
        mis = {}
        for h, v in en_mg.items():
            pris = []
            for j, x in enumerate(v):
                autres = [k for k in range(len(v)) if k != j and (not voisins or v[k][0][0][1] == x[0][0][1])] if combien else []
                pris.append(max((v[k] for k in alea.sample(autres, min(combien, len(autres)))), default=x, key=lambda y: math.prod(
                    F.attente(T[t, h], i, x[n][0], y[n][1][0]) for i in selon for n, t in enumerate(F.TEXTES))))
            mis.update({(t, h): [(x[n][0], y[n][1]) for x, y in zip(v, pris)] for n, t in enumerate(F.TEXTES)})
        for t, i in product(F.TEXTES, DEUX):
            lus[t][TROIS, i][F.EN_MG] = F.part_du_lien([F.liens(T[t, h], mis[t, h], i) for h in F.SCRIBES])
        dits.append(F.ensemble({**lus, F.SURS: lus["ZL"]}, TROIS))
        parts.append([lus[t][TROIS, i][F.EN_MG][0] for i in DEUX for t in F.TEXTES])
    return {"mots": sum(map(len, en_mg.values())), "réponses, sur 100 tirages": F.sur_cent(dits), AU_MILIEU: [F.milieu(x, (0.5,))[0] for x in zip(*parts)]}


def resumer(livres):
    return {g: {"livres": len(livres), "débuts changés, en %": round(sum(x[g]["changés"] for x in livres) / len(livres)),
                "réponses, sur 100 livres": {nom: F.sur_cent([x[g]["dit"][nom] for x in livres]) for nom in F.GROUPES},
                AU_MILIEU: [F.milieu([x[g]["parts"][j] for x in livres], (0.5,))[0] for j in range(4)],
                "devant am, r, l ou n": {"scribe " + h: F.sur_cent([x[g]["rln"][h] for x in livres]) for h in F.SCRIBES}} for g in livres[0]}


# ------------------------------------------------------------------ 7. de vrais vers, puis trois autres comptes

def vers():
    """Un poème latin du Moyen Âge : un vers joue une ligne, une plante une page, quatre plantes une feuille. Ses fins de vers ont des fins de mot à elles,
    comme m et g au bout des lignes : on garde les fins d'une à trois lettres au moins trois fois plus fréquentes là qu'à l'intérieur."""
    with open(os.path.join(F.RACINE, POEME), encoding="utf-8") as f:
        v, lignes = list(csv.DictReader(f, delimiter="\t")), []
    for avant, a, apres in zip([None, *v], v, [*v[1:], None]):
        lettres = unicodedata.normalize("NFD", a["texte_edite"].lower()).replace("æ", "ae").replace("œ", "oe")
        mots = [tuple(w) for w in re.findall("[a-z]+", re.sub("[\u0300-\u036f]", "", lettres))]
        if len(mots) > 2 and avant and avant["notice"] == a["notice"]:                    # le premier vers d'une plante est mis à part
            lignes.append({"page": a["notice"], "feuille": "feuille %d" % ((int(a["notice"]) - 1) // 4), "mots": mots, "seps": ["."] * (len(mots) - 1),
                           "retour": bool(apres) and apres["notice"] == a["notice"], "fin_nette": True})
    F.lignes = lambda t, h: lignes
    T, bout, dedans = F.Terrain("latin", ""), Counter(), Counter()
    d = T.derniers()
    for c, mots in ((bout, d), (dedans, T.dedans)):
        c.update("".join(w[-n:]) for _, w in mots for n in (1, 2, 3) if len(w) > n)
    fins = tuple(sorted(x for x, n in bout.items() if n >= 25 and n / len(d) >= 3 * (dedans[x] + 1) / len(T.dedans)))

    def a_ces(w):
        return any(len(w) > len(e) and "".join(w).endswith(e) for e in fins)
    pris, r = {"derniers mots qui ont ces fins": [x for x in d if a_ces(x[1])], F.AUTRES: [x for x in d if not a_ces(x[1])]}, {}
    for i in DEUX:
        r["part du lien, " + i] = {nom: arrondir(F.part_du_lien([F.liens(T, v, i)])) for nom, v in pris.items()}
    return {"vers": len(d), "fins": " ".join(fins), "derniers mots qui ont ces fins": len(pris["derniers mots qui ont ces fins"]), **r,
            "mots de l'intérieur : [ceux qui ont ces fins ; tous]": [sum(a_ces(w) for _, w in T.dedans), len(T.dedans)],
            "ce que les mots de l'intérieur gardent du lien prévu, en %": {i: round(100 * T.etalon(i)[None]) for i in DEUX}}


def varietes(T, bouts):
    r = {}
    for nom, h, t in product(DERNIERS, F.SCRIBES, F.TEXTES):
        v, dedans = [w for _, w in bouts[t, h, nom]], {w for _, w in T[t, h].dedans}
        r.setdefault(nom, {}).setdefault("scribe " + h, {})[t] = [len(v), len(set(v)), sum(w not in dedans for w in v)]
    return r


def parents(T, bouts):
    """Sur 100 derniers mots en am ou om, ceux qui ont un parent (même début, même voyelle, puis r, l ou n) à l'intérieur d'une autre ligne de leur page ;
    le même compte, en moyenne, si l'on mêlait ces mots entre les bouts de ligne du scribe ; les mots"""
    r = {}
    for t in F.TEXTES:
        vus = meles = n = 0
        for h in F.SCRIBES:
            page, d = defaultdict(lambda: defaultdict(set)), [(p, F.finale(w)[:2]) for p, w in bouts[t, h, F.EN_MG] if F.finale(w)]
            for p, w in T[t, h].dedans:
                if F.finale(w) and w[-1] != "m":
                    page[p[0]][F.finale(w)[:2]].add(p[2])
            c = Counter(x for _, x in d)
            n += len(d)
            for p, x in d:
                vus += bool(page[p[0]][x] - {p[2]})
                meles += sum(m for y, m in c.items() if page[p[0]][y] - {p[2]}) / len(d)
        r[t] = [round(100 * vus / n, 1), round(100 * meles / n, 1), n]
    return r


def pari():
    """Le pari de l'étude 59, dans le dernier cahier (f103 à f116) : ce qui finit les mots faits d'au moins un signe, de da, puis de i s'il y en a, et de
    r, l, n ou m, quand ZL et IT les lisent pareil"""
    IT, r = {(L["page"], L["num"]): L["mots"] for L in F.R.lire("IT")}, {"au bout des lignes": Counter(), DEDANS: Counter()}
    r["au bout des lignes, sans les fins de paragraphe"] = Counter()
    for L in F.R.lire("ZL"):
        a, b = L["mots"], IT.get((L["page"], L["num"]), [None])
        if 103 <= int(re.match(r"f(\d+)", L["page"])[1]) <= 116:
            memes = [w for x in difflib.SequenceMatcher(None, a[1:-1], b[1:-1], autojunk=False).get_matching_blocks() for w in a[1:-1][x.a:x.a + x.size]]
            bout = a[-1:] if a[-1] == b[-1] else []
            for ou, mots in zip(r, (bout, memes, [] if L["fin"] else bout)):
                for w in mots:
                    f = F.finale(w) if F.bon(w) else None
                    if f and f[1] == "a" and f[0][-1:] == ("d",) and len(f[0]) > 1:
                        r[ou]["".join(w[len(f[0]) + 1:])] += 1
    return {ou: {"mots": sum(c.values()), **dict(sorted(c.items(), key=lambda x: (-x[1], x[0])))} for ou, c in r.items()}


def redites():
    """Dans les paragraphes, les suites de mots bien lus, sur une même page, qu'on lit au moins deux fois à l'identique : {longueur : [suites ; celles qu'un
    bout de ligne ne coupe pas toujours au même endroit]}"""
    r = {}
    for t in F.TEXTES:
        mots = [(w, L["page"], i == len(L["mots"]) - 1) for L in F.R.lire(t) for i, w in enumerate(L["mots"])]
        for n in range(3, 6):
            suites = defaultdict(list)
            for x in zip(*(mots[j:] for j in range(n))):
                if len({page for _, page, _ in x}) == 1 and not any(s in ("*", "?") for w, _, _ in x for s in w):
                    suites[tuple(w for w, _, _ in x)].append(tuple(bout for _, _, bout in x[:-1]))
            deux = [v for v in suites.values() if len(v) > 1]
            r.setdefault(t, {})["%d mots" % n] = [len(deux), sum(len(set(v)) > 1 for v in deux)]
    return r


def temoins():
    """Le témoin qui montrerait une fin changée, dans les paragraphes : un passage lu deux fois, avec un mot en m ou g au bout d'une ligne d'un côté, et un
    mot quelconque, pas au bout d'une ligne, de l'autre ; tous les autres mots sont les mêmes. {longueur : passages}"""
    r = {}
    for t in F.TEXTES:
        mots = [(w, L["page"], i == len(L["mots"]) - 1) for L in F.R.lire(t) for i, w in enumerate(L["mots"])]
        for n in range(3, 6):
            en_mg, autres = set(), set()
            for x in zip(*(mots[j:] for j in range(n))):
                if len({page for _, page, _ in x}) == 1 and not any(s in ("*", "?") for w, _, _ in x for s in w):
                    for j, (w, _, bout) in enumerate(x):
                        if not bout or w[-1] in F.MG:
                            (en_mg if bout else autres).add((j, tuple(y for k, (y, _, _) in enumerate(x) if k != j)))
            r.setdefault(t, {})["%d mots" % n] = len(en_mg & autres)
    return r


def sans_blancs(n=12):
    """Les mêmes suites, mais signe par signe, sans compter les blancs. La plus longue qu'un bout de ligne ne coupe pas au même endroit dans ses deux
    passages : {transcription : [signes ; premier passage ; second]}. « / » : bout de ligne. n : on ne cherche rien de plus court"""
    r = {}
    for t in F.TEXTES:
        S, vus, trouves = [], defaultdict(list), set()
        for L in F.R.lire(t):
            for i, w in enumerate(L["mots"], 1):
                S += [(b, "%s.%d" % (L["page"], L["num"]), L["page"], "" if j < len(w) else " " if i < len(L["mots"]) else " / ") for j, b in enumerate(w, 1)]

        def suite(a, b):
            """les deux passages continuent-ils de même, chacun sur sa page ?"""
            return b < len(S) and S[a][0] == S[b][0] not in ("*", "?")
        for i in range(len(S) - n + 1):
            if S[i][2] == S[i + n - 1][2] and not any(x[0] in ("*", "?") for x in S[i:i + n]):
                vus[tuple(x[0] for x in S[i:i + n])].append(i)
        for a, b in (x for v in vus.values() for x in combinations(v, 2)):
            while a and S[a - 1][2] == S[a][2] and S[b - 1][2] == S[b][2] and suite(a - 1, b - 1):
                a, b = a - 1, b - 1
            k = n
            while suite(a + k, b + k) and S[a + k][2] == S[a][2] and S[b + k][2] == S[b][2]:
                k += 1
            if any((S[a + j][3] == " / ") != (S[b + j][3] == " / ") for j in range(k - 1)):
                trouves.add((-k, a, b))
        k, *deux = min(trouves)
        r[t] = [-k] + ["%s %s" % (S[a][1], "".join(x[0] + x[3] for x in S[a:a - k]).strip()) for a in deux]
    return r


# ------------------------------------------------------------------ 8. la question 2, essayée sur d'autres derniers mots

def en_am(w):
    """ce que serait ce dernier mot, s'il avait cédé sa fin à am, ou pris am derrière lui : {geste : mot}"""
    f, r = F.finale(w), {F.ENTIER: w + ("a", "m")}
    if w[-1] == "y":
        r[F.Y] = w[:-1] + ("a", "m")
    if f and f[1] == "a":
        r[F.RLN] = f[0] + ("a", "m")
    return r


def essayer(cas):
    """Les vrais derniers mots d'un scribe qui ne finissent ni par m ni par g, mis en am : on sait donc ce qui précède am. D'abord les parts lues ; puis les
    réponses pour 25 mélanges d'autant de mots qu'il a de vrais derniers mots en am. part : les mots, sur cent, qui viennent d'un y ; les autres viennent
    d'un r, l ou n"""
    h, part, morceau = cas
    T, alea, dits = {t: F.Terrain(t, h) for t in F.TEXTES}, random.Random("%d %s %s %d" % (F.GRAINE, h, part, morceau)), []
    d = {t: {(p[0], x.lignes[p[2]]["num"]): (p, w) for p, w in x.derniers()} for t, x in T.items()}
    faux = {t: {g: {l: (p, en_am(w)[g]) for l, (p, w) in v.items() if w[-1] not in F.MG and g in en_am(w)} for g in (F.RLN, F.Y, F.ENTIER)}
            for t, v in d.items()}
    if part is None:
        return {t: {g: [len(x)] + [round(F.devant(T[t], list(x.values()))[q][0]) for q in F.QUATRE] for g, x in v.items()} for t, v in faux.items()}
    combien = sum(F.devant_am(w) is not None for _, w in d["ZL"].values())
    en_y, en_rln = (sorted(l for l in faux["ZL"][g] if l in faux["IT"][g]) for g in (F.Y, F.RLN))
    for _ in range(25):
        n = round(combien * part / 100)
        pris = [(F.Y, l) for l in alea.sample(en_y, n)] + [(F.RLN, l) for l in alea.sample(en_rln, combien - n)]
        dits.append(F.repondre_devant([F.devant(T[t], [faux[t][g][l] for g, l in pris]) for t in F.TEXTES]))
    return dits


def question_2(bassin):
    cas = [(h, None, 0) for h in F.SCRIBES] + [(h, p, n) for h in F.SCRIBES for p in (40, 60) for n in range(4)]
    vus, r = dict(zip(cas, bassin.map(essayer, cas, chunksize=1))), {}
    for h in F.SCRIBES:
        r["scribe " + h] = {"parts lues : [mots ; %s]" % " ; ".join(F.QUATRE): vus[h, None, 0]}
        for p in (40, 60):
            r["scribe " + h]["%d %% de y, les autres de r, l ou n : réponses sur 100 mélanges" % p] = {
                q: F.sur_cent([x[q] for n in range(4) for x in vus[h, p, n]]) for q in ("r, l ou n", "y")}
    return r


def calculer():
    facons = [*REMISES, POEME, "coupés", *REGLAGES, *SANS, *F.SCRIBES]
    with Pool(min(4, os.cpu_count() or 1), maxtasksperchild=1) as bassin:
        refaites = dict(zip(facons, bassin.map(refaire, facons, chunksize=1)))
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        livres = bassin.map(simuler, range(F.ESSAIS), chunksize=1)
        essais = question_2(bassin)
    T = terrains()
    bouts = {(*c, nom): [x for x in v.derniers() if garde(x[1])] for c, v in T.items() for nom, garde in DERNIERS.items()}
    simples, pres = comptes_simples(T, bouts)
    return {"1. sur 100 mots, ceux dont la place favorise le premier signe : [vus ; si on les mêlait ; mots]": simples,
            "1. les trois ensemble, le même écart face aux derniers mots de la même page (mot d'avant) ou de la même feuille pliée (page)": pres,
            "2. les premiers signes des derniers mots, en % : [vus ; attendus après la même fin de mot]": debuts(T, bouts),
            "2. les mêmes, en am ou om : [vus ; attendus ; attendus, mots en r, l ou n seulement ; écart ; bas ; haut]": debuts_de_parents(T, bouts),
            "3. les fins selon la place, écarts en points": fins(T),
            "4. un mot en r ou l, puis am, ar, al ou ain : [collés ; collés ou séparés ; en % ; bas ; haut]": {
                "scribe " + h: {t: colles(T[t, h]) for t in F.TEXTES} for h in F.SCRIBES},
            "4. l'épreuve, avec un espace dans ces mots collés": refaites["coupés"],
            "5. les trois ensemble, avec d'autres réglages ou sans certains mots": {x: refaites[x] for x in (*REGLAGES, *SANS)},
            "5. deux scribes ensemble": {"sans le scribe " + h: refaites[h] for h in F.SCRIBES}, "6. deux scribes simulés de plus": resumer(livres),
            "6. les vraies places, avec d'autres mots de la vraie liste": {x: refaites[x] for x in REMISES},
            "7. un poème latin": refaites[POEME],
            "8. les derniers mots : [mots ; mots différents ; mots jamais lus à l'intérieur, chez ce scribe]": varietes(T, bouts),
            "8. les derniers mots en am ou om qui ont un parent sur leur page : [en % ; si on les mêlait ; mots]": parents(T, bouts),
            "9. ce qui suit da dans les mots longs du dernier cahier": pari(),
            "9. les suites de mots lues deux fois à l'identique : [suites ; coupées à deux endroits]": redites(),
            "9. les mêmes, avec un mot en m ou g au bout d'une ligne d'un côté, n'importe quel mot de l'autre : suites": temoins(),
            "9. sans compter les blancs, la plus longue coupée à deux endroits : [signes ; premier passage ; second]": sans_blancs(),
            "10. la question 2, sur d'autres derniers mots mis en am": essais}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    chemin, r = os.path.join(os.environ.get("SORTIE") or F.ICI, "APRES_COUP.json"), F.texte(calculer()) + "\n"
    if sys.argv[1:] == ["--verifier"]:
        with open(chemin, encoding="utf-8") as f:
            ok = f.read() == r
        print("APRES_COUP.json", "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(r)
    print("APRES_COUP.json écrit")
