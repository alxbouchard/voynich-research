#!/usr/bin/env python3
"""Points A et B du protocole. usage : verifier.py sortie.json"""
import collections, json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "../2026-12-10-etiquettes-et-objets"))
_a = sys.argv; sys.argv = [sys.argv[0], "x"]
import etiquettes as T
sys.argv = _a


def fin_r(e, dernier=False):
    return (e["mots"][-1] if dernier else e["mots"][0]).endswith("r")


def main():
    rng = np.random.default_rng(20261214); res = {}
    for tr in ("ZL", "IT"):
        E = T.lire(tr)
        par_type = collections.defaultdict(lambda: [0, 0, 0])
        for e in E:
            c = par_type[e["type"]]; c[0] += 1; c[1] += fin_r(e); c[2] += fin_r(e, True)
        res[f"A|{tr}|par_type"] = {t: dict(etiquettes=c[0], premier_mot_fin_r=c[1], dernier_mot_fin_r=c[2]) for t, c in sorted(par_type.items())}
        lc = [e for e in E if e["type"] == "Lc"]
        res[f"A|{tr}|recipients"] = [dict(page=e["page"], etiquette=" ".join(e["mots"])) for e in lc]
        ph = [e for e in E if e["section"] == "P" and e["type"] in ("Lc", "Lf")]
        pages_lc = {e["page"] for e in lc}
        res[f"A|{tr}|fragments_par_page"] = {p: [sum(1 for e in ph if e["page"] == p and e["type"] == "Lf"), sum(fin_r(e) for e in ph if e["page"] == p and e["type"] == "Lf"),
                                               sum(1 for e in ph if e["page"] == p and e["type"] == "Lc")] for p in sorted({e["page"] for e in ph})}
        # B : bains
        b = [e for e in E if e["section"] == "B" and e["type"] in ("Ln", "Lt")]
        par = collections.defaultdict(set)
        for e in b: par[e["page"]].add(e["type"])
        b = [e for e in b if len(par[e["page"]]) == 2]
        y = np.array([e["type"] == "Lt" for e in b]); r = np.array([fin_r(e) for e in b], float); pages = np.array([e["page"] for e in b])
        d = r[~y].mean() - r[y].mean()   # prédiction : positif
        nul = []
        for _ in range(10000):
            z = T.permuter(y.astype(float), pages, rng).astype(bool); nul.append(r[~z].mean() - r[z].mean())
        res[f"B|{tr}"] = dict(pages=len(set(pages)), tubes=int(y.sum()), tubes_fin_r=int(r[y].sum()), figures=int((~y).sum()), figures_fin_r=int(r[~y].sum()),
                              ecart=round(float(d), 4), p_unilaterale=round(float((1 + (np.array(nul) >= d - 1e-12).sum()) / 10001), 4))
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        if "recipients" not in k: print(k, v)
    print([x["etiquette"] for x in res["A|ZL|recipients"]])


if __name__ == "__main__":
    main()
