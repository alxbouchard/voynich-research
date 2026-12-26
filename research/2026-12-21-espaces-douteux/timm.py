#!/usr/bin/env python3
"""Exploratoire, ajouté à la relecture. Le texte généré de Timm et Schinner avait été lu avec de mauvaises pages. Qu'est-ce que cela change ?
L'en-tête du fichier annonce des pages de 29 lignes, et ses 35 lignes de commentaires commencent par #. L'étude 83 et la première version de
celle-ci lisent ces commentaires comme du texte et coupent toutes les 30 lignes, depuis le premier commentaire. Or ce texte recopie ses mots
à l'intérieur d'une page. Quand une vraie page est coupée en deux, une moitié peut servir à apprendre et l'autre à tester.
1. Les cinq prédicteurs de decomposition.py, avec les deux lectures.
2. F avec des pages de 29 lignes décalées de 0 à 28 lignes. Si les vraies limites sont les bonnes, F doit y être au plus bas, ou presque.
3. La mesure de l'étude 83, avant et après la fusion des signes, avec les deux lectures, sur vingt graines.
4. Les études 68, 76, 77, 78 et 79 lisent aussi ces commentaires. Leurs propres fonctions, avec les deux lectures. L'ancienne doit redonner
   les valeurs publiées. Les solveurs des études 68 et 75 ne sont pas relancés. L'indice de sens des études 77 et 79 dépend de l'ordre d'un
   ensemble Python : il n'est pas repris, sauf pour savoir s'il tombe dans l'intervalle de l'étude 79.
5. Pour les errata des études 76, 78, 79 et 83, les lignes complètes de ce texte, avec les deux lectures. L'étude 79 utilise 30 mélanges et la
   graine 1. On refait ses mesures avec 500 mélanges, et son alignement vertical, arrondi comme chez elle, avec 200 graines de 30 mélanges.
   Pour l'étude 83, on refait d'abord ses tirages au hasard sur le Voynich, sans ses calculs, afin de retrouver celui qu'elle a publié.
usage : python3 -B timm.py TIMM.json    (un processus par cœur)"""
import collections, json, multiprocessing, os, random, sys
import controles as C            # noqa: E402
D = C.D
RECHERCHE = os.path.join(D.REPO, "research")
sys.path[:0] = [os.path.join(RECHERCHE, d) for d in ("2027-01-02-signes-interchangeables", "2026-12-08-message-ou-generateur", "2026-12-16-repertoire", "2026-12-17-roues-combinatoires", "2026-12-18-listes-et-nombres")]
import fusion, listes, mesures, repetition, roues   # noqa: E402

LECTURES = {"pages_de_29_lignes": lambda: C.timm(), "pages_de_30_lignes_avec_commentaires": lambda: C.timm(30, commentaires=True)}


def debut(pages, n=9000):
    """Premières pages, jusqu'à n mots, comme dans mesures.py."""
    out, t = [], 0
    for p in pages:
        if t >= n: break
        out.append(p); t += sum(map(len, p))
    return out


def repetitions(pages):
    return repetition.rapports(repetition.tronquer([[w for l in p for w in l] for p in pages]))


def autre_etude(n, pages):
    if n == "68": x = mesures.mesurer(debut(pages), True); return {k: x[k] for k in ("repetition_immediate", "repetition_attendue", "ressemblance_voisins", "debut_de_ligne_bits")}
    if n == "76": return dict(repetition_immediate_rapport=repetitions(pages)["d1"]["rapport"])
    if n == "77": return dict(un_seul_morceau_change_rapport=roues.analyser(pages)["rapport"])
    if n == "78": return {k: v["rapport"] for k, v in listes.mesurer(pages).items() if isinstance(v, dict)}
    x = D.B.mesurer(pages); I = json.load(open(os.path.join(D.FAB, "INTERVALLES.json")))["B"]; dedans = [k for k in I if I[k][0] <= x[k] <= I[k][1]]
    return dict({k: x[k] for k in I if k != "sens_ordre_des_mots_ecart"}, mesures_dans_l_intervalle_des_pages_B=len(dedans), sur=len(I), lesquelles=dedans)


def tirage_83():
    r = random.Random(20270102)
    for t in ("ZL", "IT"):
        for s in "AB":
            p = [[w for l in q for w in l if w] for q in fusion.B.voynich(t, s)]; c = collections.Counter(x for q in p for w in q for x in fusion.SIGNES.findall(w)); n = sum(100 * v >= sum(c.values()) for v in c.values())
            for i in range(2 + fusion.N_HASARD):
                if i > 1: r.sample(range(n), 8); r.sample(range(12), 5)
                for _ in range(fusion.N_MEL):
                    for q in p: r.shuffle(q)
    return r


def ligne_complete(n, pages):
    if n == "76": return repetitions(pages)
    if n == "78": return listes.mesurer(pages)
    if n == "83": return fusion.etudier(pages, False, tirage_83())
    p = [[[w for w in l if w] for l in q] for q in pages]
    garde, D.B.N_MEL = D.B.N_MEL, 500
    try: x = dict(melanges=500, **autre_etude("79", pages))
    finally: D.B.N_MEL = garde
    p = [[l for l in q if l] for q in p]; p = [q for q in p if len(q) >= 2]; mini = json.load(open(os.path.join(D.FAB, "INTERVALLES.json")))["B"]["alignement_vertical_rapport"][0]
    def vertical(pp): return sum(1 for q in pp for a, b in zip(q, q[1:]) for j in range(min(5, len(a), len(b))) if a[j] == b[j])
    v = [30 * vertical(p) / sum(vertical(D.B.melanger(p, r)) for _ in range(30)) for r in map(random.Random, range(1, 201))]
    return dict(x, alignement_vertical_30_melanges=dict(graines="1 à 200", graine_1=round(v[0], 3), moyenne=round(sum(v) / 200, 3), min=round(min(v), 3), max=round(max(v), 3), minimum_de_l_intervalle=mini, graines_au_moins_egales_au_minimum=sum(round(y, 3) >= mini for y in v)))


def tache(a):
    quoi, cle, p = a
    if quoi == "autres_etudes": return quoi, cle, {l: autre_etude(cle, f()) for l, f in LECTURES.items()}
    if quoi == "lignes_completes": return quoi, cle, ligne_complete(cle[0], LECTURES[cle[1]]())
    if quoi == "predicteurs":
        t = C.nettoyer(LECTURES[cle]()); r = random.Random(29); o = D.deux_sens(t); z = [D.deux_sens(D.melanger(t, r)) for _ in range(20)]
        x = {m: o[m] - sum(y[m] for y in z) / 20 for m in D.MODELES}; x["LEX"] = x["H2"] - x["J2"]; return quoi, cle, dict(pages=len(t), mots=sum(len(l) for q in t for l in q), **{m: round(v, 6) for m, v in x.items()})
    if quoi == "decalages": return quoi, cle, round(C.mesurer(C.timm(decalage=p), 29, 20)["F"], 6)
    x = [fusion.etudier(LECTURES[cle](), False, random.Random(g)) for g in p]; return quoi, cle, x


def main():
    T = [("lignes_completes", (n, l), None) for n in ("79", "78", "83", "76") for l in LECTURES] + [("predicteurs", l, None) for l in LECTURES] + [("decalages", str(d), d) for d in range(29)] + [("etude_83", l, range(g, g + 5)) for l in LECTURES for g in range(0, 20, 5)] + [("autres_etudes", n, None) for n in ("68", "76", "77", "78", "79")]
    res = dict(predicteurs={}, decalages={}, etude_83={l: [] for l in LECTURES}, autres_etudes={}, lignes_completes={})
    with multiprocessing.Pool() as pool:
        for quoi, cle, x in pool.imap(tache, T, chunksize=1):
            if quoi == "etude_83": res[quoi][cle] += x
            elif quoi == "lignes_completes": res[quoi].setdefault(cle[0], {})[cle[1]] = x
            else: res[quoi][cle] = x
    for l, x in res["etude_83"].items():
        res["etude_83"][l] = {k: [round(f(y[k] for y in x), 4) for f in (lambda v: sum(v) / 20, min, max)] for k in ("dependance_avant", "dependance_apres", "rapport")}
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "TIMM.json", "w"), ensure_ascii=False, indent=1)
    for q in ("predicteurs", "etude_83", "autres_etudes", "lignes_completes"):
        for l, x in res[q].items(): print(q, l, x)
    print("décalages, du plus bas au plus haut :", ", ".join(f"{d} : {v:.3f}" for d, v in sorted(res["decalages"].items(), key=lambda x: x[1])))


if __name__ == "__main__":
    main()
