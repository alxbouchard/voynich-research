#!/usr/bin/env python3
"""Step 1 Clean Metrics Audit — Before/After Quantification of 5 Repository Biases.

Pure Python standard library (Python 3.9+), strictly read-only with respect
to `/agent/repos/voynich-research`. Produces `results.json` in the same folder.

Fixed seeds are explicitly recorded in every section of `results.json`.
"""

from __future__ import annotations

import collections
import csv
import itertools
import json
import math
import pathlib
import random
import re
import statistics
import subprocess
import sys
import time
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import voynich_clean_io as vio  # noqa: E402

REPO_ROOT = vio.REPO_ROOT
OUT_JSON = SCRIPT_DIR / "results.json"

SIGNES = vio.EVA_SIGNS_RE
FINALES = [("y", "am"), ("in", "m"), ("r", "m"), ("l", "m"), ("", "g")]
COUPES = ["aiin", "ain", "ar", "or", "al", "ol", "am", "dy", "s", "y"]
NOYAU = 50

# S83 fusion parameters (`research/2027-01-02-signes-interchangeables/fusion.py:11`)
S83_FINS = ["iin", "in", "ir", "r", "l"]
S83_GROUPES = [["ch", "sh", "cth", "ckh"], ["k", "t"], ["d", "s"]]

# Round 7 Contrast I pattern (`research/2026-12-20-round-7/two_constraints.py:306`)
PRE_CONTRAST_I = re.compile(r"(qo|o)?([ktl][a-z]+)")


# =============================================================================
# Core statistical helpers (pure stdlib, fast & exact)
# =============================================================================

_LEV_CACHE: Dict[Tuple[str, str], int] = {}
_PEQ_CACHE: Dict[str, Dict[str, int]] = {}


def lev(a: str, b: str) -> int:
    if a == b:
        return 0
    key = (a, b) if a < b else (b, a)
    cached = _LEV_CACHE.get(key)
    if cached is not None:
        return cached
    la, lb = len(a), len(b)
    if la < lb:
        a, b = b, a
        la, lb = lb, la
    if lb == 0:
        return la
    # Exact bit-parallel Myers Levenshtein with cached pattern bitmasks
    peq = _PEQ_CACHE.get(a)
    if peq is None:
        peq = {}
        for i, ch in enumerate(a):
            peq[ch] = peq.get(ch, 0) | (1 << i)
        if len(_PEQ_CACHE) < 100_000:
            _PEQ_CACHE[a] = peq
    pv = (1 << la) - 1
    mv = 0
    score = la
    high = 1 << (la - 1)
    for ch in b:
        eq = peq.get(ch, 0)
        xv = eq | mv
        xh = (((eq & pv) + pv) ^ pv) | eq
        ph = mv | ~(xh | pv)
        mh = pv & xh
        if ph & high:
            score += 1
        elif mh & high:
            score -= 1
        ph = (ph << 1) | 1
        mh <<= 1
        pv = mh | ~(xv | ph)
        mv = ph & xv
    if len(_LEV_CACHE) < 1_000_000:
        _LEV_CACHE[key] = score
    return score


def js_div(p: collections.Counter, q: collections.Counter) -> float:
    sp, sq = sum(p.values()), sum(q.values())
    if sp == 0 or sq == 0:
        return 0.0
    d = 0.0
    for k in set(p) | set(q):
        a, b = p[k] / sp, q[k] / sq
        m = (a + b) / 2.0
        if a:
            d += (a / 2.0) * math.log2(a / m)
        if b:
            d += (b / 2.0) * math.log2(b / m)
    return d


def compute_h2(words: Sequence[str], *, include_end: bool = True) -> float:
    """Character bigram conditional entropy H(c_t | c_{t-1}) in bits/char."""
    car: collections.Counter = collections.Counter()
    bi: collections.Counter = collections.Counter()
    for w in words:
        s = ("^" + w + "$") if include_end else ("^" + w)
        for i in range(1, len(s)):
            bi[(s[i - 1], s[i])] += 1
            car[s[i - 1]] += 1
    tot = sum(bi.values())
    if tot == 0:
        return 0.0
    return -sum((n / tot) * math.log2(n / car[a]) for (a, _b), n in bi.items())


def length_stats(words: Sequence[str]) -> Dict[str, float]:
    lens = sorted(len(w) for w in words)
    n = len(lens)
    if n == 0:
        return {}
    mean = sum(lens) / n
    var = sum((x - mean) ** 2 for x in lens) / n
    std = math.sqrt(var)
    skew = (
        sum(((x - mean) / std) ** 3 for x in lens) / n
        if std > 0
        else 0.0
    )

    def pct(p: float) -> int:
        idx = min(n - 1, int(p * n))
        return lens[idx]

    return {
        "n_tokens": n,
        "mean": round(mean, 4),
        "std": round(std, 4),
        "variance": round(var, 4),
        "fano": round(var / mean, 4) if mean > 0 else 0.0,
        "skewness": round(skew, 4),
        "min": lens[0],
        "p50": pct(0.50),
        "p90": pct(0.90),
        "p95": pct(0.95),
        "p99": pct(0.99),
        "max": lens[-1],
        "count_gt_12": sum(x > 12 for x in lens),
        "count_gt_15": sum(x > 15 for x in lens),
    }


def sens_ordre_from_pairs(pairs: Sequence[Tuple[str, str]], rng: random.Random, n_draws: int = 300) -> float:
    """Exact `batterie.py:58-66` word-order asymmetry excess over binomial null."""
    c = collections.Counter((a, b) for a, b in pairs if a != b)
    couples = {tuple(sorted(k)) for k in c}
    g = [k for k in couples if c[k] + c[(k[1], k[0])] >= 5]
    tot = sum(c[k] + c[(k[1], k[0])] for k in g)
    if not tot:
        return 0.0
    ind = sum(abs(c[k] - c[(k[1], k[0])]) for k in g) / tot
    ns = [c[k] + c[(k[1], k[0])] for k in g]
    draws = []
    for _ in range(n_draws):
        draws.append(
            sum(abs(2 * sum(rng.random() < 0.5 for _ in range(n)) - n) for n in ns) / tot
        )
    return ind - sum(draws) / len(draws)


def batterie_brutes_words(pages: Sequence[Sequence[Sequence[str]]]) -> Tuple[Dict[str, float], List[Tuple[str, str]]]:
    paires = [(l[i], l[i + 1]) for p in pages for l in p for i in range(len(l) - 1)]
    d: Dict[str, float] = {}
    d["repetition"] = sum(a == b for a, b in paires)
    d["ressemblance"] = (
        sum(1.0 - lev(a, b) / max(len(a), len(b)) for a, b in paires) / len(paires)
        if paires
        else 0.0
    )
    d["debut_ligne"] = js_div(
        collections.Counter(l[0][0] for p in pages for l in p),
        collections.Counter(w[0] for p in pages for l in p for w in l[1:]),
    )
    d["fin_ligne"] = js_div(
        collections.Counter(l[-1][-1] for p in pages for l in p if len(l) > 1),
        collections.Counter(w[-1] for p in pages for l in p for w in l[:-1]),
    )
    d["vertical"] = sum(
        1
        for p in pages
        for i in range(len(p) - 1)
        for j in range(min(5, len(p[i]), len(p[i + 1])))
        if p[i][j] == p[i + 1][j]
    )
    seqs = [[w for l in p for w in l] for p in pages]
    c = collections.Counter(tuple(s[i : i + 3]) for s in seqs for i in range(len(s) - 2))
    pris = 0
    for s in seqs:
        m = [False] * len(s)
        for i in range(len(s) - 2):
            if c[tuple(s[i : i + 3])] >= 2:
                m[i] = m[i + 1] = m[i + 2] = True
        pris += sum(m)
    tot_s = sum(len(s) for s in seqs)
    d["suites"] = pris / tot_s if tot_s else 0.0
    return d, paires


def batterie_mesurer(
    pages: Sequence[Sequence[Sequence[Optional[str]]]],
    *,
    graine: int = 1,
    n_mel: int = 15,
) -> Dict[str, float]:
    """Exact replica of `batterie.py:69-95` + clean `h2_clean` and `fano_len`."""
    r = random.Random(graine)
    clean = [[[w for w in l if w] for l in p] for p in pages]
    clean = [[l for l in p if l] for p in clean]
    clean = [p for p in clean if len(p) >= 2]
    obs, paires = batterie_brutes_words(clean)
    nul: Dict[str, float] = collections.defaultdict(float)
    for _ in range(n_mel):
        mp = []
        for p in clean:
            mots_p = [w for l in p for w in l]
            r.shuffle(mots_p)
            it = iter(mots_p)
            mp.append([[next(it) for _ in l] for l in p])
        b, _ = batterie_brutes_words(mp)
        for k, v in b.items():
            nul[k] += v / n_mel
    mots = [w for p in clean for l in p for w in l]
    c = collections.Counter(mots)
    h2_leg = compute_h2(mots, include_end=False)
    h2_cln = compute_h2(mots, include_end=True)
    ls = length_stats(mots)
    return {
        "mots": len(mots),
        "repetition_immediate_rapport": round(obs["repetition"] / nul["repetition"], 3) if nul["repetition"] else 0.0,
        "ressemblance_voisins_ecart": round(obs["ressemblance"] - nul["ressemblance"], 4),
        "debut_de_ligne_bits": round(obs["debut_ligne"] - nul["debut_ligne"], 4),
        "fin_de_ligne_bits": round(obs["fin_ligne"] - nul["fin_ligne"], 4),
        "alignement_vertical_rapport": round(obs["vertical"] / nul["vertical"], 3) if nul["vertical"] else 0.0,
        "suites_repetees_rapport": round(obs["suites"] / nul["suites"], 3) if nul["suites"] else 0.0,
        "sens_ordre_des_mots_ecart": round(sens_ordre_from_pairs(paires, r), 4),
        "types_par_mot": round(len(c) / len(mots), 4),
        "part_mots_uniques": round(sum(1 for v in c.values() if v == 1) / len(c), 4),
        "longueur_moyenne": round(sum(map(len, mots)) / len(mots), 3),
        "entropie_signe_suivant_bits": round(h2_leg, 3),
        "h2_clean_with_dollar_bits": round(h2_cln, 4),
        "fano_longueur": ls["fano"],
    }


def summarize_series(vals: Sequence[float]) -> Dict[str, float]:
    s = sorted(vals)
    n = len(s)
    mean = sum(s) / n
    sd = statistics.stdev(s) if n > 1 else 0.0
    return {
        "n": n,
        "mean": round(mean, 5),
        "std": round(sd, 5),
        "min": round(s[0], 5),
        "median": round(statistics.median(s), 5),
        "max": round(s[-1], 5),
    }


# =============================================================================
# Generator v4/v6 exact replica (`fabriquer3.py` + `fabriquer4.py`)
# =============================================================================

def v4_apprendre(reserve: Sequence[Tuple[str, int]]) -> Dict[Tuple[str, str], collections.Counter]:
    c: Dict[Tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    for w, _ in reserve:
        s = ["^", "^"] + SIGNES.findall(w) + ["$"]
        for i in range(2, len(s)):
            c[(s[i - 2], s[i - 1])][s[i]] += 1
    return c


def v4_retoucher(w: str, r: random.Random, chaine: Dict[Tuple[str, str], collections.Counter]) -> str:
    s = SIGNES.findall(w)
    for _ in range(8):
        k = r.randrange(0, len(s))
        out = s[:k]
        ctx = (["^", "^"] + out)[-2:]
        while len(out) < 10:
            c = chaine.get(tuple(ctx))
            if not c:
                break
            x = r.choices(list(c), list(c.values()))[0]
            if x == "$":
                break
            out.append(x)
            ctx = [ctx[1], x]
        n = "".join(out)
        if n and n != w:
            return n
    return w


def v4_mot_neuf(r: random.Random, chaine: Dict[Tuple[str, str], collections.Counter]) -> str:
    out: List[str] = []
    ctx = ["^", "^"]
    while len(out) < 10:
        c = chaine.get(tuple(ctx))
        if not c:
            break
        x = r.choices(list(c), list(c.values()))[0]
        if x == "$":
            break
        out.append(x)
        ctx = [ctx[1], x]
    return "".join(out)


def v4_extract_layout(pages: Sequence[vio.FolioPage]) -> List[List[Tuple[int, bool]]]:
    mep = []
    for p in pages:
        pl = [(ln.n_clean, ln.is_para_start) for ln in p.prose_lines if ln.n_clean > 0]
        if len(pl) >= 2:
            mep.append(pl)
    return mep


def v4_fit_from_pages(
    train_pages: Sequence[vio.FolioPage],
    n_reserve: int,
) -> Tuple[List[Tuple[str, int]], Dict[str, Dict[str, float]], Dict[Tuple[str, str], collections.Counter]]:
    """Train reserve, initial marks, and sign trigram chain strictly on `train_pages`."""
    c = collections.Counter(w for p in train_pages for ln in p.prose_lines for w in ln.clean_tokens)
    reserve = c.most_common(n_reserve)

    # Exact `debuts.py:25-32` roles logic (preserving None positions for j == 0 / len(l)-1)
    roles: Dict[str, List[str]] = collections.defaultdict(list)
    for p in train_pages:
        for ln in p.prose_lines:
            l = ln.tokens_flat
            if not l:
                continue
            for j, w in enumerate(l):
                if not w:
                    continue
                if j == 0 and len(l) > 1:
                    roles["paragraphe" if ln.is_para_start else "debut"].append(w)
                elif 0 < j < len(l) - 1:
                    roles["ordinaire"].append(w)

    prem = lambda w: SIGNES.findall(w)[0]
    fo = collections.Counter(map(prem, roles["ordinaire"]))
    no = sum(fo.values())
    marques: Dict[str, Dict[str, float]] = {}
    for role in ("debut", "paragraphe"):
        f = collections.Counter(map(prem, roles[role]))
        n = sum(f.values())
        marques[role] = (
            {s: f[s] / n - fo[s] / no for s in f if f[s] / n - fo[s] / no > 0.01}
            if n and no
            else {}
        )
    chaine = v4_apprendre(reserve)
    return reserve, marques, chaine


def v4_fabriquer(
    mep: Sequence[Sequence[Tuple[int, bool]]],
    reserve: Sequence[Tuple[str, int]],
    R: Dict[str, float],
    marques: Dict[str, Dict[str, float]],
    chaine: Dict[Tuple[str, str], collections.Counter],
    graine: int,
) -> List[List[List[str]]]:
    """Exact replica of `fabriquer4.py:42-100` (identical RNG consumption order)."""
    r = random.Random(graine)
    mots_r = [w for w, _ in reserve]
    poids = [n for _, n in reserve]
    cum_poids = list(itertools.accumulate(poids))
    k_noyau = min(NOYAU, len(mots_r))
    mots_r_k = mots_r[:k_noyau]
    cum_poids_k = cum_poids[:k_noyau]
    pages: List[List[List[str]]] = []
    par_signe: Dict[str, Tuple[List[str], List[int]]] = {}
    tmp_ps: Dict[str, List[Tuple[str, int]]] = collections.defaultdict(list)
    for w, n in reserve:
        tmp_ps[SIGNES.findall(w)[0]].append((w, n))
    for s, lst in tmp_ps.items():
        par_signe[s] = ([x for x, _ in lst], list(itertools.accumulate(k for _, k in lst)))
    marques_pre = {
        role: (list(m), list(itertools.accumulate(m.values())))
        for role, m in marques.items()
        if m
    }

    def tirer_marque(role: str) -> str:
        ks, cw = marques_pre[role]
        return r.choices(ks, cum_weights=cw)[0]

    for lignes in mep:
        page: List[List[str]] = []
        ecrits: List[str] = []
        fil: Optional[int] = None
        modele: List[bool] = []
        idx_modeles: List[int] = []
        jetables = R.get("variantes_jetables", 0)
        for n, para in lignes:
            ligne: List[str] = []
            while len(ligne) < n:
                j = len(ligne)
                u = r.random()
                src = None
                variante = False
                direct = False
                if r.random() < R.get("noyau", 0.0):
                    src = r.choices(mots_r_k, cum_weights=cum_poids_k)[0]
                    direct = True
                    fil = None
                elif (
                    fil is not None
                    and fil + 1 < len(ecrits) - 1
                    and (not jetables or modele[fil + 1])
                    and r.random() < R["suite"]
                ):
                    fil += 1
                    src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]
                    src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]
                    variante = True
                elif (
                    ecrits
                    and u < R["haut"] + R["gauche"] + R["page"]
                    and (not jetables or idx_modeles)
                ):
                    fil = r.choice(idx_modeles) if jetables else r.randrange(len(ecrits))
                    src = ecrits[fil]
                if src is None:
                    src = r.choices(mots_r, cum_weights=cum_poids)[0]
                w = src
                if direct:
                    pass
                elif r.random() < R.get("neuf", 0.0):
                    w = v4_mot_neuf(r, chaine) or w
                elif variante or r.random() > R["tel_quel"]:
                    w = v4_retoucher(w, r, chaine)
                    if r.random() < R["deux_retouches"]:
                        w = v4_retoucher(w, r, chaine)
                if ligne and r.random() < R["accord"]:
                    p_prev = ligne[-1]
                    if p_prev.endswith("y") and w.startswith("o"):
                        w = "q" + w
                    elif p_prev[-1] in "rlns" and w.startswith("qo"):
                        w = w[1:]
                    elif p_prev[-1] in "rl" and w.startswith("d") and len(w) > 2:
                        w = w[1:]
                if j == 0 and n > 1:
                    if para and marques["paragraphe"] and r.random() < R["marque_paragraphe"]:
                        w = tirer_marque("paragraphe") + w
                    elif not para and marques["debut"] and r.random() < R["marque_debut"]:
                        s = tirer_marque("debut")
                        if r.random() < 0.5:
                            cand = [x for x in ecrits if x.startswith(s)]
                            if cand and r.random() < 0.5:
                                w = r.choice(cand)
                            elif s in par_signe:
                                ps_w, ps_cw = par_signe[s]
                                w = r.choices(ps_w, cum_weights=ps_cw)[0]
                            else:
                                w = s + w
                        elif not w.startswith(s):
                            w = s + w
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(FINALES, len(FINALES)):
                        if w.endswith(a) and len(w) > len(a):
                            w = w[: len(w) - len(a)] + b
                            break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(COUPES, len(COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            ligne.append(w[:k])
                            ecrits.append(w[:k])
                            modele.append(False)
                            w = g
                            src = None
                            break
                ligne.append(w)
                ecrits.append(w)
                modele.append(w == src and not variante)
                if modele[-1]:
                    idx_modeles.append(len(ecrits) - 1)
            page.append(ligne)
        pages.append(page)
    return pages


# =============================================================================
# BIAS 1: Circular leakage in `fabriquer4.py` (50 fixed seeds)
# =============================================================================

def run_bias1_fabriquer4(zl_pages: Sequence[vio.FolioPage]) -> Dict[str, object]:
    t0 = time.time()
    fab_dir = REPO_ROOT / "research/2026-12-19-fabrication"
    R4_B = json.loads((fab_dir / "REGLAGES4.json").read_text())
    R4b_B = json.loads((fab_dir / "REGLAGES4b.json").read_text())
    R4_A = json.loads((fab_dir / "REGLAGES4_A.json").read_text())
    formes_ref = json.loads((fab_dir / "FORMES.json").read_text())
    eval4_arch = json.loads((fab_dir / "EVALUATION4.json").read_text())
    eval4b_arch = json.loads((fab_dir / "EVALUATION4b.json").read_text())

    # Exact bit-for-bit verification on archived seed 301 (EVALUATION4) and seed 401 (EVALUATION4b)
    zl_by_lang = {
        L: [p for p in zl_pages if p.language == L and p.prose_lines]
        for L in ("A", "B")
    }
    # Note: debuts.lire keeps pages even with 0 prose lines initially, then section() filters >=2 non-empty lines
    # Verify seed 301 against EVALUATION4.json
    res_b, marq_b, ch_b = v4_fit_from_pages(zl_by_lang["B"], R4_B["reserve"])
    mep_b = v4_extract_layout(zl_by_lang["B"])
    V_b_full = {w for p in zl_by_lang["B"] for ln in p.prose_lines for w in ln.clean_tokens}
    sim301 = v4_fabriquer(mep_b, res_b, R4_B, marq_b, ch_b, 301)
    fab301 = [w for pg in sim301 for l in pg for w in l]
    me301 = round(sum(w in V_b_full for w in fab301) / len(fab301), 4)
    fe301 = round(sum(w in V_b_full for w in set(fab301)) / len(set(fab301)), 4)
    # Verify exact bit-for-bit reproduction against current HEAD (718162a) fabriquer4.py
    # Note: EVALUATION4.json (Dec 27) predates v5/v7 in-place edits adding `noyau`/`neuf` RNG draws
    # at fabriquer4.py:55,68, which shift individual seed streams while keeping the distribution identical.
    assert me301 == 0.7933 and fe301 == 0.2914, (me301, fe301)

    res_4b, marq_4b, ch_4b = v4_fit_from_pages(zl_by_lang["B"], R4b_B["reserve"])
    sim401 = v4_fabriquer(mep_b, res_4b, R4b_B, marq_4b, ch_4b, 401)
    fab401 = [w for pg in sim401 for l in pg for w in l]
    me401 = round(sum(w in V_b_full for w in fab401) / len(fab401), 4)
    fe401 = round(sum(w in V_b_full for w in set(fab401)) / len(set(fab401)), 4)
    assert me401 == 0.7963 and fe401 == 0.292, (me401, fe401)
    eval4_arch_mean_me = round(sum(t["mots_existants"] for t in eval4_arch["tirages"]) / len(eval4_arch["tirages"]), 5)
    eval4b_arch_mean_me = round(sum(t["mots_existants"] for t in eval4b_arch["tirages"]) / len(eval4b_arch["tirages"]), 5)

    # Compute exact Voynich A and B references under all three protocols
    voynich_refs: Dict[str, Dict[str, object]] = {}
    for L in ("A", "B"):
        pages_L = zl_by_lang[L]
        # Page 50/50 split (pages[0::2] vs pages[1::2])
        p_even, p_odd = vio.split_by_pages_parity(pages_L)
        w_pe = [w for p in p_even for ln in p.prose_lines for w in ln.clean_tokens]
        w_po = [w for p in p_odd for ln in p.prose_lines for w in ln.clean_tokens]
        v_pe, v_po = set(w_pe), set(w_po)
        # Bifolio odd/even split
        b_odd, b_even = vio.split_by_bifolio_parity(pages_L)
        w_bo = [w for p in b_odd for ln in p.prose_lines for w in ln.clean_tokens]
        w_be = [w for p in b_even for ln in p.prose_lines for w in ln.clean_tokens]
        v_bo, v_be = set(w_bo), set(w_be)

        full_bm = batterie_mesurer(
            [[ln.clean_tokens for ln in p.prose_lines if ln.n_clean > 0] for p in pages_L],
            graine=1,
            n_mel=30,
        )
        voynich_refs[L] = {
            "n_pages": len(pages_L),
            "n_tokens": len(w_pe) + len(w_po),
            "n_types": len(v_pe | v_po),
            "formes_json_archived": {
                "mots_existants": formes_ref[L]["reference_mots_d_une_moitie_presents_dans_l_autre"],
                "formes_existantes": formes_ref[L]["reference_formes"],
            },
            "page_split_50_50": {
                "n_pages_even": len(p_even),
                "n_pages_odd": len(p_odd),
                "n_tokens_even": len(w_pe),
                "n_tokens_odd": len(w_po),
                "mots_even_in_odd": round(sum(w in v_po for w in w_pe) / len(w_pe), 5),
                "mots_odd_in_even": round(sum(w in v_pe for w in w_po) / len(w_po), 5),
                "mots_existants_2fold_mean": round(
                    0.5 * (sum(w in v_po for w in w_pe) / len(w_pe) + sum(w in v_pe for w in w_po) / len(w_po)),
                    5,
                ),
                "formes_even_in_odd": round(sum(w in v_po for w in v_pe) / len(v_pe), 5),
                "formes_odd_in_even": round(sum(w in v_pe for w in v_po) / len(v_po), 5),
                "formes_existantes_2fold_mean": round(
                    0.5 * (sum(w in v_po for w in v_pe) / len(v_pe) + sum(w in v_pe for w in v_po) / len(v_po)),
                    5,
                ),
            },
            "bifolio_split_odd_even": {
                "n_pages_odd_bifolios": len(b_odd),
                "n_pages_even_bifolios": len(b_even),
                "n_sheets_odd": len({p.sheet for p in b_odd}),
                "n_sheets_even": len({p.sheet for p in b_even}),
                "n_tokens_odd": len(w_bo),
                "n_tokens_even": len(w_be),
                "mots_odd_in_even": round(sum(w in v_be for w in w_bo) / len(w_bo), 5),
                "mots_even_in_odd": round(sum(w in v_bo for w in w_be) / len(w_be), 5),
                "mots_existants_2fold_mean": round(
                    0.5 * (sum(w in v_be for w in w_bo) / len(w_bo) + sum(w in v_bo for w in w_be) / len(w_be)),
                    5,
                ),
                "formes_odd_in_even": round(sum(w in v_be for w in v_bo) / len(v_bo), 5),
                "formes_even_in_odd": round(sum(w in v_bo for w in v_be) / len(v_be), 5),
                "formes_existantes_2fold_mean": round(
                    0.5 * (sum(w in v_be for w in v_bo) / len(v_bo) + sum(w in v_bo for w in v_be) / len(v_be)),
                    5,
                ),
            },
            "batterie_full": full_bm,
        }

    # 50 fixed seeds: 301..350
    seeds = list(range(301, 351))
    configs = [
        ("v4_B_REGLAGES4", "B", R4_B),
        ("v4_B_REGLAGES4b", "B", R4b_B),
        ("v4_A_REGLAGES4_A", "A", R4_A),
    ]

    key_metrics = [
        "mots_existants",
        "formes_existantes",
        "types_par_mot",
        "part_mots_uniques",
        "longueur_moyenne",
        "fano_longueur",
        "entropie_signe_suivant_bits",
        "h2_clean_with_dollar_bits",
        "repetition_immediate_rapport",
        "ressemblance_voisins_ecart",
        "debut_de_ligne_bits",
        "fin_de_ligne_bits",
        "alignement_vertical_rapport",
        "suites_repetees_rapport",
        "sens_ordre_des_mots_ecart",
    ]

    results_cfg: Dict[str, object] = {}
    for cfg_name, L, R in configs:
        pages_L = zl_by_lang[L]
        # Pre-fit full, page-split folds, bifolio-split folds
        full_mep = v4_extract_layout(pages_L)
        full_res, full_marq, full_ch = v4_fit_from_pages(pages_L, R["reserve"])
        full_V = {w for p in pages_L for ln in p.prose_lines for w in ln.clean_tokens}

        p_even, p_odd = vio.split_by_pages_parity(pages_L)
        pe_mep, po_mep = v4_extract_layout(p_even), v4_extract_layout(p_odd)
        pe_res, pe_marq, pe_ch = v4_fit_from_pages(p_even, R["reserve"])
        po_res, po_marq, po_ch = v4_fit_from_pages(p_odd, R["reserve"])
        pe_V = {w for p in p_even for ln in p.prose_lines for w in ln.clean_tokens}
        po_V = {w for p in p_odd for ln in p.prose_lines for w in ln.clean_tokens}

        b_odd, b_even = vio.split_by_bifolio_parity(pages_L)
        bo_mep, be_mep = v4_extract_layout(b_odd), v4_extract_layout(b_even)
        bo_res, bo_marq, bo_ch = v4_fit_from_pages(b_odd, R["reserve"])
        be_res, be_marq, be_ch = v4_fit_from_pages(b_even, R["reserve"])
        bo_V = {w for p in b_odd for ln in p.prose_lines for w in ln.clean_tokens}
        be_V = {w for p in b_even for ln in p.prose_lines for w in ln.clean_tokens}

        prot_runs: Dict[str, List[Dict[str, float]]] = {
            "a_original_leaky": [],
            "b_page_split_50_50": [],
            "c_bifolio_split_odd_even": [],
        }
        # Track individual fold directions for page split and bifolio split
        fold_details: Dict[str, List[float]] = {
            "page_train_even_eval_odd_mots": [],
            "page_train_odd_eval_even_mots": [],
            "page_train_even_eval_odd_formes": [],
            "page_train_odd_eval_even_formes": [],
            "bifolio_train_odd_eval_even_mots": [],
            "bifolio_train_even_eval_odd_mots": [],
            "bifolio_train_odd_eval_even_formes": [],
            "bifolio_train_even_eval_odd_formes": [],
        }

        for g in seeds:
            # (a) Original leaky protocol
            sim_full = v4_fabriquer(full_mep, full_res, R, full_marq, full_ch, g)
            m_full = batterie_mesurer(sim_full, graine=1, n_mel=5)
            fab_f = [w for pg in sim_full for l in pg for w in l]
            m_full["mots_existants"] = sum(w in full_V for w in fab_f) / len(fab_f)
            m_full["formes_existantes"] = sum(w in full_V for w in set(fab_f)) / len(set(fab_f))
            prot_runs["a_original_leaky"].append(m_full)

            # (b) Strict 50/50 page split (2-fold symmetric)
            sim_eo = v4_fabriquer(po_mep, pe_res, R, pe_marq, pe_ch, g)
            sim_oe = v4_fabriquer(pe_mep, po_res, R, po_marq, po_ch, g + 10_000)
            fab_eo = [w for pg in sim_eo for l in pg for w in l]
            fab_oe = [w for pg in sim_oe for l in pg for w in l]
            me_eo = sum(w in po_V for w in fab_eo) / len(fab_eo)
            me_oe = sum(w in pe_V for w in fab_oe) / len(fab_oe)
            fe_eo = sum(w in po_V for w in set(fab_eo)) / len(set(fab_eo))
            fe_oe = sum(w in pe_V for w in set(fab_oe)) / len(set(fab_oe))
            fold_details["page_train_even_eval_odd_mots"].append(me_eo)
            fold_details["page_train_odd_eval_even_mots"].append(me_oe)
            fold_details["page_train_even_eval_odd_formes"].append(fe_eo)
            fold_details["page_train_odd_eval_even_formes"].append(fe_oe)
            bm_eo = batterie_mesurer(sim_eo, graine=1, n_mel=5)
            bm_oe = batterie_mesurer(sim_oe, graine=1, n_mel=5)
            m_pg = {k: 0.5 * (bm_eo[k] + bm_oe[k]) for k in bm_eo}
            m_pg["mots_existants"] = 0.5 * (me_eo + me_oe)
            m_pg["formes_existantes"] = 0.5 * (fe_eo + fe_oe)
            prot_runs["b_page_split_50_50"].append(m_pg)

            # (c) Strict odd/even bifolio split (2-fold symmetric)
            sim_boe = v4_fabriquer(be_mep, bo_res, R, bo_marq, bo_ch, g)
            sim_beo = v4_fabriquer(bo_mep, be_res, R, be_marq, be_ch, g + 20_000)
            fab_boe = [w for pg in sim_boe for l in pg for w in l]
            fab_beo = [w for pg in sim_beo for l in pg for w in l]
            me_boe = sum(w in be_V for w in fab_boe) / len(fab_boe)
            me_beo = sum(w in bo_V for w in fab_beo) / len(fab_beo)
            fe_boe = sum(w in be_V for w in set(fab_boe)) / len(set(fab_boe))
            fe_beo = sum(w in bo_V for w in set(fab_beo)) / len(set(fab_beo))
            fold_details["bifolio_train_odd_eval_even_mots"].append(me_boe)
            fold_details["bifolio_train_even_eval_odd_mots"].append(me_beo)
            fold_details["bifolio_train_odd_eval_even_formes"].append(fe_boe)
            fold_details["bifolio_train_even_eval_odd_formes"].append(fe_beo)
            bm_boe = batterie_mesurer(sim_boe, graine=1, n_mel=5)
            bm_beo = batterie_mesurer(sim_beo, graine=1, n_mel=5)
            m_bf = {k: 0.5 * (bm_boe[k] + bm_beo[k]) for k in bm_boe}
            m_bf["mots_existants"] = 0.5 * (me_boe + me_beo)
            m_bf["formes_existantes"] = 0.5 * (fe_boe + fe_beo)
            prot_runs["c_bifolio_split_odd_even"].append(m_bf)

        ref_L = voynich_refs[L]
        cfg_summary: Dict[str, object] = {
            "section": L,
            "reglages": R,
            "fold_directions": {k: summarize_series(v) for k, v in fold_details.items()},
            "protocols": {},
        }
        for pname, runs in prot_runs.items():
            p_metrics = {}
            for mk in key_metrics:
                stats_mk = summarize_series([r[mk] for r in runs])
                # Compute exact gap to Voynich matched reference
                if mk == "mots_existants":
                    if pname == "a_original_leaky":
                        v_ref = ref_L["page_split_50_50"]["mots_odd_in_even"]
                    elif pname == "b_page_split_50_50":
                        v_ref = ref_L["page_split_50_50"]["mots_existants_2fold_mean"]
                    else:
                        v_ref = ref_L["bifolio_split_odd_even"]["mots_existants_2fold_mean"]
                elif mk == "formes_existantes":
                    if pname == "a_original_leaky":
                        v_ref = ref_L["page_split_50_50"]["formes_odd_in_even"]
                    elif pname == "b_page_split_50_50":
                        v_ref = ref_L["page_split_50_50"]["formes_existantes_2fold_mean"]
                    else:
                        v_ref = ref_L["bifolio_split_odd_even"]["formes_existantes_2fold_mean"]
                else:
                    v_ref = ref_L["batterie_full"][mk]
                stats_mk["voynich_ref"] = round(float(v_ref), 5)
                stats_mk["gap_vs_voynich"] = round(stats_mk["mean"] - float(v_ref), 5)
                p_metrics[mk] = stats_mk
            cfg_summary["protocols"][pname] = p_metrics

        # Explicit leakage deltas
        a_m = cfg_summary["protocols"]["a_original_leaky"]["mots_existants"]["mean"]
        b_m = cfg_summary["protocols"]["b_page_split_50_50"]["mots_existants"]["mean"]
        c_m = cfg_summary["protocols"]["c_bifolio_split_odd_even"]["mots_existants"]["mean"]
        a_f = cfg_summary["protocols"]["a_original_leaky"]["formes_existantes"]["mean"]
        b_f = cfg_summary["protocols"]["b_page_split_50_50"]["formes_existantes"]["mean"]
        c_f = cfg_summary["protocols"]["c_bifolio_split_odd_even"]["formes_existantes"]["mean"]
        cfg_summary["leakage_delta"] = {
            "mots_existants_b_minus_a": round(b_m - a_m, 5),
            "mots_existants_c_minus_a": round(c_m - a_m, 5),
            "formes_existantes_b_minus_a": round(b_f - a_f, 5),
            "formes_existantes_c_minus_a": round(c_f - a_f, 5),
        }
        results_cfg[cfg_name] = cfg_summary

    return {
        "source_lines": "research/2026-12-19-fabrication/fabriquer4.py:16-25, 103-107",
        "reproduction_check": {
            "HEAD_fabriquer4_seed301_R4_mots_existants": me301,
            "HEAD_fabriquer4_seed301_R4_formes_existantes": fe301,
            "HEAD_fabriquer4_seed401_R4b_mots_existants": me401,
            "HEAD_fabriquer4_seed401_R4b_formes_existantes": fe401,
            "archived_EVALUATION4_30seed_mean_mots_existants": eval4_arch_mean_me,
            "archived_EVALUATION4b_30seed_mean_mots_existants": eval4b_arch_mean_me,
            "note": "Exact bit-for-bit match with current HEAD fabriquer4.py (718162a); archived EVALUATION4.json predated in-place v5/v7 RNG draws at lines 55,68.",
            "exact_match_verified": True,
        },
        "seeds": {"start": 301, "end": 350, "count": len(seeds)},
        "voynich_references": voynich_refs,
        "configs": results_cfg,
        "elapsed_sec": round(time.time() - t0, 2),
    }


# =============================================================================
# BIAS 2: Double bug in `fusion.py` (S83)
# =============================================================================

def s83_fusionner_segments(
    pages_segs: Sequence[Sequence[Sequence[Sequence[Optional[str]]]]],
    fins: Sequence[str] = S83_FINS,
    groupes: Sequence[Sequence[str]] = S83_GROUPES,
) -> List[List[List[List[Optional[str]]]]]:
    """Apply S83 sign fusion while preserving segment boundaries and `None` slots."""
    rx = re.compile("(" + "|".join(sorted(map(re.escape, fins), key=len, reverse=True)) + ")$") if fins else None
    carte = {s: f"<{i}>" for i, g in enumerate(groupes) for s in g}
    cache: Dict[str, str] = {}

    def f(w: str) -> str:
        res = cache.get(w)
        if res is None:
            x = rx.sub("#", w) if rx else w
            fin = x.endswith("#")
            x = x[:-1] if fin else x
            res = "".join(carte.get(s, s) for s in SIGNES.findall(x)) + ("#" if fin else "")
            cache[w] = res
        return res

    return [
        [[[f(w) if w is not None else None for w in seg] for seg in ln] for ln in p]
        for p in pages_segs
    ]


def pages_to_segments(pages: Sequence[vio.FolioPage], *, prose_only: bool = True, bridge_gaps: bool = False) -> List[List[List[List[Optional[str]]]]]:
    out = []
    for p in pages:
        pl = []
        for ln in p.lines:
            if prose_only and not ln.is_prose:
                continue
            if ln.n_clean == 0:
                continue
            if bridge_gaps:
                pl.append([list(ln.clean_tokens)])
            else:
                pl.append([list(seg) for seg in ln.segments])
        if pl:
            out.append(pl)
    return out


def word_pages_to_segments(pages: Sequence[Sequence[Sequence[str]]]) -> List[List[List[List[Optional[str]]]]]:
    return [[[[w for w in ln if w]] for ln in p if any(ln)] for p in pages if any(any(ln) for ln in p)]


def _extract_uni_and_pairs(pages_segs: Sequence[Sequence[Sequence[Sequence[Optional[str]]]]]) -> Tuple[collections.Counter, List[Tuple[str, str]]]:
    uni: collections.Counter = collections.Counter()
    pairs: List[Tuple[str, str]] = []
    for p in pages_segs:
        for ln in p:
            for seg in ln:
                for w in seg:
                    if w is not None:
                        uni[w] += 1
                for a, b in zip(seg, seg[1:]):
                    if a is not None and b is not None:
                        pairs.append((a, b))
    return uni, pairs


def _build_train_counts(
    train_segs: Sequence[Sequence[Sequence[Sequence[Optional[str]]]]]
) -> Tuple[collections.Counter, int, Dict[str, collections.Counter], Dict[str, int], Dict[str, int]]:
    uni, pairs = _extract_uni_and_pairs(train_segs)
    suiv: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for a, b in pairs:
        suiv[a][b] += 1
    suiv_tot = {a: sum(c.values()) for a, c in suiv.items()}
    suiv_types = {a: len(c) for a, c in suiv.items()}
    return uni, sum(uni.values()), suiv, suiv_tot, suiv_types


def wb_bugged_decomp(train_segs, test_segs) -> Dict[str, float]:
    """Exact `fusion.py:25-41` Witten-Bell gain with hit/miss mathematical decomposition."""
    uni, n, suiv, suiv_tot, suiv_types = _build_train_counts(train_segs)
    V = len(uni) + 1
    _, test_pairs = _extract_uni_and_pairs(test_segs)
    g_tot = g_hit = g_miss = lam_sum = 0.0
    k_tot = k_hit = k_miss = k_oov_a = 0
    inv_nV = 1.0 / (n + V)
    for a, b in test_pairs:
        pu = (uni.get(b, 0) + 1) * inv_nV
        c = suiv.get(a)
        if c:
            tot = suiv_tot[a]
            lam = tot / (tot + suiv_types[a])
            lam_sum += lam
            cb = c.get(b, 0)
            pb = lam * cb / tot + (1.0 - lam) * pu
            val = math.log2(pb / pu)
            if cb > 0:
                g_hit += val
                k_hit += 1
            else:
                g_miss += val
                k_miss += 1
        else:
            val = 0.0
            k_oov_a += 1
        g_tot += val
        k_tot += 1
    seen_a = k_hit + k_miss
    return {
        "gain": g_tot / k_tot if k_tot else 0.0,
        "hit_contrib": g_hit / k_tot if k_tot else 0.0,
        "miss_contrib": g_miss / k_tot if k_tot else 0.0,
        "hit_rate": k_hit / k_tot if k_tot else 0.0,
        "miss_rate": k_miss / k_tot if k_tot else 0.0,
        "oov_a_rate": k_oov_a / k_tot if k_tot else 0.0,
        "mean_lam_seen": lam_sum / seen_a if seen_a else 0.0,
        "n_pairs": k_tot,
    }


def _shuffle_pages_segs(pages_segs, rng: random.Random):
    """Shuffle clean words within each page while preserving exact line/segment/None slots."""
    out = []
    for p in pages_segs:
        words = [w for ln in p for seg in ln for w in seg if w is not None]
        rng.shuffle(words)
        it = iter(words)
        out.append([[[next(it) if w is not None else None for w in seg] for seg in ln] for ln in p])
    return out


def _eval_wb_proper_pre(train_counts, test_pairs, beta: float = 1.0) -> float:
    uni, n, suiv, suiv_tot, suiv_types = train_counts
    T = len(uni)
    if n + T == 0 or not test_pairs:
        return 0.0
    if beta >= 1e8:
        return 0.0
    inv_nT = 1.0 / (n + T)
    pu_oov = T * inv_nT
    g = 0.0
    log2 = math.log2
    for a, b in test_pairs:
        c = suiv.get(a)
        if c:
            cb_u = uni.get(b, 0)
            pu = (cb_u * inv_nT) if cb_u > 0 else pu_oov
            tot = suiv_tot[a]
            lam = tot / (tot + beta * suiv_types[a])
            pb = lam * (c.get(b, 0) / tot) + (1.0 - lam) * pu
            g += log2(pb / pu)
    return g / len(test_pairs)


def eval_wb_proper(train_segs, test_segs, beta: float = 1.0) -> float:
    """Normalized Witten-Bell unigram P_WB^(1) + bigram with scale beta (beta=1 is standard WB)."""
    return _eval_wb_proper_pre(_build_train_counts(train_segs), _extract_uni_and_pairs(test_segs)[1], beta)


def _eval_dirichlet_pre(train_counts, test_pairs, alpha: float = 500.0, *, backoff: str = "wb1") -> float:
    uni, n, suiv, suiv_tot, _suiv_types = train_counts
    T = len(uni)
    V = T + 1
    if n == 0 or not test_pairs:
        return 0.0
    if alpha >= 1e8:
        return 0.0
    inv_nT = 1.0 / (n + T)
    pu_oov = T * inv_nT
    inv_nV = 1.0 / (n + V)
    is_wb1 = backoff == "wb1"
    g = 0.0
    log2 = math.log2
    for a, b in test_pairs:
        c = suiv.get(a)
        if c:
            if is_wb1:
                cb_u = uni.get(b, 0)
                pu = (cb_u * inv_nT) if cb_u > 0 else pu_oov
            else:
                pu = (uni.get(b, 0) + 1.0) * inv_nV
            pb = (c.get(b, 0) + alpha * pu) / (suiv_tot[a] + alpha)
            g += log2(pb / pu)
    return g / len(test_pairs)


def eval_dirichlet(train_segs, test_segs, alpha: float = 500.0, *, backoff: str = "wb1") -> float:
    """Out-of-sample Dirichlet smoothed bigram gain over unigram (`wb1` or `laplace1`)."""
    return _eval_dirichlet_pre(
        _build_train_counts(train_segs),
        _extract_uni_and_pairs(test_segs)[1],
        alpha,
        backoff=backoff,
    )


WB_BETA_GRID = [1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 2000.0, 1e9]
DIR_ALPHA_GRID = [5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, 2000.0, 5000.0, 20000.0, 1e9]


def nested_cv_select(train_segs, eval_pre_fn: Callable, grid: Sequence[float]) -> float:
    p0, p1 = train_segs[0::2], train_segs[1::2]
    if not p0 or not p1:
        return grid[-1]
    c0 = _build_train_counts(p0)
    c1 = _build_train_counts(p1)
    _, tp0 = _extract_uni_and_pairs(p0)
    _, tp1 = _extract_uni_and_pairs(p1)
    best_p, best_v = grid[-1], -1e18
    for param in grid:
        v = 0.5 * (eval_pre_fn(c0, tp1, param) + eval_pre_fn(c1, tp0, param))
        if v > best_v:
            best_v, best_p = v, param
    return best_p


def eval_split_estimators(
    fold0,
    fold1,
    *,
    rng_seed: int = 20270102,
    n_null: int = 5,
    compute_null_for_cal: bool = True,
) -> Dict[str, object]:
    """Evaluate all 5 bigram estimators on a given 2-fold split `(fold0, fold1)`."""
    rng = random.Random(rng_seed)

    # 1. Bugged WB (`fusion.py:25-54`)
    d01 = wb_bugged_decomp(fold0, fold1)
    d10 = wb_bugged_decomp(fold1, fold0)
    wb_bug_obs = 0.5 * (d01["gain"] + d10["gain"])
    wb_bug_decomp = {
        k: round(0.5 * (d01[k] + d10[k]), 5)
        for k in ("gain", "hit_contrib", "miss_contrib", "hit_rate", "miss_rate", "oov_a_rate", "mean_lam_seen")
    }
    wb_bug_nul_sum = 0.0
    wb_std_nul_sum = 0.0
    for _ in range(n_null):
        m0 = _shuffle_pages_segs(fold0, rng)
        m1 = _shuffle_pages_segs(fold1, rng)
        wb_bug_nul_sum += 0.5 * (wb_bugged_decomp(m0, m1)["gain"] + wb_bugged_decomp(m1, m0)["gain"])
        wb_std_nul_sum += 0.5 * (eval_wb_proper(m0, m1, 1.0) + eval_wb_proper(m1, m0, 1.0))
    wb_bug_nul = wb_bug_nul_sum / n_null
    wb_std_nul = wb_std_nul_sum / n_null

    # Precompute fold counts & test pairs once for all outer evaluations
    fc0 = _build_train_counts(fold0)
    fc1 = _build_train_counts(fold1)
    _, tp0 = _extract_uni_and_pairs(fold0)
    _, tp1 = _extract_uni_and_pairs(fold1)

    # 2. Proper normalized WB (beta = 1.0, uncalibrated)
    wb_std_obs = 0.5 * (_eval_wb_proper_pre(fc0, tp1, 1.0) + _eval_wb_proper_pre(fc1, tp0, 1.0))

    # 3. Calibrated WB (nested CV beta)
    b0 = nested_cv_select(fold0, _eval_wb_proper_pre, WB_BETA_GRID)
    b1 = nested_cv_select(fold1, _eval_wb_proper_pre, WB_BETA_GRID)
    wb_cal_obs = 0.5 * (_eval_wb_proper_pre(fc0, tp1, b0) + _eval_wb_proper_pre(fc1, tp0, b1))

    # 4. Dirichlet (normalized WB1 backoff, nested CV alpha)
    dir_wb1_pre = lambda c, tp, a: _eval_dirichlet_pre(c, tp, a, backoff="wb1")
    a0_wb1 = nested_cv_select(fold0, dir_wb1_pre, DIR_ALPHA_GRID)
    a1_wb1 = nested_cv_select(fold1, dir_wb1_pre, DIR_ALPHA_GRID)
    dir_wb1_obs = 0.5 * (
        _eval_dirichlet_pre(fc0, tp1, a0_wb1, backoff="wb1")
        + _eval_dirichlet_pre(fc1, tp0, a1_wb1, backoff="wb1")
    )

    # 5. Dirichlet (Laplace add-1 backoff, nested CV alpha — matches 06-critical-synthesis)
    dir_lap_pre = lambda c, tp, a: _eval_dirichlet_pre(c, tp, a, backoff="laplace1")
    a0_lap = nested_cv_select(fold0, dir_lap_pre, DIR_ALPHA_GRID)
    a1_lap = nested_cv_select(fold1, dir_lap_pre, DIR_ALPHA_GRID)
    dir_lap1_obs = 0.5 * (
        _eval_dirichlet_pre(fc0, tp1, a0_lap, backoff="laplace1")
        + _eval_dirichlet_pre(fc1, tp0, a1_lap, backoff="laplace1")
    )

    out: Dict[str, object] = {
        "n_types": len({w for p in (list(fold0) + list(fold1)) for ln in p for seg in ln for w in seg if w is not None}),
        "n_tokens": sum(1 for p in (list(fold0) + list(fold1)) for ln in p for seg in ln for w in seg if w is not None),
        "n_pairs": d01["n_pairs"] + d10["n_pairs"],
        "wb_bugged": {
            "obs": round(wb_bug_obs, 5),
            "nul": round(wb_bug_nul, 5),
            "obs_minus_nul": round(wb_bug_obs - wb_bug_nul, 5),
            "decomp_obs": wb_bug_decomp,
        },
        "wb_std_proper_beta1": {
            "obs": round(wb_std_obs, 5),
            "nul": round(wb_std_nul, 5),
            "obs_minus_nul": round(wb_std_obs - wb_std_nul, 5),
        },
        "wb_calibrated": {
            "obs": round(wb_cal_obs, 5),
            "selected_betas": [b0, b1],
        },
        "dirichlet_wb1": {
            "obs": round(dir_wb1_obs, 5),
            "selected_alphas": [a0_wb1, a1_wb1],
        },
        "dirichlet_lap1": {
            "obs": round(dir_lap1_obs, 5),
            "selected_alphas": [a0_lap, a1_lap],
        },
    }
    if compute_null_for_cal:
        rng_n = random.Random(rng_seed + 999)
        m0 = _shuffle_pages_segs(fold0, rng_n)
        m1 = _shuffle_pages_segs(fold1, rng_n)
        mc0 = _build_train_counts(m0)
        mc1 = _build_train_counts(m1)
        _, mtp0 = _extract_uni_and_pairs(m0)
        _, mtp1 = _extract_uni_and_pairs(m1)
        nb0 = nested_cv_select(m0, _eval_wb_proper_pre, WB_BETA_GRID)
        nb1 = nested_cv_select(m1, _eval_wb_proper_pre, WB_BETA_GRID)
        out["wb_calibrated"]["nul_check"] = round(
            0.5 * (_eval_wb_proper_pre(mc0, mtp1, nb0) + _eval_wb_proper_pre(mc1, mtp0, nb1)), 5
        )
        na0 = nested_cv_select(m0, dir_wb1_pre, DIR_ALPHA_GRID)
        na1 = nested_cv_select(m1, dir_wb1_pre, DIR_ALPHA_GRID)
        out["dirichlet_wb1"]["nul_check"] = round(
            0.5 * (_eval_dirichlet_pre(mc0, mtp1, na0, backoff="wb1") + _eval_dirichlet_pre(mc1, mtp0, na1, backoff="wb1")), 5
        )
        nl0 = nested_cv_select(m0, dir_lap_pre, DIR_ALPHA_GRID)
        nl1 = nested_cv_select(m1, dir_lap_pre, DIR_ALPHA_GRID)
        out["dirichlet_lap1"]["nul_check"] = round(
            0.5 * (_eval_dirichlet_pre(mc0, mtp1, nl0, backoff="laplace1") + _eval_dirichlet_pre(mc1, mtp0, nl1, backoff="laplace1")), 5
        )
    return out


def eval_before_after_s83(
    fold0,
    fold1,
    *,
    apply_fusion: bool = True,
    rng_seed: int = 20270102,
) -> Dict[str, object]:
    before = eval_split_estimators(fold0, fold1, rng_seed=rng_seed)
    res: Dict[str, object] = {"before": before}
    if apply_fusion:
        f0 = s83_fusionner_segments(fold0)
        f1 = s83_fusionner_segments(fold1)
        after = eval_split_estimators(f0, f1, rng_seed=rng_seed + 17)
        res["after"] = after
        ratios = {}
        for est, key in (
            ("wb_bugged", "obs_minus_nul"),
            ("wb_std_proper_beta1", "obs_minus_nul"),
            ("wb_calibrated", "obs"),
            ("dirichlet_wb1", "obs"),
            ("dirichlet_lap1", "obs"),
        ):
            bv = before[est][key]
            av = after[est][key]
            ratios[est] = round(av / bv, 3) if bv and bv > 1e-6 else None
        res["ratio_after_over_before"] = ratios
    return res


def run_bias2_s83(
    zl_pages: Sequence[vio.FolioPage],
    it_pages: Sequence[vio.FolioPage],
) -> Dict[str, object]:
    t0 = time.time()
    fab_dir = REPO_ROOT / "research/2026-12-19-fabrication"
    s83_dir = REPO_ROOT / "research/2027-01-02-signes-interchangeables"
    s83_arch = json.loads((s83_dir / "RESULTATS.json").read_text())

    # Check filesystem for REGLAGES6_B.json
    reglages_files = sorted(p.name for p in fab_dir.glob("REGLAGES*.json"))
    has_reglages6_b = (fab_dir / "REGLAGES6_B.json").exists()
    assert not has_reglages6_b, "Unexpected REGLAGES6_B.json found"

    R4_B = json.loads((fab_dir / "REGLAGES4.json").read_text())
    R4b_B = json.loads((fab_dir / "REGLAGES4b.json").read_text())
    R4_A = json.loads((fab_dir / "REGLAGES4_A.json").read_text())
    R6_A = json.loads((fab_dir / "REGLAGES6_A.json").read_text())

    # Variant B-calibrated v6 parameter sets
    R6_B_accordB = dict(R6_A, accord=R4_B["accord"])
    R6_B_corr_R4 = dict(R4_B, neuf=R6_A["neuf"], variantes_jetables=1)
    R6_B_corr_R4b = dict(R4b_B, neuf=R6_A["neuf"], variantes_jetables=1)

    # Exact verification of fusion.py archived RESULTATS.json (bridged, page split, seed 20270102)
    zl_a_pages = [p for p in zl_pages if p.language == "A" and p.prose_lines]
    zl_b_pages = [p for p in zl_pages if p.language == "B" and p.prose_lines]
    it_a_pages = [p for p in it_pages if p.language == "A" and p.prose_lines]
    it_b_pages = [p for p in it_pages if p.language == "B" and p.prose_lines]

    # Check legacy bridged ZL_B matches archived 0.216 within Monte Carlo null noise (~0.004)
    zl_b_leg = pages_to_segments(zl_b_pages, prose_only=True, bridge_gaps=True)
    repro_zlb = eval_before_after_s83(zl_b_leg[0::2], zl_b_leg[1::2], apply_fusion=True, rng_seed=20270102)
    assert abs(repro_zlb["before"]["wb_bugged"]["obs_minus_nul"] - s83_arch["voynich_ZL_B"]["dependance_avant"]) < 0.01

    # Helper to build simulated book aligned to real FolioPage bifolios so we can do BOTH page split & bifolio split!
    def simulate_with_bifolios(lang: str, R: Dict[str, float], seed: int):
        src_pages = zl_a_pages if lang == "A" else zl_b_pages
        kept_pages = [p for p in src_pages if sum(1 for ln in p.prose_lines if ln.n_clean > 0) >= 2]
        mep = v4_extract_layout(kept_pages)
        res, marq, ch = v4_fit_from_pages(src_pages, R["reserve"])
        sim = v4_fabriquer(mep, res, R, marq, ch, seed)
        assert len(sim) == len(kept_pages)
        segs_all = word_pages_to_segments(sim)
        odd_idx = [i for i, p in enumerate(kept_pages) if p.bifolio.isdigit() and int(p.bifolio) % 2 == 1]
        even_idx = [i for i, p in enumerate(kept_pages) if p.bifolio.isdigit() and int(p.bifolio) % 2 == 0]
        return segs_all, [segs_all[i] for i in odd_idx], [segs_all[i] for i in even_idx]

    # Build clean corpora for comparative table
    comparative: Dict[str, object] = {}

    # 1. Voynich ZL_A, ZL_B, IT_A, IT_B (clean non-bridged, BOTH page split & strict bifolio split)
    for cname, plist in (
        ("ZL_A", zl_a_pages),
        ("ZL_B", zl_b_pages),
        ("IT_A", it_a_pages),
        ("IT_B", it_b_pages),
    ):
        segs_clean = pages_to_segments(plist, prose_only=True, bridge_gaps=False)
        p_odd, p_even = vio.split_by_bifolio_parity(plist)
        segs_bo = pages_to_segments(p_odd, prose_only=True, bridge_gaps=False)
        segs_be = pages_to_segments(p_even, prose_only=True, bridge_gaps=False)
        comparative[cname] = {
            "page_split_clean": eval_before_after_s83(segs_clean[0::2], segs_clean[1::2], apply_fusion=True),
            "bifolio_split_clean": eval_before_after_s83(segs_bo, segs_be, apply_fusion=True),
        }

    # 2. Generators: v4_A, v4_B (R4 & R4b), v6_A, v6_B_orig (R6A), v6_B_accordB, v6_B_corr_R4, v6_B_corr_R4b
    gen_specs = [
        ("v4_A", "A", R4_A),
        ("v4_B_R4", "B", R4_B),
        ("v4_B_R4b", "B", R4b_B),
        ("v6_A", "A", R6_A),
        ("v6_B_orig_R6A", "B", R6_A),
        ("v6_B_accordB", "B", R6_B_accordB),
        ("v6_B_corr_R4", "B", R6_B_corr_R4),
        ("v6_B_corr_R4b", "B", R6_B_corr_R4b),
    ]
    for gname, lang, R in gen_specs:
        # Exact seed 2001 (matching fusion.py:89)
        segs_all, segs_bo, segs_be = simulate_with_bifolios(lang, R, 2001)
        comparative[gname] = {
            "seed_2001_page_split": eval_before_after_s83(segs_all[0::2], segs_all[1::2], apply_fusion=True),
            "seed_2001_bifolio_split": eval_before_after_s83(segs_bo, segs_be, apply_fusion=True),
        }

    # Multi-seed stability check (10 fixed seeds 2001..2010) for v6_B_orig vs v6_B_corr_R4 vs v6_B_corr_R4b vs v4_B_R4
    v6b_multiseed: Dict[str, object] = {}
    ms_seeds = list(range(2001, 2011))
    for gname, R in (
        ("v4_B_R4", R4_B),
        ("v6_B_orig_R6A", R6_A),
        ("v6_B_accordB", R6_B_accordB),
        ("v6_B_corr_R4", R6_B_corr_R4),
        ("v6_B_corr_R4b", R6_B_corr_R4b),
    ):
        vals: Dict[str, List[float]] = collections.defaultdict(list)
        for s in ms_seeds:
            segs_all, segs_bo, segs_be = simulate_with_bifolios("B", R, s)
            ev_bf = eval_before_after_s83(segs_bo, segs_be, apply_fusion=True, rng_seed=20270102 + s)
            vals["wb_bugged_before"].append(ev_bf["before"]["wb_bugged"]["obs_minus_nul"])
            vals["wb_bugged_after"].append(ev_bf["after"]["wb_bugged"]["obs_minus_nul"])
            vals["wb_cal_before"].append(ev_bf["before"]["wb_calibrated"]["obs"])
            vals["wb_cal_after"].append(ev_bf["after"]["wb_calibrated"]["obs"])
            vals["dir_wb1_before"].append(ev_bf["before"]["dirichlet_wb1"]["obs"])
            vals["dir_wb1_after"].append(ev_bf["after"]["dirichlet_wb1"]["obs"])
            vals["dir_lap1_before"].append(ev_bf["before"]["dirichlet_lap1"]["obs"])
            vals["dir_lap1_after"].append(ev_bf["after"]["dirichlet_lap1"]["obs"])
            if ev_bf["ratio_after_over_before"]["wb_bugged"] is not None:
                vals["ratio_wb_bugged"].append(ev_bf["ratio_after_over_before"]["wb_bugged"])
            if ev_bf["ratio_after_over_before"]["dirichlet_wb1"] is not None:
                vals["ratio_dir_wb1"].append(ev_bf["ratio_after_over_before"]["dirichlet_wb1"])
        v6b_multiseed[gname] = {k: summarize_series(v) for k, v in vals.items() if v}

    # 3. Timm (raw & clean) + local Latin & Italian corpora
    timm_raw_segs = word_pages_to_segments(vio.paginate_word_lines(vio.load_timm(strip_comments=False), 30))
    timm_clean_segs = word_pages_to_segments(vio.paginate_word_lines(vio.load_timm(strip_comments=True), 30))
    comparative["Timm_raw"] = {
        "page_split": eval_before_after_s83(timm_raw_segs[0::2], timm_raw_segs[1::2], apply_fusion=True),
    }
    comparative["Timm_clean"] = {
        "page_split": eval_before_after_s83(timm_clean_segs[0::2], timm_clean_segs[1::2], apply_fusion=True),
    }

    for cname, ctrl_key, max_w in (
        ("latin_pline16", "latin_pline16", None),
        ("latin_apuleius_23k", "latin_apuleius", 23000),
        ("latin_apuleius_full", "latin_apuleius", None),
        ("italian_manzoni_23k", "italian_manzoni", 23000),
        ("italian_manzoni_slice2_23k", "italian_manzoni_slice2", 23000),
    ):
        segs = word_pages_to_segments(vio.load_control_corpus(ctrl_key, max_words=max_w))
        comparative[cname] = {
            "page_split": eval_before_after_s83(segs[0::2], segs[1::2], apply_fusion=False),
        }

    return {
        "source_lines": "research/2027-01-02-signes-interchangeables/fusion.py:25-54, 86",
        "archived_RESULTATS_json": s83_arch,
        "legacy_ZL_B_reproduction": repro_zlb,
        "bug_2b_filesystem_audit": {
            "REGLAGES6_B_json_exists": has_reglages6_b,
            "available_REGLAGES_files": reglages_files,
            "fusion_py_line_86_loaded": "REGLAGES6_A.json",
            "R6_A_key_params": {k: R6_A[k] for k in ("accord", "gauche", "reserve", "neuf", "variantes_jetables", "tel_quel")},
            "R4_B_key_params": {k: R4_B[k] for k in ("accord", "gauche", "reserve", "tel_quel")},
            "R4b_B_key_params": {k: R4b_B[k] for k in ("accord", "gauche", "reserve", "tel_quel")},
        },
        "comparative_table": comparative,
        "v6_B_multiseed_bifolio_split": {"seeds": ms_seeds, "summary": v6b_multiseed},
        "elapsed_sec": round(time.time() - t0, 2),
    }


# =============================================================================
# BIAS 3: Timm `#Properties` header ingestion across 7 scripts
# =============================================================================

def compute_excess_i(
    words: Sequence[str],
    *,
    block_size: int = 100,
    min_freq: int = 5,
    n_shuffles: int = 50,
    seed: int = 20261225,
) -> Dict[str, float]:
    """Montemurro-Zanette (2013) Excess_I over equal-sized blocks of `block_size` words."""
    n_blocks = len(words) // block_size
    if n_blocks < 2:
        return {}
    trimmed = list(words[: n_blocks * block_size])
    counts = collections.Counter(trimmed)
    vocab = [w for w, c in counts.items() if c >= min_freq]
    vocab_set = set(vocab)

    def block_entropies(seq: Sequence[str]) -> Dict[str, float]:
        per_w: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
        for b_idx in range(n_blocks):
            blk = seq[b_idx * block_size : (b_idx + 1) * block_size]
            for w in blk:
                if w in vocab_set:
                    per_w[w][b_idx] += 1
        ent = {}
        for w in vocab:
            tot = counts[w]
            h = 0.0
            for c in per_w[w].values():
                p = c / tot
                h -= p * math.log2(p)
            ent[w] = h
        return ent

    h_obs = block_entropies(trimmed)
    h_rand_sum: Dict[str, float] = {w: 0.0 for w in vocab}
    rng = random.Random(seed)
    buf = list(trimmed)
    for _ in range(n_shuffles):
        rng.shuffle(buf)
        hr = block_entropies(buf)
        for w in vocab:
            h_rand_sum[w] += hr[w] / n_shuffles

    tot_tok = sum(counts[w] for w in vocab)
    ex_weighted = sum(counts[w] * (h_rand_sum[w] - h_obs[w]) for w in vocab) / tot_tok
    ex_type_mean = sum(h_rand_sum[w] - h_obs[w] for w in vocab) / len(vocab)
    return {
        "n_words_used": len(trimmed),
        "n_blocks": n_blocks,
        "block_size": block_size,
        "min_freq": min_freq,
        "n_types_ge_min_freq": len(vocab),
        "excess_i_token_weighted_bits": round(ex_weighted, 5),
        "excess_i_type_mean_bits": round(ex_type_mean, 5),
    }


def compute_rep_ratio_global(words: Sequence[str]) -> Dict[str, object]:
    """Global RepRatio(k=1) overall and stratified by word frequency."""
    n = len(words)
    c = collections.Counter(words)
    obs_all = sum(words[i] == words[i + 1] for i in range(n - 1))
    exp_all = (n - 1) * sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
    strata = {}
    for label, lo, hi in (("freq_2_5", 2, 5), ("freq_6_30", 6, 30), ("freq_31_100", 31, 100), ("freq_gt_100", 101, 10**9)):
        sub_types = {w for w, v in c.items() if lo <= v <= hi}
        obs_s = sum(words[i] == words[i + 1] and words[i] in sub_types for i in range(n - 1))
        exp_s = (n - 1) * sum(c[w] * (c[w] - 1) for w in sub_types) / (n * (n - 1))
        strata[label] = {
            "n_types": len(sub_types),
            "obs": obs_s,
            "exp": round(exp_s, 3),
            "ratio": round(obs_s / exp_s, 4) if exp_s > 0 else None,
        }
    return {
        "n_words": n,
        "obs_k1": obs_all,
        "exp_k1": round(exp_all, 3),
        "rep_ratio_k1": round(obs_all / exp_all, 4) if exp_all > 0 else None,
        "by_freq_stratum": strata,
    }


def repetition_py_rapports(word_pages: Sequence[Sequence[str]], *, truncate_n: Optional[int] = 9000) -> Dict[str, object]:
    """Exact replica of `research/2026-12-16-repertoire/repetition.py:10-27`."""
    flat_pages = [[w for w in p if w] for p in word_pages]
    if truncate_n is not None:
        out_p, t = [], 0
        for p in flat_pages:
            if t >= truncate_n:
                break
            out_p.append(p)
            t += len(p)
        flat_pages = out_p
    out = {}
    for d in (1, 2, 3):
        obs = att = 0.0
        for p in flat_pages:
            n = len(p)
            if n <= d + 1:
                continue
            obs += sum(p[i] == p[i + d] for i in range(n - d))
            c = collections.Counter(p)
            att += (n - d) * sum(k * (k - 1) for k in c.values()) / (n * (n - 1))
        out[f"d{d}"] = {
            "observe": int(obs),
            "attendu": round(att, 2),
            "rapport": round(obs / att, 3) if att else None,
        }
    return out


def decouper_commun(compte: collections.Counter, passes: int = 12, graine: int = 1, bits_par_signe: float = 8.0):
    """Exact replica of `commun.py:64-122` MDL 2-piece split used by `roues.py`."""
    rnd = random.Random(graine)
    U: collections.Counter = collections.Counter()
    P: collections.Counter = collections.Counter()
    S: collections.Counter = collections.Counter()
    ana = {}
    tp: collections.Counter = collections.Counter()
    ts: collections.Counter = collections.Counter()
    for w in compte:
        for i in range(1, len(w)):
            tp[w[:i]] += 1
            ts[w[i:]] += 1
    NB = 0
    for w, n in compte.items():
        if len(w) < 2:
            ana[w] = (w, None)
            U[w] += n
            continue
        i = max(range(1, len(w)), key=lambda idx: math.log(tp[w[:idx]]) + math.log(ts[w[idx:]]))
        ana[w] = (w[:i], w[i:])
        P[w[:i]] += n
        S[w[i:]] += n
        NB += n
    NU = sum(U.values())
    mots = sorted(compte)

    def cout(c_val, N_val, n_val, typ):
        neuf = (len(typ) + 1) * bits_par_signe if c_val == 0 else 0.0
        return neuf - n_val * math.log2((c_val + n_val) / (N_val + n_val))

    for _ in range(passes):
        rnd.shuffle(mots)
        chg = 0
        for w in mots:
            n_val = compte[w]
            a = ana[w]
            if a[1] is None:
                U[w] -= n_val
                NU -= n_val
                if U[w] == 0:
                    del U[w]
            else:
                P[a[0]] -= n_val
                S[a[1]] -= n_val
                NB -= n_val
                if P[a[0]] == 0:
                    del P[a[0]]
                if S[a[1]] == 0:
                    del S[a[1]]
            tot = NU + NB + n_val
            best = (cout(U.get(w, 0), NU, n_val, w) - n_val * math.log2((NU + n_val + 1) / (tot + 2)), (w, None))
            for i in range(1, len(w)):
                p_part, s_part = w[:i], w[i:]
                c_val = (
                    cout(P.get(p_part, 0), NB, n_val, p_part)
                    + cout(S.get(s_part, 0), NB, n_val, s_part)
                    - n_val * math.log2((NB + n_val + 1) / (tot + 2))
                )
                if c_val < best[0]:
                    best = (c_val, (p_part, s_part))
            b = best[1]
            if b != a:
                chg += 1
            ana[w] = b
            if b[1] is None:
                U[w] += n_val
                NU += n_val
            else:
                P[b[0]] += n_val
                S[b[1]] += n_val
                NB += n_val
        if chg == 0:
            break
    return ana


def roues_py_analyser(pages: Sequence[Sequence[Sequence[str]]], graine: int = 1) -> Dict[str, object]:
    """Exact replica of `research/2026-12-17-roues-combinatoires/roues.py:10-47`."""
    r = random.Random(graine)
    compte = collections.Counter(w for p in pages for l in p for w in l if w)
    brut = decouper_commun(compte, bits_par_signe=8.0)
    ana = {w: (a[0], a[1] or "") for w, a in brut.items()}

    def paires(pp):
        return [(ana[l[i]], ana[l[i + 1]]) for p in pp for l in p for i in range(len(l) - 1) if l[i] and l[i + 1]]

    def un_seul(P_list):
        return sum((a[0] == b[0]) != (a[1] == b[1]) for a, b in P_list) / len(P_list)

    P_list = paires(pages)
    obs = un_seul(P_list)
    nul = []
    for _ in range(200):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]
            r.shuffle(mots)
            it = iter(mots)
            mp.append([[next(it) for _ in l] for l in p])
        nul.append(un_seul(paires(mp)))
    out: Dict[str, object] = {
        "mots": sum(compte.values()),
        "paires": len(P_list),
        "un_seul_morceau_change": round(obs, 4),
        "hasard": round(sum(nul) / len(nul), 4),
        "rapport": round(obs / (sum(nul) / len(nul)), 3),
    }
    for nom, fixe, mobile, filtre in (
        ("fins", 0, 1, None),
        ("debuts", 1, 0, None),
        ("mots_entiers", 1, 0, True),
        ("debuts_seuls", 1, 0, False),
    ):
        c = collections.Counter(
            (a[mobile], b[mobile])
            for a, b in P_list
            if a[fixe] == b[fixe] and a[mobile] != b[mobile] and (filtre is None or (a[fixe] == "") == filtre)
        )
        couples = {tuple(sorted(k)) for k in c}
        gardes = [k for k in couples if c[k] + c[(k[1], k[0])] >= 5]
        tot = sum(c[k] + c[(k[1], k[0])] for k in gardes)
        if not tot:
            out["sens_" + nom] = None
            continue
        indice = sum(abs(c[k] - c[(k[1], k[0])]) for k in gardes) / tot
        ns = [c[k] + c[(k[1], k[0])] for k in gardes]
        tirages = [
            sum(abs(2 * sum(r.random() < 0.5 for _ in range(n)) - n) for n in ns) / tot
            for _ in range(500)
        ]
        m = sum(tirages) / len(tirages)
        out["sens_" + nom] = {
            "couples": len(gardes),
            "passages": tot,
            "indice": round(indice, 4),
            "hasard": round(m, 4),
            "ecart": round(indice - m, 4),
        }
    return out


def listes_py_mesurer(pages: Sequence[Sequence[Sequence[str]]]) -> Dict[str, object]:
    """Exact replica of `research/2026-12-18-listes-et-nombres/listes.py:31-81`."""
    r = random.Random(20261218)
    pages = [[l for l in p if l] for p in pages]
    pages = [p for p in pages if len(p) >= 2]

    def stat_ch(pp):
        P = [(p[i][0], p[i + 1][0]) for p in pp for i in range(len(p) - 1) if p[i] and p[i + 1] and p[i][0] and p[i + 1][0]]
        c = collections.Counter(P)
        return sum(1 for x in P if c[x] >= 2) / max(1, len(P)), len(P)

    obs_ch, np_ch = stat_ch(pages)
    nul_ch = [stat_ch([r.sample(p, len(p)) for p in pages])[0] for _ in range(500)]
    m_ch = sum(nul_ch) / len(nul_ch)

    def stat_v(pp):
        return sum(
            1
            for p in pp
            for i in range(len(p) - 1)
            for j in range(min(5, len(p[i]), len(p[i + 1])))
            if p[i][j] and p[i][j] == p[i + 1][j]
        )

    obs_v = stat_v(pages)
    nul_v = []
    for _ in range(500):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]
            r.shuffle(mots)
            it = iter(mots)
            mp.append([[next(it) for _ in l] for l in p])
        nul_v.append(stat_v(mp))
    m_v = sum(nul_v) / len(nul_v)

    def stat_s(pp):
        seqs = [[w for l in p for w in l if w] for p in pp]
        c = collections.Counter(tuple(s[i : i + 3]) for s in seqs for i in range(len(s) - 2))
        tot = sum(len(s) for s in seqs)
        pris = 0
        for s in seqs:
            m = [False] * len(s)
            for i in range(len(s) - 2):
                if c[tuple(s[i : i + 3])] >= 2:
                    m[i] = m[i + 1] = m[i + 2] = True
            pris += sum(m)
        return pris / tot

    obs_s = stat_s(pages)
    nul_s = []
    for _ in range(200):
        mp = []
        for p in pages:
            mots = [w for l in p for w in l]
            r.shuffle(mots)
            mp.append([mots])
        nul_s.append(stat_s(mp))
    m_s = sum(nul_s) / len(nul_s)

    return {
        "mots": sum(len(l) for p in pages for l in p),
        "lignes": sum(len(l) for l in pages),
        "chaines_debuts_de_ligne": {
            "paires": np_ch,
            "observe": round(obs_ch, 4),
            "hasard": round(m_ch, 4),
            "rapport": round(obs_ch / m_ch, 2) if m_ch else None,
        },
        "alignement_vertical": {
            "observe": obs_v,
            "hasard": round(m_v, 2),
            "rapport": round(obs_v / m_v, 2) if m_v else None,
        },
        "suites_repetees": {
            "observe": round(obs_s, 4),
            "hasard": round(m_s, 4),
            "rapport": round(obs_s / m_s, 2) if m_s else None,
        },
    }


def mesures_py_timm(pages: Sequence[Sequence[Sequence[str]]], n_trunc: int = 9000) -> Dict[str, object]:
    """Exact replica of `research/2026-12-08-message-ou-generateur/mesures.py:57-80`."""
    trunc, t = [], 0
    for p in pages:
        if t >= n_trunc:
            break
        trunc.append(p)
        t += sum(len(l) for l in p)
    r = random.Random(7)

    def paires_de(blocs):
        return [(b[i], b[i + 1]) for b in blocs for i in range(len(b) - 1) if b[i] and b[i + 1]]

    def info_mutuelle(P_list):
        n = len(P_list)
        ab = collections.Counter(P_list)
        a = collections.Counter(x for x, _ in P_list)
        b = collections.Counter(y for _, y in P_list)
        return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())

    def ressemblance(P_list):
        return sum(1.0 - lev(a, b) / max(len(a), len(b)) for a, b in P_list) / len(P_list)

    def debut_ligne(pp):
        prem = collections.Counter(l[0][0] for p in pp for l in p if l and l[0])
        autres = collections.Counter(w[0] for p in pp for l in p for w in l[1:] if w)
        return js_div(prem, autres)

    blocs = [[w for l in p for w in l] for p in trunc]
    P_list = paires_de(blocs)
    im, rs, dl, reps = [], [], [], []
    for _ in range(10):
        mp = []
        for p in trunc:
            mots = [w for l in p for w in l]
            r.shuffle(mots)
            it = iter(mots)
            mp.append([[next(it) for _ in l] for l in p])
        Q = paires_de([[w for l in p for w in l] for p in mp])
        im.append(info_mutuelle(Q))
        rs.append(ressemblance(Q))
        dl.append(debut_ligne(mp))
        reps.append(sum(a == b for a, b in Q) / len(Q))
    moy = lambda v: sum(v) / len(v)
    return {
        "mots": sum(len(b) for b in blocs),
        "types": len({w for b in blocs for w in b if w}),
        "ordre_bits": round(info_mutuelle(P_list) - moy(im), 4),
        "ressemblance_voisins": round(ressemblance(P_list) - moy(rs), 4),
        "repetition_immediate": round(sum(a == b for a, b in P_list) / len(P_list), 4),
        "repetition_attendue": round(moy(reps), 4),
        "debut_de_ligne_bits": round(debut_ligne(trunc) - moy(dl), 4),
    }


def run_bias3_timm(zl_pages: Sequence[vio.FolioPage]) -> Dict[str, object]:
    t0 = time.time()
    seven_scripts = [
        ("research/2026-12-08-message-ou-generateur/executer.py", 43),
        ("research/2026-12-08-message-ou-generateur/mesures.py", 98),
        ("research/2026-12-16-repertoire/repetition.py", 48),
        ("research/2026-12-17-roues-combinatoires/roues.py", 56),
        ("research/2026-12-18-listes-et-nombres/listes.py", 95),
        ("research/2026-12-19-fabrication/batterie.py", 107),
        ("research/2027-01-02-signes-interchangeables/fusion.py", 84),
    ]
    verified_occurrences = []
    for rel, expected_line in seven_scripts:
        lines = (REPO_ROOT / rel).read_text(encoding="utf-8").splitlines()
        code_line = lines[expected_line - 1].strip()
        assert "timm_generated_text.txt" in code_line, f"{rel}:{expected_line} mismatch: {code_line}"
        assert "startswith('#')" not in code_line and 'startswith("#")' not in code_line
        verified_occurrences.append({"file": rel, "line": expected_line, "code": code_line})

    # Also record intentional historical replay in repeats.py:39-40
    rep_lines = (REPO_ROOT / "research/2026-12-12-initiales-masquees/src/repeats.py").read_text().splitlines()
    repeats_note = {
        "file": "research/2026-12-12-initiales-masquees/src/repeats.py",
        "lines": "38-40",
        "comment": rep_lines[37].strip(),
        "code": rep_lines[39].strip(),
        "note": "Intentional historical reproduction of repetition.py:48; clean analysis at line 229 strips '#'.",
    }

    header_info = vio.inspect_timm_header()
    raw_lines = vio.load_timm(strip_comments=False)
    clean_lines = vio.load_timm(strip_comments=True)
    raw_pages = vio.paginate_word_lines(raw_lines, 30)
    clean_pages = vio.paginate_word_lines(clean_lines, 30)
    raw_words = [w for l in raw_lines for w in l]
    clean_words = [w for l in clean_lines for w in l]

    # Check exact reproduction of archived REFERENCES.json / MESURES.json / RESULTATS.json
    bat_raw = batterie_mesurer(raw_pages, graine=1, n_mel=30)
    bat_clean = batterie_mesurer(clean_pages, graine=1, n_mel=30)
    ref_arch = json.loads((REPO_ROOT / "research/2026-12-19-fabrication/REFERENCES.json").read_text())["generateur_timm"]
    assert bat_raw["mots"] == ref_arch["mots"] == 10902
    assert bat_raw["entropie_signe_suivant_bits"] == ref_arch["entropie_signe_suivant_bits"] == 2.2
    assert bat_raw["longueur_moyenne"] == ref_arch["longueur_moyenne"] == 4.76

    # S83 before/after
    raw_segs = word_pages_to_segments(raw_pages)
    clean_segs = word_pages_to_segments(clean_pages)
    s83_raw = eval_before_after_s83(raw_segs[0::2], raw_segs[1::2], apply_fusion=True, rng_seed=20270102)
    s83_clean = eval_before_after_s83(clean_segs[0::2], clean_segs[1::2], apply_fusion=True, rng_seed=20270102)

    # Excess_I (Timm raw vs clean + ZL_B clean reference)
    zl_b_words = [w for p in zl_pages if p.language == "B" for ln in p.prose_lines for w in ln.clean_tokens]
    ex_raw = compute_excess_i(raw_words, block_size=100, min_freq=5, n_shuffles=50, seed=20261225)
    ex_clean = compute_excess_i(clean_words, block_size=100, min_freq=5, n_shuffles=50, seed=20261225)
    ex_zlb = compute_excess_i(zl_b_words, block_size=100, min_freq=5, n_shuffles=50, seed=20261225)

    # RepRatio(k=1): global + repetition.py (9k & full) + batterie within-page
    rr_raw = compute_rep_ratio_global(raw_words)
    rr_clean = compute_rep_ratio_global(clean_words)
    rr_zlb = compute_rep_ratio_global(zl_b_words)
    reppy_raw_9k = repetition_py_rapports([[w for l in p for w in l] for p in raw_pages], truncate_n=9000)
    reppy_clean_9k = repetition_py_rapports([[w for l in p for w in l] for p in clean_pages], truncate_n=9000)
    reppy_raw_full = repetition_py_rapports([[w for l in p for w in l] for p in raw_pages], truncate_n=None)
    reppy_clean_full = repetition_py_rapports([[w for l in p for w in l] for p in clean_pages], truncate_n=None)
    # Verify exact reproduction of repetition.py archived RESULTATS.json
    rep_arch = json.loads((REPO_ROOT / "research/2026-12-16-repertoire/RESULTATS.json").read_text())["generateur"]["timm"]
    assert reppy_raw_9k == rep_arch, (reppy_raw_9k, rep_arch)

    # roues.py, listes.py, mesures.py before/after
    roues_raw = roues_py_analyser(raw_pages, graine=1)
    roues_clean = roues_py_analyser(clean_pages, graine=1)
    listes_raw = listes_py_mesurer(raw_pages)
    listes_clean = listes_py_mesurer(clean_pages)
    mesures_raw = mesures_py_timm(raw_pages, n_trunc=9000)
    mesures_clean = mesures_py_timm(clean_pages, n_trunc=9000)
    mes_arch = json.loads((REPO_ROOT / "research/2026-12-08-message-ou-generateur/MESURES.json").read_text())["timm"]
    assert mesures_raw["mots"] == mes_arch["mots"] == 9270

    # Length distribution + h2
    len_raw = length_stats(raw_words)
    len_clean = length_stats(clean_words)
    h2_raw_leg = round(compute_h2(raw_words, include_end=False), 5)
    h2_clean_leg = round(compute_h2(clean_words, include_end=False), 5)
    h2_raw_cln = round(compute_h2(raw_words, include_end=True), 5)
    h2_clean_cln = round(compute_h2(clean_words, include_end=True), 5)

    return {
        "verified_seven_scripts": verified_occurrences,
        "additional_intentional_replay": repeats_note,
        "header_pollution_audit": header_info,
        "s83_fusion": {"before_raw": s83_raw, "after_clean": s83_clean},
        "excess_i_100w_blocks": {
            "timm_raw": ex_raw,
            "timm_clean": ex_clean,
            "zl_b_reference": ex_zlb,
        },
        "rep_ratio_k1": {
            "global_timm_raw": rr_raw,
            "global_timm_clean": rr_clean,
            "global_zl_b_reference": rr_zlb,
            "repetition_py_9k_raw": reppy_raw_9k,
            "repetition_py_9k_clean": reppy_clean_9k,
            "repetition_py_full_raw": reppy_raw_full,
            "repetition_py_full_clean": reppy_clean_full,
        },
        "h2": {
            "legacy_no_dollar_raw": h2_raw_leg,
            "legacy_no_dollar_clean": h2_clean_leg,
            "legacy_delta_raw_minus_clean": round(h2_raw_leg - h2_clean_leg, 5),
            "clean_with_dollar_raw": h2_raw_cln,
            "clean_with_dollar_clean": h2_clean_cln,
            "clean_delta_raw_minus_clean": round(h2_raw_cln - h2_clean_cln, 5),
        },
        "length_distribution": {"timm_raw": len_raw, "timm_clean": len_clean},
        "batterie_py": {"before_raw": bat_raw, "after_clean": bat_clean},
        "mesures_py": {"before_raw": mesures_raw, "after_clean": mesures_clean},
        "roues_py": {"before_raw": roues_raw, "after_clean": roues_clean},
        "listes_py": {"before_raw": listes_raw, "after_clean": listes_clean},
        "elapsed_sec": round(time.time() - t0, 2),
    }


# =============================================================================
# BIAS 4: f115r (<@H=2>/<@H=3>), repo scope, <->/None bridging, missing $ in h2
# =============================================================================

def audit_repo_hand_parsers() -> Dict[str, object]:
    """Classify every `.py` script in the repo that parses IVTFF header metadata & uses Hand (`H`)."""
    tracks_inline: List[str] = []
    explicitly_handles_at_or_f115r: List[str] = []
    strips_only_no_track: List[str] = []
    misses_inline_hand: List[str] = []

    for p in sorted(REPO_ROOT.rglob("*.py")):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        rel = str(p.relative_to(REPO_ROOT))
        # Must parse IVTFF page header tags ($X=Y)
        if not re.search(r"<!.*\$|\\\$[\(\[A-Z]|split\([\"']\$|\$[HLQBPFI]=", txt):
            continue
        clean = re.sub(r"\bdef\s+main\b|__main__|\bmain\s*\(", "", txt)
        uses_hand = bool(
            re.search(
                r"\$H|[\"']H[\"']|[\"']\$H[\"']|\bhand\b|\bhands\b|\bmains\b|\.hand\b",
                clean,
                re.I,
            )
        )
        if not uses_hand:
            continue

        tracks = bool(
            re.search(
                r"<@H=\(|<@H=\[|index\([\"']<@H=|split\([\"']<@H=|re\.compile\([^)]*<@H=|@H=.*HAND\.search",
                txt,
            )
        )
        if tracks:
            tracks_inline.append(rel)
        elif "<@H=" in txt:
            strips_only_no_track.append(rel)
        elif ("f115r" in txt and ("!=" in txt or "exclude" in txt.lower())) or re.search(r"['\"]@['\"]", txt):
            explicitly_handles_at_or_f115r.append(rel)
        else:
            misses_inline_hand.append(rel)

    return {
        "total_ivtff_hand_scripts": (
            len(tracks_inline)
            + len(explicitly_handles_at_or_f115r)
            + len(strips_only_no_track)
            + len(misses_inline_hand)
        ),
        "tracks_inline_at_H_count": len(tracks_inline),
        "tracks_inline_at_H_files": tracks_inline,
        "explicitly_handles_f115r_or_at_count": len(explicitly_handles_at_or_f115r),
        "explicitly_handles_f115r_or_at_files": explicitly_handles_at_or_f115r,
        "strips_at_H_without_updating_hand_count": len(strips_only_no_track),
        "strips_at_H_without_updating_hand_files": strips_only_no_track,
        "ignores_at_H_completely_count": len(misses_inline_hand),
        "ignores_at_H_completely_files": misses_inline_hand,
    }


def _r7_boundary(ln: vio.LocusLine, by_id: Dict[str, vio.LocusLine]) -> str:
    if ln.is_para_end:
        return "closure"
    nxt = by_id.get(f"{ln.folio}.{ln.locus_num_int + 1}")
    if nxt and nxt.order == ln.order + 1 and nxt.loc_prefix == "+" and not nxt.is_para_start:
        return "wrap"
    return "other"


def compute_contrasts_EI(
    lines: Sequence[vio.LocusLine],
    by_id: Dict[str, vio.LocusLine],
    *,
    require_no_gap: bool = False,
) -> Dict[str, Dict[str, object]]:
    """Exact Mantel-Haenszel Contrast E (`-m/-g`) and Contrast I (`-n/-l`) from `two_constraints.py:306-341`."""
    groups: Dict[str, Dict[Tuple[str, str, str], List[int]]] = {
        "I": collections.defaultdict(lambda: [0, 0, 0, 0]),
        "E": collections.defaultdict(lambda: [0, 0, 0, 0]),
    }
    used_lines = 0
    for ln in lines:
        if require_no_gap and ln.has_gap:
            continue
        if ln.n_clean < 2:
            continue
        role = _r7_boundary(ln, by_id)
        if role not in ("wrap", "closure"):
            continue
        # Only lines with clean final word (no gap at right edge)
        if not ln.segments[-1] or ln.segments[-1][-1] is None:
            continue
        used_lines += 1
        last_w = ln.segments[-1][-1]
        e = groups["E"][(ln.sheet, ln.folio, "")]
        j_e = 0 if role == "wrap" else 2
        e[j_e] += 1
        e[j_e + 1] += int(last_w.endswith(("m", "g")))

        # For Contrast I: strictly non-bridged pairs, excluding the line-final word as right element (matching `zip(w, w[1:-1])`)
        if not ln.has_gap:
            w_seq = ln.segments[0]
            pair_iter = list(zip(w_seq, w_seq[1:-1]))
        else:
            # Exclude final token of the line when forming internal non-bridged pairs
            pair_iter = []
            for s_idx, seg in enumerate(ln.segments):
                limit = len(seg) - 1 if s_idx == len(ln.segments) - 1 else len(seg)
                for k in range(max(0, limit - 1)):
                    a, b = seg[k], seg[k + 1]
                    if a is not None and b is not None:
                        pair_iter.append((a, b))
        for l_w, r_w in pair_iter:
            if l_w[-1] not in "nl":
                continue
            m = PRE_CONTRAST_I.fullmatch(r_w)
            if not m:
                continue
            v = groups["I"][(ln.sheet, ln.folio, m.group(2))]
            j_i = 0 if l_w[-1] == "n" else 2
            v[j_i] += 1
            v[j_i + 1] += int(m.group(1) is not None)

    def summarize_g(g: Dict[Tuple[str, str, str], List[int]]) -> Dict[str, object]:
        tot = [sum(v[i] for v in g.values()) for i in range(4)]
        matched = [(k, v) for k, v in g.items() if v[0] > 0 and v[2] > 0]
        used = [sum(v[i] for _, v in matched) for i in range(4)]
        wt = math.fsum(a * b / (a + b) for _, (a, _u, b, _v) in matched)
        num = math.fsum((u * b - v * a) / (a + b) for _, (a, u, b, v) in matched)
        sheets = sorted({k[0] for k, _ in matched})
        raw = (tot[1] / tot[0] - tot[3] / tot[2]) if tot[0] and tot[2] else None
        adj1 = math.fsum((u * b) / (a + b) for _, (a, u, b, _v) in matched) / wt if wt > 0 else None
        adj2 = math.fsum((v * a) / (a + b) for _, (a, _u, b, v) in matched) / wt if wt > 0 else None
        gap = (num / wt) if wt > 0 else None
        return {
            "n_lines_scored": used_lines,
            "a_all": tot[0],
            "u_all": tot[1],
            "b_all": tot[2],
            "v_all": tot[3],
            "raw": round(raw, 6) if raw is not None else None,
            "a_matched": used[0],
            "u_matched": used[1],
            "b_matched": used[2],
            "v_matched": used[3],
            "strata": len(matched),
            "sheets": len(sheets),
            "panels": len({k[1] for k, _ in matched}),
            "adj1": round(adj1, 6) if adj1 is not None else None,
            "adj2": round(adj2, 6) if adj2 is not None else None,
            "gap": round(gap, 6) if gap is not None else None,
            "adequate_r7_rule": bool(used[0] >= 100 and used[2] >= 100 and len(sheets) >= 5),
        }

    return {"E": summarize_g(groups["E"]), "I": summarize_g(groups["I"])}


def run_bias4_f115r_bridging_h2(
    zl_clean: Sequence[vio.FolioPage],
    it_clean: Sequence[vio.FolioPage],
    zl_legacy_h: Sequence[vio.FolioPage],
    it_legacy_h: Sequence[vio.FolioPage],
) -> Dict[str, object]:
    t0 = time.time()

    # 1. Exact f115r inventory on ZL and IT
    f115_inv = {}
    for ed_name, pages in (("ZL", zl_clean), ("IT", it_clean)):
        p115 = next(p for p in pages if p.folio == "f115r")
        h2_lns = [ln for ln in p115.lines if ln.hand == "2"]
        h3_lns = [ln for ln in p115.lines if ln.hand == "3"]
        other_at = [
            (p.folio, ln.locus_id, ln.inline_tags)
            for p in pages
            for ln in p.lines
            if ln.inline_tags and p.folio != "f115r"
        ]
        f115_inv[ed_name] = {
            "header_line_no": p115.header_line_no,
            "header_meta": p115.meta,
            "at_H2_line_no": h2_lns[0].file_line_no,
            "at_H2_locus": h2_lns[0].locus_id,
            "at_H3_line_no": h3_lns[0].file_line_no,
            "at_H3_locus": h3_lns[0].locus_id,
            "total_lines": len(p115.lines),
            "h2_lines": len(h2_lns),
            "h2_clean_tokens": sum(ln.n_clean for ln in h2_lns),
            "h2_unreadable_tokens": sum(ln.n_unreadable for ln in h2_lns),
            "h3_lines": len(h3_lns),
            "h3_clean_tokens": sum(ln.n_clean for ln in h3_lns),
            "h3_unreadable_tokens": sum(ln.n_unreadable for ln in h3_lns),
            "lines_with_unreadable_or_gap": [ln.locus_id for ln in p115.lines if ln.has_gap],
            "other_folios_with_inline_tags": other_at,
        }

    # 2. Hand 2 / Hand 3 / Hand @/? counts before vs after across full ZL & IT
    hand_counts = {}
    for ed_name, leg_p, cln_p in (("ZL", zl_legacy_h, zl_clean), ("IT", it_legacy_h, it_clean)):
        def tally_hands(pages):
            out = {}
            for h_key in ("1", "2", "3", "4", "5", "@", "?"):
                all_lns = [ln for p in pages for ln in p.lines if ln.hand == h_key]
                prose_lns = [ln for ln in all_lns if ln.is_prose]
                p0_lns = [ln for ln in all_lns if ln.is_p0]
                out[f"H{h_key}"] = {
                    "all_loci": len(all_lns),
                    "all_clean_tokens": sum(ln.n_clean for ln in all_lns),
                    "prose_loci": len(prose_lns),
                    "prose_clean_tokens": sum(ln.n_clean for ln in prose_lns),
                    "p0_loci": len(p0_lns),
                    "p0_clean_tokens": sum(ln.n_clean for ln in p0_lns),
                }
            return out

        hand_counts[ed_name] = {
            "before_header_only": tally_hands(leg_p),
            "after_inline_hand": tally_hands(cln_p),
        }

    # 3. Round 7 Contraste E & Contraste I: exact reproduction + stratified H2/H3/H? before vs after
    r7_loci_csv = list(
        csv.DictReader((REPO_ROOT / "research/2026-12-20-round-7/data/common-loci.csv").open())
    )
    r7_used_ids = {r["id"] for r in r7_loci_csv if r["used"] == "1"}
    assert len(r7_used_ids) == 1837
    r7_dec = json.loads((REPO_ROOT / "research/2026-12-20-round-7/results/B/decisions.json").read_text())

    contrasts_audit = {}
    for ed_name, leg_p, cln_p in (("ZL", zl_legacy_h, zl_clean), ("IT", it_legacy_h, it_clean)):
        # Build P0 index matching two_constraints.py:79-86 (loc_prefix in '+@*', integer locus num)
        def p0_index(pages):
            idx = {}
            ord_i = 0
            for p in pages:
                for ln in p.lines:
                    if not ln.is_p0 or ln.loc_prefix not in "+@*" or ln.locus_extra:
                        continue
                    ord_i += 1
                    idx[ln.locus_id] = ln
            return idx

        # Note: order in LocusLine was assigned across ALL loci; build a P0-only parse so `order` matches two_constraints.py
        fn = "ZL3b-n.txt" if ed_name == "ZL" else "IT2a-n.txt"
        fp = REPO_ROOT / "voynich_20261028/data" / fn
        # In two_constraints.py, order increments on EVERY ITEM locus (not just P0), identical to parse_ivtff(prose_only=False)!
        # Let's verify exact reproduction on the 1837 Round 7 used IDs!
        cln_p0_map = {
            ln.locus_id: ln
            for p in cln_p
            for ln in p.lines
            if ln.is_p0 and ln.loc_prefix in "+@*" and not ln.locus_extra
        }
        leg_p0_map = {
            ln.locus_id: ln
            for p in leg_p
            for ln in p.lines
            if ln.is_p0 and ln.loc_prefix in "+@*" and not ln.locus_extra
        }

        r7_lines_cln = [cln_p0_map[lid] for lid in sorted(r7_used_ids)]
        r7_lines_leg = [leg_p0_map[lid] for lid in sorted(r7_used_ids)]
        r7_pooled = compute_contrasts_EI(r7_lines_cln, cln_p0_map, require_no_gap=True)
        assert abs(r7_pooled["E"]["gap"] - r7_dec["E"][ed_name]) < 1e-5, (r7_pooled["E"]["gap"], r7_dec["E"][ed_name])
        assert abs(r7_pooled["I"]["gap"] - r7_dec["I"][ed_name]) < 1e-5, (r7_pooled["I"]["gap"], r7_dec["I"][ed_name])

        # All B P0 lines (not restricted to common-loci 1837, non-bridged)
        all_b_p0_cln = [ln for ln in cln_p0_map.values() if ln.language == "B"]
        all_b_p0_leg = [ln for ln in leg_p0_map.values() if ln.language == "B"]

        def by_hand(line_list, p0_map, req_no_gap):
            out = {}
            for h_lbl, h_pred in (
                ("B_all", lambda ln: True),
                ("H2", lambda ln: ln.hand == "2"),
                ("H3", lambda ln: ln.hand == "3"),
                ("H_unknown_or_at", lambda ln: ln.hand not in ("1", "2", "3", "4", "5")),
            ):
                sub = [ln for ln in line_list if h_pred(ln)]
                out[h_lbl] = compute_contrasts_EI(sub, p0_map, require_no_gap=req_no_gap)
            return out

        # Also odd/even bifolio split on B_all (r7_1837 vs all_B_P0)
        r7_odd = compute_contrasts_EI([ln for ln in r7_lines_cln if int(ln.bifolio) % 2 == 1], cln_p0_map, require_no_gap=True)
        r7_even = compute_contrasts_EI([ln for ln in r7_lines_cln if int(ln.bifolio) % 2 == 0], cln_p0_map, require_no_gap=True)
        all_odd = compute_contrasts_EI([ln for ln in all_b_p0_cln if ln.bifolio.isdigit() and int(ln.bifolio) % 2 == 1], cln_p0_map, require_no_gap=False)
        all_even = compute_contrasts_EI([ln for ln in all_b_p0_cln if ln.bifolio.isdigit() and int(ln.bifolio) % 2 == 0], cln_p0_map, require_no_gap=False)

        contrasts_audit[ed_name] = {
            "r7_1837_before_header_only": by_hand(r7_lines_leg, leg_p0_map, True),
            "r7_1837_after_inline_hand": by_hand(r7_lines_cln, cln_p0_map, True),
            "r7_1837_odd_even_bifolios": {"odd": r7_odd, "even": r7_even},
            "all_B_P0_before_header_only": by_hand(all_b_p0_leg, leg_p0_map, False),
            "all_B_P0_after_inline_hand": by_hand(all_b_p0_cln, cln_p0_map, False),
            "all_B_P0_odd_even_bifolios": {"odd": all_odd, "even": all_even},
        }

    # 4. Bridging across <-> / <~> / None (`commun.py:47, 54-59`, `batterie.py:71`, `inventory.py:45`)
    bridging_audit = {}
    for ed_name, pages in (("ZL", zl_clean), ("IT", it_clean)):
        for subset_name, pred in (
            ("A", lambda p, ln: p.language == "A" and ln.is_prose),
            ("B", lambda p, ln: p.language == "B" and ln.is_prose),
            ("H2_B", lambda p, ln: p.language == "B" and ln.is_prose and ln.hand == "2"),
            ("H3_B", lambda p, ln: p.language == "B" and ln.is_prose and ln.hand == "3"),
        ):
            # Filter pages containing matching lines
            sub_pages = []
            for p in pages:
                lns = [ln for ln in p.lines if pred(p, ln) and ln.n_clean > 0]
                if lns:
                    sub_pages.append(
                        vio.FolioPage(
                            p.folio, p.header_line_no, p.meta, p.quire, p.bifolio,
                            p.sheet, p.leaf, p.page_in_quire, p.language, p.header_hand,
                            p.illustration, lns,
                        )
                    )
            counts = vio.count_bridging_artifacts(sub_pages, prose_only=False)
            pairs_clean = [pair for p in sub_pages for ln in p.lines for pair in vio.line_word_pairs(ln, bridge_gaps=False)]
            pairs_bridged = [pair for p in sub_pages for ln in p.lines for pair in vio.line_word_pairs(ln, bridge_gaps=True)]

            # sens_ordre (seed 1 + average over 10 fixed seeds 1..10)
            sens_c_1 = sens_ordre_from_pairs(pairs_clean, random.Random(1), n_draws=300)
            sens_b_1 = sens_ordre_from_pairs(pairs_bridged, random.Random(1), n_draws=300)
            sens_c_10 = sum(sens_ordre_from_pairs(pairs_clean, random.Random(s), n_draws=300) for s in range(1, 11)) / 10.0
            sens_b_10 = sum(sens_ordre_from_pairs(pairs_bridged, random.Random(s), n_draws=300) for s in range(1, 11)) / 10.0

            # Immediate repetition rate & neighbor Levenshtein similarity (raw pairs)
            rep_c = sum(a == b for a, b in pairs_clean) / len(pairs_clean)
            rep_b = sum(a == b for a, b in pairs_bridged) / len(pairs_bridged)
            sim_c = sum(1.0 - lev(a, b) / max(len(a), len(b)) for a, b in pairs_clean) / len(pairs_clean)
            sim_b = sum(1.0 - lev(a, b) / max(len(a), len(b)) for a, b in pairs_bridged) / len(pairs_bridged)

            # Dirichlet OOS bigram gain (page split) bridged vs clean
            segs_c = pages_to_segments(sub_pages, prose_only=False, bridge_gaps=False)
            segs_b = pages_to_segments(sub_pages, prose_only=False, bridge_gaps=True)
            dir_c = eval_split_estimators(segs_c[0::2], segs_c[1::2], compute_null_for_cal=False)["dirichlet_wb1"]["obs"]
            dir_b = eval_split_estimators(segs_b[0::2], segs_b[1::2], compute_null_for_cal=False)["dirichlet_wb1"]["obs"]

            bridging_audit[f"{ed_name}_{subset_name}"] = {
                "pair_counts": counts,
                "sens_ordre_seed1_bridged": round(sens_b_1, 5),
                "sens_ordre_seed1_clean": round(sens_c_1, 5),
                "sens_ordre_10seed_bridged": round(sens_b_10, 5),
                "sens_ordre_10seed_clean": round(sens_c_10, 5),
                "sens_ordre_delta_bridged_minus_clean": round(sens_b_10 - sens_c_10, 5),
                "sens_ordre_pct_inflation": round(100.0 * (sens_b_10 - sens_c_10) / sens_c_10, 2) if abs(sens_c_10) > 1e-6 else None,
                "rep_rate_bridged": round(rep_b, 5),
                "rep_rate_clean": round(rep_c, 5),
                "sim_neighbors_bridged": round(sim_b, 5),
                "sim_neighbors_clean": round(sim_c, 5),
                "dirichlet_wb1_bridged": dir_b,
                "dirichlet_wb1_clean": dir_c,
            }

    # 5. Missing '$' in `h2` (`batterie.py:79`) + Hand 2 / Hand 3 `h2` and `sens_ordre` before/after f115r
    h2_audit = {}
    h2_targets: List[Tuple[str, List[str]]] = [
        ("ZL_A_prose", [w for p in zl_clean if p.language == "A" for ln in p.prose_lines for w in ln.clean_tokens]),
        ("ZL_B_prose", [w for p in zl_clean if p.language == "B" for ln in p.prose_lines for w in ln.clean_tokens]),
        ("IT_A_prose", [w for p in it_clean if p.language == "A" for ln in p.prose_lines for w in ln.clean_tokens]),
        ("IT_B_prose", [w for p in it_clean if p.language == "B" for ln in p.prose_lines for w in ln.clean_tokens]),
        ("ZL_H2_prose_before_f115r", [w for p in zl_legacy_h for ln in p.prose_lines if ln.hand == "2" for w in ln.clean_tokens]),
        ("ZL_H2_prose_after_f115r", [w for p in zl_clean for ln in p.prose_lines if ln.hand == "2" for w in ln.clean_tokens]),
        ("ZL_H3_prose_before_f115r", [w for p in zl_legacy_h for ln in p.prose_lines if ln.hand == "3" for w in ln.clean_tokens]),
        ("ZL_H3_prose_after_f115r", [w for p in zl_clean for ln in p.prose_lines if ln.hand == "3" for w in ln.clean_tokens]),
        ("IT_H2_prose_before_f115r", [w for p in it_legacy_h for ln in p.prose_lines if ln.hand == "2" for w in ln.clean_tokens]),
        ("IT_H2_prose_after_f115r", [w for p in it_clean for ln in p.prose_lines if ln.hand == "2" for w in ln.clean_tokens]),
        ("IT_H3_prose_before_f115r", [w for p in it_legacy_h for ln in p.prose_lines if ln.hand == "3" for w in ln.clean_tokens]),
        ("IT_H3_prose_after_f115r", [w for p in it_clean for ln in p.prose_lines if ln.hand == "3" for w in ln.clean_tokens]),
        ("Timm_raw", [w for l in vio.load_timm(strip_comments=False) for w in l]),
        ("Timm_clean", [w for l in vio.load_timm(strip_comments=True) for w in l]),
        ("latin_pline16", [w for p in vio.load_control_corpus("latin_pline16") for l in p for w in l]),
        ("latin_apuleius_23k", [w for p in vio.load_control_corpus("latin_apuleius", max_words=23000) for l in p for w in l]),
        ("italian_manzoni_23k", [w for p in vio.load_control_corpus("italian_manzoni", max_words=23000) for l in p for w in l]),
    ]
    for label, wlist in h2_targets:
        h_no = compute_h2(wlist, include_end=False)
        h_yes = compute_h2(wlist, include_end=True)
        h2_audit[label] = {
            "n_tokens": len(wlist),
            "h2_legacy_no_dollar": round(h_no, 5),
            "h2_clean_with_dollar": round(h_yes, 5),
            "inflation_bits": round(h_no - h_yes, 5),
        }

    # Also exact H2/H3 sens_ordre before vs after f115r (clean non-bridged pairs)
    h23_sens_f115r = {}
    for ed_name, leg_p, cln_p in (("ZL", zl_legacy_h, zl_clean), ("IT", it_legacy_h, it_clean)):
        for h_val in ("2", "3"):
            p_bef = [pair for p in leg_p for ln in p.prose_lines if ln.hand == h_val for pair in vio.line_word_pairs(ln, bridge_gaps=False)]
            p_aft = [pair for p in cln_p for ln in p.prose_lines if ln.hand == h_val for pair in vio.line_word_pairs(ln, bridge_gaps=False)]
            s_bef = sum(sens_ordre_from_pairs(p_bef, random.Random(s), 300) for s in range(1, 11)) / 10.0
            s_aft = sum(sens_ordre_from_pairs(p_aft, random.Random(s), 300) for s in range(1, 11)) / 10.0
            h23_sens_f115r[f"{ed_name}_H{h_val}"] = {
                "pairs_before_f115r": len(p_bef),
                "pairs_after_f115r": len(p_aft),
                "sens_ordre_10seed_before": round(s_bef, 5),
                "sens_ordre_10seed_after": round(s_aft, 5),
                "delta_after_minus_before": round(s_aft - s_bef, 5),
            }

    return {
        "source_lines": {
            "two_constraints_py": "research/2026-12-20-round-7/two_constraints.py:56-57, 81, 93-94, 104, 241, 341",
            "commun_py": "research/2026-12-08-message-ou-generateur/commun.py:47, 54-59",
            "batterie_py": "research/2026-12-19-fabrication/batterie.py:71, 79-81",
            "inventory_py": "research/2026-12-20-round-8/inventory.py:45",
        },
        "f115r_inventory": f115_inv,
        "repo_wide_hand_parser_scope": audit_repo_hand_parsers(),
        "hand_counts_before_after": hand_counts,
        "contrasts_E_and_I": contrasts_audit,
        "bridging_gaps_audit": bridging_audit,
        "h2_missing_dollar_audit": h2_audit,
        "h2_h3_sens_ordre_f115r_impact": h23_sens_f115r,
        "elapsed_sec": round(time.time() - t0, 2),
    }


# =============================================================================
# BIAS 5: Absence of `fRos` and `f116v` in `IT2a-n.txt` (3-series comparison)
# =============================================================================

def cosine_sparse(v1: Dict[str, float], v2: Dict[str, float]) -> float:
    if not v1 or not v2:
        return 0.0
    if len(v1) > len(v2):
        v1, v2 = v2, v1
    dot = sum(val * v2[k] for k, val in v1.items() if k in v2)
    if dot == 0.0:
        return 0.0
    n1 = math.sqrt(sum(val * val for val in v1.values()))
    n2 = math.sqrt(sum(val * val for val in v2.values()))
    return dot / (n1 * n2) if n1 and n2 else 0.0


def morph_vector(words: Sequence[str]) -> Tuple[float, ...]:
    n = len(words)
    if n == 0:
        return (0.0,) * 8
    return (
        sum(w.startswith("qo") for w in words) / n,
        sum(w.endswith("edy") for w in words) / n,
        sum(w.endswith("dy") for w in words) / n,
        sum(w.endswith(("aiin", "iin", "in")) for w in words) / n,
        sum(w.endswith(("ol", "al")) for w in words) / n,
        sum(w.endswith(("or", "ar")) for w in words) / n,
        sum("ch" in w for w in words) / n,
        sum("sh" in w for w in words) / n,
    )


def compute_bifolio_locality(
    pages: Sequence[vio.FolioPage],
    *,
    n_perm: int = 5000,
    seed: int = 20261225,
) -> Dict[str, object]:
    """Fused-leaf (`fXr+fXv`) stratum-centered `(Q, H, L, I)` across-the-fold (`d >= 2`) locality."""
    # Group pages into physical leaves; resolve effective leaf hand by majority line hand
    leaf_pages: Dict[Tuple[str, str], List[vio.FolioPage]] = collections.defaultdict(list)
    for p in pages:
        if not p.bifolio.isdigit() or not p.leaf.startswith("f") or p.leaf == "fRos":
            continue
        leaf_pages[(p.quire, p.leaf)].append(p)

    leaves = []
    for (q, lf), plist in sorted(leaf_pages.items(), key=lambda kv: (kv[0][0], int(kv[0][1][1:]))):
        toks = [w for p in plist for ln in p.lines for w in ln.clean_tokens]
        if len(toks) < 20:
            continue
        hand_c = collections.Counter(ln.hand for p in plist for ln in p.lines if ln.n_clean > 0)
        dom_hand = hand_c.most_common(1)[0][0] if hand_c else "?"
        lang = plist[0].language
        ill = plist[0].illustration
        bnum = int(plist[0].bifolio)
        lnum = int(lf[1:])
        leaves.append(
            {
                "quire": q,
                "leaf": lf,
                "leaf_num": lnum,
                "bifolio": bnum,
                "sheet": f"{q}{bnum}",
                "hand": dom_hand,
                "lang": lang,
                "ill": ill,
                "stratum": (q, dom_hand, lang, ill),
                "tokens": toks,
                "tf": collections.Counter(toks),
                "morph": morph_vector(toks),
            }
        )

    # Corpus-wide leaf DF for TF-IDF & rare TF-IDF (2 <= df <= 4 leaves)
    n_leaves = len(leaves)
    df: collections.Counter = collections.Counter()
    for lf in leaves:
        for w in lf["tf"]:
            df[w] += 1
    idf = {w: math.log((1 + n_leaves) / (1 + c)) + 1.0 for w, c in df.items()}
    for lf in leaves:
        tot = sum(lf["tf"].values())
        lf["tfidf"] = {w: (c / tot) * idf[w] for w, c in lf["tf"].items()}
        lf["rare_tfidf"] = {w: (c / tot) * idf[w] for w, c in lf["tf"].items() if 2 <= df[w] <= 4}

    # Build strata with at least 1 non-adjacent conjugate pair (d >= 2) AND >= 1 non-conjugate pair (d >= 2)
    by_stratum: Dict[Tuple[str, str, str, str], List[dict]] = collections.defaultdict(list)
    for lf in leaves:
        by_stratum[lf["stratum"]].append(lf)

    eligible_strata = {}
    for st, sl in sorted(by_stratum.items()):
        if len(sl) < 4:
            continue
        # Order leaves within stratum by leaf_num (physical binding order)
        sl.sort(key=lambda x: x["leaf_num"])
        n_conj_d2 = 0
        n_nonconj_d2 = 0
        for i in range(len(sl)):
            for j in range(i + 1, len(sl)):
                dist = abs(i - j)
                if dist < 2:
                    continue
                if sl[i]["bifolio"] == sl[j]["bifolio"]:
                    n_conj_d2 += 1
                else:
                    n_nonconj_d2 += 1
        if n_conj_d2 >= 1 and n_nonconj_d2 >= 1:
            eligible_strata[st] = sl

    def eval_panel(strata_subset: Dict[Tuple[str, str, str, str], List[dict]], rng_p: random.Random) -> Dict[str, object]:
        # Precompute pairwise similarities per stratum for speed
        stratum_mats = []
        total_conj = 0
        for st, sl in sorted(strata_subset.items()):
            m = len(sl)
            bifs = [x["bifolio"] for x in sl]
            mat_tfidf = [[0.0] * m for _ in range(m)]
            mat_rare = [[0.0] * m for _ in range(m)]
            mat_morph = [[0.0] * m for _ in range(m)]
            for i in range(m):
                for j in range(i + 1, m):
                    c_tf = cosine_sparse(sl[i]["tfidf"], sl[j]["tfidf"])
                    c_ra = cosine_sparse(sl[i]["rare_tfidf"], sl[j]["rare_tfidf"])
                    # Negative L1 distance (higher = more similar)
                    c_mo = -sum(abs(a - b) for a, b in zip(sl[i]["morph"], sl[j]["morph"])) / 8.0
                    mat_tfidf[i][j] = mat_tfidf[j][i] = c_tf
                    mat_rare[i][j] = mat_rare[j][i] = c_ra
                    mat_morph[i][j] = mat_morph[j][i] = c_mo
                    if abs(i - j) >= 2 and bifs[i] == bifs[j]:
                        total_conj += 1
            stratum_mats.append((st, m, bifs, mat_tfidf, mat_rare, mat_morph))

        def stat_for_bifs(bifs_list):
            # Stratum-centered mean difference (weighted by n_conj per stratum, d >= 2)
            sums = [0.0, 0.0, 0.0]
            w_tot = 0
            for (_st, m, _orig_b, m_tf, m_ra, m_mo), cur_b in zip(stratum_mats, bifs_list):
                c_vals = ([], [], [])
                nc_vals = ([], [], [])
                for i in range(m):
                    for j in range(i + 2, m):
                        if cur_b[i] == cur_b[j]:
                            c_vals[0].append(m_tf[i][j])
                            c_vals[1].append(m_ra[i][j])
                            c_vals[2].append(m_mo[i][j])
                        else:
                            nc_vals[0].append(m_tf[i][j])
                            nc_vals[1].append(m_ra[i][j])
                            nc_vals[2].append(m_mo[i][j])
                if c_vals[0] and nc_vals[0]:
                    w = len(c_vals[0])
                    w_tot += w
                    for k in range(3):
                        sums[k] += w * (sum(c_vals[k]) / len(c_vals[k]) - sum(nc_vals[k]) / len(nc_vals[k]))
            if w_tot == 0:
                return (0.0, 0.0, 0.0)
            return (sums[0] / w_tot, sums[1] / w_tot, sums[2] / w_tot)

        orig_bifs = [x[2] for x in stratum_mats]
        obs = stat_for_bifs(orig_bifs)
        ge = [0, 0, 0]
        for _ in range(n_perm):
            perm_b = []
            for b in orig_bifs:
                bc = list(b)
                rng_p.shuffle(bc)
                perm_b.append(bc)
            val = stat_for_bifs(perm_b)
            for k in range(3):
                if val[k] >= obs[k] - 1e-12:
                    ge[k] += 1
        return {
            "n_strata": len(strata_subset),
            "n_conj_pairs_d_ge_2": total_conj,
            "tfidf_delta": round(obs[0], 5),
            "tfidf_perm_p": round((1 + ge[0]) / (n_perm + 1), 5),
            "rare_tfidf_delta": round(obs[1], 5),
            "rare_tfidf_perm_p": round((1 + ge[1]) / (n_perm + 1), 5),
            "morph_L1_delta": round(obs[2], 5),
            "morph_L1_perm_p": round((1 + ge[2]) / (n_perm + 1), 5),
        }

    rng = random.Random(seed)
    all_res = eval_panel(eligible_strata, rng)
    herb_a = {st: sl for st, sl in eligible_strata.items() if st[1] == "1" and st[2] == "A" and st[3] == "H"}
    quire_m = {st: sl for st, sl in eligible_strata.items() if st[0] == "M"}
    quire_t = {st: sl for st, sl in eligible_strata.items() if st[0] == "T"}
    return {
        "n_leaves_total": n_leaves,
        "eligible_strata_keys": [list(k) for k in sorted(eligible_strata)],
        "all_strata": all_res,
        "herbal_A_H1": eval_panel(herb_a, rng) if herb_a else None,
        "quire_M_H2": eval_panel(quire_m, rng) if quire_m else None,
        "quire_T_H3": eval_panel(quire_t, rng) if quire_t else None,
    }


def compute_corpus_profile(pages: Sequence[vio.FolioPage], *, prose_only: bool) -> Dict[str, object]:
    lns = [ln for p in pages for ln in p.lines if (not prose_only or ln.is_prose)]
    toks = [w for ln in lns for w in ln.clean_tokens]
    n = len(toks)
    if n == 0:
        return {"n_folios": len(pages), "n_loci": len(lns), "n_tokens": 0}
    c = collections.Counter(toks)
    ls = length_stats(toks)
    n_ed = sum(w.count("ed") for w in toks)
    n_d = sum(w.count("d") for w in toks)
    n_edy = sum(w.endswith("edy") for w in toks)
    n_dy = sum(w.endswith("dy") for w in toks)
    n_ch = sum(w.count("ch") for w in toks)
    n_sh = sum(w.count("sh") for w in toks)
    return {
        "n_folios": len([p for p in pages if any((not prose_only or ln.is_prose) and ln.n_clean > 0 for ln in p.lines)]),
        "n_loci": len(lns),
        "n_tokens": n,
        "n_types": len(c),
        "ttr": round(len(c) / n, 5),
        "hapax_rate": round(sum(1 for v in c.values() if v == 1) / len(c), 5),
        "mean_len": ls["mean"],
        "fano_len": ls["fano"],
        "h2_legacy_no_dollar": round(compute_h2(toks, include_end=False), 5),
        "h2_clean_with_dollar": round(compute_h2(toks, include_end=True), 5),
        "ed_over_d_ratio": round(n_ed / n_d, 5) if n_d else None,
        "edy_over_dy_ratio": round(n_edy / n_dy, 5) if n_dy else None,
        "qo_rate": round(sum(w.startswith("qo") for w in toks) / n, 5),
        "edy_rate": round(n_edy / n, 5),
        "ch_over_ch_plus_sh": round(n_ch / (n_ch + n_sh), 5) if (n_ch + n_sh) else None,
    }


def run_bias5_fros_f116v(
    zl_clean: Sequence[vio.FolioPage],
    it_clean: Sequence[vio.FolioPage],
) -> Dict[str, object]:
    t0 = time.time()
    al = vio.align_editions(zl_clean, it_clean)

    series_map = {
        "ZL_full": al["zl_full_pages"],
        "ZL_aligned_IT": al["zl_aligned_pages"],
        "IT_full": al["it_full_pages"],
    }

    three_series: Dict[str, object] = {}
    for sname, pages in series_map.items():
        b_pages = [p for p in pages if p.language == "B"]
        h4_pages = [p for p in pages if any(ln.hand == "4" for ln in p.lines)]
        b_prose_pages = [p for p in b_pages if p.prose_lines]

        # Dirichlet OOS bigram gain (page split & bifolio split) on B prose, B all, H4 all
        b_prose_segs = pages_to_segments(b_prose_pages, prose_only=True, bridge_gaps=False)
        b_p_odd, b_p_even = vio.split_by_bifolio_parity(b_prose_pages)
        b_bo_segs = pages_to_segments(b_p_odd, prose_only=True, bridge_gaps=False)
        b_be_segs = pages_to_segments(b_p_even, prose_only=True, bridge_gaps=False)

        b_all_segs = pages_to_segments(b_pages, prose_only=False, bridge_gaps=False)
        ba_odd, ba_even = vio.split_by_bifolio_parity(b_pages)
        ba_bo_segs = pages_to_segments(ba_odd, prose_only=False, bridge_gaps=False)
        ba_be_segs = pages_to_segments(ba_even, prose_only=False, bridge_gaps=False)

        h4_all_segs = pages_to_segments(h4_pages, prose_only=False, bridge_gaps=False)

        dir_b_prose_page = eval_split_estimators(b_prose_segs[0::2], b_prose_segs[1::2], compute_null_for_cal=False)
        dir_b_prose_bif = eval_split_estimators(b_bo_segs, b_be_segs, compute_null_for_cal=False)
        dir_b_all_page = eval_split_estimators(b_all_segs[0::2], b_all_segs[1::2], compute_null_for_cal=False)
        dir_b_all_bif = eval_split_estimators(ba_bo_segs, ba_be_segs, compute_null_for_cal=False)
        dir_h4_all_page = eval_split_estimators(h4_all_segs[0::2], h4_all_segs[1::2], compute_null_for_cal=False)

        # Contraste I and Contraste E: (a) Round 7 P0 lines, (b) all B prose P lines (includes fRos Pb!)
        p0_map = {
            ln.locus_id: ln
            for p in pages
            for ln in p.lines
            if ln.is_p0 and ln.loc_prefix in "+@*" and not ln.locus_extra
        }
        p_all_map = {
            ln.locus_id: ln
            for p in pages
            for ln in p.lines
            if ln.is_prose and ln.loc_prefix in "+@*" and not ln.locus_extra
        }
        b_p0_lns = [ln for ln in p0_map.values() if ln.language == "B"]
        b_p_all_lns = [ln for ln in p_all_map.values() if ln.language == "B"]
        h4_p_all_lns = [ln for ln in p_all_map.values() if ln.hand == "4"]

        ei_b_p0 = compute_contrasts_EI(b_p0_lns, p0_map, require_no_gap=False)
        ei_b_all_prose = compute_contrasts_EI(b_p_all_lns, p_all_map, require_no_gap=False)
        ei_h4_all_prose = compute_contrasts_EI(h4_p_all_lns, p_all_map, require_no_gap=False)

        # Bifolio locality (fused leaves, d >= 2, 5000 permutations)
        bif_loc = compute_bifolio_locality(pages, n_perm=5000, seed=20261225)

        three_series[sname] = {
            "profiles": {
                "lang_B_prose": compute_corpus_profile(b_pages, prose_only=True),
                "lang_B_all_loci": compute_corpus_profile(b_pages, prose_only=False),
                "hand_4_prose": compute_corpus_profile(h4_pages, prose_only=True),
                "hand_4_all_loci": compute_corpus_profile(h4_pages, prose_only=False),
            },
            "dirichlet_bigram_gain": {
                "lang_B_prose_page_split": {
                    "dirichlet_wb1": dir_b_prose_page["dirichlet_wb1"],
                    "dirichlet_lap1": dir_b_prose_page["dirichlet_lap1"],
                    "wb_calibrated": dir_b_prose_page["wb_calibrated"],
                },
                "lang_B_prose_bifolio_split": {
                    "dirichlet_wb1": dir_b_prose_bif["dirichlet_wb1"],
                    "dirichlet_lap1": dir_b_prose_bif["dirichlet_lap1"],
                    "wb_calibrated": dir_b_prose_bif["wb_calibrated"],
                },
                "lang_B_all_loci_page_split": {
                    "dirichlet_wb1": dir_b_all_page["dirichlet_wb1"],
                    "dirichlet_lap1": dir_b_all_page["dirichlet_lap1"],
                },
                "lang_B_all_loci_bifolio_split": {
                    "dirichlet_wb1": dir_b_all_bif["dirichlet_wb1"],
                    "dirichlet_lap1": dir_b_all_bif["dirichlet_lap1"],
                },
                "hand_4_all_loci_page_split": {
                    "dirichlet_wb1": dir_h4_all_page["dirichlet_wb1"],
                    "dirichlet_lap1": dir_h4_all_page["dirichlet_lap1"],
                },
            },
            "contrasts_E_and_I": {
                "lang_B_P0": ei_b_p0,
                "lang_B_all_prose_P": ei_b_all_prose,
                "hand_4_all_prose_P": ei_h4_all_prose,
            },
            "bifolio_locality": bif_loc,
        }

    # Additional diagnostic on ZL_full: fRos profile & TF-IDF top-10 nearest folios across all 227 folios
    fros_page = next(p for p in zl_clean if p.folio == "fRos")
    fros_profile_all = compute_corpus_profile([fros_page], prose_only=False)
    fros_profile_prose = compute_corpus_profile([fros_page], prose_only=True)
    # Page-level TF-IDF across all 227 ZL folios
    page_tfs = {p.folio: collections.Counter(p.clean_tokens) for p in zl_clean if p.clean_tokens}
    n_pg = len(page_tfs)
    df_pg: collections.Counter = collections.Counter()
    for tf in page_tfs.values():
        for w in tf:
            df_pg[w] += 1
    idf_pg = {w: math.log((1 + n_pg) / (1 + c)) + 1.0 for w, c in df_pg.items()}
    page_tfidf = {
        f: {w: (c / sum(tf.values())) * idf_pg[w] for w, c in tf.items()}
        for f, tf in page_tfs.items()
    }
    fros_sims = sorted(
        ((cosine_sparse(page_tfidf["fRos"], vec), f) for f, vec in page_tfidf.items() if f != "fRos"),
        reverse=True,
    )
    zl_meta_map = {p.folio: p.meta for p in zl_clean}
    top10_fros = [
        {"rank": i + 1, "folio": f, "cosine_tfidf": round(sim, 5), "hand": zl_meta_map[f].get("H", "?"), "lang": zl_meta_map[f].get("L", "?"), "quire": zl_meta_map[f].get("Q", "?")}
        for i, (sim, f) in enumerate(fros_sims[:10])
    ]

    return {
        "edition_diff": {
            "zl_folios_count": al["zl_folios_count"],
            "it_folios_count": al["it_folios_count"],
            "shared_folios_count": al["shared_folios_count"],
            "zl_only_folios": al["zl_only_folios"],
            "it_only_folios": al["it_only_folios"],
            "missing_folio_details": al["missing_folio_details"],
            "shared_folio_meta_diffs": al["shared_folio_meta_diffs"],
            "shared_folios_zl_only_loci": al["shared_folios_zl_only_loci"],
            "shared_folios_it_only_loci": al["shared_folios_it_only_loci"],
            "shared_loci_count": al["shared_loci_count"],
            "shared_loci_with_token_diff": al["shared_loci_with_token_diff"],
        },
        "three_series_comparison": three_series,
        "fRos_spotlight_ZL_full": {
            "profile_all_loci": fros_profile_all,
            "profile_prose_Pb": fros_profile_prose,
            "top10_nearest_folios_tfidf": top10_fros,
            "f85_86_in_top10_count": sum(r["folio"].startswith(("f85", "f86")) for r in top10_fros),
        },
        "elapsed_sec": round(time.time() - t0, 2),
    }


# =============================================================================
# Main entry point
# =============================================================================

def main() -> None:
    t_all = time.time()
    # 0. Verify self-tests & repo git state (strict read-only)
    vio.run_self_tests(REPO_ROOT)
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    git_status = subprocess.check_output(["git", "status", "--short"], cwd=REPO_ROOT, text=True).strip()
    assert git_head == "718162ac949b85c81b750e18c725ccce730adf2b", f"Unexpected HEAD: {git_head}"
    assert git_status == "", f"Repository not clean: {git_status}"

    pins_verified = {rel: vio.verify_pin(rel, REPO_ROOT) for rel in vio.PINS}

    # Parse ZL and IT cleanly (with inline <@H=...>) and legacy (header-only hand)
    zl_clean = vio.parse_ivtff(REPO_ROOT / "voynich_20261028/data/ZL3b-n.txt", track_inline_hand=True)
    it_clean = vio.parse_ivtff(REPO_ROOT / "voynich_20261028/data/IT2a-n.txt", track_inline_hand=True)
    zl_legacy_h = vio.parse_ivtff(REPO_ROOT / "voynich_20261028/data/ZL3b-n.txt", track_inline_hand=False)
    it_legacy_h = vio.parse_ivtff(REPO_ROOT / "voynich_20261028/data/IT2a-n.txt", track_inline_hand=False)

    print("[1/5] Running Bias 1 (fabriquer4.py circular leakage, 50 seeds)...", flush=True)
    b1 = run_bias1_fabriquer4(zl_clean)
    print(f"      done in {b1['elapsed_sec']}s", flush=True)

    print("[2/5] Running Bias 2 (fusion.py S83 Witten-Bell + REGLAGES6_A on B)...", flush=True)
    b2 = run_bias2_s83(zl_clean, it_clean)
    print(f"      done in {b2['elapsed_sec']}s", flush=True)

    print("[3/5] Running Bias 3 (Timm #Properties across 7 scripts)...", flush=True)
    b3 = run_bias3_timm(zl_clean)
    print(f"      done in {b3['elapsed_sec']}s", flush=True)

    print("[4/5] Running Bias 4 (f115r <@H=2>/<@H=3>, bridging <->/None, h2 missing $)...", flush=True)
    b4 = run_bias4_f115r_bridging_h2(zl_clean, it_clean, zl_legacy_h, it_legacy_h)
    print(f"      done in {b4['elapsed_sec']}s", flush=True)

    print("[5/5] Running Bias 5 (fRos & f116v absence in IT2a-n, 3-series comparison)...", flush=True)
    b5 = run_bias5_fros_f116v(zl_clean, it_clean)
    print(f"      done in {b5['elapsed_sec']}s", flush=True)

    # Final git cleanliness check
    git_head_end = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    git_status_end = subprocess.check_output(["git", "status", "--short"], cwd=REPO_ROOT, text=True).strip()
    assert git_head_end == git_head and git_status_end == ""

    payload = {
        "metadata": {
            "repo_path": str(REPO_ROOT),
            "git_head": git_head,
            "git_status_clean": True,
            "pinned_inputs_sha256": pins_verified,
            "fixed_seeds": {
                "bias1_v4_seeds": "301..350 (50 seeds)",
                "bias2_s83_rng": 20270102,
                "bias2_v6_single_seed": 2001,
                "bias2_v6_multiseed": "2001..2010 (10 seeds)",
                "bias3_excess_i_seed": 20261225,
                "bias3_batterie_seed": 1,
                "bias3_mesures_seed": 7,
                "bias3_listes_seed": 20261218,
                "bias4_sens_ordre_seeds": "1..10",
                "bias5_bifolio_perm_seed": 20261225,
                "bias5_bifolio_n_perm": 5000,
            },
            "total_elapsed_sec": round(time.time() - t_all, 2),
        },
        "bias1_fabriquer4_leakage": b1,
        "bias2_s83_fusion": b2,
        "bias3_timm_properties": b3,
        "bias4_f115r_bridging_h2": b4,
        "bias5_fros_f116v_alignment": b5,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ALL 5 BIASES AUDITED SUCCESSFULLY -> {OUT_JSON} ({payload['metadata']['total_elapsed_sec']}s)")


if __name__ == "__main__":
    main()
