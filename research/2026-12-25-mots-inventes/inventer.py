#!/usr/bin/env python3
"""Étude 177 · Les mots sont-ils copiés, connus d'avance, ou inventés signe après signe ? Et la recette de l'étude 176 peut-elle inventer les siens ?

    python3 -B inventer.py --essais       feuilles d'étude des scribes 1 et 2, et textes connus : écrit ESSAIS.json
    python3 -B inventer.py                feuilles fermées et scribe 3 : écrit RESULTAT.json
    python3 -B inventer.py --page f37v    la même page, écrite avec des mots inventés

LA MAIN retient trois choses en écrivant un mot : ses deux derniers signes, et si le mot a déjà une grande lettre. Le signe suivant n'en dépend
que par habitude. Les bords du mot comptent comme des signes.
LES CISEAUX : dans une page, on coupe les mots et on échange leurs fins, là seulement où la main retient la même chose. La fausse page a autant
de mots, et chaque suite de signes que la main peut connaître y revient exactement autant de fois. Seuls les mots entiers changent.
"""
import itertools, json, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-25-recette"))
import recette as X                                                         # étude 176 : la recette, les feuilles, la note des règles
R = X.R

GRANDS, FIN = {"p", "t", "k", "f", "cph", "cth", "ckh", "cfh"}, "$"
GRAINE, LIVRES, SANS, PRES = 177, 100, 30, 2                                  # PRES : « tout près » = la même ligne ou les deux d'avant
OUI, NON, INDECIS = "oui", "non", "indécis"


def marge(m):
    return ("^",) * m, False


def retenir(e, a, m):
    """Ce que la main retient après le signe a : les m derniers signes, et si le mot a déjà une grande lettre."""
    return marge(m) if a == FIN else ((e[0] + (a,))[1:], e[1] or a in GRANDS)


# ---------------------------------------------------------------- les mots, les ciseaux

def sans_q(w):
    """Le « q » devant « o » est un geste de la recette, pas un morceau du mot."""
    return w[1:] if w[:2] == ("q", "o") and len(w) > 2 else w


def mots(L):
    """Mots ordinaires (étude 176) : lisibles, à l'intérieur d'une ligne qui n'ouvre pas un paragraphe, loin d'un dessin.
    (feuille, page, mot, rang de la ligne)."""
    return [(x["feuille"], x["page"], sans_q(w), i) for i, x in enumerate(L) for w in X.ordinaires(x)]


def echanger(liste, alea, m=2):
    """Tirage uniforme parmi tous les textes qui ont les mêmes suites : on mélange les sorties de chaque état, sauf la dernière, tirée par l'arbre
    de Wilson (Kandel et ses collègues, 1996)."""
    sorties = defaultdict(list)
    for w in liste:
        e = marge(m)
        for a in w + (FIN,):
            sorties[e].append(a); e = retenir(e, a, m)
    derniere, arbre = {}, {marge(m)}
    for s in list(sorties):
        e = s
        while e not in arbre:
            derniere[e] = int(alea.random() * len(sorties[e])); e = retenir(e, sorties[e][derniere[e]], m)
        e = s
        while e not in arbre:
            arbre.add(e); e = retenir(e, sorties[e][derniere[e]], m)
    for e, l in sorties.items():
        x = [l.pop(derniere[e])] if e in derniere else []
        alea.shuffle(l); l[:] = x + l                                       # on prend par la fin : x sort le dernier
    r = []
    for _ in liste:
        e, w = marge(m), []
        while True:
            a = sorties[e].pop(); e = retenir(e, a, m)
            if a == FIN:
                break
            w.append(a)
        r.append(tuple(w))
    return r


def couper(W, alea, m=2):
    """Les ciseaux, page par page."""
    P = defaultdict(list)
    for x in W:
        P[x[1]].append(x)
    return [(f, p, w, i) for l in P.values() for (f, p, _, i), w in zip(l, echanger([x[2] for x in l], alea, m))]


def formes(W):
    """Mots différents : comptés page par page, puis dans tout le texte."""
    P = defaultdict(set)
    for _, p, w, _ in W:
        P[p].add(w)
    return sum(map(len, P.values())), len(set().union(*P.values()))


def ciseaux(W, nom, n, m=2):
    """Mots différents dans le vrai texte et, en moyenne, après les ciseaux ; « ajout » : ce que les ciseaux ajoutent, en %."""
    v = formes(W); s = [formes(couper(W, random.Random("%d %s %d" % (GRAINE, nom, k)), m)) for k in range(n)]
    return {"mots": len(W), **{ou: {"vrai": v[i], "ciseaux": round(sum(x[i] for x in s) / n, 1), "ajout": round(100 * (sum(x[i] for x in s) / n / v[i] - 1), 2)}
                               for i, ou in enumerate(("par page", "en tout"))}}


def paires(W):
    """Mots de trois signes ou plus, tout près l'un de l'autre : combien de paires identiques, combien à un signe près ?"""
    P, r = defaultdict(list), [0, 0]
    for _, p, w, i in W:
        if len(w) > 2:
            P[p].append((i, w))
    for l in P.values():
        for k, (i, u) in enumerate(l):
            for j, v in itertools.takewhile(lambda x: x[0] - i <= PRES, l[k + 1:]):
                r[0] += u == v; r[1] += R.proches(u, v)
    return r


# ---------------------------------------------------------------- la main

class Main:
    """Ce que la main sait faire, appris sur des mots : après ce qu'elle retient, quel signe vient, et combien de fois."""

    def __init__(s, liste, m=2):
        s.m, c = m, defaultdict(Counter)
        for w in liste:
            e = marge(m)
            for a in w + (FIN,):
                c[e][a] += 1; e = retenir(e, a, m)
        s.c = {e: (list(d), list(d.values())) for e, d in c.items()}

    def ecrire(s, alea, debut=None):
        """Un mot, signe après signe. « debut » : son premier signe, s'il est déjà choisi."""
        e, w = marge(s.m), []
        while True:
            a = debut if debut and not w else alea.choices(*s.c[e])[0]
            if a == FIN:
                return tuple(w)
            w.append(a); e = retenir(e, a, s.m)


class Inventeur(X.Scribe):
    """Le scribe de l'étude 176, mêmes gestes et mêmes nombres, mais il invente ses mots. Ses habitudes viennent d'AUTRES feuilles (« apprend »).
    m = 2 ou 1 : ce que la main retient. m = None : témoin, il prend des mots entiers sur ces autres feuilles."""

    def __init__(s, modele, apprend, nombres, m=2):
        X.Scribe.__init__(s, modele, nombres)                               # la page à remplir : lignes, nombre de mots, dessins, paragraphes
        a = X.Scribe(apprend, nombres)
        s.petits, s.va, s.poids, s.stock = a.petits, a.va, {}, {None: a.stock[None]}
        s.main = Main([w for v in s.stock[None].values() for w in v], m) if m else None

    def mot(s, feuille, gauche, alea):
        """Geste E : le premier signe suit celui de gauche, comme dans un mot. Puis la main continue. Geste Q : un « q » devant « o »."""
        if not s.main:
            return X.Scribe.mot(s, None, gauche, alea)
        if gauche not in s.poids:
            s.poids[gauche] = [len(v) * (s.va(gauche, a) if gauche and a != "o" else 1) for a, v in s.stock[None].items()]
        w = s.main.ecrire(alea, alea.choices(list(s.stock[None]), s.poids[gauche])[0])
        return ("q",) + w if gauche and w[0] == "o" and alea.random() < s.n["q après y" if gauche == "y" else "q ailleurs"] else w

    def annoncer(s, alea):
        """Geste P : une grande lettre devant le premier mot. La main la retient : elle n'en met pas d'autre dans ce mot."""
        w = s.mot(None, None, alea)
        if w[0] in X.PTKF or alea.random() >= s.n["grande lettre"]:
            return w
        while s.main and GRANDS & set(w):
            w = s.mot(None, None, alea)
        return (alea.choice(X.GRANDES),) + w

    def ecrire(s, alea):
        """Comme dans l'étude 176, sauf « annoncer »."""
        r, avant = [], None
        for x, pleine in zip(s.modele, s.pleine):
            L, n = [], len(x["mots"])
            for i in range(n):
                if i == 0 and x["debut_net"]:
                    w = s.annoncer(alea) if x["debut"] else s.ouvrir(None, avant["mots"][0][0] if avant and x["suite"] else None, alea)
                else:
                    w = s.mot(None, L[-1][-1] if i and x["seps"][i - 1] != "|" else None, alea)
                if x["debut"] and i:
                    w = tuple(alea.choice(X.AGRANDI[a]) if a in X.AGRANDI and alea.random() < s.n["agrandit"] else a for a in w)
                if i == n - 1 and i and pleine and alea.random() < s.n["m au bout"]:
                    w = s.finir(w)
                L.append(w)
            avant = dict(x, mots=L, seps=[a if a == "|" else "." for a in x["seps"]]); r.append(avant)
        return r


# ---------------------------------------------------------------- épreuve A : recopie-t-il ? épreuve B : connaît-il ses mots ?

def copiste(W, part, alea, mains, pres=False):
    """Un faux livre : chaque mot est inventé d'après les habitudes de sa feuille ou, avec la chance « part », recopié tel quel plus haut dans la page
    (« pres » : seulement tout près, dans la même ligne ou les deux d'avant)."""
    r, page = [], defaultdict(list)
    for f, p, _, i in W:
        choix = [w for j, w in page[p] if not pres or i - j <= PRES]
        w = alea.choice(choix) if choix and alea.random() < part else mains[f].ecrire(alea)
        page[p].append((i, w)); r.append((f, p, w, i))
    return r


def par_feuille(W):
    d = defaultdict(list)
    for f, _, w, _ in W:
        d[f].append(w)
    return d


def reponse_A(ajout, sans, dix):
    """« ajout » du vrai texte, puis de faux livres sans copie, et d'autres où dix mots sur cent sont recopiés."""
    m0, m1 = sum(sans) / len(sans), sum(dix) / len(dix)
    peu, trop = sum(x <= ajout for x in dix) / len(dix), sum(x >= ajout for x in dix) / len(dix)
    bas = sorted(sans)[len(sans) // 20]                                     # « au plus » : la part de copie dont un livre sur vingt donnerait aussi peu
    return dict(reponse=NON if peu <= .05 else OUI if trop <= .05 else INDECIS, recopies_sur_100=round(10 * (ajout - m0) / (m1 - m0), 1),
                au_plus_sur_100=round(10 * (ajout - bas) / (m1 - m0), 1), livres_a_dix_aussi_bas=peu,
                livres_sans_copie_aussi_hauts=sum(x >= ajout for x in sans) / len(sans), sans_copie=round(m0, 2), dix_sur_cent=round(m1, 2))


def reponse_B(ajout, sans, dix, langues):
    """La moitié de ce que donne la langue la moins marquée, à deux écarts-types près."""
    m = sum(sans) / len(sans); s = (sum((x - m) ** 2 for x in sans) / len(sans)) ** .5; moitie = min(langues) / 2
    return dict(reponse=NON if ajout + 2 * s < moitie else OUI if ajout - 2 * s > moitie else INDECIS, ajout=ajout, livres_inventes=round(m, 2),
                dix_sur_cent=round(sum(dix) / len(dix), 2), ecart_type=round(s, 2), moitie_de_la_langue=round(moitie, 2))


def reponse_D(vrai, coupes):
    """L'écho : y a-t-il, tout près, plus de paires que dans presque toutes les fausses pages ?"""
    r = {}
    for i, quoi in enumerate(("identiques", "à un signe près")):
        c = [x[i] for x in coupes]
        r[quoi] = {"vrai": vrai[i], "ciseaux": round(sum(c) / len(c), 1), "rapport": round(vrai[i] * len(c) / sum(c), 2),
                   "hasard": round((1 + sum(x >= vrai[i] for x in c)) / (1 + len(c)), 3)}
    r["reponse"] = OUI if all(r[q]["hasard"] <= .05 for q in ("identiques", "à un signe près")) else NON
    return r


def textes_connus():
    """Mots de textes dont on sait comment ils sont faits. Les quatre derniers sont écrits avec les signes du Voynich, comme le deuxième."""
    sys.path[1:1] = [os.path.join(RACINE, "research", d) for d in ("2026-12-22-regles-des-scribes", "2026-12-25-scribes-de-nuremberg")]
    import comparer as C, etalonnage as E
    plat, vers = (lambda L: [w for x in L for w in x["mots"]]), (lambda P: [tuple(w) for V in P for v in V for w in v if w])
    with open(os.path.join(RACINE, "voynich_20261028", "controls", "generated", "naibbe_ciphertext.txt"), encoding="utf-8") as f:
        naibbe = [R.signes(w) for w in f.read().split()]
    pline = plat(C.pline()); lettres = sorted({a for w in pline for a in w})   # puis la même prose, chaque lettre écrite avec deux signes
    deux = dict(zip(lettres, itertools.product(("o", "a", "e", "ch", "d"), ("l", "r", "n", "y", "s", "i")))); assert len(deux) == len(lettres)
    T = {"Pline, prose latine": pline, "la même, deux signes par lettre": [tuple(a for x in w for a in deux[x]) for w in pline],
         "Macer, poème latin": vers(E.macer()), "Dante, poème italien": vers(E.dante()),
         "latin chiffré par le Naibbe": naibbe, "programme de Timm et Schinner": plat(C.timm()),
         "procédé de l'étude 79, pages A": plat(C.procede("A", 1)), "procédé de l'étude 79, pages B": plat(C.procede("B", 1))}
    return {k: [sans_q(w) for w in v] for k, v in T.items()}


LANGUES = ("Pline, prose latine", "Macer, poème latin", "Dante, poème italien")


def couler(texte, W):
    """Les mots d'un autre texte, dans leur ordre, à la place de ceux du scribe : mêmes pages, même nombre de mots."""
    assert len(texte) >= len(W)
    return [(f, p, w, i) for (f, p, _, i), w in zip(W, texte)]


# ---------------------------------------------------------------- la recette qui invente : règles et vocabulaire

def lots(L, n, graine=GRAINE):
    """n lots de feuilles, à peu près autant de mots dans chacun."""
    c = Counter()
    for x in L:
        c[x["feuille"]] += len(x["mots"])
    F, alea, poids, lot = sorted(c), random.Random(graine), [0] * n, {}
    alea.shuffle(F)
    for f in sorted(F, key=lambda f: -c[f]):
        i = poids.index(min(poids)); lot[f] = i; poids[i] += c[f]
    return [[x for x in L if lot[x["feuille"]] == i] for i in range(n)]


def lisibles(L, modele):
    """Tous les mots, sauf ceux qui sont illisibles dans le manuscrit."""
    return [w for x, y in zip(L, modele) for w, v in zip(x["mots"], y["mots"]) if X.net(v)]


def vocabulaire(M, ailleurs):
    c = Counter(M)
    return {"mots différents": len(c), "part écrite une seule fois": sum(k == 1 for k in c.values()) / len(c),
            "mots qui existent ailleurs": sum(w in ailleurs for w in M) / len(M),
            "mots différents qui existent ailleurs": sum(w in ailleurs for w in c) / len(c),
            "part des dix plus fréquents": sum(k for _, k in c.most_common(10)) / len(M)}


SORTES = {"inventés": 2, "inventés, un seul signe retenu": 1, "pris sur d'autres feuilles": None}
_D = {}


def preparer(d):
    _D.clear(); _D.update(d); _D["mains"], _D["scribe"] = {}, {}
    _D["tables"] = {h: X.apprendre(L) for h, L in d["note"].items()}
    _D["connus"] = {(h, i): set(lisibles(ou, ou)) for h, v in d["trois"].items() for i, (_, _, ou) in enumerate(v)}


def scribe(quoi, h, i, sorte):
    if (quoi, h, i, sorte) not in _D["scribe"]:
        apprend, ecrit = _D[quoi][h][i][:2]
        _D["scribe"][quoi, h, i, sorte] = Inventeur(ecrit, apprend, _D["nombres"], SORTES[sorte])
    return _D["scribe"][quoi, h, i, sorte]


def travail(t):
    """Un faux livre et sa mesure."""
    alea = random.Random("%d %s" % (GRAINE, t))
    if t[0] == "copie":
        _, nom, h, part, k = t; W = _D["mots"][nom, h]
        if (nom, h) not in _D["mains"]:
            _D["mains"][nom, h] = {f: Main(v) for f, v in par_feuille(W).items()}
        r = ciseaux(copiste(W, part, alea, _D["mains"][nom, h]), t, 8)
        return t, (r["par page"]["ajout"], r["en tout"]["ajout"])
    if t[0] == "écho":
        return t, paires(couper(_D["mots"][t[1:3]], alea))
    if t[0] == "copie tout près":                                           # essais seulement : que donnerait un scribe qui recopie ce qu'il vient d'écrire ?
        W = _D["mots"][t[1:3]]; W = copiste(W, t[3], alea, {f: Main(v) for f, v in par_feuille(W).items()}, True)
        a, c = paires(W), [paires(couper(W, alea)) for _ in range(10)]
        return t, (ciseaux(W, t, 8)["par page"]["ajout"], *(10 * a[i] / sum(x[i] for x in c) for i in (0, 1)))
    _, h, sorte, k = t
    if t[0] == "règles":
        return t, X.noter([x for i in range(len(_D["deux"][h])) for x in scribe("deux", h, i, sorte).ecrire(alea)], _D["tables"][h])
    i = k % len(_D["trois"][h]); juge = _D["trois"][h][i][1]
    return t, vocabulaire(lisibles(scribe("trois", h, i, sorte).ecrire(alea), juge), _D["connus"][h, i])


def moyenne(v):
    return {k: sum(sorted(x[k] for x in v)) / len(v) for k in v[0]}


def tout(d, parts=(0, .1), en_plus=()):
    """d["mots"][transcription, scribe] ; d["deux"][scribe] = [(feuilles apprises, feuilles écrites)] ; d["trois"] = [(apprises, jugées, « ailleurs »)]."""
    B = [(h, s, k) for h in sorted(d["deux"]) for s in SORTES for k in range(LIVRES if s == "inventés" else SANS)]
    taches = [("copie", *nh, p, k) for nh in sorted(d["mots"]) for p in parts for k in range(LIVRES)]
    taches += [(q, *b) for q in ("règles", "vocabulaire") for b in B]
    taches += [("écho", *nh, k) for nh in d["mots"] for k in range(2 * LIVRES)] + list(en_plus)
    v = defaultdict(list)
    with Pool(initializer=preparer, initargs=(d,)) as p:
        for t, x in p.imap(travail, taches, chunksize=5):
            v[t[:-1]].append(x)
    preparer(d); T, r = textes_connus(), {}
    for (nom, h), W in sorted(d["mots"].items()):
        vrai, un = ciseaux(W, "vrai", LIVRES), ciseaux(W, "vrai", SANS, 1)
        connus = {k: ciseaux(couler(t, W), k, 10) for k, t in T.items()}
        sans, dix = ([[x[i] for x in v["copie", nom, h, p]] for i in (0, 1)] for p in parts[:2])
        A = lambda c: reponse_A(c["par page"]["ajout"], sans[0], dix[0])
        B = lambda c: reponse_B(c["en tout"]["ajout"], sans[1], dix[1], [connus[k]["en tout"]["ajout"] for k in LANGUES])
        r["scribe %s, %s" % (h, nom)] = {
            "vrai texte": vrai, "vrai texte, un seul signe retenu": un, "A": A(vrai), "B": B(vrai), "D": reponse_D(paires(W), v["écho", nom, h]),
            "textes connus : ajout par page, en tout, A, B": {k: [c["par page"]["ajout"], c["en tout"]["ajout"], A(c)["reponse"], B(c)["reponse"]]
                                                              for k, c in connus.items()}}
    regles = {h: {"manuscrit": X.noter([x for _, e in d["deux"][h] for x in e], _D["tables"][h]), **{s: moyenne(v["règles", h, s]) for s in SORTES}}
              for h in d["deux"]}
    voc = {h: {"manuscrit": moyenne([vocabulaire(lisibles(j, j), _D["connus"][h, i]) for i, (_, j, _) in enumerate(d["trois"][h])]),
               **{s: moyenne(v["vocabulaire", h, s]) for s in SORTES}} for h in d["trois"]}
    arrondir = lambda x: {h: {s: {k: round(z, 4) for k, z in y.items()} for s, y in w.items()} for h, w in x.items()}
    noms = lambda L: sorted({x["feuille"] for x in L})
    return {"copie, liste, écho": r, "règles": arrondir(regles), "vocabulaire": arrondir(voc),
            "feuilles jugées, puis « ailleurs »": {h: [[noms(j), noms(o)] for _, j, o in y] for h, y in d["trois"].items()}}, v


def nombres_176():
    with open(os.path.join(RACINE, "research", "2026-12-25-recette", "ESSAIS.json"), encoding="utf-8") as f:
        return json.load(f)["nombres"]


def verdicts(regles, sorte="inventés"):
    return {h: {k: X.verdict(k, x["manuscrit"], x[sorte]) for k in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "11")} for h, x in regles.items()}


def rapports(voc, sorte="inventés"):
    return {h: {k: round(x[sorte][k] / x["manuscrit"][k], 3) for k in x["manuscrit"]} for h, x in voc.items()}


def duo(L):
    """Une moitié des feuilles apprend, l'autre est écrite ; puis l'inverse."""
    l = lots(L, 2)
    return [(l[0], l[1]), (l[1], l[0])]


def quarts(L):
    """La moitié des feuilles apprend, un quart est jugé, le dernier quart dit quels mots existent ailleurs ; les douze façons de le faire."""
    l = lots(L, 4)
    return [(sum((l[i] for i in range(4) if i not in (a, b)), []), l[a], l[b]) for a, b in itertools.permutations(range(4), 2)]


def essais():
    E = {n: {h: X.lignes(n, h, False) for h in "12"} for n in R.FICHIERS}
    d = dict(nombres=nombres_176(), mots={(n, h): mots(E[n][h]) for n in E for h in "12"}, note={"1": E["ZL"]["2"], "2": E["ZL"]["1"]},
             deux={h: duo(L) for h, L in E["ZL"].items()}, trois={h: quarts(L) for h, L in E["ZL"].items()})
    r, v = tout(d, (0, .1, .2), [("copie tout près", "ZL", h, p, k) for h in "12" for p in (0, .05, .1) for k in range(20)])
    un = lambda n, h, p: [x[0] for x in v["copie", n, h, p]]                # l'épreuve A sur des livres dont on connaît la réponse
    r["A sur des livres où 0 ou 20 mots sur 100 sont recopiés, sur %d" % LIVRES] = {
        "scribe %s, %s" % (h, n): {"%d" % (100 * p): Counter(reponse_A(x, un(n, h, 0), un(n, h, .1))["reponse"] for x in un(n, h, p)) for p in (0, .2)}
        for n, h in sorted(d["mots"])}
    r["mots recopiés tout près, sur 100 : ajout par page, puis rapports des paires identiques et à un signe près"] = {
        "scribe %s" % h: {"%d" % (100 * p): [round(sum(x[i] for x in v["copie tout près", "ZL", h, p]) / 20, 2) for i in (0, 1, 2)]
                          for p in (0, .05, .1)} for h in "12"}
    return conclure(r)


def conclure(r):
    """Les notes de la recette, et les réponses quand les trois scribes sont là."""
    r["verdicts"] = {s: verdicts(r["règles"], s) for s in SORTES}; r["rapports"] = {s: rapports(r["vocabulaire"], s) for s in SORTES}
    r["règles retrouvées, sur 10"] = {s: {h: sum(v == "retrouvée" for v in x.values()) for h, x in r["verdicts"][s].items()} for s in SORTES}
    r["mesures semblables, sur 5"] = {s: {h: sum(abs(v - 1) <= .15 for v in x.values()) for h, x in r["rapports"][s].items()} for s in SORTES}
    return r


def epreuve():
    E = {h: X.lignes("ZL", h, False) for h in "12"}
    F = {n: {h: X.lignes(n, h, True) for h in "123"} for n in R.FICHIERS}
    trois = {h: [(E[h], a, b) for l in [lots(F["ZL"][h], 2)] for a, b in (l, l[::-1])] for h in "12"}
    d = dict(nombres=nombres_176(), mots={(n, h): mots(F[n][h]) for n in F for h in "123"}, note={"1": E["2"], "2": E["1"], "3": E["1"] + E["2"]},
             deux={"1": [(E["1"], F["ZL"]["1"])], "2": [(E["2"], F["ZL"]["2"])], "3": duo(F["ZL"]["3"])}, trois={**trois, "3": quarts(F["ZL"]["3"])})
    r = conclure(tout(d)[0]); C, S = r["copie, liste, écho"], "inventés"
    r["réponses"] = {q: {"scribe " + h: C["scribe %s, ZL" % h][q]["reponse"] if C["scribe %s, ZL" % h][q]["reponse"] == C["scribe %s, IT" % h][q]["reponse"]
                         else INDECIS for h in "123"} for q in "ABD"}
    perdues = [r["règles retrouvées, sur 10"]["pris sur d'autres feuilles"][h] - r["règles retrouvées, sur 10"][S][h] for h in "123"]
    pareil = sum(r["mesures semblables, sur 5"][S].values())
    r["réponses"]["C, règles"] = OUI if max(perdues) <= 1 else NON if max(perdues) >= 3 else INDECIS
    r["réponses"]["C, vocabulaire"] = OUI if pareil >= 12 else NON if pareil <= 7 else INDECIS
    return r


def une_page(page):
    """Une page écrite avec des mots inventés, d'après les autres feuilles du même scribe."""
    h, f = next((x["main"], x["feuille"]) for x in R.lire("ZL") if x["page"] == page)
    L = [x for x in R.lire("ZL") if x["main"] == h]
    s = Inventeur([x for x in L if x["feuille"] == f], [x for x in L if x["feuille"] != f], nombres_176())
    return [x for x in s.ecrire(random.Random(GRAINE)) if x["page"] == page]


if __name__ == "__main__":
    if "--page" in sys.argv:
        for x in une_page(sys.argv[sys.argv.index("--page") + 1]):
            print(("\n" if x["debut"] else "") + "".join("".join(w) + ("   " if s == "|" else " ") for w, s in zip(x["mots"], x["seps"] + [""])))
    else:
        nom, r = ("ESSAIS.json", essais()) if "--essais" in sys.argv else ("RESULTAT.json", epreuve())
        with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
        print(r.get("réponses", "ESSAIS.json écrit"))
