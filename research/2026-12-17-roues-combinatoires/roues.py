#!/usr/bin/env python3
"""Deux mots voisins diffèrent-ils par la rotation d'une roue ? usage : roues.py sortie.json"""
import collections, json, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
from commun import lire_ivtff, normaliser, decouper


def analyser(pages, graine=1):
    """pages : liste de pages, chacune liste de lignes de mots."""
    r = random.Random(graine)
    compte = collections.Counter(w for p in pages for l in p for w in l if w)
    brut = decouper(compte, bits_par_signe=8.0)
    ana = {w: (a[0], a[1] or "") for w, a in brut.items()}
    def paires(pp):
        return [(ana[l[i]], ana[l[i + 1]]) for p in pp for l in p for i in range(len(l) - 1) if l[i] and l[i + 1]]
    def un_seul(P):
        return sum((a[0] == b[0]) != (a[1] == b[1]) for a, b in P) / len(P)
    P = paires(pages); obs = un_seul(P); nul = []
    for _ in range(200):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]; r.shuffle(mots); it = iter(mots); mp.append([[next(it) for _ in l] for l in p])
        nul.append(un_seul(paires(mp)))
    out = dict(mots=sum(compte.values()), paires=len(P), un_seul_morceau_change=round(obs, 4), hasard=round(sum(nul) / len(nul), 4),
               rapport=round(obs / (sum(nul) / len(nul)), 3))
    # "mots_entiers" et "debuts_seuls" séparent, après coup, les deux cas que "debuts" mélangeait (voir RAPPORT).
    for nom, fixe, mobile, filtre in (("fins", 0, 1, None), ("debuts", 1, 0, None), ("mots_entiers", 1, 0, True), ("debuts_seuls", 1, 0, False)):
        c = collections.Counter((a[mobile], b[mobile]) for a, b in P if a[fixe] == b[fixe] and a[mobile] != b[mobile]
                                and (filtre is None or (a[fixe] == "") == filtre))
        couples = {tuple(sorted(k)) for k in c}; gardes = [k for k in couples if c[k] + c[(k[1], k[0])] >= 5]
        tot = sum(c[k] + c[(k[1], k[0])] for k in gardes)
        if not tot: out["sens_" + nom] = None; continue
        indice = sum(abs(c[k] - c[(k[1], k[0])]) for k in gardes) / tot
        ns = [c[k] + c[(k[1], k[0])] for k in gardes]; tirages = []
        for _ in range(2000):
            s = 0
            for n in ns:
                x = sum(r.random() < 0.5 for _ in range(n)); s += abs(2 * x - n)
            tirages.append(s / tot)
        m = sum(tirages) / len(tirages)
        plus = sorted(((c[k], c[(k[1], k[0])], k) for k in gardes), key=lambda t: -abs(t[0] - t[1]))[:5]
        out["sens_" + nom] = dict(couples=len(gardes), passages=tot, indice=round(indice, 4), hasard=round(m, 4), ecart=round(indice - m, 4),
                                  p=round((1 + sum(t >= indice for t in tirages)) / 2001, 4),
                                  plus_marques=[f"{k[0] or '∅'}→{k[1] or '∅'} {a} / retour {b}" for a, b, k in plus])
    return out


def main():
    res = {}
    for tr, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pages = lire_ivtff(os.path.join(RACINE, "voynich_20261028/data", f))
        for L in "AB":
            res[f"voynich_{tr}_{L}"] = analyser([p["lignes"] for p in pages if p["langue"] == L])
    lignes = [l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    res["generateur_timm"] = analyser([lignes[i:i + 30] for i in range(0, len(lignes), 30)])
    pl = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    pl = [l for l in pl if l]
    res["latin_pline16"] = analyser([pl[i:i + 30] for i in range(0, len(pl), 30)])
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for k, v in res.items(): print(k, json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main()
