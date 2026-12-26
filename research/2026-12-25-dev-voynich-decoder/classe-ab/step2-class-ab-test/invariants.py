#!/usr/bin/env python3
"""Phase A invariant verification suite (I1, I2, I3, I5, I6, I8).

Strictly computes ONLY the structural invariants I1-I8 needed to prove that
Class B (v8_slots_bifolio) and Class A (slot-encoded Latin/Italian) controls
are realistic non-strawman models. Never computes pre-registered test metrics
M1, M2, or M3.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from typing import Dict, List, Sequence, Tuple

import numpy as np

from parser_clean import Book, get_homogeneous_leaf_strata

# Paleographic S4 segmentation (from 03-word-structure-and-glyphs.md)
S4_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|i{1,3}[nrlm]|eee|ee|[a-z]")
CONTRAST_I_PRE_RE = re.compile(r"^(qo|o)?([ktl][a-z]+)$")


def seg_s0(word: str) -> List[str]:
    return list(word)


def seg_s4(word: str) -> List[str]:
    return S4_RE.findall(word)


def _eval_markov_entropies(
    words: Sequence[str],
    mode: str = "S0",
    max_order: int = 4,
    kn_discount: float = 0.75,
) -> Dict[str, object]:
    """Interleaved 80/20 cross-validated Witten-Bell and Kneser-Ney character entropy."""
    seg_fn = seg_s0 if mode == "S0" else seg_s4
    seqs = [tuple(seg_fn(w)) + ("$",) for w in words if w]
    if len(seqs) < 100:
        return {}

    # Interleaved 5-fold split: test = every 5th word (20%), train = other 80%
    train_seqs = [s for i, s in enumerate(seqs) if i % 5 != 0]
    test_seqs = [s for i, s in enumerate(seqs) if i % 5 == 0]

    # Collect n-gram counts for orders 0..max_order (where order k uses k-char context)
    # ctx_counts[k][ctx] = Counter of next symbol
    ctx_counts: List[Dict[Tuple[str, ...], Counter]] = [
        defaultdict(Counter) for _ in range(max_order + 1)
    ]
    vocab: set = set()
    for seq in train_seqs:
        padded = ("^",) * max_order + seq
        for pos in range(max_order, len(padded)):
            sym = padded[pos]
            vocab.add(sym)
            for k in range(max_order + 1):
                ctx = padded[pos - k : pos]
                ctx_counts[k][ctx][sym] += 1

    v_size = max(1, len(vocab) + 1)
    unigram_tot = sum(ctx_counts[0][()].values())
    # Precompute Kneser-Ney continuation counts for lower orders
    # cont_counts[k][ctx][sym] = number of distinct left histories preceding (ctx, sym)
    kn_cont: List[Dict[Tuple[str, ...], Counter]] = [
        defaultdict(Counter) for _ in range(max_order)
    ]
    for k in range(max_order):
        # Derived from order k+1 contexts
        for ctx_hi, cnt_map in ctx_counts[k + 1].items():
            lower_ctx = ctx_hi[1:]
            for sym in cnt_map:
                kn_cont[k][lower_ctx][sym] += 1

    # Totals & distinct types cache
    wb_totals = [{ctx: sum(c.values()) for ctx, c in d.items()} for d in ctx_counts]
    wb_types = [{ctx: len(c) for ctx, c in d.items()} for d in ctx_counts]
    kn_cont_totals = [{ctx: sum(c.values()) for ctx, c in d.items()} for d in kn_cont]
    kn_cont_types = [{ctx: len(c) for ctx, c in d.items()} for d in kn_cont]

    def p_wb(k: int, ctx: Tuple[str, ...], sym: str) -> float:
        if k == 0:
            c = ctx_counts[0][()].get(sym, 0)
            return (c + 0.5) / (unigram_tot + 0.5 * v_size)
        d_map = ctx_counts[k].get(ctx)
        if not d_map:
            return p_wb(k - 1, ctx[1:], sym)
        tot = wb_totals[k][ctx]
        n_t = wb_types[k][ctx]
        lam = tot / (tot + n_t)
        return lam * (d_map.get(sym, 0) / tot) + (1.0 - lam) * p_wb(k - 1, ctx[1:], sym)

    def p_kn(k: int, ctx: Tuple[str, ...], sym: str, top: bool = True) -> float:
        if k == 0:
            if top:
                c = ctx_counts[0][()].get(sym, 0)
                return (c + 0.5) / (unigram_tot + 0.5 * v_size)
            c_map = kn_cont[0].get(())
            tot = kn_cont_totals[0].get((), 0)
            if not c_map or tot == 0:
                return 1.0 / v_size
            return (c_map.get(sym, 0) + 0.5) / (tot + 0.5 * v_size)
        if top:
            d_map = ctx_counts[k].get(ctx)
            if not d_map:
                return p_kn(k - 1, ctx[1:], sym, top=False)
            tot = wb_totals[k][ctx]
            n_t = wb_types[k][ctx]
            c = d_map.get(sym, 0)
        else:
            d_map = kn_cont[k].get(ctx)
            if not d_map:
                return p_kn(k - 1, ctx[1:], sym, top=False)
            tot = kn_cont_totals[k][ctx]
            n_t = kn_cont_types[k][ctx]
            c = d_map.get(sym, 0)
        p_low = p_kn(k - 1, ctx[1:], sym, top=False)
        return max(c - kn_discount, 0.0) / tot + (kn_discount * n_t / tot) * p_low

    wb_h: Dict[int, float] = {}
    kn_h: Dict[int, float] = {}
    for k in range(1, max_order + 1):
        wb_loss = 0.0
        kn_loss = 0.0
        n_sym = 0
        for seq in test_seqs:
            padded = ("^",) * k + seq
            for pos in range(k, len(padded)):
                ctx = padded[pos - k : pos]
                sym = padded[pos]
                wb_loss -= math.log2(max(p_wb(k, ctx, sym), 1e-12))
                kn_loss -= math.log2(max(p_kn(k, ctx, sym, top=True), 1e-12))
                n_sym += 1
        wb_h[k] = wb_loss / max(1, n_sym)
        kn_h[k] = kn_loss / max(1, n_sym)

    wb_k_star = min(wb_h, key=lambda kk: wb_h[kk])
    return {
        "wb_h": {f"h{k}": round(v, 4) for k, v in wb_h.items()},
        "kn_h": {f"h{k}": round(v, 4) for k, v in kn_h.items()},
        "wb_k_star": wb_k_star,
        "wb_delta_2_3": round(wb_h[3] - wb_h[2], 4),  # >0 means k*=2 wall!
        "kn_gain_2_3": round(kn_h[2] - kn_h[3], 4),   # <=0.013 in Voynich!
    }


def _mi_boundary(pairs: Sequence[Tuple[str, str]]) -> float:
    """Miller-Madow bias-corrected MI(a[-1]; b[0]) in bits."""
    n = len(pairs)
    if n < 20:
        return 0.0
    c_xy = Counter((a[-1], b[0]) for a, b in pairs)
    c_x = Counter(a[-1] for a, _ in pairs)
    c_y = Counter(b[0] for _, b in pairs)
    mi = 0.0
    for (x, y), cnt in c_xy.items():
        pxy = cnt / n
        px = c_x[x] / n
        py = c_y[y] / n
        mi += pxy * math.log2(pxy / (px * py))
    # Miller-Madow correction: (|XY|_obs - |X| - |Y| + 1) / (2 * n * ln 2)
    corr = max(0, len(c_xy) - len(c_x) - len(c_y) + 1) / (2.0 * n * math.log(2.0))
    return mi - corr


def leaf_morph_profile(words: Sequence[str]) -> np.ndarray:
    """8-dimensional morphological style vector matching I8 / M2 control."""
    n = max(1, len(words))
    qo = sum(1 for w in words if w.startswith("qo"))
    o_non_qo = sum(1 for w in words if w.startswith("o"))
    bench = sum(1 for w in words if ("ch" in w or "sh" in w))
    gallows = sum(1 for w in words if any(g in w for g in "ktpf"))
    edy = sum(1 for w in words if w.endswith("edy"))
    dy_non_edy = sum(1 for w in words if w.endswith("dy") and not w.endswith("edy"))
    in_end = sum(1 for w in words if w.endswith("in"))
    olral = sum(1 for w in words if w.endswith(("ol", "or", "al", "ar")))
    return np.array(
        [qo, o_non_qo, bench, gallows, edy, dy_non_edy, in_end, olral],
        dtype=np.float64,
    ) / float(n)


def compute_i8_bifolio_locality(book: Book) -> Dict[str, object]:
    """Compute across-the-fold (d >= 2) stratum-centered Delta TF-IDF and morph_L1."""
    strata = get_homogeneous_leaf_strata(book)
    # Build corpus-wide leaf TF-IDF vectors (all clean words per merged leaf)
    leaf_counts: Dict[str, Counter] = {}
    df: Counter = Counter()
    for lid in book.leaves_order:
        ws = book.leaves[lid].all_words(prose_only=False)
        c = Counter(ws)
        leaf_counts[lid] = c
        for t in c:
            df[t] += 1
    n_leaves = len(book.leaves_order)
    idf = {t: math.log((n_leaves + 1.0) / (cnt + 1.0)) + 1.0 for t, cnt in df.items()}

    tfidf_vecs: Dict[str, Dict[str, float]] = {}
    norms: Dict[str, float] = {}
    morph_vecs: Dict[str, np.ndarray] = {}
    for lid in book.leaves_order:
        c = leaf_counts[lid]
        tot = max(1, sum(c.values()))
        vec = {t: (cnt / tot) * idf[t] for t, cnt in c.items()}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        tfidf_vecs[lid] = vec
        norms[lid] = norm if norm > 0 else 1.0
        morph_vecs[lid] = leaf_morph_profile(book.leaves[lid].all_words(prose_only=False))

    def cos_sim(l1: str, l2: str) -> float:
        v1, v2 = tfidf_vecs[l1], tfidf_vecs[l2]
        if len(v1) > len(v2):
            v1, v2 = v2, v1
        dot = sum(val * v2[k] for k, val in v1.items() if k in v2)
        return dot / (norms[l1] * norms[l2])

    def morph_sim(l1: str, l2: str) -> float:
        return 1.0 - float(np.mean(np.abs(morph_vecs[l1] - morph_vecs[l2])))

    conj_tf_c, nonconj_tf_c = [], []
    conj_m_c, nonconj_m_c = [], []
    panel_res: Dict[str, Dict[str, float]] = {}

    def eval_subset(sub_strata: Dict[Tuple[str, str, str, str], List]) -> Dict[str, float]:
        c_tf, nc_tf, c_m, nc_m = [], [], [], []
        for st, items in sub_strata.items():
            pairs_tf, pairs_m, is_c = [], [], []
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    if abs(items[j].order_idx - items[i].order_idx) < 2:
                        continue
                    l1, l2 = items[i].leaf, items[j].leaf
                    pairs_tf.append(cos_sim(l1, l2))
                    pairs_m.append(morph_sim(l1, l2))
                    is_c.append(items[i].bifolio == items[j].bifolio)
            if not pairs_tf:
                continue
            mu_tf = sum(pairs_tf) / len(pairs_tf)
            mu_m = sum(pairs_m) / len(pairs_m)
            for v_tf, v_m, flag in zip(pairs_tf, pairs_m, is_c):
                if flag:
                    c_tf.append(v_tf - mu_tf)
                    c_m.append(v_m - mu_m)
                else:
                    nc_tf.append(v_tf - mu_tf)
                    nc_m.append(v_m - mu_m)
        return {
            "n_conj_d2": len(c_tf),
            "delta_tfidf": round((sum(c_tf) / len(c_tf) - sum(nc_tf) / len(nc_tf)) if c_tf and nc_tf else 0.0, 4),
            "delta_morph_L1": round((sum(c_m) / len(c_m) - sum(nc_m) / len(nc_m)) if c_m and nc_m else 0.0, 4),
        }

    global_res = eval_subset(strata)
    herbal_a = {st: items for st, items in strata.items() if st[0] in "ABCDEFG" and st[1] == "1" and st[2] == "A"}
    quire_m = {st: items for st, items in strata.items() if st[0] == "M"}
    quire_t = {st: items for st, items in strata.items() if st[0] == "T"}
    panel_res["global_11_strata"] = global_res
    panel_res["herbal_A"] = eval_subset(herbal_a)
    panel_res["quire_M"] = eval_subset(quire_m)
    panel_res["quire_T"] = eval_subset(quire_t)
    return panel_res


def compute_phase_a_invariants(book: Book, fast_mode: bool = False) -> Dict[str, object]:
    """Compute structural invariants I1, I2, I3, I5, I6, I8 on a Book."""
    prose_b = book.prose_loci(lang="B")
    prose_a = book.prose_loci(lang="A")
    words_b = [w for l in prose_b for w in l.clean_words()]
    words_a = [w for l in prose_a for w in l.clean_words()]

    # --- I1: Markov wall (S0 and S4 on Currier B prose; matched N=8500 if available) ---
    sub_b = words_b[:8500] if len(words_b) >= 8500 else words_b
    i1 = {
        "S0_B_8500": _eval_markov_entropies(sub_b, mode="S0", max_order=4),
        "S4_B_8500": _eval_markov_entropies(sub_b, mode="S4", max_order=4),
    }
    if not fast_mode:
        i1["S0_B_full"] = _eval_markov_entropies(words_b, mode="S0", max_order=4)

    # --- I2: Length under-dispersion (Fano) & intra-folio r(words_per_line, mean_len) ---
    lens_b_s0 = np.array([len(w) for w in words_b], dtype=np.float64)
    lens_b_s4 = np.array([len(seg_s4(w)) for w in words_b], dtype=np.float64)
    lens_a_s0 = np.array([len(w) for w in words_a], dtype=np.float64)

    by_page_pts: Dict[str, List[Tuple[float, float]]] = defaultdict(list)
    for l in prose_b:
        if not l.is_p0 or l.is_continuation or l.is_para_end:
            continue
        ws = l.clean_words()
        if len(ws) >= 3:
            by_page_pts[l.page].append((float(len(ws)), float(np.mean([len(w) for w in ws]))))
    xs, ys = [], []
    for pts in by_page_pts.values():
        if len(pts) < 4:
            continue
        mx = np.mean([p[0] for p in pts])
        my = np.mean([p[1] for p in pts])
        for x, y in pts:
            xs.append(x - mx)
            ys.append(y - my)
    r_within = float(np.corrcoef(xs, ys)[0, 1]) if len(xs) > 10 and np.std(xs) > 0 and np.std(ys) > 0 else 0.0

    i2 = {
        "B_S0_mean": round(float(np.mean(lens_b_s0)), 3),
        "B_S0_std": round(float(np.std(lens_b_s0)), 3),
        "B_S0_fano": round(float(np.var(lens_b_s0) / max(1e-9, np.mean(lens_b_s0))), 4),
        "B_S4_mean": round(float(np.mean(lens_b_s4)), 3),
        "B_S4_fano": round(float(np.var(lens_b_s4) / max(1e-9, np.mean(lens_b_s4))), 4),
        "A_S0_mean": round(float(np.mean(lens_a_s0)), 3) if len(lens_a_s0) else 0.0,
        "A_S0_fano": round(float(np.var(lens_a_s0) / max(1e-9, np.mean(lens_a_s0))), 4) if len(lens_a_s0) else 0.0,
        "B_r_within_folio": round(r_within, 4),
    }

    # --- I3: Inter-space sandhi coupling ---
    within_pairs_b = [p for l in prose_b for p in l.contiguous_pairs()]
    # Across line-break pairs (wrap end -> next line first word on same page)
    linebreak_pairs_b: List[Tuple[str, str]] = []
    by_page_p0: Dict[str, List] = defaultdict(list)
    for l in prose_b:
        if l.is_p0:
            by_page_p0[l.page].append(l)
    for ploci in by_page_p0.values():
        for idx in range(len(ploci) - 1):
            if ploci[idx].is_wrap:
                lw = ploci[idx].last_word()
                fw = ploci[idx + 1].first_word()
                if lw and fw:
                    linebreak_pairs_b.append((lw, fw))

    after_y = [b for a, b in within_pairs_b if a.endswith("y")]
    after_rlns = [b for a, b in within_pairs_b if a[-1] in "rlns"]
    p_qo_after_y = sum(b.startswith("qo") for b in after_y) / max(1, len(after_y))
    p_qo_after_rlns = sum(b.startswith("qo") for b in after_rlns) / max(1, len(after_rlns))

    # Round 7 Contrast I: given next matches ^(qo|o)?([ktl][a-z]+)$, P(has qo/o prefix | prev -n) vs P(... | prev -l, != 'ol')
    ci_n_tot = ci_n_pref = ci_l_tot = ci_l_pref = 0
    for a, b in within_pairs_b:
        if a[-1] not in ("n", "l") or a == "ol":
            continue
        m = CONTRAST_I_PRE_RE.match(b)
        if not m:
            continue
        has_pref = m.group(1) is not None
        if a[-1] == "n":
            ci_n_tot += 1
            ci_n_pref += int(has_pref)
        else:
            ci_l_tot += 1
            ci_l_pref += int(has_pref)
    p_pref_n = ci_n_pref / max(1, ci_n_tot)
    p_pref_l = ci_l_pref / max(1, ci_l_tot)

    i3 = {
        "MI_within_line_B": round(_mi_boundary(within_pairs_b), 4),
        "MI_across_linebreak_B": round(_mi_boundary(linebreak_pairs_b), 4),
        "P_qo_after_y": round(p_qo_after_y, 4),
        "P_qo_after_rlns": round(p_qo_after_rlns, 4),
        "delta_qo_sandhi_pp": round(100.0 * (p_qo_after_y - p_qo_after_rlns), 2),
        "contrast_I_P_pref_after_n": round(p_pref_n, 4),
        "contrast_I_P_pref_after_l_no_ol": round(p_pref_l, 4),
        "contrast_I_delta_pp": round(100.0 * (p_pref_n - p_pref_l), 2),
    }

    # --- I5: Obstacle <-> and right-margin calligraphic layer ---
    after_draw_b: List[str] = []
    before_draw_b: List[str] = []
    line_init_b: List[str] = []
    margin_wrap_b: List[str] = []
    margin_para_b: List[str] = []
    mid_line_b: List[str] = []
    short_para_b: List[str] = []

    for l in prose_b:
        if not l.is_p0:
            continue
        if len(l.segments) >= 2 and l.has_draw_break:
            for s_idx in range(len(l.segments) - 1):
                if l.segments[s_idx] and l.segments[s_idx][-1]:
                    before_draw_b.append(l.segments[s_idx][-1])
                if l.segments[s_idx + 1] and l.segments[s_idx + 1][0]:
                    after_draw_b.append(l.segments[s_idx + 1][0])
        ws = l.clean_words()
        if len(ws) >= 2:
            if not l.is_continuation and l.first_word():
                line_init_b.append(l.first_word())
            lw = l.last_word()
            if lw:
                if l.is_margin_wrap:
                    margin_wrap_b.append(lw)
                if l.is_margin_para:
                    margin_para_b.append(lw)
                if l.is_short_para:
                    short_para_b.append(lw)
            # MID_LINE interior words
            flat = [w for seg in l.segments for w in seg]
            for idx_w in range(1, len(flat) - 1):
                if flat[idx_w] is not None:
                    mid_line_b.append(flat[idx_w])

    def _edy_ratio(ws: Sequence[str]) -> float:
        edy = sum(w.endswith("edy") for w in ws)
        dy = sum(w.endswith("dy") for w in ws)
        return round(edy / max(1, dy), 4)

    def _mg_rate(ws: Sequence[str]) -> float:
        return round(sum(w.endswith(("m", "g")) for w in ws) / max(1, len(ws)), 4)

    def _mn_ratio(ws: Sequence[str]) -> float:
        m = sum(w.endswith("m") for w in ws)
        n = sum(w.endswith("n") for w in ws)
        return round(m / max(1, m + n), 4)

    i5 = {
        "n_after_draw": len(after_draw_b),
        "after_draw_dys": round(sum(w[0] in "dys" for w in after_draw_b) / max(1, len(after_draw_b)), 4),
        "after_draw_qo": round(sum(w.startswith("qo") for w in after_draw_b) / max(1, len(after_draw_b)), 4),
        "after_draw_kt": round(sum(w[0] in "kt" for w in after_draw_b) / max(1, len(after_draw_b)), 4),
        "after_draw_pf": round(sum(w[0] in "pf" for w in after_draw_b) / max(1, len(after_draw_b)), 4),
        "line_init_kt": round(sum(w[0] in "kt" for w in line_init_b) / max(1, len(line_init_b)), 4),
        "line_init_pf": round(sum(w[0] in "pf" for w in line_init_b) / max(1, len(line_init_b)), 4),
        "before_draw_edy_ratio": _edy_ratio(before_draw_b),
        "before_draw_mg": _mg_rate(before_draw_b),
        "margin_wrap_mg": _mg_rate(margin_wrap_b),
        "margin_wrap_m_over_mn": _mn_ratio(margin_wrap_b),
        "margin_wrap_edy_ratio": _edy_ratio(margin_wrap_b),
        "margin_wrap_len": round(float(np.mean([len(w) for w in margin_wrap_b])) if margin_wrap_b else 0.0, 3),
        "margin_para_mg": _mg_rate(margin_para_b),
        "margin_para_len": round(float(np.mean([len(w) for w in margin_para_b])) if margin_para_b else 0.0, 3),
        "mid_line_edy_ratio": _edy_ratio(mid_line_b),
        "mid_line_mg": _mg_rate(mid_line_b),
    }

    # --- I6: Non-margin Short_PARA closure ---
    sp_len = float(np.mean([len(w) for w in short_para_b])) if short_para_b else 0.0
    mid_len = float(np.mean([len(w) for w in mid_line_b])) if mid_line_b else 0.0
    i6 = {
        "n_short_para": len(short_para_b),
        "short_para_len": round(sp_len, 3),
        "mid_line_len": round(mid_len, 3),
        "delta_len": round(sp_len - mid_len, 3),
        "short_para_le2": round(sum(len(w) <= 2 for w in short_para_b) / max(1, len(short_para_b)), 4),
        "mid_line_le2": round(sum(len(w) <= 2 for w in mid_line_b) / max(1, len(mid_line_b)), 4),
        "short_para_qo": round(sum(w.startswith("qo") for w in short_para_b) / max(1, len(short_para_b)), 4),
        "mid_line_qo": round(sum(w.startswith("qo") for w in mid_line_b) / max(1, len(mid_line_b)), 4),
        "short_para_mg": _mg_rate(short_para_b),
    }

    # --- I8: Across-the-fold bifolio locality (global TF-IDF & morph_L1) ---
    i8 = compute_i8_bifolio_locality(book)

    return {
        "book": book.name,
        "I1": i1,
        "I2": i2,
        "I3": i3,
        "I5": i5,
        "I6": i6,
        "I8": i8,
    }


if __name__ == "__main__":
    from parser_clean import load_voynich_views

    views = load_voynich_views()
    inv = compute_phase_a_invariants(views["ZL_full"], fast_mode=False)
    print(json.dumps(inv, indent=2, sort_keys=True))
