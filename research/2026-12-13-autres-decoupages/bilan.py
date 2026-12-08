#!/usr/bin/env python3
"""Applique les critères du protocole. usage : bilan.py RESULTATS.json BILAN.json"""
import collections, json, sys
r = json.load(open(sys.argv[1])); out = {}
g = collections.defaultdict(dict)
for k, v in r.items():
    if "|voynich_" in k:
        b, nom = k.rsplit("|", 1); g[b][nom] = v["test_bits"]
for k, v in r.items():
    if not k.endswith("|temoin"): continue
    base = k[:-7]; gain = r[k + "_melange"]["test_bits"] - v["test_bits"]
    o = dict(temoin_mots_exacts_parmi_lus=v["mots_exacts_parmi_lus"], temoin_bits=round(v["test_bits"], 3), temoin_gain=round(gain, 3),
             symboles_gardes=v["symboles_gardes"], puissance=v["mots_exacts_parmi_lus"] >= 0.80)
    for tr in ("ZL", "IT"):
        d = g.get(f"{base}|voynich_{tr}")
        if d:
            mel = [x for n, x in d.items() if n != "reel"]; gv = sum(mel) / len(mel) - d["reel"]
            o[tr] = dict(bits=round(d["reel"], 3), gain=round(gv, 3), compatible=bool(gv >= gain / 2 and d["reel"] <= v["test_bits"] + 0.3))
    out[base] = o
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v)
