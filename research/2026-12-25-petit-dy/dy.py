#!/usr/bin/env python3
"""Étude 170. Au bout de la ligne, « dy » est parfois écrit seul. Le mot d'avant est-il entier, ou coupé (« che dy » pour « chedy ») ?

Bibliothèque standard, aucun réseau. Lit les transcriptions ZL et IT avec le programme de l'étude 163.
    python3 -B dy.py --essais    cas dont on connaît la réponse ; aucun mot placé avant un « dy » isolé n'y sert ; écrit ESSAIS.json
    python3 -B dy.py             l'épreuve, une fois le protocole publié ; écrit RESULTAT.json
"""
import json, os, random, sys
from collections import Counter, defaultdict
from functools import lru_cache
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles as R                                                         # lecture des lignes, des scribes et des feuilles

DY = ("d", "y")
SCRIBES, PLACES = ("1", "2", "3"), ("bout", "dedans")
LECTURES = ("dernier signe", "n, y ou m")                                  # la décision demande la même réponse dans les deux
INDICES = LECTURES + ("vu ailleurs",)                                      # le troisième indice ne décide rien
GROUPES = {"1": "1", "2": "2", "3": "3", "1 et 2": "12", "1, 2 et 3": "123"}
TIRAGES, GRAINE, MIN_CAS, MIN_FEUILLES = 10000, 20261225, 10, 4
BLANC = {".": "sûr", ",": "douteux", "|": "dessin"}
DEJA_LUS = ("f15r.5", "f18v.7", "f56r.17", "f100v.16")                     # cas du scribe 1 déjà cités dans d'autres études du dépôt
ENTIER, COUPE, INDECIS, PEU = "surtout entier", "surtout coupé", "indécis", "trop peu de cas"


# ---------------------------------------------------------------- les mots

def lisible(w):
    return not set(w) & R.DOUTEUX


def garde(L, i):
    """Ce mot est-il placé juste avant un « dy » isolé ? Ceux-là sont gardés : ils ne servent jamais de comparaison."""
    return i + 1 < len(L["mots"]) and L["mots"][i + 1] == DY


def places(L):
    """(rang, mot, place) ; un dernier mot ne compte que si le paragraphe continue à la ligne suivante."""
    n = len(L["mots"])
    for i, w in enumerate(L["mots"]):
        if i < n - 1:
            yield i, w, "dedans"
        elif L["retour"]:
            yield i, w, "bout"


def exemples(X, main):
    """Les mots de comparaison. « coupé » : débuts des mots en -dy écrits d'un seul tenant. « entier » : mots placés avant un autre mot en d."""
    r = {"coupé": [], "entier": [], "dernier": []}
    for L in X:
        if L["main"] != main:
            continue
        for i, w, p in places(L):
            if not lisible(w) or garde(L, i):
                continue
            if len(w) > 2 and w[-2:] == DY:
                r["coupé"].append((L["feuille"], p, w[:-2]))
            if p == "bout" and w != DY:
                r["dernier"].append((L["feuille"], p, w))
            if i and w[0] == "d" and w != DY and L["seps"][i - 1] != "|" and lisible(L["mots"][i - 1]):
                r["entier"].append((L["feuille"], p, L["mots"][i - 1]))
    return r


def places_des_dy(X, main):
    """Où sont les « dy » isolés, sans regarder le mot d'avant."""
    c = Counter()
    for L in X:
        if L["main"] == main:
            for i, w, p in places(L):
                if i and w == DY:
                    c[p, BLANC[L["seps"][i - 1]]] += 1
    return c


def mots_gardes(X, main):
    """LES MOTS GARDÉS : ceux qui sont placés juste avant un « dy » isolé. À n'appeler qu'une fois le protocole publié."""
    r = []
    for L in X:
        if L["main"] == main:
            for i, w, p in places(L):
                if i and w == DY and L["seps"][i - 1] != "|" and lisible(L["mots"][i - 1]):
                    r.append((L["feuille"], p, L["mots"][i - 1], BLANC[L["seps"][i - 1]], "%s.%d" % (L["page"], L["num"])))
    return r


class Ailleurs:
    """Combien de fois une forme se lit chez ce scribe, hors d'une feuille, sans compter les mots gardés."""
    def __init__(self, X, main):
        self.tout, self.par = Counter(), defaultdict(Counter)
        for L in X:
            if L["main"] == main:
                for i, w in enumerate(L["mots"]):
                    if lisible(w) and not garde(L, i):
                        self.tout[w] += 1
                        self.par[L["feuille"]][w] += 1

    def __call__(self, w, feuille):
        return self.tout[w] - self.par[feuille][w]


def classe(indice, x, feuille, ailleurs):
    if indice == "dernier signe":
        return x[-1]
    if indice == "n, y ou m":
        return "n, y ou m" if x[-1] in ("n", "y", "m") else "autre signe"
    seul, colle = ailleurs(x, feuille), ailleurs(x + DY, feuille)
    return "seul" if seul > colle else "collé à dy" if colle > seul else "ni l'un ni l'autre"


# ---------------------------------------------------------------- la part de mots coupés

def part(groupes):
    """Part de mots coupés la plus vraisemblable. groupes : [cas, coupé, entier] par scribe, trois listes de comptes rangées par classe."""
    cas = []
    for c, a, b in groupes:
        vues = [k for k in range(len(c)) if a[k] or b[k] or c[k]]
        na, nb = sum(a) + len(vues) / 2, sum(b) + len(vues) / 2                # un demi-cas de plus par classe vue
        for k in vues:
            if c[k]:
                p, q = (a[k] + .5) / na, (b[k] + .5) / nb
                cas.append((c[k] * (p - q), q, p - q))
    if not cas:
        return None
    if sum(n / q for n, q, _ in cas) <= 0:                                     # la vraisemblance baisse dès 0
        return 0.0
    if sum(n / (q + d) for n, q, d in cas) >= 0:                               # elle monte encore à 1
        return 1.0
    bas, haut = 0.0, 1.0
    for _ in range(20):
        x = (bas + haut) / 2
        if sum(n / (q + x * d) for n, q, d in cas) > 0:
            bas = x
        else:
            haut = x
    return (bas + haut) / 2


def mesure(tables, graine, tirages=TIRAGES):
    """tables : par scribe, feuille → [cas, coupé, entier]. Marge : on retire au sort des feuilles entières."""
    M, n, avec = [], 0, 0
    for D in tables:
        noms = sorted({c for f in D for k in range(3) for c in D[f][k]})
        F = [[D[f][k][c] for k in range(3) for c in noms] for f in sorted(D)]
        M.append((len(noms), F))
        n += sum(sum(D[f][0].values()) for f in D)
        avec += sum(1 for f in D if sum(D[f][0].values()))

    def valeur(tirer):
        g = []
        for z, F in M:
            t = list(map(sum, zip(*tirer(F))))
            g.append((t[:z], t[z:2 * z], t[2 * z:]))
        return part(g)
    r = {"cas": n, "feuilles": avec}
    if n:
        r["part"] = valeur(lambda F: F)
    if n >= MIN_CAS and avec >= MIN_FEUILLES:
        alea = random.Random(graine)
        v = sorted(x for x in (valeur(lambda F: alea.choices(F, k=len(F))) for _ in range(tirages)) if x is not None)
        r["marge"] = [v[int(.025 * len(v))], v[min(len(v) - 1, int(.975 * len(v)))]]
    r["réponse"] = PEU if "marge" not in r else COUPE if r["marge"][0] > .5 else ENTIER if r["marge"][1] < .5 else INDECIS
    return r


def accord(reponses):
    """Une réponse n'est donnée que si tous les calculs la donnent."""
    r = set(reponses)
    return r.pop() if len(r) == 1 else PEU if PEU in r else INDECIS


def table(cas, ref, indice, ailleurs, place_coupe, place_entier):
    """feuille → [cas, coupé, entier], chacun compté par classe."""
    D = defaultdict(lambda: [Counter(), Counter(), Counter()])
    for k, mots in enumerate((cas, [e for e in ref["coupé"] if e[1] == place_coupe], [e for e in ref["entier"] if e[1] == place_entier])):
        for e in mots:
            D[e[0]][k][classe(indice, e[2], e[0], ailleurs)] += 1
    return dict(D)


# ---------------------------------------------------------------- les essais

# vérité : part de mots coupés ; leur place ; poids d'une coupure après l r s n y m ; mots entiers pris où ; poids des mots entiers en l
VERITES = {
    "aucun coupé": (0, "dedans", 1, "entier", 1), "un quart": (.25, "dedans", 1, "entier", 1), "la moitié": (.5, "dedans", 1, "entier", 1),
    "trois quarts": (.75, "dedans", 1, "entier", 1), "tous coupés": (1, "dedans", 1, "entier", 1),
    "aucun coupé, vrais derniers mots": (0, "dedans", 1, "dernier", 1), "aucun coupé, dix fois plus de mots en l": (0, "dedans", 1, "entier", 10),
    "tous coupés, mots du bout": (1, "bout", 1, "entier", 1), "tous coupés, dix fois plus après l r s n y m": (1, "bout", 10, "entier", 1),
    "la moitié, dix fois plus après l r s n y m": (.5, "bout", 10, "entier", 1)}


@lru_cache(None)
def preparer(t, m):
    X = R.lire(t)
    return exemples(X, m), Ailleurs(X, m)


def essai(tache):
    """Des mots tirés de la moitié des feuilles, comparés à l'autre moitié. Les cas de ZL sont une partie de ceux d'IT, comme en vrai."""
    nom, n, vrai, fois = tache
    alea, c = random.Random("%s %s %s" % (GRAINE, nom, vrai)), {k: Counter() for k in LECTURES + ("les deux",)}
    p, place, fin, autre, en_l = VERITES[vrai]
    for i in range(fois):
        T = defaultdict(list)
        for m, k in n.items():
            ref = preparer("IT", m)[0]
            F = sorted({e[0] for e in ref["coupé"] + ref["entier"]})
            moitie = set(alea.sample(F, len(F) // 2))
            src = {q: [e for e in ref[q] if e[0] in moitie and e[1] == ou] for q, ou in (("coupé", place), (autre, "bout"))}
            poids = {q: [f if e[2][-1] in signes else 1 for e in src[q]] for q, f, signes in (("coupé", fin, tuple("lrsnym")), (autre, en_l, ("l",)))}
            cas = [alea.choices(src[q], poids[q])[0] for q in ("coupé" if alea.random() < p else autre for _ in range(k["IT"]))]
            for t in R.FICHIERS:
                ref, ailleurs = preparer(t, m)
                reste = {q: [e for e in ref[q] if e[0] not in moitie] for q in ref}
                for lecture in LECTURES:
                    T[t, lecture].append(table(cas[:k[t]], reste, lecture, ailleurs, "dedans", "bout"))
        r = {q: mesure(T[q], i, 200)["réponse"] for q in T}
        for lecture in LECTURES:
            c[lecture][accord(r[t, lecture] for t in R.FICHIERS)] += 1
        c["les deux"][accord(r.values())] += 1
    return nom, vrai, {k: dict(v) for k, v in c.items()}


def essais(coeurs):
    sortie, n = {"places": {}, "references": {}, "reponses": {}}, defaultdict(dict)
    for t in R.FICHIERS:
        X = R.lire(t)
        for m in SCRIBES:
            P, ref, ailleurs = places_des_dy(X, m), exemples(X, m), Ailleurs(X, m)
            sortie["places"].setdefault(t, {})[m] = {"%s, blanc %s" % k: v for k, v in sorted(P.items())}
            n[m][t] = P["bout", "sûr"]
            for indice in INDICES:
                D = {}
                for q in ("coupé", "entier"):
                    for p in PLACES:
                        D["%s, %s" % (q, p)] = dict(Counter(classe(indice, e[2], e[0], ailleurs) for e in ref[q] if e[1] == p))
                sortie["references"].setdefault(t, {}).setdefault(m, {})[indice] = D
    taches = [(nom, {m: n[m] for m in GROUPES[nom]}, vrai, 100) for vrai in VERITES for nom in ("1 et 2", "1", "2")]
    with Pool(coeurs) as p:
        for nom, vrai, c in p.imap_unordered(essai, taches):
            sortie["reponses"].setdefault(nom, {})[vrai] = c
    return sortie


# ---------------------------------------------------------------- l'épreuve

def une(tache):
    cle, T, graine = tache
    return cle, mesure(T, graine)


def sans_feuille(T, f):
    return [{g: v for g, v in D.items() if g != f} for D in T]


def epreuve(coeurs):
    sortie, taches, tout = {"mots": {}, "mesures": {}}, [], {}
    for t in R.FICHIERS:
        X = R.lire(t)
        for m in SCRIBES:
            tout[t, m] = mots_gardes(X, m), exemples(X, m), Ailleurs(X, m)
            sortie["mots"].setdefault(t, {})[m] = [dict(lieu=g[4], place=g[1], blanc=g[3], mot="".join(g[2])) for g in tout[t, m][0]]
        for indice in INDICES:
            for place in PLACES:
                for blanc in ("sûr", "douteux"):
                    for coupe in PLACES:
                        T = {}
                        for m in SCRIBES:
                            c, ref, a = tout[t, m]
                            T[m] = table([g for g in c if g[1] == place and g[3] == blanc], ref, indice, a, coupe, place)
                        for nom, S in GROUPES.items():
                            ref = "mots en -dy pris " + ("dans la ligne" if coupe == "dedans" else "au bout")
                            taches.append((("mesures", t, indice, place, blanc, ref, nom), [T[m] for m in S]))
    # la décision, puis la même sans les mots déjà lus, puis sans chaque feuille
    for nom in ("1 et 2", "1", "2"):
        S, D = GROUPES[nom], {}
        for t in R.FICHIERS:
            for k in LECTURES:
                for quoi, oter in (("réponse", ()), ("sans les mots déjà lus", DEJA_LUS)):
                    D[quoi, t, k] = []
                    for m in S:
                        c, ref, a = tout[t, m]
                        D[quoi, t, k].append(table([g for g in c if g[1] == "bout" and g[3] == "sûr" and g[4] not in oter], ref, k, a, "dedans", "bout"))
        feuilles = sorted({f for q, T in D.items() if q[0] == "réponse" for E in T for f in E if E[f][0]})
        for (quoi, t, k), T in D.items():
            taches.append((("décision", nom, quoi, t, k), T))
            if quoi == "réponse":
                taches += [(("décision", nom, "sans la feuille %s" % (f,), t, k), sans_feuille(T, f)) for f in feuilles]
    r = {"mesures": {}, "décision": {}}
    with Pool(coeurs) as p:
        for cle, m in p.imap_unordered(une, [(cle, T, GRAINE + g) for g, (cle, T) in enumerate(taches)], chunksize=2):
            d = r
            for k in cle[:-1]:
                d = d.setdefault(k, {})
            d[cle[-1]] = m
    sortie["mesures"], sortie["décision"] = r["mesures"], {}
    for nom, D in r["décision"].items():
        dit = {quoi: accord(m["réponse"] for t in E.values() for m in t.values()) for quoi, E in D.items()}
        sortie["décision"][nom] = {"réponse": dit["réponse"], "sans les mots déjà lus": dit["sans les mots déjà lus"],
                                   "sans une feuille": dict(Counter(v for k, v in dit.items() if k.startswith("sans la feuille")))}
    if {sortie["décision"][m]["réponse"] for m in "12"} == {ENTIER, COUPE}:
        sortie["décision"]["1 et 2"]["réponse"] = "aucune : les deux scribes s'opposent"
    return sortie


def ranger(o):
    if isinstance(o, dict):
        return {str(k): ranger(o[k]) for k in sorted(o, key=str)}
    if isinstance(o, list):
        return [ranger(x) for x in o]
    return round(o, 4) if isinstance(o, float) else o


def main():
    a = sys.argv[1:]
    if a not in ([], ["--essais"]):
        sys.exit(__doc__)
    coeurs = min(4, os.cpu_count() or 1)
    nom, r = ("ESSAIS.json", essais(coeurs)) if a else ("RESULTAT.json", epreuve(coeurs))
    with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
        json.dump(ranger(r), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(nom, "écrit")


if __name__ == "__main__":
    main()
