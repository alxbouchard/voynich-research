"""Étude 172 : les dessins de plantes changent-ils avec le scribe ? Recompte le premier regard et le test caché.
Usage : python3 -B compte.py (bibliothèque standard, aucun réseau, quelques secondes)."""
import csv
import itertools
import os

ICI = os.path.dirname(os.path.abspath(__file__))


def lire(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def compter(lignes, colonne, sans_hesiter=False, deux_sens=False):
    """Écart entre les moyennes par feuille, scribes 2 et 5 moins scribe 1. Hasard : tous les échanges de feuilles dans chaque cahier."""
    pages, scribe = {}, {}
    for l in lignes:
        scribe[l["feuille"]] = l["scribe"]
        x = l[colonne]
        if x and not (sans_hesiter and "?" in x):
            pages.setdefault(l["feuille"], []).append(int(x[0]))
    moyenne = {f: sum(x) / len(x) for f, x in pages.items()}
    vrai = {f for f, s in scribe.items() if s != "1"}
    cahiers = [[f for f in scribe if f[0] == c] for c in sorted({f[0] for f in scribe})]
    choix = [list(itertools.combinations(c, sum(f in vrai for f in c))) for c in cahiers]

    def ecart(groupe):
        a, b = [m for f, m in moyenne.items() if f in groupe], [m for f, m in moyenne.items() if f not in groupe]
        e = sum(a) / len(a) - sum(b) / len(b)
        return abs(e) if deux_sens else e

    tirages = [ecart(set(sum(c, ()))) for c in itertools.product(*choix)]
    autres, un = [x for f in pages if f in vrai for x in pages[f]], [x for f in pages if f not in vrai for x in pages[f]]
    o = ecart(vrai)
    return "scribes 2 et 5 : %d/%d ; scribe 1 : %d/%d ; écart %.2f ; hasard %.3f (%d échanges)" % (
        sum(autres), len(autres), sum(un), len(un), o, sum(t >= o - 1e-9 for t in tirages) / len(tirages), len(tirages))


if __name__ == "__main__":
    print("Premier regard, pas à l'aveugle (hasard dans les deux sens)")
    P = lire("premier_regard.csv")
    for c in list(P[0])[4:]:
        print("  %-16s" % c, compter(P, c, deux_sens=True))
    print("Test caché, règle fixée avant (hasard dans le sens attendu, limite .025)")
    T = lire("test_cache.csv")
    for c in ("fleur_reponse", "racine_reponse"):
        print("  %-16s" % c, compter(T, c))
        print("  %-16s" % "  sans les ?", compter(T, c, sans_hesiter=True))
