#!/usr/bin/env python3
"""Independent Audit Script 2: Exhaustive Counter-Audit of M2 (R_conj).

Addresses Critical Verification #1:
1. Inspects Step 2's `build_graphical_lemma_map` (star clustering) vs:
   - raw types (no Lev<=1 merging)
   - single-linkage connected components (Lev<=1) -> measures mega-cluster chaining!
   - exact diameter<=1 cliques (complete-linkage greedy)
   - hub-protected rare-only Lev<=1 clustering (prevents high-df hubs df>=5 from swallowing rare df<=4 words!)
   - length-guarded star (only merge len>=5)
   - non-chaining slot-orthographic normalizer (only -m/-g->-n, ee->e, ii->i, etc.)
2. Measures cluster-size distributions and EXACT rare-type survival/swallowing rates on ZL3b-n and IT2a-n.
3. Checks the formula discrepancy in Step 2's `metrics.py:438 vs 489` (obs_unadj vs u_p).
4. Runs the FULL 2x2 ABLATION across:
   - Datasets: ZL_full, ZL_aligned, IT (all words + prose-only sensitivity)
   - Panels: global 11 strata, Herbal A, Quire M, Quire T, and fRos (H4) vs f85-86 (H2)
   - Conditions: (i) raw rare_tfidf, (ii) Lev<=1 ONLY (all 6 variants), (iii) morph_L1 ONLY, (iv) BOTH together.
   All with 5,000 exact intra-stratum permutations!
5. Inspects the concrete rare words driving Herbal A (p=0.0046) and Quire T (p=0.031/0.0086) in Study 1!
6. Diagnoses why M2 had only 31% TPR / 9.5% FPR in Phase B and tests whether a clean non-chaining/
   hub-protected definition + genuine per-bifolio topical differentiation restores power and/or
   changes the Voynich verdict (including Intermediate "thematic catalogue").
"""

from __future__ import annotations

import json
import math
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")

sys.path.insert(0, str(STEP2_DIR))
import generators as G  # noqa: E402
import invariants as INV  # noqa: E402
import metrics as M  # noqa: E402
import parser_clean as P  # noqa: E402


# ---------------------------------------------------------------------------
# Clustering / Lemmatization methods to compare
# ---------------------------------------------------------------------------

def _lev1_neighbors_graph(vocab: Sequence[str], min_len: int = 3) -> Dict[str, Set[str]]:
    """Build exact undirected Lev==1 adjacency graph using 1-deletion SymSpell index."""
    by_del: Dict[str, List[str]] = defaultdict(list)
    vset = [w for w in vocab if len(w) >= min_len]
    for w in vset:
        by_del[w].append(w)
        for k in range(len(w)):
            by_del[w[:k] + w[k + 1 :]].append(w)
    adj: Dict[str, Set[str]] = {w: set() for w in vocab}
    for bucket in by_del.values():
        if len(bucket) < 2:
            continue
        # Only check pairs within bucket; bucket sizes are small except short deletions
        n = len(bucket)
        for i in range(n):
            wi = bucket[i]
            for j in range(i + 1, n):
                wj = bucket[j]
                if wi != wj and wj not in adj[wi] and M.levenshtein_le1(wi, wj):
                    adj[wi].add(wj)
                    adj[wj].add(wi)
    return adj


def map_raw(word_counts: Counter, leaf_df: Counter) -> Dict[str, str]:
    return {w: w for w in word_counts}


def map_step2_star(word_counts: Counter, leaf_df: Counter) -> Dict[str, str]:
    return M.build_graphical_lemma_map(word_counts)


def map_single_linkage(word_counts: Counter, leaf_df: Counter, min_len: int = 3) -> Dict[str, str]:
    """Single-linkage connected components at Lev<=1 (tests chaining!)."""
    adj = _lev1_neighbors_graph(list(word_counts.keys()), min_len=min_len)
    visited: Set[str] = set()
    lmap: Dict[str, str] = {}
    for w in sorted(word_counts.keys(), key=lambda x: (-word_counts[x], x)):
        if w in visited:
            continue
        if len(w) < min_len:
            visited.add(w)
            lmap[w] = w
            continue
        comp = []
        stack = [w]
        visited.add(w)
        while stack:
            u = stack.pop()
            comp.append(u)
            for nb in adj[u]:
                if nb not in visited:
                    visited.add(nb)
                    stack.append(nb)
        rep = min(comp, key=lambda x: (-word_counts[x], x))
        for u in comp:
            lmap[u] = rep
    return lmap


def map_diam1_clique(word_counts: Counter, leaf_df: Counter, min_len: int = 3) -> Dict[str, str]:
    """Conservative diameter <= 1 clustering: every pair in a cluster has Lev <= 1!"""
    adj = _lev1_neighbors_graph(list(word_counts.keys()), min_len=min_len)
    ordered = sorted(word_counts.keys(), key=lambda x: (-word_counts[x], x))
    clusters: List[Tuple[str, List[str]]] = []
    lmap: Dict[str, str] = {}
    # Index clusters by rep word via adj
    word_to_cluster: Dict[str, int] = {}
    for w in ordered:
        if len(w) < min_len:
            lmap[w] = w
            continue
        # Candidate clusters are those containing at least one neighbor of w
        cand_cids = sorted({word_to_cluster[nb] for nb in adj[w] if nb in word_to_cluster})
        assigned = False
        for cid in cand_cids:
            rep, members = clusters[cid]
            if all(m in adj[w] for m in members):
                members.append(w)
                word_to_cluster[w] = cid
                lmap[w] = rep
                assigned = True
                break
        if not assigned:
            cid = len(clusters)
            clusters.append((w, [w]))
            word_to_cluster[w] = cid
            lmap[w] = w
    return lmap


def map_rare_only_diam1(word_counts: Counter, leaf_df: Counter, df_cap: int = 4, min_len: int = 4) -> Dict[str, str]:
    """Hub-protected rare-only diameter<=1 clustering:
    NEVER allows frequent words (df > df_cap) to swallow rare words (df <= df_cap),
    and ONLY merges rare words with other rare words (df <= df_cap) at exact diameter <= 1!
    """
    rare_vocab = [w for w, df in leaf_df.items() if df <= df_cap and len(w) >= min_len]
    adj = _lev1_neighbors_graph(rare_vocab, min_len=min_len)
    ordered = sorted(rare_vocab, key=lambda x: (-word_counts[x], x))
    clusters: List[Tuple[str, List[str]]] = []
    word_to_cluster: Dict[str, int] = {}
    lmap: Dict[str, str] = {w: w for w in word_counts}
    for w in ordered:
        cand_cids = sorted({word_to_cluster[nb] for nb in adj[w] if nb in word_to_cluster})
        assigned = False
        for cid in cand_cids:
            rep, members = clusters[cid]
            if all(m in adj[w] for m in members):
                members.append(w)
                word_to_cluster[w] = cid
                lmap[w] = rep
                assigned = True
                break
        if not assigned:
            cid = len(clusters)
            clusters.append((w, [w]))
            word_to_cluster[w] = cid
            lmap[w] = w
    return lmap


def map_rare_only_star(word_counts: Counter, leaf_df: Counter, df_cap: int = 4, min_len: int = 4) -> Dict[str, str]:
    """Hub-protected rare-only star clustering (only words with df <= 4 can merge with each other)."""
    rare_counts = Counter({w: word_counts[w] for w, df in leaf_df.items() if df <= df_cap and len(w) >= min_len})
    sub = M.build_graphical_lemma_map(rare_counts)
    lmap = {w: w for w in word_counts}
    lmap.update(sub)
    return lmap


def map_len5_star(word_counts: Counter, leaf_df: Counter) -> Dict[str, str]:
    """Frequency-seeded star clustering restricted to len >= 5 words (short words untouched)."""
    sub_counts = Counter({w: c for w, c in word_counts.items() if len(w) >= 5})
    sub = M.build_graphical_lemma_map(sub_counts)
    lmap = {w: w for w in word_counts}
    lmap.update(sub)
    return lmap


def map_slot_ortho_norm(word_counts: Counter, leaf_df: Counter) -> Dict[str, str]:
    """Non-chaining deterministic Voynich orthographic/allographic normalizer:
    Normalizes known calligraphic/scribal allographs ONLY:
    - final -m/-g -> -n (margin allograph)
    - repeated eee/ee -> e, iii/ii -> i (stroke-count variation)
    - ckh/cth/cph/cfh preserved; NO arbitrary edit merging across distinct stems!
    """
    lmap = {}
    for w in word_counts:
        s = w
        if len(s) >= 3 and s.endswith(("m", "g")):
            s = s[:-1] + "n"
        s = re.sub(r"e{2,}", "e", s)
        s = re.sub(r"i{2,}", "i", s)
        lmap[w] = s
    return lmap


def cluster_distribution_stats(
    lmap: Dict[str, str], word_counts: Counter, leaf_df: Counter
) -> Dict[str, object]:
    clusters: Dict[str, List[str]] = defaultdict(list)
    for w, rep in lmap.items():
        clusters[rep].append(w)
    sizes = sorted([len(v) for v in clusters.values()], reverse=True)
    tot_types = len(lmap)
    tot_tokens = sum(word_counts.values())

    # Check what happened to RAW 2<=df<=4 types!
    raw_rare = {w for w, df in leaf_df.items() if 2 <= df <= 4}
    # Compute new df of each cluster rep
    # Note: exact new df needs leaf sets, computed separately; here check hub-swallowing!
    swallowed_by_hub_df5 = sum(1 for w in raw_rare if leaf_df.get(lmap[w], 0) >= 5)
    remained_self = sum(1 for w in raw_rare if lmap[w] == w)
    merged_into_other_rare = sum(1 for w in raw_rare if lmap[w] != w and leaf_df.get(lmap[w], 0) <= 4)

    top_clusters = []
    for rep, members in sorted(clusters.items(), key=lambda kv: (-len(kv[1]), -sum(word_counts[m] for m in kv[1])))[:10]:
        tok_mass = sum(word_counts[m] for m in members)
        top_clusters.append({
            "rep": rep,
            "n_types": len(members),
            "tokens": tok_mass,
            "pct_tokens": round(100.0 * tok_mass / max(1, tot_tokens), 2),
            "sample_members": sorted(members, key=lambda m: -word_counts[m])[:8],
        })

    return {
        "n_raw_types": tot_types,
        "n_clusters": len(clusters),
        "compression_ratio": round(tot_types / max(1, len(clusters)), 3),
        "max_cluster_types": sizes[0] if sizes else 0,
        "p99_cluster_types": float(np.percentile(sizes, 99)) if sizes else 0.0,
        "n_clusters_ge_5": sum(1 for s in sizes if s >= 5),
        "n_clusters_ge_20": sum(1 for s in sizes if s >= 20),
        "n_singletons": sum(1 for s in sizes if s == 1),
        "raw_rare_2_4_count": len(raw_rare),
        "raw_rare_swallowed_by_hub_df5plus": swallowed_by_hub_df5,
        "raw_rare_swallowed_pct": round(100.0 * swallowed_by_hub_df5 / max(1, len(raw_rare)), 2),
        "raw_rare_remained_self": remained_self,
        "raw_rare_merged_with_rare": merged_into_other_rare,
        "top_10_clusters": top_clusters,
    }


# ---------------------------------------------------------------------------
# Exact M2 evaluator (fixes Step 2's obs_unadj vs u_p mismatch!)
# ---------------------------------------------------------------------------

def eval_panel_clean(
    panel_strata: Dict[Tuple[str, str, str, str], List[P.LeafRecord]],
    cos_mat: Dict[Tuple[str, str], float],
    morph_mat: Dict[Tuple[str, str], float],
    n_perm: int = 5000,
    perm_seed: int = 20261225,
) -> Dict[str, object]:
    """Compute BOTH exact stratum-centered diff (Study 1) AND FE-OLS (with & without morph_L1),
    with 100% consistent permutation p-values for every estimator!
    """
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
                pair_y.append(cos_mat[key])
                pair_m.append(morph_mat[key])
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
        return {"n_conj_d2": n_conj, "n_nonconj_d2": n_nonconj}

    n_tot = len(y_arr)
    yc = np.empty(n_tot, dtype=np.float64)
    mc = np.empty(n_tot, dtype=np.float64)
    cc_obs = np.empty(n_tot, dtype=np.float64)
    s_masks = []
    for s_idx in range(len(stratum_list)):
        mask = s_arr == s_idx
        if np.any(mask):
            yc[mask] = y_arr[mask] - np.mean(y_arr[mask])
            mc[mask] = m_arr[mask] - np.mean(m_arr[mask])
            cc_obs[mask] = c_arr[mask] - np.mean(c_arr[mask])
            s_masks.append((s_idx, mask))

    def calc_stats(c_vec: np.ndarray) -> Tuple[float, float, float]:
        # 1. Study-1 stratum-centered diff: mean(yc[c==1]) - mean(yc[c==0])
        is_c = c_vec > 0.5
        nc_1 = int(np.sum(is_c))
        nc_0 = n_tot - nc_1
        diff_sc = float(np.mean(yc[is_c]) - np.mean(yc[~is_c])) if (nc_1 > 0 and nc_0 > 0) else 0.0
        # 2. FE-OLS unadjusted (no morph_L1)
        cc = np.empty(n_tot, dtype=np.float64)
        for _, mask in s_masks:
            cc[mask] = c_vec[mask] - np.mean(c_vec[mask])
        s_cc = float(np.dot(cc, cc))
        s_cy = float(np.dot(cc, yc))
        fe_unadj = (s_cy / s_cc) if s_cc > 1e-14 else 0.0
        # 3. FE-OLS adjusted for morph_L1
        s_cm = float(np.dot(cc, mc))
        det = s_cc * s_mm - s_cm * s_cm
        fe_adj = (s_mm * s_cy - s_cm * s_my) / det if abs(det) > 1e-14 else fe_unadj
        return diff_sc, fe_unadj, fe_adj

    s_mm = float(np.dot(mc, mc))
    s_my = float(np.dot(mc, yc))
    obs_sc, obs_fe_u, obs_fe_a = calc_stats(c_arr)

    out = {
        "n_conj_d2": n_conj,
        "n_nonconj_d2": n_nonconj,
        "delta_stratum_centered": round(obs_sc, 6),
        "fe_ols_unadj": round(obs_fe_u, 6),
        "fe_ols_morph_ctrl": round(obs_fe_a, 6),
    }

    if n_perm > 0:
        rng = np.random.default_rng(perm_seed)
        ge_sc = ge_fu = ge_fa = 0
        # Also track Step 2's inconsistent comparison (u_p >= obs_sc) to measure its exact distortion!
        ge_step2_mismatch = 0
        for _ in range(n_perm):
            cp = np.empty(n_tot, dtype=np.float64)
            offset = 0
            for s_idx, spairs in enumerate(stratum_pair_idx):
                if not spairs:
                    continue
                bs = stratum_leaves_b[s_idx]
                perm_b = [bs[k] for k in rng.permutation(len(bs))]
                for q, (ii, jj) in enumerate(spairs):
                    cp[offset + q] = 1.0 if perm_b[ii] == perm_b[jj] else 0.0
                offset += len(spairs)
            p_sc, p_fu, p_fa = calc_stats(cp)
            if p_sc >= obs_sc - 1e-12:
                ge_sc += 1
            if p_fu >= obs_fe_u - 1e-12:
                ge_fu += 1
            if p_fa >= obs_fe_a - 1e-12:
                ge_fa += 1
            if p_fu >= obs_sc - 1e-12:
                ge_step2_mismatch += 1
        denom = n_perm + 1.0
        out["p_stratum_centered"] = round((ge_sc + 1.0) / denom, 6)
        out["p_fe_ols_unadj"] = round((ge_fu + 1.0) / denom, 6)
        out["p_fe_ols_morph_ctrl"] = round((ge_fa + 1.0) / denom, 6)
        out["p_step2_mismatched_unadj"] = round((ge_step2_mismatch + 1.0) / denom, 6)
    return out


def eval_fros_with_lmap(
    book: P.Book,
    map_fn: Callable[[Counter, Counter], Dict[str, str]],
    n_perm: int = 5000,
    perm_seed: int = 20261225,
) -> Dict[str, object]:
    if "fRos" not in book.page_meta:
        return {}
    page_words: Dict[str, List[str]] = defaultdict(list)
    for loc in book.loci:
        page_words[loc.page].extend(loc.clean_words())

    all_counts = Counter(w for ws in page_words.values() for w in ws)
    raw_df_pages: Counter = Counter()
    for pid in book.pages_order:
        for w in set(page_words.get(pid, [])):
            raw_df_pages[w] += 1

    lmap = map_fn(all_counts, raw_df_pages)
    page_lemmas: Dict[str, Counter] = {}
    df_pages: Counter = Counter()
    morph_pages: Dict[str, np.ndarray] = {}
    for pid in book.pages_order:
        ws = page_words.get(pid, [])
        lc = Counter(lmap[w] for w in ws)
        page_lemmas[pid] = lc
        for t in lc:
            df_pages[t] += 1
        morph_pages[pid] = INV.leaf_morph_profile(ws)

    n_pages = len(book.pages_order)
    fros_morph = morph_pages["fRos"]
    reverse_set = {p for p in book.pages_order if p.startswith(("f85", "f86"))}
    other_pages = [p for p in book.pages_order if p != "fRos" and len(page_words.get(p, [])) >= 10]
    other_b_pages = [p for p in other_pages if book.page_meta[p].get("L") == "B"]

    out = {}
    for df_max in (4, 6):
        rare_set = {t for t, c in df_pages.items() if 2 <= c <= df_max}
        idf = {t: math.log((n_pages + 1.0) / (df_pages[t] + 1.0)) + 1.0 for t in rare_set}
        vecs: Dict[str, Dict[str, float]] = {}
        norms: Dict[str, float] = {}
        for pid in book.pages_order:
            v = {t: cnt * idf[t] for t, cnt in page_lemmas[pid].items() if t in rare_set}
            vecs[pid] = v
            norms[pid] = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vf, nf = vecs["fRos"], norms["fRos"]

        for pool_name, pool in [("all_pages", other_pages), ("currier_B", other_b_pages)]:
            y = np.array(
                [sum(val * vecs[p][k] for k, val in vf.items() if k in vecs[p]) / (nf * norms[p]) for p in pool],
                dtype=np.float64,
            )
            m = np.array([float(np.mean(np.abs(fros_morph - morph_pages[p]))) for p in pool], dtype=np.float64)
            c = np.array([1.0 if p in reverse_set else 0.0 for p in pool], dtype=np.float64)
            yc = y - np.mean(y)
            mc = m - np.mean(m)
            cc = c - np.mean(c)
            s_mm = float(np.dot(mc, mc))
            s_my = float(np.dot(mc, yc))
            s_cc = float(np.dot(cc, cc))
            s_cm = float(np.dot(cc, mc))
            s_cy = float(np.dot(cc, yc))
            obs_u = s_cy / s_cc if s_cc > 1e-14 else 0.0
            det = s_cc * s_mm - s_cm * s_cm
            obs_a = (s_mm * s_cy - s_cm * s_my) / det if abs(det) > 1e-14 else obs_u

            rev_lemmas = set().union(*(set(vecs[p].keys()) for p in pool if p in reverse_set))
            shared = sorted(set(vf.keys()) & rev_lemmas)

            rng = np.random.default_rng(perm_seed + df_max + (0 if pool_name == "all_pages" else 100))
            ge_u = ge_a = 0
            for _ in range(n_perm):
                cp = rng.permutation(c)
                ccp = cp - np.mean(cp)
                scc = float(np.dot(ccp, ccp))
                scm = float(np.dot(ccp, mc))
                scy = float(np.dot(ccp, yc))
                bu = scy / scc if scc > 1e-14 else 0.0
                dt = scc * s_mm - scm * scm
                ba = (s_mm * scy - scm * s_my) / dt if abs(dt) > 1e-14 else bu
                if bu >= obs_u - 1e-12:
                    ge_u += 1
                if ba >= obs_a - 1e-12:
                    ge_a += 1

            out[f"df_2_{df_max}_{pool_name}"] = {
                "R_unadj": round(obs_u, 5),
                "p_unadj": round((ge_u + 1.0) / (n_perm + 1.0), 6),
                "R_morph_ctrl": round(obs_a, 5),
                "p_morph_ctrl": round((ge_a + 1.0) / (n_perm + 1.0), 6),
                "n_shared_rare": len(shared),
                "shared_rare_sample": shared[:15],
            }
    return out


def run_ablation_on_book(
    book: P.Book,
    methods: Dict[str, Callable[[Counter, Counter], Dict[str, str]]],
    n_perm: int = 5000,
    prose_only: bool = False,
) -> Dict[str, object]:
    strata = P.get_homogeneous_leaf_strata(book)
    herbal_a = {st: it for st, it in strata.items() if st[0] in "ABCDEFG" and st[1] == "1" and st[2] == "A"}
    quire_m = {st: it for st, it in strata.items() if st[0] == "M"}
    quire_t = {st: it for st, it in strata.items() if st[0] == "T"}

    leaf_raw_words: Dict[str, List[str]] = {
        lid: book.leaves[lid].all_words(prose_only=prose_only)
        for lid in book.leaves_order
    }
    all_counts = Counter(w for ws in leaf_raw_words.values() for w in ws)
    raw_leaf_df: Counter = Counter()
    morph_vecs: Dict[str, np.ndarray] = {}
    for lid in book.leaves_order:
        ws = leaf_raw_words[lid]
        for w in set(ws):
            raw_leaf_df[w] += 1
        morph_vecs[lid] = INV.leaf_morph_profile(ws)

    morph_mat: Dict[Tuple[str, str], float] = {}
    for items in strata.values():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                l1, l2 = items[i].leaf, items[j].leaf
                key = (l1, l2) if l1 < l2 else (l2, l1)
                if key not in morph_mat:
                    morph_mat[key] = float(np.mean(np.abs(morph_vecs[l1] - morph_vecs[l2])))

    n_leaves = len(book.leaves_order)
    results = {}

    for mname, map_fn in methods.items():
        lmap = map_fn(all_counts, raw_leaf_df)
        leaf_lem_counts: Dict[str, Counter] = {}
        df_lem: Counter = Counter()
        for lid in book.leaves_order:
            lc = Counter(lmap[w] for w in leaf_raw_words[lid])
            leaf_lem_counts[lid] = lc
            for t in lc:
                df_lem[t] += 1

        rare_lemmas = {t for t, c in df_lem.items() if 2 <= c <= 4}
        idf_rare = {t: math.log((n_leaves + 1.0) / (df_lem[t] + 1.0)) + 1.0 for t in rare_lemmas}

        rare_vecs: Dict[str, Dict[str, float]] = {}
        rare_norms: Dict[str, float] = {}
        for lid in book.leaves_order:
            v = {t: cnt * idf_rare[t] for t, cnt in leaf_lem_counts[lid].items() if t in rare_lemmas}
            rare_vecs[lid] = v
            rare_norms[lid] = math.sqrt(sum(x * x for x in v.values())) or 1.0

        cos_mat: Dict[Tuple[str, str], float] = {}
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

        results[mname] = {
            "n_types_raw": len(all_counts),
            "n_clusters": len(set(lmap.values())),
            "n_rare_2_4": len(rare_lemmas),
            "global_11": eval_panel_clean(strata, cos_mat, morph_mat, n_perm=n_perm, perm_seed=20261225),
            "herbal_A": eval_panel_clean(herbal_a, cos_mat, morph_mat, n_perm=n_perm, perm_seed=20261226),
            "quire_M": eval_panel_clean(quire_m, cos_mat, morph_mat, n_perm=n_perm, perm_seed=20261227),
            "quire_T": eval_panel_clean(quire_t, cos_mat, morph_mat, n_perm=n_perm, perm_seed=20261228),
        }
        if not prose_only and "fRos" in book.page_meta:
            results[mname]["fRos_cross_hand"] = eval_fros_with_lmap(book, map_fn, n_perm=n_perm)

    return results


def inspect_concrete_rare_shared_words(book: P.Book) -> Dict[str, object]:
    """Forensic inspection: WHAT exact raw 2<=df<=4 words are shared across conjugate leaves (d>=2)
    in Herbal A and Quire T, and what did Step 2's star clustering do to EVERY SINGLE ONE of them?!
    """
    strata = P.get_homogeneous_leaf_strata(book)
    leaf_raw_words = {lid: book.leaves[lid].all_words(prose_only=False) for lid in book.leaves_order}
    all_counts = Counter(w for ws in leaf_raw_words.values() for w in ws)
    raw_df = Counter()
    for lid, ws in leaf_raw_words.items():
        for w in set(ws):
            raw_df[w] += 1
    rare_raw = {w for w, df in raw_df.items() if 2 <= df <= 4}
    star_map = M.build_graphical_lemma_map(all_counts)

    # Also compute exact Lev<=1 distance to nearest df>=5 word for every shared rare word
    freq_words = [w for w, df in raw_df.items() if df >= 5]
    # Build SymSpell index on freq_words
    freq_del: Dict[str, List[str]] = defaultdict(list)
    for fw in freq_words:
        freq_del[fw].append(fw)
        for k in range(len(fw)):
            freq_del[fw[:k] + fw[k + 1 :]].append(fw)

    def nearest_freq_lev1(w: str) -> Optional[Tuple[str, int, int]]:
        cands = set()
        for k in [w] + [w[:i] + w[i + 1 :] for i in range(len(w))]:
            for fw in freq_del.get(k, ()):
                cands.add(fw)
        hits = [fw for fw in cands if M.levenshtein_le1(w, fw)]
        if not hits:
            return None
        best = max(hits, key=lambda x: (all_counts[x], raw_df[x]))
        return (best, int(all_counts[best]), int(raw_df[best]))

    panel_forensics = {}
    for pname, pred in [
        ("herbal_A", lambda st: st[0] in "ABCDEFG" and st[1] == "1" and st[2] == "A"),
        ("quire_T", lambda st: st[0] == "T"),
        ("quire_M", lambda st: st[0] == "M"),
    ]:
        sub = {st: it for st, it in strata.items() if pred(st)}
        shared_records = []
        n_total_shared_occurrences = 0
        n_swallowed_by_star_hub = 0
        n_near_freq_lev1 = 0
        n_truly_isolated_rare = 0
        unique_shared_words = set()

        for st, items in sorted(sub.items()):
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    if abs(items[j].order_idx - items[i].order_idx) < 2:
                        continue
                    if items[i].bifolio != items[j].bifolio:
                        continue
                    l1, l2 = items[i].leaf, items[j].leaf
                    s1 = set(leaf_raw_words[l1]) & rare_raw
                    s2 = set(leaf_raw_words[l2]) & rare_raw
                    sh = sorted(s1 & s2)
                    for w in sh:
                        n_total_shared_occurrences += 1
                        unique_shared_words.add(w)
                        rep = star_map[w]
                        rep_df = raw_df[rep]
                        nf = nearest_freq_lev1(w)
                        swallowed = rep_df >= 5
                        if swallowed:
                            n_swallowed_by_star_hub += 1
                        if nf is not None:
                            n_near_freq_lev1 += 1
                        else:
                            n_truly_isolated_rare += 1
                        shared_records.append({
                            "pair": f"{l1}-{l2}",
                            "stratum": f"Q{st[0]}/H{st[1]}/L{st[2]}/I{st[3]}",
                            "word": w,
                            "word_count": int(all_counts[w]),
                            "word_df": int(raw_df[w]),
                            "step2_star_rep": rep,
                            "step2_star_rep_df": int(rep_df),
                            "swallowed_by_hub": swallowed,
                            "nearest_df5_lev1": nf[0] if nf else None,
                            "nearest_df5_cnt": nf[1] if nf else None,
                            "nearest_df5_df": nf[2] if nf else None,
                        })

        panel_forensics[pname] = {
            "n_shared_pair_word_events": n_total_shared_occurrences,
            "n_unique_shared_rare_words": len(unique_shared_words),
            "n_swallowed_by_step2_star_hub": n_swallowed_by_star_hub,
            "pct_swallowed_by_step2_star_hub": round(100.0 * n_swallowed_by_star_hub / max(1, n_total_shared_occurrences), 2),
            "n_within_lev1_of_df5_word": n_near_freq_lev1,
            "pct_within_lev1_of_df5_word": round(100.0 * n_near_freq_lev1 / max(1, n_total_shared_occurrences), 2),
            "n_truly_isolated_from_df5": n_truly_isolated_rare,
            "records": shared_records[:60],
        }
    return panel_forensics


def diagnose_phase_b_m2_power(zl: P.Book) -> Dict[str, object]:
    """Diagnose WHY M2 only reached 31% TPR / 9.5% FPR in Phase B!

    Tests 4 causes directly on 40 sims per arm (Class B, Class A Latin, Class A Italian,
    Intermediate, AND a Synthetic Topical-Bifolio Class A where each bifolio has genuine
    distinct topical rare vocabulary rather than a continuous novel chunk):
    - Raw rare_tfidf (no Lev<=1) vs Step 2 star_lev1 vs rare_only_diam1 vs slot_ortho_norm
    - Also tests df bands: 2<=df<=4 vs 2<=df<=6 vs 2<=df<=8
    - Also tests on RAW unencoded Latin/Italian bifolios (upper bound BEFORE slot encoding!).
    """
    cal = G.fit_calibration_from_voynich(zl)
    lat = G.load_latin_corpus()
    ita = G.load_italian_corpus()

    strata = P.get_homogeneous_leaf_strata(zl)

    def fast_r_conj(book: P.Book, mode: str, df_max: int = 4) -> Tuple[float, float, int]:
        leaf_raw = {lid: book.leaves[lid].all_words(prose_only=False) for lid in book.leaves_order}
        ac = Counter(w for ws in leaf_raw.values() for w in ws)
        rdf = Counter()
        morph_v = {}
        for lid, ws in leaf_raw.items():
            for w in set(ws):
                rdf[w] += 1
            morph_v[lid] = INV.leaf_morph_profile(ws)

        if mode == "raw":
            lmap = {w: w for w in ac}
        elif mode == "step2_star":
            lmap = M.build_graphical_lemma_map(ac)
        elif mode == "rare_only_diam1":
            lmap = map_rare_only_diam1(ac, rdf, df_cap=df_max, min_len=4)
        elif mode == "slot_ortho":
            lmap = map_slot_ortho_norm(ac, rdf)
        else:
            raise ValueError(mode)

        llc = {}
        df_l = Counter()
        for lid in book.leaves_order:
            lc = Counter(lmap[w] for w in leaf_raw[lid])
            llc[lid] = lc
            for t in lc:
                df_l[t] += 1
        rare = {t for t, c in df_l.items() if 2 <= c <= df_max}
        n_l = len(book.leaves_order)
        idf = {t: math.log((n_l + 1.0) / (df_l[t] + 1.0)) + 1.0 for t in rare}
        vecs, norms = {}, {}
        for lid in book.leaves_order:
            v = {t: cnt * idf[t] for t, cnt in llc[lid].items() if t in rare}
            vecs[lid] = v
            norms[lid] = math.sqrt(sum(x * x for x in v.values())) or 1.0

        cos_m, mm = {}, {}
        for items in strata.values():
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    l1, l2 = items[i].leaf, items[j].leaf
                    key = (l1, l2) if l1 < l2 else (l2, l1)
                    if key not in cos_m:
                        v1, v2 = vecs[l1], vecs[l2]
                        if len(v1) > len(v2):
                            v1, v2 = v2, v1
                        dot = sum(val * v2[k] for k, val in v1.items() if k in v2)
                        cos_m[key] = dot / (norms[l1] * norms[l2])
                        mm[key] = float(np.mean(np.abs(morph_v[l1] - morph_v[l2])))
        ev = eval_panel_clean(strata, cos_m, mm, n_perm=0)
        return float(ev["fe_ols_morph_ctrl"]), float(ev["fe_ols_unadj"]), len(rare)

    # Also build a "Topical Herbal/Catalogue Class A" control:
    # Takes Class A Latin, and injects 6 bifolio-specific topical rare lemmas per bifolio
    # (occurring 2-3 times across BOTH leaves of that bifolio, representing e.g. plant/ingredient names
    # shared across the unfolded bifolio, encoded through the exact same CompositionalSlotEncoder!)
    def generate_topical_catalogue_class_a(seed: int, n_topic_terms_per_bf: int = 5) -> P.Book:
        bk = G.generate_class_a(zl, cal, lat, seed)
        rng = np.random.default_rng(seed + 77777)
        # Group leaves by (Q, B)
        bf_leaves: Dict[Tuple[str, str], List[P.LeafRecord]] = defaultdict(list)
        for lid in bk.leaves_order:
            lr = bk.leaves[lid]
            bf_leaves[(lr.quire, lr.bifolio)].append(lr)
        # Create unique Voynichian 4-slot rare topical words per bifolio (guaranteed unique across book)
        used = {w for loc in bk.loci for w in loc.clean_words()}
        for qb, lrs in sorted(bf_leaves.items()):
            if len(lrs) < 2:
                continue
            lang = lrs[0].lang
            tbl = cal.lang_fallback_tables.get(lang, cal.lang_fallback_tables["B"])
            c1, c2, c3 = np.cumsum(tbl.s1_probs), np.cumsum(tbl.s2_probs), np.cumsum(tbl.s3_probs)
            csh = np.cumsum(tbl.short_probs)
            topic_words = []
            for _ in range(n_topic_terms_per_bf):
                for _try in range(40):
                    w = G._sample_slot_word(rng, tbl.s1_vals, c1, tbl.s2_vals, c2, tbl.s3_vals, c3, tbl.short_vals, csh, 0.0, allow_short=False, p_ext=0.65)
                    if len(w) >= 5 and w not in used:
                        used.add(w)
                        topic_words.append(w)
                        break
            # Replace 1 random interior prose token on EACH leaf of this bifolio per topic word
            for tw in topic_words:
                for lr in lrs:
                    cand_locs = [l for l in lr.loci if l.is_prose and len(l.clean_words()) >= 4]
                    if not cand_locs:
                        continue
                    loc = cand_locs[int(rng.integers(0, len(cand_locs)))]
                    # Find non-boundary slot
                    slots = [(si, j) for si, seg in enumerate(loc.segments) for j, w in enumerate(seg) if w is not None and 0 < j < len(seg) - 1]
                    if slots:
                        si, j = slots[int(rng.integers(0, len(slots)))]
                        loc.segments[si][j] = tw
        return bk

    # Generate 40 simulations per arm
    n_sim = 40
    arms_books = {
        "Class_B": [G.generate_class_b(zl, cal, 10000 + i) for i in range(n_sim)],
        "Class_A_Latin": [G.generate_class_a(zl, cal, lat, 20000 + i) for i in range(n_sim)],
        "Class_A_Italian": [G.generate_class_a(zl, cal, ita, 20100 + i) for i in range(n_sim)],
        "Intermediate_Mix": [
            G.generate_intermediate(zl, cal, lat if i % 2 == 0 else ita, 30000 + i)
            for i in range(n_sim)
        ],
        "Class_A_Topical_5terms": [generate_topical_catalogue_class_a(40000 + i, 5) for i in range(n_sim)],
    }

    # Also test RAW UNENCODED Latin/Italian bifolio text (directly plugging source words into template!)
    def generate_raw_source_book(corpus: G.SourceCorpus, seed: int) -> P.Book:
        rng = np.random.default_rng(seed)
        bk = G._clone_skeleton(zl, f"raw_{corpus.lang}_{seed}")
        bf_loci = defaultdict(list)
        bf_order = []
        for lid in bk.leaves_order:
            lr = bk.leaves[lid]
            qb = (lr.quire, lr.bifolio)
            if qb not in bf_loci:
                bf_order.append(qb)
            bf_loci[qb].extend(lr.loci)
        bf_shuf = list(bf_order)
        rng.shuffle(bf_shuf)
        cur = int(rng.integers(0, len(corpus.all_sents)))
        for qb in bf_shuf:
            loci_list = bf_loci[qb]
            n_w = sum(1 for loc in loci_list for seg in loc.segments for w in seg if w is not None)
            buf = []
            while len(buf) < n_w:
                buf.extend(corpus.all_sents[cur % len(corpus.all_sents)])
                cur += 1
            it_w = iter(buf[:n_w])
            for loc in loci_list:
                for seg in loc.segments:
                    for j, s in enumerate(seg):
                        if s is not None:
                            seg[j] = next(it_w)
            cur += int(rng.integers(0, 15))
        return bk

    arms_books["Raw_Unencoded_Latin"] = [generate_raw_source_book(lat, 50000 + i) for i in range(25)]
    arms_books["Raw_Unencoded_Italian"] = [generate_raw_source_book(ita, 51000 + i) for i in range(25)]

    power_table = {}
    for cfg_name, mode, df_max in [
        ("raw_df2_4", "raw", 4),
        ("step2_star_df2_4", "step2_star", 4),
        ("rare_only_diam1_df2_4", "rare_only_diam1", 4),
        ("slot_ortho_df2_4", "slot_ortho", 4),
        ("raw_df2_6", "raw", 6),
        ("rare_only_diam1_df2_6", "rare_only_diam1", 6),
    ]:
        scores_adj = {}
        scores_unadj = {}
        n_rares = {}
        for aname, bks in arms_books.items():
            vals_a, vals_u, nrs = [], [], []
            for bk in bks:
                va, vu, nr = fast_r_conj(bk, mode, df_max)
                vals_a.append(va)
                vals_u.append(vu)
                nrs.append(nr)
            scores_adj[aname] = np.array(vals_a)
            scores_unadj[aname] = np.array(vals_u)
            n_rares[aname] = float(np.mean(nrs))

        # Threshold at 95th percentile of Class_B (5% FPR)
        b_arr = scores_adj["Class_B"]
        tau95 = float(np.percentile(b_arr, 95))
        cfg_res = {"tau_B_p95": round(tau95, 6), "arms": {}}
        for aname, arr in scores_adj.items():
            auc = float(np.mean((arr[:, None] > b_arr[None, :]) + 0.5 * (arr[:, None] == b_arr[None, :])))
            tpr = float(np.mean(arr >= tau95))
            cfg_res["arms"][aname] = {
                "mean_adj": round(float(np.mean(arr)), 5),
                "sd_adj": round(float(np.std(arr, ddof=1)), 5),
                "mean_unadj": round(float(np.mean(scores_unadj[aname])), 5),
                "mean_n_rare": round(n_rares[aname], 1),
                "TPR_at_B_p95": round(tpr, 3),
                "AUC_vs_B": round(auc, 4),
            }
        power_table[cfg_name] = cfg_res

    return power_table


def main() -> None:
    t0 = time.time()
    views = P.load_voynich_views(strict_dot=False)
    zl_full = views["ZL_full"]
    zl_aligned = views["ZL_aligned"]
    it = views["IT"]

    methods = {
        "raw_no_lev": map_raw,
        "step2_star_lev1": map_step2_star,
        "single_linkage_lev1": map_single_linkage,
        "diam1_clique_lev1": map_diam1_clique,
        "rare_only_diam1_lev1": map_rare_only_diam1,
        "rare_only_star_lev1": map_rare_only_star,
        "len5_star_lev1": map_len5_star,
        "slot_ortho_norm": map_slot_ortho_norm,
    }

    print("[1/4] Computing cluster-size distributions on ZL_full and IT...")
    cluster_stats = {}
    for vname, bk in [("ZL_full", zl_full), ("IT", it)]:
        leaf_raw = {lid: bk.leaves[lid].all_words(prose_only=False) for lid in bk.leaves_order}
        ac = Counter(w for ws in leaf_raw.values() for w in ws)
        rdf = Counter()
        for ws in leaf_raw.values():
            for w in set(ws):
                rdf[w] += 1
        cluster_stats[vname] = {}
        for mname, fn in methods.items():
            lmap = fn(ac, rdf)
            cluster_stats[vname][mname] = cluster_distribution_stats(lmap, ac, rdf)

    print("[2/4] Running full 2x2 ablation (5,000 exact permutations) on ZL_full, ZL_aligned, IT...")
    ablation = {
        "ZL_full_all": run_ablation_on_book(zl_full, methods, n_perm=5000, prose_only=False),
        "ZL_aligned_all": run_ablation_on_book(zl_aligned, methods, n_perm=5000, prose_only=False),
        "IT_all": run_ablation_on_book(it, methods, n_perm=5000, prose_only=False),
        "ZL_full_prose": run_ablation_on_book(zl_full, {k: methods[k] for k in ["raw_no_lev", "step2_star_lev1", "diam1_clique_lev1", "rare_only_diam1_lev1", "slot_ortho_norm"]}, n_perm=5000, prose_only=True),
        "IT_prose": run_ablation_on_book(it, {k: methods[k] for k in ["raw_no_lev", "step2_star_lev1", "diam1_clique_lev1", "rare_only_diam1_lev1", "slot_ortho_norm"]}, n_perm=5000, prose_only=True),
    }

    print("[3/4] Inspecting concrete shared rare words in Herbal A, Quire T, Quire M...")
    concrete = {
        "ZL_full": inspect_concrete_rare_shared_words(zl_full),
        "IT": inspect_concrete_rare_shared_words(it),
    }

    print("[4/4] Diagnosing Phase B M2 power (31% TPR) across encodings and clusterings...")
    power_diag = diagnose_phase_b_m2_power(zl_full)

    out = {
        "elapsed_sec": round(time.time() - t0, 2),
        "cluster_distributions": cluster_stats,
        "ablation_2x2": ablation,
        "concrete_shared_rare_forensics": concrete,
        "phase_b_m2_power_diagnosis": power_diag,
    }
    out_path = AUDIT_DIR / "m2_ablation_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # Print concise highlights
    print("\n=== CLUSTER STATS (ZL_full) ===")
    for mname, st in cluster_stats["ZL_full"].items():
        print(f"  {mname:22s} | clusters={st['n_clusters']:4d} | max={st['max_cluster_types']:4d} | >=20:{st['n_clusters_ge_20']:3d} | raw_rare_swallowed_by_hub={st['raw_rare_swallowed_by_hub_df5plus']:4d}/{st['raw_rare_2_4_count']} ({st['raw_rare_swallowed_pct']:5.1f}%)")

    print("\n=== 2x2 ABLATION SUMMARY (Global 11 / Herbal A / Quire T) ===")
    for ds in ["ZL_full_all", "ZL_aligned_all", "IT_all"]:
        print(f"\n--- {ds} ---")
        for mname, d in ablation[ds].items():
            g, ha, qt = d["global_11"], d["herbal_A"], d["quire_T"]
            print(
                f"  {mname:22s} (rare={d['n_rare_2_4']:4d}) | "
                f"Glob: unadj={g['delta_stratum_centered']:+.4f}(p={g['p_stratum_centered']:.4f}) adj={g['fe_ols_morph_ctrl']:+.4f}(p={g['p_fe_ols_morph_ctrl']:.4f}) | "
                f"HerbA: u={ha['delta_stratum_centered']:+.4f}(p={ha['p_stratum_centered']:.4f}) a={ha['fe_ols_morph_ctrl']:+.4f}(p={ha['p_fe_ols_morph_ctrl']:.4f}) | "
                f"QT: u={qt['delta_stratum_centered']:+.4f}(p={qt['p_stratum_centered']:.4f}) a={qt['fe_ols_morph_ctrl']:+.4f}(p={qt['p_fe_ols_morph_ctrl']:.4f})"
            )

    print("\n=== PHASE B POWER DIAGNOSIS (TPR at Class B p95, AUC vs B) ===")
    for cfg, cd in power_diag.items():
        print(f"\n  [{cfg}] tau_B_p95={cd['tau_B_p95']:+.5f}")
        for aname, ad in cd["arms"].items():
            print(f"    {aname:24s} | mean={ad['mean_adj']:+.5f} (sd={ad['sd_adj']:.5f}) | rare={ad['mean_n_rare']:6.1f} | TPR={ad['TPR_at_B_p95']:.3f} | AUC={ad['AUC_vs_B']:.4f}")

    print(f"\nDone in {time.time() - t0:.1f}s -> {out_path}")


if __name__ == "__main__":
    main()
