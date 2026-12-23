#!/usr/bin/env python3
"""Second comptage de l'épreuve « Où s'applique la règle 6 ? », pour contrôler dessus.py.

Une autre instance de Claude l'a écrit d'après METHODS.md, avant d'ouvrir dessus.py. Ajoutés ensuite, avant le calcul : la règle qui
ignore les signes illisibles ou rares quand on compare un mot à la carte, et le rapport aux mots décalés. L'auteur de dessus.py a mis
le code au propre. Les deux programmes ne partagent que le lecteur de l'étude 163 (regles.py) et la carte de Ryan Allen.

    python3 -B recompte.py     compte à nouveau, puis compare avec RESULTAT.json, qui doit exister
"""
import difflib, gzip, json, os, random, sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles  # noqa: E402

with gzip.open(os.path.join(RACINE, "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz")) as f:
    CARTE = json.load(f)[1]
DOUTE, LARGEUR = ("*", "?"), 38
DESSIN, MILIEU = "après un dessin", "au milieu, sous un autre mot"
RAPPORT = "au milieu, score des mots alignés divisé par celui des mots décalés"


def groupes(ligne):
    """Mots séparés par un espace sûr ou un dessin, avec le séparateur qui les précède. Un espace douteux ne coupe pas."""
    g = [[ligne["mots"][0], None]]
    for mot, s in zip(ligne["mots"][1:], ligne["seps"]):
        if s == ",":
            g[-1][0] += mot
        else:
            g.append([mot, s])
    return g


def positions(ZL, IT):
    """Pour chaque ligne, (photo, bord gauche) de chaque mot, ou None. IT reçoit les places des mots de ZL qui lui correspondent."""
    nu = lambda mot: "".join(lettre for lettre in "".join(mot) if "a" <= lettre <= "z")
    z, t, pz, pt = {}, {}, {}, {}
    for lignes, d in ((ZL, z), (IT, t)):
        for x in lignes:
            d[x["page"], x["num"]] = ["".join(mot) for mot, _ in groupes(x)]
    for cle, mots in z.items():
        c = [CARTE.get("%s.%d.w%d" % (*cle, i)) for i in range(1, len(mots) + 1)]
        pz[cle] = [(v["image"], v["ink"][0]) if v and nu(v["eva"]) == nu(m) else None for v, m in zip(c, mots)]
    for cle, mots in t.items():
        pt[cle] = [None] * len(mots)
        for quoi, i1, i2, j1, j2 in difflib.SequenceMatcher(None, z.get(cle, []), mots, autojunk=False).get_opcodes():
            if quoi == "equal" or quoi == "replace" and i2 - i1 == j2 - j1:
                pt[cle][j1:j2] = pz[cle][i1:i2]
    return pz, pt


def apres_dessin(lignes, pos, alignes=False):
    """({page: {ligne: signe}}, {page: [(ligne du dessus, ligne)]})"""
    lieux, paires, ou = defaultdict(dict), defaultdict(list), {}
    for x in lignes:
        if x["debut"] or x["seps"].count("|") != 1:
            continue
        signe, page = x["mots"][x["seps"].index("|") + 1][0], (x["feuille"], x["page"])
        if signe in DOUTE:
            continue
        lieux[page][x["num"]] = signe
        ou[page, x["num"]] = pos[x["page"], x["num"]][[s for _, s in groupes(x)].index("|")]
        if x["suite"] and x["num"] - 1 in lieux[page]:
            a, b = ou[page, x["num"] - 1], ou[page, x["num"]]
            if not alignes or a and b and a[0] == b[0] and abs(a[1] - b[1]) <= LARGEUR:
                paires[page].append((x["num"] - 1, x["num"]))
    return lieux, paires


def au_milieu(lignes, pos, decales=False):
    """({page: {(ligne, rang): signe}}, {page: [(mot du dessus, mot)]})"""
    lieux, paires, avant = defaultdict(dict), defaultdict(list), []
    for x in lignes:
        page, ici = (x["feuille"], x["page"]), []
        for i, (mot, s) in enumerate(groupes(x)):
            p = pos[x["page"], x["num"]][i]
            if not x["debut"] and s == "." and p and mot[0] not in DOUTE:
                lieux[page][x["num"], i] = mot[0]
                ici.append(((x["num"], i), p))
        for ce_mot, (photo, gauche) in ici if x["suite"] else []:
            ecarts = sorted((abs(gauche - g), dessus) for dessus, (ph, g) in avant if ph == photo)
            if decales:
                paires[page] += [(dessus, ce_mot) for e, dessus in ecarts if 2 * LARGEUR < e <= 4 * LARGEUR]
            elif ecarts and ecarts[0][0] <= LARGEUR:
                paires[page].append((ecarts[0][1], ce_mot))
        avant = ici
    return lieux, paires


def compter(lieux, paires):
    """{feuille: [vues, attendues, paires]}"""
    d = defaultdict(lambda: [0, 0.0, 0])
    for page, p in paires.items():
        s, n = lieux[page], len(lieux[page])
        if p:
            d[page[0]][0] += sum(s[a] == s[b] for a, b in p)
            d[page[0]][1] += len(p) * sum(k * (k - 1) for k in Counter(s.values()).values()) / (n * (n - 1))
            d[page[0]][2] += len(p)
    return d


def marge(d, tirages=20000):
    alea, feuilles, v = random.Random(1), [d[f] for f in sorted(d)], []
    for _ in range(tirages):
        t = alea.choices(feuilles, k=len(feuilles))
        if sum(x[1] for x in t):
            v.append(sum(x[0] for x in t) / sum(x[1] for x in t))
    v.sort()
    return [round(v[int(0.025 * len(v))], 3), round(v[min(len(v) - 1, int(0.975 * len(v)))], 3)]


def marge_du_rapport(alignes, decales, tirages=20000):
    """Score des mots alignés divisé par celui des mots décalés, sur les mêmes feuilles tirées au sort."""
    c, alea, v = [alignes[f][:2] + decales[f][:2] for f in sorted(set(alignes) | set(decales))], random.Random(1), []
    for _ in range(tirages):
        vues, attendues, vues_decalees, attendues_decalees = map(sum, zip(*alea.choices(c, k=len(c))))
        if attendues and vues_decalees:
            v.append(vues * attendues_decalees / (attendues * vues_decalees))
    v.sort()
    return [round(v[int(q * len(v))], 3) for q in (0.025, 0.975)]


def verdict(a, b):
    """Règle du protocole, appliquée aux marges de ZL et de IT."""
    if a[1] < 1 and b[1] < 1:
        return "oui"
    return "non" if min(a[1], b[1]) >= 1 and min(a[0], b[0]) > 0.65 else "indécis"


if __name__ == "__main__":
    ZL, IT = regles.lire("ZL"), regles.lire("IT")
    pos = dict(zip(("ZL", "IT"), positions(ZL, IT)))
    with open(os.path.join(ICI, "RESULTAT.json"), encoding="utf-8") as f:
        publie = json.load(f)
    s, tout_pareil, ecart, marges = publie["mesures secondaires"], True, 0.0, {}
    for nom, h, compte, reference in (
            (DESSIN, "1", apres_dessin, publie[DESSIN]), (MILIEU, "1", au_milieu, publie[MILIEU]),
            ("après un dessin, mots bien alignés", "1", lambda x, p: apres_dessin(x, p, True), s["après un dessin, mots bien alignés"]),
            ("au milieu, mots décalés", "1", lambda x, p: au_milieu(x, p, True), s["au milieu, mots décalés de deux à quatre signes"]),
            ("scribe 2, " + DESSIN, "2", apres_dessin, s["scribe 2, " + DESSIN]),
            ("scribe 2, " + MILIEU, "2", au_milieu, s["scribe 2, " + MILIEU]),
            ("scribe 3, " + MILIEU, "3", au_milieu, s["scribe 3, " + MILIEU])):
        for texte, lignes in (("ZL", ZL), ("IT", IT)):
            d = compter(*compte([x for x in lignes if x["main"] == h], pos[texte]))
            vues, attendues, paires = (sum(x[i] for x in d.values()) for i in range(3))
            m, r = marge(d), reference[texte]
            pareil = (paires, len(d), vues, round(attendues, 1)) == (r["paires"], r["feuilles"], r["vus"], r["attendus"])
            tout_pareil, ecart = tout_pareil and pareil, max(ecart, *(abs(a - b) for a, b in zip(m, r["marge"])))
            marges[nom, texte] = m
            print("%s, %s : %d paires, %d vues, %.1f attendues, score %.3f, marge %.3f à %.3f%s" % (
                nom, texte, paires, vues, attendues, vues / attendues, *m, "" if pareil else "  DIFFÉRENT DE RESULTAT.json"))
    for texte, lignes in (("ZL", ZL), ("IT", IT)):
        a, b = (compter(*au_milieu([x for x in lignes if x["main"] == "1"], pos[texte], k)) for k in (False, True))
        m = marge_du_rapport(a, b)
        ecart = max(ecart, *(abs(x - y) for x, y in zip(m, s[RAPPORT][texte]["marge"])))
        print("%s, %s : marge %.3f à %.3f" % (RAPPORT, texte, *m))
    v, w = [verdict(marges[q, "ZL"], marges[q, "IT"]) for q in (DESSIN, MILIEU)], [publie[q]["verdict"] for q in (DESSIN, MILIEU)]
    print("verdicts :", *v, "| publiés :", *w)
    print("comptes", "identiques" if tout_pareil else "DIFFÉRENTS", "| plus grand écart entre deux bornes : %.3f" % ecart)
    print("ACCORD" if tout_pareil and ecart <= 0.03 else "DÉSACCORD : chercher l'erreur")
