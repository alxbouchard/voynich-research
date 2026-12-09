#!/usr/bin/env python3
"""Fusion de signes interchangeables et dépendance entre mots voisins. usage : fusion.py sortie.json"""
import collections, json, math, os, random, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.join(ICI, "../.."); FAB = os.path.join(ICI, "../2026-12-19-fabrication"); sys.path.insert(0, FAB)
_a = sys.argv; sys.argv = [sys.argv[0]]; os.environ.setdefault("SECTION", "A")
import batterie as B
import fabriquer4 as F4
import fabriquer3 as F3
sys.argv = _a
SIGNES = F3.SIGNES; N_MEL = 5; N_HASARD = 200
FINS = ["iin", "in", "ir", "r", "l"]; GROUPES = [["ch", "sh", "cth", "ckh"], ["k", "t"], ["d", "s"]]


def fusionner(pages, fins, groupes):
    rx = re.compile("(" + "|".join(sorted(map(re.escape, fins), key=len, reverse=True)) + ")$") if fins else None
    carte = {s: f"<{i}>" for i, g in enumerate(groupes) for s in g}; cache = {}
    def f(w):
        if w not in cache:
            x = rx.sub("#", w) if rx else w; fin = x.endswith("#"); x = x[:-1] if fin else x
            cache[w] = "".join(carte.get(s, s) for s in SIGNES.findall(x)) + ("#" if fin else "")
        return cache[w]
    return [[[f(w) for w in l if w] for l in p] for p in pages]


def gain_predictif(train, test):
    """Bits par mot économisés en connaissant le mot précédent, sur des pages non vues (lissage de Witten-Bell)."""
    uni = collections.Counter(w for p in train for l in p for w in l); n = sum(uni.values()); V = len(uni) + 1
    suiv = collections.defaultdict(collections.Counter)
    for p in train:
        for l in p:
            for a, b in zip(l, l[1:]): suiv[a][b] += 1
    g = 0.0; k = 0
    for p in test:
        for l in p:
            for a, b in zip(l, l[1:]):
                pu = (uni.get(b, 0) + 1) / (n + V); c = suiv.get(a)
                if c:
                    tot = sum(c.values()); lam = tot / (tot + len(c)); pb = lam * c.get(b, 0) / tot + (1 - lam) * pu
                else: pb = pu
                g += math.log2(pb / pu); k += 1
    return g / k


def dependance(pages, r):
    pages = [[[w for w in l if w] for l in p] for p in pages]
    def deux_sens(pp): return (gain_predictif(pp[0::2], pp[1::2]) + gain_predictif(pp[1::2], pp[0::2])) / 2
    obs = deux_sens(pages); nul = 0
    for _ in range(N_MEL):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]; r.shuffle(mots); it = iter(mots); mp.append([[next(it) for _ in l] for l in p])
        nul += deux_sens(mp) / N_MEL
    return obs - nul


def formes(pages): return len({w for p in pages for l in p for w in l if w})


def etudier(pages, hasard, r):
    avant = dependance(pages, r); fp = fusionner(pages, FINS, GROUPES); apres = dependance(fp, r)
    out = dict(formes_avant=formes(pages), formes_apres=formes(fp), dependance_avant=round(avant, 4), dependance_apres=round(apres, 4), rapport=round(apres / avant, 2) if avant > 0 else None)
    if hasard:
        mots = [w for p in pages for l in p for w in l if w]; cs = collections.Counter(s for w in mots for s in SIGNES.findall(w)); tot = sum(cs.values())
        frequents = [s for s, n in cs.items() if n / tot >= 0.01]
        cf = collections.Counter()
        for w in mots:
            for k in (1, 2, 3):
                if len(w) > k: cf[w[-k:]] += 1
        fins12 = [f for f, _ in cf.most_common(12)]; vals = []; nf = []
        for _ in range(N_HASARD):
            s = r.sample(frequents, 8); g = [s[:4], s[4:6], s[6:8]]; f5 = r.sample(fins12, 5); q = fusionner(pages, f5, g)
            vals.append(dependance(q, r)); nf.append(formes(q))
        vals.sort()
        out["hasard"] = dict(mediane=round(vals[len(vals) // 2], 4), p95=round(vals[int(0.95 * len(vals))], 4), max=round(vals[-1], 4),
                             rang_de_la_fusion_testee=round(sum(v < apres for v in vals) / len(vals), 3), formes_mediane=sorted(nf)[len(nf) // 2])
    return out


def main():
    r = random.Random(20270102); res = {}
    for tr in ("ZL", "IT"):
        for L in "AB":
            res[f"voynich_{tr}_{L}"] = etudier(B.voynich(tr, L), True, r); print(f"voynich_{tr}_{L}", res[f"voynich_{tr}_{L}"], flush=True)
    tl = [l.split() for l in open(os.path.join(RACINE, "voynich_phase6/data/timm_generated_text.txt")) if l.strip()]
    res["timm"] = etudier([tl[i:i + 30] for i in range(0, len(tl), 30)], False, r); print("timm", res["timm"], flush=True)
    R = json.load(open(os.path.join(FAB, "REGLAGES6_A.json")))
    for L in "AB":
        mep, reserve, V, marques = F4.section(L, R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(reserve))
        res[f"fabrique_v6_{L}"] = etudier(F4.fabriquer(mep, reserve, R, marques, 2001), False, r); print(f"fabrique_v6_{L}", res[f"fabrique_v6_{L}"], flush=True)
    from commun import normaliser
    pl = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    pl = [l for l in pl if l]; res["latin_pline16"] = dict(dependance=round(dependance([pl[i:i + 30] for i in range(0, len(pl), 30)], r), 4)); print("latin", res["latin_pline16"])
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur")); main()
