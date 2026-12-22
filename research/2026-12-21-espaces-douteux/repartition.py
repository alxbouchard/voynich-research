#!/usr/bin/env python3
"""Exploratoire, ajouté à la relecture. Où se trouve l'écart entre le manuscrit et le procédé, et les réglages déjà publiés le comblent-ils ?
controles.py mesure les versions 6 et 7, réglées sur les pages A, où la règle d'accord s'applique 28 fois sur 100. Les études 79 et 81 avaient publié
d'autres réglages : les versions 1 à 4, réglées sur les pages B, appliquent cette règle de 53 à 91 fois sur 100. Aucun n'a été choisi pour F.
Mêmes classes, mêmes graines et mêmes partitions que controles.py. L'apport des autres couples, F_autres, est partagé en deux :
  F_autres_longs    leur part dans le texte fois leur gain moyen, mélanges retranchés, pour les couples de deux mots d'au moins cinq caractères EVA ;
  F_autres_courts   le reste de F_autres : couples où au moins un mot est plus court, et effet des proportions, qui changent dans les mélanges.
F_autres_longs_seuil_4 et F_autres_longs_seuil_6 refont le premier calcul avec un seuil de quatre ou de six caractères, pour voir ce qui dépend de ce choix.
F_autres_sommes et F_autres_longs_sommes comptent autrement : somme des gains de ces couples dans le texte, moins la même somme dans les mélanges, par couple du texte entier.
Les mélanges ont un peu plus d'autres couples que le texte, au gain négatif. Cette façon de compter attribue donc aussi aux autres couples cette différence de nombre.
Un apport mêle le nombre des couples et la force de leur lien. Les autres couples sont donc aussi rangés en douze classes : deux mots longs ou non, et six classes selon
le nombre d'occurrences, dans le texte mesuré, du plus rare des deux mots. Dans une classe, part est la part des couples du texte, lien le gain moyen, mélanges retranchés.
  part_longs_frequents, lien_longs_frequents    couples de deux mots longs, tous deux vus au moins vingt fois ; de même avec courts, si un des deux mots n'est pas long ;
  egal, egal_longs, egal_courts                 à composition égale : somme, sur les classes, de la part dans ZL (même lecture, même partition) fois le lien dans le texte.
                                                Seulement pour ZL, IT et le procédé : les autres textes n'ont ni la même longueur ni la même écriture.
usage : python3 -B repartition.py REPARTITION.json    (lit CONTROLES.json, dont il doit retrouver les valeurs ; un processus par cœur)"""
import bisect, collections, importlib.util, json, multiprocessing, os, random, sys
import controles as C           # noqa: E402
D, F4, F3 = C.D, C.F4, C.F3; F1, F2 = F4.F1, F4.F2
# fabriquer3.py remplace la fonction de retouche de fabriquer.py dès qu'on l'importe. La version 1 est donc relue à part, avec la sienne.
_s = importlib.util.spec_from_file_location("version1", os.path.join(D.FAB, "fabriquer.py")); V1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(V1)
PUBLIES = {"v1": "", "v2": "2", "v3": "3", "v3_bruit": "3_bruit", "v4": "4", "v4b": "4b", "v2_pages_A": "2_A", "v3_pages_A": "3_A", "v4_pages_A": "4_A", "v5_pages_A": "5_A", "v6": "6_A", "v7": "7_A"}
CHANGES = {"v6_accord_100": ("6_A", dict(accord=1.0)), "v7_accord_80": ("7_A", dict(accord=0.8)), "v7_accord_100": ("7_A", dict(accord=1.0)), "v7_accord_100_coupure_3": ("7_A", dict(accord=1.0, coupure=0.03))}
SEUILS = (C.LONG, 4, 6); BORNES = (5, 10, 20, 40, 80); N_F = len(BORNES) + 1; FREQUENT = BORNES.index(20) + 1          # classes de fréquence : moins de 5, 5 à 9, 10 à 19, 20 à 39, 40 à 79, 80 et plus
LIENS = ("lien_longs", "lien_courts", "lien_longs_frequents", "lien_courts_frequents"); EGAL = ("egal", "egal_longs", "egal_courts")
MESURES = ("F", "F_coupe", "F_autres", "F_autres_longs", "F_autres_courts", "J2_autres", "F_autres_longs_seuil_4", "F_autres_longs_seuil_6", "F_autres_sommes", "F_autres_longs_sommes") + LIENS + EGAL


def reglages(cle):
    f, change = CHANGES[cle] if cle in CHANGES else (PUBLIES[cle], {}); return dict(json.load(open(os.path.join(D.FAB, f"REGLAGES{f}.json"))), **change)


def fabriquer(cle, lecture, graines):
    """Pages B écrites par le programme de chaque version. Les versions 1 à 3 lisent le manuscrit par voynich(), qu'on remplace le temps de l'appel."""
    R = reglages(cle)
    if cle[1] in "4567": return C.fabriquer(R, "B", lecture, graines)
    lire = D.B.voynich; D.B.voynich = V1.B.voynich = lambda tr, L: C.lecture_zl(L, lecture)
    try:
        if cle[1] == "1": mep, res = V1.section("B", R["reserve"]); return [V1.fabriquer(mep, res, R, g) for g in graines]
        mep, res, _ = F2.section("B", R["reserve"])
        if cle[1] == "2": return [F2.fabriquer(mep, res, R, g) for g in graines]
        F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(res)); return [F1.fabriquer(mep, res, R, g) for g in graines]
    finally: D.B.voynich = V1.B.voynich = lire


def gains(train, test, voc):
    """Part et gain moyen de tous les couples, des autres couples, et parmi eux de ceux de deux mots longs, pour chaque seuil. Puis part et somme des gains de chaque classe.
    voc donne le nombre d'occurrences de chaque mot du texte."""
    (uni, c), (_, vus) = train, test; N = sum(uni.values()) + len(uni) + 1; S = [[0, 0.0, 0.0] for _ in range(2 + len(SEUILS))]; K = [[0, 0.0] for _ in range(2 * N_F)]
    suiv = C.suites((a, b, n) for (a, b), n in c.items()); fin = C.suites((a[-2:], b, n) for (a, b), n in c.items())
    for (a, b), n in vus.items():
        pu = (uni.get(b, 0) + 1) / N; f, j = n * C.gain(suiv.get(a), b, pu), n * C.gain(fin.get(a[-2:]), b, pu); autre = not (b in C.FINALES or a + b in voc)
        for x in [S[0]] + ([S[1]] + [x for x, k in zip(S[2:], SEUILS) if len(a) >= k and len(b) >= k] if autre else []): x[0] += n; x[1] += f; x[2] += j
        if autre: x = K[(N_F if min(len(a), len(b)) < C.LONG else 0) + bisect.bisect(BORNES, min(voc[a], voc[b]))]; x[0] += n; x[1] += f
    return [(n / S[0][0], f / max(n, 1), j / max(n, 1)) for n, f, j in S] + [(n / S[0][0], f / S[0][0]) for n, f in K]


def deux_sens(pages, voc, idx):
    A, B = (C.compter([pages[i] for i in ix]) for ix in idx); return [[(u + v) / 2 for u, v in zip(x, y)] for x, y in zip(gains(A, B, voc), gains(B, A, voc))]


def mesurer(pages, graine, n_mel, partition="alternee"):
    """Comme controles.mesurer, avec les mêmes tirages."""
    r = random.Random(graine); pages = C.nettoyer(pages); voc = collections.Counter(w for p in pages for l in p for w in l); idx = C.partager(len(pages), partition, r)
    o = deux_sens(pages, voc, idx); z = [deux_sens(C.melanger(pages, r), voc, idx) for _ in range(n_mel)]
    (F, _), (a, ja), (l, _), (l4, _), (l6, _) = [[o[k][0] * (o[k][m] - sum(x[k][m] for x in z) / n_mel) for m in (1, 2)] for k in range(2 + len(SEUILS))]
    K = [(*o[k], sum(x[k][0] for x in z), sum(x[k][1] for x in z)) for k in range(2 + len(SEUILS), len(o))]; L, X = range(N_F), range(N_F, 2 * N_F)
    return dict(F=F, F_coupe=F - a, F_autres=a, F_autres_longs=l, F_autres_courts=a - l, J2_autres=ja, part_autres=o[1][0], part_autres_longs=o[2][0],
                F_autres_longs_seuil_4=l4, F_autres_longs_seuil_6=l6, part_autres_longs_seuil_4=o[3][0], part_autres_longs_seuil_6=o[4][0],
                F_autres_sommes=sum(k[1] - k[3] / n_mel for k in K), F_autres_longs_sommes=sum(K[k][1] - K[k][3] / n_mel for k in L),
                lien_longs=lien(K, L), lien_courts=lien(K, X), part_longs_frequents=sum(K[k][0] for k in L[FREQUENT:]), lien_longs_frequents=lien(K, L[FREQUENT:]),
                part_courts_frequents=sum(K[k][0] for k in X[FREQUENT:]), lien_courts_frequents=lien(K, X[FREQUENT:]), classes=K,
                part_mots_longs=sum(n for w, n in voc.items() if len(w) >= C.LONG) / sum(voc.values()), part_mots_longs_frequents=sum(n for w, n in voc.items() if len(w) >= C.LONG and n >= 20) / sum(voc.values()))


def lien(K, ks):
    """Gain moyen par couple d'un groupe de classes dans le texte, moins le même dans l'ensemble des mélanges."""
    p, g, pz, gz = (sum(K[k][i] for k in ks) for i in range(4)); return g / p - gz / pz if p and pz else 0.0


def egaliser(x, zl):
    """Ajoute à la mesure x la somme des liens de ses classes, pondérés par les parts de ZL."""
    e = [zl["classes"][k][0] * lien(x["classes"], [k]) for k in range(2 * N_F)]; x.update(egal=sum(e), egal_longs=sum(e[:N_F]), egal_courts=sum(e[N_F:]), part_de_ZL_sans_equivalent=sum(z[0] for z, y in zip(zl["classes"], x["classes"]) if not (y[0] and y[2])))


def tache(a):
    """Renvoie une liste de (rubrique, clé, mesures)."""
    quoi, cle, p = a
    if quoi == "texte":
        t = C.texte(*p); return [("textes", cle, mesurer(t, 1, 20)), ("textes_moities_du_livre", cle, mesurer(t, 2, 20, "moities"))] + [("textes_sur_10_partitions_au_hasard", cle, mesurer(t, 100 + g, 5, "hasard")) for g in range(10)]
    out = []; version, lecture, graines = p
    for g, t in zip(graines, fabriquer(version, lecture, graines)): out += [("procede", cle, mesurer(t, 60000 + g, 5)), ("procede_sur_partitions_au_hasard", cle, mesurer(t, 100 + (g - 2001) % 10, 5, "hasard"))]
    return out


def main():
    T = [("texte", nom, p) for nom, p in (("voynich_ZL_coupee_B", ("coupee", "B")), ("voynich_ZL_recollee_B", ("recollee", "B")), ("voynich_IT_B", ("IT", "B")), ("timm", ("timm",)), ("latin_pline16", ("latin_pline16",)), ("naibbe_pline16", ("naibbe_pline16",)))]
    T += [("procede", f"{v}_{lecture}_B", (v, lecture, list(range(g, g + 5)))) for lecture in ("coupee", "recollee") for v in [*PUBLIES, *CHANGES] for g in range(2001, 2021, 5)]
    R = collections.defaultdict(lambda: collections.defaultdict(list))
    with multiprocessing.Pool(int(os.environ.get("PROCESSUS", 0)) or None) as pool:
        for L in pool.map(tache, T, chunksize=1):
            for quoi, cle, x in L: R[quoi][cle].append(x)
    X, P = R["textes_sur_10_partitions_au_hasard"], R["procede_sur_partitions_au_hasard"]
    for q, d in R.items():
        for c, L in d.items():
            if c.startswith(("timm", "latin", "naibbe")): continue
            lecture = c.rsplit("_", 2)[1] if q.startswith("procede") or c.startswith("voynich_ZL") else "coupee"          # IT est comparée à ZL, virgules coupées
            zl = X if q in ("textes_sur_10_partitions_au_hasard", "procede_sur_partitions_au_hasard") else R["textes_moities_du_livre" if q == "textes_moities_du_livre" else "textes"]
            for i, x in enumerate(L): egaliser(x, zl[f"voynich_ZL_{lecture}_B"][i % len(zl[f"voynich_ZL_{lecture}_B"])])
    classes = {c: {g: [[round(sum(x["classes"][k][0] for x in L) / len(L), 6), round(sum(lien(x["classes"], [k]) for x in L) / len(L), 6)] for k in ks] for g, ks in (("longs", range(N_F)), ("courts", range(N_F, 2 * N_F)))} for q in ("textes", "procede") for c, L in R[q].items()}
    res = {q: {c: C.resumer([{k: v for k, v in x.items() if k != "classes"} for x in L]) for c, L in d.items()} for q, d in R.items()}; res["part_et_lien_par_classe_de_frequence"] = classes
    for c, x in res["procede"].items():
        v, lecture, _ = c.rsplit("_", 2); r = reglages(v); x.update(accord=round(r["accord"], 3), coupure=round(r["coupure"], 3), comparaisons_sur_20_ou_ZL_depasse={k: sum(X[f"voynich_ZL_{lecture}_B"][i % 10][k] > y[k] for i, y in enumerate(P[c])) for k in MESURES})
    ref = json.load(open("CONTROLES.json"))          # les deux programmes doivent donner les mêmes valeurs partout où ils mesurent la même chose
    communs = [(q, c, k) for q in res for c in res[q] if c in ref.get(q, {}) for k in ("F", "F_coupe", "F_autres", "J2_autres")]; assert len(communs) >= 100
    assert all(abs(a - b) < 2e-6 for q, c, k in communs for a, b in zip(res[q][c][k], ref[q][c][k]))
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "REPARTITION.json", "w"), ensure_ascii=False, indent=1); print(len(communs), "valeurs retrouvées dans CONTROLES.json")
    for q, d in res.items():
        if q == "part_et_lien_par_classe_de_frequence": continue
        print("\n" + q)
        for c, x in d.items(): print(f"  {c:34s} n={x['n']:2d} " + " ".join(f"{k}={x[k][0]:+.3f}[{x[k][1]:+.3f},{x[k][2]:+.3f}]" for k in MESURES if k in x), x.get("accord", ""), x.get("comparaisons_sur_20_ou_ZL_depasse", ""))


if __name__ == "__main__":
    main()
