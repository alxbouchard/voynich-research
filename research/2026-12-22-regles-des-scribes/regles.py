#!/usr/bin/env python3
"""Recompte des habitudes d'écriture, main par main, dans les transcriptions ZL et IT.

Bibliothèque standard seule, aucun réseau, lecture seule des deux transcriptions du dépôt.

    python3 -B regles.py              écrit REGLES.json à côté du programme
    python3 -B regles.py --verifier   recalcule et compare avec REGLES.json
"""
import json, math, os, random, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
FICHIERS = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
SIGNE = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]|[*?]")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),(.)(..)>\s*(.*)$")
PAGE = re.compile(r"^<(f[^.>]+)>\s*(?:<!(.*?)>)?")
DOUTEUX = {"*", "?"}
TIRAGES, GRAINE = 1000, 20261222
MIN_FEUILLES = 4          # en dessous, on s'abstient
GROUPES = ("1", "2", "3", "4", "5", "A", "B")


# ---------------------------------------------------------------- lecture

def signes(mot):
    return tuple(SIGNE.findall(mot))


def lire_texte(texte):
    """Lignes P0 : page, feuille pliée, groupe, main, bornes de paragraphe, mots, séparateurs."""
    lignes, page, v, feuille, main, precedente = [], None, {}, None, None, None
    for brut in texte.splitlines():
        m = LOCUS.match(brut)
        if not m:
            p = PAGE.match(brut)
            if p:
                page, v = p.group(1), dict(re.findall(r"\$(\w)=(\S+)", p.group(2) or ""))
                feuille = v.get("Q", "?") + v.get("B", page)
                main, precedente = v.get("H"), None
            continue
        _, num, place, genre, t = m.groups()
        h = re.search(r"<@H=(.)>", t)
        if h:
            main = h.group(1)
        if precedente is not None and place == "=":
            precedente["fin_nette"] = False          # la ligne continue après un blanc
        debut, fin = "<%>" in t, "<$>" in t
        t = re.sub(r"<[-~]>", "|", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)     # première lecture proposée
        t = re.sub(r"@\d+;", "*", t).replace("{", "").replace("}", "").replace("'", "")
        morceaux = re.split(r"([.,|])", re.sub(r"\s+", "", t))
        mots, seps = [], []
        for i, x in enumerate(morceaux):
            if i % 2:
                seps.append(x)
            else:
                mots.append(signes(x))
        if any(not w for w in mots):                      # séparateur en bord de ligne
            garde = [i for i, w in enumerate(mots) if w]
            seps = [max(seps[a:b], key=".,|".index) for a, b in zip(garde, garde[1:])]
            mots = [mots[i] for i in garde]
        if not mots:
            precedente = None
            continue
        L = dict(page=page, feuille=feuille, langue=v.get("L"), main=main, num=int(num), genre=genre,
                 debut=debut, fin=fin, debut_net=place != "=", fin_nette=True, mots=mots, seps=seps, suite=False)
        if genre == "P0":
            if (precedente is not None and precedente["genre"] == "P0" and place in "+*" and not debut
                    and not precedente["fin"] and precedente["num"] + 1 == L["num"] and precedente["main"] == main):
                L["suite"] = True                         # vraie suite du même paragraphe
            lignes.append(L)
        precedente = L
    # « retour » : la ligne est suivie d'une autre ligne du même paragraphe
    for a, b in zip(lignes, lignes[1:]):
        a["retour"] = b["suite"] and a["page"] == b["page"] and a["num"] + 1 == b["num"]
    if lignes:
        lignes[-1]["retour"] = False
    return lignes


def lire(nom):
    with open(os.path.join(RACINE, FICHIERS[nom]), encoding="utf-8") as f:
        return lire_texte(f.read())


def dans(L, g):
    return L["main"] == g if g in "12345" else L["langue"] == g


# ------------------------------------------------- comptes par feuille pliée

def rapport(num, den):
    return num / den if den else None


def intervalle(par_feuille, calcul, graine):
    """Intervalle à 95 % en retirant au sort des feuilles pliées entières."""
    cles = sorted(par_feuille)
    if len(cles) < MIN_FEUILLES:
        return None
    alea, v = random.Random(graine), []
    donnees = [par_feuille[c] for c in cles]
    n, k = len(donnees), len(donnees[0])
    for _ in range(TIRAGES):
        t = [0.0] * k
        for _ in range(n):
            d = donnees[int(alea.random() * n)]
            for i in range(k):
                t[i] += d[i]
        x = calcul(t)
        if x is not None:
            v.append(x)
    if len(v) < 0.95 * TIRAGES:
        return None
    v.sort()
    return [v[int(0.025 * len(v))], v[min(len(v) - 1, int(0.975 * len(v)))]]


def bilan(par_feuille, calcul, graine, noms):
    """Somme des comptes, valeur de l'effet, intervalle."""
    if not par_feuille:
        return None
    k = len(next(iter(par_feuille.values())))
    tot = [sum(d[i] for d in par_feuille.values()) for i in range(k)]
    x = calcul(tot)
    ic = intervalle(par_feuille, calcul, graine)
    r = {n: (int(t) if abs(t - round(t)) < 1e-9 else round(t, 3)) for n, t in zip(noms, tot)}
    r["effet"] = None if x is None else round(x, 4)
    r["ic95"] = None if ic is None else [round(ic[0], 4), round(ic[1], 4)]
    r["feuilles"] = len(par_feuille)
    return r


def ecart(t):      # part dans un cas moins part dans l'autre
    a, b = rapport(t[0], t[1]), rapport(t[2], t[3])
    return None if a is None or b is None else a - b


def part(t):
    return rapport(t[0], t[1])


# ---------------------------------------------------------------- mesures

def place_du_signe(lignes, signe, ou):
    """Part des occurrences d'un signe en première ou dernière place du mot."""
    d = defaultdict(lambda: [0, 0])
    for L in lignes:
        for w in L["mots"]:
            if DOUTEUX & set(w):
                continue
            n = w.count(signe)
            if n:
                d[L["feuille"]][1] += n
                d[L["feuille"]][0] += w[0] == signe if ou == "debut" else w[-1] == signe
    return d


def signe_apres(lignes, signe, suivant):
    d = defaultdict(lambda: [0, 0])
    for L in lignes:
        for w in L["mots"]:
            for a, b in zip(w, w[1:]):
                if a == signe and b not in DOUTEUX:
                    d[L["feuille"]][1] += 1
                    d[L["feuille"]][0] += b == suivant
    return d


def table_ordre(lignes):
    c = Counter()
    for L in lignes:
        for w in L["mots"]:
            for i, a in enumerate(w):
                for b in w[i + 1:]:
                    if a != b:
                        c[a, b] += 1
    return c


def ordre(lignes, table):
    """Part des couples de signes différents d'un mot placés dans l'ordre habituel des AUTRES mains."""
    d = defaultdict(lambda: [0, 0])
    for L in lignes:
        x = d[L["feuille"]]
        for w in L["mots"]:
            if DOUTEUX & set(w):
                continue
            for i, a in enumerate(w):
                for b in w[i + 1:]:
                    if a != b:
                        u, v = table[a, b], table[b, a]
                        x[1] += 1
                        x[0] += 1 if u > v else 0.5 if u == v else 0
    return d


def jonctions(lignes, sep="."):
    """Couples (fin d'un mot, début du suivant) à l'intérieur des lignes."""
    for L in lignes:
        for i, s in enumerate(L["seps"]):
            a, b = L["mots"][i][-1], L["mots"][i + 1][0]
            if s == sep and a not in DOUTEUX and b not in DOUTEUX:
                yield L, i, a, b


def retours(lignes):
    """Couples (fin d'une ligne, début de la suivante) dans un même paragraphe."""
    for A, B in zip(lignes, lignes[1:]):
        if A["retour"] and A["fin_nette"] and B["debut_net"]:
            a, b = A["mots"][-1][-1], B["mots"][0][0]
            if a not in DOUTEUX and b not in DOUTEUX:
                yield A, len(A["mots"]) - 1, a, b


def table_jonction(lignes):
    c, f, g = Counter(), Counter(), Counter()
    for _, _, a, b in jonctions(lignes):
        c[a, b] += 1; f[a] += 1; g[b] += 1
    n = sum(f.values())
    return c, f, g, n


def note(t, a, b):
    c, f, g, n = t
    return math.log2((c[a, b] + 1) / (f[a] * g[b] / n + 1))


def deux_choix(couples, t):
    """Deux raccords de la même page : la table des AUTRES mains retrouve-t-elle qui suit qui ?
    Les raccords sont pris deux par deux, sans mot commun. Égalité = 1/2."""
    d, attente = defaultdict(lambda: [0, 0]), {}
    for L, i, a, b in couples:
        q = attente.get(L["page"])
        if q is None:
            attente[L["page"]] = (L["num"], i, a, b)
            continue
        if q[0] == L["num"] and q[1] + 1 == i:           # mot partagé : on attend le raccord suivant
            continue
        del attente[L["page"]]
        s = note(t, q[2], q[3]) + note(t, a, b) - note(t, q[2], b) - note(t, a, q[3])
        d[L["feuille"]][1] += 1
        d[L["feuille"]][0] += 1 if s > 1e-12 else 0 if s < -1e-12 else 0.5
    return d


def lien_en_bits(couples, graine, essais=100):
    """Information entre fin et début, moins la moyenne après mélange des débuts dans la page."""
    pages = defaultdict(list)
    for L, _, a, b in couples:
        pages[L["page"]].append((a, b))
    fins = [a for p in pages.values() for a, _ in p]
    debuts = [[b for _, b in p] for p in pages.values()]
    n = len(fins)
    if n < 100:
        return {"couples": n, "exces": None, "p": None}

    def info(bs):
        c = Counter(zip(fins, bs)); f, g = Counter(fins), Counter(bs)
        return sum(k / n * math.log2(k * n / (f[a] * g[b])) for (a, b), k in c.items())
    vrai = info([b for p in debuts for b in p])
    alea, hasard = random.Random(graine), []
    for _ in range(essais):
        bs = []
        for p in debuts:
            q = p[:]; alea.shuffle(q); bs += q
        hasard.append(info(bs))
    return {"couples": n, "exces": round(vrai - sum(hasard) / essais, 4),
            "p": round((1 + sum(h >= vrai for h in hasard)) / (essais + 1), 4)}


def apres(couples, fin, debut):
    """Part des mots en `debut` après un mot en `fin`, contre après une autre fin."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for L, _, a, b in couples:
        k = 0 if a in fin else 2
        d[L["feuille"]][k + 1] += 1
        d[L["feuille"]][k] += b in debut
    return d


def debut_de_ligne(lignes, ens):
    """Premiers mots des lignes ordinaires contre mots intérieurs des mêmes lignes."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for L in lignes:
        if L["debut"] or not L["debut_net"]:
            continue
        x = d[L["feuille"]]
        a = L["mots"][0][0]
        if a not in DOUTEUX:
            x[1] += 1; x[0] += a in ens
        for w in L["mots"][1:-1]:
            if w[0] not in DOUTEUX:
                x[3] += 1; x[2] += w[0] in ens
    return d


def longueur(lignes, ou):
    """Longueur moyenne, en signes, du premier ou du dernier mot d'une ligne ordinaire, contre ses mots intérieurs."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for L in lignes:
        if L["debut"] or len(L["mots"]) < 3:
            continue
        if not (L["debut_net"] if ou == "premier" else L["fin_nette"] and L["retour"]):
            continue
        w, x = L["mots"][0 if ou == "premier" else -1], d[L["feuille"]]
        if DOUTEUX & set(w):
            continue
        x[0] += len(w); x[1] += 1
        for w in L["mots"][1:-1]:
            if not DOUTEUX & set(w):
                x[2] += len(w); x[3] += 1
    return d


def meme_debut(lignes):
    """Lignes consécutives (hors premières lignes) commençant par le même signe : observé, attendu."""
    d, suite = defaultdict(lambda: [0, 0]), []

    def clore():
        if len(suite) > 1:
            s = [a for _, a in suite]; x = d[suite[0][0]]
            x[0] += sum(a == b for a, b in zip(s, s[1:]))
            x[1] += sum(k * (k - 1) for k in Counter(s).values()) / len(s)
        suite.clear()
    for L in lignes:
        a = L["mots"][0][0]
        if not L["suite"]:
            clore()
        if L["debut"] or not L["debut_net"] or a in DOUTEUX:
            clore(); continue
        suite.append((L["feuille"], a))
    clore()
    return d


def fin_de_ligne(lignes, ens, contre):
    """Part des derniers mots finissant dans `ens` avant une suite, contre `contre` (milieu ou cloture)."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for L in lignes:
        x, z = d[L["feuille"]], L["mots"][-1][-1]
        if L["fin_nette"] and z not in DOUTEUX:
            if L["retour"]:
                x[1] += 1; x[0] += z in ens
            elif L["fin"] and contre == "cloture":
                x[3] += 1; x[2] += z in ens
        if contre == "milieu":
            for w, s in zip(L["mots"][:-1], L["seps"]):
                if s == "." and w[-1] not in DOUTEUX:
                    x[3] += 1; x[2] += w[-1] in ens
    return {k: v for k, v in d.items() if v[1] or v[3]}


def debut_de_paragraphe(lignes, ens):
    """Premier mot d'un paragraphe contre premier mot des autres lignes."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for L in lignes:
        a = L["mots"][0][0]
        if a in DOUTEUX or not L["debut_net"]:
            continue
        k = 0 if L["debut"] else 2
        d[L["feuille"]][k + 1] += 1
        d[L["feuille"]][k] += a in ens
    return d


def premiere_ligne(lignes, ens):
    """Mots contenant un signe de `ens`, premier mot exclu : première ligne du paragraphe contre les autres."""
    d = defaultdict(lambda: [0, 0, 0, 0])
    for L in lignes:
        k = 0 if L["debut"] else 2
        for w in L["mots"][1:]:
            if not DOUTEUX & set(w):
                d[L["feuille"]][k + 1] += 1
                d[L["feuille"]][k] += bool(ens & set(w))
    return d


def proches(a, b):
    """Un seul signe ajouté, retiré ou remplacé."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    i = next((i for i, x in enumerate(a) if x != b[i]), len(a))
    return a[i:] == b[i + 1:]


def voisins(lignes, quoi):
    """Mots voisins identiques ou proches : observé, attendu si les mots de la page étaient mélangés."""
    pages = defaultdict(lambda: [None, [], 0, 0])
    for L in lignes:
        p = pages[L["page"]]; p[0] = L["feuille"]
        bons = [None if DOUTEUX & set(w) else w for w in L["mots"]]
        p[1] += [w for w in bons if w]
        for a, b, s in zip(bons, bons[1:], L["seps"]):
            if a and b and s == ".":
                p[3] += 1
                p[2] += a == b if quoi == "identiques" else proches(a, b)
    d = defaultdict(lambda: [0, 0])
    for f, mots, vus, couples in pages.values():
        n = len(mots)
        if n < 2 or not couples:
            continue
        c = Counter(mots)
        if quoi == "identiques":
            tot = sum(k * (k - 1) for k in c.values())
        else:
            u = sorted(c); tot = sum(2 * c[a] * c[b] for i, a in enumerate(u) for b in u[i + 1:] if proches(a, b))
        d[f][0] += vus
        d[f][1] += couples * tot / (n * (n - 1))
    return d


# ---------------------------------------------------------------- tableau

def mesurer(tache):
    nom, g, lignes = tache
    G = [L for L in lignes if dans(L, g)]
    # apprentissage sur les autres mains (ou sur l'autre groupe), sans feuille commune
    prises = {L["feuille"] for L in G}
    autres = [L for L in lignes if not dans(L, g) and L["main"] and L["feuille"] not in prises]
    t_ordre, t_jonc = table_ordre(autres), table_jonction(autres)
    s = GRAINE
    DYS, MG, PTKF, PF = {"d", "y", "s"}, {"m", "g"}, {"p", "t", "k", "f"}, {"p", "f", "cph", "cfh"}
    ec = ("cas", "sur", "cas_repere", "sur_repere")
    r = {
        "lignes": len(G), "mots": sum(len(L["mots"]) for L in G), "pages": len({L["page"] for L in G}),
        "feuilles": len(prises),
        "q_au_debut": bilan(place_du_signe(G, "q", "debut"), part, s, ("cas", "sur")),
        "o_apres_q": bilan(signe_apres(G, "q", "o"), part, s, ("cas", "sur")),
        "n_a_la_fin": bilan(place_du_signe(G, "n", "fin"), part, s, ("cas", "sur")),
        "m_a_la_fin": bilan(place_du_signe(G, "m", "fin"), part, s, ("cas", "sur")),
        "ordre_des_signes": bilan(ordre(G, t_ordre), part, s, ("cas", "sur")),
        "raccord_dans_la_ligne": bilan(deux_choix(jonctions(G), t_jonc), part, s, ("cas", "sur")),
        "raccord_au_retour": bilan(deux_choix(retours(G), t_jonc), part, s, ("cas", "sur")),
        "raccord_au_dessin": bilan(deux_choix(jonctions(G, "|"), t_jonc), part, s, ("cas", "sur")),
        "lien_ligne_bits": lien_en_bits(list(jonctions(G)), s),
        "lien_retour_bits": lien_en_bits(list(retours(G)), s),
        "lien_dessin_bits": lien_en_bits(list(jonctions(G, "|")), s),
        "q_apres_y": bilan(apres(jonctions(G), {"y"}, {"q"}), ecart, s, ec),
        "q_apres_y_au_retour": bilan(apres(retours(G), {"y"}, {"q"}), ecart, s, ec),
        "debut_de_ligne_dys": bilan(debut_de_ligne(G, DYS), ecart, s, ec),
        "meme_debut_deux_lignes": bilan(meme_debut(G), part, s, ("vus", "attendus")),
        "premier_mot_longueur": bilan(longueur(G, "premier"), ecart, s, ("signes", "mots", "signes_repere", "mots_repere")),
        "dernier_mot_longueur": bilan(longueur(G, "dernier"), ecart, s, ("signes", "mots", "signes_repere", "mots_repere")),
        "fin_de_ligne_mg": bilan(fin_de_ligne(G, MG, "milieu"), ecart, s, ec),
        "suite_ou_cloture_mg": bilan(fin_de_ligne(G, MG, "cloture"), ecart, s, ec),
        "debut_de_paragraphe_ptkf": bilan(debut_de_paragraphe(G, PTKF), ecart, s, ec),
        "premiere_ligne_pf": bilan(premiere_ligne(G, PF), ecart, s, ec),
        "voisins_identiques": bilan(voisins(G, "identiques"), part, s, ("vus", "attendus")),
        "voisins_proches": bilan(voisins(G, "proches"), part, s, ("vus", "attendus")),
    }
    return nom, g, r


def tableau(corpus, groupes=GROUPES):
    taches = [(nom, g, lignes) for nom, lignes in corpus.items() for g in groupes]
    with Pool(min(4, os.cpu_count() or 1)) as p:
        res = defaultdict(dict)
        for nom, g, r in p.imap_unordered(mesurer, taches):
            res[nom][g] = r
    return {n: {g: res[n][g] for g in groupes} for n in corpus}


def melanger(lignes, graine):
    """Témoin : les mots de chaque page redistribués au hasard, mise en page conservée."""
    alea, pages, sortie = random.Random(graine), defaultdict(list), []
    for L in lignes:
        pages[L["page"], L["main"]] += L["mots"]
    for p in pages.values():
        alea.shuffle(p)
    for L in lignes:
        p = pages[L["page"], L["main"]]
        sortie.append(dict(L, mots=[p.pop() for _ in L["mots"]]))
    return sortie


def tout():
    corpus = {n: lire(n) for n in FICHIERS}
    corpus["ZL mélangé"] = melanger(corpus["ZL"], GRAINE)
    corpus["IT mélangé"] = melanger(corpus["IT"], GRAINE)
    return {"graine": GRAINE, "tirages": TIRAGES, "feuilles_minimum": MIN_FEUILLES, "tableau": tableau(corpus)}


if __name__ == "__main__":
    chemin = os.path.join(ICI, "REGLES.json")
    r = tout()
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == json.loads(json.dumps(r))
        print("REGLES.json identique" if ok else "REGLES.json DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print("REGLES.json écrit")
