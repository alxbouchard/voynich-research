"""Préparation des flux de symboles, lancement du solveur et décodage."""
import collections
import json
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

from commun import LETTRES, decouper

BITS_PAR_SIGNE = 8.0   # fixé sur le contrôle Naibbe de développement
LAMBDA = 2.0
BALAYAGES = 1000
T0, T1 = 400.0, 5.0
GRAINES = (1, 2, 3, 4, 5, 6)


def flux(segments, ana, ids, figer=False):
    """segments : liste de listes de mots (None = illisible). Retourne la liste d'entiers."""
    out = []
    for seg in segments:
        for w in seg:
            if w is None:
                out.append(-1); continue
            a = ana[w]
            syms = [("U", a[0])] if a[1] is None else [("P", a[0]), ("S", a[1])]
            for s in syms:
                if s not in ids:
                    if figer:
                        out.append(-2); continue
                    ids[s] = len(ids)
                out.append(ids[s])
        out.append(-1)
    return out


def resoudre(solveur, lm, train, test, balayages=BALAYAGES, lam=LAMBDA, graines=GRAINES):
    d = tempfile.mkdtemp()
    ftr = os.path.join(d, "train.txt"); fte = os.path.join(d, "test.txt")
    open(ftr, "w").write(" ".join(map(str, train)))
    open(fte, "w").write(" ".join(str(x if x != -2 else 10 ** 8) for x in test))
    def un(g):
        r = subprocess.run([solveur, lm, ftr, fte, str(g), str(balayages), str(lam), str(T0), str(T1)], capture_output=True, text=True, check=True)
        j = json.loads(r.stdout); j["graine"] = g; return j
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(un, graines))
    res.sort(key=lambda j: j["train_bits"])
    return res


def essai(solveur, lm, seg_train, seg_test, seuil=1, **kw):
    """seuil > 1 : les symboles vus moins de `seuil` fois à l'ajustement sont traités comme illisibles."""
    compte = collections.Counter(w for s in seg_train + seg_test for w in s if w)
    ana = decouper(compte, bits_par_signe=BITS_PAR_SIGNE)
    ids = {}
    tr = flux(seg_train, ana, ids)
    te = flux(seg_test, ana, ids, figer=True)
    occ = collections.Counter(x for x in tr if x >= 0)
    gardes = {i for i, n in occ.items() if n >= seuil}
    if seuil > 1:
        tr = [x if x in gardes else -1 for x in tr]
        te = [x if x in gardes or x < 0 else -1 for x in te]
    res = resoudre(solveur, lm, tr, te, **kw)
    return dict(ana=ana, ids=ids, res=res, n_symboles=len(ids), n_gardes=len(gardes), gardes=gardes,
                inconnus_test=sum(1 for x in te if x == -2) / max(1, sum(1 for x in te if x != -1)))


def decoder(seg, ana, ids, cle, gardes=None):
    lignes = []
    for s in seg:
        mots = []
        for w in s:
            if w is None:
                mots.append("?"); continue
            a = ana[w]
            syms = [("U", a[0])] if a[1] is None else [("P", a[0]), ("S", a[1])]
            mots.append("".join(LETTRES[cle[ids[x]]] if x in ids and ids[x] < len(cle) and (gardes is None or ids[x] in gardes) else "?" for x in syms))
        lignes.append(mots)
    return lignes
