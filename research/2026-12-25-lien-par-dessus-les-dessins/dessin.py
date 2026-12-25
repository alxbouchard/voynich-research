#!/usr/bin/env python3
"""Le lien entre deux mots voisins (règle 2) passe-t-il par-dessus un dessin qui coupe la ligne ?

Bibliothèque standard seule, aucun réseau. Les transcriptions ZL et IT sont lues avec le programme de l'étude 163
(research/2026-12-22-regles-des-scribes/regles.py). Si ce dossier n'est pas dans la copie de travail, donner
le chemin d'une copie qui le contient dans la variable DEPOT.

    python3 -B dessin.py etalonner    scribes simulés, sans lire quel début suit quelle fin    -> ETALONNAGE.json
    python3 -B dessin.py essai        la mesure complète, sur des débuts mêlés dans chaque page -> rien n'est écrit
    python3 -B dessin.py mesurer      la réponse                                               -> RESULTAT.json

« etalonner » et « essai » ne disent rien de la réponse : autour des dessins, les débuts de mots sont tirés au sort
ou mêlés dans la page avant tout calcul.
"""
import json, os, random, sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles as R  # noqa: E402

TEXTES, SCRIBES = ("ZL", "IT"), ("1", "2")
GRAINE = 20261225
LIMITE = 0.30            # part du lien : au-dessus, « il passe » ; au-dessous, « il s'arrête » ; marge d'erreur comprise
TIRAGES = 2000           # tirages de feuilles pliées pour la marge d'erreur de la mesure
ESSAIS, PETITS = 300, 400    # étalonnage : scribes simulés par cas, tirages de feuilles par scribe simulé
DYS, CHSH = {"d", "y", "s"}, {"ch", "sh"}
CAS = ("arrete", "quart", "demi", "plein", "ordinaire")


# ------------------------------------------------------------------ lecture

def au_dessin(G, sans_signe=False):
    """Couples (fin du mot d'avant le dessin, début du mot d'après). sans_signe : un d, y ou s placé devant ch ou sh est ôté."""
    for L in G:
        for i, s in enumerate(L["seps"]):
            if s != "|":
                continue
            a, w = L["mots"][i][-1], L["mots"][i + 1]
            b = w[1] if sans_signe and len(w) > 1 and w[0] in DYS and w[1] in CHSH else w[0]
            if a not in R.DOUTEUX and b not in R.DOUTEUX:
                yield (L["feuille"], L["page"], a, b)


def preparer(nom):
    """Par scribe : table des AUTRES scribes sur d'autres feuilles, couples dans la ligne, couples au dessin (deux lectures)."""
    lignes, d = R.lire(nom), {}
    for g in SCRIBES:
        G = [L for L in lignes if R.dans(L, g)]
        prises = {L["feuille"] for L in G}
        autres = [L for L in lignes if not R.dans(L, g) and L["main"] and L["feuille"] not in prises]
        d[g] = dict(table=R.table_jonction(autres),
                    ligne=[(L["feuille"], L["page"], a, b) for L, _, a, b in R.jonctions(G)],
                    dessin=list(au_dessin(G)), dessin_sans=list(au_dessin(G, True)))
    return d


# ------------------------------------------------------------------ la mesure

def lien(couples, t):
    """Par feuille : [somme, nombre]. Pour chaque couple, la note du vrai début moins la note moyenne
    des débuts des autres couples de la même page. Une page à un seul couple ne compte pas."""
    pages = defaultdict(list)
    for f, p, a, b in couples:
        pages[p].append((f, a, b))
    r = defaultdict(lambda: [0.0, 0])
    for v in pages.values():
        n = len(v)
        if n < 2:
            continue
        for i, (f, a, b) in enumerate(v):
            moy = sum(R.note(t, a, v[j][2]) for j in range(n) if j != i) / (n - 1)
            r[f][0] += R.note(t, a, b) - moy
            r[f][1] += 1
    return r


def part(sd, sl, cles):
    """Lien moyen au dessin, divisé par le lien moyen dans la ligne."""
    a = sum(sd[k][0] for k in cles if k in sd); na = sum(sd[k][1] for k in cles if k in sd)
    b = sum(sl[k][0] for k in cles if k in sl); nb = sum(sl[k][1] for k in cles if k in sl)
    return (a / na) / (b / nb) if na and nb and b > 0 else None


def marge(sd, sl, alea, tirages):
    cles, v = sorted(set(sd) | set(sl)), []
    for _ in range(tirages):
        x = part(sd, sl, [cles[int(alea.random() * len(cles))] for _ in cles])
        if x is not None:
            v.append(x)
    v.sort()
    return part(sd, sl, cles), v[int(0.025 * len(v))], v[min(len(v) - 1, int(0.975 * len(v)))]


def reponse(bas, haut):
    return "il passe" if bas > LIMITE else "il s'arrête" if haut < LIMITE else "indécis"


def reunir(liens):
    """liens : {scribe: par feuille}. Les feuilles de deux scribes restent distinctes."""
    return {g + k: v for g, s in liens.items() for k, v in s.items()}


# ------------------------------------------------------------------ scribes simulés

def simuler(d, cas, alea):
    """Garde les vraies fins et les vraies pages. Tire les débuts.
    arrete    : les vrais débuts d'après dessin, mêlés dans la page.
    plein     : un début tiré d'après la fin, comme dans la ligne, mais avec les fréquences des débuts d'après dessin.
    demi, quart : une fois sur deux ou sur quatre comme « plein », sinon au sort parmi les débuts d'après dessin.
    ordinaire : un début tiré d'après la fin, exactement comme dans la ligne."""
    dr = d["dessin"]
    if cas == "arrete":
        pages, neuf = defaultdict(list), list(dr)
        for i, c in enumerate(dr):
            pages[c[1]].append(i)
        for idx in pages.values():
            bs = [dr[i][3] for i in idx]
            alea.shuffle(bs)
            for i, b in zip(idx, bs):
                neuf[i] = dr[i][:3] + (b,)
        return neuf
    cond, gl, gd = defaultdict(Counter), Counter(), Counter(c[3] for c in dr)
    for _, _, a, b in d["ligne"]:
        cond[a][b] += 1; gl[b] += 1
    nl, nd, debuts = sum(gl.values()), sum(gd.values()), sorted(gd)
    poids_d = [gd[s] for s in debuts]

    def lie(a):
        c = cond[a]
        if cas == "ordinaire":
            return alea.choices(sorted(c), [c[s] for s in sorted(c)])[0] if c else alea.choices(debuts, poids_d)[0]
        tot = sum(c.values())
        w = [(c[s] + 0.5 * gl[s] / nl) / (tot + 0.5) * (gd[s] / nd) / ((gl[s] + 0.5) / nl) for s in debuts]
        return alea.choices(debuts, w)[0]
    p = {"plein": 1, "ordinaire": 1, "demi": 0.5, "quart": 0.25}[cas]
    return [(f, pg, a, lie(a) if alea.random() < p else alea.choices(debuts, poids_d)[0]) for f, pg, a, _ in dr]


def etalonner():
    r = {"limite": LIMITE, "essais": ESSAIS, "tirages": PETITS, "resultats": {}}
    for n, nom in enumerate(TEXTES):
        d = preparer(nom)
        sl = {g: lien(d[g]["ligne"], d[g]["table"]) for g in SCRIBES}
        r["resultats"][nom] = {"couples_au_dessin": {g: len(d[g]["dessin"]) for g in SCRIBES},
                               "comptes": {g: sum(v[1] for v in lien([c[:3] + ("?",) for c in d[g]["dessin"]], d[g]["table"]).values())
                                           for g in SCRIBES}}
        for c, cas in enumerate(CAS):
            for q, qui in enumerate(("12", "1", "2")):
                alea, v, est = random.Random(GRAINE + 1000 * n + 100 * c + q), Counter(), []
                for _ in range(ESSAIS):
                    sd = reunir({g: lien(simuler(d[g], cas, alea), d[g]["table"]) for g in qui})
                    e, bas, haut = marge(sd, reunir({g: sl[g] for g in qui}), alea, PETITS)
                    est.append(e); v[reponse(bas, haut)] += 1
                est.sort()
                r["resultats"][nom][f"{cas}/{qui}"] = {"part_mediane": round(est[len(est) // 2], 3),
                                                      "de": round(est[len(est) // 20], 3), "a": round(est[-(len(est) // 20)], 3), **v}
                print(nom, cas, qui, r["resultats"][nom][f"{cas}/{qui}"], flush=True)
    return r


# ------------------------------------------------------------------ la réponse

def mesurer(essai=False):
    r = {"limite": LIMITE, "tirages": TIRAGES, "essai_debuts_meles": essai}
    for n, nom in enumerate(TEXTES):
        d, alea = preparer(nom), random.Random(GRAINE + n)
        if essai:
            for g in SCRIBES:
                d[g]["dessin"] = simuler(d[g], "arrete", alea)
                d[g]["dessin_sans"] = d[g]["dessin"]
        sl = {g: lien(d[g]["ligne"], d[g]["table"]) for g in SCRIBES}
        r[nom] = {}
        for lecture in ("dessin", "dessin_sans"):
            sd = {g: lien(d[g][lecture], d[g]["table"]) for g in SCRIBES}
            for qui in ("12", "1", "2"):
                a, b = reunir({g: sd[g] for g in qui}), reunir({g: sl[g] for g in qui})
                e, bas, haut = marge(a, b, alea, TIRAGES)
                r[nom][f"{lecture}/{qui}"] = {"couples": sum(v[1] for v in a.values()), "feuilles": len(a), "part": round(e, 3),
                                              "marge": [round(bas, 3), round(haut, 3)], "reponse": reponse(bas, haut)}
    for cle in r["ZL"]:
        z, i = r["ZL"][cle]["reponse"], r["IT"][cle]["reponse"]
        r.setdefault("reponses", {})[cle] = z if z == i else "indécis"
    return r


if __name__ == "__main__":
    quoi = sys.argv[1] if len(sys.argv) > 1 else ""
    if quoi == "etalonner":
        json.dump(etalonner(), open(os.path.join(ICI, "ETALONNAGE.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    elif quoi == "essai":
        print(json.dumps(mesurer(essai=True), ensure_ascii=False, indent=1))
    elif quoi == "mesurer":
        res = mesurer()
        json.dump(res, open(os.path.join(ICI, "RESULTAT.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res["reponses"], ensure_ascii=False, indent=1))
    else:
        sys.exit(__doc__)
