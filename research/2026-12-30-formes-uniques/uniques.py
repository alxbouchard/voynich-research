#!/usr/bin/env python3
"""Étape 1 : classer les formes uniques des pages A. usage : uniques.py sortie.json [section]"""
import collections, json, os, random, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); FAB = os.path.join(ICI, "../2026-12-19-fabrication"); sys.path.insert(0, FAB)
_a = sys.argv; sys.argv = [sys.argv[0]]; os.environ.setdefault("SECTION", "A")
import fabriquer4 as F4
import fabriquer3 as F3
import batterie as B
sys.argv = _a
SIGNES = F3.SIGNES


def classer(pages, extra=None):
    mots = [w for p in pages for l in p for w in l if w]; c = collections.Counter(mots); V = set(c); freq = {w for w, n in c.items() if n >= 2}
    alphabet = sorted({s for w in V for s in SIGNES.findall(w)})
    def soudure(w): return any(w[:i] in V and w[i:] in V for i in range(1, len(w)))
    def voisine(w):
        s = SIGNES.findall(w)
        for i in range(len(s)):
            if "".join(s[:i] + s[i + 1:]) in freq: return True
            for a in alphabet:
                if a != s[i] and "".join(s[:i] + [a] + s[i + 1:]) in freq: return True
        for i in range(len(s) + 1):
            for a in alphabet:
                if "".join(s[:i] + [a] + s[i:]) in freq: return True
        return False
    cibles = extra if extra is not None else [w for w, n in c.items() if n == 1]
    cases = collections.Counter()
    for w in cibles:
        a, b = soudure(w), voisine(w); cases["les_deux" if a and b else "soudure" if a else "voisine" if b else "aucune"] += 1
    n = len(cibles); out = dict(formes=n, **{k: round(cases[k] / n, 3) for k in ("soudure", "voisine", "les_deux", "aucune")})
    out["soudure_au_total"] = round((cases["soudure"] + cases["les_deux"]) / n, 3); out["voisine_au_total"] = round((cases["voisine"] + cases["les_deux"]) / n, 3)
    if extra is None:
        out["longueur_moyenne_uniques"] = round(sum(len(SIGNES.findall(w)) for w in cibles) / n, 2)
        out["longueur_moyenne_frequentes"] = round(sum(len(SIGNES.findall(w)) * c[w] for w in freq) / sum(c[w] for w in freq), 2)
        u = set(cibles); pos = collections.Counter(); tot = collections.Counter()
        for p in pages:
            for l in p:
                for j, w in enumerate(l):
                    if not w: continue
                    r = "debut" if j == 0 else "fin" if j == len(l) - 1 else "milieu"; tot[r] += 1; pos[r] += w in u
        out["part_d_uniques_par_place"] = {r: round(pos[r] / tot[r], 3) for r in tot}
        out["part_formes_uniques"] = round(n / len(c), 3)
    return out, c


if __name__ == "__main__":
    L = sys.argv[2] if len(sys.argv) > 2 else "A"; res = {}
    vrai = B.voynich("ZL", L); res["voynich"], c = classer(vrai)
    R = json.load(open(os.path.join(FAB, "REGLAGES4_A.json" if L == "A" else "REGLAGES4b.json")))
    mep, reserve, V, marques = F4.section(L, R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(reserve))
    res["fabrique_version_4"], _ = classer(F4.fabriquer(mep, reserve, R, marques, 701))
    # formes de hasard : enchaînement à mémoire 2 appris sur tout le vocabulaire, mêmes longueurs que les formes uniques
    ch = F3.apprendre([(w, 1) for w in c]); r = random.Random(7); longs = [len(SIGNES.findall(w)) for w, n in c.items() if n == 1]; hasard = []
    # réservoir de formes tirées au hasard, rangées par longueur ; une longueur introuvable est remplacée par la plus proche
    reservoir = collections.defaultdict(list)
    for _ in range(200000):
        s = []; ctx = ["^", "^"]
        while len(s) < 12:
            k = ch.get(tuple(ctx))
            if not k: break
            x = r.choices(list(k), list(k.values()))[0]
            if x == "$": break
            s.append(x); ctx = [ctx[1], x]
        w = "".join(s)
        if w and w not in c: reservoir[len(s)].append(w)
    for n in longs:
        k = min(reservoir, key=lambda x: (abs(x - n), x)); hasard.append(r.choice(reservoir[k]))
    res["formes_de_hasard"], _ = classer(vrai, extra=hasard)
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for k, v in res.items(): print(k, v)
