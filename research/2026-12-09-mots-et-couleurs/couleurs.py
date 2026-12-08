#!/usr/bin/env python3
"""Mesure, pixel par pixel, la part de peinture bleue, rouge et verte sur chaque page.

Aucun jugement humain ni lecture du texte. usage : couleurs.py dossier_images sortie.json
Images : pages Yale réduites à 900 px de large (IIIF /full/900,/0/default.jpg).
"""
import colorsys, json, os, sys
import numpy as np
from PIL import Image

def mesurer(chemin):
    im = Image.open(chemin).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * 0.08), int(h * 0.05), int(w * 0.92), int(h * 0.95)))  # écarte reliure et page voisine
    a = np.asarray(im.convert("HSV"), dtype=np.float32)
    H = a[..., 0] * 360 / 255; S = a[..., 1] / 255; V = a[..., 2] / 255
    page = V > 0.35                                   # exclut le fond noir
    n = page.sum()
    bleu = page & (H > 185) & (H < 265) & (S > 0.22) & (V > 0.25)
    vert = page & (H > 70) & (H < 175) & (S > 0.25)
    rouge = page & ((H < 16) | (H > 340)) & (S > 0.50) & (V > 0.30)
    return dict(bleu=float(bleu.sum() / n), vert=float(vert.sum() / n), rouge=float(rouge.sum() / n))

if __name__ == "__main__":
    d, sortie = sys.argv[1:3]
    res = {f[:-4]: mesurer(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".jpg")}
    json.dump(res, open(sortie, "w"), indent=1)
    print(len(res))
