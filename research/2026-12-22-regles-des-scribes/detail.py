#!/usr/bin/env python3
"""Ce que disent les règles, signe par signe. Exploratoire : ajouté après lecture de REGLES.json et COMPARAISON.json.

    python3 -B detail.py              écrit DETAIL.json
    python3 -B detail.py --verifier   recalcule et compare avec DETAIL.json

1. raccords : pour chaque fin de mot et chaque début du mot suivant, vus sur attendus si les débuts étaient
   mélangés dans la page. Un raccord est « commun » s'il va dans le même sens, avec la même force minimale,
   chez les mains 1, 2 et 3, dans ZL et dans IT.
2. bords : premiers signes des lignes et des paragraphes, derniers signes des lignes, contre l'intérieur.
3. couples_nouveaux : le raccord est-il une affaire de signes ou de couples de mots tout faits ? Même épreuve que
   regles.py, limitée aux couples de mots jamais vus ensemble chez les autres mains.
4. lignes_de_suite : le premier signe d'une ligne aide-t-il à prévoir celui de la ligne suivante ?
5. bord_retrouve : on cache quel mot ouvre la ligne, la ferme, ouvre le paragraphe ou suit un dessin. La table des autres mains le
   retrouve-t-elle parmi les mots intérieurs, avec ou sans égalité de longueur ?
   paragraphe_retrouve : même épreuve pour la première ligne du paragraphe et pour son dernier mot.
   hautes_en_premiere_ligne : p et f y remplacent-ils t et k, ou s'y ajoutent-ils ? Avec ou sans ch derrière.
6. autour_des_dessins, dernier_mot : le mot qui suit ou précède un dessin, et la longueur du dernier mot selon le compte.
7. evitement, fins_voisines, apres_n_ou_l : l'évitement du même début dans le dernier cahier et ailleurs ; la ressemblance des
   fins de deux mots voisins, dans la ligne et au retour ; o ou qo après n et après l, dans le manuscrit puis dans quarante
   textes du procédé de copie.
8. texte_continu : en retirant le signe ajouté au début de la ligne, le raccord avec la ligne d'avant revient-il ?
9. poeme_latin : les mêmes raccords dans un poème latin, où une ligne est un vers.
10. grille : part des mots qui se rangent dans la grille de douze cases de l'étude 79.
11. mot_signes_melanges : témoin des règles à l'intérieur du mot, les signes de chaque mot tirés dans un ordre quelconque.
12. fins_en_edy : part des mots finis par e, d, y selon la main, puis chez une même main selon le dessin de la page ou le groupe.
13. raccords_opposes : les raccords qu'une main recherche et qu'une autre évite, dans les deux transcriptions.
    suite_lk : le seul cas trouvé, l puis k. L'espace qui les sépare est-il sûr, et la suite existe-t-elle aussi dans les mots ?
    sans_o : le repère qui manquait à apres_n_ou_l, c'est-à-dire la part des mêmes mots sans o après toute autre fin que n et l.
14. autres_decoupages, sans_mots_coupes, apres_ligne_courte : trois objections. L'ordre des signes tient-il si l'on découpe
    autrement les mêmes lettres ? Le raccord tient-il sans les couples qui, réunis, forment un mot connu ? Et p, t, k, f
    ouvrent-ils encore le paragraphe quand la ligne d'avant, nettement plus courte, montre une vraie fin de paragraphe ?
    premiere_ligne_de_page : même question là où le transcripteur n'a rien eu à choisir, la première ligne de chaque page.
15. epreuve_a_venir : combien de répétitions le hasard donnerait-il si l'on comparait, d'une ligne à la suivante, les mots qui
    suivent un dessin ? Le nombre observé n'est PAS calculé : l'épreuve reste à annoncer d'avance.
16. suites_dans_le_mot : a juste avant une suite de i, n juste après ; e et ch après p ou f, et après k ou t.
    debut_des_legendes : par quel signe commence un mot écrit seul à côté d'un dessin, contre les paragraphes de la même page ?
    Et la table des autres mains retrouve-t-elle la légende parmi les mots de la page ? Témoin : mots redistribués dans la page.
    dans_les_cercles : q et o au début des mots écrits en cercle, contre les paragraphes de la même main.
    lignes_pleines : m et g ferment-ils plus souvent les lignes qui ont plus de mots, ou plus de signes, que la médiane de leur page ?
17. avec_les_seuls_signes : les épreuves 4 et 5 quand la table des autres mains ne distingue plus que les signes de la règle et les
    autres. hautes_du_dernier_cahier : le repère qui manquait à l'étude 146, la part de p et f dans les lignes ordinaires de ses pages.
"""
import json, math, os, random, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import regles as R          # noqa: E402
import comparer as C        # noqa: E402

MAINS = "123"
AJOUT = {"d", "y", "s", "t"}
E_MIN, FORT, FAIBLE = 20, 1.25, 0.80      # effectif attendu minimal, seuils d'attraction et d'évitement
CASES = (("q", "s", "d"), ("o", "y"), ("l", "r"), ("t", "k", "p", "f"), ("ch", "sh"), ("cth", "ckh", "cph", "cfh"),
         ("e", "ee", "eee"), ("s", "d"), ("o", "a"), ("i", "ii", "iii"), ("d", "l", "r", "m", "n"), ("y",))
GROUPE = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")
LEGENDES = {"La", "Lc", "Lf", "Ln", "Lp", "Ls", "Lt", "Lz"}     # légendes placées près d'un élément dessiné (IVTFF_format.txt)
CERCLES = {"Cc", "Ca"}                                          # textes écrits en cercle
DECOUPAGES = {"lettres une à une": re.compile(r"[a-z]|[*?]"),
              "suites de i et de e en un signe": re.compile(r"cth|ckh|cph|cfh|ch|sh|i+[nrlm]|e+|[a-z]|[*?]"),
              "qo, ol, dy, ain et semblables en un signe": re.compile(r"qo|cth|ckh|cph|cfh|ch|sh|a?i+[nrlm]|[ao][lrmn]|dy|e+|[a-z]|[*?]")}


def raccords(lignes):
    """(fin, début) -> [vus, attendus] ; attendus calculés page par page."""
    pages = defaultdict(list)
    for L, _, a, b in R.jonctions(lignes):
        pages[L["page"]].append((a, b))
    t = defaultdict(lambda: [0, 0.0])
    for p in pages.values():
        f, g, n = Counter(a for a, _ in p), Counter(b for _, b in p), len(p)
        for a, b in p:
            t[a, b][0] += 1
        for a in f:
            for b in g:
                t[a, b][1] += f[a] * g[b] / n
    return t


def communs(par_texte):
    """Raccords de même sens et assez forts dans les six comptes (3 mains x 2 transcriptions)."""
    sortie = []
    cles = set.intersection(*(set(t) for t in par_texte.values()))
    for c in sorted(cles):
        if any(t[c][1] < E_MIN for t in par_texte.values()):
            continue
        q = {k: t[c][0] / t[c][1] for k, t in par_texte.items()}
        sens = "attire" if min(q.values()) >= FORT else "évite" if max(q.values()) <= FAIBLE else None
        if sens:
            sortie.append({"fin": c[0], "debut": c[1], "sens": sens, "min": round(min(q.values()), 2), "max": round(max(q.values()), 2),
                           "vus": {k: t[c][0] for k, t in par_texte.items()}, "attendus": {k: round(t[c][1], 1) for k, t in par_texte.items()}})
    assez = sum(all(t[c][1] >= E_MIN for t in par_texte.values()) for c in cles)
    return {"raccords_assez_frequents": assez, "communs": sortie}


def opposes(par_texte):
    """Raccords assez fréquents dans les six comptes qu'une main attire et qu'une autre évite, chacune dans ZL et dans IT."""
    sortie = []
    for c in sorted(set.intersection(*(set(t) for t in par_texte.values()))):
        if all(t[c][1] >= E_MIN for t in par_texte.values()):
            q = {h: [par_texte[f"{n} {h}"][c][0] / par_texte[f"{n} {h}"][c][1] for n in R.FICHIERS] for h in MAINS}
            attirent, evitent = [h for h in MAINS if min(q[h]) >= FORT], [h for h in MAINS if max(q[h]) <= FAIBLE]
            if attirent and evitent:
                sortie.append({"fin": c[0], "debut": c[1], "attire": attirent, "evite": evitent,
                               "rapports": {f"{n} {h}": round(q[h][i], 2) for i, n in enumerate(R.FICHIERS) for h in MAINS}})
    return sortie


def suite_lk(lignes):
    """Espaces notés douteux entre une fin en l et un début en k, contre tous les espaces, puis part des l non finaux suivis de k
    dans le mot : [cas, sur]."""
    esp = Counter((sep, a == "l" and b == "k") for sep in ".," for _, _, a, b in R.jonctions(lignes, sep))
    paires = [(w[i], w[i + 1]) for L in lignes for w in L["mots"] for i in range(len(w) - 1)]
    return {"espaces douteux entre l et k": [esp[",", True], esp[".", True] + esp[",", True]],
            "espaces douteux en tout": [esp[",", True] + esp[",", False], sum(esp.values())],
            "lk dans un mot": [sum(x == ("l", "k") for x in paires), sum(a == "l" for a, _ in paires)]}


def bords(lignes):
    """Part de chaque signe au bord, contre sa part à l'intérieur des mêmes lignes."""
    d = {k: Counter() for k in ("debut_ligne", "debut_paragraphe", "debut_interieur", "fin_ligne", "fin_interieur")}
    for L in lignes:
        a, z = L["mots"][0][0], L["mots"][-1][-1]
        if L["debut_net"] and a not in R.DOUTEUX:
            d["debut_paragraphe" if L["debut"] else "debut_ligne"][a] += 1
        if L["retour"] and L["fin_nette"] and z not in R.DOUTEUX:
            d["fin_ligne"][z] += 1
        for w in L["mots"][1:-1]:
            if w[0] not in R.DOUTEUX:
                d["debut_interieur"][w[0]] += 1
            if w[-1] not in R.DOUTEUX:
                d["fin_interieur"][w[-1]] += 1
    r = {}
    for k, ref in (("debut_ligne", "debut_interieur"), ("debut_paragraphe", "debut_interieur"), ("fin_ligne", "fin_interieur")):
        n, m = sum(d[k].values()), sum(d[ref].values())
        r[k] = {s: [round(d[k][s] / n, 4), round(d[ref][s] / m, 4)] for s in sorted(set(d[k]) | set(d[ref])) if d[k][s] / n >= 0.02 or d[ref][s] / m >= 0.02}
    return r


def couples_nouveaux(lignes, h):
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    autres = [L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]
    connus = {(L["mots"][i], L["mots"][i + 1]) for L, i, _, _ in R.jonctions(autres)}
    t = R.table_jonction(autres)
    tous = list(R.jonctions(G))
    neufs = [x for x in tous if (x[0]["mots"][x[1]], x[0]["mots"][x[1] + 1]) not in connus]
    b = R.bilan(R.deux_choix(neufs, t), R.part, R.GRAINE, ("cas", "sur"))
    return dict(b, raccords=len(tous), jamais_vus_ailleurs=len(neufs))


def premiers_signes(lignes):
    """(page, rang de la ligne, premier signe d'une ligne, premier signe de la suivante), premières lignes de paragraphe exclues."""
    for k, (A, B) in enumerate(zip(lignes, lignes[1:])):
        if A["retour"] and not A["debut"] and A["debut_net"] and B["debut_net"]:
            a, b = A["mots"][0][0], B["mots"][0][0]
            if a not in R.DOUTEUX and b not in R.DOUTEUX:
                yield A, k, a, b


def lignes_de_suite(lignes, h, sans_egalite, egalite_seule=False):
    """Le premier signe d'une ligne aide-t-il à prévoir celui de la suivante, avec une table des AUTRES mains ?
    Deux couples de la même page, sans ligne commune. `sans_egalite` écarte tout essai où l'un des quatre
    rapprochements, vrai ou échangé, met deux fois le même signe : on ne teste plus le seul évitement.
    `egalite_seule`, au contraire : la table ne sait plus que « même signe » ou « signe différent »."""
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    autres = [L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]
    c, f, g = Counter(), Counter(), Counter()
    for _, _, a, b in premiers_signes(autres):
        if not (sans_egalite and a == b):
            c[a, b] += 1; f[a] += 1; g[b] += 1
    t = (c, f, g, sum(f.values()))
    note = lambda x, y: R.note(t, x, y)
    if egalite_seule:
        vus, attendus = sum(n for (x, y), n in c.items() if x == y), sum(f[x] * g[x] for x in f) / t[3]
        bits = [math.log2((t[3] - vus + 1) / (t[3] - attendus + 1)), math.log2((vus + 1) / (attendus + 1))]
        note = lambda x, y: bits[x == y]
    d, attente = defaultdict(lambda: [0, 0]), {}
    for L, k, a, b in premiers_signes(G):
        if sans_egalite and a == b:
            continue
        q = attente.get(L["page"])
        if q is None or q[0] + 1 == k:                    # ligne commune aux deux couples : on garde le premier, on attend
            attente[L["page"]] = q or (k, a, b)
            continue
        if sans_egalite and (q[1] == b or a == q[2]):
            continue
        del attente[L["page"]]
        s = note(q[1], q[2]) + note(a, b) - note(q[1], b) - note(a, q[2])
        x = d[L["feuille"]]; x[1] += 1; x[0] += 1 if s > 1e-12 else 0 if s < -1e-12 else 0.5
    return dict(R.bilan(d, R.part, R.GRAINE, ("cas", "sur")), appris_sur=t[3])


def au_bord(lignes, h, ou, meme_longueur=False):
    """On cache lequel des mots est au bord. La table des AUTRES mains le retrouve-t-elle ? 1/2 = hasard.
    debut_ligne, fin_ligne : le mot du bord contre chaque mot intérieur de la même ligne.
    debut_paragraphe : le premier mot du paragraphe contre le premier mot de chaque autre ligne de la page.
    apres_dessin : le mot qui suit un dessin contre les mots intérieurs, avec la table des DÉBUTS DE LIGNE."""
    bout = -1 if ou == "fin_ligne" else 0

    def cas(source, ou=ou):
        if ou == "apres_dessin":
            for L in source:
                if not L["debut"]:
                    reste = [w for i, w in enumerate(L["mots"][1:-1]) if L["seps"][i] != "|"]
                    for i, sep in enumerate(L["seps"]):
                        if sep == "|":
                            yield L["feuille"], L["mots"][i + 1], reste
        elif ou == "debut_paragraphe":
            pages = defaultdict(lambda: ([], []))
            for L in source:
                if L["debut_net"]:
                    pages[L["page"], L["feuille"]][0 if L["debut"] else 1].append(L["mots"][0])
            for (_, f), (bord, reste) in pages.items():
                for w in bord:
                    yield f, w, reste
        else:
            for L in source:
                if L["debut"] or not (L["debut_net"] if ou == "debut_ligne" else L["retour"] and L["fin_nette"]):
                    continue
                yield L["feuille"], L["mots"][bout], L["mots"][1:-1]
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    autres = [L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]
    bord, dedans = Counter(), Counter()
    for _, w, reste in cas(autres, "debut_ligne" if ou == "apres_dessin" else ou):
        bord[w[bout]] += 1
        dedans.update(x[bout] for x in reste)
    nb, nd = sum(bord.values()), sum(dedans.values())
    note = lambda x: ((bord[x] + 0.5) / (nb + 1)) / ((dedans[x] + 0.5) / (nd + 1))
    d = defaultdict(lambda: [0, 0])
    for f, w, reste in cas(G):
        reste = [x for x in reste if x[bout] not in R.DOUTEUX and (not meme_longueur or len(x) == len(w))]
        if w[bout] in R.DOUTEUX or not reste:
            continue
        v = note(w[bout])
        d[f][1] += 1
        d[f][0] += sum(1 if v > note(x[bout]) else 0.5 if v == note(x[bout]) else 0 for x in reste) / len(reste)
    # multiples de 2^-20 : les sommes sont exactes, donc identiques quelle que soit la version de Python
    d = {f: [round(a * 2 ** 20) / 2 ** 20, n] for f, (a, n) in d.items()}
    return R.bilan(d, R.part, R.GRAINE, ("cas", "sur"))


def paragraphe_retrouve(lignes, h, quoi):
    """Même épreuve pour les règles du paragraphe, avec la table des AUTRES mains. 1/2 = hasard.
    premiere_ligne : la première ligne d'un paragraphe contre chaque autre ligne de la page. Le premier mot est retiré. Le
                     score d'une ligne est la moyenne, sur ses mots, des rapports en bits des signes présents.
    premiere_ligne_pf : la même chose, avec p, f, cph et cfh pour seuls signes.
    dernier_mot : le dernier mot du paragraphe contre les derniers mots des lignes qui continuent, par le signe final."""
    def cas(source):
        pages = defaultdict(lambda: ([], []))
        for L in source:
            if quoi.startswith("premiere_ligne"):
                mots = [set(w) & {"p", "f", "cph", "cfh"} if quoi.endswith("_pf") else set(w) for w in L["mots"][1:] if not R.DOUTEUX & set(w)]
                if mots:
                    pages[L["page"], L["feuille"]][0 if L["debut"] else 1].append(mots)
            elif L["fin_nette"] and (L["fin"] or L["retour"]) and L["mots"][-1][-1] not in R.DOUTEUX:
                pages[L["page"], L["feuille"]][0 if L["fin"] else 1].append([{L["mots"][-1][-1]}])
        return pages
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    A, B, na, nb = Counter(), Counter(), 0, 0
    for visees, reste in cas([L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]).values():
        for x in visees:
            na += len(x); A.update(z for w in x for z in w)
        for x in reste:
            nb += len(x); B.update(z for w in x for z in w)
    bits = lambda z: math.log2(((A[z] + 0.5) / (na + 1)) / ((B[z] + 0.5) / (nb + 1)))
    score = lambda x: round(sum(bits(z) for w in x for z in sorted(w)) / len(x), 9)
    d = defaultdict(lambda: [0, 0])
    for (_, f), (visees, reste) in cas(G).items():
        notes = [score(x) for x in reste]
        for x in visees if notes else ():
            v = score(x)
            d[f][1] += 1; d[f][0] += sum(1 if v > n else 0.5 if v == n else 0 for n in notes) / len(notes)
    return R.bilan({f: [round(a * 2 ** 20) / 2 ** 20, n] for f, (a, n) in d.items()}, R.part, R.GRAINE, ("cas", "sur"))


def hautes_en_premiere_ligne(lignes):
    """p et f remplacent-ils t et k dans la première ligne, ou s'y ajoutent-ils ? Part des mots répondant à chaque condition,
    première ligne moins autres lignes de la MÊME page, premier mot de chaque ligne exclu. Poids ab/(a+b) par page.
    Ici « ch » vaut pour ch ou sh, et « devant » veut dire juste devant."""
    P, F, T, K, CH = {"p", "cph"}, {"f", "cfh"}, {"t", "cth"}, {"k", "ckh"}, {"ch", "sh"}
    PF, KT = {"p", "f"}, {"k", "t"}

    def devant(w, ens, suite):
        return any(s in ens and w[i + 1] in suite for i, s in enumerate(w[:-1]))

    def seul(w, ens):
        return bool(ens & set(w)) and not devant(w, ens, CH)
    conditions = {
        "p": lambda w: P & set(w), "f": lambda w: F & set(w), "t": lambda w: T & set(w), "k": lambda w: K & set(w),
        "p ou t": lambda w: (P | T) & set(w), "f ou k": lambda w: (F | K) & set(w), "une lettre haute": lambda w: (P | F | T | K) & set(w),
        "p ou f devant ch": lambda w: devant(w, PF, CH), "k ou t devant ch": lambda w: devant(w, KT, CH),
        "ch sans p, f, k ni t devant": lambda w: CH & set(w) and not devant(w, PF | KT, CH),
        "p ou f, sans ch après": lambda w: seul(w, PF), "k ou t, sans ch après": lambda w: seul(w, KT), "p, f, k ou t, sans ch après": lambda w: seul(w, PF | KT),
        "k, sans ch après": lambda w: seul(w, {"k"}), "t, sans ch après": lambda w: seul(w, {"t"}),
        "cph ou cfh": lambda w: {"cph", "cfh"} & set(w), "ckh ou cth": lambda w: {"ckh", "cth"} & set(w), "une forme traversée": lambda w: {"cph", "cfh", "ckh", "cth"} & set(w),
        "ke": lambda w: devant(w, {"k"}, {"e"}), "k devant ni e ni ch": lambda w: any(s == "k" and (w + ("",))[i + 1] not in CH | {"e"} for i, s in enumerate(w)),
        "te": lambda w: devant(w, {"t"}, {"e"}), "t sans compter cth": lambda w: "t" in w, "k sans compter ckh": lambda w: "k" in w}
    pages = defaultdict(lambda: ([], []))
    for L in lignes:
        pages[L["page"], L["feuille"]][0 if L["debut"] else 1].extend(tuple(w) for w in L["mots"][1:] if not R.DOUTEUX & set(w))
    sortie = {}
    for nom, vrai in conditions.items():
        d = defaultdict(lambda: [0.0, 0.0])
        for (_, f), (un, reste) in pages.items():
            a, b = len(un), len(reste)
            if a and b:
                poids = a * b / (a + b)
                d[f][0] += poids * (sum(bool(vrai(w)) for w in un) / a - sum(bool(vrai(w)) for w in reste) / b)
                d[f][1] += poids
        d = {f: [round(x * 2 ** 20) / 2 ** 20 for x in v] for f, v in d.items()}
        b = R.bilan(d, R.part, R.GRAINE, ("somme", "poids"))
        sortie[nom] = {k: b[k] for k in ("effet", "ic95", "feuilles") if k in b}
    return sortie


def autour_des_dessins(lignes):
    """Lignes ordinaires coupées par un dessin : [cas, sur] pour le mot qui suit, le mot qui précède et leurs repères."""
    HAUTS, DYS, MG = {"k", "t", "p", "f"}, {"d", "y", "s"}, {"m", "g"}
    t = defaultdict(lambda: [0, 0])

    def compter(cle, signe, ens):
        if signe not in R.DOUTEUX:
            t[cle][1] += 1; t[cle][0] += signe in ens
    for L in lignes:
        if L["debut"]:
            continue
        for i, w in enumerate(L["mots"]):
            avant = L["seps"][i - 1] if i else None
            apres = L["seps"][i] if i < len(L["seps"]) else None
            ou = ("debut_de_ligne" if L["debut_net"] else None) if i == 0 else "apres_un_dessin" if avant == "|" else "interieur" if apres else None
            if ou:
                compter(f"ktpf {ou}", w[0], HAUTS); compter(f"dys {ou}", w[0], DYS); compter(f"q {ou}", w[0], {"q"})
            ou = ("fin_de_ligne" if L["retour"] and L["fin_nette"] else None) if apres is None else "avant_un_dessin" if apres == "|" else "interieur" if i else None
            if ou:
                compter(f"mg {ou}", w[-1], MG)
    return dict(sorted(t.items()))


def dernier_mot(lignes):
    """Dernier mot moins mots intérieurs, quand le paragraphe continue : en signes (ch = 1) ou en lettres EVA (ch = 2),
    avec ou sans les lignes coupées par un dessin. Lignes ordinaires d'au moins quatre mots."""
    r = {}
    for nom, taille in (("signes", len), ("lettres_eva", lambda w: sum(map(len, w)))):
        for dessins in (True, False):
            x = [0, 0, 0, 0]
            for L in lignes:
                if (L["debut"] or not L["retour"] or not L["fin_nette"] or len(L["mots"]) < 4 or R.DOUTEUX & set(L["mots"][-1])
                        or (not dessins and "|" in L["seps"])):
                    continue
                x[0] += taille(L["mots"][-1]); x[1] += 1
                for w in L["mots"][1:-1]:
                    if not R.DOUTEUX & set(w):
                        x[2] += taille(w); x[3] += 1
            r[f"{nom}{'' if dessins else ', sans dessin'}"] = {"lignes": x[1], "ecart": round(x[0] / x[1] - x[2] / x[3], 3)}
    return r


def evitement(lignes, tirages=999):
    """Même premier signe sur deux lignes de suite, comme regles.meme_debut, avec la part des tirages où l'on remet les
    lignes de chaque paragraphe dans un ordre quelconque et où l'on trouve aussi peu de répétitions."""
    suites, s = [], []
    for L in lignes + [None]:
        if L is None or not L["suite"] or L["debut"] or not L["debut_net"] or L["mots"][0][0] in R.DOUTEUX:
            if len(s) > 1:
                suites.append(s)
            s = []
        if L is not None and not L["debut"] and L["debut_net"] and L["mots"][0][0] not in R.DOUTEUX:
            s.append(L["mots"][0][0])
    egaux = lambda: sum(a == b for s in suites for a, b in zip(s, s[1:]))
    vus, alea, bas = egaux(), random.Random(R.GRAINE), 0
    attendus = sum(sum(k * (k - 1) for k in Counter(s).values()) / len(s) for s in suites)
    for _ in range(tirages):
        for s in suites:
            alea.shuffle(s)
        bas += egaux() <= vus
    return {"vus": vus, "attendus": round(attendus, 2), "rapport": round(vus / attendus, 3), "p": round((bas + 1) / (tirages + 1), 3)}


def fins_voisines(lignes):
    """Deux mots voisins différents qui finissent par les mêmes signes : vus sur attendus si les mots de droite étaient
    redistribués dans la page, entre les places de même sorte (dans la ligne, ou au retour à la ligne)."""
    dans = [(L, L["mots"][i], L["mots"][i + 1]) for L, i, _, _ in R.jonctions(lignes)]
    retour = [(A, A["mots"][-1], B["mots"][0]) for A, B in zip(lignes, lignes[1:]) if B["suite"] and A["fin_nette"] and B["debut_net"]]
    sortie = {}
    for ou, couples in (("dans la ligne", dans), ("au retour", retour)):
        for n in (1, 2):
            pages, d = defaultdict(list), defaultdict(lambda: [0, 0.0])
            for L, a, b in couples:
                if min(len(a), len(b)) >= n and not R.DOUTEUX & (set(a) | set(b)):
                    pages[L["page"], L["feuille"]].append((a, b))
            for (_, f), v in pages.items():
                A, B = Counter(a for a, _ in v), Counter(b for _, b in v)
                fa, fb = Counter(a[-n:] for a, _ in v), Counter(b[-n:] for _, b in v)
                d[f][0] += sum(a != b and a[-n:] == b[-n:] for a, b in v)
                d[f][1] += (sum(fa[k] * fb[k] for k in fa) - sum(A[w] * B[w] for w in A)) / len(v)
            sortie[f"{ou}, {n} signe{'s' if n > 1 else ''}"] = R.bilan({f: [x, round(y * 2 ** 20) / 2 ** 20] for f, (x, y) in d.items()}, R.part, R.GRAINE, ("vus", "attendus"))
    return sortie


def apres_n_ou_l(lignes):
    """Mots dont le reste, une fois o ou qo retiré, commence par k, t ou l et compte au moins deux signes (définition déjà
    publiée dans la fiche 25 du dépôt) : [avec o ou qo, tous] selon que le mot d'avant finit par n ou par l. Espaces sûrs
    seulement, puis avec les espaces douteux, comme dans la fiche."""
    sortie = {}
    for nom, seps in (("espaces sûrs", "."), ("avec espaces douteux", ".,")):
        t = {"n": [0, 0], "l": [0, 0]}
        for L, i, a, _ in (c for sep in seps for c in R.jonctions(lignes, sep)):
            w = L["mots"][i + 1]
            k = 2 if w[:2] == ("q", "o") else 1 if w[0] == "o" else 0
            if a in t and len(w) >= k + 2 and w[k] in {"k", "t", "l"}:
                t[a][1] += 1; t[a][0] += k > 0
        sortie[nom] = {f"après {a}": v for a, v in t.items()}
    return sortie


def sans_o(lignes):
    """Les mots de apres_n_ou_l, espaces sûrs : part écrite sans o ni qo selon la fin du mot d'avant (n, l, ou toute autre), puis
    écart en points entre l et les autres fins, avec un intervalle sur les feuilles."""
    t, d = {"n": [0, 0], "l": [0, 0], "autre": [0, 0]}, defaultdict(lambda: [0, 0, 0, 0])
    for L, i, a, _ in R.jonctions(lignes):
        w = L["mots"][i + 1]
        k = 2 if w[:2] == ("q", "o") else 1 if w[0] == "o" else 0
        if len(w) >= k + 2 and w[k] in {"k", "t", "l"}:
            x = t[a if a in t else "autre"]; x[0] += k == 0; x[1] += 1
            if a != "n":
                y, j = d[L["feuille"]], 0 if a == "l" else 2
                y[j] += k == 0; y[j + 1] += 1
    b = R.bilan(d, R.ecart, R.GRAINE, ("cas", "sur", "cas_repere", "sur_repere"))
    return {**{f"après {a}": [x, n, round(100 * x / n, 1)] for a, (x, n) in t.items()},
            "l moins autre": {"points": round(100 * b["effet"], 1), "ic95": b["ic95"] and [round(100 * v, 1) for v in b["ic95"]]}}


def apres_n_ou_l_procede(tache):
    """Le même compte, espaces sûrs, dans un texte du procédé de copie (étude 79, version 4) : comptes et écart en points."""
    t = apres_n_ou_l(C.procede(*tache))["espaces sûrs"]
    (a, b), (c, d) = t["après n"], t["après l"]
    return tache[0], [a, b, c, d, round(100 * (a / b - c / d), 2)]


def procedes_n_l():
    taches, t = [(g, s) for g in "AB" for s in C.GRAINES], {"A": [], "B": []}
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for g, v in p.imap(apres_n_ou_l_procede, taches):
            t[g].append(v)
    return {g: {"tirages": len(v), "cas après n, minimum": min(x[1] for x in v), "cas après l, minimum": min(x[3] for x in v),
                "écart en points": dict(zip(("min", "mediane", "max"), (min(e), sorted(e)[len(e) // 2], max(e))))}
            for g, v in t.items() for e in [[x[4] for x in v]]}


def texte_continu(lignes, h, essais=40):
    """Le texte était-il continu, puis coupé en lignes et marqué d'un signe au début ? Si oui, retirer ce signe devrait
    faire réapparaître le raccord avec la fin de la ligne précédente. Un premier signe d, y, s ou t est retiré quand le
    reste du mot existe à l'intérieur des lignes des AUTRES mains.
    Témoin positif : un raccord pris au hasard dans la ligne, traité comme une fausse coupure (signe ajouté devant le
    second mot et finale m, aussi souvent que dans le manuscrit), puis passé dans la même épreuve."""
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    autres = [L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]
    t, connus = R.table_jonction(autres), {w for L in autres for w in L["mots"][1:-1]}
    ajoute = lambda w: w[0] in AJOUT and len(w) > 1 and w[1:] in connus
    vrais, marques, finales, sources = [], [], 0, []
    for A, B in zip(lignes, lignes[1:]):
        if not (R.dans(A, h) and A["retour"] and A["fin_nette"] and B["debut_net"]):
            continue
        a, w = A["mots"][-1][-1], B["mots"][0]
        if a in R.DOUTEUX or R.DOUTEUX & set(w):
            continue
        vrais.append((A, len(A["mots"]) - 1, a, w)); sources.append(A)
        finales += a in ("m", "g")
        marques.append(w[0] if ajoute(w) else None)
    epreuve = lambda c, retire: R.deux_choix([(L, i, a, w[1] if retire and ajoute(w) else w[0]) for L, i, a, w in c], t)
    alea, temoins = random.Random(R.GRAINE), []
    for _ in range(essais):
        c = []
        for L in sources:
            j = [i for i, s in enumerate(L["seps"]) if s == "." and not R.DOUTEUX & (set(L["mots"][i]) | set(L["mots"][i + 1]))]
            if not j:
                continue
            i = alea.choice(j)
            m = alea.choice(marques)
            a = "m" if alea.random() < finales / len(vrais) else L["mots"][i][-1]
            c.append((L, i, a, ((m,) if m else ()) + L["mots"][i + 1]))
        d = epreuve(c, True)
        temoins.append(sum(x[0] for x in d.values()) / sum(x[1] for x in d.values()))
    temoins.sort()
    return {"retours": len(vrais), "signes_retires": sum(m is not None for m in marques),
            "tel_quel": R.bilan(epreuve(vrais, False), R.part, R.GRAINE, ("cas", "sur")),
            "signe_retire": R.bilan(epreuve(vrais, True), R.part, R.GRAINE, ("cas", "sur")),
            "temoin_positif": {"essais": essais, "min": round(temoins[0], 4), "mediane": round(temoins[essais // 2], 4), "max": round(temoins[-1], 4)}}


def macer():
    """Poème latin déjà présent dans le dépôt : une ligne = un vers, une page = une notice, un signe = une lettre."""
    C.charger_procede()
    from commun import normaliser
    notices = {}
    with open(os.path.join(R.RACINE, "research/2026-11-18-opcheor-paralleles/latin/vers.tsv"), encoding="utf-8") as f:
        next(f)
        for x in f:
            c = x.rstrip("\n").split("\t")
            mots = [tuple(w) for w in map(normaliser, c[6].split()) if w]
            if mots:
                notices.setdefault(c[0].zfill(2), []).append(mots)
    return C.assembler([(f"m{k}", f"m{k}", [(i == 0, m) for i, m in enumerate(v)]) for k, v in notices.items() if len(v) > 1])


def poeme():
    lignes = macer()
    c = C.comptes(lignes)
    garde = ("raccord_dans_la_ligne", "raccord_au_retour", "meme_debut_deux_lignes", "premier_mot_longueur", "dernier_mot_longueur")
    return {"vers": len(lignes), "mots": sum(len(L["mots"]) for L in lignes), "notices": len({L["page"] for L in lignes}),
            **{m: {k: v for k, v in R.bilan(c[m][0], c[m][1], R.GRAINE, ("n0", "n1", "n2", "n3")).items() if k in ("effet", "ic95")} for m in garde}}


def melanger_lignes(lignes, graine=R.GRAINE):
    """Témoin : premiers mots échangés entre les lignes ordinaires d'une même page et d'une même main."""
    alea, pages = random.Random(graine), defaultdict(list)
    for L in lignes:
        if not L["debut"] and L["debut_net"]:
            pages[L["page"], L["main"]].append(L["mots"][0])
    for p in pages.values():
        alea.shuffle(p)
    return [dict(L, mots=[pages[L["page"], L["main"]].pop()] + L["mots"][1:]) if not L["debut"] and L["debut_net"] else L for L in lignes]


def dans_la_grille(mot):
    """Le mot se lit-il en un seul passage de la grille ?"""
    s, k = GROUPE.findall(mot), 0
    for x in s:
        while k < len(CASES) and x not in CASES[k]:
            k += 1
        if k == len(CASES):
            return False
        k += 1
    return True


def grille(lignes, graine=R.GRAINE):
    """Part des mots lus en un passage ; témoin : les mêmes mots, signes mélangés."""
    alea, d, t = random.Random(graine), defaultdict(lambda: [0, 0]), [0, 0]
    for L in lignes:
        for w in L["mots"]:
            if R.DOUTEUX & set(w):
                continue
            x = d[L["feuille"]]; x[1] += 1; x[0] += dans_la_grille("".join(w))
            m = list(w); alea.shuffle(m); t[1] += 1; t[0] += dans_la_grille("".join(m))
    return dict(R.bilan(d, R.part, graine, ("cas", "sur")), signes_melanges=round(t[0] / t[1], 4))


def mot_signes_melanges(lignes, h):
    """Mêmes mesures que regles.py à l'intérieur du mot, une fois les signes de chaque mot mélangés, table d'ordre comprise."""
    alea = random.Random(R.GRAINE)
    copie = [dict(L, mots=[tuple(alea.sample(tuple(w), len(w))) for w in L["mots"]]) for L in lignes]
    moi = [L for L in copie if R.dans(L, h)]
    prises = {L["feuille"] for L in moi}
    table = R.table_ordre([L for L in copie if not R.dans(L, h) and L["main"] and L["feuille"] not in prises])
    mesures = {"q_au_debut": R.place_du_signe(moi, "q", "debut"), "o_apres_q": R.signe_apres(moi, "q", "o"),
               "n_a_la_fin": R.place_du_signe(moi, "n", "fin"), "m_a_la_fin": R.place_du_signe(moi, "m", "fin"),
               "ordre_des_signes": R.ordre(moi, table)}
    return {k: R.bilan(d, R.part, R.GRAINE, ("cas", "sur"))["effet"] for k, d in mesures.items()}


def ailleurs(lignes, h):
    """Lignes d'une main, puis lignes des autres mains sans feuille commune avec elle."""
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    return G, [L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]


def autres_decoupages(lignes, h):
    """L'ordre des signes de regles.py, avec trois autres façons de découper les mêmes mots en signes."""
    sortie = {}
    for nom, motif in DECOUPAGES.items():
        G, autres = ailleurs([dict(L, mots=[tuple(motif.findall("".join(w))) for w in L["mots"]]) for L in lignes], h)
        b = R.bilan(R.ordre(G, R.table_ordre(autres)), R.part, R.GRAINE, ("cas", "sur"))
        sortie[nom] = {k: b[k] for k in ("effet", "ic95")}
    return sortie


def sans_mots_coupes(lignes, h):
    """Le raccord de regles.py sans les couples dont les deux mots réunis forment un mot présent dans la transcription, ni dans
    la table des autres mains, ni dans l'épreuve."""
    connus = {tuple(w) for L in lignes for w in L["mots"]}
    garde = lambda c: [x for x in c if tuple(x[0]["mots"][x[1]]) + tuple(x[0]["mots"][x[1] + 1]) not in connus]
    G, autres = ailleurs(lignes, h)
    c, f, g = Counter(), Counter(), Counter()
    for _, _, a, b in garde(R.jonctions(autres)):
        c[a, b] += 1; f[a] += 1; g[b] += 1
    tous = list(R.jonctions(G))
    nets = garde(tous)
    b = R.bilan(R.deux_choix(nets, (c, f, g, sum(f.values()))), R.part, R.GRAINE, ("cas", "sur"))
    return dict(b, raccords=len(tous), gardes=len(nets))


def apres_ligne_courte(lignes, seuil=0.8):
    """Le transcripteur décide où commence un paragraphe, peut-être à cause de la grande lettre. On ne garde que les paragraphes
    dont la ligne d'avant, sur la même page, fait moins de `seuil` fois la largeur médiane des lignes qui continuent (lettres et
    espaces, au moins quatre lignes) : part ouverte par p, t, k ou f."""
    largeur = lambda L: sum(len("".join(w)) for w in L["mots"]) + len(L["mots"]) - 1
    pages, d = defaultdict(list), defaultdict(lambda: [0, 0])
    for L in lignes:
        pages[L["page"]].append(L)
    for v in pages.values():
        ref = sorted(largeur(L) for L in v if L["retour"])
        if len(ref) >= 4:
            mediane = (ref[(len(ref) - 1) // 2] + ref[len(ref) // 2]) / 2
            for A, B in zip(v, v[1:]):
                a = B["mots"][0][0]
                if B["debut"] and B["debut_net"] and a not in R.DOUTEUX and largeur(A) < seuil * mediane:
                    x = d[B["feuille"]]; x[1] += 1; x[0] += a in {"p", "t", "k", "f"}
    return R.bilan(d, R.part, R.GRAINE, ("cas", "sur"))


def premiere_ligne_de_page(lignes):
    """Part des pages dont la première ligne de texte courant s'ouvre par p, t, k ou f, sans regarder les marques de paragraphe."""
    vues, d = set(), defaultdict(lambda: [0, 0])
    for L in lignes:
        if L["page"] not in vues:
            vues.add(L["page"])
            a = L["mots"][0][0]
            if a not in R.DOUTEUX:
                x = d[L["feuille"]]; x[1] += 1; x[0] += a in {"p", "t", "k", "f"}
    return R.bilan(d, R.part, R.GRAINE, ("cas", "sur"))


def compte_des_suites(lignes):
    """Part des suites de i précédées de a, suivies de n ; part de e, puis de ch ou sh, juste après p ou f et après k ou t ;
    part de e après les formes traversées ; part d'un second e après ke ou te. Mots sans signe illisible. « première ligne » : la première ligne des paragraphes seulement.
    « mots en pch, en kech » : part des mots où p ou f précède ch ou sh, puis où ke ou te le précède (premier mot de ligne exclu)."""
    d = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for L in lignes:
        for rang, w in enumerate(L["mots"]):
            if R.DOUTEUX & set(w):
                continue
            if rang:
                ou = ", première ligne" if L["debut"] else ", autres lignes"
                for nom, oui in (("mots en pch", any(a in {"p", "f"} and b in {"ch", "sh"} for a, b in zip(w, w[1:]))),
                                 ("mots en kech", any(a in {"k", "t"} and b == "e" and c in {"ch", "sh"} for a, b, c in zip(w, w[1:], w[2:])))):
                    x = d[nom + ou][L["feuille"]]; x[0] += oui; x[1] += 1
            for i, s in enumerate(w):
                avant, apres = w[i - 1] if i else None, w[i + 1] if i + 1 < len(w) else None
                cas = []
                if s == "i" and avant != "i":
                    cas.append(("a avant i", avant == "a"))
                if s == "i" and apres != "i":
                    cas.append(("n après i", apres == "n"))
                if s in {"p", "f", "k", "t"}:
                    nom = "p ou f" if s in {"p", "f"} else "k ou t"
                    cas += [("e après " + nom, apres == "e"), ("ch ou sh après " + nom, apres in {"ch", "sh"})]
                    if L["debut"]:
                        cas.append(("e après " + nom + ", première ligne", apres == "e"))
                if s in {"cph", "cfh", "ckh", "cth"}:
                    cas.append(("e après " + ("cph ou cfh" if s in {"cph", "cfh"} else "ckh ou cth"), apres == "e"))
                if s == "e" and avant in {"k", "t"}:
                    cas.append(("second e après ke ou te", apres == "e"))
                for nom, oui in cas:
                    x = d[nom][L["feuille"]]; x[0] += oui; x[1] += 1
    return d


def suites_dans_le_mot(lignes):
    return {nom: R.bilan(v, R.part, R.GRAINE, ("cas", "sur")) for nom, v in sorted(compte_des_suites(lignes).items())}


def suites_au_hasard(lignes, tirages=20):
    """Témoin : les mêmes parts quand les signes de chaque mot sont tirés dans un ordre quelconque, en moyenne sur vingt tirages."""
    alea, v = random.Random(R.GRAINE), defaultdict(list)
    for _ in range(tirages):
        for nom, d in compte_des_suites([dict(L, mots=[tuple(alea.sample(tuple(w), len(w))) for w in L["mots"]]) for L in lignes]).items():
            v[nom].append(R.part([sum(x[i] for x in d.values()) for i in (0, 1)]))
    return {nom: round(sum(x) / len(x), 4) for nom, x in sorted(v.items())}


def textes(nom, codes=None):
    """Autres textes de la page (légendes, cercles), ou tous les textes, lus par le même programme que les paragraphes."""
    with open(os.path.join(R.RACINE, R.FICHIERS[nom]), encoding="utf-8") as f:
        texte = f.read().splitlines()
    garde = []
    for l in texte:
        m = R.LOCUS.match(l)
        if not m:
            garde.append(l)
        elif codes is None or m.group(4) in codes:
            garde.append(l.replace(f",{m.group(3)}{m.group(4)}>", ",@P0>", 1))
    return R.lire_texte("\n".join(garde))


def comparable(w):
    return len(w) > 1 and w[0] not in R.DOUTEUX


def pres_des_dessins(nom, lignes):
    """Légendes d'un seul mot, mots des paragraphes, mots écrits en cercle : [page, feuille, main, mot]. Partout, des mots d'au moins deux
    signes au premier signe lisible. Pour les paragraphes : le mot ouvre-t-il une ligne ordinaire, ferme-t-il le paragraphe ?
    « occupées » : les feuilles pliées où une main a écrit quoi que ce soit."""
    leg = [[L["page"], L["feuille"], L["main"], L["mots"][0]] for L in textes(nom, LEGENDES) if len(L["mots"]) == 1 and comparable(L["mots"][0])]
    mots = [[L["page"], L["feuille"], L["main"], w, i == 0 and L["debut_net"] and not L["debut"], 0 < i == len(L["mots"]) - 1 and L["fin"] and L["fin_nette"]]
            for L in lignes for i, w in enumerate(L["mots"]) if comparable(w)]
    cercles = [[L["page"], L["feuille"], L["main"], w] for L in textes(nom, CERCLES) for w in L["mots"] if comparable(w)]
    occupees = defaultdict(set)
    for L in textes(nom):
        occupees[L["main"]].add(L["feuille"])
    return leg, mots, cercles, occupees


def par_page(source):
    page = defaultdict(list)
    for x in source:
        page[x[0]].append(x[3])
    return page


def legende_retrouvee(h, leg, source, contre, occupees, egale=False):
    """On cache lequel est la légende : la table des premiers signes chez les AUTRES mains la retrouve-t-elle ? 1/2 = hasard. Par feuille.
    La table est apprise hors des feuilles où la main testée a écrit quoi que ce soit."""
    page = par_page(source)
    autres = lambda s: Counter(x[3][0] for x in s if x[2] and x[2] != h and x[1] not in occupees[h])
    bord, dedans = autres(leg), autres(contre)
    nb, nd = sum(bord.values()), sum(dedans.values())
    note = {x: ((bord[x] + 0.5) / (nb + 1)) / ((dedans[x] + 0.5) / (nd + 1)) for x in {y[3][0] for y in leg + source}}
    d = defaultdict(lambda: [0, 0])
    for p, f, m, w in leg:
        reste = [note[x[0]] for x in page.get(p, ()) if not egale or len(x) == len(w)] if m == h else []
        if reste:
            v = note[w[0]]
            d[f][0] += sum(1 if v > x else 0.5 if v == x else 0 for x in reste) / len(reste); d[f][1] += 1
    return {f: [round(a * 2 ** 20) / 2 ** 20, n] for f, (a, n) in d.items()}


def debut_des_legendes(nom, lignes):
    """Les légendes d'un seul mot contre les mots des paragraphes de la page, ses débuts de ligne, ses fins de paragraphe et ses mots en cercle.
    Puis le premier mot des légendes de plusieurs mots contre les suivants, et les mots seuls qui ne sont près d'aucun dessin."""
    leg, mots, cercles, occupees = pres_des_dessins(nom, lignes)
    reperes = {"paragraphes": mots, "débuts de ligne": [x for x in mots if x[4]], "fins de paragraphe": [x for x in mots if x[5]], "cercles": cercles}
    debuts = {"o": lambda w: w[0] == "o", "q": lambda w: w[0] == "q", "o ou qo": lambda w: w[0] == "o" or tuple(w[:2]) == ("q", "o"),
              "ok ou ot": lambda w: w[0] == "o" and w[1] in {"k", "t"}}
    compte = lambda ws: {s: [sum(map(vrai, ws)), len(ws)] for s, vrai in debuts.items()}
    libres = defaultdict(list)
    for L in textes(nom, {"L0"}):
        if len(L["mots"]) == 1 and comparable(L["mots"][0]):
            libres[f"{L['page']}, main {L['main']}"].append(L["mots"][0])
    sortie = {"sans dessin proche": {p: compte(ws) for p, ws in sorted(libres.items())}}
    for h in "124":
        moi = [x for x in leg if x[2] == h]
        longues = [L["mots"] for L in textes(nom, LEGENDES) if L["main"] == h and len(L["mots"]) > 1]
        sortie[h] = compte([x[3] for x in moi])
        sortie[h]["plusieurs mots, le premier"] = compte([m[0] for m in longues if comparable(m[0])])
        sortie[h]["plusieurs mots, les suivants"] = compte([w for m in longues for w in m[1:] if comparable(w)])
        for nr, source in reperes.items():
            page = par_page(source)
            avec = [x for x in moi if x[0] in page]
            if not avec:
                continue
            for s, vrai in debuts.items():
                d, vues = defaultdict(lambda: [0, 0, 0, 0]), set()
                for p, f, _, w in avec:
                    d[f][0] += vrai(w); d[f][1] += 1
                    if p not in vues:
                        vues.add(p); d[f][2] += sum(map(vrai, page[p])); d[f][3] += len(page[p])
                b = R.bilan(d, R.ecart, R.GRAINE, ("cas", "sur", "cas_repere", "sur_repere"))
                plusieurs = [R.ecart(x) for x in d.values() if x[1] > 1]      # feuilles qui ont plus d'une légende
                b["feuilles_en_hausse"], b["feuilles_en_baisse"] = sum(x > 0 for x in plusieurs), sum(x < 0 for x in plusieurs)
                b["feuilles_de_plusieurs_legendes"] = len(plusieurs)
                sortie[h][f"{s} contre {nr}"] = b
            if nr == "fins de paragraphe":
                continue
            if nr == "paragraphes":                         # la table ne sait plus que « o », « q » ou « autre signe »
                court = lambda s: [x[:3] + [(x[3][0] if x[3][0] in {"o", "q"} else "-",)] for x in s]
                d = legende_retrouvee(h, court(leg), court(source), court(source), occupees)
                sortie[h]["retrouvée contre paragraphes, o et q seuls"] = R.bilan(d, R.part, R.GRAINE, ("cas", "sur"))
            for egale in (False, True):
                d = legende_retrouvee(h, leg, source, mots if nr == "cercles" else source, occupees, egale)
                sortie[h][f"retrouvée contre {nr}{', même longueur' if egale else ''}"] = R.bilan(d, R.part, R.GRAINE, ("cas", "sur"))
    return sortie


def legendes_redistribuees(nom, lignes, tirages=99):
    """Témoin : les mots de chaque page sont redistribués au hasard entre légendes, paragraphes et cercles. Moyenne et bornes de « retrouvée »,
    puis nombre de tirages qui font au moins aussi bien que le manuscrit, pour « retrouvée », pour l'excès de o et pour le manque de q."""
    leg, mots, cercles, occupees = pres_des_dessins(nom, lignes)
    cas = (("1", "paragraphes", mots), ("2", "paragraphes", mots), ("4", "paragraphes", mots), ("4", "cercles", cercles))

    def mesures(h, source):
        page = par_page(source)
        a = [x[3][0] for x in leg if x[2] == h and x[0] in page]
        b = [w[0] for p in sorted({x[0] for x in leg if x[2] == h} & set(page)) for w in page[p]]
        s, n = map(sum, zip(*legende_retrouvee(h, leg, source, mots, occupees).values()))
        return s / n, a.count("o") / len(a) - b.count("o") / len(b), b.count("q") / len(b) - a.count("q") / len(a)

    vrai, alea, pages, v = {(h, nr): mesures(h, s) for h, nr, s in cas}, random.Random(R.GRAINE), defaultdict(list), defaultdict(list)
    for x in leg + mots + cercles:
        pages[x[0]].append(x)
    for _ in range(tirages):
        for p in sorted(pages):
            tas = [x[3] for x in pages[p]]
            alea.shuffle(tas)
            for x, w in zip(pages[p], tas):
                x[3] = w
        for h, nr, s in cas:
            v[h, nr].append(mesures(h, s))
    return {f"{h} contre {nr}": {"moyenne": round(sum(x[0] for x in v[h, nr]) / tirages, 4), "minimum": round(min(x[0] for x in v[h, nr]), 4),
                                 "maximum": round(max(x[0] for x in v[h, nr]), 4), "tirages": tirages,
                                 "font_aussi_bien": {q: sum(x[i] >= vrai[h, nr][i] for x in v[h, nr]) for i, q in enumerate(("retrouvée", "o", "q"))}}
            for h, nr, _ in cas}


def dans_les_cercles(nom, lignes):
    """Mots écrits en cercle contre paragraphes de la même main : part de ceux qui commencent par q, par o, et par q après un mot fini par y."""
    sortie = {}
    for h in "124":
        for ou, source in (("cercles", textes(nom, CERCLES)), ("paragraphes", lignes)):
            d = {k: defaultdict(lambda: [0, 0]) for k in ("q", "o", "q après y")}
            for L in source:
                for i, w in enumerate(L["mots"] if L["main"] == h else ()):
                    if comparable(w):
                        for k, garde, oui in (("q", True, w[0] == "q"), ("o", True, w[0] == "o"), ("q après y", i and L["mots"][i - 1][-1] == "y", w[0] == "q")):
                            if garde:
                                x = d[k][L["feuille"]]; x[0] += oui; x[1] += 1
            sortie[f"main {h}, {ou}"] = {k: R.bilan(x, R.part, R.GRAINE, ("cas", "sur")) for k, x in d.items()}
    return sortie


def lignes_pleines(lignes):
    """Lignes suivies d'une autre ligne du paragraphe : m ou g au bout, selon le nombre de mots. Puis, à page égale (poids ab/(a+b)), les lignes
    plus longues que la médiane contre les plus courtes ; celles qui sont à la médiane sont écartées. Longueur comptée en mots, puis en signes
    et espaces. « suite ou fin » : à nombre de mots égal, les lignes suivies d'une autre moins les dernières lignes du paragraphe, puis
    leurs longueurs moyennes en signes et espaces."""
    d, pages = defaultdict(lambda: defaultdict(lambda: [0, 0])), defaultdict(list)
    fins, dernier, tailles = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0])), defaultdict(lambda: [0, 0, 0, 0]), defaultdict(list)
    for L in lignes:
        z = L["mots"][-1][-1]
        if L["fin_nette"] and z not in R.DOUTEUX and len(L["mots"]) >= 3 and (L["retour"] or L["fin"]):
            n, oui = len(L["mots"]), z in {"m", "g"}
            nom = "3 à 8 mots" if n < 9 else "9 à 11 mots" if n < 12 else "12 mots et plus"
            x = fins[nom][L["feuille"]]; i = 0 if L["retour"] else 2
            x[i] += oui; x[i + 1] += 1
            tailles[nom, i].append(sum(map(len, L["mots"])) + n - 1)
            if L["retour"]:
                x = d[nom][L["feuille"]]; x[0] += oui; x[1] += 1
                pages[L["page"], L["feuille"]].append((oui, n, tailles[nom, i][-1]))
                x = dernier[L["feuille"]]; i = 0 if oui else 2
                x[i] += len(L["mots"][-1]); x[i + 1] += 1
    sortie = {nom: R.bilan(v, R.part, R.GRAINE, ("cas", "sur")) for nom, v in sorted(d.items())}
    for i, quoi in ((1, "mots"), (2, "signes et espaces")):
        e, gardees = defaultdict(lambda: [0.0, 0.0]), 0
        for (_, f), v in pages.items():
            rang = sorted(x[i] for x in v); med = (rang[(len(v) - 1) // 2] + rang[len(v) // 2]) / 2
            plus, moins = [x[0] for x in v if x[i] > med], [x[0] for x in v if x[i] < med]
            if plus and moins:
                poids = len(plus) * len(moins) / (len(plus) + len(moins)); gardees += len(plus) + len(moins)
                e[f][0] += poids * (sum(plus) / len(plus) - sum(moins) / len(moins)); e[f][1] += poids
        b = R.bilan({f: [round(x * 2 ** 20) / 2 ** 20 for x in v] for f, v in e.items()}, R.part, R.GRAINE, ("somme", "poids"))
        sortie["à page égale, en " + quoi] = dict({k: b[k] for k in ("effet", "ic95", "feuilles")}, lignes_gardees=gardees, lignes=sum(map(len, pages.values())))
    sortie["signes du dernier mot, en m ou g moins les autres"] = R.bilan(dernier, R.ecart, R.GRAINE, ("signes", "mots", "signes_repere", "mots_repere"))
    for nom in ("3 à 8 mots", "9 à 11 mots"):       # au-delà, trop peu de dernières lignes
        sortie["suite ou fin, " + nom] = R.bilan(fins[nom], R.ecart, R.GRAINE, ("cas", "sur", "cas_repere", "sur_repere"))
        sortie["suite ou fin, " + nom]["signes_et_espaces"] = [round(sum(tailles[nom, i]) / len(tailles[nom, i]), 1) for i in (0, 2)]
    return sortie


def avec_les_seuls_signes(lignes, h):
    """Les épreuves de bord_retrouve et de paragraphe_retrouve avec les seuls signes de chaque règle : tous les autres comptent pour
    un même signe. Puis lignes_de_suite, où seul compte « même signe » ou « signe différent »."""
    def reduit(ens, bout):
        nom = lambda s: s if s in R.DOUTEUX else "x" if s in ens else "-"
        return [dict(L, mots=[(nom(w[0]),) + w[1:] if bout == 0 else w[:-1] + (nom(w[-1]),) for w in L["mots"]]) for L in lignes]
    return {"d, y ou s ouvre la ligne": au_bord(reduit({"d", "y", "s"}, 0), h, "debut_ligne"),
            "m ou g ferme la ligne": au_bord(reduit({"m", "g"}, -1), h, "fin_ligne"),
            "p, t, k ou f ouvre le paragraphe": au_bord(reduit({"p", "t", "k", "f"}, 0), h, "debut_paragraphe"),
            "m ou g ne ferme pas le paragraphe": paragraphe_retrouve(reduit({"m", "g"}, -1), h, "dernier_mot"),
            "deux lignes de suite, même signe ou non": lignes_de_suite(lignes, h, False, egalite_seule=True)}


def hautes_du_dernier_cahier(lignes):
    """Sur les 21 pages de l'étude 146, et comme elle : premier mot de ligne exclu, mots lisibles portant une seule des lettres k, t, p, f
    et aucune forme traversée. Part de p et f dans les lignes ordinaires, puis dans les premières lignes de paragraphe."""
    with open(os.path.join(R.RACINE, "research/2026-12-15-blanc-au-dessus/resultats/pages.csv"), encoding="utf-8") as f:
        pages = {x.split(",")[1] for x in f.read().splitlines()[1:]}
    d = {q: defaultdict(lambda: [0, 0]) for q in ("lignes ordinaires", "premières lignes de paragraphe")}
    for L in lignes:
        for w in L["mots"][1:] if L["page"] in pages else ():
            hautes = [s for s in w if s in {"k", "t", "p", "f"}]
            if len(hautes) == 1 and not {"ckh", "cth", "cph", "cfh", *R.DOUTEUX} & set(w):
                x = d["premières lignes de paragraphe" if L["debut"] else "lignes ordinaires"][L["feuille"]]
                x[0] += hautes[0] in {"p", "f"}; x[1] += 1
    return {"pages": len(pages), **{q: R.bilan(v, R.part, R.GRAINE, ("cas", "sur")) for q, v in d.items()}}


def epreuve_a_venir(lignes):
    """Lignes ordinaires de suite coupées par UN dessin : nombre de paires et répétitions ATTENDUES du premier signe qui suit le
    dessin si l'on remettait ces lignes dans un ordre quelconque. Le nombre observé n'est ni calculé ni enregistré."""
    suites, s = [], []
    for L in lignes + [None]:
        ou = [i for i, x in enumerate(L["seps"]) if x == "|"] if L is not None and not L["debut"] else []
        a = L["mots"][ou[0] + 1][0] if len(ou) == 1 else None
        if a is None or a in R.DOUTEUX or not L["suite"]:
            suites.append(s); s = []
        if a is not None and a not in R.DOUTEUX:
            s.append(a)
    suites = [x for x in suites if len(x) > 1]
    return {"paires": sum(len(x) - 1 for x in suites), "attendues": round(sum(sum(k * (k - 1) for k in Counter(x).values()) / len(x) for x in suites), 1)}


def fins_en_edy(nom, lignes):
    """Mots finis par e, d, y : par main ; main 2 sur les pages de plantes (H) et de bains (B) ; main 3 en groupe A et en groupe B."""
    dessin = {}
    with open(os.path.join(R.RACINE, R.FICHIERS[nom]), encoding="utf-8") as f:
        for p in filter(None, map(R.PAGE.match, f)):
            dessin[p.group(1)] = dict(re.findall(r"\$(\w)=(\S+)", p.group(2) or "")).get("I")
    choix = {f"main {h}": lambda L, h=h: L["main"] == h for h in MAINS}
    choix.update({f"main 2 {n}": lambda L, i=i: L["main"] == "2" and dessin[L["page"]] == i for n, i in (("plantes", "H"), ("bains", "B"))})
    choix.update({f"main 3 groupe {g}": lambda L, g=g: L["main"] == "3" and L["langue"] == g for g in "AB"})
    sortie = {}
    for quoi, garde in choix.items():
        d = defaultdict(lambda: [0, 0])
        for L in filter(garde, lignes):
            for w in L["mots"]:
                if not R.DOUTEUX & set(w):
                    d[L["feuille"]][1] += 1; d[L["feuille"]][0] += tuple(w[-3:]) == ("e", "d", "y")
        sortie[quoi] = dict(R.bilan(d, R.part, R.GRAINE, ("cas", "sur")), par_feuille={f: round(a / n, 3) for f, (a, n) in sorted(d.items())})
    return sortie


def tout():
    lus = {n: R.lire(n) for n in R.FICHIERS}
    mel = {n: R.melanger(l, R.GRAINE) for n, l in lus.items()}
    par = lambda src: {f"{n} {h}": raccords([L for L in l if R.dans(L, h)]) for n, l in src.items() for h in MAINS}
    return {
        "seuils": {"attendus_minimum": E_MIN, "attire": FORT, "evite": FAIBLE},
        "raccords": communs(par(lus)), "raccords_temoin_melange": communs(par(mel)),
        "bords": {f"{n} {h}": bords([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "couples_nouveaux": {f"{n} {h}": couples_nouveaux(l, h) for n, l in lus.items() for h in MAINS},
        "lignes_de_suite": {f"{n} {h}{' sans égalité' if q else ''}": lignes_de_suite(l, h, q) for n, l in lus.items() for q in (False, True) for h in MAINS},
        "lignes_de_suite_temoin": {f"{n} {h}{' sans égalité' if q else ''}": lignes_de_suite(melanger_lignes(l), h, q) for n, l in lus.items() for q in (False, True) for h in MAINS},
        "bord_retrouve": {f"{n} {h} {o}{' même longueur' if q else ''}": au_bord(l, h, o, q) for n, l in list(lus.items()) + [("ZL mélangé", mel["ZL"])]
                          for o in ("debut_ligne", "fin_ligne", "debut_paragraphe", "apres_dessin") for q in (False, True) for h in MAINS},
        "paragraphe_retrouve": {f"{n} {h} {q}": paragraphe_retrouve(l, h, q) for n, l in list(lus.items()) + [("ZL mélangé", mel["ZL"])]
                                for q in ("premiere_ligne", "premiere_ligne_pf", "dernier_mot") for h in MAINS},
        "hautes_en_premiere_ligne": {f"{n} {h}": hautes_en_premiere_ligne([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "autour_des_dessins": {f"{n} {h}": autour_des_dessins([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "evitement": {f"{n} {h} {q}": evitement([L for L in l if R.dans(L, h) and (q == "tout" or (L["feuille"][0] == "T") == (q == "dernier cahier"))])
                      for n, l in lus.items() for h, q in (("1", "tout"), ("2", "tout"), ("3", "dernier cahier"), ("3", "ailleurs"))},
        "fins_voisines": {f"{n} {h}": fins_voisines([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "apres_n_ou_l": {f"{n} {g}": apres_n_ou_l([L for L in l if R.dans(L, g)]) for n, l in lus.items() for g in ("1", "2", "3", "A", "B")},
        "apres_n_ou_l_procede": procedes_n_l(),
        "dernier_mot": {f"{n} {h}": dernier_mot([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "texte_continu": {f"{n} {h}": texte_continu(l, h) for n, l in lus.items() for h in MAINS},
        "poeme_latin": poeme(),
        "grille": {f"{n} {h}": grille([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "mot_signes_melanges": {f"{n} {h}": mot_signes_melanges(l, h) for n, l in lus.items() for h in MAINS},
        "fins_en_edy": {n: fins_en_edy(n, l) for n, l in lus.items()},
        "raccords_opposes": opposes(par(lus)), "raccords_opposes_temoin_melange": opposes(par(mel)),
        "suite_lk": {f"{n} {h}": suite_lk([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "sans_o": {f"{n} {g}": sans_o([L for L in l if R.dans(L, g)]) for n, l in lus.items() for g in ("1", "2", "3", "A", "B")},
        "autres_decoupages": {f"{n} {h}": autres_decoupages(l, h) for n, l in lus.items() for h in MAINS},
        "sans_mots_coupes": {f"{n} {h}": sans_mots_coupes(l, h) for n, l in lus.items() for h in MAINS},
        "apres_ligne_courte": {f"{n} {h}": apres_ligne_courte([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "premiere_ligne_de_page": {f"{n} {h}": premiere_ligne_de_page([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "suites_dans_le_mot": {f"{n} {h}": suites_dans_le_mot([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in "12345"},
        "suites_temoin_signes_melanges": {f"{n} {h}": suites_au_hasard([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "debut_des_legendes": {n: debut_des_legendes(n, l) for n, l in lus.items()},
        "debut_des_legendes_temoin": {n: legendes_redistribuees(n, l) for n, l in lus.items()},
        "dans_les_cercles": {n: dans_les_cercles(n, l) for n, l in lus.items()},
        "lignes_pleines": {f"{n} {h}": lignes_pleines([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "avec_les_seuls_signes": {f"{n} {h}": avec_les_seuls_signes(l, h) for n, l in lus.items() for h in MAINS},
        "hautes_du_dernier_cahier": {n: hautes_du_dernier_cahier(l) for n, l in lus.items()},
        "epreuve_a_venir": {f"{n} {h}": epreuve_a_venir([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
    }


if __name__ == "__main__":
    chemin = os.path.join(ICI, "DETAIL.json")
    r = json.loads(json.dumps(tout()))
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print("DETAIL.json identique" if ok else "DETAIL.json DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print("DETAIL.json écrit")
