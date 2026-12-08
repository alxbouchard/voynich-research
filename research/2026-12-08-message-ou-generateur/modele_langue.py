#!/usr/bin/env python3
"""Modèle de lettres d'ordre 5 (22 lettres, sans espaces), lissage par décote absolue.

usage : modele_langue.py sortie.bin fichier1 [fichier2 ...]
"""
import sys
import numpy as np
from commun import LETTRES, normaliser

A = len(LETTRES); ORDRE = 5; D = 0.75


def construire(textes):
    idx = {c: i for i, c in enumerate(LETTRES)}
    comptes = [np.zeros(A ** k, dtype=np.float64) for k in range(1, ORDRE + 1)]
    for t in textes:
        v = np.array([idx[c] for c in normaliser(t)], dtype=np.int64)
        for k in range(1, ORDRE + 1):
            if len(v) < k: continue
            code = np.zeros(len(v) - k + 1, dtype=np.int64)
            for j in range(k):
                code = code * A + v[j:len(v) - k + 1 + j]
            comptes[k - 1] += np.bincount(code, minlength=A ** k)
    p = (comptes[0] + 0.5) / (comptes[0].sum() + 0.5 * A)
    uni = p.copy()
    for k in range(2, ORDRE + 1):
        c = comptes[k - 1].reshape(-1, A)
        tot = c.sum(1, keepdims=True)
        n1 = (c > 0).sum(1, keepdims=True)
        bas = np.tile(p.reshape(-1, A), (A, 1)) if k > 2 else np.tile(p, (A ** (k - 1), 1))
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(tot > 0, (np.maximum(c - D, 0) + D * n1 * bas) / np.where(tot > 0, tot, 1), bas)
        p = q.reshape(-1)
    return uni, np.log2(p).astype(np.float32)


if __name__ == "__main__":
    textes = [open(f, encoding="utf-8", errors="ignore").read() for f in sys.argv[2:]]
    uni, lp = construire(textes)
    with open(sys.argv[1], "wb") as f:
        f.write(uni.astype(np.float32).tobytes()); f.write(lp.tobytes())
    n = sum(len(normaliser(t)) for t in textes)
    print("lettres", n, "fichiers", len(textes))
