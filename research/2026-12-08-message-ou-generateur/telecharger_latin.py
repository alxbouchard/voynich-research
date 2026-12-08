#!/usr/bin/env python3
"""Télécharge les textes latins listés dans SOURCES_LATIN.json et vérifie leurs empreintes.

usage : telecharger_latin.py dossier
"""
import hashlib, json, os, sys, urllib.request
ICI = os.path.dirname(os.path.abspath(__file__))
d = sys.argv[1]; os.makedirs(d, exist_ok=True)
for e in json.load(open(os.path.join(ICI, "SOURCES_LATIN.json"))):
    c = os.path.join(d, e["local"])
    if not os.path.exists(c):
        open(c, "wb").write(urllib.request.urlopen(e["source"], timeout=60).read())
    assert hashlib.sha256(open(c, "rb").read()).hexdigest() == e["sha256"], e["local"]
print("ok")
