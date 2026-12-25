#!/usr/bin/env python3
"""Étude 178. Calculs choisis après avoir vu la réponse : essayer de la casser, puis la comprendre. Ils ne prouvent rien.

    python3 -B apres_coup.py --recueils DOSSIER    écrit APRES_COUP.json
"""
import importlib.util, json, math, os, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("paragraphe", os.path.join(ICI, "paragraphe.py"))
A = importlib.util.module_from_spec(s); sys.modules["paragraphe"] = A; s.loader.exec_module(A)
R, SCRIBES, NOMS = A.R, A.SCRIBES, ("ZL", "IT")


def lire(nom):
    """Les pages, et pour chaque ligne son rang dans la page et la taille de son paragraphe."""
    L = R.lire(nom); P = {h: A.pages([x for x in L if x["main"] == h]) for h in SCRIBES}
    for pg in (pg for p in P.values() for pg in p):
        n = Counter(x["bloc"] for x in pg)
        for i, x in enumerate(pg):
            x["i"], x["taille"] = i, n[x["bloc"]]
    return P


def part(t):
    """Part de la ressemblance qui s'arrête au paragraphe."""
    return 1 - (t[2] / t[3] - 1) / (t[0] / t[1] - 1)


def dire(M):
    r, d = A.sans_une(A.rapport, M); p, q = A.sans_une(part, M)
    s, o = (sum(t[i] for t in M.values()) / sum(t[i + 1] for t in M.values()) for i in (0, 2))
    return {"pesées": sum(t[4] for t in M.values()), "même paragraphe": s, "autre paragraphe": o, "rapport": math.exp(r),
            "de": math.exp(r - d), "à": math.exp(r + d), "s'arrête, sur 100": [100 * p, 100 * (p - q), 100 * (p + q)]}


def peser(P, cadran="mots", frontiere=A.meme, loin=A.LOIN):
    avant, A.LOIN = A.LOIN, loin
    n, rares = A.CADRANS[cadran] if isinstance(cadran, str) else cadran
    M = A.ensemble({h: A.peser(p, n, rares, frontiere) for h, p in P.items()})
    A.LOIN = avant
    return M


def sauf(garder):
    """Ne peser que les lignes, ou les distances, que l'on garde."""
    return lambda x, y: A.meme(x, y) if garder(x, y) else None


def feuille_retiree(t):
    """Tout refaire sans une feuille : fréquences, lignes lointaines, pesées."""
    nom, f = t; P = lire(nom)
    P = {h: [pg for pg in p if (h, pg[0]["feuille"]) != f] for h, p in P.items()}
    M, H = ({h: A.peser(p, *A.CADRANS[c]) for h, p in P.items()} for c in ("mots", "habitudes"))
    j = A.juger(A.ensemble(M), A.ensemble(H))
    return nom, f, j["rapport"], j["le paragraphe compte"], j["plus de la moitié passe"]


def reglages(P):
    """La même balance, avec d'autres morceaux, d'autres distances ou une partie des lignes seulement."""
    m, dist = A.meme, lambda x, y: abs(x["i"] - y["i"])
    r = {"comme annoncé": dire(peser(P)), "paires de signes, toutes pareilles": dire(peser(P, "habitudes"))}
    for q, c in {"mots entiers": (99, True), "morceaux de deux signes, les rares davantage": (2, True), "morceaux de quatre signes": (4, True),
                 "morceaux de trois signes, tous pareils": (3, False)}.items():
        r[q] = dire(peser(P, c))
    for q, n in (("trois lignes au plus", 3), ("quarante lignes au plus", 40)):
        r[q] = dire(peser(P, loin=n))
    for q, f in {"sans les premières lignes de paragraphe": lambda x, y: "première" not in (x["place"], y["place"]),
                 "ligne d'un paragraphe de cinq lignes ou moins": lambda x, y: x["taille"] <= 5,
                 "ligne d'un paragraphe de six lignes ou plus": lambda x, y: x["taille"] > 5,
                 "la voisine du même paragraphe est au-dessus": lambda x, y: m(x, y) == (y["i"] < x["i"]),
                 "la voisine du même paragraphe est au-dessous": lambda x, y: m(x, y) == (y["i"] > x["i"])}.items():
        r[q] = dire(peser(P, frontiere=sauf(f)))
    for a, b in ((1, 1), (2, 2), (3, 4), (5, 8), (9, 16)):
        r["distance %d" % a + (" à %d" % b if b > a else "")] = dire(peser(P, frontiere=sauf(lambda x, y: a <= dist(x, y) <= b), loin=b))
    return r


def essai(t):
    x = A.essai(t)[1]["tous"]
    return t[:2], {"mots": x["rapport"], "habitudes": x["habitudes"], "part": 1 - (x["autre paragraphe"] - 1) / (x["même paragraphe"] - 1)}


def comparer(ou, V):
    """Combien de livres, sur 40, penchent aussi peu que le manuscrit ? Les livres sans ressemblance (mots battus, Naibbe) ne disent rien ici."""
    livres = [q for q in A.livres_connus(ou)[0] if "Naibbe" not in q]; faux = [t for t in A.FAUX if "battus" not in t[0]]; d = defaultdict(list)
    with Pool(initializer=A.preparer, initargs=(ou,)) as p:
        for q, x in p.imap(essai, [(q, True, k) for q in livres for k in range(A.LIVRES)] + [t + (k,) for t in faux for k in range(A.LIVRES)], chunksize=4):
            d[q].append(x)
    return {q + (", un chapitre par paragraphe" if q in livres else ", plus faible" if c < 1 else ""): dict(
        {"part qui s'arrête, sur 100, livre du milieu": 100 * sorted(x["part"] for x in l)[len(l) // 2]},
        **{n: {k: sum(x[k] <= V[n][k] for x in l) for k in ("mots", "habitudes", "part")} for n in NOMS}) for (q, c), l in d.items()}


def main():
    ou = sys.argv[sys.argv.index("--recueils") + 1] if "--recueils" in sys.argv else None
    r = {"autres réglages": {n: reglages(lire(n)) for n in NOMS}}
    V = {n: {"mots": x["comme annoncé"]["rapport"], "habitudes": x["paires de signes, toutes pareilles"]["rapport"],
             "part": x["comme annoncé"]["s'arrête, sur 100"][0] / 100} for n, x in r["autres réglages"].items()}
    F = [(n, f) for n in NOMS for f in sorted({(h, pg[0]["feuille"]) for h, P in lire(n).items() for pg in P})]
    with Pool() as p:
        v = p.map(feuille_retiree, F, chunksize=4)
    for n in NOMS:
        x = [t for t in v if t[0] == n]
        r.setdefault("une feuille retirée, tout refait", {})[n] = {
            "feuilles": len(x), "rapport, de": min(t[2] for t in x), "rapport, à": max(t[2] for t in x),
            "le paragraphe compte": sum(t[3] for t in x), "plus de la moitié passe": sum(t[4] for t in x)}
    r["livres, sur %d, qui penchent aussi peu que le manuscrit" % A.LIVRES] = comparer(ou, V)
    return A.arrondi(r)


if __name__ == "__main__":
    r = main()
    with open(os.path.join(ICI, "APRES_COUP.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print("APRES_COUP.json écrit")
