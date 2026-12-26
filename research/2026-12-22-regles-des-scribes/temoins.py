#!/usr/bin/env python3
"""Le même calcul sur 200 copies du manuscrit dont les mots sont mélangés à l'intérieur de chaque page.

    python3 -B temoins.py              écrit TEMOINS.json
    python3 -B temoins.py --verifier   recalcule et compare avec TEMOINS.json

Deux questions. Une valeur du manuscrit sort-elle de l'étendue des 200 copies ? Et combien de fois l'intervalle à 95 %
d'une copie sans règle tombe-t-il, à tort, du côté attendu (40 premières copies) ? Au plus 2,5 % si l'intervalle est juste.
Les règles internes au mot ne changent pas quand on déplace les mots : elles ne sont pas mesurées ici.
"""
import json, os, sys
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import regles as R          # noqa: E402

COPIES, AVEC_INTERVALLE = 200, 40
MAINS = "123"
DYS, MG, PTKF, PF = {"d", "y", "s"}, {"m", "g"}, {"p", "t", "k", "f"}, {"p", "f", "cph", "cfh"}
# mesure -> (côté attendu, valeur sans effet)
ATTENDU = {"raccord_dans_la_ligne": (">", 0.5), "q_apres_y": (">", 0), "debut_de_ligne_dys": (">", 0),
           "meme_debut_deux_lignes": ("<", 1), "premier_mot_longueur": (">", 0), "dernier_mot_longueur": ("<", 0),
           "fin_de_ligne_mg": (">", 0), "suite_ou_cloture_mg": (">", 0), "debut_de_paragraphe_ptkf": (">", 0),
           "premiere_ligne_pf": (">", 0), "voisins_identiques": (">", 1), "voisins_proches": (">", 1)}
CORPUS = {}


TAUX = {}


def voisins(G, nom, h, quoi):
    """R.voisins, en gardant d'une copie à l'autre la part attendue : elle ne dépend que des mots de la page."""
    pages = {}
    for L in G:
        p = pages.setdefault(L["page"], [L["feuille"], [], 0, 0])
        bons = [None if R.DOUTEUX & set(w) else w for w in L["mots"]]
        p[1] += [w for w in bons if w]
        for a, b, s in zip(bons, bons[1:], L["seps"]):
            if a and b and s == ".":
                p[3] += 1; p[2] += a == b if quoi == "identiques" else R.proches(a, b)
    d = {}
    for page, (f, mots, vus, couples) in pages.items():
        n = len(mots)
        if n < 2 or not couples:
            continue
        cle = nom, h, page, quoi
        if cle not in TAUX:
            c = R.Counter(mots)
            if quoi == "identiques":
                tot = sum(k * (k - 1) for k in c.values())
            else:
                u = sorted(c); tot = sum(2 * c[a] * c[b] for i, a in enumerate(u) for b in u[i + 1:] if R.proches(a, b))
            TAUX[cle] = tot, n
        tot, m = TAUX[cle]
        assert m == n
        x = d.setdefault(f, [0, 0]); x[0] += vus; x[1] += couples * tot / (n * (n - 1))
    return d


def comptes(lignes, nom, h):
    G = [L for L in lignes if R.dans(L, h)]
    prises = {L["feuille"] for L in G}
    t = R.table_jonction([L for L in lignes if not R.dans(L, h) and L["main"] and L["feuille"] not in prises])
    return {"raccord_dans_la_ligne": (R.deux_choix(R.jonctions(G), t), R.part),
            "q_apres_y": (R.apres(R.jonctions(G), {"y"}, {"q"}), R.ecart), "debut_de_ligne_dys": (R.debut_de_ligne(G, DYS), R.ecart),
            "meme_debut_deux_lignes": (R.meme_debut(G), R.part),
            "premier_mot_longueur": (R.longueur(G, "premier"), R.ecart), "dernier_mot_longueur": (R.longueur(G, "dernier"), R.ecart),
            "fin_de_ligne_mg": (R.fin_de_ligne(G, MG, "milieu"), R.ecart), "suite_ou_cloture_mg": (R.fin_de_ligne(G, MG, "cloture"), R.ecart),
            "debut_de_paragraphe_ptkf": (R.debut_de_paragraphe(G, PTKF), R.ecart), "premiere_ligne_pf": (R.premiere_ligne(G, PF), R.ecart),
            "voisins_identiques": (voisins(G, nom, h, "identiques"), R.part), "voisins_proches": (voisins(G, nom, h, "proches"), R.part)}


def valeur(d, f):
    k = len(next(iter(d.values())))
    return f([sum(x[i] for x in d.values()) for i in range(k)])


def travail(tache):
    nom, k = tache                                  # k = 0 : le manuscrit ; k > 0 : une copie mélangée
    if nom not in CORPUS:
        CORPUS[nom] = R.lire(nom)
    lignes = CORPUS[nom] if k == 0 else R.melanger(CORPUS[nom], 1000 * (1 + sorted(R.FICHIERS).index(nom)) + k)
    r = {}
    for h in MAINS:
        for m, (d, f) in comptes(lignes, nom, h).items():
            a_tort = None
            if 0 < k <= AVEC_INTERVALLE:
                sens, nul = ATTENDU[m]
                ic = R.intervalle(d, f, R.GRAINE)
                a_tort = None if ic is None else (ic[0] > nul if sens == ">" else ic[1] < nul)
            r[h, m] = (valeur(d, f), a_tort)
    return nom, k, r


def tout():
    taches = [(n, k) for n in R.FICHIERS for k in range(COPIES + 1)]
    v, faux = {}, {}
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for nom, k, r in p.imap_unordered(travail, taches, chunksize=5):
            for (h, m), (x, a_tort) in r.items():
                v.setdefault((nom, h, m), {})[k] = x
                if a_tort is not None:
                    faux.setdefault(m, {})[nom, h, k] = a_tort
    t = {}
    for (nom, h, m), x in sorted(v.items()):
        c = sorted(x[k] for k in x if k)
        sens, _ = ATTENDU[m]
        au_dela = sum(y >= x[0] if sens == ">" else y <= x[0] for y in c)
        t.setdefault(m, {})[f"{nom} {h}"] = {"manuscrit": round(x[0], 4), "copies_min": round(c[0], 4), "copies_mediane": round(c[len(c) // 2], 4),
                                             "copies_max": round(c[-1], 4), "copies_au_moins_aussi_fortes": au_dela}
    f = {m: {"copies": len(x), "intervalles_a_tort": sum(x.values())} for m, x in sorted(faux.items())}
    n, k = sum(x["copies"] for x in f.values()), sum(x["intervalles_a_tort"] for x in f.values())
    return {"copies": COPIES, "copies_avec_intervalle": AVEC_INTERVALLE, "tableau": t, "intervalles": f,
            "part_des_intervalles_a_tort": round(k / n, 4)}


if __name__ == "__main__":
    chemin = os.path.join(ICI, "TEMOINS.json")
    r = json.loads(json.dumps(tout()))
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print("TEMOINS.json identique" if ok else "TEMOINS.json DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print("TEMOINS.json écrit")
