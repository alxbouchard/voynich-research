#!/usr/bin/env python3
"""Témoins appariés puis Voynich, modes nuls et abréviations.
usage : nuls.py dossier_travail sortie.json [mode ...]   (modes : nuls, abrev)"""
import collections, json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "../2026-12-13-autres-decoupages")); sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
T, SORTIE = sys.argv[1], sys.argv[2]; MODES = sys.argv[3:] or ["nuls", "abrev"]
_a = sys.argv; sys.argv = [sys.argv[0], T]; os.environ["LM_ITALIEN"] = "italien2.bin"
import executer as X
sys.argv = _a
import decoupages as D
from commun import LETTRES, normaliser

SOLVEUR = os.path.join(T, "solveur2")
BALAYAGES, LAMBDA, T0, T1, GRAINES, N_RECH, K_GROUPES = 240, 2.0, 400.0, 5.0, (1, 2, 3, 4), 30000, 40
A = len(LETTRES)


def textes_modele(lg):
    if lg == "latin":
        return [open(f.strip(), encoding="utf-8", errors="ignore").read() for f in open(os.path.join(T, "latin_files.txt"))][:30]
    d = os.path.join(T, "dl/ita")
    return [open(os.path.join(T, "dante_modele.txt"), encoding="utf-8").read()] + [open(os.path.join(d, f), encoding="utf-8", errors="ignore").read() for f in sorted(os.listdir(d))[:4]]


def groupes(lg):
    c = collections.Counter()
    for t in textes_modele(lg):
        n = normaliser(t); c.update(n[i:i + 2] for i in range(len(n) - 1))
    return [g for g, _ in c.most_common(K_GROUPES)]


def flux_signes(blocs, ids, figer=False):
    out = []
    for b in blocs:
        for w in b:
            if w is None: out.append(-1); continue
            for u in D.SIGNES.findall(w):
                if u not in ids:
                    if figer: out.append(-1); continue
                    ids[u] = len(ids)
                out.append(ids[u])
        out.append(-1)
    return out


def resoudre(lm, tr, te, mode, grp):
    d = tempfile.mkdtemp(); ftr, fte, fg = (os.path.join(d, x) for x in ("tr", "te", "g"))
    court = tr[:N_RECH]
    open(ftr, "w").write(" ".join(map(str, court))); open(fte, "w").write(" ".join(map(str, te)))
    open(fg, "w").write("\n".join(f"{LETTRES.index(g[0])} {LETTRES.index(g[1])}" for g in grp))
    def un(g):
        r = subprocess.run([SOLVEUR, lm, ftr, fte, str(g), str(BALAYAGES), str(LAMBDA), str(T0), str(T1), "1" if mode == "nuls" else "0", fg if mode == "abrev" else "-"],
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(un, GRAINES))
    return max(res, key=lambda j: j["objectif"])


def valeur(o, grp):
    return LETTRES[o] if o < A else (grp[o - A] if o - A < len(grp) else "")


def fabriquer(blocs, clair, uni, mode, grp, graine):
    """Chiffre `clair` avec les signes de la section. Retourne blocs de mots (chaînes) et clé vraie signe -> valeur."""
    r = random.Random(graine)
    freq = collections.Counter(u for b in blocs for w in b if w for u in D.SIGNES.findall(w))
    signes = [s for s, _ in freq.most_common()]; tot = sum(freq.values())
    cle = {}; speciaux = []
    if mode == "nuls":
        cible = 0.15 * tot; acc = 0
        for s in signes[3::3]:                      # un signe sur trois à partir du 4e, jusqu'à 15 % des occurrences
            if acc + freq[s] <= cible * 1.15: cle[s] = ""; acc += freq[s]
            if acc >= cible * 0.85: break
    else:
        for s, g in zip(signes[4:12:2], grp[:8:2]): cle[s] = g      # quatre signes de fréquence moyenne, quatre groupes fréquents
    reste = [s for s in signes if s not in cle]; totr = sum(freq[s] for s in reste)
    besoin = {l: uni[i] * totr for i, l in enumerate(LETTRES)}; homo = collections.defaultdict(list)
    for s in reste:
        l = max(besoin, key=besoin.get); besoin[l] -= freq[s]; cle[s] = l; homo[l].append(s)
    nulls = [s for s in signes if cle[s] == ""]; pn = sum(freq[s] for s in nulls) / tot if nulls else 0
    abr = {v: s for s, v in cle.items() if len(v) == 2}
    def lettre(l):
        o = homo[l]
        return r.choices(o, [freq[s] for s in o])[0] if o else None
    pos = 0; out = []; n_abr = 0
    for b in blocs:
        ob = []
        for w in b:
            if w is None: ob.append(None); continue
            k = len(D.SIGNES.findall(w)); m = []
            while len(m) < k:
                if nulls and r.random() < pn: m.append(r.choices(nulls, [freq[s] for s in nulls])[0]); continue
                g = clair[pos:pos + 2]
                if g in abr and r.random() < 0.8: m.append(abr[g]); pos += 2; n_abr += 1; continue
                s = lettre(clair[pos]); pos += 1
                if s is not None: m.append(s)
            ob.append("\x1f".join(m))           # séparateur : le témoin garde son découpage exact
        out.append(ob)
    return out, cle


def flux_temoin(blocs, ids, figer=False):
    out = []
    for b in blocs:
        for w in b:
            if w is None: out.append(-1); continue
            for u in w.split("\x1f"):
                if u not in ids:
                    if figer: out.append(-1); continue
                    ids[u] = len(ids)
                out.append(ids[u])
        out.append(-1)
    return out


def lancer(blocs, lm, mode, grp, fl, vraie=None):
    tr_b, te_b = X.partage(blocs); ids = {}
    tr = fl(tr_b, ids); te = fl(te_b, ids, figer=True)
    j = resoudre(lm, tr, te, mode, grp)
    o = dict(test_bits=j["test_bits"], train_bits=j["train_bits"], symboles=j["symboles"], signes_recherche=j["N"])
    occ = collections.Counter(x for x in tr if x >= 0); nopt = A + (len(grp) if mode == "abrev" else 0)
    # Un signe absent des signes de recherche n'a pas de valeur : le solveur le traite comme une coupure.
    val = {s: ("" if j["cle"][i] >= nopt else valeur(j["cle"][i], grp)) for s, i in ids.items() if i < len(j["cle"])}
    o["part_nulle"] = round(sum(occ[ids[s]] for s in val if val[s] == "") / sum(occ.values()), 3)
    o["part_abregee"] = round(sum(occ[ids[s]] for s in val if len(val[s]) == 2) / sum(occ.values()), 3)
    if vraie is not None:
        o["valeurs_exactes"] = round(sum(occ[ids[s]] for s in val if val[s] == vraie.get(s)) / sum(occ.values()), 4)
        o["speciaux_retrouves"] = f"{sum(1 for s in val if len(vraie.get(s, 'x')) != 1 and val[s] == vraie[s])}/{sum(1 for s in vraie if len(vraie[s]) != 1 and s in val)}"
    return o


def main():
    S = X.sources(); res = json.load(open(SORTIE)) if os.path.exists(SORTIE) else {}
    clairs = dict(latin=normaliser(open(os.path.join(T, "dl/lat/columella_columella.rr12.txt"), encoding="utf-8", errors="ignore").read())[1500:]
                        + normaliser(open(os.path.join(X.RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8").read()),
                  italien=normaliser(open(os.path.join(X.RACINE, "voynich_phase2/data/dante.txt"), encoding="utf-8").read())[-120000:])
    G = {lg: groupes(lg) for lg in ("latin", "italien")}
    def sauver(k, o):
        res[k] = o; json.dump(res, open(SORTIE, "w"), ensure_ascii=False, indent=1); print(k, o, flush=True)
    filtre = os.environ.get("SEULEMENT", "")
    for mode in MODES:
        for sec in "BA":
            for lg in ("latin", "italien"):
                base = f"{mode}|{sec}|{lg}"
                if filtre and filtre not in base: continue
                uni = np.fromfile(X.LM[lg], dtype=np.float32, count=A); grp = G[lg]
                if base + "|temoin" not in res:
                    blocs, vraie = fabriquer(S[f"voynich_ZL_{sec}"][0], clairs[lg], uni, mode, grp, 20261214)
                    sauver(base + "|temoin", lancer(blocs, X.LM[lg], mode, grp, flux_temoin, vraie))
                    sauver(base + "|temoin_melange", lancer(X.melanger(blocs, 1), X.LM[lg], mode, grp, flux_temoin))
                if res[base + "|temoin"]["valeurs_exactes"] < 0.80 or os.environ.get("TEMOINS_SEULS"): continue
                for tr, ms in (("ZL", (1, 2, 3)), ("IT", (1,))):
                    b0 = S[f"voynich_{tr}_{sec}"][0]
                    for nom, bb in [("reel", b0)] + [(f"melange{g}", X.melanger(b0, g)) for g in ms]:
                        k = f"{base}|voynich_{tr}|{nom}"
                        if k not in res: sauver(k, lancer(bb, X.LM[lg], mode, grp, flux_signes))


if __name__ == "__main__":
    main()
