#!/usr/bin/env python3
"""Exploratoire, ajouté à la relecture. Le lien entre mots voisins passe-t-il par le bord des mots ?
On échange des mots à l'intérieur de chaque page et on regarde ce qui reste de F.
  bords 1    seuls s'échangent des mots qui ont le même premier et le même dernier caractère ;
  bords 2    seuls s'échangent des mots qui ont les mêmes deux premiers et les mêmes deux derniers caractères ;
  temoin 1, temoin 2    les mots que l'échange précédent a changés sont redistribués entre les mêmes places, sans regarder leurs bords ;
  ligne      mots mélangés dans leur ligne, le premier et le dernier restant à leur place.
Dans les échanges « bords », la suite des débuts et des fins de mots ne change pas. Si le lien ne tenait qu'à elle, F ne changerait pas. S'il
tenait seulement aux mots entiers, F baisserait autant que chez le témoin, où autant de mots changent, à très peu près.
usage : python3 -B echanges.py ECHANGES.json    (un processus par cœur)"""
import collections, json, multiprocessing, os, random, sys
import controles as C            # noqa: E402

N = 20                           # versions par sorte d'échange ; mélanges de référence
SORTES = ("bords 1", "temoin 1", "bords 2", "temoin 2", "ligne")
MESURES = ("F", "F_autres_par_couple", "F_longs")
MANUSCRIT_B = ("coupee B", "recollee B", "IT B")
TEXTES = list(MANUSCRIT_B) + [f"{v} B {g}" for v in ("v6", "v7", "v7_accord_100") for g in (2001, 2002, 2003)] + ["timm", "latin_pline16", "naibbe_pline16", "coupee A", "recollee A", "IT A"]


def charger(nom):
    q = nom.split()
    if not q[0].startswith("v"): return C.nettoyer(C.texte(*q))
    R = json.load(open(os.path.join(C.D.FAB, f"REGLAGES{q[0][1]}_A.json"))); R = dict(R, accord=1.0) if q[0].endswith("accord_100") else R
    return C.nettoyer(C.fabriquer(R, q[1], "coupee", [int(q[2])])[0])


def bords(w, k): return w[:k], w[-k:]


def permuter(pages, groupes, r):
    """Dans chaque page, mélange les mots entre les places d'un même groupe. groupes(page, ligne, rang, mot) renvoie le groupe, ou None."""
    out = []
    for ip, p in enumerate(pages):
        m = [w for l in p for w in l]; g = collections.defaultdict(list); i = 0
        for il, l in enumerate(p):
            for j, w in enumerate(l):
                x = groupes(ip, il, j, w)
                if x is not None: g[x].append(i)
                i += 1
        avant = sorted(m)
        for q in g.values():
            v = [m[i] for i in q]; r.shuffle(v)
            for i, w in zip(q, v): m[i] = w
        assert sorted(m) == avant; it = iter(m); out.append([[next(it) for _ in l] for l in p])
    return out


def echanger(pages, sorte, r):
    if sorte == "ligne": return permuter(pages, lambda ip, il, j, w: il if 0 < j < len(pages[ip][il]) - 1 else None, r)
    quoi, k = sorte.split(); k = int(k); t = permuter(pages, lambda ip, il, j, w: bords(w, k), r)
    assert all(bords(v, k) == bords(w, k) for p, q in zip(pages, t) for a, b in zip(p, q) for v, w in zip(a, b))
    return t if quoi == "bords" else permuter(pages, lambda ip, il, j, w: 0 if t[ip][il][j] != w else None, r)


def tache(nom):
    pages = charger(nom); voc = {w for p in pages for l in p for w in l}; mots = sum(len(l) for p in pages for l in p); r = random.Random(nom + " reference")
    idx = C.partager(len(pages), "alternee", None); z = [C.deux_sens(C.melanger(pages, r), voc, idx) for _ in range(N)]; nul = {m: sum(x[m] for x in z) / N for m in MESURES}
    o = C.deux_sens(pages, voc, idx); res = {"texte": {m: round(o[m] - nul[m], 6) for m in MESURES}}
    for s in SORTES:             # le témoin repart de la même graine que son échange : il redistribue exactement les mots que celui-ci a changés
        L = [echanger(pages, s, random.Random(f"{nom} {s.split()[-1]} {i}")) for i in range(N)]; X = [C.deux_sens(t, voc, idx) for t in L]
        change = sum(v != w for t in L for p, q in zip(pages, t) for a, b in zip(p, q) for v, w in zip(a, b)) / (N * mots)
        x = {m: [round(f(y[m] for y in X) - nul[m], 6) for f in (lambda v: sum(v) / N, min, max)] for m in MESURES}
        x.update(part_des_mots_changes=round(change, 4), part_de_F_gardee=round(x["F"][0] / res["texte"]["F"], 4), versions_au_moins_egales_au_texte=sum(y["F"] >= o["F"] for y in X))
        if s == "bords 2" and nom in MANUSCRIT_B:       # le résultat tient-il sur d'autres partitions des pages ? Même référence des deux côtés : elle s'annule
            ecarts = []; sup = 0
            for g in range(10):
                ix = C.partager(len(pages), "hasard", random.Random(200 + g)); a = C.deux_sens(pages, voc, ix)["F"]; b = [C.deux_sens(t, voc, ix)["F"] for t in L]
                ecarts.append(a - sum(b) / N); sup += a > max(b)
            x["sur_10_partitions_au_hasard"] = dict(ecart_moyen=round(sum(ecarts) / 10, 6), partitions_ou_le_texte_depasse_ses_versions=sup)
        res[s] = x
    return nom, res


def main():
    res = {}
    with multiprocessing.Pool() as pool:
        for nom, x in pool.imap(tache, TEXTES, chunksize=1):
            res[nom] = x
            print(f"{nom:20s} F {x['texte']['F']:.3f}  " + "  ".join(f"{s}: {y['part_de_F_gardee']:.0%} [{y['F'][1]:.3f},{y['F'][2]:.3f}], changés {y['part_des_mots_changes']:.0%}, >= texte {y['versions_au_moins_egales_au_texte']}"
                  for s, y in ((s, x[s]) for s in SORTES)), x["bords 2"].get("sur_10_partitions_au_hasard", ""), flush=True)
    json.dump(dict(lecture="texte : valeur du texte ; échanges : [moyenne, minimum, maximum] de ses versions échangées, mélanges de référence retranchés", versions_par_echange=N, resultats=res),
              open(sys.argv[1] if len(sys.argv) > 1 else "ECHANGES.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
