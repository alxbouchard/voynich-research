#!/usr/bin/env python3
"""Témoin apparié, ajouté après les premiers résultats (hors protocole initial).

Question : si une section du Voynich était un message de la famille testée, avec
exactement son inventaire de symboles et leurs fréquences, la chaîne le lirait-elle ?
On chiffre un texte connu avec les symboles mêmes de la section, puis on relance
toute la chaîne (découpage compris) sans lui donner la clé.

usage : temoin_apparie.py dossier_travail sortie.json [seuil_min]
"""
import collections, json, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from commun import LETTRES, decouper, normaliser
import essai as E
import executer as X


def fabriquer(blocs, clair, uni, graine):
    """Remplace chaque symbole de la section par un homophone de la lettre claire suivante."""
    r = random.Random(graine)
    compte = collections.Counter(w for b in blocs for w in b if w)
    ana = decouper(compte, bits_par_signe=E.BITS_PAR_SIGNE)
    freq = {c: collections.Counter() for c in "UPS"}
    for w, n in compte.items():
        a = ana[w]
        if a[1] is None: freq["U"][a[0]] += n
        else: freq["P"][a[0]] += n; freq["S"][a[1]] += n
    homo = {}
    for c in "UPS":
        tot = sum(freq[c].values()); reste = {l: uni[i] * tot for i, l in enumerate(LETTRES)}
        h = collections.defaultdict(list)
        for s, n in freq[c].most_common():
            l = max(reste, key=reste.get); reste[l] -= n; h[l].append((s, n))
        homo[c] = h
    def tirer(c, l):
        opts = homo[c][l]
        if not opts:  # lettre sans homophone dans cette classe : prendre le symbole le plus rare
            return freq[c].most_common()[-1][0]
        return r.choices([s for s, _ in opts], [n for _, n in opts])[0]
    it = iter(clair); out, vrai = [], []
    for b in blocs:
        ob, vb = [], []
        for w in b:
            if w is None:
                ob.append(None); vb.append("?"); continue
            if ana[w][1] is None:
                l = next(it); ob.append(tirer("U", l)); vb.append(l)
            else:
                l1 = next(it); l2 = next(it); ob.append(tirer("P", l1) + tirer("S", l2)); vb.append(l1 + l2)
        out.append(ob); vrai.append(vb)
    return out, vrai


def main():
    T, sortie = sys.argv[1], sys.argv[2]
    seuil = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    S = X.sources(); res = json.load(open(sortie)) if os.path.exists(sortie) else {}
    clairs = dict(
        latin=normaliser(open(os.path.join(T, "dl/lat/columella_columella.rr12.txt"), encoding="utf-8", errors="ignore").read())[1500:],
        italien=normaliser(open(os.path.join(X.RACINE, "voynich_phase2/data/dante.txt"), encoding="utf-8").read())[-120000:])
    for sec in ("voynich_ZL_A", "voynich_ZL_B"):
        for lg in os.environ.get("LANGUES", "latin,italien").split(","):
            uni = np.fromfile(X.LM[lg], dtype=np.float32, count=len(LETTRES))
            blocs, vrai = fabriquer(S[sec][0], clairs[lg], uni, 20261208)
            for etiq, bb in (("reel", blocs), ("melange1", X.melanger(blocs, 1))):
                cle = f"temoin_{sec}|{lg}|{etiq}|seuil{seuil}"
                if cle in res: continue
                tr, te = X.partage(bb)
                r = E.essai(X.SOLVEUR, X.LM[lg], tr, te, seuil=seuil)
                b = r["res"][0]
                o = dict(test_bits=b["test_bits"], train_bits=b["train_bits"], symboles=r["n_symboles"], symboles_gardes=r["n_gardes"],
                         lettres_train=b["N"], fenetres_test=b["test_fenetres"])
                if etiq == "reel":
                    d = E.decoder(te, r["ana"], r["ids"], b["cle"], r["gardes"]); _, vte = X.partage(vrai)
                    paires = [(a, v) for x, y in zip(d, vte) for a, v in zip(x, y) if v != "?"]
                    o["mots_exacts_test"] = round(sum(a == v for a, v in paires) / len(paires), 4)
                    o["mots_exacts_parmi_lus"] = round(sum(a == v for a, v in paires if "?" not in a) / max(1, sum("?" not in a for a, _ in paires)), 4)
                res[cle] = o
                json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
                print(cle, o, flush=True)


if __name__ == "__main__":
    main()
