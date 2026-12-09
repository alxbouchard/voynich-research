#!/usr/bin/env python3
"""Troisième version : une retouche garde le début du mot recopié et le termine selon l'enchaînement habituel des signes
(chaque signe dépend des deux précédents, appris sur les mots de départ). Le reste est celui de la première version.
usage : fabriquer3.py chercher N sortie.json base.json | evaluer REGLAGES3.json sortie.json"""
import collections, json, os, random, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import batterie as B
_a = sys.argv; sys.argv = [sys.argv[0]]
import fabriquer as F1
import fabriquer2 as F2
sys.argv = _a
SIGNES = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")
CHAINE = {}


def apprendre(reserve):
    c = collections.defaultdict(collections.Counter)
    for w, _ in reserve:
        s = ["^", "^"] + SIGNES.findall(w) + ["$"]
        for i in range(2, len(s)): c[(s[i - 2], s[i - 1])][s[i]] += 1
    return c


def retoucher(w, r):
    s = SIGNES.findall(w)
    for _ in range(8):
        k = r.randrange(0, len(s)); out = s[:k]; ctx = (["^", "^"] + out)[-2:]
        while len(out) < 10:
            c = CHAINE.get(tuple(ctx))
            if not c: break
            x = r.choices(list(c), list(c.values()))[0]
            if x == "$": break
            out.append(x); ctx = [ctx[1], x]
        n = "".join(out)
        if n and n != w: return n
    return w


F1.retoucher = retoucher


def mesurer(L, R, graine):
    global CHAINE
    mep, res, V = F2.section(L, R["reserve"]); CHAINE.clear(); CHAINE.update(apprendre(res))
    p = F1.fabriquer(mep, res, R, graine); m = B.mesurer(p); fab = [w for pg in p for l in pg for w in l]
    m["mots_existants"] = round(sum(w in V for w in fab) / len(fab), 4); m["formes_existantes"] = round(sum(w in V for w in set(fab)) / len(set(fab)), 4)
    return m


def main():
    INT = json.load(open(os.path.join(ICI, "INTERVALLES2.json")))
    if sys.argv[1] == "chercher":
        n = int(sys.argv[2]); base = json.load(open(sys.argv[4])); r = random.Random(20261222); B.N_MEL = 8; essais = []
        SEC = sys.argv[5] if len(sys.argv) > 5 else "B"
        for t in range(n):
            R = dict(base) if t == 0 else F2.varier(base, r)
            m = mesurer(SEC, R, 1); hors, d = F2.note(m, INT[SEC])
            essais.append(dict(reglages=R, hors=hors, distance=round(d, 3), mesures=m)); essais.sort(key=lambda e: (len(e["hors"]), e["distance"]))
            json.dump(essais, open(sys.argv[3], "w"), ensure_ascii=False, indent=1); print(t, len(hors), round(d, 2), hors, flush=True)
    else:
        R = json.load(open(sys.argv[2])); out = {}
        plan = (("B", "B"), ("A_sans_retouche", "A")) if len(sys.argv) < 5 else tuple((f"{L}_reglages_{sys.argv[4]}", L) for L in "AB")
        for nom, L in plan:
            for g in ((11, 12, 13) if len(sys.argv) < 5 else (21, 22, 23)):
                m = mesurer(L, R, g); hors, d = F2.note(m, INT[L]); out[f"{nom}_graine{g}"] = dict(mesures=m, hors=hors)
                print(nom, g, len(INT[L]) - len(hors), "/", len(INT[L]), hors, flush=True)
        json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
