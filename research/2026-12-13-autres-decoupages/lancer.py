#!/usr/bin/env python3
"""Témoins appariés puis, si le témoin est lu, test sur le Voynich. usage : lancer.py dossier_travail sortie.json [decoupage ...]"""
import json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
T, SORTIE = sys.argv[1], sys.argv[2]; CHOIX = sys.argv[3:] or ["mot", "trois", "signes"]
_a = sys.argv; sys.argv = [sys.argv[0], T]
os.environ["LM_ITALIEN"] = "italien2.bin"
import executer as X
sys.argv = _a
import decoupages as D
from commun import LETTRES, normaliser


def un(blocs, vrai, lg, segfn):
    tr, te = X.partage(blocs)
    r = D.essai(X.SOLVEUR, X.LM[lg], tr, te, segfn); b = r["res"][0]
    o = dict(test_bits=b["test_bits"], train_bits=b["train_bits"], symboles=r["n_symboles"], symboles_gardes=len(r["gardes"]),
             lettres_train=b["N"], fenetres_test=b["test_fenetres"])
    d = D.decoder(te, r["ana"], r["ids"], b["cle"], r["gardes"]); o["extrait"] = " ".join(d[0][:25])
    if vrai is not None:
        _, vte = X.partage(vrai); p = [(a, v) for x, y in zip(d, vte) for a, v in zip(x, y) if v != "?"]
        lus = [(a, v) for a, v in p if "?" not in a]
        o["mots_exacts_parmi_lus"] = round(sum(a == v for a, v in lus) / max(1, len(lus)), 4); o["part_lue"] = round(len(lus) / len(p), 3)
    return o


def main():
    S = X.sources(); res = json.load(open(SORTIE)) if os.path.exists(SORTIE) else {}
    # Textes clairs absents des modèles de langue : Columelle 12 puis Pline 16 ; derniers 120 000 signes de Dante.
    clairs = dict(latin=normaliser(open(os.path.join(T, "dl/lat/columella_columella.rr12.txt"), encoding="utf-8", errors="ignore").read())[1500:]
                        + normaliser(open(os.path.join(X.RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8").read()),
                  italien=normaliser(open(os.path.join(X.RACINE, "voynich_phase2/data/dante.txt"), encoding="utf-8").read())[-120000:])
    def sauver(k, o):
        res[k] = o; json.dump(res, open(SORTIE, "w"), ensure_ascii=False, indent=1)
        print(k, {a: b for a, b in o.items() if a != "extrait"}, flush=True)
    for dec in CHOIX:
        segfn = D.SEG[dec]
        for sec in "BA":
            for lg in ("latin", "italien"):
                uni = np.fromfile(X.LM[lg], dtype=np.float32, count=len(LETTRES))
                base = f"{dec}|{sec}|{lg}"
                if base + "|temoin" not in res:
                    blocs, vrai = D.fabriquer(S[f"voynich_ZL_{sec}"][0], clairs[lg], uni, segfn, 20261213)
                    sauver(base + "|temoin", un(blocs, vrai, lg, segfn))
                    sauver(base + "|temoin_melange", un(X.melanger(blocs, 1), None, lg, segfn))
                if res[base + "|temoin"]["mots_exacts_parmi_lus"] < 0.80: continue
                for tr in ("ZL", "IT"):
                    b0 = S[f"voynich_{tr}_{sec}"][0]
                    for nom, bb in [("reel", b0)] + [(f"melange{g}", X.melanger(b0, g)) for g in (1, 2, 3)]:
                        k = f"{base}|voynich_{tr}|{nom}"
                        if k not in res: sauver(k, un(bb, None, lg, segfn))


if __name__ == "__main__":
    main()
