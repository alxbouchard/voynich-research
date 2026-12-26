#!/usr/bin/env python3
"""Exploratoire, ajouté à la relecture. De quoi est faite la dépendance F, et que devient-elle quand on recolle des espaces ou qu'on règle le procédé ?
Les couples voisins sont rangés en deux classes. Une coupe est possible si le second mot est une finale que le procédé sait détacher, ou si les
deux mots réunis forment un mot du même texte. Les autres couples forment la seconde classe. Leur apport à F (F_autres) est leur part dans le
texte, multipliée par la différence entre leur gain moyen dans le texte et dans ses mélanges. Le reste de F (F_coupe) vient des coupes possibles :
elles sont plus fréquentes dans le texte que dans ses mélanges, et se prédisent mieux. F_longs est le gain moyen, mélanges retranchés, des
couples de deux mots d'au moins cinq caractères EVA. F_sans_semblables laisse de côté les couples identiques ou à un caractère près.
usage : python3 -B controles.py CONTROLES.json    (lit REREGLAGE.json ; un processus par cœur)"""
import collections, contextlib, json, math, multiprocessing, os, random, re, shutil, sys, tempfile
import decomposition as D       # noqa: E402
from commun import lire_ivtff, normaliser   # noqa: E402
F4, F3 = D.F4, D.F3

ZL = os.path.join(D.REPO, "voynich_20261028/data/ZL3b-n.txt")
FINALES = set(F4.F1.COUPES)     # aiin, ain, ar, or, al, ol, am, dy, s, y
LONG = 5                        # seuil de la proposition 28, en caractères EVA
LIRE = F4.D.lire
PAIRES = {}                     # classes d'un couple : seconde finale détachable, deux mots longs, mots semblables


# --- lectures de ZL -------------------------------------------------------------------------------------------------------------

def lire_separations(L):
    """Pages de la section L : lignes (mots bruts, liste disant si chaque séparation est douteuse). Même nettoyage que lire_ivtff."""
    pages = []; page = None
    for brut in open(ZL, encoding="latin-1"):
        brut = brut.rstrip("\n"); m = re.match(r"<(f\w+)>\s+<!(.*)>", brut)
        if m:
            g = re.search(r"\$L=(\w)", m.group(2)); page = dict(langue=g.group(1) if g else "?", lignes=[]); pages.append(page); continue
        m = re.match(r"<(f\w+)\.(\d+\w*),([^>]*)>\s*(.*)", brut)
        if not m or page is None or m.group(3)[1:2] != "P": continue
        t = re.sub(r"<![^>]*>", "", m.group(4)); t = re.sub(r"<[^>]*>", " ", t); t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;?", "?", t.replace("{", "").replace("}", ""))
        morceaux = re.split(r"([.,\s]+)", t.strip(" .,\t")); mots = []; douteux = []
        for i, w in enumerate(morceaux[0::2]):
            w = w.replace("!", "").replace("%", "")
            if not w: continue
            if mots: douteux.append(set(morceaux[2 * i - 1]) <= {","})
            mots.append(w)
        if mots: page["lignes"].append((mots, douteux))
    return [p["lignes"] for p in pages if p["langue"] == L and p["lignes"]]


def assembler(pages, coller):
    """Supprime les séparations (page, ligne, rang) présentes dans l'ensemble coller. Un groupe illisible devient None."""
    out = []
    for ip, p in enumerate(pages):
        q = []
        for il, (mots, _) in enumerate(p):
            l = [mots[0]]
            for i, w in enumerate(mots[1:]):
                if (ip, il, i) in coller: l[-1] += w
                else: l.append(w)
            q.append([w if re.fullmatch(r"[a-z]+", w) else None for w in l])
        out.append(q)
    return out


def separations(pages, douteuses):
    return [[(ip, il, i) for il, (_, d) in enumerate(p) for i, x in enumerate(d) if x == douteuses] for ip, p in enumerate(pages)]


def lecture_zl(L, lecture):
    P = lire_separations(L)
    return assembler(P, set() if lecture == "coupee" else {x for p in separations(P, True) for x in p})


@contextlib.contextmanager
def procede_lit(lecture):
    """Fait lire au procédé ZL tel quel (coupee) ou une copie temporaire sans virgules (recollee)."""
    if lecture == "coupee": yield; return
    tmp = tempfile.mkdtemp(); copie = os.path.join(tmp, "ZL.txt"); cible = os.path.realpath(ZL)
    try:
        with open(ZL, encoding="latin-1") as f, open(copie, "w", encoding="latin-1") as g:
            for l in f:
                m = re.match(r"(<f\w+\.\d+\w*,[^>]*>)(.*)", l, re.S); g.write(m.group(1) + m.group(2).replace(",", "") if m else l)
        F4.D.lire = lambda chemin: LIRE(copie if os.path.realpath(chemin) == cible else chemin); yield
    finally:
        F4.D.lire = LIRE; shutil.rmtree(tmp)


def fabriquer(R, L, lecture, graines):
    with procede_lit(lecture):
        mep, reserve, V, marques = F4.section(L, R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(reserve))
        return [F4.fabriquer(mep, reserve, R, marques, g) for g in graines]


# --- mesure ---------------------------------------------------------------------------------------------------------------------

def compter(pages):
    """Effectifs des mots et des couples voisins."""
    uni = collections.Counter(); c = collections.Counter()
    for p in pages:
        for l in p: uni.update(l); c.update(zip(l, l[1:]))
    return uni, c


def suites(couples):
    """Successeurs de chaque contexte : effectifs, total, nombre de successeurs différents."""
    t = {}
    for a, b, n in couples:
        d = t.get(a)
        if d is None: d = t[a] = {}
        d[b] = d.get(b, 0) + n
    return {a: (d, sum(d.values()), len(d)) for a, d in t.items()}


def gain(t, b, pu):
    """log2(p / pu), avec le lissage de Witten-Bell de decomposition.wb."""
    if t is None: return 0.0
    c, tot, typ = t; return math.log2((c.get(b, 0) / pu + typ) / (tot + typ))


def gains(train, test, voc):
    """Gain moyen par couple de F (mot précédent) et de J2 (ses deux derniers caractères), pour tous les couples et par classe."""
    (uni, c), (_, vus) = train, test; N = sum(uni.values()) + len(uni) + 1; S = collections.defaultdict(lambda: [0, 0.0, 0.0])
    suiv = suites((a, b, n) for (a, b), n in c.items()); fin = suites((a[-2:], b, n) for (a, b), n in c.items())
    for (a, b), n in vus.items():
        k = PAIRES.get((a, b))
        if k is None: k = PAIRES[a, b] = (b in FINALES, len(a) >= LONG and len(b) >= LONG, D.un_pres(a, b) < 2)
        pu = (uni.get(b, 0) + 1) / N; x = S[k[0] or a + b in voc, k[1], k[2]]
        x[0] += n; x[1] += n * gain(suiv.get(a), b, pu); x[2] += n * gain(fin.get(a[-2:]), b, pu)
    def moyenne(garder):
        L = [x for k, x in S.items() if garder(k)]; n = sum(x[0] for x in L); return n, sum(x[1] for x in L) / max(n, 1), sum(x[2] for x in L) / max(n, 1)
    t, a, l, d = (moyenne(f) for f in (lambda k: True, lambda k: not k[0], lambda k: k[1], lambda k: not k[2]))
    return dict(F=t[1], J2=t[2], F_autres_par_couple=a[1], J2_autres_par_couple=a[2], F_longs=l[1], F_sans_semblables=d[1],
                part_autres=a[0] / t[0], part_longs=l[0] / t[0], part_semblables=1 - d[0] / t[0])


def deux_sens(pages, voc, idx):
    A, B = (compter([pages[i] for i in ix]) for ix in idx); x, y = gains(A, B, voc), gains(B, A, voc); return {k: (x[k] + y[k]) / 2 for k in x}


def melanger(pages, r):
    """Mots mélangés dans chaque page, longueurs de lignes gardées."""
    out = []
    for p in pages:
        mots = [w for l in p for w in l]; mots.sort(key=lambda w: r.random()); it = iter(mots); out.append([[next(it) for _ in l] for l in p])
    return out


def nettoyer(pages):
    pages = [[[w for w in l if w] for l in p] for p in pages]; return [[l for l in p if l] for p in pages if any(p)]


def partager(n, comment, r):
    """Deux moitiés de n pages : paires et impaires, tirées au hasard, ou première et seconde moitié du livre."""
    ix = list(range(n)); h = n // 2
    if comment == "alternee": return ix[0::2], ix[1::2]
    if comment == "hasard": r.shuffle(ix)
    return sorted(ix[:h]), sorted(ix[h:])


def mesurer(pages, graine, n_mel, partition="alternee", voc=None):
    """Gains dans le texte moins gains moyens dans n_mel mélanges. voc : mots qui comptent comme mots du texte."""
    r = random.Random(graine); pages = nettoyer(pages); voc = voc or {w for p in pages for l in p for w in l}; idx = partager(len(pages), partition, r)
    o = deux_sens(pages, voc, idx); z = [deux_sens(melanger(pages, r), voc, idx) for _ in range(n_mel)]
    d = {k: o[k] if k.startswith("part_") else o[k] - sum(x[k] for x in z) / n_mel for k in o}
    for m in ("F", "J2"): d[m + "_autres"] = o["part_autres"] * d[m + "_autres_par_couple"]; d[m + "_coupe"] = d[m] - d[m + "_autres"]
    d["F_brut"] = o["F"]; d["mots"] = sum(len(l) for p in pages for l in p); return d


# --- tâches ---------------------------------------------------------------------------------------------------------------------

def timm(lignes_par_page=29, decalage=0, commentaires=False):
    """Texte généré de Timm et Schinner. Son en-tête annonce des pages de 29 lignes et ses 35 lignes de commentaires commencent par #.
    Le découpage de l'étude 83, repris par la première version, garde les commentaires et coupe toutes les 30 lignes, à cheval sur les vraies pages."""
    t = [l.split() for l in open(os.path.join(D.REPO, "voynich_phase6/data/timm_generated_text.txt")) if l.strip() and (commentaires or not l.startswith("#"))]
    return ([t[:decalage]] if decalage else []) + [t[i:i + lignes_par_page] for i in range(decalage, len(t), lignes_par_page)]


def latin():
    t = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(D.REPO, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    t = [l for l in t if l]; return [t[i:i + 30] for i in range(0, len(t), 30)]


def naibbe():
    t = [l.split() for l in open(os.path.join(D.REPO, "voynich_20261028/controls/generated/naibbe_ciphertext.txt")) if l.strip()]; return [t[i:i + 10] for i in range(0, len(t), 10)]


AUTRES = dict(timm=timm, timm_decale_de_14_lignes=lambda: timm(decalage=14), timm_pages_de_30_lignes=lambda: timm(30, commentaires=True), latin_pline16=latin, naibbe_pline16=naibbe)


def texte(nom, L=""):
    return AUTRES[nom]() if nom in AUTRES else D.B.voynich("IT", L) if nom == "IT" else lecture_zl(L, nom)


def tache(a):
    """Renvoie une liste de (rubrique, clé, mesures)."""
    quoi, cle, p = a; out = []; PAIRES.clear()                   # la table grossit à chaque mélange : on la vide entre deux tâches
    if quoi == "texte":            # pages paires et impaires, 20 mélanges ; dix partitions au hasard, 5 mélanges ; moitiés du livre, 20 mélanges
        t = texte(*p); return [("textes", cle, mesurer(t, 1, 20)), ("textes_moities_du_livre", cle, mesurer(t, 2, 20, "moities"))] + [
            ("textes_sur_10_partitions_au_hasard", cle, mesurer(t, 100 + g, 5, "hasard")) for g in range(10)]
    if quoi == "recoller":         # par page, autant d'espaces sûrs recollés au hasard que d'espaces douteux. Mêmes mots de référence pour les deux recollages.
        L, graines = p; P = lire_separations(L); S, T = separations(P, False), separations(P, True); voc = {w for q in assembler(P, set()) for l in q for w in l if w}
        if graines[0] == 0: out.append(("virgules_recollees_mots_de_reference_de_la_lecture_coupee", cle, mesurer(lecture_zl(L, "recollee"), 1, 20, voc=voc)))
        for g in graines:
            r = random.Random(1000 + g); t = assembler(P, {x for s, t in zip(S, T) for x in r.sample(s, len(t))})
            out.append(("espaces_surs_recolles_mots_de_reference_de_la_lecture_coupee", cle, mesurer(t, 5000 + g, 5, voc=voc)))
    if quoi == "taille":           # pages tirées au hasard jusqu'à la taille du texte de Timm et Schinner
        nom, L, graines = p; t = nettoyer(texte(nom, L)); n_max = sum(len(l) for q in timm() for l in q)
        for g in graines:
            r = random.Random(4000 + g); ix = list(range(len(t))); r.shuffle(ix); choix = []; n = 0
            for i in ix:
                if n >= n_max: break
                choix.append(i); n += sum(map(len, t[i]))
            out.append(("textes_a_la_taille_de_timm", cle, mesurer([t[i] for i in sorted(choix)], 4500 + g, 5)))
    if quoi == "procede":          # pages paires et impaires ; avec toutes, aussi une des dix partitions au hasard et les moitiés du livre
        R, L, lecture, graines, toutes = p
        for g, t in zip(graines, fabriquer(R, L, lecture, graines)):
            out.append(("procede", cle, mesurer(t, 60000 + g, 5)))
            if toutes: out += [("procede_sur_partitions_au_hasard", cle, mesurer(t, 100 + (g - 2001) % 10, 5, "hasard")), ("procede_moities_du_livre", cle, mesurer(t, 61000 + g, 5, "moities"))]
    if quoi == "procede_recolle":  # la part d'espaces douteux de ZL, recollée au hasard dans le texte du procédé
        R, L, graines = p; P = lire_separations(L); d = sum(map(len, separations(P, True))); part = d / (d + sum(map(len, separations(P, False))))
        for g, t in zip(graines, fabriquer(R, L, "coupee", graines)):
            r = random.Random(77000 + g); t = [[(l, None) for l in q if l] for q in t]; pos = [(i, j, k) for i, q in enumerate(t) for j, (l, _) in enumerate(q) for k in range(len(l) - 1)]
            out.append(("procede_espaces_recolles_au_hasard", cle, mesurer(assembler(t, set(r.sample(pos, round(part * len(pos))))), 78000 + g, 5)))
    return out


def resumer(L):
    """[moyenne, minimum, maximum] de chaque mesure ; la moyenne seule pour les parts et les tailles."""
    out = {"n": len(L)}
    for k in L[0]:
        v = [d[k] for d in L]; m = sum(v) / len(v)
        out[k] = round(m) if k == "mots" else round(m, 6) if k.startswith("part_") else [round(m, 6), round(min(v), 6), round(max(v), 6)]
    return out


def comparer(R):
    """Sur la même partition au hasard, combien de fois ZL dépasse-t-elle le procédé dans la même lecture ? Vingt comparaisons : dix partitions, deux
    graines pour chacune. IT n'y est pas : elle a une page de prose B de moins, donc d'autres partitions."""
    X, P = R["textes_sur_10_partitions_au_hasard"], R["procede_sur_partitions_au_hasard"]
    return {cle: {k: sum(X["voynich_ZL_" + "_".join(cle.split("_")[-2:])][i % 10][k] > x[k] for i, x in enumerate(L)) for k in ("F", "F_autres", "J2_autres", "F_longs")} for cle, L in P.items()}


def main():
    for L in "AB":                 # le lecteur de ce script doit retrouver exactement les deux lectures du dépôt, et la mesure celle de decomposition.py
        for lecture, coupe in (("coupee", True), ("recollee", False)):
            assert lecture_zl(L, lecture) == [p["lignes"] for p in lire_ivtff(ZL, virgule_espace=coupe) if p["langue"] == L]
    t = nettoyer(texte("coupee", "B")); x, y = D.deux_sens(t), deux_sens(t, set(), partager(len(t), "alternee", None)); assert all(abs(x[m] - y[m]) < 1e-9 for m in ("F", "J2"))
    V = {v: json.load(open(os.path.join(D.FAB, f"REGLAGES{v}_A.json"))) for v in (6, 7)}; G = list(range(2001, 2021)); T = []
    lots = lambda x, n=5: [x[i:i + n] for i in range(0, len(x), n)]; nommer = lambda nom, L: f"voynich_{'IT' if nom == 'IT' else 'ZL_' + nom}_{L}"
    def procede(cle, R, L, lecture, toutes=False, G=G): return [("procede", f"{cle}_{lecture}_{L}", (R, L, lecture, g, toutes)) for g in lots(G)]
    for L in "BA": T += [("texte", nommer(nom, L), (nom, L)) for nom in ("coupee", "recollee", "IT")]
    T += [("texte", nom, (nom,)) for nom in AUTRES] + [("recoller", "voynich_ZL_B", ("B", g)) for g in lots(list(range(20)))]
    T += [("taille", nommer(nom, "B"), (nom, "B", g)) for nom in ("coupee", "recollee", "IT") for g in lots(list(range(20)))]
    for lecture in ("coupee", "recollee"):
        for v, L in ((6, "B"), (7, "B"), (6, "A"), (7, "A")): T += procede(f"v{v}", V[v], L, lecture, L == "B")
        for v, L in ((6, "B"), (7, "B"), (7, "A")): T += procede(f"v{v}_accord_100", dict(V[v], accord=1.0), L, lecture, v == 7 and L == "B")
        T += procede("v7_accord_80", dict(V[7], accord=0.8), "B", lecture); T += procede("v7_accord_100_coupure_3", dict(V[7], accord=1.0, coupure=0.03), "B", lecture)
    for v in (6, 7): T += procede(f"v{v}_sans_coupe", dict(V[v], coupure=0.0), "B", "coupee") + [("procede_recolle", f"v{v}_B", (V[v], "B", g)) for g in lots(G)]
    for x in json.load(open(os.path.join(D.ICI, "REREGLAGE.json")))["recherches"]: T += procede(f"v6_reregle_{x['graine']}", x["reglages"], "B", x["lecture"], G=G[:10])
    R = collections.defaultdict(lambda: collections.defaultdict(list))
    with multiprocessing.Pool() as pool:
        for L in pool.map(tache, T, chunksize=1):
            for quoi, cle, x in L: R[quoi][cle].append(x)
    res = {q: {c: resumer(x) for c, x in d.items()} for q, d in R.items()}; paires = comparer(R)
    json.dump(dict(res, comparaisons_sur_20_ou_ZL_depasse_le_procede=paires), open(sys.argv[1] if len(sys.argv) > 1 else "CONTROLES.json", "w"), ensure_ascii=False, indent=1)
    for q, d in res.items():
        print("\n" + q)
        for c, x in d.items(): print(f"  {c:36s} n={x['n']:2d} " + "  ".join(f"{k}={x[k][0]:+.3f}[{x[k][1]:+.3f},{x[k][2]:+.3f}]" for k in ("F", "F_coupe", "F_autres", "J2_autres", "F_longs", "F_sans_semblables")))
    print("\nsur la même partition, nombre de fois sur 20 où ZL dépasse le procédé"); [print(f"  {c:36s} {x}") for c, x in paires.items()]


if __name__ == "__main__":
    main()
