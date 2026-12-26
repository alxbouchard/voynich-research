#!/usr/bin/env python3
"""POST-SCORING EXPLORATORY FORENSICS (strictly separate from locked Phase B/C protocol).

Decomposes Voynich's modest M1 signal (`+0.00332` ZL, `+0.00266` IT, `+0.00123` strict_dot)
to identify its exact sources:
1. Per-stratum (L, H) and per-section (L, H, I) stratification (testing sub-section mixture).
2. Top 25 contributing bigrams (ZL_full vs ZL_strict_dot vs IT).
3. Sensitivity to short tokens (len <= 2: ol, ar, al, or, s, d, y), 2-char boundary sandhi
   (a[-2:] -> b[:2]), and single-bifolio influence (exact jackknife leave-one-out deltas).
4. Side-by-side comparison of the exact same decomposition on 5 simulated Class A Latin,
   5 Class A Italian, and 5 Class B books.
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

from generators import (
    fit_calibration_from_voynich,
    generate_class_a,
    generate_class_b,
    load_italian_corpus,
    load_latin_corpus,
)
from metrics import _dirichlet_bigram_fold, levenshtein_le2
from parser_clean import Book, load_voynich_views

OUT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")


def dirichlet_bigram_bnd2_fold(
    train_pairs: Sequence[Tuple[str, str]],
    test_pairs: Sequence[Tuple[str, str]],
    kappa: float = 1000.0,
    alpha_u: float = 0.5,
    beta_bnd: float = 5.0,
) -> Tuple[float, int]:
    """2-char boundary baseline: P_base(b|a) = P(b[:2] | a[-2:]) * P(b | b[:2])."""
    if not train_pairs or not test_pairs:
        return 0.0, 0
    c_bi: Dict[str, Counter] = defaultdict(Counter)
    c_a: Counter = Counter()
    c_b: Counter = Counter()
    c_cls: Counter = Counter()
    c_bnd: Dict[str, Counter] = defaultdict(Counter)
    c_tail: Counter = Counter()
    vocab_by_cls: Dict[str, set] = defaultdict(set)

    for a, b in train_pairs:
        c_bi[a][b] += 1; c_a[a] += 1; c_b[b] += 1
        t = a[-2:] if len(a) >= 2 else a
        cl = b[:2] if len(b) >= 2 else b
        c_cls[cl] += 1; c_bnd[t][cl] += 1; c_tail[t] += 1; vocab_by_cls[cl].add(b)

    n_tr = len(train_pairs)
    all_cl = set(c_cls.keys())
    p_cl_m = {cl: (cnt + 0.5) / (n_tr + 0.5 * (len(all_cl) + 1)) for cl, cnt in c_cls.items()}
    p_cl_u = 0.5 / (n_tr + 0.5 * (len(all_cl) + 1))
    denom_cl = {cl: c_cls[cl] + alpha_u * (len(vocab_by_cls[cl]) + 1) for cl in all_cl}

    tot_g = 0.0
    for a, b in test_pairs:
        na = c_a.get(a, 0)
        if na == 0:
            continue
        t = a[-2:] if len(a) >= 2 else a
        cl = b[:2] if len(b) >= 2 else b
        pm = p_cl_m.get(cl, p_cl_u)
        nt = c_tail.get(t, 0)
        p_cl_t = (c_bnd[t].get(cl, 0) + beta_bnd * pm) / (nt + beta_bnd) if nt > 0 else pm
        p_b_cl = (c_b.get(b, 0) + alpha_u) / denom_cl[cl] if cl in denom_cl else 1.0
        p_base = max(p_cl_t * p_b_cl, 1e-12)
        p_bi = (c_bi[a].get(b, 0) + kappa * p_base) / (na + kappa)
        tot_g += math.log2(p_bi / p_base)
    return tot_g, len(test_pairs)


def top_contributing_pairs(
    book: Book,
    kappa: float = 1000.0,
    top_n: int = 25,
) -> List[Dict[str, object]]:
    """Return top `top_n` (a, b) pairs driving positive out-of-sample M1 gain."""
    pairs_by_lh: Dict[Tuple[str, str], Dict[int, List[Tuple[str, str]]]] = defaultdict(lambda: {0: [], 1: []})
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        for a, b in loc.contiguous_pairs():
            if not levenshtein_le2(a, b):
                pairs_by_lh[(loc.lang, loc.hand)][loc.bifolio_split].append((a, b))

    pair_gain: Counter = Counter()
    pair_cnt: Counter = Counter()
    tot_n = 0

    for lh, d in sorted(pairs_by_lh.items()):
        p0, p1 = d[0], d[1]
        if len(p0) < 80 or len(p1) < 80:
            continue
        for tr, te in ((p0, p1), (p1, p0)):
            c_bi = defaultdict(Counter); c_a = Counter(); c_b = Counter()
            c_cls = Counter(); c_bnd = defaultdict(Counter); c_tail = Counter(); v_cls = defaultdict(set)
            for a, b in tr:
                c_bi[a][b] += 1; c_a[a] += 1; c_b[b] += 1
                t, cl = a[-1], b[0]
                c_cls[cl] += 1; c_bnd[t][cl] += 1; c_tail[t] += 1; v_cls[cl].add(b)
            n_tr = len(tr)
            p_m = {cl: (cnt + 0.5) / (n_tr + 0.5 * (len(c_cls) + 1)) for cl, cnt in c_cls.items()}
            p_u = 0.5 / (n_tr + 0.5 * (len(c_cls) + 1))
            d_cl = {cl: c_cls[cl] + 0.5 * (len(v_cls[cl]) + 1) for cl in c_cls}
            for a, b in te:
                tot_n += 1
                na = c_a.get(a, 0)
                if na == 0:
                    continue
                t, cl = a[-1], b[0]
                pm = p_m.get(cl, p_u); nt = c_tail.get(t, 0)
                p_cl_t = (c_bnd[t].get(cl, 0) + 5.0 * pm) / (nt + 5.0) if nt > 0 else pm
                p_b_cl = (c_b.get(b, 0) + 0.5) / d_cl[cl] if cl in d_cl else 1.0
                p_base = max(p_cl_t * p_b_cl, 1e-12)
                p_bi = (c_bi[a].get(b, 0) + kappa * p_base) / (na + kappa)
                g = math.log2(p_bi / p_base)
                pair_gain[(a, b)] += g
                pair_cnt[(a, b)] += 1

    out = []
    for (a, b), gtot in pair_gain.most_common(top_n):
        out.append({
            "pair": f"{a} {b}",
            "test_count": int(pair_cnt[(a, b)]),
            "total_bits": round(gtot, 3),
            "contrib_bits_per_word": round(gtot / max(1, tot_n), 6),
            "has_short_le2": bool(len(a) <= 2 or len(b) <= 2),
        })
    return out


def forensic_profile(book: Book, kappa: float = 1000.0) -> Dict[str, object]:
    """Evaluate M1 under progressively stricter controls:
    - base: (L, H) stratified, bnd1 (locked M1)
    - sec_strat: (L, H, I) stratified (removes Herbal/Balneo/Stars sub-section mixture inside same Hand!)
    - no_short: exclude pairs where len(a) <= 2 or len(b) <= 2
    - bnd2: 2-char boundary baseline (a[-2:] -> b[:2])
    - bnd2_no_short_sec: ALL THREE combined!
    """
    def eval_cfg(by_sec: bool, min_len: int, use_bnd2: bool) -> Tuple[float, int]:
        strata = defaultdict(lambda: {0: [], 1: []})
        for loc in book.loci:
            if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
                continue
            key = (loc.lang, loc.hand, loc.illus) if by_sec else (loc.lang, loc.hand)
            for a, b in loc.contiguous_pairs():
                if levenshtein_le2(a, b):
                    continue
                if len(a) < min_len or len(b) < min_len:
                    continue
                strata[key][loc.bifolio_split].append((a, b))
        tot_g = 0.0; tot_n = 0
        fn = dirichlet_bigram_bnd2_fold if use_bnd2 else (lambda tr, te, kappa=kappa: _dirichlet_bigram_fold(tr, te, kappa=kappa, mode="bnd1"))
        for d in strata.values():
            p0, p1 = d[0], d[1]
            if len(p0) < 80 or len(p1) < 80:
                continue
            g01, n01 = fn(p0, p1, kappa=kappa)
            g10, n10 = fn(p1, p0, kappa=kappa)
            tot_g += g01 + g10; tot_n += n01 + n10
        return round(tot_g / max(1, tot_n), 6), tot_n

    g_base, n_base = eval_cfg(False, 1, False)
    g_sec, n_sec = eval_cfg(True, 1, False)
    g_nosh, n_nosh = eval_cfg(False, 3, False)
    g_bnd2, n_bnd2 = eval_cfg(False, 1, True)
    g_all3, n_all3 = eval_cfg(True, 3, True)
    return {
        "base_LH_bnd1": g_base,
        "sec_LHI_bnd1": g_sec,
        "no_short_le2": g_nosh,
        "bnd2_2char": g_bnd2,
        "all3_LHI_noshort_bnd2": g_all3,
        "n_pairs_base": n_base,
        "n_pairs_all3": n_all3,
    }


def leave_one_bifolio_influences(book: Book, kappa: float = 1000.0) -> List[Dict[str, object]]:
    """Find which individual bifolios shift G_lex the most when dropped."""
    bf_pairs = defaultdict(lambda: defaultdict(list))
    all_cell = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        qb = (loc.quire, loc.bifolio, loc.lang, loc.hand, loc.illus, loc.bifolio_split)
        cell = (loc.lang, loc.hand, loc.bifolio_split)
        for a, b in loc.contiguous_pairs():
            if not levenshtein_le2(a, b):
                bf_pairs[qb][cell].append((a, b))
                all_cell[cell].append((a, b))
    valid_lh = sorted({(L, H) for (L, H, sp) in all_cell if (L, H, 0) in all_cell and (L, H, 1) in all_cell})

    def score_excl(drop_qb=None):
        tg = 0.0; tn = 0
        for L, H in valid_lh:
            p0 = [p for qb, d in bf_pairs.items() if qb != drop_qb for p in d.get((L, H, 0), ())]
            p1 = [p for qb, d in bf_pairs.items() if qb != drop_qb for p in d.get((L, H, 1), ())]
            if len(p0) < 80 or len(p1) < 80: continue
            g01, n01 = _dirichlet_bigram_fold(p0, p1, kappa=kappa, mode="bnd1")
            g10, n10 = _dirichlet_bigram_fold(p1, p0, kappa=kappa, mode="bnd1")
            tg += g01 + g10; tn += n01 + n10
        return tg / max(1, tn)

    full_val = score_excl(None)
    infl = []
    for qb in sorted(bf_pairs.keys()):
        v = score_excl(qb)
        infl.append({
            "bifolio": f"Q{qb[0]}_B{qb[1]} ({qb[2]}/H{qb[3]}/I{qb[4]}/sp{qb[5]})",
            "n_pairs": sum(len(x) for x in bf_pairs[qb].values()),
            "delta_when_dropped": round(v - full_val, 6),
            "G_lex_without": round(v, 6),
        })
    infl.sort(key=lambda x: x["delta_when_dropped"])
    return infl


def main() -> None:
    views = load_voynich_views(strict_dot=False)
    views_sd = load_voynich_views(strict_dot=True)
    zl = views["ZL_full"]
    zl_sd = views_sd["ZL_full"]
    it = views["IT"]
    it_sd = views_sd["IT"]

    cal = fit_calibration_from_voynich(zl)
    lat = load_latin_corpus()
    ita = load_italian_corpus()

    profiles = {
        "ZL_full": forensic_profile(zl),
        "ZL_full_strict_dot": forensic_profile(zl_sd),
        "IT": forensic_profile(it),
        "IT_strict_dot": forensic_profile(it_sd),
    }

    for tag, books in [
        ("Sim_Class_B_5", [generate_class_b(zl, cal, 10000 + i) for i in range(5)]),
        ("Sim_Class_A_Lat_5", [generate_class_a(zl, cal, lat, 20000 + i) for i in range(5)]),
        ("Sim_Class_A_Ita_5", [generate_class_a(zl, cal, ita, 20100 + i) for i in range(5)]),
    ]:
        ps = [forensic_profile(b) for b in books]
        profiles[tag] = {
            k: round(float(np.mean([p[k] for p in ps])), 6)
            for k in ["base_LH_bnd1", "sec_LHI_bnd1", "no_short_le2", "bnd2_2char", "all3_LHI_noshort_bnd2"]
        }

    print("=== EXPLORATORY M1 DECOMPOSITION (kappa=1000) ===")
    print(f"{'Dataset':22s} | {'Base(LH,b1)':>11s} | {'Sec(LHI,b1)':>11s} | {'NoShort>=3':>11s} | {'Bnd2(2ch)':>11s} | {'ALL3(LHI+>=3+b2)':>16s}")
    print("-" * 96)
    for k, v in profiles.items():
        print(f"{k:22s} | {v['base_LH_bnd1']:+11.6f} | {v['sec_LHI_bnd1']:+11.6f} | {v['no_short_le2']:+11.6f} | {v['bnd2_2char']:+11.6f} | {v['all3_LHI_noshort_bnd2']:+16.6f}")

    top_zl = top_contributing_pairs(zl, top_n=25)
    top_zl_sd = top_contributing_pairs(zl_sd, top_n=20)
    top_it = top_contributing_pairs(it, top_n=20)

    print("\n=== TOP 15 DRIVING BIGRAMS IN ZL_full (Lev > 2, bnd1) ===")
    for r in top_zl[:15]:
        print(f"  {r['pair']:22s} | test_n={r['test_count']:3d} | total_bits={r['total_bits']:+7.2f} | contrib={r['contrib_bits_per_word']:+.6f} | short={r['has_short_le2']}")

    print("\n=== TOP 15 DRIVING BIGRAMS IN ZL_full_strict_dot (NO ',' bridging) ===")
    for r in top_zl_sd[:15]:
        print(f"  {r['pair']:22s} | test_n={r['test_count']:3d} | total_bits={r['total_bits']:+7.2f} | contrib={r['contrib_bits_per_word']:+.6f} | short={r['has_short_le2']}")

    infl_zl = leave_one_bifolio_influences(zl)
    print("\n=== TOP 8 MOST INFLUENTIAL BIFOLIOS IN ZL_full (largest drop in G_lex when removed) ===")
    for r in infl_zl[:8]:
        print(f"  {r['bifolio']:34s} | n_pairs={r['n_pairs']:4d} | delta={r['delta_when_dropped']:+.6f} | without={r['G_lex_without']:+.6f}")

    out = {
        "status": "POST_SCORING_EXPLORATORY_FORENSICS",
        "profiles": profiles,
        "top_pairs_ZL_full": top_zl,
        "top_pairs_ZL_strict_dot": top_zl_sd,
        "top_pairs_IT": top_it,
        "bifolio_influences_ZL_full": infl_zl,
    }
    out_path = OUT_DIR / "exploratory_m1_forensics.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved exploratory M1 forensics to {out_path}")


if __name__ == "__main__":
    main()
