#!/usr/bin/env python3
"""Independent Audit Script 4: Exhaustive Counter-Audit of M3 (S_clause) & Allen Alignment.

Addresses Critical Verification #3:
1. Audits alignment between `register.json.gz` (Allen) and BOTH `ZL3b-n` and `IT2a-n`:
   - Coverage rates for P0 lines, PARA_END, WRAP_END, Short_PARA (`dx1 > 350` vs `dx1 > 150`).
   - Direct string match verification between Allen's `wboxes[-1][1]` (`eva`) and `loc.last_word()` on ZL and IT!
   - Checks whether IT2a-n has any locus-ID mismatch against Allen's ZL-based locus IDs!
2. Checks `metrics.py` FE-OLS `S_clause` calculation:
   - Verifies sign (`y_jump = -log2(p_bi / p_base)`): tests on Class A Latin/Italian to prove positive slope = higher surprisal / weaker predictability after true sentence endings!
   - Tests whether pooling `s_SP` across hands within `L='B'` leaks H3 vs H2 vocabulary!
   - Recomputes `S_clause` with STRICTLY INTRA-HAND `(L, H)` `s_SP`, with `dx1 > 150` vs `dx1 > 350`, and with exogenous `rel_prefix < 0.70` (zero Allen dependency)!
   - Audits `permute_m3_short_para_labels` null bias (`-0.000584` vs `0.0000`) and runs clean type-level permutation of `s_SP`.
3. Direct, non-parametric follower tests on `MID_LINE` `(w_i, w_{i+1})` comparing `Short_PARA`-enriched
   words (`s_SP(w_i) > 0` / top quartile vs bottom quartile, strictly out-of-sample by bifolio AND intra-hand):
   - (a) Conditional entropy / out-of-sample surprisal of `w_{i+1}` given `w_i`
   - (b) Rate of `qo-` on `w_{i+1}` (raw, FE controlling `w_i[-1]`, and FE controlling `w_i[-2:]`)
   - (c) Rate of gallows `k/t/p/f` on `w_{i+1}` (initial `[ktpf]-` AND anywhere in `w_{i+1}`, controlling `w_i[-1]` and `w_i[-2:]`)
   - (d) Length `len(w_{i+1})` (raw and FE controlling `w_i[-1]`, `w_i[-2:]`, `len(w_i)`)
   Evaluates the EXACT same direct tests on ZL_full, IT, simulated Class A (Latin & Italian), and Class B!
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")

sys.path.insert(0, str(STEP2_DIR))
import generators as G  # noqa: E402
import metrics as M  # noqa: E402
import parser_clean as P  # noqa: E402


def audit_allen_alignment(views: Dict[str, P.Book]) -> Dict[str, object]:
    allen = P.load_allen_boxes()
    out = {}
    for vname, bk in views.items():
        p0_all = [l for l in bk.loci if l.is_prose and l.is_p0 and l.lang in ("A", "B") and l.hand in "12345"]
        p0_matched = [l for l in p0_all if l.dx1 is not None]
        para_all = [l for l in p0_all if l.is_para_end]
        para_matched = [l for l in para_all if l.dx1 is not None]
        sp_350 = [l for l in para_matched if l.dx1 > 350.0]
        sp_150 = [l for l in para_matched if l.dx1 > 150.0]

        # Check exact EVA string agreement between Allen's last box and loc.last_word()
        exact_match = 0
        lev1_match = 0
        compared = 0
        mismatches_sample = []
        sp_by_hand_350 = Counter()
        mid_by_hand = Counter()
        for l in p0_all:
            mid_by_hand[f"{l.lang}_H{l.hand}"] += len(l.interior_pairs())
        for l in sp_350:
            sp_by_hand_350[f"{l.lang}_H{l.hand}"] += 1
            wboxes = allen.get(l.locus_id)
            lw = l.last_word()
            if wboxes and lw:
                allen_eva = P._clean_token(wboxes[-1][1]) or wboxes[-1][1]
                compared += 1
                if allen_eva == lw:
                    exact_match += 1
                    lev1_match += 1
                elif M.levenshtein_le1(allen_eva, lw):
                    lev1_match += 1
                else:
                    if len(mismatches_sample) < 10:
                        mismatches_sample.append({"locus": l.locus_id, "book_last": lw, "allen_last": allen_eva, "dx1": round(l.dx1, 1)})

        # Compute Short_PARA per 1000 interior pairs by hand (to check H2 vs H3 pooling bias!)
        sp_rate_per_1k = {
            k: round(1000.0 * sp_by_hand_350[k] / max(1, mid_by_hand[k]), 2)
            for k in sorted(mid_by_hand.keys())
        }

        out[vname] = {
            "p0_total": len(p0_all),
            "p0_allen_matched": len(p0_matched),
            "p0_match_pct": round(100.0 * len(p0_matched) / max(1, len(p0_all)), 2),
            "para_end_total": len(para_all),
            "para_end_matched": len(para_matched),
            "para_end_match_pct": round(100.0 * len(para_matched) / max(1, len(para_all)), 2),
            "n_short_para_dx350": len(sp_350),
            "n_short_para_dx150": len(sp_150),
            "short_para_350_by_lh": dict(sorted(sp_by_hand_350.items())),
            "short_para_350_per_1k_mid_pairs": sp_rate_per_1k,
            "allen_last_word_compared": compared,
            "allen_last_word_exact_match_pct": round(100.0 * exact_match / max(1, compared), 2),
            "allen_last_word_lev1_match_pct": round(100.0 * lev1_match / max(1, compared), 2),
            "allen_last_word_mismatches_sample": mismatches_sample,
        }
    return out


def _fe_ols_slope_and_t(
    y: np.ndarray, X: np.ndarray, group_keys: Sequence[str]
) -> Dict[str, float]:
    """Exact FE-OLS returning beta_0, SE_0, and t-stat (OLS standard error)."""
    n = len(y)
    if n < 50:
        return {"beta": 0.0, "se": 0.0, "t": 0.0, "n": n}
    groups: Dict[str, List[int]] = defaultdict(list)
    for idx, g in enumerate(group_keys):
        groups[g].append(idx)
    yc = np.zeros_like(y)
    Xc = np.zeros_like(X)
    keep = np.zeros(n, dtype=bool)
    n_groups_kept = 0
    k = X.shape[1]
    for idxs in groups.values():
        if len(idxs) < k + 2:
            continue
        arr = np.array(idxs, dtype=np.int32)
        yc[arr] = y[arr] - np.mean(y[arr])
        Xc[arr] = X[arr] - np.mean(X[arr], axis=0)
        keep[arr] = True
        n_groups_kept += 1
    n_kept = int(np.sum(keep))
    if n_kept < 30:
        return {"beta": 0.0, "se": 0.0, "t": 0.0, "n": n_kept}
    Xk = Xc[keep]
    yk = yc[keep]
    beta, *_ = np.linalg.lstsq(Xk, yk, rcond=None)
    resid = yk - Xk @ beta
    dof = max(1, n_kept - n_groups_kept - k)
    s2 = float(np.dot(resid, resid)) / dof
    cov = s2 * np.linalg.pinv(Xk.T @ Xk)
    se0 = math.sqrt(max(float(cov[0, 0]), 1e-18))
    return {
        "beta": round(float(beta[0]), 6),
        "se": round(se0, 6),
        "t": round(float(beta[0]) / se0, 3),
        "n": n_kept,
    }


def compute_m3_variants_and_direct_follower_tests(
    book: P.Book,
    dx_thresh: float = 350.0,
    intra_hand_s_sp: bool = True,
    use_rel_prefix: bool = False,
    kappa_bi: float = 1000.0,
    m0_prior: float = 20.0,
    n_type_perm: int = 300,
    seed: int = 202633,
) -> Dict[str, object]:
    """Run clean M3 (S_clause) AND all 4 direct follower tests on MID_LINE (w_i, w_{i+1}):
    1. Out-of-sample surprisal & conditional entropy H(w_{i+1} | w_i)
    2. Rate of `qo-` on w_{i+1} (raw, controlling a[-1], controlling a[-2:])
    3. Rate of gallows `[ktpf]` on w_{i+1} (initial `[ktpf]-` AND anywhere in w_{i+1}, controlling a[-1] & a[-2:])
    4. Length `len(w_{i+1})` (raw, controlling a[-1] & a[-2:] & len(a))
    """
    # Compute page median wrap char length if use_rel_prefix
    page_med_chars: Dict[str, float] = {}
    if use_rel_prefix:
        by_p = defaultdict(list)
        for loc in book.loci:
            if loc.is_prose and loc.is_p0 and loc.is_wrap:
                ws = loc.clean_words()
                if len(ws) >= 2:
                    by_p[loc.page].append(sum(len(w) for w in ws[:-1]) + len(ws) - 1)
        for p, vals in by_p.items():
            if vals:
                page_med_chars[p] = float(np.median(vals))

    sp_by_key: Dict[Tuple, Dict[int, List[str]]] = defaultdict(lambda: {0: [], 1: []})
    mid_by_lh: Dict[Tuple[str, str], Dict[int, List[Tuple[str, str]]]] = defaultdict(lambda: {0: [], 1: []})

    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        sp = loc.bifolio_split
        lh = (loc.lang, loc.hand)
        sp_key = lh if intra_hand_s_sp else (loc.lang,)

        is_sp = False
        if loc.is_para_end:
            if use_rel_prefix:
                ws = loc.clean_words()
                med = page_med_chars.get(loc.page)
                if len(ws) >= 2 and med and med > 0:
                    pref_chars = sum(len(w) for w in ws[:-1]) + len(ws) - 1
                    is_sp = (pref_chars / med) < 0.70
            elif loc.dx1 is not None:
                is_sp = loc.dx1 > dx_thresh
            elif loc.is_short_para:
                is_sp = True

        if is_sp:
            lw = loc.last_word()
            if lw and len(lw) >= 3 and not lw.startswith("qo") and not lw.endswith(("m", "g")):
                sp_by_key[sp_key][sp].append(lw)

        for a, b in loc.interior_pairs():
            if len(a) < 3 or a.startswith("qo") or a.endswith(("m", "g")):
                continue
            if M.levenshtein_le2(a, b):
                continue
            mid_by_lh[lh][sp].append((a, b))

    # Collect row-level observations across all valid (L, H) strata and both folds
    ent_rows = []
    # Direct follower test rows: (sa, a, b, st_lbl, a[-1], a[-2:], len(a), y_qo, y_gal_init, y_gal_any, y_len_b, y_surp_raw, na, w_na)
    follower_rows = []

    for lh in sorted(mid_by_lh.keys()):
        L = lh[0]
        st_lbl = f"{lh[0]}_H{lh[1]}"
        sp_key = lh if intra_hand_s_sp else (L,)

        for tr_sp, te_sp in ((0, 1), (1, 0)):
            sp_tr = sp_by_key[sp_key][tr_sp]
            m_tr = mid_by_lh[lh][tr_sp]
            m_te = mid_by_lh[lh][te_sp]
            if len(sp_tr) < 10 or len(m_tr) < 80 or len(m_te) < 80:
                continue

            if intra_hand_s_sp:
                bg_a = [a for a, _ in m_tr]
            else:
                bg_a = [a for k_lh, d in mid_by_lh.items() if k_lh[0] == L for a, _ in d[tr_sp]]
            c_sp = Counter(sp_tr)
            n_sp = len(sp_tr)
            c_ma = Counter(bg_a)
            n_ma = len(bg_a)
            v_ma = len(c_ma) + 1

            def s_sp_fn(w: str) -> float:
                pm = (c_ma.get(w, 0) + 0.5) / (n_ma + 0.5 * v_ma)
                ps = (c_sp.get(w, 0) + m0_prior * pm) / (n_sp + m0_prior)
                return math.log(ps / pm)

            c_bi: Dict[str, Counter] = defaultdict(Counter)
            c_a: Counter = Counter()
            c_b: Counter = Counter()
            c_c2: Counter = Counter()
            c_bnd: Dict[str, Counter] = defaultdict(Counter)
            c_tail: Counter = Counter()
            vocab_c2: Dict[str, set] = defaultdict(set)

            for a, b in m_tr:
                c2 = b[0]
                c_bi[a][b] += 1
                c_a[a] += 1
                c_b[b] += 1
                c_c2[c2] += 1
                c_bnd[a[-1]][c2] += 1
                c_tail[a[-1]] += 1
                vocab_c2[c2].add(b)

            n_tr = len(m_tr)
            n_c2_tot = len(c_c2) + 1
            p_c2_m = {c2: (cnt + 0.5) / (n_tr + 0.5 * n_c2_tot) for c2, cnt in c_c2.items()}
            p_c2_unk = 0.5 / (n_tr + 0.5 * n_c2_tot)
            denom_raw = {c2: c_c2[c2] + 0.5 * (len(vocab_c2[c2]) + 1) for c2 in c_c2}
            # Also unigram baseline for direct surprisal -log2 P(b|a)
            denom_u = n_tr + 0.5 * (len(c_b) + 1)

            for a, b in m_te:
                c2 = b[0]
                if c2 not in c_c2:
                    continue
                sa = s_sp_fn(a)
                na = c_a.get(a, 0)
                y_qo = 1.0 if b.startswith("qo") else 0.0
                y_gal_init = 1.0 if b[0] in "ktpf" else 0.0
                y_gal_any = 1.0 if any(ch in "ktpf" for ch in b) else 0.0
                y_len_b = float(len(b))

                y_jump = None
                y_surp_bi = None
                w_na = 0.0
                if na > 0:
                    t = a[-1]
                    nt = c_tail.get(t, 0)
                    pm = p_c2_m.get(c2, p_c2_unk)
                    pc2t = (c_bnd[t].get(c2, 0) + 5.0 * pm) / (nt + 5.0) if nt > 0 else pm
                    p0_raw = (c_b.get(b, 0) + 0.5) / denom_raw[c2]
                    p_base = max(pc2t * p0_raw, 1e-12)
                    p_bi = (c_bi[a].get(b, 0) + kappa_bi * p_base) / (na + kappa_bi)
                    y_jump = -math.log2(p_bi / p_base)
                    # Direct conditional surprisal -log2 P_bi_uni(b|a)
                    p_u = (c_b.get(b, 0) + 0.5) / denom_u
                    p_bi_u = (c_bi[a].get(b, 0) + 50.0 * p_u) / (na + 50.0)
                    y_surp_bi = -math.log2(max(p_bi_u, 1e-12))
                    w_na = na / (na + kappa_bi)
                    ent_rows.append((y_jump, sa, math.log1p(na), w_na, w_na * w_na, float(len(a)), f"{st_lbl}_{t}", f"{st_lbl}_{a[-2:]}", a))

                follower_rows.append({
                    "sa": sa, "a": a, "b": b, "st": st_lbl, "t1": a[-1], "t2": a[-2:], "la": float(len(a)),
                    "qo": y_qo, "gal_init": y_gal_init, "gal_any": y_gal_any, "len_b": y_len_b,
                    "na": na, "y_jump": y_jump, "y_surp_bi": y_surp_bi,
                })

    if not follower_rows or not ent_rows:
        return {"error": "insufficient rows"}

    # 1. S_clause FE-OLS (both a[-1] FE like Step 2 AND a[-2:] FE)
    y_ent = np.array([r[0] for r in ent_rows], dtype=np.float64)
    X_ent = np.array([[r[1], r[2], r[3], r[4], r[5]] for r in ent_rows], dtype=np.float64)
    g1_ent = [r[6] for r in ent_rows]
    g2_ent = [r[7] for r in ent_rows]
    s_clause_t1 = _fe_ols_slope_and_t(y_ent, X_ent, g1_ent)
    s_clause_t2 = _fe_ols_slope_and_t(y_ent, X_ent, g2_ent)

    # Clean type-level permutation p-value for S_clause (permutes s_SP across word types within each stratum-tail group!)
    rng = np.random.default_rng(seed)
    obs_b = s_clause_t1["beta"]
    # Group unique (st, t1, a) -> s_sp
    grp_types: Dict[str, List[str]] = defaultdict(list)
    type_to_sa: Dict[Tuple[str, str], float] = {}
    for r in ent_rows:
        gk, word, sa = r[6], r[8], r[1]
        if (gk, word) not in type_to_sa:
            type_to_sa[(gk, word)] = sa
            grp_types[gk].append(word)
    ge_tp = 0
    perm_bs = []
    for _ in range(n_type_perm):
        perm_map = {}
        for gk, wlist in grp_types.items():
            sas = [type_to_sa[(gk, w)] for w in wlist]
            rng.shuffle(sas)
            for w, v in zip(wlist, sas):
                perm_map[(gk, w)] = v
        Xp = X_ent.copy()
        Xp[:, 0] = [perm_map[(r[6], r[8])] for r in ent_rows]
        bp = _fe_ols_slope_and_t(y_ent, Xp, g1_ent)["beta"]
        perm_bs.append(bp)
        if bp >= obs_b - 1e-12:
            ge_tp += 1

    # 2. Direct follower regressions (FE controlling st+a[-1] AND st+a[-2:] + len(a))
    sa_all = np.array([r["sa"] for r in follower_rows], dtype=np.float64)
    la_all = np.array([r["la"] for r in follower_rows], dtype=np.float64)
    X_fol = np.column_stack([sa_all, la_all])
    g1_fol = [f"{r['st']}_{r['t1']}" for r in follower_rows]
    g2_fol = [f"{r['st']}_{r['t2']}" for r in follower_rows]

    direct_reg = {}
    for yname in ["qo", "gal_init", "gal_any", "len_b"]:
        yv = np.array([r[yname] for r in follower_rows], dtype=np.float64)
        direct_reg[yname] = {
            "fe_tail1": _fe_ols_slope_and_t(yv, X_fol, g1_fol),
            "fe_tail2": _fe_ols_slope_and_t(yv, X_fol, g2_fol),
        }

    # Direct surprisal regression (for rows with na > 0)
    sub_s = [r for r in follower_rows if r["y_surp_bi"] is not None]
    y_sb = np.array([r["y_surp_bi"] for r in sub_s], dtype=np.float64)
    X_sb = np.array([[r["sa"], math.log1p(r["na"]), r["la"]] for r in sub_s], dtype=np.float64)
    direct_reg["surprisal_bi_k50"] = {
        "fe_tail1": _fe_ols_slope_and_t(y_sb, X_sb, [f"{r['st']}_{r['t1']}" for r in sub_s]),
        "fe_tail2": _fe_ols_slope_and_t(y_sb, X_sb, [f"{r['st']}_{r['t2']}" for r in sub_s]),
    }

    # 3. Direct non-parametric quartile comparison: Top 25% s_SP (Short_PARA-enriched) vs Bottom 25% s_SP!
    q25, q75 = float(np.percentile(sa_all, 25)), float(np.percentile(sa_all, 75))
    hi = [r for r in follower_rows if r["sa"] >= q75]
    lo = [r for r in follower_rows if r["sa"] <= q25]

    def emp_entropy(words: Sequence[str]) -> float:
        c = Counter(words)
        n = len(words)
        return -sum((v / n) * math.log2(v / n) for v in c.values()) if n > 0 else 0.0

    # Also compute exact H(w_{i+1} | w_i) matched by token count in hi vs lo!
    def cond_ent_per_bin(rows_bin: List[Dict]) -> float:
        by_a = defaultdict(Counter)
        for r in rows_bin:
            by_a[r["a"]][r["b"]] += 1
        tot = len(rows_bin)
        h_cond = 0.0
        for a, ctr in by_a.items():
            na = sum(ctr.values())
            ha = -sum((v / na) * math.log2(v / na) for v in ctr.values())
            h_cond += (na / tot) * ha
        return round(h_cond, 4)

    quartile_comp = {
        "n_hi_q75": len(hi),
        "n_lo_q25": len(lo),
        "qo_rate_hi_vs_lo": [round(float(np.mean([r["qo"] for r in hi])), 4), round(float(np.mean([r["qo"] for r in lo])), 4)],
        "gal_init_rate_hi_vs_lo": [round(float(np.mean([r["gal_init"] for r in hi])), 4), round(float(np.mean([r["gal_init"] for r in lo])), 4)],
        "gal_any_rate_hi_vs_lo": [round(float(np.mean([r["gal_any"] for r in hi])), 4), round(float(np.mean([r["gal_any"] for r in lo])), 4)],
        "len_b_hi_vs_lo": [round(float(np.mean([r["len_b"] for r in hi])), 4), round(float(np.mean([r["len_b"] for r in lo])), 4)],
        "H_b_marginal_hi_vs_lo": [round(emp_entropy([r["b"] for r in hi]), 4), round(emp_entropy([r["b"] for r in lo]), 4)],
        "H_b_given_a_hi_vs_lo": [cond_ent_per_bin(hi), cond_ent_per_bin(lo)],
        "mean_y_jump_hi_vs_lo": [
            round(float(np.mean([r["y_jump"] for r in hi if r["y_jump"] is not None])), 6),
            round(float(np.mean([r["y_jump"] for r in lo if r["y_jump"] is not None])), 6),
        ],
    }

    return {
        "S_clause_fe_tail1": s_clause_t1,
        "S_clause_fe_tail2": s_clause_t2,
        "S_clause_type_perm": {
            "n_perm": n_type_perm,
            "null_mean": round(float(np.mean(perm_bs)), 6) if perm_bs else None,
            "null_p95": round(float(np.percentile(perm_bs, 95)), 6) if perm_bs else None,
            "p_perm": round((ge_tp + 1.0) / (n_type_perm + 1.0), 5) if perm_bs else None,
        },
        "direct_follower_regressions": direct_reg,
        "quartile_hi_vs_lo_comparison": quartile_comp,
    }


def main() -> None:
    t0 = time.time()
    views = P.load_voynich_views(strict_dot=False)
    zl = views["ZL_full"]
    it = views["IT"]

    print("[1/3] Auditing Allen register alignment on ZL_full, ZL_aligned, IT...")
    allen_audit = audit_allen_alignment(views)

    print("[2/3] Auditing M3 variants (Step2 pooled vs intra-hand, dx>350 vs dx>150 vs rel_prefix<0.70) & direct follower tests on Voynich...")
    voynich_m3 = {}
    for vname, bk in [("ZL_full", zl), ("IT", it)]:
        voynich_m3[vname] = {
            "step2_pooled_dx350": compute_m3_variants_and_direct_follower_tests(bk, dx_thresh=350.0, intra_hand_s_sp=False, n_type_perm=300),
            "intra_hand_dx350": compute_m3_variants_and_direct_follower_tests(bk, dx_thresh=350.0, intra_hand_s_sp=True, n_type_perm=300),
            "intra_hand_dx150": compute_m3_variants_and_direct_follower_tests(bk, dx_thresh=150.0, intra_hand_s_sp=True, n_type_perm=300),
            "intra_hand_exog_relpref070": compute_m3_variants_and_direct_follower_tests(bk, use_rel_prefix=True, intra_hand_s_sp=True, n_type_perm=300),
        }

    print("[3/3] Running exact same direct follower tests on simulated Class B, Class A Latin, Class A Italian (5 seeds each)...")
    cal = G.fit_calibration_from_voynich(zl)
    lat = G.load_latin_corpus()
    ita = G.load_italian_corpus()

    sim_m3 = {}
    for aname, bks in [
        ("Class_B", [G.generate_class_b(zl, cal, 10000 + i) for i in range(5)]),
        ("Class_A_Latin", [G.generate_class_a(zl, cal, lat, 20000 + i) for i in range(5)]),
        ("Class_A_Italian", [G.generate_class_a(zl, cal, ita, 20100 + i) for i in range(5)]),
    ]:
        runs = [compute_m3_variants_and_direct_follower_tests(b, dx_thresh=350.0, intra_hand_s_sp=True, n_type_perm=0) for b in bks]
        sim_m3[aname] = {
            "S_clause_t1_mean": round(float(np.mean([r["S_clause_fe_tail1"]["beta"] for r in runs])), 6),
            "S_clause_t2_mean": round(float(np.mean([r["S_clause_fe_tail2"]["beta"] for r in runs])), 6),
            "surprisal_bi_t1_mean": round(float(np.mean([r["direct_follower_regressions"]["surprisal_bi_k50"]["fe_tail1"]["beta"] for r in runs])), 5),
            "surprisal_bi_t1_mean_t": round(float(np.mean([r["direct_follower_regressions"]["surprisal_bi_k50"]["fe_tail1"]["t"] for r in runs])), 2),
            "qo_t1_mean_beta": round(float(np.mean([r["direct_follower_regressions"]["qo"]["fe_tail1"]["beta"] for r in runs])), 5),
            "gal_init_t1_mean_beta": round(float(np.mean([r["direct_follower_regressions"]["gal_init"]["fe_tail1"]["beta"] for r in runs])), 5),
            "len_b_t1_mean_beta": round(float(np.mean([r["direct_follower_regressions"]["len_b"]["fe_tail1"]["beta"] for r in runs])), 5),
        }

    out = {
        "elapsed_sec": round(time.time() - t0, 2),
        "allen_alignment_audit": allen_audit,
        "voynich_m3_audit": voynich_m3,
        "simulated_controls_m3_direct": sim_m3,
    }
    out_path = AUDIT_DIR / "m3_clause_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== ALLEN ALIGNMENT AUDIT ===")
    for vn, ad in allen_audit.items():
        print(f"  {vn:10s} | P0={ad['p0_match_pct']}% PARA={ad['para_end_match_pct']}% | SP350={ad['n_short_para_dx350']} SP150={ad['n_short_para_dx150']} | exact_last={ad['allen_last_word_exact_match_pct']}% lev1={ad['allen_last_word_lev1_match_pct']}%")
        print(f"             | SP350 per 1k mid pairs: {ad['short_para_350_per_1k_mid_pairs']}")

    print("\n=== VOYNICH M3 & DIRECT FOLLOWER TESTS (intra-hand dx>350) ===")
    for vn in ["ZL_full", "IT"]:
        for cfg in ["step2_pooled_dx350", "intra_hand_dx350", "intra_hand_dx150", "intra_hand_exog_relpref070"]:
            d = voynich_m3[vn][cfg]
            sc = d["S_clause_fe_tail1"]
            tp = d["S_clause_type_perm"]
            dr = d["direct_follower_regressions"]
            print(
                f"  {vn:7s} {cfg:26s} | S_cl={sc['beta']:+.6f}(t={sc['t']:+.2f}, p_tp={tp['p_perm']:.4f}) | "
                f"surp={dr['surprisal_bi_k50']['fe_tail1']['beta']:+.4f}(t={dr['surprisal_bi_k50']['fe_tail1']['t']:+.2f}) | "
                f"qo={dr['qo']['fe_tail2']['beta']:+.4f}(t={dr['qo']['fe_tail2']['t']:+.2f}) | "
                f"gal_i={dr['gal_init']['fe_tail2']['beta']:+.4f}(t={dr['gal_init']['fe_tail2']['t']:+.2f}) | "
                f"len={dr['len_b']['fe_tail2']['beta']:+.4f}(t={dr['len_b']['fe_tail2']['t']:+.2f})"
            )

    print("\n=== SIMULATED CONTROLS DIRECT FOLLOWER TESTS (intra-hand dx>350) ===")
    for an, sd in sim_m3.items():
        print(f"  {an:16s} | S_cl_t1={sd['S_clause_t1_mean']:+.6f} | surp={sd['surprisal_bi_t1_mean']:+.4f}(t={sd['surprisal_bi_t1_mean_t']:+.2f}) | qo={sd['qo_t1_mean_beta']:+.4f} | gal_i={sd['gal_init_t1_mean_beta']:+.4f} | len={sd['len_b_t1_mean_beta']:+.4f}")

    print(f"\nDone in {time.time() - t0:.1f}s -> {out_path}")


if __name__ == "__main__":
    main()
