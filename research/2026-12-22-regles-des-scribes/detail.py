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
6. autour_des_dessins, dernier_mot : le mot qui suit ou précède un dessin, et la longueur du dernier mot selon le compte.
7. texte_continu : en retirant le signe ajouté au début de la ligne, le raccord avec la ligne d'avant revient-il ?
8. poeme_latin : les mêmes raccords dans un poème latin, où une ligne est un vers.
9. grille : part des mots qui se rangent dans la grille de douze cases de l'étude 79.
"""
import json, os, random, re, sys
from collections import Counter, defaultdict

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


def lignes_de_suite(lignes, h, sans_egalite):
    """Le premier signe d'une ligne aide-t-il à prévoir celui de la suivante, avec une table des AUTRES mains ?
    Deux couples de la même page, sans ligne commune. `sans_egalite` écarte tout essai où l'un des quatre
    rapprochements, vrai ou échangé, met deux fois le même signe : on ne teste plus le seul évitement."""
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    autres = [L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises]
    c, f, g = Counter(), Counter(), Counter()
    for _, _, a, b in premiers_signes(autres):
        if not (sans_egalite and a == b):
            c[a, b] += 1; f[a] += 1; g[b] += 1
    t = (c, f, g, sum(f.values()))
    d, attente, essais = defaultdict(lambda: [0, 0]), {}, 0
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
        s = R.note(t, q[1], q[2]) + R.note(t, a, b) - R.note(t, q[1], b) - R.note(t, a, q[2])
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
                compter(f"ktpf {ou}", w[0], HAUTS); compter(f"dys {ou}", w[0], DYS)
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
        "autour_des_dessins": {f"{n} {h}": autour_des_dessins([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "dernier_mot": {f"{n} {h}": dernier_mot([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
        "texte_continu": {f"{n} {h}": texte_continu(l, h) for n, l in lus.items() for h in MAINS},
        "poeme_latin": poeme(),
        "grille": {f"{n} {h}": grille([L for L in l if R.dans(L, h)]) for n, l in lus.items() for h in MAINS},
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
