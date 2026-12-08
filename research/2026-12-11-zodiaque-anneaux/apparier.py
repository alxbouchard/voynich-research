#!/usr/bin/env python3
"""Apparie les figures relevées par les lecteurs aux étiquettes ZL, anneau par anneau, par ordre d'horloge.
usage : apparier.py lecteur_1.json lecteur_2.json ANNOTATIONS.json"""
import json, sys
import zodiaque as Z
PAGES = dict(poissons="f70v2", belier_sombre="f70v1", belier_clair="f71r", taureau_clair="f71v", taureau_sombre="f72r1")


def minutes(h):
    a, b = h.split(":"); return (int(a) % 12) * 60 + int(b)


def ecart(a, b):
    d = abs(a - b) % 720; return min(d, 720 - d)


def apparier(figs, etiq):
    """Meilleure rotation cyclique des figures (rangées par heure) sur les étiquettes (rangées par heure)."""
    if len(figs) != len(etiq): return None
    f = sorted(figs, key=lambda x: minutes(x["heure"])); e = sorted(etiq, key=lambda x: minutes(x["heure"]))
    n = len(f); best = min(range(n), key=lambda r: sum(ecart(minutes(f[(i + r) % n]["heure"]), minutes(e[i]["heure"])) for i in range(n)))
    return [(e[i], f[(i + best) % n]) for i in range(n)], sum(ecart(minutes(f[(i + best) % n]["heure"]), minutes(e[i]["heure"])) for i in range(n)) / n


def main():
    L = [json.load(open(p)) for p in sys.argv[1:3]]
    E = [x for x in Z.lire() if x["anneau"] in ("exterieur", "interieur")]
    lus = {}; journal = []
    for k, lec in enumerate(L):
        for tag, page in PAGES.items():
            for an in ("exterieur", "interieur"):
                et = [x for x in E if x["page"] == page and x["anneau"] == an and x["heure"]]
                r = apparier(lec.get(tag, {}).get(an, []), et)
                journal.append(dict(lecteur=k + 1, page=page, anneau=an, figures=len(lec.get(tag, {}).get(an, [])), etiquettes=len(et),
                                    ecart_moyen_minutes=None if r is None else round(r[1], 1)))
                if r is None: continue
                for e, f in r[0]: lus.setdefault((page, e["locus"]), {})[k] = f["vetue"]
    figs = []; communs = accord = 0
    for (page, locus), v in sorted(lus.items()):
        d = dict(page=page, locus=locus, lecteur_1=v.get(0), lecteur_2=v.get(1))
        if 0 in v and 1 in v and v[0] is not None and v[1] is not None:
            communs += 1
            if v[0] == v[1]: accord += 1; d["vetue"] = v[0]
        figs.append(d)
    json.dump(dict(traits=["vetue"], figures=figs, lues_par_les_deux=communs, accords=accord, appariement=journal),
              open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
    print("lues par les deux", communs, "accords", accord)
    for j in journal: print(j)


if __name__ == "__main__":
    main()
