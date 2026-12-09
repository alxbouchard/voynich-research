#!/usr/bin/env python3
"""Quatrième version : version 3 + débuts de ligne et de paragraphe corrigés.
usage : fabriquer4.py chercher N sortie.json | evaluer REGLAGES4.json sortie.json"""
import collections, json, os, random, re, statistics, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, "../2026-12-26-debuts-de-ligne"))
_a = sys.argv; sys.argv = [sys.argv[0]]
import batterie as B
import fabriquer as F1
import fabriquer2 as F2
import fabriquer3 as F3
import debuts as D
sys.argv = _a
SIGNES = F3.SIGNES


def section(L, n_reserve):
    pages = [p for p in D.lire(os.path.join(D.RACINE, "voynich_20261028/data/ZL3b-n.txt")) if p["langue"] == L]
    mep = [[(len([w for w in l if w]), para) for para, l in p["lignes"]] for p in pages]; mep = [[x for x in p if x[0]] for p in mep]; mep = [p for p in mep if len(p) >= 2]
    c = collections.Counter(w for p in pages for _, l in p["lignes"] for w in l if w)
    r = D.roles(pages); prem = lambda w: SIGNES.findall(w)[0]
    fo = collections.Counter(map(prem, r["ordinaire"])); no = sum(fo.values()); marques = {}
    for role in ("debut", "paragraphe"):
        f = collections.Counter(map(prem, r[role])); n = sum(f.values())
        marques[role] = {s: f[s] / n - fo[s] / no for s in f if f[s] / n - fo[s] / no > 0.01}
    return mep, c.most_common(n_reserve), set(c), marques


NOYAU = 50   # nombre de mots favoris


def mot_neuf(r):
    out = []; ctx = ["^", "^"]
    while len(out) < 10:
        c = F3.CHAINE.get(tuple(ctx))
        if not c: break
        x = r.choices(list(c), list(c.values()))[0]
        if x == "$": break
        out.append(x); ctx = [ctx[1], x]
    return "".join(out)


def fabriquer(mep, reserve, R, marques, graine):
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []
    par_signe = collections.defaultdict(list)
    for w, n in reserve: par_signe[SIGNES.findall(w)[0]].append((w, n))
    def tirer_marque(role):
        m = marques[role]; return r.choices(list(m), list(m.values()))[0]
    for lignes in mep:
        page = []; ecrits = []; fil = None; modele = []; idx_modeles = []; jetables = R.get("variantes_jetables", 0)
        for n, para in lignes:
            ligne = []
            while len(ligne) < n:
                j = len(ligne); u = r.random(); src = None; variante = False
                src_modele = True; direct = False
                if r.random() < R.get("noyau", 0.0):            # version 7 : revenir à l'un des mots favoris, écrit tel quel
                    k = min(NOYAU, len(mots_r)); src = r.choices(mots_r[:k], poids[:k])[0]; direct = True; fil = None
                elif fil is not None and fil + 1 < len(ecrits) - 1 and (not jetables or modele[fil + 1]) and r.random() < R["suite"]:
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"] and (not jetables or idx_modeles):
                    fil = r.choice(idx_modeles) if jetables else r.randrange(len(ecrits)); src = ecrits[fil]   # version 6 : seuls les mots habituels servent de modèles
                if src is None: src = r.choices(mots_r, poids)[0]
                w = src
                if direct: pass
                elif r.random() < R.get("neuf", 0.0):          # version 5 : inventer un mot neuf selon l'enchaînement habituel des signes
                    w = mot_neuf(r) or w
                elif variante or r.random() > R["tel_quel"]:
                    w = F3.retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = F3.retoucher(w, r)
                if ligne and r.random() < R["accord"]:
                    p = ligne[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and n > 1:
                    if para and marques["paragraphe"] and r.random() < R["marque_paragraphe"]:
                        w = tirer_marque("paragraphe") + w                      # signe orné devant un mot ordinaire
                    elif not para and marques["debut"] and r.random() < R["marque_debut"]:
                        s = tirer_marque("debut")
                        if r.random() < 0.5:                                    # mot choisi : un mot qui commence déjà par ce signe
                            cand = [x for x in ecrits if x.startswith(s)]
                            if cand and r.random() < 0.5: w = r.choice(cand)
                            elif par_signe[s]: w = r.choices([x for x, _ in par_signe[s]], [k for _, k in par_signe[s]])[0]
                            else: w = s + w
                        elif not w.startswith(s): w = s + w                     # signe ajouté, jamais remplacé
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w): ligne.append(w[:k]); ecrits.append(w[:k]); modele.append(False); w = g; src = None; break
                ligne.append(w); ecrits.append(w); modele.append(w == src and not variante)
                if modele[-1]: idx_modeles.append(len(ecrits) - 1)
            page.append(ligne)
        pages.append(page)
    return pages


def mesurer(L, R, graine):
    mep, res, V, marques = section(L, R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(res))
    p = fabriquer(mep, res, R, marques, graine); m = B.mesurer(p); fab = [w for pg in p for l in pg for w in l]
    m["mots_existants"] = round(sum(w in V for w in fab) / len(fab), 4); m["formes_existantes"] = round(sum(w in V for w in set(fab)) / len(set(fab)), 4)
    return m


SEC = os.environ.get("SECTION", "B")
bruit = json.load(open(os.path.join(ICI, "BRUIT.json")))[SEC]
CIBLE = {m: b["voynich_ZL"] for m, b in bruit["bilan"].items()}
SD = {m: max(1e-6, statistics.pstdev(t[m] for t in bruit["tirages"])) for m in CIBLE}
PLANCHER = float(os.environ.get("PLANCHER", "0"))   # part de la valeur cible servant de plancher à l'écart-type
cout = lambda m: sum(((m[k] - CIBLE[k]) / max(SD[k], PLANCHER * abs(CIBLE[k]))) ** 2 for k in CIBLE)

if __name__ == "__main__":
    if sys.argv[1] == "chercher":
        n = int(sys.argv[2]); r = random.Random(20261227); B.N_MEL = 8
        best = json.load(open(os.path.join(ICI, os.environ.get("DEPART", "REGLAGES3.json")))); best.setdefault("marque_paragraphe", 0.9)
        if os.environ.get("NEUF"): best["neuf"] = float(os.environ["NEUF"])
        if os.environ.get("JETABLES"): best["variantes_jetables"] = 1
        if os.environ.get("NOYAU"): best["noyau"] = float(os.environ["NOYAU"])
        cb = cout(mesurer(SEC, best, 1)); print(0, round(cb, 1), flush=True); c0 = cb
        for t in range(1, n):
            R = F2.varier(best, r, os.environ["CLES"].split(",") if os.environ.get("CLES") else None); c = cout(mesurer(SEC, R, 1))
            if c < cb: best, cb = R, c
            json.dump(dict(meilleur=best, cout_depart=round(c0, 1), cout=round(cb, 1), essais=t + 1), open(sys.argv[3], "w"), indent=1); print(t, round(c, 1), "meilleur", round(cb, 1), flush=True)
    else:
        R = json.load(open(sys.argv[2])); B.N_MEL = 15; g0 = int(os.environ.get("GRAINE0", "301")); tir = [mesurer(SEC, R, g) for g in range(g0, g0 + 30)]; bilan = {}
        for k in CIBLE:
            v = sorted(t[k] for t in tir); bilan[k] = dict(min=v[0], mediane=v[15], max=v[-1], voynich_ZL=CIBLE[k], ecart=not v[0] <= CIBLE[k] <= v[-1])
            print(k.ljust(32), v[0], v[15], v[-1], "| ZL", CIBLE[k], "| ÉCART" if bilan[k]["ecart"] else "")
        json.dump(dict(reglages=R, tirages=tir, bilan=bilan), open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
        print(sum(b["ecart"] for b in bilan.values()), "écarts sur", len(bilan))
