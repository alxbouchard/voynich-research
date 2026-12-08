#!/usr/bin/env python3
"""Bilan de l'addendum : seuil de 20 occurrences, critères tirés du témoin apparié.
usage : bilan_seuil.py RESULTATS_SEUIL20.json TEMOIN_APPARIE.json BILAN_SEUIL20.json"""
import collections, json, sys
r = json.load(open(sys.argv[1])); t = json.load(open(sys.argv[2]))
g = collections.defaultdict(lambda: dict(melanges=[]))
for k, v in r.items():
    nom, lg, quoi = k.split("|")
    if quoi == "reel": g[(nom, lg)]["reel"] = v["test_bits"]; g[(nom, lg)]["symboles_gardes"] = v["symboles_gardes"]
    else: g[(nom, lg)]["melanges"].append(v["test_bits"])
out = {}
for (nom, lg), d in g.items():
    m = sum(d["melanges"]) / len(d["melanges"])
    out[f"{nom}|{lg}"] = dict(bits_reserves=round(d["reel"], 3), bits_melanges=round(m, 3), gain_ordre=round(m - d["reel"], 3),
                              reel_sous_tous_les_melanges=d["reel"] < min(d["melanges"]), symboles_gardes=d["symboles_gardes"])
tem = {}
for s in (1, 20):
    for sec in "AB":
        for lg in ("latin", "italien"):
            a = t.get(f"temoin_voynich_ZL_{sec}|{lg}|reel|seuil{s}"); b = t.get(f"temoin_voynich_ZL_{sec}|{lg}|melange1|seuil{s}")
            if a and b:
                tem[f"{sec}|{lg}|seuil{s}"] = dict(bits_reserves=round(a["test_bits"], 3), gain_ordre=round(b["test_bits"] - a["test_bits"], 3),
                                                  mots_exacts_parmi_lus=a["mots_exacts_parmi_lus"], mots_exacts=a["mots_exacts_test"])
ref = tem["B|latin|seuil20"]
crit = dict(seuil_gain=round(ref["gain_ordre"] / 2, 3), seuil_bits=round(ref["bits_reserves"] + 0.3, 3))
for k in ("voynich_ZL_B|latin", "voynich_IT_B|latin"):
    if k in out:
        out[k]["compatible"] = bool(out[k]["gain_ordre"] >= crit["seuil_gain"] and out[k]["bits_reserves"] <= crit["seuil_bits"])
json.dump(dict(criteres_B_latin=crit, temoins_apparies=tem, textes=out), open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print(crit)
for k, v in tem.items(): print("témoin", k, v)
for k, v in out.items(): print(k, v)
