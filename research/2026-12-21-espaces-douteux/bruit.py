#!/usr/bin/env python3
"""Exploratoire. Les écarts entre DECOMPOSITION.json et les valeurs publiées de l'étude 83 viennent-ils du tirage des mélanges ?
Charge chaque texte comme fusion.py, calcule sa mesure de dépendance avec 20 graines de mélange différentes,
et situe dans cette plage la valeur publiée et celle de DECOMPOSITION.json.
Vérifie aussi que la mesure F de decomposition.py, réécrite d'après fusion.py, donne la même valeur que fusion.py
sur les mêmes pages, avec et sans mélanges tirés de la même graine.
usage : python3 -B bruit.py BRUIT.json"""
import json, os, random, statistics, sys
ICI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(ICI, "../.."))
S83 = os.path.join(REPO, "research/2027-01-02-signes-interchangeables"); sys.path.insert(0, S83)
SORTIE = sys.argv[1] if len(sys.argv) > 1 else "BRUIT.json"; sys.argv = [sys.argv[0]]
import fusion as FU     # noqa: E402
import decomposition as D   # noqa: E402
from commun import normaliser   # noqa: E402
N_GRAINES = 20


def textes():
    T = {f"voynich_{tr}_{L}": FU.B.voynich(tr, L) for tr in ("ZL", "IT") for L in "AB"}
    tl = [l.split() for l in open(os.path.join(REPO, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    T["timm"] = [tl[i:i + 30] for i in range(0, len(tl), 30)]
    R = json.load(open(os.path.join(FU.FAB, "REGLAGES6_A.json")))
    for L in "AB":
        mep, reserve, V, marques = FU.F4.section(L, R["reserve"]); FU.F3.CHAINE.clear(); FU.F3.CHAINE.update(FU.F3.apprendre(reserve))
        T[f"fabrique_v6_{L}"] = FU.F4.fabriquer(mep, reserve, R, marques, 2001)
    pl = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(REPO, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    pl = [l for l in pl if l]; T["latin_pline16"] = [pl[i:i + 30] for i in range(0, len(pl), 30)]
    return T


def main():
    pub = json.load(open(os.path.join(S83, "RESULTATS.json"))); dec = json.load(open(os.path.join(ICI, "DECOMPOSITION.json")))
    ici = {"fabrique_v6_A": "fabrique_v6_A_2001", "fabrique_v6_B": "fabrique_v6_B_2001"}; out = {}
    for nom, pages in textes().items():
        v = [FU.dependance(pages, random.Random(g)) for g in range(N_GRAINES)]
        p = pub[nom].get("dependance_avant", pub[nom].get("dependance")); d = dec[ici.get(nom, nom)]["F"]
        pf = [[[w for w in l if w] for l in pg] for pg in pages]; pd = [pg for pg in pf if any(pg)]
        obs_f = (FU.gain_predictif(pf[0::2], pf[1::2]) + FU.gain_predictif(pf[1::2], pf[0::2])) / 2; obs_d = D.deux_sens(pd)["F"]
        r = random.Random(0); dep_d = obs_d - sum(D.deux_sens(D.melanger(pd, r))["F"] for _ in range(D.N_MEL)) / D.N_MEL
        out[nom] = dict(min=round(min(v), 4), moyenne=round(statistics.mean(v), 4), max=round(max(v), 4), ecart_type=round(statistics.stdev(v), 4),
                        publie=p, publie_dans_la_plage=min(v) <= p <= max(v), decomposition=d, decomposition_dans_la_plage=min(v) <= d <= max(v),
                        pages_vides=len(pf) - len(pd), ecart_reecriture_sans_melange=round(abs(obs_d - obs_f), 12), ecart_reecriture_meme_graine=round(abs(dep_d - v[0]), 12))
        print(nom, out[nom], flush=True)
    json.dump(out, open(SORTIE, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
