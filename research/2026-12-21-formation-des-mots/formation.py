#!/usr/bin/env python3
"""Quelle règle prédit le mieux les formes nouvelles ? usage : formation.py sortie.json"""
import collections, json, math, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "../..")
for d in ("2026-12-08-message-ou-generateur", "2026-12-13-autres-decoupages", "2026-12-19-fabrication"): sys.path.insert(0, os.path.join(ICI, "..", d))
from commun import lire_ivtff, normaliser, decouper
import decoupages as D
_a = sys.argv; sys.argv = [sys.argv[0]]
import fabriquer2 as G
sys.argv = _a
N_ECH = 20000; EPS = 0.01


class Chaine:
    def __init__(self, formes, k, signes, alphabet):
        self.k = k; self.sig = signes; self.c = collections.defaultdict(collections.Counter); self.A = sorted(alphabet) + ["$"]
        for w in formes:
            s = ["^"] * k + signes(w) + ["$"]
            for i in range(k, len(s)): self.c[tuple(s[i - k:i])][s[i]] += 1
    def p(self, w):
        s = ["^"] * self.k + self.sig(w) + ["$"]; lp = 0.0
        for i in range(self.k, len(s)):
            c = self.c.get(tuple(s[i - self.k:i]), {}); lp += math.log2((c.get(s[i], 0) + 0.05) / (sum(c.values()) + 0.05 * len(self.A)))
        return 2 ** lp
    def tirer(self, r):
        s = ["^"] * self.k; out = []
        while len(out) < 15:
            c = self.c.get(tuple(s[-self.k:]))
            if not c: break
            x = r.choices(list(c), list(c.values()))[0]
            if x == "$": break
            out.append(x); s.append(x)
        return "".join(out)


class Grille:
    def __init__(self, formes):
        self.P = [collections.Counter() for _ in range(12)]; self.np = collections.Counter()
        for w in formes:
            ps, reste = G.lire(w)
            if reste or not ps: continue
            self.np[len(ps)] += 1
            for p in ps:
                for k, g in enumerate(p): self.P[k][g] += 1
        self.tot = [sum(c.values()) for c in self.P]
    def p(self, w):
        ps, reste = G.lire(w)
        if reste or not ps or G.ecrire(ps) != w: return 0.0
        v = self.np[len(ps)] / sum(self.np.values())
        for p in ps:
            for k, g in enumerate(p): v *= self.P[k][g] / self.tot[k]
        return v
    def tirer(self, r):
        n = r.choices(list(self.np), list(self.np.values()))[0]
        return "".join(r.choices(list(c), list(c.values()))[0] for _ in range(n) for c in self.P)


class DebutFin:
    def __init__(self, formes):
        a = decouper(collections.Counter(formes), bits_par_signe=8.0)
        self.Pd = collections.Counter(v[0] for v in a.values() if v[1]); self.Pf = collections.Counter(v[1] for v in a.values() if v[1])
        self.nd, self.nf = sum(self.Pd.values()), sum(self.Pf.values())
    def p(self, w):
        return sum(self.Pd.get(w[:i], 0) / self.nd * self.Pf.get(w[i:], 0) / self.nf for i in range(1, len(w)))
    def tirer(self, r):
        return r.choices(list(self.Pd), list(self.Pd.values()))[0] + r.choices(list(self.Pf), list(self.Pf.values()))[0]


class Retouche:
    """Un mot connu, modifié d'un signe. Les poids des modifications viennent des paires de formes connues à un signe d'écart."""
    def __init__(self, formes, signes, alphabet):
        self.sig = signes; self.F = list(formes); self.A = sorted(alphabet); V = set(formes)
        self.q = collections.Counter()
        for w in self.F:
            for op, n in self.voisins(w):
                if n in V: self.q[op] += 1
        self.Z = {w: sum(self.q.get(op, 0) + 0.01 for op, _ in self.voisins(w)) for w in self.F}
        self.inv = collections.defaultdict(float)
    def voisins(self, w):
        s = self.sig(w); out = []
        for i in range(len(s)):
            out.append((("retire", s[i]), "".join(s[:i] + s[i + 1:])))
            for a in self.A:
                if a != s[i]: out.append((("remplace", s[i], a), "".join(s[:i] + [a] + s[i + 1:])))
        for i in range(len(s) + 1):
            for a in self.A: out.append((("ajoute", a), "".join(s[:i] + [a] + s[i:])))
        return [(op, n) for op, n in out if n]
    def preparer(self, cibles):
        C = set(cibles)
        for w in self.F:
            for op, n in self.voisins(w):
                if n in C: self.inv[n] += (self.q.get(op, 0) + 0.01) / self.Z[w] / len(self.F)
    def p(self, w): return self.inv.get(w, 0.0)
    def tirer(self, r):
        w = r.choice(self.F); v = self.voisins(w)
        return r.choices([n for _, n in v], [self.q.get(op, 0) + 0.01 for op, _ in v])[0]


def etudier(pages, signes, avec_grille):
    r = random.Random(20261221)
    m1 = [w for p in pages[0::2] for l in p for w in l if w]; m2 = [w for p in pages[1::2] for l in p for w in l if w]
    V1, V2 = set(m1), set(m2); neuves = sorted(V2 - V1); alphabet = {s for w in V1 for s in signes(w)}
    neuves = [w for w in neuves if all(s in alphabet for s in signes(w))]
    regles = {f"enchainement_memoire_{k}": Chaine(V1, k, signes, alphabet) for k in (1, 2, 3)}
    if avec_grille: regles["grille_douze_cases"] = Grille(V1)
    regles["debut_plus_fin"] = DebutFin(V1); ret = Retouche(V1, signes, alphabet); ret.preparer(neuves); regles["une_retouche"] = ret
    secours = regles["enchainement_memoire_1"]
    out = dict(formes_premiere_moitie=len(V1), formes_seconde_moitie=len(V2), formes_nouvelles=len(neuves), regles={})
    for nom, R in regles.items():
        ps = [R.p(w) for w in neuves]
        surprise = -sum(math.log2((1 - EPS) * p + EPS * secours.p(w)) for p, w in zip(ps, neuves)) / len(neuves)
        ech = [R.tirer(r) for _ in range(N_ECH)]; nouv = [w for w in ech if w and w not in V1]
        out["regles"][nom] = dict(surprise_bits=round(surprise, 2), formes_nouvelles_atteintes=round(sum(p > 0 for p in ps) / len(neuves), 3),
                                  justesse=round(sum(w in V2 for w in nouv) / max(1, len(nouv)), 4), part_de_nouveaute=round(len(nouv) / N_ECH, 3))
    return out


def main():
    res = {}
    for tr, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pages = lire_ivtff(os.path.join(RACINE, "voynich_20261028/data", f))
        for L in "BA":
            res[f"voynich_{tr}_{L}"] = etudier([p["lignes"] for p in pages if p["langue"] == L], D.SIGNES.findall, True)
            print(f"voynich_{tr}_{L}", json.dumps(res[f"voynich_{tr}_{L}"], ensure_ascii=False), flush=True)
    pl = [[w for w in map(normaliser, l.split()) if w] for l in open(os.path.join(RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8")]
    pl = [l for l in pl if l]; res["latin_pline16"] = etudier([pl[i:i + 30] for i in range(0, len(pl), 30)], list, False)
    print("latin_pline16", json.dumps(res["latin_pline16"], ensure_ascii=False))
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
