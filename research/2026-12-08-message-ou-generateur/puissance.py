#!/usr/bin/env python3
"""Contrôle de puissance ajouté après les premiers résultats (hors protocole initial).

Le Voynich offre peu de lettres par symbole. Les contrôles Naibbe sont raccourcis
pour voir à partir de quelle taille le solveur cesse de lire un vrai message.
usage : puissance.py dossier_travail sortie.json
"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import essai as E
import executer as X

def main():
    T, sortie = sys.argv[1], sys.argv[2]
    S = X.sources(); res = {}
    for nom, lg in (("naibbe_pline16", "latin"), ("naibbe_columelle12", "latin"), ("naibbe_dante", "italien")):
        blocs, vrai = S[nom]
        for n in (10, 15, 25, 40):
            b, v = blocs[:n], vrai[:n]
            ligne = {}
            for etiq, bb in (("reel", b), ("melange", X.melanger(b, 1))):
                tr, te = X.partage(bb)
                r = E.essai(X.SOLVEUR, X.LM[lg], tr, te)
                best = r["res"][0]
                ligne[etiq + "_test_bits"] = best["test_bits"]
                if etiq == "reel":
                    d = E.decoder(te, r["ana"], r["ids"], best["cle"]); _, vte = X.partage(v)
                    ligne.update(symboles=r["n_symboles"], lettres_train=best["N"],
                                 lettres_par_symbole=round(best["N"] / r["n_symboles"], 1),
                                 mots_exacts_test=round(sum(a == c for x, y in zip(d, vte) for a, c in zip(x, y)) / sum(len(x) for x in te), 4))
            ligne["gain_ordre"] = round(ligne["melange_test_bits"] - ligne["reel_test_bits"], 3)
            res[f"{nom}|{lg}|{n}_blocs"] = ligne
            json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
            print(nom, n, ligne, flush=True)

if __name__ == "__main__":
    sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
    main()
