#!/usr/bin/env python3
"""
Sequential Grammar & Content Induction Engines (Voynich Lab v2)
---------------------------------------------------------------
Self-contained, corpus-agnostic distributional grammar & semantic induction module.
Duck-types on CorpusData / TokenRec conventions from analyze_grammar.py:
  - corpus.tokens: Sequence[TokenRec] with fields:
      word, section, page_id, para_idx, line_idx, pos_in_line, line_len, slot
  - corpus.pages: Sequence[str] (ordered unique page/chapter IDs)

Engines provided:
  1. run_brown_clustering(corpus, top_v=200, n_classes=12)
       True bottom-up agglomerative Brown Clustering (Brown et al. 1992 / Liang 2005
       window algorithm) optimizing bigram Mutual Information, producing hierarchical
       binary bitstrings and strict out-of-sample (50/50 alternating-page) evaluation.
  2. run_hmm_grammar(corpus, n_states=10, top_v=250, n_iter=30, seed=42)
       Discrete unsupervised HMM trained strictly on train_pages via batched log-space
       Baum-Welch EM (Dirichlet init + Laplace smoothing) with held-out cross-entropy,
       syntactic gain over unigram baseline, transition asymmetry, and Viterbi decoding.
  3. detect_split_words(corpus, min_pair_count=15, top_k=25)
       False-space / split-word detector combining within-line PMI, forward/backward
       conditional stickiness, non-reversibility, and left/right branching entropies.
  4. run_montemurro_zanette(corpus, min_freq=15, word_to_class=None)
       Strictly page-order-independent Montemurro & Zanette (2013) semantic information
       engine using exact analytical hypergeometric expected entropy H_rand(w) - H_obs(w).
"""

from __future__ import annotations

import collections
import math
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.special import gammaln


# =============================================================================
# SHARED INFORMATION-THEORETIC & SPLITTING HELPERS
# =============================================================================

def _split_train_test_pages(corpus: Any) -> Tuple[List[Any], List[Any], set, set]:
    """Strict alternating-page 50/50 split: even pages -> train, odd pages -> test."""
    pages = list(corpus.pages)
    if len(pages) >= 2:
        train_pages = set(pages[0::2])
        test_pages = set(pages[1::2])
        train_toks = [t for t in corpus.tokens if t.page_id in train_pages]
        test_toks = [t for t in corpus.tokens if t.page_id in test_pages]
        return train_toks, test_toks, train_pages, test_pages

    # Degenerate single-page fallback: split at paragraph midpoint
    toks = list(corpus.tokens)
    mid = max(1, len(toks) // 2)
    return toks[:mid], toks[mid:], set(pages), set(pages)


def _js_divergence(p: np.ndarray, q: np.ndarray) -> float:
    """Base-2 Jensen-Shannon divergence in [0, 1]."""
    p = np.asarray(p, dtype=np.float64)
    q = np.asarray(q, dtype=np.float64)
    sp = float(p.sum())
    sq = float(q.sum())
    if sp <= 0.0 or sq <= 0.0:
        return 0.0
    p = p / sp
    q = q / sq
    m = 0.5 * (p + q)
    mask_p = p > 0.0
    mask_q = q > 0.0
    kl_pm = float(np.sum(p[mask_p] * np.log2(p[mask_p] / m[mask_p])))
    kl_qm = float(np.sum(q[mask_q] * np.log2(q[mask_q] / m[mask_q])))
    val = 0.5 * (kl_pm + kl_qm)
    return 0.0 if (not math.isfinite(val) or val < 0.0) else val


def _entropy_bits(counts: Sequence[int] | np.ndarray) -> float:
    """Shannon entropy in bits from non-negative counts."""
    arr = np.asarray(counts, dtype=np.float64)
    arr = arr[arr > 0.0]
    total = float(arr.sum())
    if total <= 0.0:
        return 0.0
    p = arr / total
    val = float(-np.sum(p * np.log2(p)))
    return 0.0 if (not math.isfinite(val) or val < 0.0) else val


def _mi_from_matrix(mat: np.ndarray) -> float:
    """Exact plug-in mutual information I(X; Y) in bits from a 2D count matrix."""
    total = float(mat.sum())
    if total <= 0.0:
        return 0.0
    row_s = mat.sum(axis=1, keepdims=True)
    col_s = mat.sum(axis=0, keepdims=True)
    mask = mat > 0.0
    if not np.any(mask):
        return 0.0
    denom = row_s * col_s
    p_xy = mat[mask] / total
    ratio = (mat[mask] * total) / denom[mask]
    val = float(np.sum(p_xy * np.log2(ratio)))
    return 0.0 if (not math.isfinite(val) or val < 0.0) else val


def _mi_pairs_with_permutation_null(
    pairs: Sequence[Tuple[int, int]],
    n_classes: int,
    n_perm: int = 40,
    seed: int = 42,
) -> Tuple[float, float, float, float]:
    """
    Computes plug-in MI, permutation-null expected MI (matching exact sample size & marginals),
    bias-corrected excess MI = max(0, raw - null), and empirical permutation p-value.
    Crucial when comparing intra-line (large N) vs cross-line (small N) MI!
    """
    n = len(pairs)
    if n < 2 or n_classes < 2:
        return 0.0, 0.0, 0.0, 1.0

    xs = np.fromiter((a for a, _ in pairs), dtype=np.int64, count=n)
    ys = np.fromiter((b for _, b in pairs), dtype=np.int64, count=n)

    # Raw contingency matrix
    mat = np.zeros((n_classes, n_classes), dtype=np.float64)
    np.add.at(mat, (xs, ys), 1.0)
    raw_mi = _mi_from_matrix(mat)

    # Marginals for fast permutation MI computation
    row_s = mat.sum(axis=1, keepdims=True)
    col_s = mat.sum(axis=0, keepdims=True)
    denom = row_s * col_s
    inv_n = 1.0 / float(n)

    rng = np.random.default_rng(seed)
    null_vals = np.empty(n_perm, dtype=np.float64)
    y_perm = ys.copy()
    pmat = np.empty((n_classes, n_classes), dtype=np.float64)

    for r in range(n_perm):
        rng.shuffle(y_perm)
        pmat.fill(0.0)
        np.add.at(pmat, (xs, y_perm), 1.0)
        mask = pmat > 0.0
        vals = pmat[mask]
        null_vals[r] = float(np.sum((vals * inv_n) * np.log2((vals * n) / denom[mask])))

    null_mi = float(np.mean(null_vals))
    excess_mi = max(0.0, raw_mi - null_mi)
    p_val = float((np.sum(null_vals >= raw_mi) + 1.0) / (n_perm + 1.0))
    return raw_mi, null_mi, excess_mi, p_val


def _group_paragraphs(tokens: Sequence[Any]) -> List[List[Any]]:
    """Groups tokens into ordered paragraph sequences without ever bridging page boundaries."""
    paras: List[List[Any]] = []
    cur_key: Optional[Tuple[str, int]] = None
    cur_seq: List[Any] = []
    for t in tokens:
        key = (t.page_id, t.para_idx)
        if key != cur_key:
            if cur_seq:
                paras.append(cur_seq)
            cur_key = key
            cur_seq = [t]
        else:
            cur_seq.append(t)
    if cur_seq:
        paras.append(cur_seq)
    return paras


# =============================================================================
# ENGINE 1: TRUE HIERARCHICAL BROWN CLUSTERING (BROWN 1992 / LIANG 2005)
# =============================================================================

def _mi_term(c: np.ndarray, l_sum: np.ndarray, r_sum: np.ndarray, inv_n: float) -> np.ndarray:
    """Vectorized q(a, b) = (c/N) * log2((c * N) / (l_sum * r_sum)), 0 where c <= 0."""
    denom = l_sum * r_sum
    out = np.zeros_like(c, dtype=np.float64)
    mask = (c > 0.0) & (denom > 0.0)
    if np.any(mask):
        cm = c[mask]
        out[mask] = (cm * inv_n) * np.log2((cm / inv_n) / denom[mask])
    return out


def _best_brown_merge_pair(C: np.ndarray, n_active: int, inv_n: float) -> Tuple[int, int, float]:
    """
    Finds the pair (i, j) with 0 <= i < j < n_active that minimizes the exact
    bigram mutual information loss Loss(i, j) = Old(i, j) - New(i, j).
    Fully vectorized across all C(n_active, 2) candidate pairs in NumPy.
    Fixed context columns/rows (>= n_active, e.g. UNK/BOS/EOS) participate in MI
    but are never merged.
    """
    K = C.shape[0]
    row_s = C.sum(axis=1)  # shape (K,)
    col_s = C.sum(axis=0)  # shape (K,)

    # Full q(a, b) matrix of shape (K, K)
    Q = _mi_term(C, row_s[:, None], col_s[None, :], inv_n)

    # S[a] = sum_k Q[a, k] + sum_k Q[k, a] - Q[a, a] for active clusters
    row_q = Q[:n_active, :].sum(axis=1)
    col_q = Q[:, :n_active].sum(axis=0)
    diag_q = np.diag(Q[:n_active, :n_active])
    S = row_q + col_q - diag_q

    # All pairs (i, j) with 0 <= i < j < n_active
    ii, jj = np.triu_indices(n_active, k=1)
    P = ii.shape[0]

    # Exact old MI contribution removed by merging i and j
    old_contrib = S[ii] + S[jj] - Q[ii, jj] - Q[jj, ii]

    # Merged marginals: shape (P,)
    L_m = row_s[ii] + row_s[jj]
    R_m = col_s[ii] + col_s[jj]

    # Diagonal self-bigram of merged cluster m = i U j: shape (P,)
    C_mm = C[ii, ii] + C[ii, jj] + C[jj, ii] + C[jj, jj]
    q_mm = _mi_term(C_mm, L_m, R_m, inv_n)

    # Row of merged cluster m against all k in 0..K-1: shape (P, K)
    C_mk = C[ii, :] + C[jj, :]
    # Zero out k == i and k == j so they are excluded from sum_{k != i, j}
    p_idx = np.arange(P)
    C_mk[p_idx, ii] = 0.0
    C_mk[p_idx, jj] = 0.0
    q_mk = _mi_term(C_mk, L_m[:, None], col_s[None, :], inv_n).sum(axis=1)

    # Column of merged cluster m against all k in 0..K-1: shape (P, K)
    C_km = C[:, ii].T + C[:, jj].T  # shape (P, K)
    C_km[p_idx, ii] = 0.0
    C_km[p_idx, jj] = 0.0
    q_km = _mi_term(C_km, row_s[None, :], R_m[:, None], inv_n).sum(axis=1)

    new_contrib = q_mm + q_mk + q_km
    losses = old_contrib - new_contrib

    best_idx = int(np.argmin(losses))
    best_i = int(ii[best_idx])
    best_j = int(jj[best_idx])
    best_loss = max(0.0, float(losses[best_idx]))
    return best_i, best_j, best_loss


def run_brown_clustering(corpus: Any, top_v: int = 200, n_classes: int = 12) -> dict:
    """
    True bottom-up agglomerative Brown Clustering (Liang 2005 window algorithm with
    active set C = n_classes + 1) optimizing bigram Mutual Information on train_pages,
    continuing merges to root for hierarchical binary bitstrings, and evaluating
    strictly OUT-OF-SAMPLE on test_pages.
    """
    train_toks, test_toks, train_pages, test_pages = _split_train_test_pages(corpus)
    train_paras = _group_paragraphs(train_toks)
    test_paras = _group_paragraphs(test_toks)

    # Build top_v vocabulary strictly from TRAIN
    train_wc = collections.Counter(t.word for t in train_toks)
    vocab_list = [w for w, c in train_wc.most_common(top_v) if c >= 2]
    if len(vocab_list) < 4:
        vocab_list = [w for w, _ in train_wc.most_common(top_v)]
    V = len(vocab_list)
    if V < 2:
        return {
            "n_classes": 0,
            "vocab_size": V,
            "test_coverage": 0.0,
            "brown_mi_intra_line": 0.0,
            "brown_mi_cross_line": 0.0,
            "brown_asymmetry_jsd": 0.0,
            "brown_mi_lags": {d: 0.0 for d in range(1, 6)},
            "class_profiles": [],
            "top_templates": [],
            "word_to_class": {},
            "class_to_bitstring": {},
        }

    eff_classes = min(n_classes, V)
    v_to_id = {w: i for i, w in enumerate(vocab_list)}

    # Fixed non-mergeable context indices in W_bigrams: UNK, BOS, EOS
    UNK_W = V
    BOS_W = V + 1
    EOS_W = V + 2
    W_SIZE = V + 3

    W_bigrams = np.zeros((W_SIZE, W_SIZE), dtype=np.float64)
    for seq in train_paras:
        if not seq:
            continue
        prev = BOS_W
        for t in seq:
            cur = v_to_id.get(t.word, UNK_W)
            W_bigrams[prev, cur] += 1.0
            prev = cur
        W_bigrams[prev, EOS_W] += 1.0

    total_bigrams = float(W_bigrams.sum())
    if total_bigrams <= 0.0:
        total_bigrams = 1.0
    inv_n = 1.0 / total_bigrams

    # -------------------------------------------------------------------------
    # Phase 1: Liang (2005) active-window Brown clustering (C = eff_classes + 1)
    # -------------------------------------------------------------------------
    # Maintain active clusters as lists of vocab word indices (0..V-1).
    # Unadded words temporarily reside in the fixed UNK bucket so total N is constant.
    active_members: List[List[int]] = [[i] for i in range(eff_classes)]
    n_fixed = 3  # UNK, BOS, EOS sit after active clusters

    def build_cluster_matrix(members_list: List[List[int]]) -> np.ndarray:
        n_act = len(members_list)
        K = n_act + n_fixed
        unk_c = n_act
        bos_c = n_act + 1
        eos_c = n_act + 2
        w_to_c = np.full(W_SIZE, unk_c, dtype=np.int64)
        for cid, mems in enumerate(members_list):
            for wid in mems:
                w_to_c[wid] = cid
        w_to_c[BOS_W] = bos_c
        w_to_c[EOS_W] = eos_c

        # Indicator matrix G of shape (W_SIZE, K) -> exact C = G.T @ W_bigrams @ G
        G = np.zeros((W_SIZE, K), dtype=np.float64)
        G[np.arange(W_SIZE), w_to_c] = 1.0
        return (G.T @ W_bigrams) @ G

    C_mat = build_cluster_matrix(active_members)
    word_freqs = np.array([train_wc[w] for w in vocab_list], dtype=np.float64)

    # Helper to promote one word out of UNK into a new active slot (index = n_act)
    # Using exact G.T @ W_bigrams @ G takes ~0.05ms for V=200 and guarantees zero drift.
    for next_wid in range(eff_classes, V):
        active_members.append([next_wid])
        C_mat = build_cluster_matrix(active_members)
        bi, bj, _loss = _best_brown_merge_pair(C_mat, len(active_members), inv_n)
        # Merge bj into bi
        active_members[bi].extend(active_members[bj])
        del active_members[bj]

    # Rebuild exact count matrix on the final eff_classes clusters (all V words now assigned!)
    # Sort final classes by descending train token frequency for clean canonical numbering B0..B{K-1}
    class_totals = [int(sum(word_freqs[w] for w in mems)) for mems in active_members]
    freq_order = sorted(range(eff_classes), key=lambda idx: -class_totals[idx])
    active_members = [active_members[i] for i in freq_order]
    C_final = build_cluster_matrix(active_members)

    # -------------------------------------------------------------------------
    # Phase 2: Continue bottom-up merges from eff_classes -> 1 (Root) for bitstrings!
    # -------------------------------------------------------------------------
    # Node IDs 0..eff_classes-1 are the leaf classes; internal nodes start at eff_classes.
    active_nodes: List[int] = list(range(eff_classes))
    node_weight: Dict[int, int] = {
        cid: int(sum(word_freqs[w] for w in active_members[cid]))
        for cid in range(eff_classes)
    }
    tree_children: Dict[int, Tuple[int, int]] = {}
    merge_history: List[dict] = []

    C_tree = C_final.copy()
    next_node_id = eff_classes

    while len(active_nodes) > 1:
        n_act = len(active_nodes)
        bi, bj, loss = _best_brown_merge_pair(C_tree, n_act, inv_n)
        ni, nj = active_nodes[bi], active_nodes[bj]

        # Canonical child ordering: heavier child -> '0' (left), lighter child -> '1' (right)
        if node_weight[ni] >= node_weight[nj]:
            left_n, right_n = ni, nj
        else:
            left_n, right_n = nj, ni

        parent_id = next_node_id
        next_node_id += 1
        tree_children[parent_id] = (left_n, right_n)
        node_weight[parent_id] = node_weight[ni] + node_weight[nj]
        merge_history.append(
            {
                "parent": parent_id,
                "left": left_n,
                "right": right_n,
                "mi_loss_bits": round(loss, 6),
            }
        )

        # Merge row/col bj into bi and remove bj from C_tree
        C_tree[bi, :] += C_tree[bj, :]
        C_tree[:, bi] += C_tree[:, bj]
        keep = [idx for idx in range(C_tree.shape[0]) if idx != bj]
        C_tree = C_tree[np.ix_(keep, keep)]

        active_nodes[bi] = parent_id
        del active_nodes[bj]

    root_id = active_nodes[0]
    class_to_bitstring: Dict[int, str] = {}

    def _assign_bits(nid: int, prefix: str) -> None:
        if nid < eff_classes:
            class_to_bitstring[nid] = prefix if prefix else "0"
            return
        left_n, right_n = tree_children[nid]
        _assign_bits(left_n, prefix + "0")
        _assign_bits(right_n, prefix + "1")

    _assign_bits(root_id, "")

    word_to_class: Dict[str, int] = {}
    for cid, mems in enumerate(active_members):
        for wid in mems:
            word_to_class[vocab_list[wid]] = cid

    # -------------------------------------------------------------------------
    # Phase 3: Strict OUT-OF-SAMPLE Evaluation on test_pages!
    # -------------------------------------------------------------------------
    covered_test = sum(1 for t in test_toks if t.word in word_to_class)
    test_coverage = covered_test / max(1, len(test_toks))

    intra_pairs: List[Tuple[int, int]] = []
    cross_pairs: List[Tuple[int, int]] = []
    all_adj_pairs: List[Tuple[int, int]] = []
    pairs_lag: Dict[int, List[Tuple[int, int]]] = {d: [] for d in range(1, 6)}

    trans = np.zeros((eff_classes, eff_classes), dtype=np.float64)
    trans_intra = np.zeros((eff_classes, eff_classes), dtype=np.float64)
    test_class_counts = np.zeros(eff_classes, dtype=np.int64)

    trigrams_obs = collections.Counter()
    trigram_examples: Dict[Tuple[int, int, int], List[str]] = collections.defaultdict(list)

    for seq in test_paras:
        mapped = [(t.word, word_to_class.get(t.word, -1), t.line_idx) for t in seq]
        L = len(mapped)
        for _, cid, _ in mapped:
            if cid >= 0:
                test_class_counts[cid] += 1

        # Consecutive pairs: separate intra-line vs cross-line (within same paragraph!)
        for i in range(L - 1):
            c1, li1 = mapped[i][1], mapped[i][2]
            c2, li2 = mapped[i + 1][1], mapped[i + 1][2]
            if c1 >= 0 and c2 >= 0:
                trans[c1, c2] += 1.0
                all_adj_pairs.append((c1, c2))
                if li1 == li2:
                    intra_pairs.append((c1, c2))
                    trans_intra[c1, c2] += 1.0
                else:
                    cross_pairs.append((c1, c2))

        # Lags 1..5 within paragraph
        for d in range(1, 6):
            for i in range(L - d):
                c1, c2 = mapped[i][1], mapped[i + d][1]
                if c1 >= 0 and c2 >= 0:
                    pairs_lag[d].append((c1, c2))

        # 3-class recurring templates within paragraph
        for i in range(L - 2):
            c1, c2, c3 = mapped[i][1], mapped[i + 1][1], mapped[i + 2][1]
            if c1 >= 0 and c2 >= 0 and c3 >= 0:
                key = (c1, c2, c3)
                trigrams_obs[key] += 1
                if len(trigram_examples[key]) < 3:
                    trigram_examples[key].append(f"{mapped[i][0]} {mapped[i+1][0]} {mapped[i+2][0]}")

    # Bias-corrected (permutation-null subtracted) MI for intra-line vs cross-line & lags!
    intra_raw, intra_null, intra_excess, intra_p = _mi_pairs_with_permutation_null(
        intra_pairs, eff_classes, n_perm=50, seed=42
    )
    cross_raw, cross_null, cross_excess, cross_p = _mi_pairs_with_permutation_null(
        cross_pairs, eff_classes, n_perm=50, seed=43
    )

    # Also compute size-matched intra-line raw MI (subsampled to len(cross_pairs)) for apples-to-apples check
    intra_matched_raw = 0.0
    if len(cross_pairs) >= 10 and len(intra_pairs) >= len(cross_pairs):
        rng_m = np.random.default_rng(44)
        n_sub = len(cross_pairs)
        intra_arr = np.asarray(intra_pairs, dtype=np.int64)
        sub_mis = []
        sub_mat = np.empty((eff_classes, eff_classes), dtype=np.float64)
        for _ in range(30):
            idx = rng_m.choice(len(intra_pairs), size=n_sub, replace=False)
            sub_mat.fill(0.0)
            np.add.at(sub_mat, (intra_arr[idx, 0], intra_arr[idx, 1]), 1.0)
            sub_mis.append(_mi_from_matrix(sub_mat))
        intra_matched_raw = float(np.mean(sub_mis))

    mi_lags: Dict[int, float] = {}
    mi_lags_raw: Dict[int, float] = {}
    for d in range(1, 6):
        r_mi, _n_mi, ex_mi, _pv = _mi_pairs_with_permutation_null(
            pairs_lag[d], eff_classes, n_perm=30, seed=100 + d
        )
        mi_lags[d] = round(ex_mi, 4)
        mi_lags_raw[d] = round(r_mi, 4)

    h_class = _entropy_bits(test_class_counts)
    asymmetry_jsd = _js_divergence(trans.flatten(), trans.T.flatten())
    asymmetry_jsd_intra = _js_divergence(trans_intra.flatten(), trans_intra.T.flatten())

    # Row-normalized out-of-sample transition probabilities
    row_sums_tr = trans.sum(axis=1, keepdims=True)
    trans_prob = np.divide(trans, np.where(row_sums_tr > 0.0, row_sums_tr, 1.0))

    # Build full class table with bitstring, top words, dominant endings, slots, top outgoing transitions
    slot_counts_by_c: Dict[int, collections.Counter] = collections.defaultdict(collections.Counter)
    for t in corpus.tokens:
        cid = word_to_class.get(t.word)
        if cid is not None:
            slot_counts_by_c[cid][t.slot] += 1

    class_profiles: List[dict] = []
    for cid in range(eff_classes):
        members = [vocab_list[wid] for wid in active_members[cid]]
        members.sort(key=lambda w: -train_wc[w])

        # Token-weighted top 2-char endings
        ending_counter = collections.Counter()
        for w in members:
            if len(w) >= 2:
                ending_counter[w[-2:]] += train_wc[w]
        top_endings = [e for e, _ in ending_counter.most_common(3)]

        sl = slot_counts_by_c[cid]
        sl_tot = max(1, sum(sl.values()))
        pstart_pct = 100.0 * sl["P_START"] / sl_tot
        lstart_pct = 100.0 * sl["L_START"] / sl_tot
        lend_pct = 100.0 * (sl["L_END"] + sl["P_END"]) / sl_tot

        # Top 3 outgoing transitions on held-out test_pages
        out_probs = trans_prob[cid]
        top_out_ids = np.argsort(-out_probs)[:3]
        top_outgoing = [
            {
                "target_class": f"B{int(tid)}",
                "target_bitstring": class_to_bitstring[int(tid)],
                "prob": round(float(out_probs[tid]), 3),
            }
            for tid in top_out_ids
            if out_probs[tid] > 0.0
        ]

        class_profiles.append(
            {
                "class_id": f"B{cid}",
                "bitstring": class_to_bitstring[cid],
                "n_words": len(members),
                "train_tokens": int(sum(train_wc[w] for w in members)),
                "test_tokens": int(test_class_counts[cid]),
                "top_words": members[:10],
                "top_endings": top_endings,
                "p_start_pct": round(pstart_pct, 1),
                "l_start_pct": round(lstart_pct, 1),
                "l_end_pct": round(lend_pct, 1),
                "top_outgoing": top_outgoing,
            }
        )

    # Top 3-class recurring templates on TEST with out-of-sample lift & real examples
    tot_tri = sum(trigrams_obs.values())
    tot_test_c = max(1, int(test_class_counts.sum()))
    p_marg = test_class_counts / float(tot_test_c)
    min_tri_cnt = 8 if tot_tri >= 500 else max(3, tot_tri // 80)

    top_templates: List[dict] = []
    for (c1, c2, c3), cnt in trigrams_obs.most_common(80):
        if cnt < min_tri_cnt:
            continue
        exp = float(p_marg[c1] * p_marg[c2] * p_marg[c3] * tot_tri)
        lift = cnt / max(1e-9, exp)
        top_templates.append(
            {
                "template": f"B{c1} -> B{c2} -> B{c3}",
                "bitstrings": f"{class_to_bitstring[c1]} -> {class_to_bitstring[c2]} -> {class_to_bitstring[c3]}",
                "count": int(cnt),
                "lift": round(float(lift), 2),
                "examples": trigram_examples[(c1, c2, c3)],
            }
        )
    top_templates.sort(key=lambda x: (-x["lift"], -x["count"]))

    cross_over_intra = (
        cross_excess / intra_excess if intra_excess > 1e-6 else 0.0
    )

    return {
        "n_classes": eff_classes,
        "vocab_size": V,
        "n_train_pages": len(train_pages),
        "n_test_pages": len(test_pages),
        "test_coverage": round(float(test_coverage), 4),
        "h_class_bits": round(float(h_class), 4),
        "brown_mi_intra_line": round(float(intra_excess), 4),
        "brown_mi_cross_line": round(float(cross_excess), 4),
        "brown_cross_over_intra_ratio": round(float(cross_over_intra), 3),
        "brown_mi_intra_line_raw": round(float(intra_raw), 4),
        "brown_mi_cross_line_raw": round(float(cross_raw), 4),
        "brown_mi_intra_line_matched_raw": round(float(intra_matched_raw), 4),
        "brown_mi_intra_line_null": round(float(intra_null), 4),
        "brown_mi_cross_line_null": round(float(cross_null), 4),
        "brown_intra_line_p_value": round(float(intra_p), 4),
        "brown_cross_line_p_value": round(float(cross_p), 4),
        "n_intra_pairs": len(intra_pairs),
        "n_cross_pairs": len(cross_pairs),
        "brown_asymmetry_jsd": round(float(asymmetry_jsd), 4),
        "brown_asymmetry_jsd_intra": round(float(asymmetry_jsd_intra), 4),
        "brown_mi_lags": mi_lags,
        "brown_mi_lags_raw": mi_lags_raw,
        "class_profiles": class_profiles,
        "top_templates": top_templates[:15],
        "trans_prob_matrix": [[round(float(x), 4) for x in row] for row in trans_prob],
        "class_to_bitstring": {f"B{cid}": bs for cid, bs in class_to_bitstring.items()},
        "word_to_class": word_to_class,
        "merge_history": merge_history,
    }


# =============================================================================
# ENGINE 2: DISCRETE UNSUPERVISED HMM (BATCHED LOG-SPACE BAUM-WELCH EM)
# =============================================================================

def _pack_sequences(seqs: List[np.ndarray]) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Sorts sequences by descending length and packs into a padded 2D array (P, L_max)
    so batched forward-backward only touches active rows (0 : n_t) at time step t.
    Returns (obs_mat, lengths, sort_order).
    """
    P = len(seqs)
    lengths_orig = np.array([len(s) for s in seqs], dtype=np.int64)
    order = np.argsort(-lengths_orig)
    lengths = lengths_orig[order]
    L_max = int(lengths[0]) if P > 0 else 0
    obs_mat = np.zeros((P, L_max), dtype=np.int64)
    for row, orig_idx in enumerate(order):
        L = int(lengths[row])
        obs_mat[row, :L] = seqs[orig_idx]
    return obs_mat, lengths, order


def _batched_log_forward(
    obs_mat: np.ndarray,
    lengths: np.ndarray,
    active_counts: np.ndarray,
    log_pi: np.ndarray,
    log_A: np.ndarray,
    log_BT: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Batched log-space Forward pass across all sequences sorted by descending length.
    Returns (alpha [P, L_max, S], seq_ll [P]).
    """
    P, L_max = obs_mat.shape
    S = log_pi.shape[0]
    alpha = np.full((P, L_max, S), -np.inf, dtype=np.float64)
    if P == 0 or L_max == 0:
        return alpha, np.zeros(P, dtype=np.float64)

    emit = log_BT[obs_mat]  # (P, L_max, S)
    alpha[:, 0, :] = log_pi[None, :] + emit[:, 0, :]

    for t in range(1, L_max):
        n_act = int(active_counts[t])
        if n_act == 0:
            break
        scores = alpha[:n_act, t - 1, :, None] + log_A[None, :, :]
        m = np.max(scores, axis=1)
        lse = m + np.log(np.sum(np.exp(scores - m[:, None, :]), axis=1))
        alpha[:n_act, t, :] = lse + emit[:n_act, t, :]

    final_alpha = alpha[np.arange(P), lengths - 1, :]
    m_end = np.max(final_alpha, axis=1)
    seq_ll = m_end + np.log(np.sum(np.exp(final_alpha - m_end[:, None]), axis=1))
    return alpha, seq_ll


def _batched_log_backward_and_accumulate(
    obs_mat: np.ndarray,
    active_counts: np.ndarray,
    valid_mask: np.ndarray,
    flat_obs: np.ndarray,
    flat_seq_ids: np.ndarray,
    log_A: np.ndarray,
    log_BT: np.ndarray,
    alpha: np.ndarray,
    seq_ll: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Batched log-space Backward pass + exact Baum-Welch expected sufficient statistics:
      pi_acc (S,), A_acc (S, S), B_acc (S, M).
    """
    P, L_max = obs_mat.shape
    M, S = log_BT.shape
    emit = log_BT[obs_mat]  # (P, L_max, S)

    beta = np.zeros((P, L_max, S), dtype=np.float64)
    A_acc = np.zeros((S, S), dtype=np.float64)

    for t in range(L_max - 2, -1, -1):
        n_act = int(active_counts[t + 1])
        if n_act == 0:
            continue
        b_e = emit[:n_act, t + 1, :] + beta[:n_act, t + 1, :]
        scores = log_A[None, :, :] + b_e[:, None, :]
        m = np.max(scores, axis=2)
        beta[:n_act, t, :] = m + np.log(np.sum(np.exp(scores - m[:, :, None]), axis=2))

        log_xi = alpha[:n_act, t, :, None] + scores - seq_ll[:n_act, None, None]
        A_acc += np.exp(np.clip(log_xi, -700.0, 0.0)).sum(axis=0)

    # Initial state posteriors
    pi_acc = np.exp(np.clip(alpha[:, 0, :] + beta[:, 0, :] - seq_ll[:, None], -700.0, 0.0)).sum(axis=0)

    # State posteriors strictly on valid (unpadded) tokens
    flat_log_gamma = alpha[valid_mask] + beta[valid_mask] - seq_ll[flat_seq_ids, None]
    flat_gamma = np.exp(np.clip(flat_log_gamma, -700.0, 0.0))

    B_acc = np.zeros((S, M), dtype=np.float64)
    for s in range(S):
        B_acc[s] = np.bincount(flat_obs, weights=flat_gamma[:, s], minlength=M)

    return pi_acc, A_acc, B_acc


def _viterbi_decode(
    seq: np.ndarray,
    log_pi: np.ndarray,
    log_A: np.ndarray,
    log_B: np.ndarray,
) -> np.ndarray:
    """Log-space Viterbi decoding for a single observation sequence."""
    L = len(seq)
    S = log_pi.shape[0]
    if L == 0:
        return np.empty(0, dtype=np.int64)

    dp = np.empty((L, S), dtype=np.float64)
    ptr = np.zeros((L, S), dtype=np.int64)
    dp[0] = log_pi + log_B[:, seq[0]]
    for t in range(1, L):
        scores = dp[t - 1][:, None] + log_A  # (S, S)
        ptr[t] = np.argmax(scores, axis=0)
        dp[t] = scores[ptr[t], np.arange(S)] + log_B[:, seq[t]]

    path = np.empty(L, dtype=np.int64)
    path[L - 1] = int(np.argmax(dp[L - 1]))
    for t in range(L - 2, -1, -1):
        path[t] = ptr[t + 1, path[t + 1]]
    return path


def run_hmm_grammar(
    corpus: Any,
    n_states: int = 10,
    top_v: int = 250,
    n_iter: int = 30,
    seed: int = 42,
) -> dict:
    """
    Discrete unsupervised HMM trained strictly on train_pages via batched log-space
    Baum-Welch EM (Dirichlet initialization + Laplace smoothing) and evaluated
    strictly OUT-OF-SAMPLE on test_pages.
    """
    train_toks, test_toks, train_pages, test_pages = _split_train_test_pages(corpus)
    train_paras = _group_paragraphs(train_toks)
    test_paras = _group_paragraphs(test_toks)

    if not train_toks or not test_toks:
        return {
            "n_states": 0,
            "vocab_size": 0,
            "hmm_xent_bits": 0.0,
            "unigram_xent_bits": 0.0,
            "hmm_syntactic_gain_bits": 0.0,
            "hmm_gain_pct": 0.0,
            "hmm_state_asymmetry_jsd": 0.0,
            "state_profiles": [],
            "top_state_bigrams": [],
            "top_state_trigrams": [],
        }

    # Build vocabulary strictly from TRAIN (+ 1 shared <UNK> symbol at index V)
    train_wc = collections.Counter(t.word for t in train_toks)
    vocab_list = [w for w, c in train_wc.most_common(top_v) if c >= 2]
    if not vocab_list:
        vocab_list = [w for w, _ in train_wc.most_common(top_v)]
    V = len(vocab_list)
    UNK_ID = V
    M = V + 1
    v_to_id = {w: i for i, w in enumerate(vocab_list)}

    S = max(2, min(n_states, M))

    train_seqs = [
        np.fromiter((v_to_id.get(t.word, UNK_ID) for t in p), dtype=np.int64, count=len(p))
        for p in train_paras
        if p
    ]
    test_seqs = [
        np.fromiter((v_to_id.get(t.word, UNK_ID) for t in p), dtype=np.int64, count=len(p))
        for p in test_paras
        if p
    ]

    obs_tr, len_tr, _ = _pack_sequences(train_seqs)
    obs_te, len_te, _ = _pack_sequences(test_seqs)
    n_train_tokens = int(len_tr.sum())
    n_test_tokens = int(len_te.sum())

    # Precompute sequence masks & active counts once outside EM loop
    P_tr, L_tr = obs_tr.shape
    active_tr = np.searchsorted(-len_tr, -np.arange(L_tr), side="left") if L_tr > 0 else np.empty(0, dtype=np.int64)
    valid_tr = np.arange(L_tr)[None, :] < len_tr[:, None]
    flat_obs_tr = obs_tr[valid_tr]
    flat_seq_ids_tr = np.repeat(np.arange(P_tr, dtype=np.int64), len_tr)

    _, L_te = obs_te.shape
    active_te = np.searchsorted(-len_te, -np.arange(L_te), side="left") if L_te > 0 else np.empty(0, dtype=np.int64)

    # Smoothing constants (Laplace; smooth_B=0.35 prevents rare-word overfitting on held-out pages)
    smooth_pi = 1e-2
    smooth_A = 1e-2
    smooth_B = 0.35

    # Empirical unigram distribution on TRAIN (exact same M-symbol observation space!)
    uni_counts = np.zeros(M, dtype=np.float64)
    for seq in train_seqs:
        uni_counts += np.bincount(seq, minlength=M)
    p_uni = (uni_counts + smooth_B) / (uni_counts.sum() + M * smooth_B)
    log2_uni = np.log2(p_uni)

    # Held-out unigram baseline cross-entropy in bits/token
    test_uni_nll = 0.0
    for seq in test_seqs:
        test_uni_nll -= float(np.sum(log2_uni[seq]))
    unigram_xent_bits = test_uni_nll / max(1, n_test_tokens)

    # Symmetry-breaking Dirichlet initialization (frequency-weighted Dirichlet for B
    # escapes the symmetric unigram saddle point immediately on iteration 1!)
    rng = np.random.default_rng(seed)
    pi = rng.dirichlet(np.full(S, 1.0))
    A = rng.dirichlet(np.full(S, 0.8), size=S)
    B_weights = rng.gamma(shape=0.5, scale=1.0, size=(S, M))
    B = (p_uni[None, :] + 1e-5) * B_weights
    B /= B.sum(axis=1, keepdims=True)

    log_pi = np.log(np.maximum(pi, 1e-300))
    log_A = np.log(np.maximum(A, 1e-300))
    log_B = np.log(np.maximum(B, 1e-300))
    log_BT = np.ascontiguousarray(log_B.T)

    train_xent_history: List[float] = []
    inv_ln2 = 1.0 / math.log(2.0)

    # Batched Log-Space Baum-Welch EM
    for _it in range(n_iter):
        alpha, seq_ll = _batched_log_forward(obs_tr, len_tr, active_tr, log_pi, log_A, log_BT)
        train_xent = float(-seq_ll.sum() * inv_ln2 / max(1, n_train_tokens))
        train_xent_history.append(round(train_xent, 4))

        pi_acc, A_acc, B_acc = _batched_log_backward_and_accumulate(
            obs_tr, active_tr, valid_tr, flat_obs_tr, flat_seq_ids_tr,
            log_A, log_BT, alpha, seq_ll,
        )

        # Laplace-smoothed M-step
        pi = (pi_acc + smooth_pi) / (pi_acc.sum() + S * smooth_pi)
        A = (A_acc + smooth_A) / (A_acc.sum(axis=1, keepdims=True) + S * smooth_A)
        B = (B_acc + smooth_B) / (B_acc.sum(axis=1, keepdims=True) + M * smooth_B)

        log_pi = np.log(np.maximum(pi, 1e-300))
        log_A = np.log(np.maximum(A, 1e-300))
        log_B = np.log(np.maximum(B, 1e-300))
        log_BT = np.ascontiguousarray(log_B.T)

    # Strictly OUT-OF-SAMPLE evaluation on test_pages
    _, test_seq_ll = _batched_log_forward(obs_te, len_te, active_te, log_pi, log_A, log_BT)
    hmm_xent_bits = float(-test_seq_ll.sum() * inv_ln2 / max(1, n_test_tokens))
    hmm_syntactic_gain_bits = unigram_xent_bits - hmm_xent_bits
    hmm_gain_pct = 100.0 * hmm_syntactic_gain_bits / max(1e-9, unigram_xent_bits)

    # State transition directional asymmetry: JSD(A || A^T)
    hmm_state_asymmetry_jsd = _js_divergence(A.flatten(), A.T.flatten())

    # Viterbi decoding on test_pages
    viterbi_paths = [_viterbi_decode(seq, log_pi, log_A, log_B) for seq in test_seqs]

    # Canonical state ordering by descending Viterbi occupancy on test_pages
    occ = np.zeros(S, dtype=np.int64)
    for path in viterbi_paths:
        occ += np.bincount(path, minlength=S)
    state_order = np.argsort(-occ)
    inv_order = np.empty(S, dtype=np.int64)
    inv_order[state_order] = np.arange(S)

    pi = pi[state_order]
    A = A[np.ix_(state_order, state_order)]
    B = B[state_order, :]
    occ = occ[state_order]
    viterbi_paths = [inv_order[p] for p in viterbi_paths]

    # Viterbi transition counts, bigrams, trigrams, and positional slots on test_pages
    v_trans = np.zeros((S, S), dtype=np.float64)
    bi_counts = collections.Counter()
    bi_examples: Dict[Tuple[int, int], List[str]] = collections.defaultdict(list)
    tri_counts = collections.Counter()
    tri_examples: Dict[Tuple[int, int, int], List[str]] = collections.defaultdict(list)
    state_slots: Dict[int, collections.Counter] = collections.defaultdict(collections.Counter)

    non_empty_test_paras = [p for p in test_paras if p]
    for para_toks, path in zip(non_empty_test_paras, viterbi_paths):
        L = len(path)
        for i in range(L):
            state_slots[int(path[i])][para_toks[i].slot] += 1
        for i in range(L - 1):
            s1, s2 = int(path[i]), int(path[i + 1])
            v_trans[s1, s2] += 1.0
            key2 = (s1, s2)
            bi_counts[key2] += 1
            if len(bi_examples[key2]) < 3:
                bi_examples[key2].append(f"{para_toks[i].word} {para_toks[i+1].word}")
        for i in range(L - 2):
            s1, s2, s3 = int(path[i]), int(path[i + 1]), int(path[i + 2])
            key3 = (s1, s2, s3)
            tri_counts[key3] += 1
            if len(tri_examples[key3]) < 3:
                tri_examples[key3].append(
                    f"{para_toks[i].word} {para_toks[i+1].word} {para_toks[i+2].word}"
                )

    viterbi_asymmetry_jsd = _js_divergence(v_trans.flatten(), v_trans.T.flatten())

    p_state = occ / max(1.0, float(occ.sum()))
    tot_bi = max(1, sum(bi_counts.values()))
    tot_tri = max(1, sum(tri_counts.values()))

    top_state_bigrams = []
    for (s1, s2), cnt in bi_counts.most_common(25):
        exp = float(p_state[s1] * p_state[s2] * tot_bi)
        top_state_bigrams.append(
            {
                "bigram": f"S{s1} -> S{s2}",
                "count": int(cnt),
                "lift": round(cnt / max(1e-9, exp), 2),
                "examples": bi_examples[(s1, s2)],
            }
        )
    top_state_bigrams.sort(key=lambda x: (-x["count"], -x["lift"]))

    top_state_trigrams = []
    for (s1, s2, s3), cnt in tri_counts.most_common(40):
        if cnt < 5 and tot_tri >= 300:
            continue
        exp = float(p_state[s1] * p_state[s2] * p_state[s3] * tot_tri)
        top_state_trigrams.append(
            {
                "trigram": f"S{s1} -> S{s2} -> S{s3}",
                "count": int(cnt),
                "lift": round(cnt / max(1e-9, exp), 2),
                "examples": tri_examples[(s1, s2, s3)],
            }
        )
    top_state_trigrams.sort(key=lambda x: (-x["lift"], -x["count"]))

    # State profiles: top emitted words + top outgoing transitions + slot biases
    state_profiles: List[dict] = []
    for s in range(S):
        word_probs = B[s, :V]
        top_w_ids = np.argsort(-word_probs)[:10]
        top_emitted = [
            {"word": vocab_list[int(wid)], "prob": round(float(word_probs[wid]), 4)}
            for wid in top_w_ids
            if word_probs[wid] > 0.0
        ]
        top_out_ids = np.argsort(-A[s])[:3]
        top_outgoing = [
            {"target_state": f"S{int(tid)}", "prob": round(float(A[s, tid]), 3)}
            for tid in top_out_ids
        ]
        sl = state_slots[s]
        sl_tot = max(1, sum(sl.values()))
        state_profiles.append(
            {
                "state_id": f"S{s}",
                "test_occupancy_pct": round(100.0 * float(occ[s]) / max(1, n_test_tokens), 2),
                "unk_prob": round(float(B[s, UNK_ID]), 4),
                "top_emitted_words": top_emitted,
                "top_outgoing_states": top_outgoing,
                "p_start_pct": round(100.0 * sl["P_START"] / sl_tot, 1),
                "l_start_pct": round(100.0 * sl["L_START"] / sl_tot, 1),
                "l_end_pct": round(100.0 * (sl["L_END"] + sl["P_END"]) / sl_tot, 1),
            }
        )

    return {
        "n_states": S,
        "vocab_size": V,
        "n_iter": n_iter,
        "n_train_tokens": n_train_tokens,
        "n_test_tokens": n_test_tokens,
        "test_unk_rate": round(float(np.mean([np.mean(s == UNK_ID) for s in test_seqs])), 4),
        "hmm_xent_bits": round(float(hmm_xent_bits), 4),
        "unigram_xent_bits": round(float(unigram_xent_bits), 4),
        "hmm_syntactic_gain_bits": round(float(hmm_syntactic_gain_bits), 4),
        "hmm_gain_pct": round(float(hmm_gain_pct), 2),
        "hmm_state_asymmetry_jsd": round(float(hmm_state_asymmetry_jsd), 4),
        "hmm_viterbi_asymmetry_jsd": round(float(viterbi_asymmetry_jsd), 4),
        "train_xent_start_bits": train_xent_history[0] if train_xent_history else 0.0,
        "train_xent_end_bits": train_xent_history[-1] if train_xent_history else 0.0,
        "state_profiles": state_profiles,
        "top_state_bigrams": top_state_bigrams[:15],
        "top_state_trigrams": top_state_trigrams[:15],
        "transition_matrix": [[round(float(x), 4) for x in row] for row in A],
    }


# =============================================================================
# ENGINE 3: FALSE-SPACE / SPLIT-WORD DETECTOR
# =============================================================================

def detect_split_words(corpus: Any, min_pair_count: int = 15, top_k: int = 25) -> dict:
    """
    Tests whether frequent adjacent within-line pairs (A, B) behave like ONE split
    word (false space) vs TWO independent grammatical words.
    """
    toks = corpus.tokens
    n_toks = len(toks)

    pair_counts: collections.Counter = collections.Counter()
    left_counts: collections.Counter = collections.Counter()
    right_counts: collections.Counter = collections.Counter()
    n_pairs = 0

    # Pass 1: count all within-line adjacent pairs (A, B)
    for i in range(n_toks - 1):
        t1 = toks[i]
        t2 = toks[i + 1]
        if t1.line_idx == t2.line_idx and t1.page_id == t2.page_id:
            w1, w2 = t1.word, t2.word
            pair_counts[(w1, w2)] += 1
            left_counts[w1] += 1
            right_counts[w2] += 1
            n_pairs += 1

    if n_pairs == 0:
        return {
            "n_total_within_line_pairs": 0,
            "n_frequent_pairs": 0,
            "n_high_cohesion_pairs": 0,
            "mean_top20_pmi": 0.0,
            "mean_top20_cohesion": 0.0,
            "frac_high_cohesion_pairs": 0.0,
            "top_pairs": [],
            "top_freq_pairs": [],
        }

    freq_pair_set = {pair for pair, cnt in pair_counts.items() if cnt >= min_pair_count}

    # Pass 2: collect left/right external contexts strictly for frequent pairs
    left_ctx: Dict[Tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    right_ctx: Dict[Tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)

    for i in range(n_toks - 1):
        t1 = toks[i]
        t2 = toks[i + 1]
        if t1.line_idx == t2.line_idx and t1.page_id == t2.page_id:
            pair = (t1.word, t2.word)
            if pair in freq_pair_set:
                if i > 0 and toks[i - 1].line_idx == t1.line_idx and toks[i - 1].page_id == t1.page_id:
                    left_ctx[pair][toks[i - 1].word] += 1
                else:
                    left_ctx[pair]["<LINE_START>"] += 1

                if i + 2 < n_toks and toks[i + 2].line_idx == t2.line_idx and toks[i + 2].page_id == t2.page_id:
                    right_ctx[pair][toks[i + 2].word] += 1
                else:
                    right_ctx[pair]["<LINE_END>"] += 1

    records: List[dict] = []
    n_high_cohesion = 0

    for (a, b) in freq_pair_set:
        cnt = pair_counts[(a, b)]
        c_l = left_counts[a]
        c_r = right_counts[b]
        rev_cnt = pair_counts.get((b, a), 0)

        pmi = math.log2((cnt * n_pairs) / max(1.0, float(c_l * c_r)))
        forward_cond = cnt / max(1, c_l)   # P(B | A)
        backward_cond = cnt / max(1, c_r)  # P(A | B)
        stickiness = max(forward_cond, backward_cond)
        reverse_ratio = cnt / float(rev_cnt + 1)
        non_rev = cnt / float(cnt + rev_cnt)

        l_ent = _entropy_bits(list(left_ctx[(a, b)].values()))
        r_ent = _entropy_bits(list(right_ctx[(a, b)].values()))

        # Cohesion score: high positive PMI * strong directional stickiness * non-reversibility
        cohesion_score = max(0.0, pmi) * stickiness * non_rev
        is_high = (pmi >= 2.5) and (stickiness >= 0.25)
        if is_high:
            n_high_cohesion += 1

        records.append(
            {
                "pair": f"{a} {b}",
                "left": a,
                "right": b,
                "count": int(cnt),
                "reverse_count": int(rev_cnt),
                "pmi": round(float(pmi), 4),
                "forward_cond": round(float(forward_cond), 4),
                "backward_cond": round(float(backward_cond), 4),
                "reverse_ratio": round(float(reverse_ratio), 2),
                "left_branch_entropy": round(float(l_ent), 3),
                "right_branch_entropy": round(float(r_ent), 3),
                "cohesion_score": round(float(cohesion_score), 4),
                "is_high_cohesion": bool(is_high),
            }
        )

    records_by_cohesion = sorted(records, key=lambda r: (-r["cohesion_score"], -r["pmi"], -r["count"]))
    records_by_freq = sorted(records, key=lambda r: (-r["count"], -r["cohesion_score"]))

    top20 = records_by_cohesion[:20]
    mean_top20_pmi = float(np.mean([r["pmi"] for r in top20])) if top20 else 0.0
    mean_top20_cohesion = float(np.mean([r["cohesion_score"] for r in top20])) if top20 else 0.0
    mean_all_pmi = float(np.mean([r["pmi"] for r in records])) if records else 0.0
    frac_high = n_high_cohesion / max(1, len(records))

    return {
        "min_pair_count": min_pair_count,
        "n_total_within_line_pairs": n_pairs,
        "n_frequent_pairs": len(records),
        "n_high_cohesion_pairs": n_high_cohesion,
        "mean_top20_pmi": round(mean_top20_pmi, 4),
        "mean_top20_cohesion": round(mean_top20_cohesion, 4),
        "mean_all_frequent_pmi": round(mean_all_pmi, 4),
        "frac_high_cohesion_pairs": round(float(frac_high), 4),
        "top_pairs": records_by_cohesion[:top_k],
        "top_freq_pairs": records_by_freq[:15],
    }


# =============================================================================
# ENGINE 4: MONTEMURRO-ZANETTE SEMANTIC INFORMATION & BURSTINESS ENGINE
# =============================================================================

def _exact_hypergeom_expected_entropy(n: int, page_lens: np.ndarray, N: int) -> float:
    """
    Exact analytical expected entropy H_rand(n) (in bits) under uniform random
    placement (without replacement) of n occurrences across pages of lengths page_lens.
    By linearity of expectation:
      H_rand(n) = -sum_j sum_{k=1}^{min(n, L_j)} P(n_j = k) * (k/n) * log2(k/n)
    where n_j ~ Hypergeometric(N, L_j, n).
    Strictly page-order-independent and deterministic (zero Monte Carlo noise!).
    """
    if n <= 1 or N <= 1 or len(page_lens) <= 1:
        return 0.0
    if n >= N:
        return _entropy_bits(page_lens)

    max_k = int(min(n, int(page_lens.max())))
    if max_k <= 0:
        return 0.0

    # Precompute k terms: k in 1..max_k
    ks = np.arange(1, max_k + 1, dtype=np.float64)  # (K,)
    p_k = ks / float(n)
    w_k = -p_k * np.log2(p_k)  # (K,)

    # Broadcast over pages (P, 1) and k (1, K)
    L = page_lens.astype(np.float64)[:, None]  # (P, 1)
    K = ks[None, :]                            # (1, K)
    N_minus_L = float(N) - L                   # (P, 1)
    n_minus_K = float(n) - K                   # (1, K)

    # Valid support: 1 <= k <= L_j and 0 <= n - k <= N - L_j
    valid = (K <= L) & (n_minus_K >= 0.0) & (n_minus_K <= N_minus_L)
    if not np.any(valid):
        return 0.0

    log_denom = float(gammaln(N + 1.0) - gammaln(n + 1.0) - gammaln(N - n + 1.0))

    # Compute gammaln safely only on valid cells
    Lv = np.broadcast_to(L, valid.shape)[valid]
    Kv = np.broadcast_to(K, valid.shape)[valid]
    NLv = np.broadcast_to(N_minus_L, valid.shape)[valid]
    nKv = np.broadcast_to(n_minus_K, valid.shape)[valid]
    wv = np.broadcast_to(w_k[None, :], valid.shape)[valid]

    log_c1 = gammaln(Lv + 1.0) - gammaln(Kv + 1.0) - gammaln(Lv - Kv + 1.0)
    log_c2 = gammaln(NLv + 1.0) - gammaln(nKv + 1.0) - gammaln(NLv - nKv + 1.0)
    log_pmf = log_c1 + log_c2 - log_denom

    # Exponentiate cleanly (values < -700 contribute 0)
    pmf = np.exp(np.clip(log_pmf, -700.0, 0.0))
    val = float(np.sum(pmf * wv))
    return 0.0 if (not math.isfinite(val) or val < 0.0) else val


def run_montemurro_zanette(
    corpus: Any,
    min_freq: int = 15,
    word_to_class: Optional[Dict[str, int]] = None,
) -> dict:
    """
    Strictly page-order-independent Montemurro & Zanette (2013) semantic information
    engine: I_MZ(w) = H_rand(w) - H_obs(w) across pages (exact hypergeometric null
    matching page lengths).
    High I_MZ(w) -> bursty/clustered semantic content word (e.g., 'qol').
    Near-zero I_MZ(w) -> flat grammatical function word (e.g., 'daiin', 'chedy', 'ol').
    """
    toks = corpus.tokens
    N = len(toks)
    if N == 0:
        return {
            "min_freq": min_freq,
            "n_pages": 0,
            "n_words_evaluated": 0,
            "mean_mz_info_bits": 0.0,
            "p90_mz_info_bits": 0.0,
            "top_content_words": [],
            "top_function_words": [],
        }

    # Accumulate page lengths and per-word counts strictly as unordered maps (page-order independent!)
    page_len_map: collections.Counter = collections.Counter()
    word_page_counts: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    word_sec_counts: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    word_slot_counts: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    word_totals: collections.Counter = collections.Counter()

    for t in toks:
        w = t.word
        page_len_map[t.page_id] += 1
        word_page_counts[w][t.page_id] += 1
        word_sec_counts[w][t.section] += 1
        word_slot_counts[w][t.slot] += 1
        word_totals[w] += 1

    # Sort page lengths canonically (pure multiset — 100% invariant to page ordering!)
    page_lens = np.array(sorted(page_len_map.values()), dtype=np.int64)
    n_pages = len(page_lens)

    # Cache exact H_rand(n) by distinct frequency n
    h_rand_cache: Dict[int, float] = {}

    entries: List[dict] = []
    for w, freq in word_totals.items():
        if freq < min_freq:
            continue
        if freq not in h_rand_cache:
            h_rand_cache[freq] = _exact_hypergeom_expected_entropy(freq, page_lens, N)
        h_rand = h_rand_cache[freq]
        h_obs = _entropy_bits(list(word_page_counts[w].values()))
        mz_info = h_rand - h_obs

        dom_sec, dom_sec_cnt = word_sec_counts[w].most_common(1)[0]
        dom_slot, dom_slot_cnt = word_slot_counts[w].most_common(1)[0]
        b_cid = word_to_class.get(w) if word_to_class is not None else None

        entries.append(
            {
                "word": w,
                "freq": int(freq),
                "mz_info_bits": round(float(mz_info), 4),
                "h_obs_bits": round(float(h_obs), 4),
                "h_rand_bits": round(float(h_rand), 4),
                "n_pages": len(word_page_counts[w]),
                "page_frac": round(len(word_page_counts[w]) / max(1, n_pages), 3),
                "dominant_section": dom_sec,
                "dominant_section_pct": round(100.0 * dom_sec_cnt / freq, 1),
                "dominant_slot": dom_slot,
                "dominant_slot_pct": round(100.0 * dom_slot_cnt / freq, 1),
                "brown_class": f"B{b_cid}" if b_cid is not None else None,
            }
        )

    if not entries:
        return {
            "min_freq": min_freq,
            "n_pages": n_pages,
            "n_words_evaluated": 0,
            "mean_mz_info_bits": 0.0,
            "median_mz_info_bits": 0.0,
            "p90_mz_info_bits": 0.0,
            "p95_mz_info_bits": 0.0,
            "weighted_mean_mz_info_bits": 0.0,
            "frac_high_info_gt_0_5": 0.0,
            "frac_flat_lt_0_1": 0.0,
            "top_content_words": [],
            "top_function_words": [],
        }

    mz_vals = np.array([e["mz_info_bits"] for e in entries], dtype=np.float64)
    freqs = np.array([e["freq"] for e in entries], dtype=np.float64)

    mean_mz = float(np.mean(mz_vals))
    median_mz = float(np.median(mz_vals))
    p25_mz = float(np.percentile(mz_vals, 25))
    p90_mz = float(np.percentile(mz_vals, 90))
    p95_mz = float(np.percentile(mz_vals, 95))
    w_mean_mz = float(np.sum(mz_vals * freqs) / max(1.0, float(np.sum(freqs))))

    # Top content words: highest semantic clustering I_MZ(w)
    by_content = sorted(entries, key=lambda e: (-e["mz_info_bits"], -e["freq"]))

    # Top function words: flattest high-frequency grammatical core
    # Threshold adapts cleanly to corpus scale while strongly favoring near-zero I_MZ
    flat_thresh = max(0.15, p25_mz)
    flat_pool = [e for e in entries if e["mz_info_bits"] <= flat_thresh]
    if len(flat_pool) < 20:
        flat_pool = sorted(entries, key=lambda e: (e["mz_info_bits"], -e["freq"]))[:25]
    by_function = sorted(flat_pool, key=lambda e: (-e["freq"], e["mz_info_bits"]))

    # Top-50 frequent words vs Rank 51..200 semantic info gap (page-order-independent!)
    by_freq = sorted(entries, key=lambda e: -e["freq"])
    top50_mz = float(np.mean([e["mz_info_bits"] for e in by_freq[:50]])) if by_freq else 0.0
    mid_mz = float(np.mean([e["mz_info_bits"] for e in by_freq[50:200]])) if len(by_freq) > 50 else 0.0

    return {
        "min_freq": min_freq,
        "n_pages": n_pages,
        "n_words_evaluated": len(entries),
        "mean_mz_info_bits": round(mean_mz, 4),
        "median_mz_info_bits": round(median_mz, 4),
        "p90_mz_info_bits": round(p90_mz, 4),
        "p95_mz_info_bits": round(p95_mz, 4),
        "weighted_mean_mz_info_bits": round(w_mean_mz, 4),
        "top50_freq_mean_mz_bits": round(top50_mz, 4),
        "rank51_200_mean_mz_bits": round(mid_mz, 4),
        "frac_high_info_gt_0_5": round(float(np.mean(mz_vals >= 0.5)), 4),
        "frac_flat_lt_0_1": round(float(np.mean(mz_vals <= 0.1)), 4),
        "top_content_words": by_content[:20],
        "top_function_words": by_function[:20],
    }


# =============================================================================
# SELF-TEST (DIRECT ON ZL3b-n.txt IF PRESENT, ELSE SYNTHETIC GRAMMAR CORPUS)
# =============================================================================

def _check_no_nans(obj: Any, path: str = "root") -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise AssertionError(f"Non-finite float at {path}: {obj}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _check_no_nans(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for idx, v in enumerate(obj):
            _check_no_nans(v, f"{path}[{idx}]")


def _load_minimal_zl3b_b(path: Path) -> Any:
    """Minimal self-contained IVTFF loader for self-test (no external imports)."""
    import re
    from dataclasses import dataclass

    @dataclass
    class _Tok:
        word: str
        section: str
        page_id: str
        para_idx: int
        line_idx: int
        pos_in_line: int
        line_len: int
        is_para_start: bool
        is_para_end: bool

        @property
        def slot(self) -> str:
            if self.is_para_start and self.pos_in_line == 0:
                return "P_START"
            if self.is_para_end and self.pos_in_line == self.line_len - 1:
                return "P_END"
            if self.pos_in_line == 0:
                return "L_START"
            if self.pos_in_line == self.line_len - 1:
                return "L_END"
            return "MID"

    @dataclass
    class _Corpus:
        name: str
        tokens: List[_Tok]
        pages: List[str]

    folio_re = re.compile(r"^<(f\d+[rv]\d*)>\s+<!([^>]*)>")
    line_re = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([^>]+)>\s+(.*)$")
    kv_re = re.compile(r"\$([A-Z])=([A-Za-z0-9]+)")

    cur_folio = None
    meta: Dict[str, str] = {}
    raw_lines: List[Tuple[str, str, str, List[str]]] = []

    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            mh = folio_re.match(line)
            if mh:
                cur_folio = mh.group(1)
                meta = dict(kv_re.findall(mh.group(2)))
                continue
            ml = line_re.match(line)
            if ml and cur_folio:
                folio, _ln, loc, text = ml.groups()
                if meta.get("L", "?") != "B" or "P" not in loc:
                    continue
                s = re.sub(r"<![^>]*>", "", text)
                s = re.sub(r"<[^>]*>", "", s)
                s = re.sub(r"\[([^:\]]+):[^\]]*\]", r"\1", s)
                s = re.sub(r"@\d+;", "", s).replace("{", "").replace("}", "")
                words = [
                    re.sub(r"[^a-z]", "", p.lower())
                    for p in re.split(r"[.,\s]+", s.strip())
                    if "?" not in p
                ]
                words = [w for w in words if w]
                if words:
                    raw_lines.append((folio, meta.get("I", "?"), loc, words))

    tokens: List[_Tok] = []
    pages: List[str] = []
    p_set = set()
    para_idx = 0
    for idx, (folio, sec, loc, words) in enumerate(raw_lines):
        if folio not in p_set:
            p_set.add(folio)
            pages.append(folio)
        is_ps = loc.startswith("@") or loc.startswith("*")
        if is_ps:
            para_idx += 1
        is_pe = loc.startswith("=")
        if not is_pe and idx + 1 < len(raw_lines):
            nf, _, nl, _ = raw_lines[idx + 1]
            if nf != folio or nl.startswith("@") or nl.startswith("*"):
                is_pe = True
        elif idx + 1 == len(raw_lines):
            is_pe = True
        L = len(words)
        for pos, w in enumerate(words):
            tokens.append(_Tok(w, sec, folio, para_idx, idx, pos, L, is_ps, is_pe))

    return _Corpus("Voynich B (ZL3b)", tokens, pages)


def _build_synthetic_corpus() -> Any:
    """Fallback synthetic corpus with clear syntax, a split word, and topic words."""
    from dataclasses import dataclass

    @dataclass
    class _Tok:
        word: str
        section: str
        page_id: str
        para_idx: int
        line_idx: int
        pos_in_line: int
        line_len: int
        is_para_start: bool
        is_para_end: bool

        @property
        def slot(self) -> str:
            if self.is_para_start and self.pos_in_line == 0:
                return "P_START"
            if self.is_para_end and self.pos_in_line == self.line_len - 1:
                return "P_END"
            if self.pos_in_line == 0:
                return "L_START"
            if self.pos_in_line == self.line_len - 1:
                return "L_END"
            return "MID"

    @dataclass
    class _Corpus:
        name: str
        tokens: List[_Tok]
        pages: List[str]

    rng = np.random.default_rng(7)
    dets = ["la", "le", "un", "de"]
    verbs = ["est", "fait", "donne", "porte", "prend"]
    topic_nouns = [
        ["herba", "radix", "folium", "flos"],
        ["stella", "luna", "solis", "orbis"],
        ["aqua", "balneum", "fons", "calida"],
    ]
    tokens: List[_Tok] = []
    pages: List[str] = []
    para_idx = 0
    line_idx = 0
    for p in range(30):
        pid = f"p{p:02d}"
        pages.append(pid)
        sec_i = p % 3
        sec = f"S{sec_i}"
        for pa in range(4):
            para_idx += 1
            for li in range(4):
                line_idx += 1
                ws: List[str] = []
                for _ in range(3):
                    ws.append(str(rng.choice(dets)))
                    if rng.random() < 0.25:
                        ws.extend(["sp", "lit"])  # artificial split word!
                    else:
                        ws.append(str(rng.choice(topic_nouns[sec_i])))
                    ws.append(str(rng.choice(verbs)))
                L = len(ws)
                for pos, w in enumerate(ws):
                    tokens.append(_Tok(w, sec, pid, para_idx, line_idx, pos, L, li == 0, li == 3))
    return _Corpus("Synthetic Grammar Control", tokens, pages)


if __name__ == "__main__":
    zl_path = Path(r".\voynich_20261028\data\ZL3b-n.txt")
    t_total = time.perf_counter()
    if zl_path.exists():
        corpus = _load_minimal_zl3b_b(zl_path)
    else:
        corpus = _build_synthetic_corpus()

    print(f"=== Self-Test on {corpus.name}: {len(corpus.tokens)} tokens, {len(corpus.pages)} pages ===")

    t0 = time.perf_counter()
    brown = run_brown_clustering(corpus, top_v=200, n_classes=12)
    t_brown = time.perf_counter() - t0
    _check_no_nans(brown, "brown")
    print(
        f"[1/4] Brown Clustering ({t_brown:.2f}s): "
        f"intra_MI={brown['brown_mi_intra_line']:.4f}b (raw={brown['brown_mi_intra_line_raw']:.4f}), "
        f"cross_MI={brown['brown_mi_cross_line']:.4f}b (raw={brown['brown_mi_cross_line_raw']:.4f}, p={brown['brown_cross_line_p_value']:.3f}), "
        f"asym_JSD={brown['brown_asymmetry_jsd']:.4f}, "
        f"lags={brown['brown_mi_lags']}"
    )
    print(
        "      Sample bitstrings:",
        [(c["class_id"], c["bitstring"], c["top_words"][:3]) for c in brown["class_profiles"][:5]],
    )

    t0 = time.perf_counter()
    hmm = run_hmm_grammar(corpus, n_states=10, top_v=250, n_iter=30, seed=42)
    t_hmm = time.perf_counter() - t0
    _check_no_nans(hmm, "hmm")
    print(
        f"[2/4] Discrete HMM ({t_hmm:.2f}s): "
        f"unigram_xent={hmm['unigram_xent_bits']:.4f}b, "
        f"hmm_xent={hmm['hmm_xent_bits']:.4f}b, "
        f"gain={hmm['hmm_syntactic_gain_bits']:+.4f}b ({hmm['hmm_gain_pct']:+.2f}%), "
        f"asym_JSD={hmm['hmm_state_asymmetry_jsd']:.4f}"
    )

    t0 = time.perf_counter()
    splits = detect_split_words(corpus, min_pair_count=15, top_k=25)
    t_splits = time.perf_counter() - t0
    _check_no_nans(splits, "splits")
    print(
        f"[3/4] Split-Word Detector ({t_splits:.2f}s): "
        f"freq_pairs={splits['n_frequent_pairs']}, "
        f"mean_top20_pmi={splits['mean_top20_pmi']:.4f}, "
        f"frac_high_cohesion={splits['frac_high_cohesion_pairs']:.4f}"
    )
    print(
        "      Top 5 cohesive pairs:",
        [(p["pair"], p["count"], p["pmi"], p["cohesion_score"]) for p in splits["top_pairs"][:5]],
    )

    t0 = time.perf_counter()
    mz = run_montemurro_zanette(corpus, min_freq=15, word_to_class=brown["word_to_class"])
    t_mz = time.perf_counter() - t0
    _check_no_nans(mz, "mz")
    print(
        f"[4/4] Montemurro-Zanette ({t_mz:.2f}s): "
        f"n_words={mz['n_words_evaluated']}, "
        f"mean_I_MZ={mz['mean_mz_info_bits']:.4f}b, "
        f"p90_I_MZ={mz['p90_mz_info_bits']:.4f}b"
    )
    print(
        "      Top 5 content words:",
        [(w["word"], w["freq"], w["mz_info_bits"], w["dominant_section"], w["brown_class"]) for w in mz["top_content_words"][:5]],
    )
    print(
        "      Top 5 function words:",
        [(w["word"], w["freq"], w["mz_info_bits"], w["dominant_section"], w["brown_class"]) for w in mz["top_function_words"][:5]],
    )

    # Verify page-order independence of Montemurro-Zanette!
    rev_corpus = type(corpus)(corpus.name, list(reversed(corpus.tokens)), list(reversed(corpus.pages)))
    mz_rev = run_montemurro_zanette(rev_corpus, min_freq=15, word_to_class=brown["word_to_class"])
    assert mz["mean_mz_info_bits"] == mz_rev["mean_mz_info_bits"], "MZ must be strictly page-order independent!"
    assert mz["p90_mz_info_bits"] == mz_rev["p90_mz_info_bits"], "MZ p90 must be strictly page-order independent!"

    elapsed = time.perf_counter() - t_total
    print(f"=== ALL 4 ENGINES PASSED (zero NaNs, page-order invariance verified) in {elapsed:.2f}s ===")
