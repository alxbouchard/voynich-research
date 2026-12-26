#!/usr/bin/env python3
"""Étude 171, comptes AJOUTÉS APRÈS le résultat. Ils l'éclairent, ils ne décident rien.

    python3 -B apres_coup.py labels.zip Database.zip    écrit APRES_COUP.json
    python3 -B apres_coup.py --verifier                 recompte ce qui vient du Voynich et compare, sans rien écrire

labels.zip : les courriers de Nuremberg de l'étude 169. Database.zip : 17 cartulaires des XIIe-XIVe siècles, projet HOME-Alcar (CC BY 4.0, voir
METHODS.md). Aucune des deux archives n'est copiée dans le dépôt.

1. En clair : d'une ligne à la suivante, combien de fois sur 100 la même lettre revient-elle, et combien par hasard ?
2. Une ligne de comparaison peut venir du paragraphe voisin, alors que deux lignes qui se suivent sont toujours dans le même. On refait le compte
   avec des lignes de comparaison du même paragraphe, au bout des lignes comme à l'intérieur.
3. Les deux mots qui se touchent, dernier d'une ligne et premier de la suivante, font-ils comme les mots plus éloignés ? D'abord pour les deux
   habitudes, sans ces deux mots. Puis avec toutes les lettres fréquentes, dans le Voynich et dans de vrais livres. Et leur lien est-il déjà
   plus faible entre les deux premiers mots de la ligne, ou entre les deux derniers ?
4. Dans un petit paragraphe, la plupart des lignes de comparaison viennent d'un autre paragraphe. Que donne l'épreuve selon la longueur des
   paragraphes ?
5. Le lien entre deux mots qui se touchent est-il celui de la règle 2, de la fin d'un mot au début du suivant ? On ôte les deux derniers signes du
   premier mot et les deux premiers du second, et on regarde ce qu'il en reste.
Les points 4 et 5 ont été ajoutés après une relecture. Mêmes textes, mêmes lignes, mêmes tirages que ligne.py et temoins.py. Bibliothèque standard,
aucun réseau, cinq minutes environ.
"""
import json, os, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import Pool
from statistics import median

import temoins as T                                                        # en premier : l'étude 163, lue ensuite, a un fichier du même nom

A = T.A
HABITUEL, PARAGRAPHE, SANS = "hasard habituel", "lignes de comparaison du même paragraphe", "sans les deux mots qui se touchent"
HASARD = {HABITUEL: A.AUTOUR, A.DESSUS: (-1,)}
PREMIERS, DERNIERS = "entre les deux premiers mots de la ligne", "entre les deux derniers mots de la ligne"
FACE = "sans les deux derniers signes du premier mot ni les deux premiers du second"
LONGUEURS = {"2 à 4 lignes": (2, 4), "5 lignes ou plus": (5, 999), "8 lignes ou plus": (8, 999)}
TOUCHENT, AUTRES = 2, 3                                                    # deux façons de compter de plus que dans temoins.py
MOT = re.compile(r"[^\W_]+(?:[’'][^\W_]+)*¬?|¬")                           # un mot des cartulaires ; « ¬ » : il est coupé au bout de la ligne
PAGE = 6                                                                   # lignes par page, au moins
annonce, lieux = T.cote, T.places


def cote(p, mots, proche):
    """Comme dans temoins.py, et deux façons de plus : seulement le mot qui touche la coupure, ou seulement les six suivants."""
    if proche not in (TOUCHENT, AUTRES):
        return annonce(p, mots, proche)
    m = 1 if proche == TOUCHENT else T.SEPT & ~1
    return p[0] >> mots & m, p[1] >> mots & m


def places(L, a, b):
    """Comme dans temoins.py. Si la ligne le demande, un mot n'a plus ses deux premiers signes quand il vient après la coupure, ni ses deux
    derniers quand il vient avant."""
    if not L.get("face"):
        return lieux(L, a, b)
    return tuple(lieux(dict(L, mots=[w and w[c] for w in L["mots"]]), a, b)[k] for k, c in enumerate((slice(2, None), slice(None, -2))))


T.places, T.cote, T.FACONS = places, cote, dict(T.FACONS, **{"les deux mots qui se touchent": TOUCHENT, "les mots plus éloignés": AUTRES})


class SansLeBord(A.Texte):
    """Un texte où les deux mots qui touchent la coupure ne comptent pas. Pour k ou t, le mot le plus proche est alors cherché après eux."""
    def cote(self, l, c, sens):
        r, s = [], l["suite"]
        for k in range(1, min(A.PORTEE, c if sens < 0 else len(s) - c)):
            x = s[c - 1 - k if sens < 0 else c + k]
            if x not in (None, "x"):
                r.append((x, k))
            if self.dernier and x is not None:
                break
        return r


class MemeParagraphe(A.Texte):
    """Un texte où une ligne n'a de voisines que dans son paragraphe."""
    def __init__(self, nom, choix):
        super().__init__(nom, choix)
        k = 0
        for l in self.lignes:
            k += l["debut"]
            l["paragraphe"] = k

    def voisine(self, l, d):
        m = super().voisine(l, d)
        return m if m and m["paragraphe"] == l["paragraphe"] else None


class Longueur(A.Texte):
    """Un texte où ne comptent que les bouts de ligne des paragraphes d'une certaine longueur. Les lignes de comparaison restent celles de la page."""
    def __init__(self, nom, choix, bornes):
        super().__init__(nom, choix)
        k, n = 0, Counter()
        for l in self.lignes:
            k += l["debut"]
            l["paragraphe"] = k, l["page"], l["main"]
            n[l["paragraphe"]] += 1
        for l in self.lignes:
            l["compte"] = bornes[0] <= n[l["paragraphe"]] <= bornes[1]

    def voisine(self, l, d):
        return super().voisine(l, d) if d != 1 or l["compte"] else None


def par_longueur(tache):
    """Les parts de ligne.py pour ces seuls paragraphes ; combien de leurs lignes de comparaison viennent d'un autre paragraphe ; et la part des
    bouts de ligne de chaque scribe qu'ils représentent."""
    nom, bornes = tache
    B, D = {}, {}
    for c in A.CHOIX:
        X = Longueur(nom, c, bornes)
        B.update(A.compter(A.bords(X), c, X.lettres))
        D.update(A.compter(A.dedans(X), c, X.lettres))
    r = {g: {k: m[k] for k in ("couples", "part qui passe", "marge", "réponse") if k in m} for g, m in
         ((g, A.mesure(b, d, s, A.GRAINE)) for g, (b, d, s) in A.decoupes(B, D).items())}
    bouts = [(l, X.page.get((l["page"], l["r"] + 1))) for l in X.lignes if l["retour"]]
    Q = [(l, m) for l, n in bouts if l["compte"] for d in A.AUTOUR
         for m, utile in ((X.voisine(l, d), lambda m: not m["debut"]), (X.voisine(l, 1 - d), lambda m: m["retour"])) if m and utile(m)]
    r["lignes de comparaison prises dans un autre paragraphe, sur 100"] = 100 * sum(l["paragraphe"] != m["paragraphe"] for l, m in Q) / len(Q)
    r["part des bouts de ligne, sur 100"] = {h or "1, 2 et 3": 100 * sum(l["compte"] for l, _ in bouts if l["main"] == (h or l["main"])) /
                                             sum(l["main"] == (h or l["main"]) for l, _ in bouts) for h in ("", *A.SCRIBES)}
    return r


def deux_habitudes(tache):
    """Les mêmes parts que dans ligne.py, avec une autre façon de choisir les mots ou les lignes de comparaison."""
    nom, quoi, hasard = tache
    B, D = {}, {}
    for c in A.CHOIX:
        X = {SANS: SansLeBord, PARAGRAPHE: MemeParagraphe}[quoi](nom, c)
        B.update(A.compter(A.bords(X, HASARD[hasard]), c, X.lettres))
        D.update(A.compter(A.dedans(X), c, X.lettres))
    M = {g: A.mesure(b, d, s, A.GRAINE) for g, (b, d, s) in A.decoupes(B, D).items()}
    return {g: {k: m[k] for k in ("couples", "part qui passe", "marge")} for g, m in M.items()}


def sur_cent(nom):
    """D'une ligne à la suivante, combien de fois sur 100 la même lettre ? Et combien, d'après le hasard habituel de l'épreuve ?"""
    r = {}
    for c in A.CHOIX:
        X = A.Texte(nom, c)
        S = A.compter(A.bords(X), c, X.lettres)
        for e in (*A.CLASSES, ""):
            t = A.somme(v for k, v in S.items() if not e or k[0][1] == e)
            r[c + (", porteurs " + e if e else "")] = {"couples": t[2], "même lettre": 100 * t[0] / t[2], "attendu": 100 * t[1] / t[2]}
    return r


def decaler(L, premiers):
    """Les mêmes lignes, coupées un mot plus loin que le bout de la ligne, ou un mot plus tôt. Le bout de ligne mesuré tombe alors entre les deux
    premiers mots de la ligne suivante, ou entre les deux derniers de la ligne."""
    r = []
    for i, l in enumerate(L):
        a, b = ((L[j] if 0 <= j < len(L) and L[j]["page"] == l["page"] else None) for j in (i - 1, i + 1))
        if premiers:
            suit = b is not None and not b["debut"] and len(b["mots"]) > 1
            r.append(dict(l, debut=False, retour=suit, mots=l["mots"][1:] + (b["mots"][:1] if b else [None])))
        else:
            r.append(dict(l, debut=False, retour=b is not None and len(l["mots"]) > 1, mots=(a["mots"][-1:] if a else [None]) + l["mots"][:-1]))
    return r


def par_scribe(X):
    """Chaque scribe à part. Puis les trois ensemble, chacun gardant les habitudes de lettres trouvées chez lui seul."""
    taches, R, suite = [], defaultdict(list), {"": (1, A.AUTOUR)}
    for nom, L in X.items():
        for h in A.SCRIBES:
            P, f = defaultdict(list), Counter(s for l in L if l["page"][1] == h for w in l["mots"] if w for s in set(w) - T.LIGNE)
            for l in L:
                if l["page"][1] == h:
                    P[l["page"]].append(l)
            T.TEXTES[nom, h] = list(P.values())
            lettres = [s for s, _ in sorted(f.items(), key=lambda z: (-z[1], z[0]))[:T.LETTRES]]
            taches += [((nom, h), a, b, suite, True) for a, b in combinations(lettres, 2) if .2 < f[a] / (f[a] + f[b]) < .8]
    with Pool(min(4, os.cpu_count() or 1), T.partager, (T.TEXTES,)) as p:
        for ((nom, h), *_), S in p.imap(T.un_couple, taches, chunksize=2):
            for (_, f), v in S.items():
                R[nom + ", scribe " + h, f] += v
                R[nom + ", habitudes choisies chez chaque scribe", f] += v
        r = defaultdict(dict)
        for (nom, f), b in zip(R, p.starmap(T.bilan, [(S, A.GRAINE) for S in R.values()], chunksize=1)):
            r[nom][f] = b
    return r


def du_voynich():
    taches = [(nom, q, h) for nom in A.R.FICHIERS for q, h in ((SANS, HABITUEL), (PARAGRAPHE, HABITUEL), (PARAGRAPHE, A.DESSUS))]
    L = [(nom, q) for nom in A.R.FICHIERS for q in LONGUEURS]
    with Pool(min(4, os.cpu_count() or 1)) as p:
        H = {"%s, %s · %s" % (q, h, nom): v for (nom, q, h), v in zip(taches, p.map(deux_habitudes, taches, chunksize=1))}
        G = {"%s · %s" % (q, nom): v for (nom, q), v in zip(L, p.map(par_longueur, [(nom, LONGUEURS[q]) for nom, q in L], chunksize=1))}
    X, M, J = T.voynich(), {}, {}
    for nom, L in X.items():
        k, M[nom + ", " + PARAGRAPHE] = 0, []
        for l in L:
            k += l["debut"]
            M[nom + ", " + PARAGRAPHE].append(dict(l, page=(l["page"], k)))
        J[nom + ", " + PREMIERS], J[nom + ", " + DERNIERS] = decaler(L, True), decaler(L, False)
        J[nom + ", " + FACE] = [dict(l, face=True) for l in L]
    r = T.mesurer({**X, **M}, dict.fromkeys({**X, **M}, {"": (1, A.AUTOUR), ", " + A.DESSUS: (1, (-1,))}))
    r.update(T.mesurer(J, dict.fromkeys(J, {"": (1, A.AUTOUR)})))
    r.update(par_scribe(X))
    return {"d'une ligne à la suivante, sur 100": {nom: sur_cent(nom) for nom in A.R.FICHIERS}, "les deux habitudes": H,
            "les deux habitudes, selon la longueur du paragraphe": G, "toutes les lettres": r}


def cartulaire(tache):
    """Des pages d'un cartulaire : [(page et colonne, rang, début, bout, hauteur, mots, le dernier mot est-il coupé)]"""
    archive, noms = tache
    r = []
    with zipfile.ZipFile(archive) as z:
        for nom in noms:
            t = ET.fromstring(z.read(nom))
            q = t.tag.split("}")[0] + "}"
            for g, region in enumerate(t.iter(q + "TextRegion")):
                for k, l in enumerate(region.findall(q + "TextLine")):
                    b, u = l.find(q + "Baseline"), l.find("%sTextEquiv/%sUnicode" % (q, q))
                    texte = (u.text or "") if u is not None else ""
                    mots = [m for m in (m.strip("¬") for m in MOT.findall(texte)) if m]
                    if b is not None and b.attrib.get("points") and mots:
                        p = [[int(float(x)) for x in y.split(",")] for y in b.attrib["points"].split()]
                        r.append(((nom.rsplit("/", 1)[1], g), k, p[0][0], p[-1][0], sum(y for _, y in p) / len(p), mots, texte.rstrip().endswith("¬")))
    return noms[0].split("/")[1], r


def cartulaires(archive):
    """Une ligne en suit une autre si elle vient juste après, à la distance ordinaire, et si celle du dessus est pleine et ne coupe pas son
    dernier mot. Une page est une unité. Majuscules et minuscules comptent pour la même lettre."""
    par, brut, r = defaultdict(list), defaultdict(list), {}
    with zipfile.ZipFile(archive) as z:
        for n in sorted(n for n in z.namelist() if "/page/" in n and n.endswith(".xml")):
            par[n.split("/")[1]].append(n)
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for nom, v in p.imap(cartulaire, [(archive, v[i:i + 25]) for v in par.values() for i in range(0, len(v), 25)]):
            brut[nom] += v
    for nom, L in brut.items():
        pages, r["prose, cartulaire " + nom] = defaultdict(list), []
        for l in L:
            pages[l[0]].append(l)
        for page, v in pages.items():
            if len(v) < PAGE:
                continue
            v.sort(key=lambda l: l[4])
            pas, pleine = median(b[4] - a[4] for a, b in zip(v, v[1:])), median(l[3] - l[2] for l in v)
            suit = [b[1] > a[1] and .5 * pas < b[4] - a[4] < 1.6 * pas and a[3] - a[2] >= .8 * pleine and not a[6] for a, b in zip(v, v[1:])] + [False]
            for k, l in enumerate(v):
                r["prose, cartulaire " + nom].append(dict(page=page, unite=page[0], retour=suit[k], debut=k == 0 or not (suit[k - 1] or v[k - 1][6]),
                                                          mots=[tuple(c for c in m.lower() if c.isalpha()) for m in l[5]]))
    return r


def des_vrais_livres(courriers, archive):
    import etalonnage as E, nuremberg as N
    L = N.lignes(N.lire(courriers, (2, 3, 4, 5)), "L")
    X, D, C = {"prose, scribe %s de Nuremberg" % m: [l for l in L if l["main"] == m] for m in ("N9", "N1", "N7")}, E.dante(), cartulaires(archive)
    X["vers, Dante"], X["vers, Dante, recoupé trois mots plus loin"] = E.en_lignes(D), E.en_lignes(E.couper_plus_loin(D))
    X["vers, Macer"] = E.en_lignes(E.macer())
    r = T.mesurer(X, dict.fromkeys(X, {"": (1, A.AUTOUR), ", " + A.DESSUS: (1, (-1,))}))
    r.update(T.mesurer(C, dict.fromkeys(C, {"": (1, A.AUTOUR)})))
    return {"toutes les lettres, vrais livres": r}


if __name__ == "__main__":
    if len(sys.argv) != 3 and sys.argv[1:] != ["--verifier"]:
        sys.exit(__doc__)
    chemin, r = os.path.join(A.ICI, "APRES_COUP.json"), du_voynich()
    if len(sys.argv) == 2:
        r = json.loads(json.dumps(A.ranger(r), ensure_ascii=False))
        with open(chemin, encoding="utf-8") as f:
            publie = json.load(f)
        egal = all(publie[k] == v for k, v in r.items())
        print("APRES_COUP.json, Voynich : " + ("retrouvé à l'identique" if egal else "DIFFÉRENT"))
        sys.exit(not egal)
    r.update(des_vrais_livres(*sys.argv[1:]))
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(A.ranger(r), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("APRES_COUP.json écrit")
