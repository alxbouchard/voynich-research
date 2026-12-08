#!/usr/bin/env python3
"""Modèle d'ordre 5 sur 23 symboles (22 lettres + espace), chaque mot ayant ses lettres triées.
usage : modele_anagramme.py sortie.bin fichier1 [...]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../2026-12-08-message-ou-generateur"))
from commun import LETTRES, normaliser
B = 23; D = 0.75

def mots_tries(texte):
    out = []
    for w in texte.split():
        n = normaliser(w)
        if n: out.append("".join(sorted(n, key=LETTRES.index)))
    return out

def construire(textes):
    idx = {c: i for i, c in enumerate(LETTRES)}; idx[" "] = 22
    comptes = [np.zeros(B ** k) for k in range(1, 6)]
    for t in textes:
        v = np.array([idx[c] for c in " ".join(mots_tries(t)) + " "], dtype=np.int64)
        for k in range(1, 6):
            code = np.zeros(len(v) - k + 1, dtype=np.int64)
            for j in range(k): code = code * B + v[j:len(v) - k + 1 + j]
            comptes[k - 1] += np.bincount(code, minlength=B ** k)
    p = (comptes[0] + 0.5) / (comptes[0].sum() + 0.5 * B); uni = p.copy()
    for k in range(2, 6):
        c = comptes[k - 1].reshape(-1, B); tot = c.sum(1, keepdims=True); n1 = (c > 0).sum(1, keepdims=True)
        bas = np.tile(p.reshape(-1, B), (B, 1)) if k > 2 else np.tile(p, (B ** (k - 1), 1))
        p = np.where(tot > 0, (np.maximum(c - D, 0) + D * n1 * bas) / np.where(tot > 0, tot, 1), bas).reshape(-1)
    return uni, np.log2(p).astype(np.float32)

if __name__ == "__main__":
    uni, lp = construire([open(f, encoding="utf-8", errors="ignore").read() for f in sys.argv[2:]])
    with open(sys.argv[1], "wb") as f: f.write(uni.astype(np.float32).tobytes()); f.write(lp.tobytes())
    print("ok", len(sys.argv) - 2, "fichiers")
