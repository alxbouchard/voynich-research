#!/usr/bin/env python3
"""Où s'applique la règle 6 ? Deux lignes qui se suivent évitent de s'ouvrir par le même signe. Cet évitement se voit-il
aussi après un dessin, et au milieu de la ligne quand un mot tombe juste sous un autre ?

Bibliothèque standard seule, aucun réseau. Les deux transcriptions sont lues avec le programme de l'étude 163.

    python3 -B dessus.py etalonner     effectifs, début de la ligne, scribes simulés     -> ETALONNAGE.json
    python3 -B dessus.py mesurer       début de la ligne, puis les deux endroits nouveaux -> RESULTAT.json
    ajouter --verifier                 recalcule et compare avec le fichier déjà enregistré

« etalonner » ne compte jamais les vraies répétitions aux deux endroits nouveaux. Il y lit seulement quels signes sont
présents sur chaque page, et tout ce qu'il y compte vient de pages dont les signes ont été redistribués.
"""
import difflib, gzip, json, math, os, random, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles as R  # noqa: E402

CARTE = "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
TEXTES = ("ZL", "IT")
GRAINE, TIRAGES = 20261222, 20000
SEUIL = 0.65                                       # un « non » doit rester au-dessus
LARGEUR = 38                                       # pixels : à peu près la largeur médiane d'un signe du scribe 1
FREQUENTS = ("o", "y", "d", "q", "sh", "s", "ch")  # attendus au moins cinq fois au début de la ligne, dans ZL et dans IT
ENDROITS = ("après un dessin", "au milieu, sous un autre mot")
# où le scribe évitait le signe du dessus -> verdicts attendus après un dessin, puis au milieu
FAIBLE = "partout mais faiblement, ou partout sauf après un dessin"
REPONSES = {"partout": ("oui", "oui"), "à chaque départ": ("oui", "non"), "au début de la ligne surtout": ("non", "non"),
            FAIBLE: ("non", "oui")}


# ------------------------------------------------------------------ quel signe, à quel endroit
# Une page est une liste [feuille pliée, {place: signe}, [(place du dessus, place du dessous)]].

def lisible(mot):
    return mot[0] if mot and mot[0] not in R.DOUTEUX else None


def signe(L, ou):
    """Premier signe de la ligne (« debut ») ou premier signe après l'unique dessin (« apres »). Sinon None."""
    if L["debut"]:                                 # première ligne d'un paragraphe : exclue, comme pour la règle 6
        return None
    if ou == "debut":
        return lisible(L["mots"][0]) if L["debut_net"] else None
    coupes = [i for i, s in enumerate(L["seps"]) if s == "|"]
    return lisible(L["mots"][coupes[0] + 1]) if len(coupes) == 1 else None


def departs(lignes, f, garder=None):
    """Une place par ligne. Deux lignes font une paire si elles se suivent dans le paragraphe et ont toutes deux un signe."""
    P, avant = {}, None
    for L in lignes:
        a = f(L)
        if a:
            p = P.setdefault(L["page"], [L["feuille"], {}, []])
            p[1][L["num"]] = a
            if avant is not None and L["suite"] and (garder is None or garder(avant, L)):
                p[2].append((avant["num"], L["num"]))
        avant = L if a else None
    return P


def mots_entiers(L):
    """Mots de la carte : elle ne coupe pas aux espaces douteux. -> [rang du premier morceau, signes, séparateur avant]"""
    m = []
    for i, w in enumerate(L["mots"]):
        if i and L["seps"][i - 1] == ",":
            m[-1][1] += w
        else:
            m.append([i, w, L["seps"][i - 1] if i else None])
    return m


def placer(T):
    """Position, sur la photo, du bord gauche des mots : {texte: {(page, ligne): {rang: (morceau, avant, image, x)}}}.
    Carte de Ryan Allen (CC BY 4.0), établie sur ZL. Un mot de IT prend la place du mot de ZL qui lui correspond."""
    with gzip.open(os.path.join(RACINE, CARTE), "rt", encoding="utf-8") as f:
        carte = json.load(f)[1]
    autre, r = {(L["page"], L["num"]): L for L in T["IT"]}, {"ZL": {}, "IT": {}}
    net = lambda w: "".join(s for s in w if s not in R.DOUTEUX)
    for L in T["ZL"]:
        cle, a = (L["page"], L["num"]), mots_entiers(L)
        x = {}
        for k, (i, w, s) in enumerate(a):
            c = carte.get("%s.%d.w%d" % (*cle, k + 1))
            if c and re.sub("[^a-z]", "", c["eva"]) == net(w):
                x[k] = (i, s, c["image"], c["ink"][0])
        r["ZL"][cle] = x
        if cle in autre:
            b, y = mots_entiers(autre[cle]), {}
            for quoi, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [w for _, w, _ in a], [w for _, w, _ in b],
                                                                autojunk=False).get_opcodes():
                if quoi == "equal" or (quoi == "replace" and a1 - a0 == b1 - b0):
                    for k in range(a0, a1):
                        if k in x:
                            i, _, s = b[b0 + k - a0]
                            y[k] = (i, s) + x[k][2:]
            r["IT"][cle] = y
    return r


def alignees(places):
    """Garde les paires de lignes dont les mots d'après le dessin commencent à moins d'une largeur de signe l'un de l'autre."""
    def x(L):
        return next(((im, x) for i, s, im, x in places.get((L["page"], L["num"]), {}).values() if s == "|"), None)

    def garder(a, b):
        p, q = x(a), x(b)
        return bool(p and q and p[0] == q[0] and abs(p[1] - q[1]) <= LARGEUR)
    return garder


def milieux(lignes, places, decale=False):
    """Mots du milieu : ni premier de la ligne, ni juste après un dessin. Chaque mot fait une paire avec celui de la ligne du
    dessus qui commence le plus près, à moins d'une largeur de signe. `decale` : à deux à quatre largeurs, pour comparer."""
    P, avant = {}, []
    for L in lignes:
        ici = []
        if not L["debut"]:
            p = P.setdefault(L["page"], [L["feuille"], {}, []])
            for k, (i, s, im, x) in places.get((L["page"], L["num"]), {}).items():
                if s == "." and lisible(L["mots"][i]):
                    p[1][L["num"], k] = L["mots"][i][0]
                    ici.append((im, x, (L["num"], k)))
            for im, x, la in ici if L["suite"] else []:
                d = sorted((abs(x - u), v) for i, u, v in avant if i == im)
                if decale:
                    p[2] += [(v, la) for e, v in d if 2 * LARGEUR < e <= 4 * LARGEUR]
                elif d and d[0][0] <= LARGEUR:
                    p[2].append((d[0][1], la))
        avant = ici
    return P


# ------------------------------------------------------------------ vus, attendus, marge d'erreur, verdict

def vus(p):
    return Counter(p[1][a] for a, b in p[2] if p[1][a] == p[1][b])


def attendus(p):
    """Répétitions attendues, par signe, si l'on redistribuait au hasard les signes de la page sur les mêmes places."""
    n = len(p[1])
    return Counter({g: len(p[2]) * k * (k - 1) / (n * (n - 1)) for g, k in Counter(p[1].values()).items() if k > 1 and p[2]})


def attendus_regle6(p):
    """Le hasard de la règle 6 publiée : les signes ne quittent pas leur groupe de lignes qui se suivent."""
    total, suite, liens = 0.0, [], dict(p[2])
    for a in p[1]:
        suite.append(p[1][a])
        if a not in liens:
            total += sum(k * (k - 1) for k in Counter(suite).values()) / len(suite)
            suite = []
    return total


def tirages(n, combien):
    alea = random.Random(GRAINE)
    return [[int(alea.random() * n) for _ in range(n)] for _ in range(combien)]


def bornes(x):
    x = sorted(x)
    return [round(x[int(0.025 * len(x))], 3), round(x[min(len(x) - 1, int(0.975 * len(x)))], 3)]


def marge(v, e, t):
    """Les 95 % du milieu du score, quand on retire au sort des feuilles pliées entières."""
    return bornes(a / b for a, b in ((sum(v[i] for i in f), sum(e[i] for i in f)) for f in t) if b)


def marge_du_rapport(c, t):
    """c : par feuille, vus et attendus des mots alignés, puis des mots décalés. Marge du premier score divisé par le second."""
    sommes = ([sum(c[i][j] for i in f) for j in range(4)] for f in t)
    return bornes(a * w / (b * u) for a, b, u, w in sommes if b and u)


def bilan(comptes):
    """comptes : (feuille, paires, vus, attendus) par page -> score = vus / attendus, avec sa marge d'erreur."""
    d = defaultdict(lambda: [0, 0.0])
    for f, _, v, e in comptes:
        d[f][0] += v
        d[f][1] += e
    v, e = [x[0] for _, x in sorted(d.items())], [x[1] for _, x in sorted(d.items())]
    r = {"paires": sum(c[1] for c in comptes), "feuilles": len(d), "vus": sum(v), "attendus": round(sum(e), 1)}
    r["score"] = round(sum(v) / sum(e), 3) if sum(e) else None
    r["marge"] = marge(v, e, tirages(len(v), TIRAGES)) if len(v) >= R.MIN_FEUILLES else None
    return r


def mesure(P, attente=None):
    attente = attente or (lambda p: sum(attendus(p).values()))
    return bilan([(p[0], len(p[2]), sum(vus(p).values()), attente(p)) for p in P.values() if p[2]])


def rapport(P, D):
    """Score des mots alignés (P) divisé par celui des mots décalés (D), sur les mêmes feuilles tirées au sort."""
    d = defaultdict(lambda: [0, 0.0, 0, 0.0])
    for i, Q in ((0, P), (2, D)):
        for p in Q.values():
            d[p[0]][i] += sum(vus(p).values())
            d[p[0]][i + 1] += sum(attendus(p).values())
    c = [x for _, x in sorted(d.items())]
    a, b, u, w = map(sum, zip(*c))
    return {"rapport": round(a * w / (b * u), 3), "marge": marge_du_rapport(c, tirages(len(c), TIRAGES))}


def verdict(m):
    return "abstention" if m is None else "oui" if m[1] < 1 else "non" if m[0] > SEUIL else "indécis"


def commun(marges):
    v = {verdict(m) for m in marges}
    return v.pop() if len(v) == 1 else "indécis"


def restantes(verdicts):
    """Réponses que les deux verdicts n'éliminent pas. « Indécis » n'élimine rien."""
    return [n for n, prevu in REPONSES.items() if all(v in (a, "indécis") for v, a in zip(verdicts, prevu))]


# ------------------------------------------------------------------ étalonnage : scribes simulés

def famille(g):
    return g if g in FREQUENTS else "autres"


def par_famille(comptes):
    c = Counter()
    for x in comptes:
        for g, k in x.items():
            c[famille(g)] += k
    return c


def reecrire(alea, jetons, voisins, force, tours=10):
    """Mêmes signes, mêmes places, autre ordre. Chaque paire répétée du signe g multiplie la probabilité de la page par
    exp(force[g]) : une force négative évite, `None` redistribue au hasard. Un jeton est une lecture (ZL, IT) du même signe."""
    s, n = jetons[:], len(jetons)
    for i in range(n - 1, 0, -1):
        j = int(alea.random() * (i + 1))
        s[i], s[j] = s[j], s[i]
    if force is None:
        return s

    def poids(i):
        g = s[i][0]
        return force[g] * sum(s[j][0] == g for j in voisins[i])
    for _ in range(tours * n):
        i, j = int(alea.random() * n), int(alea.random() * n)
        if s[i][0] != s[j][0]:
            x = poids(i) + poids(j)
            s[i], s[j] = s[j], s[i]
            x = poids(i) + poids(j) - x
            if x < 0 and alea.random() >= math.exp(x):
                s[i], s[j] = s[j], s[i]
    return s


def reunir(Z, T, toutes=False):
    """Une seule écriture pour deux lecteurs : places de ZL et de IT réunies, chacun ne lisant ensuite que les siennes.
    `toutes` garde aussi les pages sans aucune paire, dont seul l'ordre de lecture se sert."""
    r = []
    for page in sorted(set(Z) | set(T)):
        z, t = Z.get(page, [None, {}, []]), T.get(page, [None, {}, []])
        if not (toutes or z[2] or t[2]):
            continue
        places = sorted(set(z[1]) | set(t[1]))
        rang = {c: i for i, c in enumerate(places)}
        voisins = [[] for _ in places]
        for a, b in sorted(set(z[2]) | set(t[2])):
            voisins[rang[a]].append(rang[b])
            voisins[rang[b]].append(rang[a])
        jetons = [(z[1].get(c) or t[1][c], t[1].get(c) or z[1][c]) for c in places]
        r.append((page, z[0] or t[0], places, jetons, voisins, z, t))
    return r


def lire_ecriture(u, s):
    """Ce que ZL et IT liraient de cette écriture simulée."""
    _, feuille, places, _, _, z, t = u
    return [[feuille, {c: j[k] for c, j in zip(places, s) if c in p[1]}, p[2]] for k, p in enumerate((z, t))]


def regler(P, tours=16, essais=40):
    """Forces qui redonnent en moyenne, au début de la ligne, les répétitions vues pour chaque famille de signes."""
    U = reunir(P, {})
    but, signes = par_famille(vus(p) for p in P.values()), {g for p in P.values() for g in p[1].values()}
    force, somme, alea = Counter(), Counter(), random.Random(GRAINE)
    for t in range(tours):
        c = Counter()
        for _ in range(essais):
            for u in U:
                s = reecrire(alea, u[3], u[4], {g: force[famille(g)] for g in signes})
                for f, k in par_famille([vus(lire_ecriture(u, s)[0])]).items():
                    c[f] += k / essais
        for f in FREQUENTS + ("autres",):
            force[f] += math.log((but[f] + 0.1) / (c[f] + 0.1)) * (1 if t < 6 else 0.5)
            if t >= 8:
                somme[f] += force[f] / (tours - 8)
    return {f: round(somme[f], 3) for f in FREQUENTS + ("autres",)}


def essayer(tache):
    """Verdicts communs à ZL et IT pour un scribe simulé, à un endroit. `decales` : au milieu, paires de mots décalés par page."""
    U, force, essais, decales = tache
    feuilles = sorted({u[1] for u in U})
    rang, t, alea = {f: i for i, f in enumerate(feuilles)}, tirages(len(feuilles), 500), random.Random(GRAINE)
    f = None if force is None else {g: force[famille(g)] for u in U for j in u[3] for g in j}
    decisions, scores, place = Counter(), [0.0, 0.0], 0
    for _ in range(essais):
        c = [[[0, 0.0, 0, 0.0] for _ in feuilles] for _ in TEXTES]
        for u in U:
            for k, p in enumerate(lire_ecriture(u, reecrire(alea, u[3], u[4], f))):
                x = c[k][rang[u[1]]]
                x[0] += sum(vus(p).values())
                x[1] += sum(attendus(p).values())
                if decales:
                    p[2] = decales[k][u[0]][2] if u[0] in decales[k] else []
                    x[2] += sum(vus(p).values())
                    x[3] += sum(attendus(p).values())
        decisions[commun([marge([y[0] for y in c[k]], [y[1] for y in c[k]], t) for k in (0, 1)])] += 1
        place += bool(decales) and all(marge_du_rapport(c[k], t)[1] < 1 for k in (0, 1))
        for k in (0, 1):
            scores[k] += sum(y[0] for y in c[k]) / sum(y[1] for y in c[k]) / essais
    r = {"essais": essais, "score moyen": dict(zip(TEXTES, (round(x, 2) for x in scores))),
         "verdicts sur 100": {d: round(100 * decisions[d] / essais, 1) for d in ("oui", "non", "indécis")}}
    return {**r, "la place juste au-dessus compte, sur 100": round(100 * place / essais, 1)} if decales else r


def reussites(S, vraies, scribes):
    """Sur 100 essais : réponse juste, plusieurs réponses possibles, réponse fausse. Les deux endroits sont pris pour indépendants."""
    c = Counter()
    for v, a in S[ENDROITS[0]][scribes[0]]["verdicts sur 100"].items():
        for w, b in S[ENDROITS[1]][scribes[1]]["verdicts sur 100"].items():
            r = restantes([v, w])
            c["plusieurs" if len(r) > 1 else "juste" if r[0] in vraies else "fausse"] += a * b / 100
    return {x: round(c[x], 1) for x in ("juste", "plusieurs", "fausse")}


def effectif(P):
    p = [x for x in P.values() if x[2]]
    return {"paires": sum(len(x[2]) for x in p), "pages": len(p), "feuilles": len({x[0] for x in p}),
            "attendus": round(sum(sum(attendus(x).values()) for x in p), 1)}


def scribe(lignes, h):
    return [L for L in lignes if R.dans(L, h)]


def deux_endroits(T, places, h):
    """{endroit: {texte: pages}}, sans rien compter."""
    return {ENDROITS[0]: {n: departs(scribe(T[n], h), lambda L: signe(L, "apres")) for n in TEXTES},
            ENDROITS[1]: {n: milieux(scribe(T[n], h), places[n]) for n in TEXTES}}


def redistribuer(T, places, force, graine):
    """Copie des deux textes où les signes des deux endroits nouveaux ont été redistribués dans chaque page."""
    C, alea = {n: {(L["page"], L["num"]): dict(L, mots=list(L["mots"])) for L in T[n]} for n in TEXTES}, random.Random(graine)
    for h in "123":
        for endroit, P in deux_endroits(T, places, h).items():
            for u in reunir(P["ZL"], P["IT"], True):
                f = None if force is None else {g: force[famille(g)] for j in u[3] for g in j}
                for k, p in enumerate(lire_ecriture(u, reecrire(alea, u[3], u[4], f))):
                    for c, g in p[1].items():
                        num, rang = (c, None) if endroit == ENDROITS[0] else c
                        L = C[TEXTES[k]][u[0], num]
                        i = L["seps"].index("|") + 1 if rang is None else places[TEXTES[k]][u[0], num][rang][0]
                        L["mots"][i] = (g,) + L["mots"][i][1:]
    return {n: list(C[n].values()) for n in TEXTES}


def etalonner():
    T = {n: R.lire(n) for n in TEXTES}
    places = placer(T)
    r = {"graine": GRAINE, "seuil": SEUIL, "effectifs": {}, "début de la ligne": {}}
    for h in "123":
        for endroit, P in deux_endroits(T, places, h).items():
            r["effectifs"]["scribe %s, %s" % (h, endroit)] = {n: effectif(P[n]) for n in TEXTES}
    B = {n: departs(scribe(T[n], "1"), lambda L: signe(L, "debut")) for n in TEXTES}
    r["début de la ligne"]["toutes les lignes"] = {n: mesure(B[n]) for n in TEXTES}
    r["début de la ligne"]["lignes coupées par un dessin"] = {n: mesure(debut_des_coupees(T[n])) for n in TEXTES}
    E = deux_endroits(T, places, "1")
    r["par signe"] = {}
    for n in TEXTES:
        v, e = (par_famille(f(p) for p in B[n].values()) for f in (vus, attendus))
        a = {q: par_famille(attendus(p) for p in E[q][n].values()) for q in ENDROITS}
        r["par signe"][n] = {f: {"début, vus": v[f], "début, attendus": round(e[f], 1),
                                 **{q + ", attendus": round(a[q][f], 1) for q in ENDROITS}} for f in FREQUENTS + ("autres",)}
    force = regler(B["ZL"])
    parfois = lambda n: {f: math.log((n - 1 + math.exp(x)) / n) for f, x in force.items()}
    r["force réglée au début de la ligne"] = force
    D = [milieux(scribe(T[n], "1"), places[n], True) for n in TEXTES]
    taches = [(quoi, q, (reunir(E[q]["ZL"], E[q]["IT"]), f, *((1000, None) if q == ENDROITS[0] else (200, D))))
              for q in ENDROITS for quoi, f in (("n'évite rien", None), ("évite une fois sur quatre", parfois(4)),
                                                ("évite une fois sur deux", parfois(2)), ("évite comme au début de la ligne", force))]
    with Pool(3) as piscine:
        s = piscine.map(essayer, [t for _, _, t in taches], chunksize=1)
    r["scribes simulés"] = S = {q: {quoi: x for (quoi, p, _), x in zip(taches, s) if p == q} for q in ENDROITS}
    comme, deux, rien = "évite comme au début de la ligne", "évite une fois sur deux", "n'évite rien"
    r["réponses sur 100 essais"] = {nom: reussites(S, vraies, x) for nom, vraies, x in (
        ("partout", ["partout"], (comme, comme)),
        ("à chaque départ", ["à chaque départ"], (comme, rien)),
        ("au début de la ligne seulement", ["au début de la ligne surtout"], (rien, rien)),
        ("partout, mais une fois sur deux", ["partout", FAIBLE], (deux, deux)),
        ("à chaque départ, mais une fois sur deux après un dessin", ["à chaque départ"], (deux, rien)))}
    r["essai à blanc, signes redistribués au hasard : ce n'est pas le résultat"] = comparer(redistribuer(T, places, None, GRAINE), places)
    return r


# ------------------------------------------------------------------ la mesure

def debut_des_coupees(lignes):
    return departs(scribe(lignes, "1"), lambda L: signe(L, "debut") if signe(L, "apres") else None)


def en_lisant(lignes):
    """Signe d'un départ et signe du départ suivant, dans l'ordre de la lecture : (feuille, [(signe, suivant)]) par page."""
    P = {"du début de la ligne au dessin": {}, "du dessin au début de la ligne suivante": {}}
    for L, S in zip(lignes, lignes[1:] + [None]):
        a, b = signe(L, "apres"), signe(L, "debut")
        suivant = signe(S, "debut") if S is not None and S["suite"] and S["page"] == L["page"] else None
        for nom, c in (("du début de la ligne au dessin", (b, a)), ("du dessin au début de la ligne suivante", (a, suivant))):
            if all(c):
                P[nom].setdefault(L["page"], (L["feuille"], []))[1].append(c)
    return P


def mesure_en_lisant(P):
    c = []
    for f, x in P.values():
        if len(x) < 2:                             # une seule ligne : vus et attendus sont égaux, elle n'apprend rien
            continue
        a, b = Counter(g for g, _ in x), Counter(g for _, g in x)
        c.append((f, len(x), sum(g == h for g, h in x), sum(k * b[g] for g, k in a.items()) / len(x)))
    return bilan(c)


def melanges(P, essais=999):
    """Part des redistributions au hasard qui donnent aussi peu de répétitions que le manuscrit."""
    U, alea = reunir(P, {}), random.Random(GRAINE)
    vrai, peu = sum(sum(vus(p).values()) for p in P.values()), 0
    for _ in range(essais):
        peu += sum(sum(vus(lire_ecriture(u, reecrire(alea, u[3], u[4], None))[0]).values()) for u in U) <= vrai
    return round((peu + 1) / (essais + 1), 3)


def comparer(T, places):
    """Les deux endroits nouveaux chez le scribe 1, le verdict, puis les mesures secondaires."""
    E, r = deux_endroits(T, places, "1"), {}
    for q in ENDROITS:
        r[q] = {n: mesure(E[q][n]) for n in TEXTES}
        r[q]["verdict"] = commun([r[q][n]["marge"] for n in TEXTES])
    r["réponses encore possibles"] = restantes([r[q]["verdict"] for q in ENDROITS])
    apres, s = lambda L: signe(L, "apres"), {}
    s["après un dessin, mots bien alignés"] = {n: mesure(departs(scribe(T[n], "1"), apres, alignees(places[n]))) for n in TEXTES}
    bien = s["après un dessin, mots bien alignés"]
    bien["verdict"] = commun([bien[n]["marge"] for n in TEXTES])
    s["après un dessin, hasard de la règle 6"] = {n: mesure(E[ENDROITS[0]][n], attendus_regle6) for n in TEXTES}
    for quoi in ("du début de la ligne au dessin", "du dessin au début de la ligne suivante"):
        s[quoi] = {n: mesure_en_lisant(en_lisant(scribe(T[n], "1"))[quoi]) for n in TEXTES}
    D = {n: milieux(scribe(T[n], "1"), places[n], True) for n in TEXTES}
    s["au milieu, mots décalés de deux à quatre signes"] = {n: mesure(D[n]) for n in TEXTES}
    s["au milieu, score des mots alignés divisé par celui des mots décalés"] = {n: rapport(E[ENDROITS[1]][n], D[n]) for n in TEXTES}
    for h, q in (("2", ENDROITS[0]), ("2", ENDROITS[1]), ("3", ENDROITS[1])):
        s["scribe %s, %s" % (h, q)] = {n: mesure(deux_endroits(T, places, h)[q][n]) for n in TEXTES}
    s["part des mélanges aussi pauvres en répétitions"] = {q: {n: melanges(E[q][n]) for n in TEXTES} for q in ENDROITS}
    s["par signe"] = {q: {} for q in ENDROITS}
    for q in ENDROITS:
        for n in TEXTES:
            v, e = (par_famille(f(p) for p in E[q][n].values()) for f in (vus, attendus))
            s["par signe"][q][n] = {f: {"vus": v[f], "attendus": round(e[f], 1)} for f in FREQUENTS + ("autres",)}
    r["mesures secondaires"] = s
    return r


def precision(x, repere):
    """Précision jointe à un verdict, si elle vaut dans ZL et dans IT. `repere` : score moyen du scribe simulé qui évite."""
    if all(x[n]["marge"][0] > 1 for n in TEXTES):
        return "le signe se répète plus que par hasard"
    if x["verdict"] == "oui" and all(x[n]["marge"][0] > repere[n] for n in TEXTES):
        return "il évite, mais moins qu'au début de la ligne"
    return "aucune"


def mesurer():
    T = {n: R.lire(n) for n in TEXTES}
    r = {"début de la ligne, mêmes lignes": {n: mesure(debut_des_coupees(T[n])) for n in TEXTES}}
    if commun([x["marge"] for x in r["début de la ligne, mêmes lignes"].values()]) != "oui":
        return {**r, "arrêt": "le contrôle échoue : les deux endroits nouveaux ne sont pas comptés"}
    r.update(comparer(T, placer(T)))
    with open(os.path.join(ICI, "ETALONNAGE.json"), encoding="utf-8") as f:
        simules = json.load(f)["scribes simulés"]
    for q in ENDROITS:
        r[q]["précision"] = precision(r[q], simules[q]["évite comme au début de la ligne"]["score moyen"])
    return r


if __name__ == "__main__":
    faire = {"etalonner": (etalonner, "ETALONNAGE.json"), "mesurer": (mesurer, "RESULTAT.json")}
    if len(sys.argv) < 2 or sys.argv[1] not in faire or sys.argv[2:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    calcul, fichier = faire[sys.argv[1]]
    chemin, r = os.path.join(ICI, fichier), json.loads(json.dumps(calcul()))
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print(fichier, "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(fichier, "écrit")
