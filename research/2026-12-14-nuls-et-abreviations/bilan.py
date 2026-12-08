#!/usr/bin/env python3
"""Applique les critères du protocole. usage : bilan.py RESULTATS.json BILAN.json"""
import collections, json, sys
r = json.load(open(sys.argv[1])); g = collections.defaultdict(dict); out = {}
for k, v in r.items():
    if "|voynich_" in k:
        b, n = k.rsplit("|", 1); g[b][n] = v
for k, v in r.items():
    if not k.endswith("|temoin"): continue
    base = k[:-7]; gain = r[k + "_melange"]["test_bits"] - v["test_bits"]
    o = dict(temoin_valeurs_exactes=v["valeurs_exactes"], temoin_speciaux=v["speciaux_retrouves"], temoin_bits=round(v["test_bits"], 3),
             temoin_gain=round(gain, 3), puissance=v["valeurs_exactes"] >= 0.80)
    for tr in ("ZL", "IT"):
        d = g.get(f"{base}|voynich_{tr}")
        if d:
            mel = [x["test_bits"] for n, x in d.items() if n != "reel"]; gv = sum(mel) / len(mel) - d["reel"]["test_bits"]
            o[tr] = dict(bits=round(d["reel"]["test_bits"], 3), gain=round(gv, 3), part_nulle=d["reel"]["part_nulle"], part_abregee=d["reel"]["part_abregee"],
                         compatible=bool(gv >= gain / 2 and d["reel"]["test_bits"] <= v["test_bits"] + 0.3))
    out[base] = o
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(sum(1 for v in out.values() for t in ("ZL", "IT") if v.get(t, {}).get("compatible")), "combinaisons compatibles sur", sum(1 for v in out.values() for t in ("ZL", "IT") if t in v))
