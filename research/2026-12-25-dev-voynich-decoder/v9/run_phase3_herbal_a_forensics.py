#!/usr/bin/env python3
"""Phase 3 (Exploratory Diagnostic after locked Phase 2 NOT_ABSORBED verdict):
Forensic decomposition of the Herbal A (A_1_H) ALL3_bnd3 residual to test whether
it stems from a small procedural formula template in Currier A or a distributed /
folio-specific constraint in botanical section A.
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

from loader import P, M, load_views
from run_phase2_residual_test import eval_dirichlet_kchar, pos_bin

OUT_DIR = Path("/workspace/voynich-v9")


def eval_a1h_pair_contributions(book: P.Book, k_char: int = 3) -> Dict[str, object]:
    """Compute exact per-pair contributions to ALL3_bnd3 in A_1_H, plus folio/bifolio dispersion and line-pos."""
    pairs_by_sp = {0: [], 1: []}
    pair_pages: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    pair_bifolios: Dict[Tuple[str, str], set] = defaultdict(set)
    pair_pos: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    pair_para_start: Dict[Tuple[str, str], int] = Counter()
    all_a1h_pages = set()
    all_a1h_bifolios = set()

    # Also track A_1_P (Pharma A) counts for the same pairs
    a1p_pair_counts = Counter()

    for loc in book.loci:
        if not loc.is_prose or loc.lang != "A" or loc.hand != "1":
            continue
        if loc.illus == "P":
            for a, b in loc.contiguous_pairs():
                if len(a) >= 3 and len(b) >= 3 and not M.levenshtein_le2(a, b):
                    a1p_pair_counts[(a, b)] += 1
            continue
        if loc.illus != "H":
            continue

        all_a1h_pages.add(loc.page)
        all_a1h_bifolios.add((loc.quire, loc.bifolio))
        ws_all = loc.clean_words()
        n_loc = len(ws_all)
        cur_idx = 0
        for seg in loc.segments:
            seg_with_idx = []
            for w in seg:
                if w is None:
                    seg_with_idx.append((None, -1))
                else:
                    seg_with_idx.append((w, pos_bin(cur_idx, n_loc)))
                    cur_idx += 1
            for j in range(len(seg_with_idx) - 1):
                (a, pa), (b, pb) = seg_with_idx[j], seg_with_idx[j + 1]
                if a is None or b is None:
                    continue
                if len(a) >= 3 and len(b) >= 3 and not M.levenshtein_le2(a, b):
                    pairs_by_sp[loc.bifolio_split].append((a, b))
                    pair_pages[(a, b)][loc.page] += 1
                    pair_bifolios[(a, b)].add((loc.quire, loc.bifolio))
                    pair_pos[(a, b)][pa] += 1
                    if loc.is_para_start and pa == 0:
                        pair_para_start[(a, b)] += 1

    # Compute exact per-pair Dirichlet gain across both folds (0->1 and 1->0)
    def score_fold(tr, te, k_c=k_char, kappa=1000.0, alpha_u=0.5, beta_bnd=5.0):
        c_bi = defaultdict(Counter)
        c_a, c_b, c_h, c_t = Counter(), Counter(), Counter(), Counter()
        c_th = defaultdict(Counter)
        vocab_h = defaultdict(set)
        for a, b in tr:
            c_bi[a][b] += 1; c_a[a] += 1; c_b[b] += 1
            t, h = a[-k_c:], b[:k_c]
            c_h[h] += 1; c_th[t][h] += 1; c_t[t] += 1; vocab_h[h].add(b)
        n_tr = len(tr)
        n_h_tot = len(c_h) + 1
        p_h_marg = {h: (cnt + 0.5) / (n_tr + 0.5 * n_h_tot) for h, cnt in c_h.items()}
        p_h_unk = 0.5 / (n_tr + 0.5 * n_h_tot)
        denom_h = {h: c_h[h] + alpha_u * (len(vocab_h[h]) + 1) for h in c_h}
        pgain, pcnt = Counter(), Counter()
        tot_g = 0.0
        for a, b in te:
            na = c_a.get(a, 0)
            if na == 0:
                continue
            t, h = a[-k_c:], b[:k_c]
            pm = p_h_marg.get(h, p_h_unk)
            nt = c_t.get(t, 0)
            p_ht = (c_th[t].get(h, 0) + beta_bnd * pm) / (nt + beta_bnd) if nt > 0 else pm
            p_bh = (c_b.get(b, 0) + alpha_u) / denom_h[h] if h in denom_h else 1.0
            p_base = max(p_ht * p_bh, 1e-12)
            p_bi = (c_bi[a].get(b, 0) + kappa * p_base) / (na + kappa)
            g = math.log2(p_bi / p_base)
            tot_g += g
            pgain[(a, b)] += g
            pcnt[(a, b)] += 1
        return tot_g, len(te), pgain, pcnt

    g01, n01, pg01, pc01 = score_fold(pairs_by_sp[0], pairs_by_sp[1])
    g10, n10, pg10, pc10 = score_fold(pairs_by_sp[1], pairs_by_sp[0])
    pgain = pg01 + pg10
    pcnt = pc01 + pc10
    n_tot = n01 + n10
    obs_rate = (g01 + g10) / max(1, n_tot)

    # Rank pairs by positive contribution (bits / total A_1_H pairs)
    ranked = sorted(pgain.items(), key=lambda kv: -kv[1])
    pos_only = [(p, g) for p, g in ranked if g > 0]
    tot_pos_bits = sum(g for _, g in pos_only)

    top25 = []
    for (a, b), g in ranked[:25]:
        cnt = pcnt[(a, b)]
        tot_occ = sum(pair_pages[(a, b)].values())
        n_pages = len(pair_pages[(a, b)])
        n_bf = len(pair_bifolios[(a, b)])
        top25.append({
            "pair": f"{a} {b}",
            "n_scored": cnt,
            "n_total_a1h": tot_occ,
            "n_pages": n_pages,
            "n_bifolios": n_bf,
            "pages_per_occ": round(n_pages / max(1, tot_occ), 3),
            "n_a1p_pharma": a1p_pair_counts.get((a, b), 0),
            "bits_total": round(g, 4),
            "contrib_bit_per_pair": round(g / max(1, n_tot), 6),
            "pos_bins": dict(pair_pos[(a, b)]),
            "para_start_init": pair_para_start.get((a, b), 0),
        })

    # Cumulative contribution of top-K pairs
    cum_top = {}
    for k in (1, 3, 5, 10, 15, 20, 30, 50, 100):
        s_k = sum(g for _, g in pos_only[:k])
        cum_top[f"top{k}"] = {
            "bit_per_pair": round(s_k / max(1, n_tot), 6),
            "frac_of_all_positive": round(s_k / max(1e-9, tot_pos_bits), 4),
        }

    # Ablation: recompute exact A_1_H ALL3_bnd3 excess (obs - intra-pos null) after REMOVING top-K pairs!
    # Wait: removing pairs changes both obs and null slightly, so we compute true intra-pos null on the ablated corpus!
    ablation = {}
    # Collect page_runs for A_1_H
    page_runs = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang != "A" or loc.hand != "1" or loc.illus != "H":
            continue
        pk = (loc.bifolio_split, loc.page)
        ws_all = loc.clean_words()
        n_loc = len(ws_all)
        cur_idx = 0
        for seg in loc.segments:
            run = []
            for w in seg:
                if w is None:
                    if len(run) >= 2:
                        page_runs[pk].append(run)
                    run = []
                else:
                    run.append((w, pos_bin(cur_idx, n_loc)))
                    cur_idx += 1
            if len(run) >= 2:
                page_runs[pk].append(run)

    # Pre-generate 60 intra-pos permutations of A_1_H
    rng = np.random.default_rng(202699)
    perm_pairs_list = []
    for _ in range(60):
        sp_p = {0: [], 1: []}
        for (sp, pg), runs in sorted(page_runs.items()):
            pools = defaultdict(list)
            for r in runs:
                for w, pb in r:
                    pools[pb].append(w)
            its = {}
            for pb, lst in pools.items():
                rng.shuffle(lst)
                its[pb] = iter(lst)
            for r in runs:
                ws = [next(its[pb]) for _, pb in r]
                for j in range(len(ws) - 1):
                    a, b = ws[j], ws[j + 1]
                    if len(a) >= 3 and len(b) >= 3 and not M.levenshtein_le2(a, b):
                        sp_p[sp].append((a, b))
        perm_pairs_list.append(sp_p)

    for k_drop in (0, 3, 5, 10, 20, 40):
        drop_set = set(p for p, _ in pos_only[:k_drop])
        p0_f = [p for p in pairs_by_sp[0] if p not in drop_set]
        p1_f = [p for p in pairs_by_sp[1] if p not in drop_set]
        g01_f, n01_f = eval_dirichlet_kchar(p0_f, p1_f, k_char=k_char)
        g10_f, n10_f = eval_dirichlet_kchar(p1_f, p0_f, k_char=k_char)
        obs_f = (g01_f + g10_f) / max(1, n01_f + n10_f)

        null_vals = []
        for sp_p in perm_pairs_list:
            q0 = [p for p in sp_p[0] if p not in drop_set]
            q1 = [p for p in sp_p[1] if p not in drop_set]
            a1, b1 = eval_dirichlet_kchar(q0, q1, k_char=k_char)
            a2, b2 = eval_dirichlet_kchar(q1, q0, k_char=k_char)
            null_vals.append((a1 + a2) / max(1, b1 + b2))
        arr = np.array(null_vals, dtype=np.float64)
        mu, sd = float(np.mean(arr)), float(np.std(arr))
        ex = obs_f - mu
        pval = float((1 + np.sum(arr >= obs_f)) / (len(arr) + 1))
        ablation[f"drop_top{k_drop}"] = {
            "n_pairs_kept": n01_f + n10_f,
            "n_pairs_dropped": n_tot - (n01_f + n10_f),
            "frac_pairs_dropped": round((n_tot - (n01_f + n10_f)) / max(1, n_tot), 4),
            "obs": round(obs_f, 6),
            "null_mean": round(mu, 6),
            "excess": round(ex, 6),
            "z": round(ex / max(sd, 1e-9), 2),
            "p": round(pval, 4),
        }

    # Check word-level concentration: how much involves 'daiin', 'chol', 'chor', 'cthor', 'shol', 'shor'?
    daiin_bits = sum(g for (a, b), g in pos_only if a == "daiin" or b == "daiin")
    chol_bits = sum(g for (a, b), g in pos_only if a in ("chol", "chor", "shol", "shor") or b in ("chol", "chor", "shol", "shor"))

    return {
        "n_a1h_pairs": n_tot,
        "n_a1h_pages": len(all_a1h_pages),
        "n_a1h_bifolios": len(all_a1h_bifolios),
        "n_positive_pair_types": len(pos_only),
        "total_positive_bit_per_pair": round(tot_pos_bits / max(1, n_tot), 6),
        "daiin_frac_of_positive": round(daiin_bits / max(1e-9, tot_pos_bits), 4),
        "chol_chor_shol_shor_frac_of_positive": round(chol_bits / max(1e-9, tot_pos_bits), 4),
        "cumulative_top_k": cum_top,
        "ablation_drop_top_k": ablation,
        "top25_pairs": top25,
    }


def main():
    t0 = time.time()
    # First print all 6 strata from Phase 2 results
    p2 = json.loads((OUT_DIR / "phase2_residual_results.json").read_text(encoding="utf-8"))
    print("=== Phase 2 Per-Stratum Breakdown (ZL_strict_dot, ALL3_bnd3) ===")
    for st, d in p2["summary"]["ALL3_bnd3"]["ZL_strict_dot_all_strata"].items():
        print(f"  {st:6s}: voy={d['voynich']:+.6f} vs v9 mean={d['mean']:+.6f} (q95={d['q95']:+.6f}, gap={d['gap_voy_minus_mean']:+.6f}, z={d['z_vs_v9']:+.2f}, p={d['p_empirical']:.4f})")

    v_strict = load_views(strict_dot=True)
    v_full = load_views(strict_dot=False)

    res_zl = eval_a1h_pair_contributions(v_strict["ZL_full"], k_char=3)
    res_it = eval_a1h_pair_contributions(v_full["IT"], k_char=3)

    out = {"ZL_strict_dot": res_zl, "IT": res_it, "elapsed_sec": round(time.time() - t0, 2)}
    (OUT_DIR / "phase3_herbal_a_forensics.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("\n=== Phase 3 Herbal A (A_1_H) Forensics (ZL_strict_dot, ALL3_bnd3) ===")
    print(f"n_pairs={res_zl['n_a1h_pairs']}, pages={res_zl['n_a1h_pages']}, bifolios={res_zl['n_a1h_bifolios']}, n_pos_types={res_zl['n_positive_pair_types']}")
    print(f"daiin frac of positive bits: {res_zl['daiin_frac_of_positive']:.3f} | chol/chor/shol/shor frac: {res_zl['chol_chor_shol_shor_frac_of_positive']:.3f}")
    print("\nAblation (dropping top-K recurring pairs in A_1_H):")
    for k, v in res_zl["ablation_drop_top_k"].items():
        print(f"  {k:10s}: dropped={v['n_pairs_dropped']:3d} ({v['frac_pairs_dropped']*100:.2f}%) | excess={v['excess']:+.6f} (z={v['z']:+.2f}, p={v['p']:.4f})")
    print("\nAblation on IT:")
    for k, v in res_it["ablation_drop_top_k"].items():
        print(f"  {k:10s}: dropped={v['n_pairs_dropped']:3d} ({v['frac_pairs_dropped']*100:.2f}%) | excess={v['excess']:+.6f} (z={v['z']:+.2f}, p={v['p']:.4f})")
    print("\nTop 15 contributing pairs in A_1_H (ZL_strict_dot):")
    for row in res_zl["top25_pairs"][:15]:
        print(
            f"  {row['pair']:18s} | occ={row['n_total_a1h']:2d} across {row['n_pages']:2d} pages / {row['n_bifolios']:2d} bifolios (p/o={row['pages_per_occ']:.2f}) "
            f"| pharma={row['n_a1p_pharma']:2d} | contrib={row['contrib_bit_per_pair']:+.6f} | pos={row['pos_bins']} | para0={row['para_start_init']}"
        )
    print(f"\nDone in {out['elapsed_sec']}s.")


if __name__ == "__main__":
    main()
