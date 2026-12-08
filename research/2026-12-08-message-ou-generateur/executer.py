#!/usr/bin/env python3
"""Même solveur, même budget, sur contrôles chiffrés, textes sans message et Voynich.

usage : executer.py dossier_travail sortie.json [condition ...]
Le dossier de travail contient solveur, latin.bin, italien.bin et les contrôles Naibbe fabriqués.
"""
import collections, json, os, random, sys, time
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
sys.path.insert(0, ICI)
from commun import lire_ivtff
import essai as E
import calibrer as C

T = sys.argv[1]; SORTIE = sys.argv[2] if len(sys.argv) > 2 else ""; CHOIX = set(sys.argv[3:])
SOLVEUR = os.path.join(T, "solveur")
SEUIL = int(os.environ.get("SEUIL", "1"))
LM = dict(latin=os.path.join(T, "latin.bin"), italien=os.path.join(T, os.environ.get("LM_ITALIEN", "italien.bin")))


def blocs_lignes(lignes, taille=10):
    return [[w for l in lignes[i:i + taille] for w in l] for i in range(0, len(lignes), taille)]


def partage(blocs):
    return [b for i, b in enumerate(blocs) if i % 5 != 4], [b for i, b in enumerate(blocs) if i % 5 == 4]


def melanger(blocs, graine):
    r = random.Random(graine); out = []
    for b in blocs:
        b = list(b); r.shuffle(b); out.append(b)
    return out


def sources():
    s = {}
    for nom, f in (("naibbe_pline16", os.path.join(RACINE, "voynich_20261028/controls/generated/naibbe_ciphertext.txt")),
                   ("naibbe_columelle12", os.path.join(T, "naibbe_columelle12.txt")),
                   ("naibbe_dante", os.path.join(T, "naibbe_dante_fin.txt"))):
        lignes, vrai = C.verite_naibbe(f)
        s[nom] = (blocs_lignes(lignes), blocs_lignes(vrai))
    timm = [l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    s["timm"] = (blocs_lignes(timm), None)
    for tr in ("ZL3b-n", "IT2a-n"):
        pages = lire_ivtff(os.path.join(RACINE, "voynich_20261028/data", tr + ".txt"))
        for L in "AB":
            s[f"voynich_{tr[:2]}_{L}"] = ([[w for l in p["lignes"] for w in l] for p in pages if p["langue"] == L], None)
    return s


def conditions():
    c = []
    for n, lg in (("naibbe_pline16", "latin"), ("naibbe_columelle12", "latin"), ("naibbe_dante", "italien"),
                  ("naibbe_pline16", "italien"), ("naibbe_dante", "latin")):
        c.append((n, lg, 0))
    for n in ("naibbe_pline16", "naibbe_columelle12", "naibbe_dante", "timm", "voynich_ZL_A", "voynich_ZL_B", "voynich_IT_A", "voynich_IT_B"):
        for lg in ("latin", "italien"):
            if n.startswith("naibbe") and (lg == "italien") != (n == "naibbe_dante"):
                continue
            if (n, lg, 0) not in c: c.append((n, lg, 0))
            for g in (1, 2, 3):
                c.append((n, lg, g))
    return c


def main():
    S = sources()
    res = json.load(open(SORTIE)) if os.path.exists(SORTIE) else {}
    for nom, lg, melange in conditions():
        cle = f"{nom}|{lg}|{'reel' if melange == 0 else 'melange' + str(melange)}"
        if cle in res or (CHOIX and not any(x in cle for x in CHOIX)):
            continue
        blocs, vrai = S[nom]
        if melange:
            blocs = melanger(blocs, melange)
        tr, te = partage(blocs)
        t0 = time.time()
        r = E.essai(SOLVEUR, LM[lg], tr, te, seuil=SEUIL)
        b = r["res"][0]
        o = dict(seuil=SEUIL, symboles_gardes=r["n_gardes"], train_bits=b["train_bits"], test_bits=b["test_bits"], symboles=r["n_symboles"],
                 lettres_train=b["N"], fenetres_test=b["test_fenetres"], inconnus_test=round(r["inconnus_test"], 4),
                 graines=[(j["graine"], j["train_bits"], j["test_bits"]) for j in r["res"]],
                 secondes=round(time.time() - t0, 1))
        d = E.decoder(te, r["ana"], r["ids"], b["cle"], r["gardes"])
        o["extrait_test"] = " ".join(d[0][:30])
        if vrai is not None and not melange:
            _, vte = partage(vrai)
            tot = sum(len(x) for x in te)
            o["mots_exacts_test"] = round(sum(a == v for x, y in zip(d, vte) for a, v in zip(x, y)) / tot, 4)
        res[cle] = o
        json.dump(res, open(SORTIE, "w"), ensure_ascii=False, indent=1)
        print(cle, {k: o[k] for k in o if k not in ("graines", "extrait_test")}, flush=True)


if __name__ == "__main__":
    main()
