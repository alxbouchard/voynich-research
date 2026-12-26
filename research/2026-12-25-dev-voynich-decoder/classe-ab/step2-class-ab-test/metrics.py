#!/usr/bin/env python3
"""Pre-registered orthogonal metrics M1 (G_lex), M2 (R_conj), M3 (S_clause).

All three metrics enforce:
- Strict even/odd bifolio split (zero conjugate-leaf or recto/verso leakage).
- Zero bigram bridging across <->, <~>, unreadable tokens, or line ends.
- Homogeneous (L, H) stratification (for M1 & M3) and (Q, H, L, I) stratification (for M2).
- Exact Levenshtein filtering/lemmatization and exact boundary-sandhi / morph_L1 controls.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from invariants import leaf_morph_profile
from parser_clean import Book, LeafRecord, Locus, get_homogeneous_leaf_strata


# ---------------------------------------------------------------------------
# Fast exact Levenshtein utilities
# ---------------------------------------------------------------------------

def levenshtein_le2(a: str, b: str) -> bool:
    """Return True iff Levenshtein edit distance(a, b) <= 2 (exact, fast)."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 2:
        return False
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    if la == 0:
        return lb <= 2
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        ca = a[i - 1]
        cur = [3] * (lb + 1)
        if i <= 2:
            cur[0] = i
        j_lo = max(1, i - 2)
        j_hi = min(lb, i + 2)
        row_min = 3
        for j in range(j_lo, j_hi + 1):
            cost = 0 if ca == b[j - 1] else 1
            v = prev[j - 1] + cost
            v_ins = cur[j - 1] + 1
            v_del = prev[j] + 1
            if v_ins < v:
                v = v_ins
            if v_del < v:
                v = v_del
            cur[j] = v
            if v < row_min:
                row_min = v
        if row_min > 2:
            return False
        prev = cur
    return prev[lb] <= 2


def levenshtein_le1(a: str, b: str) -> bool:
    """Return True iff Levenshtein edit distance(a, b) <= 1 (exact, O(n))."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    diff = la - lb
    if diff > 1 or diff < -1:
        return False
    if diff == 0:
        mism = 0
        for ca, cb in zip(a, b):
            if ca != cb:
                mism += 1
                if mism > 1:
                    return False
        return True
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    i = j = 0
    skipped = False
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            if skipped:
                return False
            skipped = True
            j += 1
    return True


def build_graphical_lemma_map(word_counts: Counter) -> Dict[str, str]:
    """Non-chaining frequency-seeded star clustering at Levenshtein <= 1.

    Uses exact SymSpell 1-deletion key indexing + exact `levenshtein_le1` verification
    so there is ZERO chaining and O(V * L) runtime.
    """
    ordered = sorted(word_counts.keys(), key=lambda w: (-word_counts[w], w))
    del_index: Dict[str, List[Tuple[int, str]]] = defaultdict(list)
    lemma_map: Dict[str, str] = {}

    for rank, w in enumerate(ordered):
        if len(w) <= 2:
            lemma_map[w] = w
            continue
        keys = [w] + [w[:k] + w[k + 1 :] for k in range(len(w))]
        best_rank = None
        best_head = None
        seen_heads = set()
        for key in keys:
            cands = del_index.get(key)
            if not cands:
                continue
            for h_rank, h_word in cands:
                if best_rank is not None and h_rank >= best_rank:
                    continue
                if h_word in seen_heads:
                    continue
                seen_heads.add(h_word)
                if levenshtein_le1(w, h_word):
                    best_rank = h_rank
                    best_head = h_word
        if best_head is not None:
            lemma_map[w] = best_head
        else:
            lemma_map[w] = w
            for key in keys:
                del_index[key].append((rank, w))

    return lemma_map


# ---------------------------------------------------------------------------
# M1 (G_lex): Out-of-sample Dirichlet lexical bigram gain (even/odd bifolios)
# ---------------------------------------------------------------------------

def _onset_class_ext(w: str) -> str:
    """Extended onset class neutralizing qo-/o- sandhi AND R7 Contrast I (qo|o)?[ktl]."""
    if w.startswith("qo"):
        if len(w) >= 3 and w[2] in "ktl":
            return "qo_ktl"
        return "qo"
    if w.startswith("o"):
        if len(w) >= 2 and w[1] in "ktl":
            return "o_ktl"
        return "o"
    if w[0] in "ktl":
        return "ktl"
    return w[0]


def _dirichlet_bigram_fold(
    train_pairs: Sequence[Tuple[str, str]],
    test_pairs: Sequence[Tuple[str, str]],
    kappa: float = 1000.0,
    alpha_u: float = 0.5,
    beta_bnd: float = 5.0,
    mode: str = "bnd1",
) -> Tuple[float, int]:
    """Compute properly normalized out-of-sample Dirichlet bigram gain (bits/word).

    Modes:
    - 'bnd1': exact boundary baseline P_base(b | a) = P(b[0] | a[-1]) * P(b | b[0])  [PRIMARY M1]
    - 'bnd_ext': extended onset baseline neutralizing qo-/o- AND Contrast I (qo|o)?[ktl]
    - 'unigram': plain unigram baseline P_base(b | a) = P_u(b) [diagnostic]
    """
    if not train_pairs or not test_pairs:
        return 0.0, 0

    c_bi: Dict[str, Counter] = defaultdict(Counter)
    c_a: Counter = Counter()
    c_b: Counter = Counter()

    if mode == "unigram":
        for a, b in train_pairs:
            c_bi[a][b] += 1
            c_a[a] += 1
            c_b[b] += 1
        n_tr = len(train_pairs)
        v_b = len(c_b) + 1
        denom_u = n_tr + alpha_u * v_b

        total_gain = 0.0
        for a, b in test_pairs:
            na = c_a.get(a, 0)
            if na > 0:
                p_base = (c_b.get(b, 0) + alpha_u) / denom_u
                cab = c_bi[a].get(b, 0)
                p_bi = (cab + kappa * p_base) / (na + kappa)
                total_gain += math.log2(p_bi / p_base)
        return total_gain, len(test_pairs)

    cls_fn = (lambda w: w[0]) if mode == "bnd1" else _onset_class_ext
    c_cls: Counter = Counter()
    c_bnd: Dict[str, Counter] = defaultdict(Counter)
    c_tail: Counter = Counter()
    vocab_by_cls: Dict[str, set] = defaultdict(set)

    for a, b in train_pairs:
        c_bi[a][b] += 1
        c_a[a] += 1
        c_b[b] += 1
        t = a[-1]
        cl = cls_fn(b)
        c_cls[cl] += 1
        c_bnd[t][cl] += 1
        c_tail[t] += 1
        vocab_by_cls[cl].add(b)

    n_tr = len(train_pairs)
    all_classes = set(c_cls.keys())
    n_cls_tot = len(all_classes) + 1
    p_cls_marg = {cl: (cnt + 0.5) / (n_tr + 0.5 * n_cls_tot) for cl, cnt in c_cls.items()}
    p_cls_unk = 0.5 / (n_tr + 0.5 * n_cls_tot)
    denom_by_cls = {cl: c_cls[cl] + alpha_u * (len(vocab_by_cls[cl]) + 1) for cl in all_classes}

    total_gain = 0.0
    for a, b in test_pairs:
        na = c_a.get(a, 0)
        if na == 0:
            continue
        t = a[-1]
        cl = cls_fn(b)
        p_cl_m = p_cls_marg.get(cl, p_cls_unk)
        nt = c_tail.get(t, 0)
        p_cl_given_t = (c_bnd[t].get(cl, 0) + beta_bnd * p_cl_m) / (nt + beta_bnd) if nt > 0 else p_cl_m
        if cl in denom_by_cls:
            p_b_given_cl = (c_b.get(b, 0) + alpha_u) / denom_by_cls[cl]
        else:
            p_b_given_cl = 1.0
        p_base = max(p_cl_given_t * p_b_given_cl, 1e-12)
        cab = c_bi[a].get(b, 0)
        p_bi = (cab + kappa * p_base) / (na + kappa)
        total_gain += math.log2(p_bi / p_base)

    return total_gain, len(test_pairs)


def compute_m1_g_lex(
    book: Book,
    kappa: float = 1000.0,
    compute_diagnostics: bool = True,
) -> Dict[str, object]:
    """Compute M1 (G_lex) in strict even/odd bifolio split, stratified by (L, H).

    Excludes all pairs with Levenshtein(a, b) <= 2 from both train and test.
    """
    pairs_by_lh_split: Dict[Tuple[str, str], Dict[int, List[Tuple[str, str]]]] = defaultdict(
        lambda: {0: [], 1: []}
    )
    pairs_by_lh_split_all_lev: Dict[Tuple[str, str], Dict[int, List[Tuple[str, str]]]] = defaultdict(
        lambda: {0: [], 1: []}
    )
    n_excluded_lev2 = 0
    n_total_raw = 0

    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        sp = loc.bifolio_split
        lh = (loc.lang, loc.hand)
        for a, b in loc.contiguous_pairs():
            n_total_raw += 1
            pairs_by_lh_split_all_lev[lh][sp].append((a, b))
            if levenshtein_le2(a, b):
                n_excluded_lev2 += 1
                continue
            pairs_by_lh_split[lh][sp].append((a, b))

    def eval_strata(strata_keys: Sequence[Tuple[str, str]], mode: str, use_filtered: bool = True, k_val: float = kappa) -> Tuple[float, int]:
        src = pairs_by_lh_split if use_filtered else pairs_by_lh_split_all_lev
        tot_g = 0.0
        tot_n = 0
        for lh in strata_keys:
            p0 = src[lh][0]
            p1 = src[lh][1]
            if len(p0) < 80 or len(p1) < 80:
                continue
            g01, n01 = _dirichlet_bigram_fold(p0, p1, kappa=k_val, mode=mode)
            g10, n10 = _dirichlet_bigram_fold(p1, p0, kappa=k_val, mode=mode)
            tot_g += g01 + g10
            tot_n += n01 + n10
        return (tot_g / tot_n if tot_n > 0 else 0.0), tot_n

    all_lh = sorted(pairs_by_lh_split.keys())
    b_lh = [lh for lh in all_lh if lh[0] == "B"]
    a_lh = [lh for lh in all_lh if lh[0] == "A"]

    g_all_strat, n_all = eval_strata(all_lh, mode="bnd1", use_filtered=True)
    g_b_strat, n_b = eval_strata(b_lh, mode="bnd1", use_filtered=True)
    g_a_strat, n_a = eval_strata(a_lh, mode="bnd1", use_filtered=True)

    res: Dict[str, object] = {
        "G_lex": round(g_all_strat, 6),          # Primary M1 scalar: all prose stratified by (L, H), k=1000
        "G_lex_B_strat": round(g_b_strat, 6),    # Currier B stratified by Hand
        "G_lex_A_strat": round(g_a_strat, 6),    # Currier A (H1)
        "kappa": kappa,
        "n_pairs_all": n_all,
        "n_pairs_B": n_b,
        "n_pairs_A": n_a,
        "n_raw_pairs": n_total_raw,
        "n_excluded_lev2": n_excluded_lev2,
        "frac_excluded_lev2": round(n_excluded_lev2 / max(1, n_total_raw), 4),
    }

    if compute_diagnostics:
        g_ext_all, _ = eval_strata(all_lh, mode="bnd_ext", use_filtered=True)
        g_ext_b, _ = eval_strata(b_lh, mode="bnd_ext", use_filtered=True)
        g_k500, _ = eval_strata(all_lh, mode="bnd1", use_filtered=True, k_val=500.0)
        g_k2000, _ = eval_strata(all_lh, mode="bnd1", use_filtered=True, k_val=2000.0)
        g_uni_b_filt, _ = eval_strata(b_lh, mode="unigram", use_filtered=True)
        g_uni_b_raw, _ = eval_strata(b_lh, mode="unigram", use_filtered=False)
        # Pooled Currier B unigram raw (for diagnostic comparison to 06-critical-synthesis +0.0476)
        b_pool_0 = [p for lh in b_lh for p in pairs_by_lh_split_all_lev[lh][0]]
        b_pool_1 = [p for lh in b_lh for p in pairs_by_lh_split_all_lev[lh][1]]
        gp01, np01 = _dirichlet_bigram_fold(b_pool_0, b_pool_1, kappa=kappa, mode="unigram")
        gp10, np10 = _dirichlet_bigram_fold(b_pool_1, b_pool_0, kappa=kappa, mode="unigram")
        g_b_pool_raw = (gp01 + gp10) / max(1, np01 + np10)

        per_stratum = {}
        for lh in all_lh:
            gv, nv = eval_strata([lh], mode="bnd1", use_filtered=True)
            if nv > 0:
                per_stratum[f"{lh[0]}_H{lh[1]}"] = {"G_lex": round(gv, 6), "n_pairs": nv}

        res["G_lex_ext"] = round(g_ext_all, 6)
        res["G_lex_ext_B"] = round(g_ext_b, 6)
        res["G_lex_k500"] = round(g_k500, 6)
        res["G_lex_k2000"] = round(g_k2000, 6)
        res["G_lex_unigram_B_filt"] = round(g_uni_b_filt, 6)
        res["G_lex_unigram_B_raw"] = round(g_uni_b_raw, 6)
        res["G_lex_unigram_B_pooled_raw"] = round(g_b_pool_raw, 6)
        res["per_stratum"] = per_stratum

    return res


# ---------------------------------------------------------------------------
# M2 (R_conj): Rare conjugate-leaf graphical lemmas (d >= 2, Lev<=1, morph_L1)
# ---------------------------------------------------------------------------

def _fe_ols_conj_effect(
    y: np.ndarray,
    morph_dist: np.ndarray,
    stratum_ids: np.ndarray,
    is_conj: np.ndarray,
) -> float:
    """Exact fixed-effects OLS coefficient of `is_conj` controlling stratum FE + morph_dist."""
    n = len(y)
    if n < 4 or np.sum(is_conj) == 0 or np.sum(is_conj) == n:
        return 0.0
    yc = np.empty(n, dtype=np.float64)
    mc = np.empty(n, dtype=np.float64)
    cc = np.empty(n, dtype=np.float64)
    for sid in np.unique(stratum_ids):
        mask = stratum_ids == sid
        yc[mask] = y[mask] - np.mean(y[mask])
        mc[mask] = morph_dist[mask] - np.mean(morph_dist[mask])
        cc[mask] = is_conj[mask] - np.mean(is_conj[mask])

    s_cc = float(np.dot(cc, cc))
    s_mm = float(np.dot(mc, mc))
    s_cm = float(np.dot(cc, mc))
    s_cy = float(np.dot(cc, yc))
    s_my = float(np.dot(mc, yc))
    det = s_cc * s_mm - s_cm * s_cm
    if abs(det) < 1e-14:
        return (s_cy / s_cc) if s_cc > 1e-14 else 0.0
    return float((s_mm * s_cy - s_cm * s_my) / det)


def _stratum_centered_diff(y: np.ndarray, stratum_ids: np.ndarray, is_conj: np.ndarray) -> float:
    c_vals, nc_vals = [], []
    for sid in np.unique(stratum_ids):
        mask = stratum_ids == sid
        mu = float(np.mean(y[mask]))
        for v, fl in zip(y[mask], is_conj[mask]):
            if fl > 0.5:
                c_vals.append(v - mu)
            else:
                nc_vals.append(v - mu)
    if not c_vals or not nc_vals:
        return 0.0
    return float(np.mean(c_vals) - np.mean(nc_vals))


def _eval_m2_panel(
    panel_strata: Dict[Tuple[str, str, str, str], List[LeafRecord]],
    cos_matrix: Dict[Tuple[str, str], float],
    morph_dist_matrix: Dict[Tuple[str, str], float],
    n_perm: int = 0,
    perm_seed: int = 42,
) -> Dict[str, object]:
    stratum_list = sorted(panel_strata.keys())
    pair_y: List[float] = []
    pair_m: List[float] = []
    pair_s: List[int] = []
    pair_c: List[float] = []
    stratum_leaves_b: List[List[str]] = []
    stratum_pair_idx: List[List[Tuple[int, int]]] = []

    for s_idx, st in enumerate(stratum_list):
        items = panel_strata[st]
        bs = [lr.bifolio for lr in items]
        stratum_leaves_b.append(bs)
        spairs: List[Tuple[int, int]] = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if abs(items[j].order_idx - items[i].order_idx) < 2:
                    continue
                l1, l2 = items[i].leaf, items[j].leaf
                key = (l1, l2) if l1 < l2 else (l2, l1)
                pair_y.append(cos_matrix[key])
                pair_m.append(morph_dist_matrix[key])
                pair_s.append(s_idx)
                pair_c.append(1.0 if bs[i] == bs[j] else 0.0)
                spairs.append((i, j))
        stratum_pair_idx.append(spairs)

    y_arr = np.array(pair_y, dtype=np.float64)
    m_arr = np.array(pair_m, dtype=np.float64)
    s_arr = np.array(pair_s, dtype=np.int32)
    c_arr = np.array(pair_c, dtype=np.float64)

    n_conj = int(np.sum(c_arr > 0.5))
    n_nonconj = int(np.sum(c_arr <= 0.5))
    if n_conj == 0 or n_nonconj == 0:
        return {"R_conj": 0.0, "R_conj_unadj": 0.0, "n_conj_d2": n_conj, "n_nonconj_d2": n_nonconj}

    obs_r = _fe_ols_conj_effect(y_arr, m_arr, s_arr, c_arr)
    obs_unadj = _stratum_centered_diff(y_arr, s_arr, c_arr)

    out: Dict[str, object] = {
        "R_conj": round(obs_r, 6),
        "R_conj_unadj": round(obs_unadj, 6),
        "n_conj_d2": n_conj,
        "n_nonconj_d2": n_nonconj,
    }

    if n_perm > 0:
        n_tot = len(y_arr)
        yc = np.empty(n_tot, dtype=np.float64)
        mc = np.empty(n_tot, dtype=np.float64)
        s_masks = []
        for s_idx in range(len(stratum_list)):
            mask = s_arr == s_idx
            if np.any(mask):
                yc[mask] = y_arr[mask] - np.mean(y_arr[mask])
                mc[mask] = m_arr[mask] - np.mean(m_arr[mask])
                s_masks.append((s_idx, mask))
        s_mm = float(np.dot(mc, mc))
        s_my = float(np.dot(mc, yc))

        rng = np.random.default_rng(perm_seed)
        ge_count = 0
        ge_unadj = 0
        perm_vals = np.empty(n_perm, dtype=np.float64)

        for p_i in range(n_perm):
            cp = np.empty(n_tot, dtype=np.float64)
            offset = 0
            for s_idx, spairs in enumerate(stratum_pair_idx):
                if not spairs:
                    continue
                bs = stratum_leaves_b[s_idx]
                perm_b = [bs[k] for k in rng.permutation(len(bs))]
                k_len = len(spairs)
                for q, (ii, jj) in enumerate(spairs):
                    cp[offset + q] = 1.0 if perm_b[ii] == perm_b[jj] else 0.0
                offset += k_len
            cc = np.empty(n_tot, dtype=np.float64)
            for _, mask in s_masks:
                cc[mask] = cp[mask] - np.mean(cp[mask])
            s_cc = float(np.dot(cc, cc))
            s_cm = float(np.dot(cc, mc))
            s_cy = float(np.dot(cc, yc))
            det = s_cc * s_mm - s_cm * s_cm
            b_p = (s_mm * s_cy - s_cm * s_my) / det if abs(det) > 1e-14 else ((s_cy / s_cc) if s_cc > 1e-14 else 0.0)
            perm_vals[p_i] = b_p
            if b_p >= obs_r - 1e-12:
                ge_count += 1
            u_p = (s_cy / s_cc) if s_cc > 1e-14 else 0.0
            if u_p >= obs_unadj - 1e-12:
                ge_unadj += 1

        out["p_perm"] = round((ge_count + 1.0) / (n_perm + 1.0), 6)
        out["p_perm_unadj"] = round((ge_unadj + 1.0) / (n_perm + 1.0), 6)
        out["perm_null_mean"] = round(float(np.mean(perm_vals)), 6)
        out["perm_null_p95"] = round(float(np.percentile(perm_vals, 95)), 6)

    return out


def compute_fros_cross_hand_m2(
    book: Book,
    n_perm: int = 5000,
    perm_seed: int = 20261225,
) -> Optional[Dict[str, object]]:
    """Cross-hand M2 test: fRos (H4) vs reverse sheet f85-86 (H2) in ZL_full."""
    if "fRos" not in book.page_meta:
        return None

    page_words: Dict[str, List[str]] = defaultdict(list)
    for loc in book.loci:
        page_words[loc.page].extend(loc.clean_words())

    all_counts = Counter(w for ws in page_words.values() for w in ws)
    lmap = build_graphical_lemma_map(all_counts)

    page_lemmas: Dict[str, Counter] = {}
    df_pages: Counter = Counter()
    morph_pages: Dict[str, np.ndarray] = {}
    for pid in book.pages_order:
        ws = page_words.get(pid, [])
        lc = Counter(lmap[w] for w in ws)
        page_lemmas[pid] = lc
        for t in lc:
            df_pages[t] += 1
        morph_pages[pid] = leaf_morph_profile(ws)

    n_pages = len(book.pages_order)
    fros_morph = morph_pages["fRos"]
    reverse_set = {p for p in book.pages_order if p.startswith(("f85", "f86"))}
    other_pages = [p for p in book.pages_order if p != "fRos" and len(page_words.get(p, [])) >= 10]
    other_b_pages = [p for p in other_pages if book.page_meta[p].get("L") == "B"]

    results = {}
    for df_max in (4, 6):
        rare_set = {t for t, c in df_pages.items() if 2 <= c <= df_max}
        idf = {t: math.log((n_pages + 1.0) / (df_pages[t] + 1.0)) + 1.0 for t in rare_set}
        vecs: Dict[str, Dict[str, float]] = {}
        norms: Dict[str, float] = {}
        for pid in book.pages_order:
            v = {t: cnt * idf[t] for t, cnt in page_lemmas[pid].items() if t in rare_set}
            vecs[pid] = v
            norms[pid] = math.sqrt(sum(x * x for x in v.values())) or 1.0

        vf = vecs["fRos"]
        nf = norms["fRos"]

        def eval_pool(pool: List[str], tag: str) -> Dict[str, object]:
            y = np.array(
                [
                    sum(val * vecs[p][k] for k, val in vf.items() if k in vecs[p]) / (nf * norms[p])
                    for p in pool
                ],
                dtype=np.float64,
            )
            m = np.array(
                [float(np.mean(np.abs(fros_morph - morph_pages[p]))) for p in pool],
                dtype=np.float64,
            )
            c = np.array([1.0 if p in reverse_set else 0.0 for p in pool], dtype=np.float64)
            s = np.zeros(len(pool), dtype=np.int32)
            obs_r = _fe_ols_conj_effect(y, m, s, c)
            obs_mean_rev = float(np.mean(y[c > 0.5])) if np.any(c > 0.5) else 0.0
            obs_mean_oth = float(np.mean(y[c <= 0.5])) if np.any(c <= 0.5) else 0.0
            rev_lemmas = set().union(*(set(vecs[p].keys()) for p in pool if p in reverse_set))
            shared_rare = sorted(set(vf.keys()) & rev_lemmas)

            rng = np.random.default_rng(perm_seed + df_max + (0 if tag == "all" else 100))
            yc = y - np.mean(y)
            mc = m - np.mean(m)
            s_mm = float(np.dot(mc, mc))
            s_my = float(np.dot(mc, yc))
            ge = 0
            for _ in range(n_perm):
                cp = rng.permutation(c)
                cc = cp - np.mean(cp)
                s_cc = float(np.dot(cc, cc))
                s_cm = float(np.dot(cc, mc))
                s_cy = float(np.dot(cc, yc))
                det = s_cc * s_mm - s_cm * s_cm
                bp = (s_mm * s_cy - s_cm * s_my) / det if abs(det) > 1e-14 else (s_cy / s_cc)
                if bp >= obs_r - 1e-12:
                    ge += 1
            return {
                "n_reverse": int(np.sum(c > 0.5)),
                "n_other": int(np.sum(c <= 0.5)),
                "mean_cos_reverse": round(obs_mean_rev, 5),
                "mean_cos_other": round(obs_mean_oth, 5),
                "R_fRos_morph_ctrl": round(obs_r, 5),
                "p_perm": round((ge + 1.0) / (n_perm + 1.0), 6),
                "n_shared_rare_lemmas": len(shared_rare),
                "shared_rare_lemmas_sample": shared_rare[:15],
            }

        results[f"df_2_to_{df_max}_all_pages"] = eval_pool(other_pages, "all")
        results[f"df_2_to_{df_max}_currier_B"] = eval_pool(other_b_pages, "B")

    return results


def compute_m2_r_conj(
    book: Book,
    n_perm: int = 0,
    perm_seed: int = 42,
    prose_only: bool = False,
    include_fros: bool = False,
) -> Dict[str, object]:
    """Compute M2 (R_conj): rare graphical lemmas (2<=df<=4, Lev<=1, morph_L1 OLS) at d>=2."""
    strata = get_homogeneous_leaf_strata(book)
    leaf_raw_words: Dict[str, List[str]] = {
        lid: book.leaves[lid].all_words(prose_only=prose_only)
        for lid in book.leaves_order
    }
    all_word_counts = Counter(w for ws in leaf_raw_words.values() for w in ws)
    lemma_map = build_graphical_lemma_map(all_word_counts)

    leaf_lem_counts: Dict[str, Counter] = {}
    df_lem: Counter = Counter()
    morph_vecs: Dict[str, np.ndarray] = {}
    for lid in book.leaves_order:
        ws = leaf_raw_words[lid]
        lc = Counter(lemma_map[w] for w in ws)
        leaf_lem_counts[lid] = lc
        for t in lc:
            df_lem[t] += 1
        morph_vecs[lid] = leaf_morph_profile(ws)

    n_leaves = len(book.leaves_order)
    rare_lemmas = {t for t, c in df_lem.items() if 2 <= c <= 4}
    idf_rare = {t: math.log((n_leaves + 1.0) / (df_lem[t] + 1.0)) + 1.0 for t in rare_lemmas}

    rare_vecs: Dict[str, Dict[str, float]] = {}
    rare_norms: Dict[str, float] = {}
    for lid in book.leaves_order:
        v = {t: cnt * idf_rare[t] for t, cnt in leaf_lem_counts[lid].items() if t in rare_lemmas}
        rare_vecs[lid] = v
        rare_norms[lid] = math.sqrt(sum(x * x for x in v.values())) or 1.0

    cos_mat: Dict[Tuple[str, str], float] = {}
    morph_mat: Dict[Tuple[str, str], float] = {}
    for items in strata.values():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                l1, l2 = items[i].leaf, items[j].leaf
                key = (l1, l2) if l1 < l2 else (l2, l1)
                if key not in cos_mat:
                    v1, v2 = rare_vecs[l1], rare_vecs[l2]
                    if len(v1) > len(v2):
                        v1, v2 = v2, v1
                    dot = sum(val * v2[k] for k, val in v1.items() if k in v2)
                    cos_mat[key] = dot / (rare_norms[l1] * rare_norms[l2])
                    morph_mat[key] = float(np.mean(np.abs(morph_vecs[l1] - morph_vecs[l2])))

    herbal_a = {st: it for st, it in strata.items() if st[0] in "ABCDEFG" and st[1] == "1" and st[2] == "A"}
    quire_m = {st: it for st, it in strata.items() if st[0] == "M"}
    quire_t = {st: it for st, it in strata.items() if st[0] == "T"}

    global_res = _eval_m2_panel(strata, cos_mat, morph_mat, n_perm=n_perm, perm_seed=perm_seed)
    herb_res = _eval_m2_panel(herbal_a, cos_mat, morph_mat, n_perm=n_perm, perm_seed=perm_seed + 1)
    qm_res = _eval_m2_panel(quire_m, cos_mat, morph_mat, n_perm=n_perm, perm_seed=perm_seed + 2)
    qt_res = _eval_m2_panel(quire_t, cos_mat, morph_mat, n_perm=n_perm, perm_seed=perm_seed + 3)

    out: Dict[str, object] = {
        "R_conj": global_res["R_conj"],
        "global_11_strata": global_res,
        "herbal_A": herb_res,
        "quire_M": qm_res,
        "quire_T": qt_res,
        "n_types_raw": len(all_word_counts),
        "n_lemmas_lev1": len(set(lemma_map.values())),
        "n_rare_lemmas_2_4": len(rare_lemmas),
    }

    if include_fros:
        out["fRos_cross_hand"] = compute_fros_cross_hand_m2(
            book, n_perm=max(n_perm, 5000), perm_seed=perm_seed + 10
        )

    return out


# ---------------------------------------------------------------------------
# M3 (S_clause): Mid-line syntagmatic rupture of Short_PARA-enriched types
# ---------------------------------------------------------------------------

def _solve_fe_ols_first_coef(
    rows: Sequence[Tuple],
    n_x_cols: int,
) -> float:
    """Solve fixed-effects OLS (last element of each row is group key) and return beta_0."""
    if len(rows) < 50:
        return 0.0
    groups: Dict[str, List[int]] = defaultdict(list)
    for idx, r in enumerate(rows):
        groups[r[-1]].append(idx)
    y = np.array([r[0] for r in rows], dtype=np.float64)
    X = np.array([[r[j] for j in range(1, 1 + n_x_cols)] for r in rows], dtype=np.float64)

    yc = np.zeros_like(y)
    Xc = np.zeros_like(X)
    keep = np.zeros(len(rows), dtype=bool)
    for idxs in groups.values():
        if len(idxs) < n_x_cols + 2:
            continue
        arr = np.array(idxs, dtype=np.int32)
        yc[arr] = y[arr] - np.mean(y[arr])
        Xc[arr] = X[arr] - np.mean(X[arr], axis=0)
        keep[arr] = True

    if int(np.sum(keep)) < 30:
        return 0.0
    beta, *_ = np.linalg.lstsq(Xc[keep], yc[keep], rcond=None)
    return float(beta[0])


def compute_m3_s_clause(
    book: Book,
    kappa_bi: float = 1000.0,
    m0_prior: float = 20.0,
    lam_reset: float = 0.15,
    topk: int = 60,
) -> Dict[str, object]:
    """Compute M3 (S_clause) strictly out-of-sample (even/odd bifolios) within (L, H) strata.

    Uses strictly non-margin Short_PARA closures (`dx1 > 350 px`, `len >= 3`, excluding `qo-`
    and right-margin `-m/-g`) on TRAIN bifolios to score Empirical-Bayes log-odds `s_SP(a)`,
    then evaluates on TEST MID_LINE pairs `(a, b)` (excluding `Lev(a, b) <= 2`):

    - Primary `S_clause` (`S_ent_jump`): FE-OLS slope of `s_SP(a)` predicting out-of-sample
      conditional surprisal jump `-log2(P_bi(b|a) / P_base(b|a[-1], b[0]))`, controlling exact
      `(stratum, a[-1])` fixed effects, flexible frequency basis `[log1p(na), w_na, w_na^2]`,
      and `len(a)`. Exact null expectation = 0.0000 under Class B and Intermediate.
    - Diagnostic `S_pi_reset`: FE-OLS slope of `s_SP(a)` predicting non-gallows `PARA_INIT`
      opener log-odds `s_PI(b)`, controlling exact `(stratum, a[-1], b[0])` fixed effects + `len(a)`.
    - Diagnostic `S_reset_3bin`: JM out-of-sample distributional reset on top-60 follower types
      conditioned on `b[0]` across 3 `s_SP(a)` bins (exact boundary sandhi cancellation).
    """
    sp_by_l: Dict[str, Dict[int, List[str]]] = defaultdict(lambda: {0: [], 1: []})
    pi_by_l: Dict[str, Dict[int, List[str]]] = defaultdict(lambda: {0: [], 1: []})
    mid_by_lh: Dict[Tuple[str, str], Dict[int, List[Tuple[str, str]]]] = defaultdict(
        lambda: {0: [], 1: []}
    )

    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        sp = loc.bifolio_split
        L = loc.lang
        lh = (L, loc.hand)
        if loc.is_short_para:
            lw = loc.last_word()
            if lw and len(lw) >= 3 and not lw.startswith("qo") and not lw.endswith(("m", "g")):
                sp_by_l[L][sp].append(lw)
        if loc.is_para_start:
            fw = loc.first_word()
            if fw and fw[0] not in "pftk":
                pi_by_l[L][sp].append(fw)
        for a, b in loc.interior_pairs():
            if len(a) < 3 or a.startswith("qo") or a.endswith(("m", "g")):
                continue
            if levenshtein_le2(a, b):
                continue
            mid_by_lh[lh][sp].append((a, b))

    ent_rows_all: List[Tuple] = []
    ent_rows_b: List[Tuple] = []
    pi_rows_all: List[Tuple] = []
    pi_rows_b: List[Tuple] = []
    tot_r3 = 0.0
    tot_n3 = 0
    tot_r3_b = 0.0
    tot_n3_b = 0
    per_stratum: Dict[str, Dict[str, object]] = {}

    for lh in sorted(mid_by_lh.keys()):
        L = lh[0]
        st_lbl = f"{lh[0]}_H{lh[1]}"
        st_ent_rows: List[Tuple] = []
        st_pi_rows: List[Tuple] = []
        st_r3 = 0.0
        st_n3 = 0

        for tr_sp, te_sp in ((0, 1), (1, 0)):
            sp_tr = sp_by_l[L][tr_sp]
            pi_tr = pi_by_l[L][tr_sp]
            m_tr = mid_by_lh[lh][tr_sp]
            m_te = mid_by_lh[lh][te_sp]
            if len(sp_tr) < 15 or len(m_tr) < 80 or len(m_te) < 80:
                continue

            # Language-wide train background for stable s_SP and s_PI estimates
            all_mid_a_l = [a for k_lh, d in mid_by_lh.items() if k_lh[0] == L for a, _ in d[tr_sp]]
            all_mid_b_l = [b for k_lh, d in mid_by_lh.items() if k_lh[0] == L for _, b in d[tr_sp]]
            c_sp = Counter(sp_tr)
            n_sp = len(sp_tr)
            c_ma = Counter(all_mid_a_l)
            n_ma = len(all_mid_a_l)
            v_ma = len(c_ma) + 1

            def s_sp(w: str) -> float:
                pm = (c_ma.get(w, 0) + 0.5) / (n_ma + 0.5 * v_ma)
                ps = (c_sp.get(w, 0) + m0_prior * pm) / (n_sp + m0_prior)
                return math.log(ps / pm)

            c_pi = Counter(pi_tr)
            n_pi = len(pi_tr)
            c_mb = Counter(all_mid_b_l)
            n_mb = len(all_mid_b_l)
            v_mb = len(c_mb) + 1

            def s_pi(w: str) -> Optional[float]:
                if w[0] in "pftk" or n_pi < 15:
                    return None
                pm = (c_mb.get(w, 0) + 0.5) / (n_mb + 0.5 * v_mb)
                pp = (c_pi.get(w, 0) + m0_prior * pm) / (n_pi + m0_prior)
                return math.log(pp / pm)

            c_bi: Dict[str, Counter] = defaultdict(Counter)
            c_a: Counter = Counter()
            c_b: Counter = Counter()
            c_c2: Counter = Counter()
            c_bnd: Dict[str, Counter] = defaultdict(Counter)
            c_tail: Counter = Counter()
            vocab_c2: Dict[str, set] = defaultdict(set)

            top_set = {w for w, _ in Counter(b for _, b in m_tr).most_common(topk)}
            c_bc2: Dict[str, Counter] = defaultdict(Counter)
            c_c2_bin = {0: Counter(), 1: Counter(), 2: Counter()}
            c_bc2_bin = {0: defaultdict(Counter), 1: defaultdict(Counter), 2: defaultdict(Counter)}

            def bin_sp(val: float) -> int:
                if val < -0.15:
                    return 0
                if val > 0.15:
                    return 2
                return 1

            for a, b in m_tr:
                c2 = b[0]
                mb = b if b in top_set else ("<O>:" + c2)
                bn = bin_sp(s_sp(a))
                c_bi[a][b] += 1
                c_a[a] += 1
                c_b[b] += 1
                c_c2[c2] += 1
                c_bnd[a[-1]][c2] += 1
                c_tail[a[-1]] += 1
                vocab_c2[c2].add(b)
                c_bc2[c2][mb] += 1
                c_c2_bin[bn][c2] += 1
                c_bc2_bin[bn][c2][mb] += 1

            n_tr = len(m_tr)
            n_c2_tot = len(c_c2) + 1
            p_c2_m = {c2: (cnt + 0.5) / (n_tr + 0.5 * n_c2_tot) for c2, cnt in c_c2.items()}
            p_c2_unk = 0.5 / (n_tr + 0.5 * n_c2_tot)
            denom_raw = {c2: c_c2[c2] + 0.5 * (len(vocab_c2[c2]) + 1) for c2 in c_c2}
            k_c2 = {c2: len(c_bc2[c2]) + 1 for c2 in c_c2}

            for a, b in m_te:
                c2 = b[0]
                if c2 not in c_c2:
                    continue
                sa = s_sp(a)
                bn = bin_sp(sa)
                mb = b if b in top_set else ("<O>:" + c2)
                k0 = k_c2[c2]
                p0 = (c_bc2[c2].get(mb, 0) + 0.5) / (c_c2[c2] + 0.5 * k0)
                nb = c_c2_bin[bn].get(c2, 0)
                pb = (c_bc2_bin[bn][c2].get(mb, 0) + 0.5) / (nb + 0.5 * k0) if nb > 0 else p0
                p_mix = (1.0 - lam_reset) * p0 + lam_reset * pb
                st_r3 += math.log2(p_mix / p0)
                st_n3 += 1

                sb = s_pi(b)
                if sb is not None:
                    st_pi_rows.append((sb, sa, float(len(a)), f"{st_lbl}_{a[-1]}_{c2}"))

                na = c_a.get(a, 0)
                if na > 0:
                    t = a[-1]
                    nt = c_tail.get(t, 0)
                    pm = p_c2_m.get(c2, p_c2_unk)
                    pc2t = (c_bnd[t].get(c2, 0) + 5.0 * pm) / (nt + 5.0) if nt > 0 else pm
                    p0_raw = (c_b.get(b, 0) + 0.5) / denom_raw[c2]
                    p_base = max(pc2t * p0_raw, 1e-12)
                    p_bi = (c_bi[a].get(b, 0) + kappa_bi * p_base) / (na + kappa_bi)
                    y_jump = -math.log2(p_bi / p_base)
                    w_na = na / (na + kappa_bi)
                    st_ent_rows.append((y_jump, sa, math.log1p(na), w_na, w_na * w_na, float(len(a)), f"{st_lbl}_{t}"))

        if st_n3 > 0:
            tot_r3 += st_r3
            tot_n3 += st_n3
            ent_rows_all.extend(st_ent_rows)
            pi_rows_all.extend(st_pi_rows)
            if L == "B":
                tot_r3_b += st_r3
                tot_n3_b += st_n3
                ent_rows_b.extend(st_ent_rows)
                pi_rows_b.extend(st_pi_rows)
            per_stratum[st_lbl] = {
                "S_ent_jump": round(_solve_fe_ols_first_coef(st_ent_rows, 5), 6),
                "S_pi_reset": round(_solve_fe_ols_first_coef(st_pi_rows, 2), 6),
                "S_reset_3bin": round(st_r3 / st_n3, 6),
                "n_test_pairs": st_n3,
                "n_ent_rows": len(st_ent_rows),
            }

    s_ent_all = _solve_fe_ols_first_coef(ent_rows_all, 5)
    s_ent_b = _solve_fe_ols_first_coef(ent_rows_b, 5)
    s_pi_all = _solve_fe_ols_first_coef(pi_rows_all, 2)
    s_pi_b = _solve_fe_ols_first_coef(pi_rows_b, 2)
    s_r3_all = tot_r3 / max(1, tot_n3)
    s_r3_b = tot_r3_b / max(1, tot_n3_b)

    return {
        "S_clause": round(s_ent_all, 6),          # Primary M3 scalar (FE-OLS conditional surprisal jump)
        "S_clause_B": round(s_ent_b, 6),
        "S_pi_reset": round(s_pi_all, 6),         # Secondary M3: non-gallows PARA_INIT opener reset
        "S_pi_reset_B": round(s_pi_b, 6),
        "S_reset_3bin": round(s_r3_all, 6),       # Secondary M3: top-60 distributional reset
        "S_reset_3bin_B": round(s_r3_b, 6),
        "n_test_pairs_all": tot_n3,
        "n_ent_rows_all": len(ent_rows_all),
        "n_pi_rows_all": len(pi_rows_all),
        "per_stratum": per_stratum,
    }


def compute_all_metrics(
    book: Book,
    kappa_m1: float = 1000.0,
    m2_n_perm: int = 0,
    m2_perm_seed: int = 42,
    compute_diagnostics: bool = False,
    include_fros: bool = False,
) -> Dict[str, object]:
    """Compute M1, M2, M3 jointly on a Book."""
    return {
        "book": book.name,
        "M1": compute_m1_g_lex(book, kappa=kappa_m1, compute_diagnostics=compute_diagnostics),
        "M2": compute_m2_r_conj(book, n_perm=m2_n_perm, perm_seed=m2_perm_seed, include_fros=include_fros),
        "M3": compute_m3_s_clause(book, kappa_bi=kappa_m1),
    }
