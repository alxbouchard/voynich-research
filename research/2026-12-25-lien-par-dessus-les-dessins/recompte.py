#!/usr/bin/env python3
"""Recompte indépendant · le lien entre deux mots passe-t-il par-dessus un dessin ?

Second programme, écrit d'après la spécification en mots, sans lire le premier.
Bibliothèque standard seule.

    python3 -B recompte.py controle   # rien qui dépende de l'appariement au dessin
    python3 -B recompte.py essai      # mesure complète, débuts mêlés au hasard par page
    python3 -B recompte.py mesurer    # la vraie mesure, écrit RECOMPTE.json
"""
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
DONNEES = os.path.join(RACINE, "voynich_20261028", "data")
FICHIERS = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}

SCRIBES = ("1", "2")
GROUPES = ("12", "1", "2")
LECTURES = ("dessin", "dessin_sans")
LIMITE = 0.30
TIRAGES = 2000
GRAINE_MARGE = 20261225
GRAINE_ESSAI = 408

RE_LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),(.)(..)>\s*(.*)$")
RE_PAGE = re.compile(r"^<(f[^.>]+)>\s*(?:<!(.*?)>)?")
RE_VAR = re.compile(r"\$([A-Za-z])=(\S+)")
RE_MAIN = re.compile(r"<@H=([^>]*)>")
RE_SIGNE = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]|[*?]")
FORCE = {".": 0, ",": 1, "|": 2}
DOUTEUX = ("*", "?")


# ---------------------------------------------------------------- lecture

def nettoyer(texte):
    texte = texte.replace("<->", "|").replace("<~>", "|")
    texte = re.sub(r"<[^>]*>", "", texte)
    texte = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", texte)
    texte = re.sub(r"@\d+;", "*", texte)
    texte = texte.replace("{", "").replace("}", "").replace("'", "")
    texte = re.sub(r"\s+", "", texte)
    return texte


def decouper(texte):
    """Rend (mots, seps) : mots = listes de signes non vides ;
    seps[i] = séparateur le plus fort entre mots[i] et mots[i+1]."""
    morceaux = re.split(r"([.,|])", texte)
    mots, seps = [], []
    attente = None  # plus fort séparateur vu depuis le dernier mot gardé
    for i, m in enumerate(morceaux):
        if i % 2 == 1:
            if attente is None or FORCE[m] > FORCE[attente]:
                attente = m
            continue
        signes = RE_SIGNE.findall(m)
        if not signes:
            continue
        if mots:
            seps.append(attente)
        mots.append(signes)
        attente = None
    return mots, seps


def lire(lignes):
    """Rend la liste des lignes P0 : dict(page, feuille, main, mots, seps)."""
    sortie = []
    feuille_de = {}
    main = None
    page_courante = None
    for brute in lignes:
        brute = brute.rstrip("\n").rstrip("\r")
        m = RE_LOCUS.match(brute)
        if m:
            page, _num, _place, genre, texte = m.groups()
            if page != page_courante:
                # locus sans en-tête : page inconnue, main inconnue
                page_courante = page
                main = None
                feuille_de.setdefault(page, "?" + page)
            hm = RE_MAIN.search(texte)
            if hm:
                main = hm.group(1)
            if genre != "P0":
                continue
            mots, seps = decouper(nettoyer(texte))
            if not mots:
                continue
            sortie.append({"page": page, "feuille": feuille_de[page],
                           "main": main, "mots": mots, "seps": seps})
            continue
        m = RE_PAGE.match(brute)
        if m:
            page = m.group(1)
            v = dict(RE_VAR.findall(m.group(2) or ""))
            feuille_de[page] = v.get("Q", "?") + v.get("B", page)
            main = v.get("H")
            page_courante = page
    return sortie


def lire_fichier(nom):
    with open(os.path.join(DONNEES, FICHIERS[nom]), encoding="utf-8",
              errors="replace") as f:
        return lire(f)


# ---------------------------------------------------------------- couples

def jonctions(lignes, sep):
    """(feuille, page, mot_avant, mot_apres) pour chaque paire voisine
    séparée exactement par sep."""
    out = []
    for L in lignes:
        for i, s in enumerate(L["seps"]):
            if s == sep:
                out.append((L["feuille"], L["page"], L["mots"][i], L["mots"][i + 1]))
    return out


def debut(mot, sans):
    if sans and len(mot) >= 2 and mot[0] in ("d", "y", "s") and mot[1] in ("ch", "sh"):
        return mot[1]
    return mot[0]


def couples(jonc, sans=False):
    out = []
    for feuille, page, m1, m2 in jonc:
        a = m1[-1]
        b = debut(m2, sans)
        if a in DOUTEUX or b in DOUTEUX:
            continue
        out.append((feuille, page, a, b))
    return out


def meler(jonc, rng):
    """Mêle les mots d'après le dessin à l'intérieur de chaque page."""
    par_page = defaultdict(list)
    for i, j in enumerate(jonc):
        par_page[j[1]].append(i)
    out = list(jonc)
    for page in sorted(par_page):
        idx = par_page[page]
        suivants = [jonc[i][3] for i in idx]
        rng.shuffle(suivants)
        for i, m2 in zip(idx, suivants):
            out[i] = (jonc[i][0], jonc[i][1], jonc[i][2], m2)
    return out


# ---------------------------------------------------------------- table

class Table:
    def __init__(self, cps):
        self.c = Counter()
        self.f = Counter()
        self.g = Counter()
        self.n = 0
        for _f, _p, a, b in cps:
            self.c[(a, b)] += 1
            self.f[a] += 1
            self.g[b] += 1
            self.n += 1

    def note(self, a, b):
        attendu = self.f[a] * self.g[b] / self.n if self.n else 0.0
        return math.log2((self.c[(a, b)] + 1) / (attendu + 1))


def table_du_scribe(lignes, g):
    feuilles_g = {L["feuille"] for L in lignes if L["main"] == g}
    autres = [L for L in lignes
              if L["main"] is not None and L["main"] != g
              and L["feuille"] not in feuilles_g]
    return Table(couples(jonctions(autres, ".")))


# ---------------------------------------------------------------- lien

def lien(cps, t):
    """Rend {feuille: [somme des d, nombre compté]}."""
    par_page = defaultdict(list)
    for cp in cps:
        par_page[cp[1]].append(cp)
    res = {}
    for page in sorted(par_page):
        groupe = par_page[page]
        n = len(groupe)
        if n < 2:
            continue
        bs = [cp[3] for cp in groupe]
        for i, (feuille, _p, a, b) in enumerate(groupe):
            total = math.fsum(t.note(a, bs[j]) for j in range(n))
            propre = t.note(a, b)
            d = propre - (total - propre) / (n - 1)
            r = res.setdefault(feuille, [0.0, 0])
            r[0] += d
            r[1] += 1
    return res


def part_de(feuilles, dessin, ligne):
    sd = math.fsum(dessin[f][0] for f in feuilles if f in dessin)
    nd = sum(dessin[f][1] for f in feuilles if f in dessin)
    sl = math.fsum(ligne[f][0] for f in feuilles if f in ligne)
    nl = sum(ligne[f][1] for f in feuilles if f in ligne)
    if nd == 0 or nl == 0 or sl <= 0:
        return None
    return (sd / nd) / (sl / nl)


def marge(dessin, ligne, graine):
    feuilles = sorted(set(dessin) | set(ligne))
    if not feuilles:
        return None, 0
    rng = random.Random(graine)
    vals = []
    k = len(feuilles)
    for _ in range(TIRAGES):
        tir = [feuilles[rng.randrange(k)] for _ in range(k)]
        p = part_de(tir, dessin, ligne)
        if p is not None:
            vals.append(p)
    if not vals:
        return None, 0
    vals.sort()
    m = len(vals)
    bas = vals[min(m - 1, int(0.025 * m))]
    haut = vals[min(m - 1, int(0.975 * m))]
    return [bas, haut], m


def reponse(mg):
    if mg is None:
        return "indécis"
    if mg[0] > LIMITE:
        return "il passe"
    if mg[1] < LIMITE:
        return "il s'arrête"
    return "indécis"


def arr(x):
    return None if x is None else round(x, 6)


# ---------------------------------------------------------------- mesure

def preparer(lignes, g):
    G = [L for L in lignes if L["main"] == g]
    return G, table_du_scribe(lignes, g)


def mesure(nom, mele):
    lignes = lire_fichier(nom)
    par_scribe = {}
    for g in SCRIBES:
        G, t = preparer(lignes, g)
        jd = jonctions(G, "|")
        if mele:
            jd = meler(jd, random.Random("%d-%s-%s" % (GRAINE_ESSAI, nom, g)))
        par_scribe[g] = {
            "ligne": lien(couples(jonctions(G, ".")), t),
            "dessin": lien(couples(jd, False), t),
            "dessin_sans": lien(couples(jd, True), t),
        }
    res = {}
    for lecture in LECTURES:
        res[lecture] = {}
        for grp in GROUPES:
            dessin, ligne = {}, {}
            for g in grp:
                for f, v in par_scribe[g][lecture].items():
                    dessin[g + ":" + f] = v
                for f, v in par_scribe[g]["ligne"].items():
                    ligne[g + ":" + f] = v
            tous = sorted(set(dessin) | set(ligne))
            mg, definis = marge(dessin, ligne, GRAINE_MARGE)
            res[lecture][grp] = {
                "couples_comptes": sum(v[1] for v in dessin.values()),
                "feuilles": len(dessin),
                "somme_dessin": arr(math.fsum(v[0] for v in dessin.values())),
                "nombre_dessin": sum(v[1] for v in dessin.values()),
                "somme_ligne": arr(math.fsum(v[0] for v in ligne.values())),
                "nombre_ligne": sum(v[1] for v in ligne.values()),
                "feuilles_tirees": len(tous),
                "part": arr(part_de(tous, dessin, ligne)),
                "marge": None if mg is None else [arr(mg[0]), arr(mg[1])],
                "tirages_definis": definis,
                "reponse": reponse(mg),
            }
    return res


def tout(mele):
    out = {"limite": LIMITE, "tirages": TIRAGES, "graine_marge": GRAINE_MARGE,
           "debuts_meles": mele, "transcriptions": {}, "reponses_communes": {}}
    for nom in FICHIERS:
        out["transcriptions"][nom] = mesure(nom, mele)
    for lecture in LECTURES:
        out["reponses_communes"][lecture] = {}
        for grp in GROUPES:
            z = out["transcriptions"]["ZL"][lecture][grp]["reponse"]
            i = out["transcriptions"]["IT"][lecture][grp]["reponse"]
            out["reponses_communes"][lecture][grp] = z if z == i else "indécis"
    return out


def controle():
    out = {}
    for nom in FICHIERS:
        lignes = lire_fichier(nom)
        out[nom] = {"lignes_P0": len(lignes)}
        for g in SCRIBES:
            G, t = preparer(lignes, g)
            cl = couples(jonctions(G, "."))
            ll = lien(cl, t)
            cd = couples(jonctions(G, "|"))
            n_page = Counter(cp[1] for cp in cd)
            comptes = [cp for cp in cd if n_page[cp[1]] >= 2]
            out[nom][g] = {
                "lignes_P0": len(G),
                "feuilles": len({L["feuille"] for L in G}),
                "table_n": t.n,
                "couples_ligne": len(cl),
                "ligne_somme_d": arr(math.fsum(v[0] for v in ll.values())),
                "ligne_nombre": sum(v[1] for v in ll.values()),
                "couples_dessin": len(cd),
                "couples_dessin_comptes": len(comptes),
                "feuilles_dessin_comptes": len({cp[0] for cp in comptes}),
                "dix_premiers_page_fin": sorted([cp[1], cp[2]] for cp in cd)[:10],
                "fins_au_dessin": dict(sorted(Counter(cp[2] for cp in cd).items())),
                "debuts_au_dessin": dict(sorted(Counter(cp[3] for cp in cd).items())),
            }
    return out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "controle":
        print(json.dumps(controle(), ensure_ascii=False, indent=1, sort_keys=True))
    elif cmd == "essai":
        print(json.dumps(tout(True), ensure_ascii=False, indent=1, sort_keys=True))
    elif cmd == "mesurer":
        res = tout(False)
        with open(os.path.join(ICI, "RECOMPTE.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
        print("écrit RECOMPTE.json")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
