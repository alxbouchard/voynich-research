#!/usr/bin/env python3
"""Exploratoire. Les espaces douteux de ZL (virgules) et la dépendance entre mots voisins.
1. Comptes, dans les lignes de prose que garde lire_ivtff : séparations sûres et douteuses, graphies de or/ar/s + aiin.
2. Mesure de decomposition.py sur ZL quand les virgules sont recollées au lieu d'être coupées.
3. Procédé v6 et v7 reconstruit sur cette même lecture (réserve de mots et marques de début de ligne),
   pour comparer le manuscrit et le procédé sous la même convention.
N'écrit que le fichier de sortie, plus une copie temporaire de ZL hors du dépôt, effacée à la fin.
usage : python3 -B espaces.py ESPACES.json"""
import collections, json, os, random, re, shutil, sys, tempfile
SORTIE = sys.argv[1] if len(sys.argv) > 1 else "ESPACES.json"; sys.argv = [sys.argv[0]]
import decomposition as D       # noqa: E402
from commun import lire_ivtff   # noqa: E402
F4, F3 = D.F4, D.F3

ZL = os.path.join(D.REPO, "voynich_20261028/data/ZL3b-n.txt")
IT = os.path.join(D.REPO, "voynich_20261028/data/IT2a-n.txt")
LOCUS = re.compile(r"<(f\w+)\.(\d+\w*),([^>]*)>\s*(.*)")
FAMILLES = ("or", "ar", "s"); ESPACE = {"sures": "sur", "douteuses": "douteux", "mixtes": "mixte"}


def nettoyer(t):
    """Même nettoyage que commun.lire_ivtff, avant le traitement des virgules."""
    t = re.sub(r"<![^>]*>", "", t); t = re.sub(r"<[^>]*>", " ", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t); t = t.replace("{", "").replace("}", "")
    return re.sub(r"@\d+;?", "?", t)


def compter(chemin):
    """Par section : groupes, séparations sûres, douteuses (virgule seule) ou mixtes, et graphies de or/ar/s + aiin."""
    res = {}; langue = None
    for brut in open(chemin, encoding="latin-1"):
        ligne = brut.rstrip("\n")
        if ligne.startswith("#") or not ligne.startswith("<"): continue
        m = re.match(r"<(f\w+)>\s+<!(.*)>", ligne)
        if m:
            lg = re.search(r"\$L=(\w)", m.group(2)); langue = lg.group(1) if lg else "?"; continue
        m = LOCUS.match(ligne)
        if not m or langue is None or m.group(3)[1:2] != "P": continue
        c = res.setdefault(langue, collections.Counter())
        morceaux = re.split(r"([.,\s]+)", nettoyer(m.group(4)).strip(" .,\t"))
        mots = [w.replace("!", "").replace("%", "") for w in morceaux[0::2]]; seps = morceaux[1::2]
        c["groupes"] += sum(1 for w in mots if w)
        for a, s, b in zip(mots, seps, mots[1:]):
            if not a or not b: continue
            genre = "douteuses" if ("," in s and "." not in s and not re.search(r"\s", s)) else ("mixtes" if "," in s else "sures")
            c["separations_" + genre] += 1
            if a in FAMILLES and b == "aiin": c[f"{a}_aiin_espace_{ESPACE[genre]}"] += 1
        for w in mots:
            if w in ("oraiin", "araiin", "saiin"): c[f"{w}_colle"] += 1
    return {L: dict(sorted(v.items())) for L, v in sorted(res.items()) if L in "AB"}


def part_soudables(pages):
    pages = [[[w for w in l if w] for l in p] for p in pages]; voc = {w for p in pages for l in p for w in l}
    paires = [(a, b) for p in pages for l in p for a, b in zip(l, l[1:])]
    return round(sum((a + b) in voc for a, b in paires) / len(paires), 4)


def partitions(pages, r, n):
    pages = [[[w for w in l if w] for l in p] for p in pages]; pages = [p for p in pages if any(p)]; out = {"F": [], "J2": [], "LEX": []}
    for _ in range(n):
        ix = list(range(len(pages))); r.shuffle(ix); h = len(ix) // 2; idx = (sorted(ix[:h]), sorted(ix[h:]))
        o = D.deux_sens(pages, idx=idx); z = [D.deux_sens(D.melanger(pages, r), idx=idx) for _ in range(2)]
        d = {m: o[m] - sum(x[m] for x in z) / 2 for m in ("F", "J2", "H2")}
        out["F"].append(round(d["F"], 4)); out["J2"].append(round(d["J2"], 4)); out["LEX"].append(round(d["H2"] - d["J2"], 4))
    return out


def main():
    res = {"comptes": {"ZL": compter(ZL), "IT": compter(IT)}}
    lus = {L: [p["lignes"] for p in lire_ivtff(ZL, virgule_espace=False) if p["langue"] == L] for L in "AB"}
    T = D.textes(True)
    res["part_couples_soudables"] = {"ZL_B_virgules_coupees": part_soudables(T["voynich_ZL_B"]), "ZL_B_virgules_recollees": part_soudables(lus["B"]),
                                     "IT_B": part_soudables(T["voynich_IT_B"])}
    r = random.Random(7); res["voynich_ZL_virgules_recollees"] = {}
    for L in "AB":
        x = D.etudier(lus[L], r, 0); res["voynich_ZL_virgules_recollees"][L] = x
        print(f"ZL {L} virgules recollées : F={x['F']:.3f} J2={x['J2']:.3f} H2={x['H2']:.3f} LEX={x['H2'] - x['J2']:+.3f} mots={x['mots']}", flush=True)
    r8 = random.Random(8)
    res["voynich_ZL_virgules_recollees_partitions"] = {L: partitions(lus[L], r8, 4) for L in "AB"}
    # Procédé reconstruit sur la lecture aux virgules recollées : seule la lecture de ZL change.
    tmp = tempfile.mkdtemp(); copie = os.path.join(tmp, "ZL3b-n.txt")
    try:
        with open(ZL, encoding="latin-1") as f, open(copie, "w", encoding="latin-1") as g:
            for ligne in f:
                m = re.match(r"(<f\w+\.\d+\w*,[^>]*>)(.*)", ligne, re.S)
                g.write(m.group(1) + m.group(2).replace(",", "") if m else ligne)
        orig = F4.D.lire; cible = os.path.realpath(ZL)
        F4.D.lire = lambda chemin, _o=orig: _o(copie if os.path.realpath(chemin) == cible else chemin)
        res["procede_virgules_recollees"] = {}
        for v in (6, 7):
            R = json.load(open(os.path.join(D.FAB, f"REGLAGES{v}_A.json")))
            for L in "AB":
                mep, reserve, V, marques = F4.section(L, R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(reserve))
                for gr in (2001, 2002, 2003):
                    nom = f"fabrique_v{v}_{L}_{gr}"; x = D.etudier(F4.fabriquer(mep, reserve, R, marques, gr), r8, 4)
                    res["procede_virgules_recollees"][nom] = x
                    print(f"{nom} (lecture recollée) : F={x['F']:.3f} J2={x['J2']:.3f} H2={x['H2']:.3f} LEX={x['H2'] - x['J2']:+.3f}", flush=True)
        F4.D.lire = orig
    finally:
        shutil.rmtree(tmp)
    json.dump(res, open(SORTIE, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
