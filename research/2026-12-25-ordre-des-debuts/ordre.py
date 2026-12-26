#!/usr/bin/env python3
"""Étude 174. D'une ligne à la suivante, le scribe 3 suit-il le même ordre que les scribes 1 et 2 ?

On ne lit que le premier signe de chaque ligne. Chez les scribes 1 et 2, on passe plus souvent de « o » à « q », puis de « q » à « y », que dans
l'autre sens. Le programme apprend ces sens chez eux, puis regarde si les lignes du scribe 3 vont dans le même sens.

Bibliothèque standard, aucun réseau. Les transcriptions ZL et IT sont lues avec le programme de l'étude 163.
    python3 -B ordre.py --essais                    ce que l'épreuve peut voir, et de vrais textes ; le scribe 3 reste masqué ; écrit ESSAIS.json
    python3 -B ordre.py --nuremberg labels.zip      la même mesure chez six scribes de Nuremberg (archive de l'étude 169) ; complète ESSAIS.json
    python3 -B ordre.py                             l'épreuve, une fois le protocole publié ; écrit RESULTAT.json
"""
import json, math, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path[:0] = [os.path.join(RACINE, "research", d) for d in ("2026-12-22-regles-des-scribes", "2026-12-25-scribes-de-nuremberg")]
import regles as R                                                         # noqa: E402

LISSAGE = 2.0                                                              # ajouté à chaque compte, pour ne pas croire un passage vu une fois
SEUIL, PEU, ASSEZ = .05, .2, .75                                           # risque accepté ; parts de la force attendue : voir « juger »
VERITES, LIVRES, GRAINE = (0, .25, .5, .75, 1), 1000, 20261225             # livres fabriqués : part de l'ordre gardée ; nombre de livres
DEVINES = ({"o", "q"}, {"q", "ch"})                                         # passages dont un compte public laissait deviner le sens
OUI, NON, INDECIS = "oui", "non", "indécis"
OUVERT = False                                                             # vrai seulement dans l'épreuve : voir « lire »


# ---------------------------------------------------------------- les suites de lignes

def lire(nom, main):
    """Paragraphes d'un scribe : {(page, numéro de la première ligne) : (feuille, [(premier signe, place)])}, première ligne exclue.
    Un signe illisible, ou qui n'est pas en tête de ligne, vaut None. La place compte les lignes depuis le début du paragraphe et jusqu'à sa fin."""
    blocs = []
    for x in R.lire(nom):
        if x["main"] == main:
            if blocs and x["suite"]:
                blocs[-1].append(x)
            else:
                blocs.append([x])
    r = {}
    for b in blocs:
        s = []
        for i, x in enumerate(b[1:], 1):
            g = x["mots"][0][0]
            g = g if x["debut_net"] and g not in R.DOUTEUX else None
            if main == "3" and g and not OUVERT:
                g = "masqué"
            s.append((g, (min(i, 3), min(len(b) - 1 - i, 2))))
        if len(s) > 1:
            r[b[0]["page"], b[0]["num"]] = (b[0]["feuille"], s)
    return r


def tout_lire():
    """Les trois scribes, dans ZL et dans IT. La feuille que le scribe 3 partage avec un autre ne sert pas à apprendre."""
    B = {n: {m: lire(n, m) for m in "123"} for n in ("ZL", "IT")}
    for n in B:
        prises = {f for f, _ in B[n]["3"].values()}
        for m in "12":
            B[n][m] = {k: v for k, v in B[n][m].items() if v[0] not in prises}
    return B


def passages(s, ecart=1):
    """Couples de lignes voisines (signe, place, signe suivant, place suivante), quand les deux signes sont lisibles."""
    return [(u, p, v, q) for (u, p), (v, q) in zip(s, s[ecart:]) if u and v]


def apprendre(blocs):
    """Le sens de chaque passage : positif si u -> v est plus fréquent que v -> u. sens(u, v) = -sens(v, u)."""
    n = Counter((u, v) for _, s in blocs for u, _, v, _ in passages(s))
    return lambda u, v: math.log((n[u, v] + LISSAGE) / (n[v, u] + LISSAGE))


def noter(blocs, sens, ecart=1):
    """Note de chaque feuille : somme des sens de ses passages, moins ce qu'annonce déjà la place des deux lignes dans leur paragraphe.
    Rend {feuille : [note, passages, passages dans le sens habituel, passages dans l'autre sens, part due à la place]}."""
    P = [(f, c) for f, s in blocs for c in passages(s, ecart)]
    place = defaultdict(set)                                               # chaque ligne qui sert compte une fois
    for k, (f, s) in enumerate(blocs):
        for i, (u, p) in enumerate(s):
            if u and any(0 <= j < len(s) and s[j][0] for j in (i - ecart, i + ecart)):
                place[p].add((k, i, u))
    part = {p: [(u, n / len(e)) for u, n in sorted(Counter(u for _, _, u in e).items())] for p, e in place.items()}
    du = {}
    F = defaultdict(lambda: [0.0, 0, 0, 0, 0.0])
    for f, (u, p, v, q) in P:
        if (p, q) not in du:
            du[p, q] = 0.0 if p == q else sum(a * b * sens(x, y) for x, a in part[p] for y, b in part[q])
        t, z = sens(u, v), F[f]
        z[0] += t - du[p, q]; z[1] += 1; z[4] += du[p, q]
        z[2] += t > 1e-9; z[3] += t < -1e-9
    return dict(F)


def hasard(notes):
    """Part des retournements de feuilles entières qui donnent une somme au moins aussi grande. Tous sont essayés jusqu'à 16 feuilles."""
    vrai = sum(notes) - 1e-9
    if len(notes) <= 16:
        S = [0.0]
        for x in notes:
            S = [s + x for s in S] + [s - x for s in S]
        return sum(s >= vrai for s in S) / len(S)
    alea, n = random.Random(GRAINE), 20000
    return (1 + sum(sum(x if alea.random() < .5 else -x for x in notes) >= vrai for _ in range(n))) / (n + 1)


def total(F):
    n, h, a = (sum(x[i] for x in F.values()) for i in (1, 2, 3))
    s = sum(x[0] for x in F.values())
    return dict(note=round(s, 2), pour_mille=round(1000 * s / n, 1), passages=n, habituel=h, autre=a, sur_cent=round(100 * h / (h + a), 1) if h + a else None,
                feuilles=len(F), feuilles_dans_le_sens=sum(x[0] > 0 for x in F.values()), part_de_la_place=round(sum(x[4] for x in F.values()), 2))


def attendue(B):
    """Force de l'ordre entre les scribes 1 et 2, chacun jugé avec les sens de l'autre : note moyenne d'un passage."""
    F = [noter(list(B[b].values()), apprendre(B[a].values())) for a, b in (("1", "2"), ("2", "1"))]
    return sum(x[0] for f in F for x in f.values()) / sum(x[1] for f in F for x in f.values())


def juger(N, force):
    """Une feuille vaut la moyenne de ses notes dans ZL et dans IT, avec m ce que donnerait la force attendue. Deux questions : cette note dépasse-t-elle
    un cinquième de m, plus que dans un vrai texte ? est-elle sous les trois quarts de m ? Rend (hasard du oui, hasard du non, note / m, réponse)."""
    v = [(sum(N[t][f][0] for t in N if f in N[t]) / 2, sum(force[t] * N[t][f][1] for t in N if f in N[t]) / 2) for f in sorted(set().union(*N.values()))]
    o, n = hasard([x - PEU * m for x, m in v]), hasard([ASSEZ * m - x for x, m in v])
    return o, n, sum(x for x, _ in v) / sum(m for _, m in v), OUI if o <= SEUIL else NON if n <= SEUIL else INDECIS


# ---------------------------------------------------------------- essais, sans le scribe 3

def livre(tache):
    """Un livre fabriqué, grand comme le scribe 3, fait des paragraphes du scribe 1 ou du 2, avec les sens appris chez l'autre. Chacune de ses feuilles
    reprend une feuille tirée au sort, puis une autre si la première ne suffit pas. Chaque paragraphe est retourné avec la probabilité
    (1 - verite) / 2 : à 1, l'ordre est intact ; à 0, il n'y en a plus, mais les signes voisins restent voisins."""
    k, verite = tache
    B, tailles, force, sens = _D
    alea = random.Random("%d %s %d" % (GRAINE, verite, k))
    b, D = "21"[k % 2], {"ZL": [], "IT": []}
    cles = defaultdict(list)
    for c in sorted(set(B["ZL"][b]) & set(B["IT"][b])):
        if passages(B["ZL"][b][c][1]):
            cles[B["ZL"][b][c][0]].append(c)
    feuilles = sorted(cles)
    for i, n in enumerate(tailles):
        vus, pile = 0, []
        while vus < n:
            if not pile:
                pile = cles[alea.choice(feuilles)][:]; alea.shuffle(pile)
            c, tourne = pile.pop(), alea.random() < (1 - verite) / 2
            s = {t: B[t][b][c][1][:max(2, n - vus + 1)] for t in D}
            vus += max(1, len(passages(s["ZL"])))
            for t in D:
                g = [u for u, _ in s[t]]
                D[t].append((i, [(u, p) for u, (_, p) in zip(g[::-1] if tourne else g, s[t])]))
    return verite, juger({t: noter(D[t], sens[t, b]) for t in D}, force)[3]


def preparer(d):
    global _D
    B, tailles, force = d
    _D = B, tailles, force, {(t, b): apprendre(B[t][a].values()) for t in B for a, b in (("1", "2"), ("2", "1"))}


def moities(P):
    """Un vrai texte : les sens appris sur une moitié des unités, jugés sur l'autre, puis l'inverse. P : [(unité, [premiers signes])]."""
    blocs = [(u, [(g, (min(i, 3), min(len(s) - 1 - i, 2))) for i, g in enumerate(s)][1:]) for u, s in P if len(s) > 2]
    unites = sorted({u for u, _ in blocs}, key=str)
    groupe = {u: i % 2 for i, u in enumerate(unites)}
    F = {}
    for m in (0, 1):
        F.update(noter([b for b in blocs if groupe[b[0]] == m], apprendre([b for b in blocs if groupe[b[0]] != m])))
    return dict(total(F), hasard=round(hasard([F[u][0] for u in sorted(F, key=str)]), 4))


def vrais_textes():
    import comparer as C, etalonnage as E
    r = {}
    for nom, P in (("Divine Comédie, vers", E.dante()), ("Macer, poème latin sur les plantes", E.macer())):
        r[nom] = moities([(u, [m[0][0] for m in V if m]) for u, V in enumerate(P)])
        r[nom + ", recoupé trois mots plus loin"] = moities([(u, [m[0][0] for m in V if m]) for u, V in enumerate(E.couper_plus_loin(P))])
    for g in "AB":
        L, S = C.procede(g, GRAINE), []
        for x in L:
            if not (S and x["suite"]):
                S.append((x["feuille"], []))
            S[-1][1].append(x["mots"][0][0])
        r["Programme de copie (étude 79), pages " + g] = moities(S)
    return r


def nuremberg(archive):
    """Sens appris chez cinq scribes, jugés chez le sixième. Livres 3 à 5 ; une lettre est un paragraphe, une vue est l'unité."""
    import epreuve as N
    X, r = [x for x in N.nuremberg(archive, N.LIVRES, "S")["S"] if x["main"] in N.FERMES], {}
    B = defaultdict(list)
    for x in X:
        if not (B[x["main"]] and x["suite"]):
            B[x["main"]].append((x["unite"], []))
        B[x["main"]][-1][1].append(x["mots"][0][0] if x["mots"] and x["net0"] else None)
    B = {m: [(u, [(g, (min(i, 3), min(len(s) - 1 - i, 2))) for i, g in enumerate(s)][1:]) for u, s in v if len(s) > 2] for m, v in B.items()}
    for m in sorted(B):
        F = noter(B[m], apprendre([b for k, v in B.items() if k != m for b in v]))
        r[m] = dict(total(F), hasard=round(hasard([F[u][0] for u in sorted(F, key=str)]), 4))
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


def essais():
    B = tout_lire()
    tailles = Counter()
    for f, s in B["ZL"]["3"].values():
        tailles[f] += len(passages(s))
    tailles = sorted(x for x in tailles.values() if x)
    force = {n: attendue(B[n]) for n in B}
    r = {"scribe 3": {n: dict(passages=sum(len(passages(s)) for _, s in B[n]["3"].values()), feuilles=len({f for f, s in B[n]["3"].values() if passages(s)}))
                      for n in B}, "passages par feuille du scribe 3, ZL": tailles,
         "force attendue": {n: round(force[n], 4) for n in B}, "scribes 1 et 2": {}}
    for n in B:
        for a, b in (("1", "2"), ("2", "1")):
            sens = apprendre(B[n][a].values())
            for e in (1, 2, 3):
                F = noter(list(B[n][b].values()), sens, e)
                r["scribes 1 et 2"]["%s, appris chez %s, jugé chez %s, à %d ligne%s" % (n, a, b, e, "s" * (e > 1))] = dict(
                    total(F), hasard=round(hasard([F[f][0] for f in sorted(F)]), 4))
    with Pool(initializer=preparer, initargs=((B, tailles, force),)) as p:
        c = Counter(p.imap_unordered(livre, [(k, v) for v in VERITES for k in range(LIVRES)], chunksize=20))
    r["livres fabriqués, sur 1000"] = {str(v): {x: c[v, x] for x in (OUI, NON, INDECIS)} for v in VERITES}
    r["vrais textes et programme de copie"] = vrais_textes()
    r["Nuremberg"] = ouvrir("ESSAIS.json").get("Nuremberg")
    return r


# ---------------------------------------------------------------- l'épreuve

def epreuve():
    global OUVERT
    OUVERT = True
    B = tout_lire()
    r, notes, forces = {}, {}, {}
    for n in B:
        D, trois = B[n], list(B[n]["3"].values())
        deux = list(D["1"].values()) + list(D["2"].values())
        force, sens = attendue(D), apprendre(deux)
        F = notes[n] = noter(trois, sens)
        forces[n] = force
        x = dict(total(F), force=round(total(F)["note"] / total(F)["passages"] / force, 3), hasard=round(hasard([F[f][0] for f in sorted(F)]), 4),
                 par_feuille={f: [round(z[0], 2)] + z[1:4] for f, z in sorted(F.items())})
        x["autres lectures"] = {}
        for nom, s, e in (("sens du scribe 1 seul", apprendre(D["1"].values()), 1), ("sens du scribe 2 seul", apprendre(D["2"].values()), 1),
                          ("sans les passages entre o et q, ni entre q et ch", lambda u, v: 0.0 if {u, v} in DEVINES else sens(u, v), 1),
                          ("à deux lignes", sens, 2), ("à trois lignes", sens, 3)):
            G = noter(trois, s, e)
            x["autres lectures"][nom] = dict(total(G), hasard=round(hasard([G[f][0] for f in sorted(G)]), 4))
        c = {k: Counter((u, v) for _, s in b for u, _, v, _ in passages(s)) for k, b in (("1", D["1"].values()), ("2", D["2"].values()), ("3", trois))}
        S = sorted({u for k in c for p in c[k] for u in p})
        orient = sorted(((c["1"][u, v] + c["2"][u, v] - c["1"][v, u] - c["2"][v, u], u, v) for u in S for v in S if sens(u, v) > 0), reverse=True)[:10]
        x["passages"] = {"%s → %s" % (u, v): {k: [c[k][u, v], c[k][v, u]] for k in c} for _, u, v in orient}
        r[n] = x
    dire = lambda N: dict(zip(("hasard du oui", "hasard du non", "force", "réponse"), (round(v, 4) if isinstance(v, float) else v for v in juger(N, forces))))
    return {"épreuve": dire(notes), "sans une feuille": {f: dire({n: {k: z for k, z in notes[n].items() if k != f} for n in notes})
                                                         for f in sorted(notes["ZL"])}, **r}


if __name__ == "__main__":
    if "--nuremberg" in sys.argv:
        ranger("ESSAIS.json", dict(ouvrir("ESSAIS.json"), Nuremberg=nuremberg(sys.argv[sys.argv.index("--nuremberg") + 1])))
    elif "--essais" in sys.argv:
        ranger("ESSAIS.json", essais())
    else:
        r = epreuve(); ranger("RESULTAT.json", r); print("Réponse :", r["épreuve"])
