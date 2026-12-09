#!/usr/bin/env python3
"""Procédé de fabrication : recopier un mot déjà écrit, avec parfois une retouche.
usage : fabriquer.py chercher N sortie.json | fabriquer.py evaluer REGLAGES.json sortie.json"""
import collections, json, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import batterie as B

# Retouches : (ce qu'on remplace, par quoi). "^" = début du mot, "$" = fin du mot.
RETOUCHES = [("e", "ee"), ("ee", "e"), ("ee", "eee"), ("ch", "sh"), ("sh", "ch"), ("k", "t"), ("t", "k"), ("a", "o"), ("o", "a"),
             ("ol", "or"), ("or", "ol"), ("al", "ar"), ("ar", "al"), ("ol", "al"), ("or", "ar"), ("dy$", "y$"), ("y$", "dy$"),
             ("aiin", "ain"), ("ain", "aiin"), ("^o", "^qo"), ("^qo", "^o"), ("^", "^o"), ("^ch", "^"), ("^", "^ch"), ("^", "^l"),
             ("ch", "che"), ("che", "ch"), ("k", "ckh"), ("t", "cth"), ("y$", "$"), ("$", "y$"), ("d", "l"), ("l", "r"), ("r", "l"),
             ("edy$", "ey$"), ("ey$", "edy$"), ("in$", "r$"), ("^d", "^"), ("^", "^d"), ("^s", "^"), ("^y", "^"), ("p", "t"), ("f", "k")]
INITIALES = ["d", "s", "y", "p", "t", "o", "q", "k"]
COUPES = ["aiin", "ain", "ar", "or", "al", "ol", "am", "dy", "s", "y"]
FINALES = [("y", "am"), ("in", "m"), ("r", "m"), ("l", "m"), ("", "g")]


def retoucher(w, r):
    for _ in range(8):
        a, b = r.choice(RETOUCHES); s = "^" + w + "$"
        pos = [i for i in range(len(s)) if s.startswith(a, i)]
        if not pos: continue
        i = r.choice(pos); n = (s[:i] + b + s[i + len(a):]).replace("^", "").replace("$", "")
        if 1 <= len(n) <= 12 and n != w: return n
    return w


def fabriquer(mise_en_page, reserve, R, graine):
    """mise_en_page : pour chaque page, liste des longueurs de lignes. reserve : liste de (mot, poids)."""
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []
    for lignes in mise_en_page:
        page = []; ecrits = []; fil = None
        for n in lignes:
            ligne = []
            j = -1
            while len(ligne) < n:
                j = len(ligne)
                u = r.random(); src = None; variante = False
                # Recopier à la suite : le mot qui suivait la source précédente.
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R.get("suite", 0.0):
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; k = min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1)))); src = h[k]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True   # toujours retouché : une variante du voisin
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]:
                    fil = r.randrange(len(ecrits)); src = ecrits[fil]
                if src is None: src = r.choices(mots_r, poids)[0]
                w = src
                if variante or r.random() > R["tel_quel"]:
                    w = retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = retoucher(w, r)
                # Accord avec le mot précédent : après un mot en -y, « o » initial devient « qo » ; après -r, -l, -n, -s, « qo » redevient « o ».
                if ligne and r.random() < R.get("accord", 0.0):
                    p = ligne[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(FINALES, len(FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                # Coupure : le mot est écrit en deux morceaux séparés par un blanc, devant un groupe final.
                if j < n - 1 and len(w) >= 4 and r.random() < R.get("coupure", 0.0):
                    for g in r.sample(COUPES, len(COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            ligne.append(w[:k]); ecrits.append(w[:k]); w = g; break
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page)
    return pages


def section(L, n_reserve):
    pages = B.voynich("ZL", L)
    mep = [[len([w for w in l if w]) for l in p] for p in pages]; mep = [[n for n in p if n] for p in mep]; mep = [p for p in mep if len(p) >= 2]
    c = collections.Counter(w for p in pages for l in p for w in l if w)
    return mep, c.most_common(n_reserve)


def note(m, inter):
    hors = [k for k in inter if not inter[k][0] <= m[k] <= inter[k][1]]
    dist = sum(max(0, inter[k][0] - m[k], m[k] - inter[k][1]) / (abs(inter[k][1] - inter[k][0]) + 1e-9) for k in inter)
    return hors, dist


def main():
    INT = json.load(open(os.path.join(ICI, "INTERVALLES.json")))
    if sys.argv[1] == "chercher":
        n = int(sys.argv[2]); r = random.Random(20261219); B.N_MEL = 8; essais = []
        base = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
        for t in range(n):
            if base and t:
                R = {k: (min(0.98, max(0.0, v * r.uniform(0.75, 1.3))) if isinstance(v, float) else v) for k, v in base.items()}
                R["reserve"] = max(10, int(base["reserve"] * r.uniform(0.7, 1.4)))
            elif base: R = dict(base)
            else:
                R = dict(haut=r.uniform(0.0, 0.04), gauche=r.uniform(0.0, 0.03), page=r.uniform(0.3, 0.6), tel_quel=r.uniform(0.3, 0.55),
                         deux_retouches=r.uniform(0.0, 0.4), marque_debut=r.uniform(0.6, 0.9), marque_fin=r.uniform(0.15, 0.3),
                         accord=r.uniform(0.2, 0.9), suite=r.uniform(0.08, 0.25), coupure=r.uniform(0.02, 0.25), reserve=r.choice((40, 80, 150)))
            mep, res = section("B", R["reserve"]); m = B.mesurer(fabriquer(mep, res, R, 1)); hors, d = note(m, INT["B"])
            essais.append(dict(reglages=R, hors=hors, distance=round(d, 3), mesures=m)); essais.sort(key=lambda e: (len(e["hors"]), e["distance"]))
            json.dump(essais, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
            print(t, len(hors), round(d, 2), hors, flush=True)
            if base and (len(hors), d) < (len(note(B.mesurer(fabriquer(*section("B", base["reserve"]), base, 1)), INT["B"])[0]), 1e9) and False: pass
        print("meilleur:", json.dumps(essais[0]["reglages"]))
    else:
        R = json.load(open(sys.argv[2])); out = {}
        for L, graines in (("B", (11, 12, 13)), ("A", (11, 12, 13))):
            mep, res = section(L, R["reserve"])
            for g in graines:
                m = B.mesurer(fabriquer(mep, res, R, g)); hors, d = note(m, INT[L]); out[f"{L}_graine{g}"] = dict(mesures=m, hors=hors)
                print(L, g, 11 - len(hors), "/ 11", hors, flush=True)
        json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
