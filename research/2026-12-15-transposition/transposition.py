#!/usr/bin/env python3
"""usage : transposition.py dossier_travail sortie.json ordres|anagrammes"""
import collections, json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "../2026-12-13-autres-decoupages")); sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
T, SORTIE, PARTIE = sys.argv[1], sys.argv[2], sys.argv[3]
_a = sys.argv; sys.argv = [sys.argv[0], T]; os.environ["LM_ITALIEN"] = "italien2.bin"
import executer as X
sys.argv = _a
import decoupages as D
import essai as E
from commun import LETTRES, normaliser
A = len(LETTRES); N_RECH = 30000; SEUIL = 20
SEP = "\x1f"


def unites(w):
    return w.split(SEP) if SEP in w else D.SIGNES.findall(w)

# ---------- Partie 1 : ordres fixes ----------
DEFAIRE = {
    "aucune": lambda u: u,
    "mots_a_l_envers": lambda u: u[::-1],
    "texte_a_l_envers": lambda u: u[::-1],          # plus inversion de l'ordre des mots, voir flux_ordre
    "dernier_signe_en_tete": lambda u: u[1:] + u[:1],
    "premier_signe_en_queue": lambda u: u[-1:] + u[:-1],
}


def flux_ordre(blocs, nom, ids, figer=False):
    out = []
    for b in blocs:
        mots = b[::-1] if nom == "texte_a_l_envers" else b
        for w in mots:
            if w is None: out.append(-1); continue
            for u in DEFAIRE[nom](unites(w)):
                if u not in ids:
                    if figer: out.append(-1); continue
                    ids[u] = len(ids)
                out.append(ids[u])
        out.append(-1)
    return out


def essai_ordre(blocs, lg, nom, vrai=None):
    tr_b, te_b = X.partage(blocs); ids = {}
    tr = flux_ordre(tr_b, nom, ids); te = flux_ordre(te_b, nom, ids, figer=True)
    occ = collections.Counter(x for x in tr if x >= 0); gardes = {i for i, n in occ.items() if n >= SEUIL}
    tr = [x if x in gardes else -1 for x in tr][:N_RECH]; te = [x if x in gardes else -1 for x in te]
    b = E.resoudre(X.SOLVEUR, X.LM[lg], tr, te)[0]
    o = dict(test_bits=b["test_bits"], train_bits=b["train_bits"], symboles=len(gardes))
    if vrai is not None:
        _, vte = X.partage(vrai); inv = {i: s for s, i in ids.items()}
        dec = lambda w: "".join(LETTRES[b["cle"][ids[u]]] if u in ids and ids[u] < len(b["cle"]) and ids[u] in gardes else "?" for u in unites(w))
        p = [(dec(w), v) for x, y in zip(te_b, vte) for w, v in zip(x, y) if w is not None]
        o["mots_exacts"] = round(sum(a == v for a, v in p) / len(p), 4)
    return o

# ---------- Partie 2 : anagrammes ----------
BAL, LAM, T0, T1, GRAINES = 800, 2.0, 1000.0, 20.0, (1, 2, 3, 4)


def flux_ana(blocs, ids, figer=False):
    out = []
    for b in blocs:
        for w in b:
            if w is None: out.append(-2); continue
            for u in unites(w):
                if u not in ids and not figer: ids[u] = len(ids)
                out.append(ids.get(u, 10 ** 6))
            out.append(-1)
        out.append(-2)
    return out


def essai_ana(blocs, lg, vraie=None):
    tr_b, te_b = X.partage(blocs); ids = {}
    tr = flux_ana(tr_b, ids); te = flux_ana(te_b, ids, figer=True)
    occ = collections.Counter(x for x in tr if x >= 0); rares = {i for i, n in occ.items() if n < SEUIL}
    # renumérote : signes gardés d'abord, les rares deviennent illisibles
    neuf = {}
    for i, n in occ.most_common():
        if i not in rares: neuf[i] = len(neuf)
    conv = lambda v: [x if x < 0 else neuf.get(x, 10 ** 6) for x in v]
    tr = conv(tr); te = conv(te)
    k = N_RECH
    while k < len(tr) and tr[k - 1] >= 0: k += 1
    d = tempfile.mkdtemp(); ftr, fte = os.path.join(d, "tr"), os.path.join(d, "te")
    open(ftr, "w").write(" ".join(map(str, tr[:k]))); open(fte, "w").write(" ".join(map(str, te)))
    lm = os.path.join(T, f"{lg}_ana.bin")
    def un(g):
        r = subprocess.run([os.path.join(T, "solveur3"), lm, ftr, fte, str(g), str(BAL), str(LAM), str(T0), str(T1)], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    with ThreadPoolExecutor(4) as ex: j = max(ex.map(un, GRAINES), key=lambda x: x["objectif"])
    o = dict(test_bits=j["test_bits"], train_bits=j["train_bits"], symboles=j["symboles"])
    if vraie is not None:
        tot = ok = 0
        for s, i in ids.items():
            n = occ[i]
            if i in neuf and neuf[i] < len(j["cle"]):
                tot += n; ok += n * (LETTRES[j["cle"][neuf[i]]] == vraie[s])
        o["lettres_exactes"] = round(ok / tot, 4)
    return o


def fabriquer_ana(blocs, mots_clairs, uni, graine):
    r = random.Random(graine)
    freq = collections.Counter(u for b in blocs for w in b if w for u in unites(w))
    signes = [s for s, _ in freq.most_common()]; tot = sum(freq.values())
    besoin = {l: uni[i] * tot for i, l in enumerate(LETTRES)}; homo = collections.defaultdict(list); cle = {}
    for s in signes:
        l = max(besoin, key=besoin.get); besoin[l] -= freq[s]; cle[s] = l; homo[l].append(s)
    rang = {s: k for k, s in enumerate(r.sample(signes, len(signes)))}       # ordre de convention des signes dans le mot
    it = iter(mots_clairs); out = []
    for b in blocs:
        ob = []
        for _ in b:
            w = next(it); m = []
            for l in w:
                o = homo[l]
                if o: m.append(r.choices(o, [freq[s] for s in o])[0])
            ob.append(SEP.join(sorted(m, key=rang.get)) if m else None)
        out.append(ob)
    return out, cle


def redistribuer(blocs, graine):
    r = random.Random(graine); out = []
    for b in blocs:
        us = [unites(w) for w in b if w is not None]; plat = [u for x in us for u in x]; r.shuffle(plat); it = iter(plat); ob = []
        for w in b:
            ob.append(None if w is None else SEP.join(next(it) for _ in unites(w)))
        out.append(ob)
    return out


def main():
    S = X.sources(); res = json.load(open(SORTIE)) if os.path.exists(SORTIE) else {}
    lat = open(os.path.join(T, "dl/lat/columella_columella.rr12.txt"), encoding="utf-8", errors="ignore").read()
    pli = open(os.path.join(X.RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8").read()
    dan = open(os.path.join(X.RACINE, "voynich_phase2/data/dante.txt"), encoding="utf-8").read()
    clairs = dict(latin=normaliser(lat)[1500:] + normaliser(pli), italien=normaliser(dan)[-120000:])
    mots = dict(latin=[w for w in map(normaliser, lat.split()[300:] + pli.split()) if w], italien=[w for w in map(normaliser, dan[int(len(dan) * 0.86):].split()) if w])
    seul = os.environ.get("SEULEMENT", "")
    def sauver(k, o):
        res[k] = o; json.dump(res, open(SORTIE, "w"), ensure_ascii=False, indent=1); print(k, o, flush=True)
    if PARTIE == "generateur":
        # Texte sans message de Timm et Schinner, même solveur d'anagrammes : réel et signes redistribués.
        for lg in ("latin", "italien"):
            b0 = S["timm"][0]
            for etq, bb in (("reel", b0), ("redistribue1", redistribuer(b0, 1))):
                kk = f"anagrammes|timm|{lg}|{etq}"
                if kk not in res: sauver(kk, essai_ana(bb, lg))
        return
    for sec in "BA":
        for lg in ("latin", "italien"):
            if seul and seul not in f"{sec}|{lg}": continue
            if PARTIE == "ordres":
                uni = np.fromfile(X.LM[lg], dtype=np.float32, count=A)
                k = f"ordres|{sec}|{lg}|temoin"
                if k not in res:
                    blocs, vrai = D.fabriquer(S[f"voynich_ZL_{sec}"][0], clairs[lg], uni, D.seg_signes, 20261215)
                    sauver(k, essai_ordre(blocs, lg, "aucune", vrai)); sauver(k + "_melange", essai_ordre(X.melanger(blocs, 1), lg, "aucune"))
                if res[k]["mots_exacts"] < 0.80 or os.environ.get("TEMOINS_SEULS"): continue
                for nom in list(DEFAIRE)[1:]:
                    for tr, ms in (("ZL", (1, 2)), ("IT", (1,))):
                        b0 = S[f"voynich_{tr}_{sec}"][0]
                        for etq, bb in [("reel", b0)] + [(f"melange{g}", X.melanger(b0, g)) for g in ms]:
                            kk = f"ordres|{sec}|{lg}|{nom}|{tr}|{etq}"
                            if kk not in res: sauver(kk, essai_ordre(bb, lg, nom))
            else:
                uni = np.fromfile(os.path.join(T, f"{lg}_ana.bin"), dtype=np.float32, count=23)[:22]; uni = uni / uni.sum()
                k = f"anagrammes|{sec}|{lg}|temoin"
                if k not in res:
                    blocs, cle = fabriquer_ana(S[f"voynich_ZL_{sec}"][0], mots[lg], uni, 20261215)
                    sauver(k, essai_ana(blocs, lg, cle)); sauver(k + "_redistribue", essai_ana(redistribuer(blocs, 1), lg))
                if res[k]["lettres_exactes"] < 0.80 or os.environ.get("TEMOINS_SEULS"): continue
                for tr, ms in (("ZL", (1,)), ("IT", ())):
                    b0 = S[f"voynich_{tr}_{sec}"][0]
                    for etq, bb in [("reel", b0)] + [(f"redistribue{g}", redistribuer(b0, g)) for g in ms]:
                        kk = f"anagrammes|{sec}|{lg}|{tr}|{etq}"
                        if kk not in res: sauver(kk, essai_ana(bb, lg))


if __name__ == "__main__":
    main()
