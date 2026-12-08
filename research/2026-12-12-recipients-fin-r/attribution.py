#!/usr/bin/env python3
"""Point C : compare les comptes des deux lecteurs aux loci Lc de ZL, puis refait le compte de la fin r
sur les pages où l'inscription est sur le récipient. usage : attribution.py sortie.json"""
import collections, json, os, re, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "../2026-12-10-etiquettes-et-objets"))
_a = sys.argv; sys.argv = [sys.argv[0], "x"]
import etiquettes as T
sys.argv = _a
GROUPES = {"f88r": ["image_01"], "f88v, f89r1, f89r2": ["image_02"], "f89v1, f89v2": ["image_03", "image_04"], "f99r": ["image_05"],
           "f99v": ["image_06"], "f102r1, f102r2": ["image_07"], "f102v1, f102v2": ["image_08", "image_09"]}
SUR = ("f99r", "f99v", "f102r1", "f102r2", "f102v1", "f102v2")   # inscription sur le récipient, d'après les deux lecteurs

def main():
    zl = collections.Counter()
    for l in open(os.path.join(ICI, "../../voynich_20261028/data/ZL3b-n.txt"), encoding="latin-1"):
        m = re.match(r"<(f\w+)\.\d+\w*,.Lc>", l)
        if m: zl[m.group(1)] += 1
    L = [json.load(open(os.path.join(ICI, f"lecteur_{k}.json"))) for k in (1, 2)]
    tab = {}
    for g, ims in GROUPES.items():
        tab[g] = dict(loci_Lc_ZL=sum(zl[p.strip()] for p in g.split(",")),
                      **{f"lecteur_{k+1}": dict(recipients=sum(len(lec[i]) for i in ims), inscriptions=sum(x["etiquettes"] for i in ims for x in lec[i]),
                                                douteuses=sum(1 for i in ims for x in lec[i] if x.get("doute"))) for k, lec in enumerate(L)})
    res = dict(par_groupe=tab)
    rng = np.random.default_rng(20261215)
    E = [e for e in T.lire("ZL") if e["section"] == "P" and e["type"] in ("Lc", "Lf")]
    for nom, cond in (("inscription_sur_le_recipient", lambda p: p in SUR), ("inscription_a_cote", lambda p: p not in SUR)):
        e = [x for x in E if cond(x["page"])]
        par = collections.defaultdict(set)
        for x in e: par[x["page"]].add(x["type"])
        e = [x for x in e if len(par[x["page"]]) == 2]
        y = np.array([x["type"] == "Lc" for x in e]); r = np.array([x["mots"][0].endswith("r") for x in e], float); pages = np.array([x["page"] for x in e])
        d = r[~y].mean() - r[y].mean()
        nul = np.array([(lambda z: r[~z].mean() - r[z].mean())(T.permuter(y.astype(float), pages, rng).astype(bool)) for _ in range(10000)])
        res[nom] = dict(recipients=int(y.sum()), recipients_fin_r=int(r[y].sum()), fragments=int((~y).sum()), fragments_fin_r=int(r[~y].sum()),
                        p_unilaterale=round(float((1 + (nul >= d - 1e-12).sum()) / 10001), 4))
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for k, v in res["par_groupe"].items(): print(k, v)
    for k in ("inscription_sur_le_recipient", "inscription_a_cote"): print(k, res[k])

if __name__ == "__main__":
    main()
