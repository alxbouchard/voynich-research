#!/usr/bin/env python3
"""Étude 167, calculs ajoutés APRÈS avoir vu le résultat. Exploratoires : ils ne changent aucune réponse du protocole.

A. LA FRAGILITÉ. Les réponses de chaque scribe tiennent-elles ? On les refait
   1. sans les lignes d'une feuille pliée, chacune à son tour (elle aide encore à connaître les mots ordinaires, comme dans la fourchette) ;
   2. sans quelques mots fréquents, ôtés aussi de l'intérieur des lignes : sinon on continuerait de les attendre en tête ;
   3. en ne comptant qu'une fois par feuille un même mot de tête en d, y ou s : on ne donne alors que le nombre de lignes au signe lu comme ajouté,
      car on attend toujours autant de mots, et la part monterait toute seule ;
   4. avec un autre poids que 200 pour l'enchaînement habituel des signes ;
   5. avec des listes « ajouté » et « changé » apprises sans les mots en d, y ou s ;
   6. en ne prenant pour mots ordinaires que le 2e mot des lignes, que le 2e et le 3e, ou que le 4e et les suivants ;
   7. dans un cas défavorable pour chaque réserve du protocole : les mots en a, k, t ou o qui manquent en tête de ligne ont reçu un signe ; ou ceux en yk
      et yt qui sont en trop avaient un autre premier signe ; ou ceux où un autre signe précède ch ou sh, et qui manquent, ont eu ce signe changé ; ou
      ces deux derniers cas à la fois. Ce n'est pas le pire possible : un scribe qui aurait choisi ses mots exprès tromperait bien plus l'épreuve.
   Puis deux témoins : la même mesure pour les autres signes qui ouvrent au moins vingt lignes en trop, et pour des mots en d, y ou s qui n'ouvrent pas
   la ligne (le 2e, le dernier). Là, il n'y a pas de surplus à expliquer : on donne la part de ces mots lue comme « signe ajouté ».
B. POUR 100 LIGNES, et non plus en part du surplus : les signes lus ajoutés, et les mots lus « déjà ainsi » en plus de l'ordinaire. Puis la longueur
   du premier mot : combien de signes de plus qu'un mot de l'intérieur de la page ?
C. LE BILAN DES MOTS. Combien de mots de chaque sorte ouvrent une ligne, et combien on en attendrait si ce premier mot était un mot comme les
   autres de sa page ? Un signe ajouté devant un mot fait disparaître ce mot de la tête des lignes. Un signe changé fait disparaître le mot d'origine.
D. LE MÊME MOT, sans aucun modèle. Un mot en ch ou sh qu'on lit aussi à l'intérieur : combien de fois porte-t-il un d, un y ou un s de plus, en tête de
   ligne et à l'intérieur ?
E. LE MOT COUPÉ. Le signe de tête serait-il la fin d'un mot coupé au bout de la ligne d'avant ? Cette ligne finirait alors par un signe qui ne ferme
   presque aucun mot (moins de 5 % des fois où on le lit).
F. LE DEUXIÈME MOT. Commence-t-il par ch ou sh aussi souvent qu'à l'intérieur des lignes, après le même premier mot ?
G. LE SIGNE À PART. Les lignes ordinaires où un d, un y ou un s ouvre la ligne, seul, séparé du mot suivant. La mesure les laisse de côté.
H. LE BIAIS. Des livres simulés comme dans l'étalonnage, où une partie du surplus est un signe ajouté et le reste des mots déjà ainsi. Quelle part ajoutée
   l'épreuve y lit-elle ? D'abord quand le signe n'est mis que devant ch ou sh, pour une vraie part de 30 à 70 %. Puis quand le scribe simulé fait ce
   que nous avons lu : chaque signe ajouté aussi souvent, et devant les mêmes sortes de mots.
I. QUATRE MOTS, choisis comme exemples. Combien de fois ouvrent-ils une ligne de paragraphe, et combien de fois sont-ils ailleurs dans ces lignes, chez
   tous les scribes ?
J. LE MOT REPRIS. Quand un d, un y ou un s ouvre la ligne devant ch ou sh, le reste du mot est-il déjà le premier mot d'une des trois lignes du dessus,
   avec ou sans son premier signe ? Témoin : les trois lignes d'avant, de la quatrième à la sixième au-dessus.

    python3 -B apres_coup.py               calcule et écrit APRES_COUP.json (deux minutes sur 4 cœurs)
    python3 -B apres_coup.py --verifier    recalcule et compare

Bibliothèque standard seule, aucun réseau. Lignes, mots, parts et réponses viennent de ajoute.py."""
import math, os, random, sys
from collections import Counter
from multiprocessing import Pool

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import ajoute as A  # noqa: E402

LECTURES, RIEN, UNE = (*A.TEXTES, A.SURS), "telles quelles", "un même mot une fois par feuille"
CH, KT, CROISES = ("ch", "sh"), ("k", "t"), {"cth", "ckh", "cph", "cfh"}
GRANDES = {"k", "t", "p", "f"}
HAUTS = GRANDES | CROISES
SANS = [("dshedy", "dchedy"), ("daiin",), ("daiin", "dain", "saiin", "sain")]
RANGS = [("le 2e", (1, 1)), ("le 2e et le 3e", (1, 2)), ("à partir du 4e", (3, 99))]
AUTRES, PLACES = ("t", "k", "p", "f", "o", "q", "a", "ch", "sh", "l", "r"), ("le premier", "le 2e", "le dernier")


def terrain(h, t):
    return A.Terrain("ZL" if t == A.SURS else t, h, t == A.SURS)


def demi(v):
    """la demi-fourchette d'un compte refait en ôtant une feuille à la fois"""
    return A.quantile(len(v) - 1) * math.sqrt(A.dispersion(v))


# ------------------------------------------------------------------ A. la fragilité

class SansDYS(A.Terrain):
    def modele(self, f):
        """comme dans ajoute.py, mais sans les mots en d, y ou s dans les listes « ajouté » et « changé »"""
        if f not in self.modeles:
            appris, restes = Counter(w for g, m in self.feuille.items() if g != f for w in m), Counter()
            for w, k in appris.items():
                if w[0] not in A.SIGNES:
                    restes[w[1:]] += k
            deux = A.Modele(Counter({w: k for w, k in appris.items() if w[0] not in A.SIGNES})), A.Modele(restes)
            self.modeles[f] = {x: (*deux, A.Modele(Counter({w[1:]: k for w, k in appris.items() if w[0] == x}))) for x in A.SIGNES}
        return self.modeles[f]


def essais(h):
    """ce qu'on change, un essai à la fois : (nom, quoi, valeur)"""
    return [(RIEN, None, None), *(("sans " + ", ".join(s), "mots", s) for s in SANS), (UNE, "une fois", None),
            *(("poids %d" % p, "poids", p) for p in (50, 100, 500, 1000)), ("listes sans les mots en d, y, s", "listes", None),
            *(("mots ordinaires : " + n, "rangs", v) for n, v in RANGS), *((n, "réserve", n) for n in RESERVES),
            *(("sans la feuille " + f, "feuille", f) for f in sorted(terrain(h, "ZL").feuille))]


RESERVES = ("si les mots en a, k, t ou o qui manquent ont reçu un signe", "si les mots en yk, yt en trop avaient un autre premier signe",
            "si les mots où un autre signe précède ch, sh, et qui manquent, ont été changés", "si ces deux derniers cas sont vrais à la fois")


def ecart(T, premiers, mesure):
    """le total d'une mesure sur les mots de tête moins ce qu'on attendrait de mots ordinaires de leurs pages, puis le même sans chaque feuille"""
    feuilles, attendu = sorted({p[1] for p in premiers}), {}
    for page, f, _, _ in premiers:
        m = T.page[page] if len(T.page[page]) >= A.PEU else T.feuille[f]
        attendu[page] = sum(map(mesure, m)) / len(m) if m else 0.0
    d = {f: sum(mesure(w) - attendu[p] for p, g, w, _ in premiers if g == f) for f in feuilles}
    return sum(d.values()), {f: sum(d.values()) - d[f] for f in feuilles}


def defavorable(T, premiers, compte, nom):
    """le même compte, dans le cas défavorable à cette réserve du protocole"""
    def trop(sorte):
        """ces mots de tête, en plus de ce qu'on attendrait ; puis le même compte sans chaque feuille"""
        tout, sans = ecart(T, premiers, sorte)
        return {None: tout, **sans}

    def lus(sorte, k, ote):
        """parmi ces mots de tête, combien la mesure en lit déjà ajoutés (0) ou changés (1)"""
        return sum(A.melange(T, compte, f, w, ote)[k] for _, f, w, _ in premiers if f != ote and sorte(w))

    def derriere(c):
        return lambda w: w[0] in A.SIGNES and w[1] == c

    def en_yk(w):
        return w[0] == "y" and w[1] in KT

    def signe_ajoute():                        # pas plus de mots qu'il n'en manque, ni qu'il n'y en a en trop derrière un signe
        nus, avec = ({c: trop(f(c)) for c in ("a", "k", "t", "o")} for f in (lambda c: lambda w: w[0] == c, derriere))
        return lambda o: (sum(max(0.0, min(-nus[c][o], avec[c][o]) - lus(derriere(c), 0, o)) for c in nus), 0.0)

    def y_change():
        yk = trop(en_yk)
        return lambda o: (-lus(en_yk, 0, o), yk[o] - lus(en_yk, 1, o))

    def autre_change():
        autres = {w[0] for m in T.feuille.values() for w in m if w[1] in CH} - set(A.SIGNES)
        mots = [trop(lambda w, c=c: w[0] == c and w[1] in CH) for c in sorted(autres)]
        return lambda o: (-sum(max(0.0, -m[o]) for m in mots), sum(max(0.0, -m[o]) for m in mots))
    gestes = [g() for g in {RESERVES[0]: (signe_ajoute,), RESERVES[1]: (y_change,), RESERVES[2]: (autre_change,), RESERVES[3]: (y_change, autre_change)}[nom]]
    c, x = dict(compte), A.SIGNES[0]           # les parts s'additionnent sur les trois signes : on peut tout porter sur un seul

    def porter(v, o):
        a, b = map(sum, zip(*(g(o) for g in gestes)))
        return [v[0] + a, v[1] + b, *v[2:]]
    c[x] = porter(compte[x][0], None), {f: porter(v, f) for f, v in compte[x][1].items()}
    return c


def lire(cas):
    """les parts d'un scribe dans une transcription, après ce changement, et le nombre de lignes dont le signe est lu comme ajouté"""
    h, t, _, quoi, v = cas
    poids, interieurs = A.POIDS, A.interieurs
    if quoi == "poids":
        A.POIDS = v
    if quoi == "mots":
        A.interieurs = lambda L, surs=False: [i for i in interieurs(L, surs) if "".join(L["mots"][i]) not in v]
    if quoi == "rangs":
        A.interieurs = lambda L, surs=False: [i for i in interieurs(L, surs) if v[0] <= i <= v[1]]
    T = (SansDYS if quoi == "listes" else A.Terrain)("ZL" if t == A.SURS else t, h, t == A.SURS)
    premiers, vus = [], set()
    for p in T.premiers(A.LIGNE):
        feuille, w = p[1:3]
        if quoi == "feuille" and feuille == v or quoi == "mots" and "".join(w) in v or quoi == "une fois" and w[0] in A.SIGNES and (feuille, w) in vus:
            continue
        vus.add((feuille, w))
        premiers.append(p)
    compte = A.compter(T, premiers)
    if quoi == "réserve":
        compte = defavorable(T, premiers, compte, v)
    r = A.parts([compte]), round(sum(compte[x][0][0] for x in A.SIGNES))
    A.POIDS, A.interieurs = poids, interieurs
    return cas[:3], r


def fragilite(bassin):
    cas = [(h, t, *e) for h in A.SCRIBES for e in essais(h) for t in LECTURES]
    r, sortie = dict(bassin.map(lire, cas, chunksize=3)), {}
    for h in A.SCRIBES:
        lignes = {}
        for nom, _, _ in essais(h):
            p, n = zip(*(r[h, t, nom] for t in LECTURES))
            parts = [[round(z, 1) for z in q["ajouté"]] for q in p[:2]]
            if nom in RESERVES or nom == RIEN:
                parts += [{k: [[round(z, 1) for z in q[k]] for q in p[:2]] for k in A.TROIS[1:]}]
            lignes[nom] = n[:2] if nom == UNE else [", ".join(A.retenir(p[:2], p[2:]).values()), *parts, n[:2]]
        sortie["scribe " + h] = lignes
        sortie["scribe " + h + ", ce qui change une réponse"] = [n for n, v in lignes.items() if n != UNE and v[0] != lignes[RIEN][0]]
    return sortie


def autre_signe(cas):
    """la règle entière du protocole, pour un seul autre signe de tête ; rien s'il n'ouvre pas au moins vingt lignes en trop"""
    h, x = cas
    signes, A.SIGNES = A.SIGNES, (x,)
    p, n = [], []
    for t in LECTURES:
        T = terrain(h, t)
        c = A.compter(T, T.premiers(A.LIGNE))
        p.append(A.parts([c], (x,)))
        n.append([c[x][0][3], round(c[x][0][2], 1)])
    A.SIGNES = signes
    if min(k for _, k in n) < 20:
        return cas, None
    return cas, [", ".join(A.retenir(p[:2], p[2:]).values()), *([round(z, 1) for z in q["ajouté"]] for q in p[:2]), *n[:2]]


def autre_place(cas):
    """la part des mots en d, y ou s lue comme « signe ajouté », pour les mots de cette place"""
    h, t, place = cas
    T, choix = terrain(h, t), []
    for L in T.lignes:
        k = {"le premier": 0, "le 2e": 1, "le dernier": len(L["mots"]) - 1}[place]
        autour = L["seps"][max(0, k - 1):k + 1] if k else []          # comme à l'intérieur : pas de dessin à côté
        if A.bon(L["mots"][k]) and "|" not in autour:
            choix.append((L["page"], L["feuille"], L["mots"][k], False))
    c = A.compter(T, choix)
    v = [[sum(c[x][1][f][i] for x in A.SIGNES) for i in (0, 3)] for f in c["d"][1]]
    ajoutes, n = (sum(c[x][0][i] for x in A.SIGNES) for i in (0, 3))
    return cas, [n, round(100 * ajoutes / n, 1), round(demi([100 * a / b for a, b in v]), 1)]


# ------------------------------------------------------------------ B. pour 100 lignes, C. le bilan des mots

def devant(signe):
    """des mots en ch ou sh, tels quels ou derrière un signe, selon qu'ils ont plus loin une grande lettre (k, t, p, f, cth, ckh, cph, cfh)"""
    def sorte(w, haut):
        k = w[0] not in CH
        return (not k if signe is None else k and w[1] in CH and signe(w[0])) and haut != HAUTS.isdisjoint(w[1 + k:])
    return sorte


SORTES = {"ch, sh": lambda w: w[0] in CH}
for grande, haut in (("sans grande lettre", False), ("avec une grande lettre", True)):
    for nom, signe in (("tels quels", None), ("derrière d, y, s", lambda x: x in A.SIGNES), ("derrière un autre signe", lambda x: x not in A.SIGNES)):
        SORTES["ch, sh %s plus loin, %s" % (grande, nom)] = lambda w, f=devant(signe), haut=haut: f(w, haut)
    SORTES["ch, sh %s plus loin, en tout" % grande] = lambda w, haut=haut: any(devant(f)(w, haut) for f in (None, lambda x: True))
SORTES.update({
    "daiin, dain, saiin, sain": lambda w: "".join(w) in SANS[2],
    "cth, ckh, cph, cfh, n'importe où": lambda w: not CROISES.isdisjoint(w),
    "t, k, p, f juste devant ch, sh, n'importe où": lambda w: any(a in GRANDES and b in CH for a, b in zip(w, w[1:])),
    **{x: lambda w, x=x: w[0] == x for x in ("a", "l", "o", "q")},
    **{"%s devant %s" % (x, ", ".join(v)): lambda w, x=x, v=v: w[0] == x and w[1] in v
       for x, suites in (*((x, (CH, KT, ("a",), ("o",))) for x in A.SIGNES), ("t", (CH,)), ("o", (CH,)), ("p", (CH,))) for v in suites}})


def bilan(cas):
    h, t = cas
    T, r = terrain(h, t), {}
    premiers = T.premiers(A.LIGNE)
    feuilles, compte = sorted({p[1] for p in premiers}), A.compter(T, premiers)
    for nom, sorte in SORTES.items():
        tout, sans = ecart(T, premiers, sorte)
        vus = sum(sorte(w) for _, _, w, _ in premiers)
        r[nom] = [vus, round(vus - tout, 1), round(tout, 1), round(demi(list(sans.values())), 1)]
    vus, attendus, _, _ = r["ch, sh"]
    derriere = sum(A.melange(T, compte, f, w)[0] for _, f, w, _ in premiers if w[0] in A.SIGNES and w[1] in CH)
    r["mots en ch, sh : manquants, retrouvés derrière un signe lu ajouté"] = [round(attendus - vus), round(derriere)]
    r["sur 100 mots en ch, sh attendus : écrits tels quels, derrière un signe lu ajouté"] = [round(100 * vus / attendus), round(100 * derriere / attendus)]

    n, par = len(premiers), Counter(p[1] for p in premiers)
    long, court = ecart(T, premiers, len)

    def cent(v, sans):
        """pour 100 lignes"""
        return [round(100 * v / n, 1), round(demi([100 * sans[f] / (n - par[f]) for f in feuilles]), 1)]

    def total(k, f=None):
        return sum((compte[x][1][f] if f else compte[x][0])[k] for x in A.SIGNES)
    lignes = {"lignes": n, "signes lus ajoutés": cent(total(0), {f: total(0, f) for f in feuilles}),
              "mots lus « déjà ainsi », en plus de l'ordinaire": cent(total(2) - total(0) - total(1),
                                                                      {f: total(2, f) - total(0, f) - total(1, f) for f in feuilles}),
              "signes de plus dans le premier mot": cent(long, court),
              "signes de plus, sans les signes lus ajoutés": cent(long - total(0), {f: court[f] - total(0, f) for f in feuilles})}
    return cas, (lignes, r)


# ------------------------------------------------------------------ D. le même mot, E. le mot coupé, F. le deuxième mot, G. le signe à part

def meme_mot(h, t):
    T, r = terrain(h, t), {}
    lieux = {"en tête": [(f, w) for _, f, w, _ in T.premiers(A.LIGNE)], "à l'intérieur": [(f, w) for f, m in T.feuille.items() for w in m]}
    nus = {w for _, w in lieux["à l'intérieur"] if w[0] in CH}
    for lieu, mots in lieux.items():
        d = {f: [0, 0] for f in T.feuille}
        for f, w in mots:
            avec = w[0] in A.SIGNES and w[1:] in nus
            d[f][0] += avec
            d[f][1] += avec or w in nus
        k, n = map(sum, zip(*d.values()))
        r[lieu] = [k, n, round(100 * k / n, 1), round(demi([100 * (k - a) / (n - b) for a, b in d.values()]), 1)]
    return r


def mot_coupe(h, t):
    toutes, dedans = A.R.lire(t), [w for m in terrain(h, t).feuille.values() for w in m]
    avant = {(b["page"], b["num"]): a["mots"][-1] for a, b in zip(toutes, toutes[1:]) if a["retour"]}
    fins, partout = Counter(w[-1] for w in dedans), Counter(z for w in dedans for z in w)
    rares = {z for z in partout if fins[z] < 0.05 * partout[z]}
    cas = [(L["mots"][0], avant[L["page"], L["num"]]) for L in A.lignes(t, h) if (L["page"], L["num"]) in avant and A.bon(L["mots"][0])]
    cas = [(w, a[-1] in rares) for w, a in cas if not set(a) & A.R.DOUTEUX]
    autres, r = [k for w, k in cas if w[0] not in A.SIGNES], {}
    for x in A.SIGNES:
        k, coupes = [k for w, k in cas if w[0] == x and w[1] in CH], [w[-2] in rares for w in dedans if w[-1] == x]
        r[x] = [len(k), sum(k), round(100 * sum(autres) / len(autres), 1), round(100 * sum(coupes) / len(coupes), 1)]
    return r


def deuxieme(h, t):
    suites, tetes = {}, []
    for L in A.lignes(t, h):
        for i in A.interieurs(L):
            w = L["mots"][i - 1]
            if A.bon(w) and w[0] not in CH and w[1] not in CH:
                (tetes if i == 1 else suites.setdefault(w, [])).append((w, L["mots"][i][0] in CH))
    r = {}
    for nom, garde in (("tous", None), (", ".join(SANS[2]), SANS[2])):
        v = [(w, k) for w, k in tetes if len(suites.get(w, ())) >= 3 and (garde is None or "".join(w) in garde)]
        r[nom] = [len(v), sum(k for _, k in v), round(sum(sum(k for _, k in suites[w]) / len(suites[w]) for w, _ in v), 1)]
    return r


def a_part(h, t):
    partout, lignes = Counter(w for L in A.R.lire(t) if L["main"] == h for w in L["mots"]), []
    for L in A.lignes(t, h):
        a, b = L["mots"][:2]
        if len(a) == 1 and a[0] in A.SIGNES and A.bon(b):
            lignes.append("%s.%s %s%s%s (%d)" % (L["page"], L["num"], a[0], L["seps"][0], "".join(b), partout[b] - 1))
    return lignes


# ------------------------------------------------------------------ H. le biais

VRAIES, LIVRES = (3, 4, 5, 6, 7), 20
DERRIERE = (lambda w: w[0] in CH and HAUTS.isdisjoint(w[1:]), lambda w: w[0] in CH and not HAUTS.isdisjoint(w[1:]), lambda w: w[0] == "a",
            lambda w: w[0] == "o", lambda w: w[0] in KT, lambda w: w[0] not in (*CH, *KT, *A.SIGNES, "a", "o"))      # sortes de mots derrière le signe


def biais(cas):
    """la part « ajouté » lue en moyenne dans des livres où le signe n'est mis que devant ch ou sh, cette fois sur 10"""
    h, k = cas
    livres = A.simuler((h, A.LIGNE, "ajouté, devant ch ou sh %d fois sur 10, sinon déjà ainsi" % k, LIVRES))
    return cas, [round(sum(A.parts([livre[t]])["ajouté"][0] for livre in livres) / LIVRES, 1) for t in A.TEXTES]


class CommeLu(A.Livre):
    """Un scribe simulé qui fait ce que nous avons lu : il ajoute chaque signe aussi souvent, et devant les mêmes sortes de mots."""

    def __init__(self, h):
        super().__init__(h, A.LIGNE)
        T, self.fait = self.T["ZL"], [0, 0]
        premiers = T.premiers(A.LIGNE)
        compte = A.compter(T, premiers)
        self.vraie = {x: min(1.0, max(0.0, compte[x][0][0] / compte[x][0][2])) for x in A.SIGNES}
        self.sortes = {x: [sum(A.melange(T, compte, f, w)[0] for _, f, w, _ in premiers if w[0] == x and s(w[1:])) for s in DERRIERE] for x in A.SIGNES}

    def ouvrir(self, geste, x, v, ici, f, alea):
        ajoute = alea.random() < self.vraie[x]
        self.fait[0] += ajoute
        self.fait[1] += 1
        if not ajoute:
            return super().ouvrir("déjà ainsi", x, v, ici, f, alea)
        return tuple((x,) + w for w in self.tirer(alea, ici, f, alea.choices(DERRIERE, self.sortes[x])[0]))


def comme_lu(cas):
    """[vraie part, part lue dans ZL, puis dans IT] pour ce scribe simulé, en moyenne sur une moitié des livres (deux moitiés, pour aller plus vite)"""
    h, moitie = cas
    B, alea = CommeLu(h), random.Random("%d comme lu %s %d" % (A.GRAINE, h, moitie))
    livres = [B.ecrire("", alea) for _ in range(LIVRES)]
    return cas, [100 * B.fait[0] / B.fait[1], *(sum(A.parts([A.compter(B.T[t], v[t])])["ajouté"][0] for v in livres) / LIVRES for t in A.TEXTES)]


# ------------------------------------------------------------------ I. quatre mots

def quatre_mots():
    r = {}
    for t in A.TEXTES:
        tete, ailleurs = Counter(), Counter()
        for L in A.R.lire(t):
            for i, w in enumerate(L["mots"]):
                (ailleurs if i else tete)["".join(w)] += 1
        r[t] = {w: [tete[w], ailleurs[w]] for w in ("ychor", "chor", "dshedy", "shedy")}
    return r


# ------------------------------------------------------------------ J. le mot repris

def repris(h, t):
    cles, page, tetes, n, vus = {(L["page"], L["num"]) for L in A.lignes(t, h)}, None, [], 0, [0, 0]
    for L in A.R.lire(t):
        if L["page"] != page:
            page, tetes = L["page"], []
        w = L["mots"][0]
        if (page, L["num"]) in cles and A.bon(w) and w[0] in A.SIGNES and w[1] in CH:
            n += 1
            for k, au_dessus in enumerate((tetes[-3:], tetes[-6:-3])):
                vus[k] += any(w[1:] in (v, v[1:]) for v in au_dessus)
        tetes.append(w)
    return [n, *vus]


COLONNES = {
    "A": "[réponses à ajouté, changé, déjà ainsi ; part ajoutée dans ZL, puis dans IT : valeur, bas, haut, en % du surplus ; "
         "nombre de lignes au signe lu comme ajouté, dans ZL et dans IT] ; d'autres signes : à la fin, [ouvertures, surplus] dans ZL et dans IT ; "
         "d'autres places : [mots en d, y ou s, % lu comme signe ajouté, demi-fourchette] dans ZL et dans IT",
    "B": "[pour 100 lignes, demi-fourchette]",
    "C": "[vus, attendus, différence, demi-fourchette], en mots",
    "D": "[fois où le mot porte d, y ou s de plus, fois où on le lit, %, demi-fourchette]",
    "E": "pour chaque signe, devant ch ou sh : [lignes d'avant, combien ont une fin rare, % de fins rares avant un autre mot, % attendu si le signe venait "
         "d'un mot coupé]",
    "F": "premier mot sans ch ni sh parmi ses deux premiers signes, et lu au moins trois fois à l'intérieur : [lignes, deuxièmes mots en ch ou sh, attendus], "
         "pour tous ces premiers mots, puis pour quatre d'entre eux",
    "G": "page.ligne, signe, séparateur, mot qui suit (combien d'autres fois ce mot)",
    "H": "vraie part ajoutée, puis part lue dans ZL et dans IT, en moyenne sur %d livres, en %% du surplus ; « comme nous l'avons lu » : "
         "[vraie part, lue dans ZL, lue dans IT], sur %d livres" % (LIVRES, 2 * LIVRES),
    "I": "[en premier mot d'une ligne, ailleurs]",
    "J": "[lignes ouvertes par d, y ou s devant ch ou sh, reste du mot repris d'une des trois lignes du dessus, ou de la 4e à la 6e au-dessus]"}


def calculer():
    with Pool(min(4, os.cpu_count() or 1)) as bassin:
        a = fragilite(bassin)
        b = dict(bassin.map(bilan, [(h, t) for h in A.SCRIBES for t in A.TEXTES], chunksize=1))
        s = dict(bassin.map(autre_signe, [(h, x) for h in A.SCRIBES for x in AUTRES], chunksize=1))
        p = dict(bassin.map(autre_place, [(h, t, k) for h in A.SCRIBES for t in A.TEXTES for k in PLACES], chunksize=1))
        q = dict(bassin.map(biais, [(h, k) for h in A.SCRIBES for k in VRAIES], chunksize=1))
        u = dict(bassin.map(comme_lu, [(h, m) for h in A.SCRIBES for m in (1, 2)], chunksize=1))
    a["d'autres signes de tête"] = {"scribe " + h: {x: s[h, x] for x in AUTRES if s[h, x]} for h in A.SCRIBES}
    a["d'autres places"] = {"scribe " + h: {k: [p[h, t, k] for t in A.TEXTES] for k in PLACES} for h in A.SCRIBES}
    suite = {"B. pour 100 lignes": lambda h, t: b[h, t][0], "C. le bilan des mots de tête": lambda h, t: b[h, t][1], "D. le même mot": meme_mot,
             "E. le mot coupé": mot_coupe, "F. le deuxième mot": deuxieme, "G. le signe à part": a_part}
    return {"colonnes": COLONNES, "A. la fragilité": a, **{nom: {"scribe " + h: {t: f(h, t) for t in A.TEXTES} for h in A.SCRIBES} for nom, f in suite.items()},
            "H. le biais": {"scribe " + h: {**{"%d %%" % (10 * k): q[h, k] for k in VRAIES},
                                            "comme nous l'avons lu": [round((a + b) / 2, 1) for a, b in zip(u[h, 1], u[h, 2])]} for h in A.SCRIBES},
            "I. quatre mots": quatre_mots(), "J. le mot repris": {"scribe " + h: {t: repris(h, t) for t in A.TEXTES} for h in A.SCRIBES}}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    chemin, r = os.path.join(os.environ.get("SORTIE") or ICI, "APRES_COUP.json"), A.texte(calculer()) + "\n"
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = f.read() == r
        print("APRES_COUP.json", "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(r)
    print("APRES_COUP.json écrit")
