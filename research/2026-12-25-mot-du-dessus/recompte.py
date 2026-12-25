#!/usr/bin/env python3
"""Second programme de l'étude 175, écrit d'après METHODS.md, sans rien reprendre de dessus.py, d'ordre.py ni de regles.py.

Il relit à sa façon les deux transcriptions et deux poèmes, refait les comptes et compare avec ESSAIS.json, puis avec RESULTAT.json s'il existe.
Tant que RESULTAT.json n'existe pas, il ne compare aucun mot du manuscrit : il ne refait que le nombre de passages, et la mesure sur les poèmes.
    python3 -B recompte.py
"""
import functools, gzip, json, math, os, random, re, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.environ.get("DEPOT") or os.path.join(ICI, "..", "..")
TEXTES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
DOUBLES = ("cth", "ckh", "cph", "cfh", "ch", "sh")
DANTE = "artifacts/compressed/aafa15bbc0644dac7680ce3d0e4494b99775fbc83394cb7ad88145a0f8d6b31e.gz"
MACER = "research/2026-11-18-opcheor-paralleles/latin/vers.tsv"


# lecture ------------------------------------------------------------------------------------------------------------------------------

def mots_de(texte):
    """Mots d'une ligne du manuscrit, chacun en suite de signes. « ? » : signe illisible."""
    texte = re.sub("<[^>]*>", "", texte.replace("<->", ".").replace("<~>", "."))
    while "[" in texte:                                                    # [a:b:c] -> a
        avant, reste = texte.split("[", 1)
        choix, apres = reste.split("]", 1)
        texte = avant + choix.split(":")[0] + apres
    r = []
    for m in re.sub("@[0-9]+;", "?", texte).replace(",", ".").split("."):
        m, s = "".join(c for c in m if c.islower() or c in "?*").replace("*", "?"), []
        while m:
            d = next((d for d in DOUBLES if m.startswith(d)), m[0])
            s.append(d); m = m[len(d):]
        if s:
            r.append(tuple(s))
    return r


def paragraphes(nom):
    """[(scribe, feuille, [(page, ligne en marge ?, mots)])], première ligne du paragraphe comprise, dans l'ordre du fichier."""
    r, page, main, feuille, avant = [], None, None, None, None
    for ligne in open(os.path.join(DEPOT, "voynich_20261028", "data", TEXTES[nom]), encoding="utf-8"):
        if not ligne.startswith("<f"):
            continue
        cle, reste = ligne[1:].split(">", 1)
        if "." not in cle:                                                 # en-tête de page
            v = dict(x[1:].split("=") for x in re.findall(r"\$[A-Z]=[^\s>]+", reste))
            page, main, feuille, avant = cle, v.get("H"), v.get("Q", "?") + v.get("B", cle), None
            continue
        numero, code = cle.split(".", 1)[1].split(",")
        change = re.search("<@H=(.)>", reste)
        main = change.group(1) if change else main
        mots = mots_de(reste)
        if not mots or code[1:] != "P0":
            avant = None
            continue
        x = (page, code[0] != "=", mots)
        if avant == (int(numero) - 1, main) and code[0] in "+*" and "<%>" not in reste:
            r[-1][2].append(x)
        else:
            r.append((main, feuille, [x]))
        avant = None if "<$>" in reste else (int(numero), main)
    return r


def lettres(mot):
    return tuple(c for c in unicodedata.normalize("NFD", mot).lower() if c.isalpha())


def poemes():
    """Un vers est une ligne ; un chant de Dante, une plante de Macer, est à la fois un paragraphe, une page et une feuille."""
    chants, plantes = [], {}
    for x in gzip.open(os.path.join(DEPOT, DANTE), "rt", encoding="utf-8"):
        x = x.strip()
        if re.fullmatch("Canto [IVXLC]+", x):
            chants.append([])
        elif chants and x and x not in ("INFERNO", "PURGATORIO", "PARADISO", "Inferno", "Purgatorio", "Paradiso"):
            chants[-1].append(x)
    for x in open(os.path.join(DEPOT, MACER), encoding="utf-8").read().splitlines()[1:]:
        c = x.split("\t")
        plantes.setdefault(int(c[0]), []).append(c[6])
    faire = lambda P: [(None, "%03d" % i, [("%03d" % i, True, [w for w in map(lettres, v.split()) if w]) for v in V]) for i, V in enumerate(P)]
    return {"Divine Comédie, vers": faire(chants[:100]), "Macer, poème latin sur les plantes": faire(plantes.values())}


# mesure -------------------------------------------------------------------------------------------------------------------------------

@functools.lru_cache(None)
def retouches(a, b):
    if not a or not b:
        return len(a) + len(b)
    if a[-1] == b[-1]:
        return retouches(a[:-1], b[:-1])
    return 1 + min(retouches(a[:-1], b), retouches(a, b[:-1]), retouches(a[:-1], b[:-1]))


def proche(a, b):
    return 1 - retouches(a, b) / max(len(a), len(b)) if a and b else 0


def sans_debut(m):
    return m[2:] if "".join(m[:2]) == "qo" else m[1:]


@functools.lru_cache(None)
def garde(haut, bas):
    """Ressemblance entre le mot du haut et celui du bas, une fois le début remplacé, ajouté ou ôté."""
    return max(proche(sans_debut(haut), sans_debut(bas)), proche(haut, sans_debut(bas)), proche(sans_debut(haut), bas))


def comptes(bas):
    """Passage déjà compté par l'étude 167 : le mot du bas commence par d, y ou s, puis ch ou sh."""
    return bas[0] in "dys" and len(bas) > 1 and bas[1] in ("ch", "sh")


def lignes(P):
    """[(paragraphe, rang, feuille, page, premier mot sûr ou None, premier signe sûr ou None, tous les mots)], sans la première ligne du paragraphe."""
    r = []
    for k, (_, f, L) in enumerate(P):
        for page, marge, mots in L[1:] if len(L) > 2 else []:
            m = mots[0] if mots else ()
            r.append((k, len(r), f, page, m if marge and m and "?" not in m else None, m[0] if marge and m and m[0] != "?" else None, mots))
    return r


def sens(P):
    n = {}
    L = lignes(P)
    for a, b in zip(L, L[1:]):
        if a[0] == b[0] and a[5] and b[5]:
            n[a[5], b[5]] = n.get((a[5], b[5]), 0) + 1
    return lambda u, v: math.log((n.get((u, v), 0) + 2) / (n.get((v, u), 0) + 2))


def mesurer(P, choix, toute=False):
    """{feuille : [écart, écart possible, passages, restes identiques, restes identiques attendus]}"""
    L, r, par = lignes(P), {}, {}
    suivies = {a[1] for a, b in zip(L, L[1:]) if a[0] == b[0]}                # lignes qui en ont une autre au-dessous, dans leur paragraphe
    for x in L:
        if x[4]:
            par.setdefault(("page", x[3]), []).append(x); par.setdefault(("feuille", x[2]), []).append(x)
    for haut, bas in zip(L, L[1:]):
        if haut[0] != bas[0] or not haut[4] or not bas[4] or not choix(haut[4], bas[4]):
            continue
        for lot in (par["page", bas[3]], par["feuille", bas[2]]):
            if toute:
                t = [max(garde(w, bas[4]) for w in x[6]) for x in lot if abs(x[1] - bas[1]) > 1 and x[1] in suivies]
            else:
                t = [garde(haut[4], x[4]) for x in lot if x[4][0] == bas[4][0] and abs(x[1] - haut[1]) > 1]
                t += [garde(x[4], bas[4]) for x in lot if x[4][0] == haut[4][0] and abs(x[1] - bas[1]) > 1]
            if len(t) >= 2:
                break
        if t:
            y, c = max(garde(w, bas[4]) for w in haut[6]) if toute else garde(haut[4], bas[4]), sum(t) / len(t)
            z = r.setdefault(bas[2], [0, 0, 0, 0, 0])
            for i, v in enumerate((y - c, 1 - c, 1, y == 1, sum(x == 1 for x in t) / len(t))):
                z[i] += v
    return r


def moyenne(*F):
    return {f: [sum(x[f][i] if f in x else 0 for x in F) / len(F) for i in range(5)] for x in F for f in x}


def tirer(F, limite=.08):
    """Part, bornes, et part des tirages sous la limite, au-dessus de la limite."""
    v = [F[f] for f in sorted(F)]
    if len(v) <= 14:
        lots = [[x for i, x in enumerate(v) if k >> i & 1] for k in range(1, 2 ** len(v))]
    else:
        alea = random.Random(175)
        lots = [[x for x in v if alea.random() < .5] for _ in range(20000)]
    p = sorted(sum(x[0] for x in lot) / sum(x[1] for x in lot) for lot in lots if lot)
    return (sum(x[0] for x in v) / sum(x[1] for x in v), p[int(.05 * len(p))], p[int(.95 * len(p))], sum(x <= limite for x in p) / len(p),
            sum(x >= limite for x in p) / len(p), len(v) <= 14)


# comparaison --------------------------------------------------------------------------------------------------------------------------

def lire_json(nom):
    chemin = os.path.join(ICI, nom)
    return json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else None


def principal():
    E, R, faux, vus = lire_json("ESSAIS.json"), lire_json("RESULTAT.json"), 0, 0

    def comparer(quoi, a, b, marge=.000051):
        nonlocal faux, vus
        vus += 1
        if a != b and not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= marge):
            faux += 1; print("DIFFÉRENT", quoi, a, b)

    def lecture(quoi, F, z):
        """Le tirage au sort des deux programmes n'est pas le même : on accepte un petit écart, sauf quand toutes les façons sont essayées."""
        p, de, a, oui, non, exact = tirer(F)
        comparer((quoi, "part"), p, z["part"]); comparer((quoi, "de"), de, z["de"], .000051 if exact else .006)
        comparer((quoi, "à"), a, z["à"], .000051 if exact else .006); comparer((quoi, "feuilles"), len(F), z["feuilles"])
        for i, nom in ((2, "passages"), (3, "restes identiques"), (4, "restes identiques attendus")):
            comparer((quoi, nom), sum(x[i] for x in F.values()), z[nom], .051)
        if "réponse" in z:
            comparer((quoi, "hasard du oui"), oui, z["hasard_du_oui"], .01); comparer((quoi, "hasard du non"), non, z["hasard_du_non"], .01)
            comparer((quoi, "réponse"), "oui" if oui <= .05 else "non" if non <= .05 else "indécis", z["réponse"])

    for nom, P in poemes().items():
        lecture(nom, mesurer(P, lambda a, b: a[0] != b[0]), E["vrais textes et programme de copie"][nom])
    T, S = {}, {}
    for t in TEXTES:
        P = paragraphes(t)
        trois = [p for p in P if p[0] == "3"]
        prises = {p[1] for p in trois if len(p[2]) > 2}
        un, deux = ([p for p in P if p[0] == h and p[1] not in prises] for h in "12")
        T[t] = {"1": un, "2": deux, "3": trois}
        S[t] = {"1": sens(deux), "2": sens(un), "3": sens(un + deux)}
        for h in "123":
            L = lignes(T[t][h])
            w = [(S[t][h](a[4][0], b[4][0]), b[4]) for a, b in zip(L, L[1:]) if a[0] == b[0] and a[4] and b[4]]
            comparer((t, h, "passages"), [sum(x > 1e-9 for x, _ in w), sum(x < -1e-9 for x, _ in w)], E["passages, sens habituel et autre sens"][t][h])
            comparer((t, h, "passages de l'épreuve"), sum(x > 1e-9 and not comptes(b) for x, b in w), E["passages de l'épreuve"][t][h])
    if R:
        def tout(choix, toute=False):
            F = {(t, h): mesurer(T[t][h], choix(S[t][h]), toute) for t in T for h in "123"}
            G = {"scribe " + h: moyenne(F["ZL", h], F["IT", h]) for h in "123"}
            G["trois scribes"] = {f: z for x in list(G.values()) for f, z in x.items()}
            return dict(G, **{t: {f: z for h in "123" for f, z in F[t, h].items()} for t in T})
        F = tout(lambda s: lambda a, b: s(a[0], b[0]) > 1e-9 and not comptes(b))
        lecture("épreuve", F["trois scribes"], R["épreuve"])
        comparer("feuilles", sorted(F["trois scribes"]), sorted(R["par feuille"]))
        for f, z in F["trois scribes"].items():
            for a, b in zip(z, R["par feuille"][f]):
                comparer(("feuille", f), a, b, .00051)
        for nom, z in R["la même, chacun à part"].items():
            lecture(nom, F[nom], z)
        for titre, k in (("avec les passages déjà comptés", (lambda s: lambda a, b: s(a[0], b[0]) > 1e-9,)),
                         ("passages dans l'autre sens", (lambda s: lambda a, b: s(a[0], b[0]) < -1e-9,)),
                         ("tous les passages où le début change", (lambda s: lambda a, b: a[0] != b[0],)),
                         ("n'importe quel mot de la ligne du dessus", (lambda s: lambda a, b: a[0] != b[0], True))):
            G = tout(*k)
            for nom, z in R[titre].items():
                lecture((titre, nom), G[nom], z)
        for nom, z in R["quelques passages"].items():
            lecture(nom, tout(lambda s: lambda a, b: [a[0], b[0]] == nom.split(" → "))["trois scribes"], z)
        print("Réponse du second programme :", tirer(F["trois scribes"]))
    print("%d valeurs comparées, %d différentes" % (vus, faux))
    return faux


if __name__ == "__main__":
    sys.exit(bool(principal()))
