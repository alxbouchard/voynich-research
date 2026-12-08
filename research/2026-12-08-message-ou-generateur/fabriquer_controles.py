#!/usr/bin/env python3
"""Fabrique les contrôles : textes chiffrés par Naibbe (clé non fournie au solveur) et modèle italien.

usage : fabriquer_controles.py dossier_travail columella12.txt
"""
import os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, ICI)
travail, columelle = sys.argv[1:3]
ctl = os.path.join(RACINE, "voynich_20261028/controls")
sys.path.insert(0, ctl); os.chdir(ctl)
import naibbe_cv_vc_reuse as cipher
cipher.RESPACING_MODE = "random"; cipher.ENABLE_SHORT_RANGE_REUSE = False
cipher.ENABLE_LONG_RANGE_REUSE = False; cipher.UNAMBIGUOUS = True

def chiffrer(mots, graine, sortie):
    random.seed(graine)
    lignes = [" ".join(mots[i:i + 9]) for i in range(0, len(mots), 9)]
    out = []
    for l in lignes:
        c = cipher.clean_line(l)
        if c:
            out.append(" ".join(cipher.encrypt_naibbe(c, cipher.naibbe_tables, cipher.placeholder_to_glyph, use_78=False)))
    open(sortie, "w").write("\n".join(out) + "\n")
    print(sortie, len(out), "lignes")

col = open(columelle, encoding="utf-8", errors="ignore").read().split()
chiffrer(col[200:9200], 20261208, os.path.join(travail, "naibbe_columelle12.txt"))
dante = open(os.path.join(RACINE, "voynich_phase2/data/dante.txt"), encoding="utf-8").read()
coupe = int(len(dante) * 0.85)
open(os.path.join(travail, "dante_modele.txt"), "w").write(dante[:coupe])
chiffrer(dante[coupe:].split()[50:9050], 20261209, os.path.join(travail, "naibbe_dante_fin.txt"))
