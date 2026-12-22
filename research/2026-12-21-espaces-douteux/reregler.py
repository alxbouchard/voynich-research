#!/usr/bin/env python3
"""Exploratoire, ajouté à la relecture. Re-règle la version 6 du procédé sur les pages A, dans chacune des deux lectures de ZL.
Même recherche que `fabriquer4.py chercher` : on part des réglages de la version 6, on les fait varier avec F2.varier, et on garde un essai
s'il réduit la somme des carrés des écarts réduits sur les 13 mesures de la batterie. Les cibles sont recalculées sur la lecture choisie.
La recherche sur la lecture coupée sert de témoin : elle montre ce que change une recherche de plus, sans changer de lecture.
Pour finir, la même somme est calculée quand la règle d'accord entre mots voisins s'applique à 80 % ou toujours, au lieu de 28 % : ces 13 mesures
la voient-elles ?
Deux cibles comparent une moitié des pages A à l'autre ; elles sont prises ici entre pages paires et impaires.
Un essai où la batterie divise par zéro (aucune suite répétée dans les mélanges) est rejeté et compté.
Une mesure de la batterie tire au sort en parcourant un ensemble Python, dont l'ordre change d'un lancement et d'une version de Python à l'autre.
On la remplace ici par la même mesure, qui parcourt les mêmes couples par ordre alphabétique : la sortie devient reproductible.
usage : python3 -B reregler.py REREGLAGE.json    (un processus par cœur)"""
import collections, json, multiprocessing, os, random, sys
os.environ["SECTION"] = "A"
import controles as C           # noqa: E402
D, F4, B = C.D, C.F4, C.D.B
N_ESSAIS = 60; GRAINES = (1, 2, 3, 4)


def sens(paires, r):
    """Même calcul que batterie.sens. Seul l'ordre des couples change : il est alphabétique."""
    c = collections.Counter((a, b) for a, b in paires if a != b); g = [k for k in sorted({tuple(sorted(k)) for k in c}) if c[k] + c[(k[1], k[0])] >= 5]
    ns = [c[k] + c[(k[1], k[0])] for k in g]; tot = sum(ns)
    if not tot: return 0.0
    ind = sum(abs(c[k] - c[(k[1], k[0])]) for k in g) / tot
    t = [sum(abs(2 * sum(r.random() < 0.5 for _ in range(n)) - n) for n in ns) / tot for _ in range(300)]
    return ind - sum(t) / len(t)


B.sens = sens


def cibles(lecture):
    pages = C.lecture_zl("A", lecture); B.N_MEL = 30; m = B.mesurer(pages)
    mots = [[w for p in pages[i::2] for l in p for w in l if w] for i in (0, 1)]; formes = [set(x) for x in mots]
    m["mots_existants"] = round(sum(sum(w in formes[1 - i] for w in mots[i]) / len(mots[i]) for i in (0, 1)) / 2, 4)
    m["formes_existantes"] = round(sum(len(formes[0] & formes[1]) / len(f) for f in formes) / 2, 4)
    return {k: m[k] for k in F4.CIBLE}


def reglages(v):
    return json.load(open(os.path.join(D.FAB, f"REGLAGES{v}_A.json")))


def cout(R, cible, graine=1):
    m = F4.mesurer("A", R, graine); return sum(((m[k] - cible[k]) / F4.SD[k]) ** 2 for k in cible)


def chercher(a):
    lecture, graine = a; cible = cibles(lecture); B.N_MEL = 8; rejets = 0
    with C.procede_lit(lecture):
        r = random.Random(graine); meilleur = reglages(6); depart = c = cout(meilleur, cible)
        for _ in range(1, N_ESSAIS):
            R = F4.F2.varier(meilleur, r)
            try: x = cout(R, cible)
            except ZeroDivisionError: rejets += 1; continue
            if x < c: meilleur, c = R, x
    return dict(lecture=lecture, graine=graine, essais=N_ESSAIS, essais_rejetes=rejets, cout_depart=round(depart, 1), cout=round(c, 1), reglages=meilleur)


def cout_moyen(a):
    """Moyenne sur quatre graines de fabrication, avec les réglages publiés de la version v, sauf la règle d'accord."""
    lecture, v, accord = a; cible = cibles(lecture); B.N_MEL = 8
    with C.procede_lit(lecture): x = [cout(dict(reglages(v), accord=accord) if accord else reglages(v), cible, g) for g in GRAINES]
    return round(sum(x) / len(x), 1)


def main():
    A = [(l, v, a) for l in ("coupee", "recollee") for v in (6, 7) for a in (None, 0.8, 1.0)]
    with multiprocessing.Pool() as pool: res = pool.map(chercher, [(l, g) for l in ("coupee", "recollee") for g in GRAINES], chunksize=1); couts = pool.map(cout_moyen, A, chunksize=1)
    couts = {f"v{v}_{l}_accord_{'publie' if a is None else round(100 * a)}": x for (l, v, a), x in zip(A, couts)}
    json.dump(dict(cibles_pages_A={l: cibles(l) for l in ("coupee", "recollee")}, recherches=res, cout_moyen_selon_la_regle_d_accord=couts),
              open(sys.argv[1] if len(sys.argv) > 1 else "REREGLAGE.json", "w"), ensure_ascii=False, indent=1)
    for x in res: print(x["lecture"], x["graine"], "coût", x["cout_depart"], "->", x["cout"], "rejets", x["essais_rejetes"], "coupure", round(x["reglages"]["coupure"], 3), "accord", round(x["reglages"]["accord"], 3))
    print(couts)


if __name__ == "__main__":
    main()
