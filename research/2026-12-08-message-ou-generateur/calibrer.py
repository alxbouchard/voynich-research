#!/usr/bin/env python3
"""Contrôle de développement : texte de Pline chiffré par Naibbe, tables non fournies au solveur."""
import json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from commun import normaliser
import essai as E

def verite_naibbe(chemin_chiffre):
    ctl = os.path.join(ICI, "../../voynich_20261028/controls")
    sys.path.insert(0, ctl)
    cwd = os.getcwd(); os.chdir(ctl)
    import pandas as pd, decrypt_naibbe as dec
    u, p, s, w = dec.build_reverse_mappings(pd.read_csv("references/naibbe_tables.csv"))
    os.chdir(cwd)
    lignes = [l.split() for l in open(chemin_chiffre) if l.strip()]
    vrai = [[normaliser(dec.decrypt_naibbe_token(t, u, p, s, w, basic=True, compound=False)) for t in l] for l in lignes]
    return lignes, vrai

def evaluer(solveur, lm, lignes, vrai, **kw):
    k = int(len(lignes) * 0.8)
    r = E.essai(solveur, lm, lignes[:k], lignes[k:], **kw)
    best = r["res"][0]
    out = {}
    for nom, seg, v in (("train", lignes[:k], vrai[:k]), ("test", lignes[k:], vrai[k:])):
        d = E.decoder(seg, r["ana"], r["ids"], best["cle"])
        tot = sum(len(l) for l in seg)
        out[nom + "_mots_exacts"] = sum(a == b for l, m in zip(d, v) for a, b in zip(l, m)) / tot
    out.update(train_bits=best["train_bits"], test_bits=best["test_bits"], symboles=r["n_symboles"],
               inconnus_test=r["inconnus_test"], toutes_graines=[(j["graine"], j["train_bits"], j["test_bits"]) for j in r["res"]])
    out["exemple"] = " ".join(d[0][:25]); out["exemple_vrai"] = " ".join(v[0][:25])
    return out

if __name__ == "__main__":
    solveur, lm, chiffre = sys.argv[1:4]
    kw = {}
    if len(sys.argv) > 4: kw["lam"] = float(sys.argv[4])
    if len(sys.argv) > 5: kw["balayages"] = int(sys.argv[5])
    t = time.time()
    lignes, vrai = verite_naibbe(chiffre)
    o = evaluer(solveur, lm, lignes, vrai, **kw); o["secondes"] = round(time.time() - t, 1)
    print(json.dumps(o, ensure_ascii=False, indent=1))
