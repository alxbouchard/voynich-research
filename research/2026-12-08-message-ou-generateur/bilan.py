#!/usr/bin/env python3
"""Calcule les gains d'ordre et applique les critères du protocole. usage : bilan.py RESULTATS.json BILAN.json"""
import collections, json, sys
r = json.load(open(sys.argv[1]))
g = collections.defaultdict(dict)
for k, v in r.items():
    nom, lg, quoi = k.split("|")
    g[(nom, lg)].setdefault("melanges", [])
    if quoi == "reel":
        g[(nom, lg)]["reel"] = v["test_bits"]; g[(nom, lg)]["mots_exacts"] = v.get("mots_exacts_test")
        g[(nom, lg)]["lettres_par_symbole"] = round(v["lettres_train"] / v["symboles"], 1)
    else:
        g[(nom, lg)]["melanges"].append(v["test_bits"])
out = {}
for (nom, lg), d in g.items():
    if not d["melanges"]:
        out[f"{nom}|{lg}"] = dict(bits_reserves=round(d["reel"], 3), mots_exacts=d["mots_exacts"]); continue
    m = sum(d["melanges"]) / len(d["melanges"])
    out[f"{nom}|{lg}"] = dict(bits_reserves=round(d["reel"], 3), bits_melanges=round(m, 3), gain_ordre=round(m - d["reel"], 3),
                              reel_sous_tous_les_melanges=d["reel"] < min(d["melanges"]), mots_exacts=d["mots_exacts"],
                              lettres_par_symbole=d["lettres_par_symbole"])
naibbe = [k for k in out if k.startswith("naibbe") and "gain_ordre" in out[k]]
val = ["naibbe_columelle12|latin", "naibbe_dante|italien"]
crit = dict(calibration_validee=all(out[k]["mots_exacts"] >= 0.80 for k in val),
            seuil_gain=round(min(out[k]["gain_ordre"] for k in naibbe) / 2, 3),
            seuil_bits=round(max(out[k]["bits_reserves"] for k in val) + 0.3, 3))
for k in out:
    if k.startswith("voynich"):
        out[k]["compatible"] = bool(out[k]["gain_ordre"] >= crit["seuil_gain"] and out[k]["bits_reserves"] <= crit["seuil_bits"])
json.dump(dict(criteres=crit, textes=out), open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(crit)
for k, v in out.items(): print(k, v)
