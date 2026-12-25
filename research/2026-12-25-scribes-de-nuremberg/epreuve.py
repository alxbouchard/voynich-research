#!/usr/bin/env python3
"""Suffit-il de remplir des lignes de prose pour faire apparaître les règles des scribes du Voynich ? Étude 169.

    python3 -B epreuve.py --reperes                         les mesures sur le Voynich, et la limite de chaque règle
    python3 -B epreuve.py --essai LIVRE_2                   mise au point : dossier du livre 2, ou labels.zip
    python3 -B epreuve.py --entree labels.zip               livres 3, 4 et 5 : ce que le programme sait lire, sans aucun effet
    python3 -B epreuve.py --livres-fermes labels.zip        l'épreuve, livres 3, 4 et 5 : RESULTAT.json

Les deux premières commandes écrivent dans ETALONNAGE.json. On apprend toujours chez les AUTRES scribes, sur d'autres vues du registre
(ou d'autres feuilles du Voynich), puis on mesure chez le scribe essayé. Bibliothèque standard, aucun réseau. Python 3.9 ou plus.
"""
import hashlib, json, math, os, random, re, sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, ICI)
import nuremberg as N          # noqa: E402

LISSE, APPRIS, TIRAGES_APPRIS, TIRAGES, GRAINE = 4.0, 2500, 10, 10000, 20261225
RATIO, MINI, NB_MINI = 2.0, 0.005, 5            # signe favori : deux fois plus fréquent à cette place, 0,5 % des cas, 5 cas
PLACES = ("ouvre", "ferme", "paragraphe", "premiere")
JEUX = ("ordre", "voisins", "retour", "meme") + PLACES
REGLES = {"1": "ordre", "2": "voisins", "3": "retour", "4": "favori ouvre", "5": "favori ferme", "6": "meme", "7": "favori paragraphe",
          "8": "favori premiere"}
OUVERTS, FERMES = ("N1", "N7", "N2", "N6"), ("N9", "N1", "N7", "N8", "N2", "N6")      # scribes du livre 2, puis des livres 3 à 5
BUREAU, PREMIER, LIVRES = "bureau", "N9", ("3", "4", "5")
ARCHIVE = "59e5264acb4546477567e78c8b3d444c472f1a0a5256ee0ee7d0407a70904652"
CONNUES = {"ex", "expan", "del", "hi", "gap", "add", "note", "ab"}      # balises du livre 2


# ------------------------------------------------------------------ comptes

def dedans(L):
    return [w for w in L["mots"][1:-1] if w]


def paragraphes(X):
    P = []
    for L in X:
        if P and P[-1][-1]["par"] == L["par"]:
            P[-1].append(L)
        else:
            P.append([L])
    return P


def en_place(L):
    """Pour chaque place : (signe à la place, signes de comparaison pris dans la même ligne)."""
    M = L["mots"]
    if len(M) >= 3:
        if L["net0"] and not L["debut"] and M[0]:
            yield "ouvre", M[0][0], [w[0] for w in dedans(L)]
        if L["net1"] and L["retour"] and M[-1]:
            yield "ferme", M[-1][-1], [w[-1] for w in dedans(L)]


def apprendre(T):
    """Tables tirées des lignes des autres scribes."""
    ordre, ab, a_, b_ = Counter(), Counter(), Counter(), Counter()
    c = {p: (Counter(), Counter()) for p in PLACES}
    n = {p: [0, 0] for p in PLACES}

    def noter(p, k, signes):
        c[p][k].update(signes); n[p][k] += 1
    for L in T:
        M = L["mots"]
        for w in M:
            for i, x in enumerate(w or ()):
                for y in w[i + 1:]:
                    if x != y:
                        ordre[x, y] += 1
        for u, v, s in zip(M, M[1:], L["sur"]):
            if s and u and v:
                ab[u[-1], v[0]] += 1; a_[u[-1]] += 1; b_[v[0]] += 1
        for p, x, autres in en_place(L):
            noter(p, 0, [x])
            for y in autres:
                noter(p, 1, [y])
        if L["net0"] and M[0]:
            noter("paragraphe", 0 if L["debut"] else 1, [M[0][0]])
        for w in M[1:]:
            if w:
                noter("premiere", 0 if L["debut"] else 1, set(w))
    note, favoris = {}, {}
    for p in PLACES:
        (P, Q), (np, nq) = c[p], n[p]
        note[p], favoris[p] = {}, set()
        if not np or not nq:
            continue
        for x in set(P) | set(Q):
            m = (P[x] + Q[x]) / (np + nq)
            note[p][x] = math.log2((P[x] + LISSE * m) / (np + LISSE)) - math.log2((Q[x] + LISSE * m) / (nq + LISSE))
            if P[x] >= NB_MINI and P[x] / np >= MINI and P[x] / np >= RATIO * (Q[x] + .5) / nq:
                favoris[p].add(x)
    return dict(ordre=ordre, lien=(ab, a_, b_, sum(a_.values())), note=note, favoris=favoris)


def gagne(a, b):
    return 1.0 if a > b + 1e-12 else 0.0 if a < b - 1e-12 else 0.5


def couples(X):
    """Raccords dans la ligne, puis raccords au retour à la ligne : (jeu, ligne, rang, fin d'un mot, début du suivant)."""
    for L in X:
        for i, s in enumerate(L["sur"]):
            a, b = L["mots"][i], L["mots"][i + 1]
            if s and a and b:
                yield "voisins", L, i, a[-1], b[0]
    for A, B in zip(X, X[1:]):
        if A["retour"] and B["suite"] and A["net1"] and B["net0"] and A["mots"][-1] and B["mots"][0]:
            yield "retour", A, len(A["mots"]) - 1, A["mots"][-1][-1], B["mots"][0][0]


def apparies(X):
    """Raccords pris deux par deux sur la même page, sans mot commun."""
    attente, r = {}, []
    for jeu, L, i, a, b in couples(X):
        q = attente.get((jeu, L["page"]))
        if q is None:
            attente[jeu, L["page"]] = (id(L), i, a, b)
        elif not (q[0] == id(L) and q[1] + 1 == i):
            del attente[jeu, L["page"]]
            r.append((jeu, L["unite"], q[2], q[3], a, b))
    return r


def preparer(X):
    """Tout ce qui ne dépend pas de ce qu'on a appris."""
    paires = defaultdict(Counter)
    for L in X:
        for w in L["mots"]:
            for i, a in enumerate(w or ()):
                for b in w[i + 1:]:
                    if a != b:
                        paires[L["unite"]][a, b] += 1
    return dict(paires=paires, raccords=apparies(X), lignes=X, par=paragraphes(X))


def mesurer(X, t):
    """Pour chaque jeu, par unité : devinette [réussites, essais] et signes favoris [à la place, total, ailleurs, total]."""
    d = {j: defaultdict(lambda: [0.0, 0.0]) for j in JEUX}
    f = {p: defaultdict(lambda: [0.0] * 4) for p in PLACES}
    for u, c in X["paires"].items():
        for (a, b), k in c.items():
            d["ordre"][u][0] += k * gagne(t["ordre"][a, b], t["ordre"][b, a]); d["ordre"][u][1] += k
    c, A, B, n = t["lien"]
    s = lambda a, b: math.log2((c[a, b] + 1) / (A[a] * B[b] / n + 1)) if n else 0.0
    for jeu, u, a, b, a2, b2 in X["raccords"]:
        x = d[jeu][u]; x[0] += gagne(s(a, b) + s(a2, b2), s(a, b2) + s(a2, b)); x[1] += 1
    note, fav = t["note"], t["favoris"]

    def favori(p, u, k, oui):
        x = f[p][u]; x[k] += oui; x[k + 1] += 1
    for L in X["lignes"]:
        u, M = L["unite"], L["mots"]
        for p, x, autres in en_place(L):
            favori(p, u, 0, x in fav[p])
            for y in autres:
                favori(p, u, 2, y in fav[p])
            if autres:
                v = d[p][u]; z = note[p].get(x, 0.0)
                v[0] += sum(gagne(z, note[p].get(y, 0.0)) for y in autres) / len(autres); v[1] += 1
        if L["net0"] and M[0]:
            favori("paragraphe", u, 0 if L["debut"] else 2, M[0][0] in fav["paragraphe"])
        for w in M[1:]:
            if w:
                favori("premiere", u, 0 if L["debut"] else 2, bool(fav["premiere"] & set(w)))
    for P in X["par"]:
        u = P[0]["unite"]
        if not P[0]["debut"] or len(P) < 2:
            continue
        S = [note["paragraphe"].get(L["mots"][0][0], 0.0) for L in P if L["net0"] and L["mots"][0]]
        if P[0]["net0"] and P[0]["mots"][0] and len(S) > 1:
            x = d["paragraphe"][u]; x[0] += sum(gagne(S[0], b) for b in S[1:]) / (len(S) - 1); x[1] += 1
        S = []
        for L in P:
            M = [w for w in L["mots"][1:] if w]
            S.append(sum(note["premiere"].get(c, 0.0) for w in M for c in sorted(set(w))) / len(M) if M else None)
        R = [b for b in S[1:] if b is not None]
        if S[0] is not None and R:
            x = d["premiere"][u]; x[0] += sum(gagne(S[0], b) for b in R) / len(R); x[1] += 1
    # lignes qui se suivent et s'ouvrent par le même signe : observé, puis attendu si les lignes de chaque suite étaient rangées au hasard
    suite = []

    def clore():
        if len(suite) > 1:
            z = [a for _, a in suite]; x = d["meme"][suite[0][0]]
            x[0] += sum(a == b for a, b in zip(z, z[1:]))
            x[1] += sum(k * (k - 1) for k in Counter(z).values()) / len(z)
        suite.clear()
    for L in X["lignes"]:
        if not L["suite"]:
            clore()
        if L["debut"] or not L["net0"] or not L["mots"][0]:
            clore()
        else:
            suite.append((L["unite"], L["mots"][0][0]))
    clore()
    return d, f


# --------------------------------------------------------- effets et intervalles

def effets(v):
    """Vecteur de sommes -> effets. Zéro = pas de règle. « reste » : part du lien entre voisins qui passe d'une ligne à la suivante, en %.
    « fois premiere » : part des mots à signe favori en première ligne, divisée par leur part dans les autres lignes."""
    e = {}
    for j in JEUX:
        r, n = v[j]
        if n:
            e[j] = 100 * (1 - r / n) if j == "meme" else 100 * r / n - 50
    for p in PLACES:
        a, n, b, m = v["favori " + p]
        if n and m:
            e["favori " + p] = 100 * (a / n - b / m)
            if p == "premiere" and b:
                e["fois premiere"] = (a / n) / (b / m)
    if e.get("voisins", 0) > 0 and "retour" in e:
        e["reste"] = 100 * e["retour"] / e["voisins"]
    return e


def somme(V):
    s = {}
    for v in V:
        for k, x in v.items():
            s[k] = [a + b for a, b in zip(s[k], x)] if k in s else list(x)
    return s


def par_unite(mesures):
    """Moyenne des tirages d'apprentissage, unité par unité."""
    r = {}
    for d, f in mesures:
        for prefixe, table in (("", d), ("favori ", f)):
            for j, U in table.items():
                for u, x in U.items():
                    if u not in r:
                        r[u] = {**{q: [0.0] * 2 for q in JEUX}, **{"favori " + p: [0.0] * 4 for p in PLACES}}
                    y = r[u][prefixe + j]
                    for i, z in enumerate(x):
                        y[i] += z / len(mesures)
    return r


def reunir(S):
    """Plusieurs scribes ensemble : leurs comptes s'ajoutent, vue par vue."""
    r = {}
    for U in S:
        for u, v in U.items():
            r[u] = somme([r[u], v]) if u in r else v
    return r


def bilan(U, graine):
    """Effets et intervalles à 95 %, en tirant au sort des unités entières (vues du livre, feuilles pliées du manuscrit)."""
    V = [U[u] for u in sorted(U)]
    tot = somme(V); e = effets(tot)
    r, S = random.Random(graine), defaultdict(list)
    cles = [(k, i) for k in tot for i in range(len(tot[k]))]
    plats = [[v[k][i] for k, i in cles] for v in V]
    for _ in range(TIRAGES):
        t = [sum(c) for c in zip(*(plats[int(r.random() * len(plats))] for _ in plats))]
        w = defaultdict(list)
        for (k, _), x in zip(cles, t):
            w[k].append(x)
        for k, x in effets(w).items():
            S[k].append(x)
    b = {}
    for k, x in e.items():
        s = sorted(S[k])
        ic = [round(s[int(.025 * len(s))], 2), round(s[min(len(s) - 1, int(.975 * len(s)))], 2)] if len(V) >= 4 and len(s) >= .95 * TIRAGES else None
        b[k] = dict(effet=round(x, 2), ic95=ic)
    for p in PLACES:
        a, n, c, m = tot["favori " + p]
        if n and m:
            b["favori " + p].update(place=round(100 * a / n, 1), ailleurs=round(100 * c / m, 1))
    return b


# ------------------------------------------------------------------- textes

def voynich(nom):
    sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
    import regles
    r, par = [], 0
    for L in regles.lire(nom):
        par += L["debut"] or not L["suite"]
        r.append(dict(unite=L["feuille"], page=L["page"], main=L["main"], par=par, debut=L["debut"], fin=L["fin"], net0=L["debut_net"],
                      net1=L["fin_nette"], mots=[None if regles.DOUTEUX & set(w) else w for w in L["mots"]], sur=[s == "." for s in L["seps"]],
                      suite=L["suite"], retour=L["retour"]))
    return r


def autres(X, main):
    U = {L["unite"] for L in X if L["main"] == main}
    return [L for L in X if L["main"] != main and L["unite"] not in U]


def tirer(T, graine):
    P = paragraphes(T); random.Random(graine).shuffle(P)
    r = []
    for p in P:
        if len(r) >= APPRIS:
            break
        r += p
    return r


def essayer(X, main, graine=GRAINE, tout=False):
    """Comptes par unité pour un scribe, moyenne de dix tirages d'apprentissage de même taille. tout : une seule fois, sur toutes les lignes."""
    E, T = [L for L in X if L["main"] == main], autres(X, main)
    if not E or not T:
        return None, None
    P = preparer(E)
    A = [apprendre(t) for t in ([T] if tout or len(T) <= APPRIS else [tirer(T, graine + k) for k in range(TIRAGES_APPRIS)])]
    favoris = {p: dict(Counter(x for a in A for x in sorted(a["favoris"][p])).most_common()) for p in PLACES}
    return par_unite([mesurer(P, a) for a in A]), dict(lignes=len(E), apprises=len(T), tirages=len(A), favoris=favoris)


def chez_soi(X):
    """Un seul auteur ou un seul scribe : on apprend sur une unité sur deux, on essaie sur l'autre, puis l'inverse."""
    rang, U, F = {u: str(i % 2) for i, u in enumerate(sorted({L["unite"] for L in X}))}, {}, []
    X = [dict(L, main=rang[L["unite"]]) for L in X]
    for c in "01":
        u, f = essayer(X, c)
        U.update(u); F.append(f["favoris"])
    return dict(mesures=bilan(U, GRAINE), unites=len(U), lignes=len(X), favoris=F)


def habitudes(X, mains):
    """Chaque scribe jugé sur ses propres habitudes. Une même vue ne sert jamais à apprendre et à essayer."""
    S = {m: [L for L in X if L["main"] == m] for m in mains}
    S = {m: x for m, x in S.items() if len({L["unite"] for L in x}) > 1}      # une vue pour apprendre, une autre pour essayer
    with Pool() as p:
        return dict(zip(S, p.map(chez_soi, S.values(), chunksize=1)))


def memes_signes(X, mains, place, signes):
    """Les mêmes signes comptés chez tous, puis chez les scribes réunis : leur part à cette place, moins leur part ailleurs."""
    t = dict(ordre=Counter(), lien=(Counter(),) * 3 + (0,), note={p: {} for p in PLACES}, favoris={p: set(signes) if p == place else set() for p in PLACES})
    U = {m: par_unite([mesurer(preparer([L for L in X if L["main"] == m]), t)]) for m in mains}
    U = {m: u for m, u in {**U, BUREAU: reunir(U.values())}.items() if u}
    with Pool() as p:
        B = dict(zip(U, p.starmap(bilan, [(u, GRAINE) for u in U.values()], chunksize=1)))
    return {m: b["favori " + place] for m, b in B.items() if "favori " + place in b}


_X = {}


def charger(X):
    _X.update(X)


def tache(a):
    version, main = a
    U, b = essayer(_X[version], main)
    if U is None:
        return a, None, None
    V, _ = essayer(_X[version], main, tout=True)
    b.update(mesures=bilan(U, GRAINE), unites=len(U), sans_tirage=effets(somme(V.values())))      # sans_tirage : pour le second programme
    return a, b, U


def lancer(X, mains, bureau=False):
    """X : {version: lignes}. Rend {version: {scribe: bilan}} ; bureau : ajoute les scribes réunis."""
    B, U = defaultdict(dict), defaultdict(dict)
    with Pool(initializer=charger, initargs=(X,)) as p:
        for (v, m), b, u in p.map(tache, [(v, m) for v in X for m in mains], chunksize=1):
            if b:
                B[v][m], U[v][m] = b, u
        if bureau:
            R = {v: reunir(U[v].values()) for v in B}
            for v, b in zip(R, p.starmap(bilan, [(R[v], GRAINE) for v in R], chunksize=1)):
                B[v][BUREAU] = dict(mesures=b, unites=len(R[v]), lignes=sum(x["lignes"] for x in B[v].values()))
    return dict(B)


def nuremberg(source, livres, versions="SVL"):
    with Pool() as p:
        T = N.lire(source, livres, lambda f, x: p.imap(f, x, chunksize=20))
    return {v: N.lignes(T, v) for v in versions}


# ------------------------------------------------------------------ décision

def reperes(V):
    """Effet le plus faible des scribes 1, 2 et 3 du Voynich, moyenne des deux transcriptions. La limite d'une règle est la moitié."""
    return {r: round(min(sum(V[t][m]["mesures"][k]["effet"] for t in ("ZL", "IT")) / 2 for m in "123"), 3) for r, k in REGLES.items() if r != "3"}


def juger(r, b, repere):
    """b : {mesure: effet et intervalle}. La réponse d'un scribe, ou du bureau, pour la règle r."""
    x = b.get(REGLES[r])
    if not x or not x["ic95"]:
        return "non mesurable"
    if r == "8":                                   # la réponse dépendrait de la mesure : on publie trois nombres, sans verdict
        return "sans verdict"
    if r == "3" and juger("2", b, repere) != "retrouvée":
        return "sans objet"
    limite, (bas, haut) = repere["2" if r == "3" else r] / 2, x["ic95"]
    if r == "3":                                   # retrouvée : ce qui reste du lien d'une ligne à la suivante est sous la limite de la règle 2
        limite, bas, haut = -limite, -haut, -bas
    return "retrouvée" if bas > limite else "non retrouvée" if haut < limite else "indécise"


def verdicts(B, repere):
    """Réponse de chaque scribe, puis réponse finale : celle du bureau, ou « selon le scribe » dès que deux réponses nettes se contredisent."""
    R = {}
    for r in REGLES:
        v = R[r] = {m: juger(r, b["mesures"], repere) for m, b in B.items()}
        if BUREAU in B:
            v["réponse"] = "selon le scribe" if {"retrouvée", "non retrouvée"} <= set(v.values()) else v[BUREAU]
    return R


def limite_seconde(mesure):
    """Limite d'une seconde mesure, qui lit tous les signes. Même recette : la moitié de l'effet du scribe le moins marqué du Voynich."""
    with open(os.path.join(ICI, "ETALONNAGE.json"), encoding="utf-8") as f:
        V = json.load(f)["voynich"]["effets"]
    return min(sum(V[t][m]["mesures"][mesure]["effet"] for t in V) / len(V) for m in "123") / 2


def conclure(r, B, H, repere, premier):
    """Peut-on écrire que, chez ces scribes, remplir des lignes de prose n'a pas suffi à produire la règle r (3, 4, 5 ou 6) ? Rend ce qui manque.
    B : les trois versions ; H : chaque scribe jugé sur ses propres habitudes, version S ; premier : le scribe donné en premier."""
    V, manque, seconde = {v: verdicts(B[v], repere) for v in B}, [], limite_seconde("ouvre")
    seuls = [b["mesures"] for b in H.values()]
    if {V["S"][r].get(m) for m in ("réponse", premier)} != {"non retrouvée"}:
        manque.append("1 : le premier scribe, les six réunis, ou un scribe qui la suit")
    if r in "45" and any(juger(r, x, repere) == "retrouvée" for x in seuls):
        manque.append("2 : un scribe a cette habitude à lui seul")
    if r == "4" and (B["S"][BUREAU]["mesures"]["ouvre"]["ic95"][1] >= seconde or any("ouvre" in x and (x["ouvre"]["ic95"] or [0])[0] > seconde for x in seuls)):
        manque.append("3 : la mesure qui lit tous les signes")
    if any(V[v][r].get(m) == "retrouvée" for v in B if v != "S" for m in (premier, BUREAU)):
        manque.append("4 : une autre façon de noter le texte")
    if any(V["S"][k][BUREAU] != "retrouvée" for k in "127"):
        manque.append("5 : les règles 1, 2 et 7")
    return manque


def conclusions(X, B, H, repere, mains, premier):
    """Pour chaque règle de 3 à 6, les conditions qui manquent. Pour les règles 4 et 5, si la réponse change d'un scribe à l'autre, les
    signes appris par ceux qui répondent « retrouvée » sont comptés chez tous. L'abréviation (*) au bout de la ligne est toujours comptée."""
    V, r = verdicts(B["S"], repere), dict(manque={k: conclure(k, B, H, repere, premier) for k in "3456"}, memes_signes={})
    r["abreviation_au_bout"] = memes_signes(X, mains, "ferme", {"*"})
    for k, place in (("4", "ouvre"), ("5", "ferme")):
        if V[k]["réponse"] == "selon le scribe":
            signes = {x for m in mains if V[k].get(m) == "retrouvée" for x, n in B["S"][m]["favoris"][place].items() if 2 * n >= B["S"][m]["tirages"]}
            r["memes_signes"][k] = dict(signes=sorted(signes), scribes=memes_signes(X, mains, place, signes))
    return r


def forces(B, repere):
    """Effet de chaque scribe en % de celui du scribe le moins marqué du Voynich. La limite est à 50."""
    return {r: {m: round(100 * b["mesures"][REGLES[r]]["effet"] / x) for m, b in B.items() if REGLES[r] in b["mesures"]} for r, x in repere.items()}


LIGNES_ANNONCEES = {"9": 16841, "1": 12028, "7": 7199, "8": 1827, "2": 1285, "6": 777}      # le tableau de METHODS.md


def verifier_archive(nom):
    with open(nom, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != ARCHIVE:
            sys.exit("Ce n'est pas l'archive annoncée dans METHODS.md.")


def entree(source, livres):
    """À l'ouverture, avant toute mesure : des comptes seulement. S'arrête si l'un de ces livres ne se lit pas comme le livre 2."""
    C, blocs, balises, mains, images, rates = {b: Counter() for b in livres}, Counter(), Counter(), Counter(), Counter(), []
    for xml, livre, numero in N.fichiers(source, livres):
        T, i, n = N.lettre(xml, livre, numero), xml.find('<div type="regularised">'), C[livre]
        d, lettre = xml if i < 0 else xml[:i], bool(T and T[0]["adresse"])
        n["fichiers"] += 1; n["avec destinataire"] += lettre
        n["lignes du fichier"] += d.count("<TextLine"); n["lignes lues"] += len(T)
        if lettre:
            n["lignes des lettres"] += len(T); n["lignes de corps"] += len(N.corps(T))
        blocs.update({b for _, b in N.blocs(xml[len(d):])})
        try:
            ET.fromstring(xml.encode("utf-8"))
        except ET.ParseError:
            rates.append("%s/%s" % (livre, numero))      # recompte.py ne pourrait pas le lire
        mains.update(L["main"] for L in T)
        balises.update(m[1] for u in re.findall(r"<Unicode>(.*?)</Unicode>", d, re.S) for m in N.BALISE.findall(u))
        images.update(x for x in {L["page"] for L in T} if not x.endswith(("_left", "_right")))
    r = dict(sum(C.values(), Counter()), par_livre={b: dict(n) for b, n in C.items()}, mains=dict(mains.most_common()), blocs=dict(blocs.most_common()),
             balises_inconnues=sorted(set(balises) - CONNUES), images_a_part=sorted(images), xml_mal_formes=rates)
    for k, x in r.items():
        print("%-20s %s" % (k, x if k != "images_a_part" or len(x) <= 10 else "%d, par exemple %s" % (len(x), x[:10])))
    manque = [m for m, k in LIGNES_ANNONCEES.items() if tuple(livres) == tuple(LIVRES) and mains[m] < .99 * k]
    if manque or rates or any(n["lignes lues"] < .95 * n["lignes du fichier"] or n["avec destinataire"] < .8 * n["fichiers"]
                    or n["lignes de corps"] <= .55 * n["lignes des lettres"] for n in C.values()):
        sys.exit("Ces livres ne se lisent pas comme le livre 2 : corriger la lecture avant de mesurer quoi que ce soit, et le dire.")
    return r


def ranger(nom, **cles):
    """Écrit ou remplace ces rubriques dans un fichier JSON du dossier, sans toucher aux autres."""
    chemin, d = os.path.join(ICI, nom), {}
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            d = json.load(f)
    d.update(cles)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True); f.write("\n")


def limites():
    with open(os.path.join(ICI, "ETALONNAGE.json"), encoding="utf-8") as f:
        return json.load(f)["repere"]


def afficher(B, repere):
    """Les mesures, puis les réponses. Entre parenthèses : l'effet en % de celui du scribe le moins marqué du Voynich."""
    for v, S in B.items():
        print("\n%-20s" % v + "".join("%24s" % ("%s, %d lignes" % (m, b["lignes"])) for m, b in S.items()))
        for k in JEUX[:3] + ("reste", "meme") + tuple(x + p for p in PLACES for x in ("favori ", "")) + ("fois premiere",):
            c = [b["mesures"].get(k) for b in S.values()]
            print("%-20s" % k + "".join("%24s" % ("-" if not x else "%.1f %s" % (x["effet"], x["ic95"])) for x in c))
        for p in PLACES:
            print("%-20s" % ("signes appris " + p[:5]) + "".join("%24s" % (" ".join(b["favoris"][p])[:23] or "aucun") for b in S.values() if "favoris" in b))
        V, F = verdicts(S, repere), forces(S, repere)
        for r, x in V.items():
            print("règle %s  %-16s" % (r, x.get("réponse", "")) + " ; ".join(
                "%s %s%s" % (m, x[m], " (%d)" % F[r][m] if m in F.get(r, ()) else "") for m in S))


def afficher_conclusions(H, C, repere):
    print("\nChaque scribe jugé sur ses propres habitudes (version S)")
    for m, b in H.items():
        x = b["mesures"]
        print("%-8s" % m, " ; ".join("%s %s %s" % (k, x[k]["effet"], x[k]["ic95"]) for k in ("favori ouvre", "ouvre", "favori ferme", "ferme") if k in x),
              "; appris", " | ".join(" ".join(sorted(f[p])) or "aucun" for p in ("ouvre", "ferme") for f in b["favoris"]))
    print("\nPeut-on écrire que, chez ces scribes, remplir des lignes de prose n'a pas suffi à produire la règle ?")
    for r, x in C["manque"].items():
        print("règle %s  %s" % (r, "non, il manque " + " ; ".join(x) if x else "oui"))
    comptes = [("L'abréviation au bout de la ligne", C["abreviation_au_bout"])]
    comptes += [("Règle %s, les signes %s chez tous" % (r, " ".join(y["signes"])), y["scribes"]) for r, y in C["memes_signes"].items()]
    for titre, S in comptes:
        print("\n%s : " % titre + " ; ".join("%s %s contre %s ailleurs, %s %s" % (m, b["place"], b["ailleurs"], b["effet"], b["ic95"]) for m, b in S.items()))


if __name__ == "__main__":
    option = sys.argv[1] if len(sys.argv) > 1 else ""
    if option == "--reperes":
        B = lancer({n: voynich(n) for n in ("ZL", "IT")}, "123")
        R = reperes(B)
        ranger("ETALONNAGE.json", repere=R, voynich=dict(effets=B, verdicts={v: verdicts(B[v], R) for v in B}))
    elif option == "--entree" and len(sys.argv) == 3:
        verifier_archive(sys.argv[2]); entree(sys.argv[2], LIVRES); sys.exit()
    elif option in ("--essai", "--livres-fermes") and len(sys.argv) == 3:
        R, source, ferme = limites(), sys.argv[2], option == "--livres-fermes"
        livres = LIVRES if ferme else ("2",)
        if ferme:
            verifier_archive(source)
        lu = entree(source, livres)
        X, mains = nuremberg(source, livres), FERMES if ferme else OUVERTS
        B, H = lancer(X, mains, bureau=True), habitudes(X["S"], mains)
        C = conclusions(X["S"], B, H, R, mains, PREMIER if ferme else BUREAU)
        tout = dict(entree=lu, effets=B, verdicts={v: verdicts(B[v], R) for v in B}, forces={v: forces(B[v], R) for v in B}, chez_soi=H, conclusions=C)
        ranger("RESULTAT.json", repere=R, **tout) if ferme else ranger("ETALONNAGE.json", livre_2=tout)
    else:
        sys.exit(__doc__)
    afficher(B, R)
    if option != "--reperes":
        afficher_conclusions(H, C, R)
