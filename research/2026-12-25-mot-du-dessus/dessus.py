#!/usr/bin/env python3
"""Étude 175. Le premier mot d'une ligne est-il tiré de celui du dessus ?

D'une ligne à la suivante, les débuts suivent un ordre : « o », puis « q », par exemple (règle 11). Un geste simple le donnerait : reprendre le premier
mot du dessus et en changer le début, « okeey » puis « qokeey ». Alors le reste du mot, « keey », passerait d'une ligne à l'autre. On le mesure.

Bibliothèque standard, aucun réseau. Les transcriptions sont lues avec le programme de l'étude 163, l'ordre des débuts avec celui de l'étude 174.
    python3 -B dessus.py --essais                   ce que l'épreuve peut voir, et de vrais textes ; écrit ESSAIS.json
    python3 -B dessus.py --nuremberg labels.zip     la même mesure chez six scribes de Nuremberg (archive de l'étude 169) ; complète ESSAIS.json
    python3 -B dessus.py                            l'épreuve, une fois le protocole publié ; écrit RESULTAT.json
Tant que l'épreuve n'est pas lancée, les premiers mots sont mélangés dès la lecture : aucune vraie ligne n'est comparée à celle du dessus.
"""
import itertools, json, os, random, sys
from collections import Counter, defaultdict
from functools import lru_cache
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-25-ordre-des-debuts"))
import ordre as O                                                          # noqa: E402

R = O.R
O.OUVERT = True                                                            # les premiers signes sont connus depuis l'étude 174 ; pas le reste des mots
OUVERT = False                                                             # vrai seulement dans l'épreuve : voir « lire »
LIMITE, SEUIL, LOIN = .08, .05, 2                                          # part décisive : voir METHODS.md ; risque accepté ; distance des témoins
VERITES, LIVRES, GRAINE = (0, .25, .5, .75, 1), 400, 20261226              # livres fabriqués : part de l'ordre due au geste ; nombre de livres
OUI, NON, INDECIS = "oui", "non", "indécis"


# ---------------------------------------------------------------- deux mots

def ouverture(m):
    """Longueur du début d'un mot : « qo » ensemble, sinon un seul signe."""
    return 2 if m[:2] == ("q", "o") else 1


@lru_cache(None)
def pareil(a, b):
    """1 si a et b sont identiques, 0 si rien n'y est commun : 1 moins le nombre de retouches, rapporté au plus long. 0 si l'un est vide."""
    if not a or not b:
        return 0.0
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1):
            q.append(min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (x != y)))
        p = q
    return 1 - p[-1] / max(len(a), len(b))


@lru_cache(None)
def reste(a, b):
    """Ce que b garde de a quand on change le début : début remplacé, ajouté ou ôté. On retient le cas le plus favorable."""
    ra, rb = a[ouverture(a):], b[ouverture(b):]
    return max(pareil(ra, rb), pareil(a, rb), pareil(ra, b))


# ---------------------------------------------------------------- lecture

def lire(nom, main, prises=()):
    """Paragraphes d'un scribe, première ligne exclue : [(feuille, [(page, premier mot ou None, tous les mots)])]. None : mot douteux, ou qui n'est
    pas en tête de ligne. « prises » : feuilles laissées de côté. Hors de l'épreuve, les premiers mots sont mélangés tout de suite."""
    blocs = []
    for x in R.lire(nom):
        if x["main"] == main and x["feuille"] not in prises:
            if not (blocs and x["suite"]):
                blocs.append((x["feuille"], []))
            m = x["mots"][0]
            blocs[-1][1].append((x["page"], m if x["debut_net"] and not R.DOUTEUX & set(m) else None, tuple(x["mots"])))
    blocs = [(f, s[1:]) for f, s in blocs if len(s) > 2]
    return blocs if OUVERT else melanger(blocs, random.Random("%d %s %s" % (GRAINE, nom, main)))


def melanger(blocs, alea):
    """Échange les premiers mots entre les lignes d'une même feuille qui s'ouvrent par le même signe. L'ordre des débuts reste, le lien entre deux
    lignes disparaît. Un mot seul de son espèce est remplacé par celui d'une autre feuille."""
    cases = defaultdict(list)
    for i, (f, s) in enumerate(blocs):
        for j, (_, m, _) in enumerate(s):
            if m:
                cases[f, m[0]].append((i, j))
    mots = {c: [blocs[i][1][j][1] for i, j in v] for c, v in cases.items()}
    neuf = [(f, list(s)) for f, s in blocs]
    for c in sorted(cases):
        w = mots[c][:]
        if len(w) == 1:
            w = [alea.choice([m for d in sorted(mots) if d[1] == c[1] and d != c for m in mots[d]] or w)]
        alea.shuffle(w)
        for (i, j), m in zip(cases[c], w):
            neuf[i][1][j] = (neuf[i][1][j][0], m, None)
    return neuf


def trois_scribes(nom):
    """Les lignes des scribes 1, 2 et 3 et, pour chacun, le sens habituel des passages : celui que l'étude 174 lui a appris chez les autres."""
    D = O.tout_lire()[nom]
    prises = {f for f, _ in D["3"].values()}
    un, deux = list(D["1"].values()), list(D["2"].values())
    sens = {"1": O.apprendre(deux), "2": O.apprendre(un), "3": O.apprendre(un + deux)}
    return {m: lire(nom, m, prises if m in "12" else ()) for m in "123"}, sens


# ---------------------------------------------------------------- la mesure

def comparer(blocs, choix, tous_les_mots=False):
    """{feuille : [somme de (ressemblance - témoin), somme de (1 - témoin), passages, restes identiques, restes identiques chez les témoins]} pour les
    couples de lignes voisines que choix(a, b) retient. Le témoin d'un couple (a au-dessus, b dessous) est la ressemblance moyenne
    de a avec les autres mots de la page qui s'ouvrent comme b, et de b avec ceux qui s'ouvrent comme a, à deux lignes de distance au moins. S'il y en a
    moins de deux, on les prend dans la feuille.
    tous_les_mots : b est comparé au plus proche des mots de la ligne du dessus ; le témoin est le même calcul avec les autres lignes de la page, sauf
    la dernière de chaque paragraphe, souvent plus courte, et qui n'est au-dessus d'aucune autre."""
    page, feuille, rangs, n = defaultdict(list), defaultdict(list), [], 0
    for f, s in blocs:
        rangs.append(n)
        for i, (g, m, L) in enumerate(s, 1):
            if m and not (tous_les_mots and i == len(s)):
                cle = None if tous_les_mots else m[0]
                page[g, cle].append((n, m, L)); feuille[f, cle].append((n, m, L))
            n += 1
    F = defaultdict(lambda: [0.0, 0.0, 0, 0, 0.0])
    for (f, s), d in zip(blocs, rangs):
        for i, ((g, a, L), (h, b, _)) in enumerate(zip(s, s[1:]), d):
            if not (a and b and choix(a, b)):
                continue
            for lots, k in ((page, h), (feuille, f)):
                if tous_les_mots:
                    t = [max(reste(w, b) for w in K) for j, _, K in lots[k, None] if abs(j - i - 1) >= LOIN]
                else:
                    t = [reste(a, m) for j, m, _ in lots[k, b[0]] if abs(j - i) >= LOIN]
                    t += [reste(m, b) for j, m, _ in lots[k, a[0]] if abs(j - i - 1) >= LOIN]
                if len(t) > 1:
                    break
            if t:
                c, x, z = sum(t) / len(t), max(reste(w, b) for w in L) if tous_les_mots else reste(a, b), F[f]
                z[0] += x - c; z[1] += 1 - c; z[2] += 1; z[3] += x == 1; z[4] += sum(y == 1 for y in t) / len(t)
    return dict(F)


def habituel(sens):
    return lambda a, b: sens(a[0], b[0]) > 1e-9


def autre(sens):
    return lambda a, b: sens(a[0], b[0]) < -1e-9


def change(a, b):
    return a[0] != b[0]


def deja(b):
    """Mot du bas en « d », « y » ou « s » devant « ch » ou « sh » : l'étude 167 a déjà cherché son reste dans les débuts de ligne du dessus."""
    return b[0] in ("d", "y", "s") and b[1:2] in (("ch",), ("sh",))


def neuf(sens):
    """Les passages de l'épreuve : sens habituel, sans ceux que l'étude 167 avait déjà comptés."""
    return lambda a, b: sens(a[0], b[0]) > 1e-9 and not deja(b)


def reunir(*lots):
    """Moyenne de ZL et d'IT, feuille par feuille."""
    return {f: [sum(F.get(f, (0,) * 5)[i] for F in lots) / len(lots) for i in range(5)] for f in sorted(set().union(*lots))}


def lecture(F, tirages=20000, graine=GRAINE):
    """La part est la somme des écarts divisée par ce qu'ils seraient si tout le reste passait. Puis on garde chaque feuille à pile ou face, on refait le
    calcul, et on recommence : 20 000 fois, ou de toutes les façons possibles jusqu'à 14 feuilles. Rend la part et ses bornes, puis tous les tirages."""
    v = [F[f][:2] for f in sorted(F)]
    if len(v) <= 14:
        choix = itertools.product((0, 1), repeat=len(v))
    else:
        alea = random.Random(graine)
        choix = (map(int, format(alea.getrandbits(len(v)), "0%db" % len(v))) for _ in range(tirages))
    parts = []
    for c in choix:
        x = m = 0.0
        for g, (a, b) in zip(c, v):
            if g:
                x += a; m += b
        if m:
            parts.append(x / m)
    parts.sort()
    r = dict(part=round(sum(a for a, _ in v) / sum(b for _, b in v), 4), de=round(parts[int(.05 * len(parts))], 4), à=round(parts[int(.95 * len(parts))], 4))
    noms = ((2, "passages"), (3, "restes identiques"), (4, "restes identiques attendus"))
    return dict(r, feuilles=len(v), **{nom: round(sum(z[i] for z in F.values()), 1) for i, nom in noms}), parts


def decider(F, limite=LIMITE, **k):
    """Oui : la part dépasse la limite dans 95 tirages sur 100 au moins. Non : elle est dessous dans 95 sur 100 au moins. Sinon, indécis."""
    r, parts = lecture(F, **k)
    o, n = sum(p <= limite for p in parts) / len(parts), sum(p >= limite for p in parts) / len(parts)
    return dict(réponse=OUI if o <= SEUIL else NON if n <= SEUIL else INDECIS, hasard_du_oui=round(o, 4), hasard_du_non=round(n, 4), **r)


def besoin(blocs, sens):
    """Parmi les passages dans le sens habituel, part qui dépasse le nombre de passages dans l'autre sens. Si le geste crée tout l'ordre, il a fait
    au moins ceux-là."""
    n = Counter(sens(a[0], b[0]) > 0 for _, s in blocs for (_, a, _), (_, b, _) in zip(s, s[1:]) if a and b and abs(sens(a[0], b[0])) > 1e-9)
    return [n[True], n[False]]


def passages_neufs(nom):
    """Nombre de passages de l'épreuve, chez chaque scribe. On ne regarde que les deux premiers signes du mot du bas, sans rien comparer."""
    global OUVERT
    avant, OUVERT = OUVERT, True
    blocs, sens = trois_scribes(nom)
    OUVERT = avant
    n = {m: sum(bool(a and b and neuf(sens[m])(a, b)) for _, s in blocs[m] for (_, a, _), (_, b, _) in zip(s, s[1:])) for m in "123"}
    return dict(n, ensemble=sum(n.values()))


# ---------------------------------------------------------------- essais, sur des lignes mélangées

def entiere(blocs):
    """La mesure déjà vue à l'étude 174 : ressemblance des deux premiers mots entiers, moins celle du mot du haut avec les autres premiers mots de la
    page. En points sur 100. Elle sert à dire ce que valait ce qu'on savait déjà."""
    page, lignes, s, n = defaultdict(list), [(k, g, m) for k, (_, b) in enumerate(blocs) for g, m, _ in b], 0.0, 0
    for i, (_, g, m) in enumerate(lignes):
        if m:
            page[g].append((i, m))
    for i, ((k, _, a), (q, g, b)) in enumerate(zip(lignes, lignes[1:])):
        c = [m for j, m in page[g] if j not in (i, i + 1)] if a and b and k == q else []
        if c:
            s += pareil(a, b) - sum(pareil(a, m) for m in c) / len(c); n += 1
    return 100 * s / n


def retoucher(m, alea, signes):
    """Une retouche de plus, au hasard : un signe ôté, changé ou ajouté."""
    i, quoi = alea.randrange(len(m)), alea.randrange(3) if len(m) > 1 else 1 + alea.randrange(2)
    return m[:i] + ((), (alea.choice(signes),), (alea.choice(signes), m[i]))[quoi] + m[i + 1:]


def livre(tache):
    """Un livre fabriqué : les lignes des trois scribes, premiers mots mélangés. Le geste y est ajouté, de haut en bas, à une part des passages habituels :
    la seconde ligne garde son début, et prend le premier mot du dessus, entier ou sans son début (à pile ou face)."""
    k, verite, retouche = tache
    alea, F, vu = random.Random("%d %s %s %d" % (GRAINE, verite, retouche, k)), {}, {}
    blocs, sens, part, signes = _D
    for m in "123":
        B, h = melanger(blocs[m], alea), habituel(sens[m])
        for _, s in B:
            for i in range(len(s) - 1):
                a, b = s[i][1], s[i + 1][1]
                if a and b and h(a, b) and alea.random() < verite * part[m]:
                    c = a if alea.random() < .5 else a[ouverture(a):]
                    if c and retouche and alea.random() < .5:
                        c = retoucher(c, alea, signes[m])
                    s[i + 1] = (s[i + 1][0], b[:ouverture(b)] + c, None)
        F.update(comparer(B, neuf(sens[m])))
        if k < 60 and m in "12":
            vu[m] = entiere(B)
    return verite, retouche, decider(F, tirages=1000, graine=k), vu


def preparer(d):
    global _D
    blocs, sens, part, signes = d
    _D = blocs, sens(), part, signes


def sens_zl():
    return trois_scribes("ZL")[1]


def en_blocs(U):
    """Un vrai texte : [(unité, [premier mot de chaque ligne])], première ligne exclue."""
    return [(u, [(u, m, None) for m in s][1:]) for u, s in U if len(s) > 2]


def vrais_textes():
    sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-25-scribes-de-nuremberg"))
    import comparer as C, etalonnage as E
    r = {}
    for nom, P in (("Divine Comédie, vers", E.dante()), ("Macer, poème latin sur les plantes", E.macer())):
        for suite, Q in (("", P), (", recoupé trois mots plus loin", E.couper_plus_loin(P))):
            r[nom + suite] = decider(comparer(en_blocs([("%03d" % u, [tuple(m[0]) for m in V if m]) for u, V in enumerate(Q)]), change))
    for g in "AB":
        U = []
        for x in C.procede(g, GRAINE):
            if not (U and x["suite"]):
                U.append((x["feuille"], []))
            U[-1][1].append((x["page"], tuple(x["mots"][0]), None))
        r["Programme de copie (étude 79), pages " + g] = decider(comparer([(f, s[1:]) for f, s in U if len(s) > 2], change))
    return r


def nuremberg(archive):
    """Livres 3 à 5. Une lettre est un paragraphe, une vue est une page et une unité."""
    sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-25-scribes-de-nuremberg"))
    import epreuve as N
    U = defaultdict(list)
    for x in N.nuremberg(archive, N.LIVRES, "S")["S"]:
        if x["main"] in N.FERMES:
            if not (U[x["main"]] and x["suite"]):
                U[x["main"]].append((x["unite"], []))
            U[x["main"]][-1][1].append(tuple(x["mots"][0]) if x["mots"] and x["net0"] else None)
    return {m: decider(comparer(en_blocs([(str(u), s) for u, s in v]), change)) for m, v in sorted(U.items())}


def essais():
    r = {"passages, sens habituel et autre sens": {}, "part qu'il faudrait": {}, "passages de l'épreuve": {t: passages_neufs(t) for t in ("ZL", "IT")}}
    for t in ("ZL", "IT"):
        blocs, sens = trois_scribes(t)
        n = {m: besoin(blocs[m], sens[m]) for m in "123"}
        n["ensemble"] = [sum(x) for x in zip(*n.values())]
        r["passages, sens habituel et autre sens"][t] = n
        r["part qu'il faudrait"][t] = {m: round((h - o) / h, 3) for m, (h, o) in n.items()}
        r["lignes mélangées, " + t] = decider({f: z for m in "123" for f, z in comparer(blocs[m], neuf(sens[m])).items()})
    blocs = trois_scribes("ZL")[0]
    signes = {m: [x for _, s in blocs[m] for _, w, _ in s if w for x in w] for m in "123"}
    d = blocs, sens_zl, r["part qu'il faudrait"]["ZL"], signes
    with Pool(initializer=preparer, initargs=(d,)) as p:
        L = p.map(livre, [(k, v, x) for x in (False, True) for v in VERITES for k in range(LIVRES)], chunksize=10)
    F = r["livres fabriqués, sur %d" % LIVRES] = {"reste intact": {}, "reste retouché une fois sur deux": {}}
    for nom, q in zip(F, (False, True)):
        for v in VERITES:
            x, vu = zip(*((z, e) for w, y, z, e in L if (w, y) == (v, q)))
            F[nom][str(v)] = dict(Counter(z["réponse"] for z in x), **{"part moyenne": round(sum(z["part"] for z in x) / LIVRES, 4),
                                                                       "restes identiques": round(sum(z["restes identiques"] for z in x) / LIVRES, 1),
                                                                       "mesure de l'étude 174, scribes 1 et 2": [
                                                                           round(sum(e[m] for e in vu if e) / 60, 1) for m in "12"]})
    r["vrais textes et programme de copie"] = vrais_textes()
    r["Nuremberg"] = ouvrir("ESSAIS.json").get("Nuremberg")
    return r


# ---------------------------------------------------------------- l'épreuve

def epreuve():
    global OUVERT
    OUVERT = True
    T, r = {t: trois_scribes(t) for t in ("ZL", "IT")}, {}

    def mesurer(choix, tous=False):
        """choix(sens) : quels passages. Rend {scribe : feuilles, moyenne de ZL et d'IT} et {transcription : feuilles des trois scribes}."""
        F = {t: {m: comparer(T[t][0][m], choix(T[t][1][m]), tous) for m in "123"} for t in T}
        G = {"scribe " + m: reunir(F["ZL"][m], F["IT"][m]) for m in "123"}
        return dict({"trois scribes": {f: z for x in G.values() for f, z in x.items()}}, **G,
                    **{t: {f: z for m in "123" for f, z in F[t][m].items()} for t in T})

    def lire_tout(*k):
        return {nom: lecture(F)[0] for nom, F in mesurer(*k).items()}
    F = mesurer(neuf)
    r["épreuve"] = decider(F["trois scribes"])
    r["la même, chacun à part"] = {nom: lecture(x)[0] for nom, x in F.items() if nom != "trois scribes"}
    r["par feuille"] = {f: [round(x, 3) for x in z] for f, z in F["trois scribes"].items()}
    r["avec les passages déjà comptés"] = lire_tout(habituel)
    r["passages dans l'autre sens"] = lire_tout(autre)
    r["tous les passages où le début change"] = lire_tout(lambda s: change)
    r["n'importe quel mot de la ligne du dessus"] = lire_tout(lambda s: change, True)
    r["quelques passages"] = {}
    for c in ("oq", "qo", "dq", "qd", "qy", "yq", "yd", "dy"):
        r["quelques passages"]["%s → %s" % tuple(c)] = lecture(mesurer(lambda s: lambda a, b: a[0] + b[0] == c)["trois scribes"])[0]
    return r


def ouvrir(nom):
    try:
        with open(os.path.join(ICI, nom), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def ranger(nom, r):
    with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")


if __name__ == "__main__":
    if "--nuremberg" in sys.argv:
        ranger("ESSAIS.json", dict(ouvrir("ESSAIS.json"), Nuremberg=nuremberg(sys.argv[sys.argv.index("--nuremberg") + 1])))
    elif "--essais" in sys.argv:
        ranger("ESSAIS.json", essais())
    else:
        r = epreuve(); ranger("RESULTAT.json", r); print("Réponse :", r["épreuve"])
