#!/usr/bin/env python3
"""Seconde version : les retouches suivent une grille de formation des mots en douze cases.
usage : fabriquer2.py chercher N sortie.json [base.json] | evaluer REGLAGES2.json sortie.json | ajusterA REGLAGES2.json N sortie.json"""
import collections, json, os, random, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import batterie as B

CASES = [["q", "s", "d"], ["o", "y"], ["l", "r"], ["t", "k", "p", "f"], ["ch", "sh"], ["cth", "ckh", "cph", "cfh"],
         ["eee", "ee", "e"], ["s", "d"], ["o", "a"], ["iii", "ii", "i"], ["d", "l", "r", "m", "n"], ["y"]]


def lire(w):
    """Découpe un mot en une ou deux passes de douze cases. Retourne (passes, reste)."""
    passes = []; s = w
    for _ in range(2):
        if not s: break
        p = [""] * 12
        for k, sig in enumerate(CASES):
            for g in sig:
                if s.startswith(g): p[k] = g; s = s[len(g):]; break
        if not any(p): break
        passes.append(p)
    return passes, s


def ecrire(passes, reste=""):
    return "".join("".join(p) for p in passes) + reste


def poids_cases(reserve):
    c = [collections.Counter() for _ in CASES]
    for w, n in reserve:
        ps, _ = lire(w)
        for p in ps:
            for k, g in enumerate(p): c[k][g] += n
    return [{g: c[k][g] + 1 for g in CASES[k] + [""]} for k in range(12)]


def enchainements(w):
    """Couples de signes voisins d'un mot, avec début et fin."""
    ps, reste = lire(w); sig = ["^"] + [g for p in ps for g in p if g] + ([reste] if reste else []) + ["$"]
    return list(zip(sig, sig[1:]))


def habitudes(reserve):
    return {c for w, _ in reserve for c in enchainements(w)}


def permis(w, H):
    return bool(w) and all(c in H for c in enchainements(w))


def retoucher(w, r, P, H):
    """Change une case ; n'accepte que des enchaînements de signes déjà présents dans la réserve."""
    ps, reste = lire(w)
    if not ps: return w
    for _ in range(12):
        i = r.randrange(len(ps)); k = r.randrange(12); opts = [g for g in P[k] if g != ps[i][k]]
        g = r.choices(opts, [P[k][x] for x in opts])[0]
        q = [list(p) for p in ps]; q[i][k] = g; n = ecrire(q, reste)
        if 1 <= len(n) <= 12 and n != w and permis(n, H): return n
    return w


def fabriquer(mise_en_page, reserve, R, graine):
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; P = poids_cases(reserve); H = habitudes(reserve); pages = []
    for lignes in mise_en_page:
        page = []; ecrits = []; fil = None
        for n in lignes:
            ligne = []
            while len(ligne) < n:
                j = len(ligne); u = r.random(); src = None; variante = False
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R["suite"]:
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]:
                    fil = r.randrange(len(ecrits)); src = ecrits[fil]
                if src is None: src = r.choices(mots_r, poids)[0]
                w = src
                if variante or r.random() > R["tel_quel"]:
                    w = retoucher(w, r, P, H)
                    if r.random() < R["deux_retouches"]: w = retoucher(w, r, P, H)
                ps, reste = lire(w)
                if ps:
                    if ligne and r.random() < R["accord"]:      # accord avec le mot précédent, sur les cases 1 et 2
                        p = ligne[-1]
                        if p.endswith("y") and ps[0][0] == "" and ps[0][1] == "o": ps[0][0] = "q"
                        elif p and p[-1] in "rlns" and ps[0][0] == "q": ps[0][0] = ""
                    if j == 0 and r.random() < R["marque_debut"]:   # marque de début : case 1, 2 ou 4
                        k, g = r.choice(((0, "d"), (0, "s"), (1, "y"), (3, "p"), (3, "t"), (0, "d"), (0, "s")))
                        if ps[0][k] != g and not (k == 0 and ps[0][0] == "q" and r.random() < 0.5): ps[0][k] = g
                    if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:   # marque de fin : case 11 en m
                        ps[-1][10] = "m"; ps[-1][11] = ""
                        if not ps[-1][8]: ps[-1][8] = "a"
                    nouveau = ecrire(ps, reste)
                    if permis(nouveau, H) or ((j == 0 or j == n - 1) and nouveau): w = nouveau      # les marques de début et de fin peuvent créer un enchaînement neuf
                    ps, reste = lire(w)
                    if ps and j < n - 1 and r.random() < R["coupure"]:   # coupure devant les cases 9 à 12
                        a = "".join(ps[-1][:8]) if len(ps) == 1 else ecrire(ps[:-1]) + "".join(ps[-1][:8]); b = "".join(ps[-1][8:]) + reste
                        if len(a) >= 2 and len(b) >= 1:
                            ligne.append(a); ecrits.append(a); w = b
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page)
    return pages


def section(L, n_reserve):
    pages = B.voynich("ZL", L)
    mep = [[len([w for w in l if w]) for l in p] for p in pages]; mep = [[n for n in p if n] for p in mep]; mep = [p for p in mep if len(p) >= 2]
    c = collections.Counter(w for p in pages for l in p for w in l if w)
    return mep, c.most_common(n_reserve), set(c)


def mesurer(L, R, graine):
    mep, res, V = section(L, R["reserve"]); p = fabriquer(mep, res, R, graine); m = B.mesurer(p)
    fab = [w for pg in p for l in pg for w in l]
    m["mots_existants"] = round(sum(w in V for w in fab) / len(fab), 4); m["formes_existantes"] = round(sum(w in V for w in set(fab)) / len(set(fab)), 4)
    return m


def note(m, inter):
    hors = [k for k in inter if not inter[k][0] <= m[k] <= inter[k][1]]
    return hors, sum(max(0, inter[k][0] - m[k], m[k] - inter[k][1]) / (abs(inter[k][1] - inter[k][0]) + 1e-9) for k in inter)


def varier(base, r, cles=None):
    R = dict(base)
    for k, v in base.items():
        if cles and k not in cles: continue
        if k == "variantes_jetables": continue
        if k == "reserve": R[k] = max(20, int(v * r.uniform(0.7, 1.4)))
        else: R[k] = min(0.98, max(0.0, v * r.uniform(0.7, 1.35)))
    return R


def main():
    INT = json.load(open(os.path.join(ICI, "INTERVALLES2.json"))); mode = sys.argv[1]
    if mode in ("chercher", "ajusterA"):
        L = "B" if mode == "chercher" else "A"; r = random.Random(20261220); B.N_MEL = 8
        if mode == "chercher":
            n = int(sys.argv[2]); sortie = sys.argv[3]; base = json.load(open(sys.argv[4] if len(sys.argv) > 4 else os.path.join(ICI, "REGLAGES.json"))); cles = None
        else:
            base = json.load(open(sys.argv[2])); n = int(sys.argv[3]); sortie = sys.argv[4]; cles = ("marque_debut", "suite", "tel_quel")
        essais = []
        for t in range(n):
            R = dict(base) if t == 0 else varier(base, r, cles)
            if mode == "ajusterA" and t: R = {**base, **{k: min(0.98, max(0.0, base[k] * r.uniform(0.2, 1.2))) for k in cles}}
            m = mesurer(L, R, 1); hors, d = note(m, INT[L])
            essais.append(dict(reglages=R, hors=hors, distance=round(d, 3), mesures=m)); essais.sort(key=lambda e: (len(e["hors"]), e["distance"]))
            json.dump(essais, open(sortie, "w"), ensure_ascii=False, indent=1); print(t, len(hors), round(d, 2), hors, flush=True)
    else:
        R = json.load(open(sys.argv[2])); out = {}
        RA = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
        for nom, L, RR in (("B", "B", R), ("A_sans_retouche", "A", R)) + ((("A_trois_reglages", "A", RA),) if RA else ()):
            for g in (11, 12, 13):
                m = mesurer(L, RR, g); hors, d = note(m, INT[L]); out[f"{nom}_graine{g}"] = dict(mesures=m, hors=hors)
                print(nom, g, len(INT[L]) - len(hors), "/", len(INT[L]), hors, flush=True)
        json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
