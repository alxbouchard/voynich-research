#!/usr/bin/env python3
"""Independent Audit Script 6: Deep Dive on Voynich's M1 ALL3 Residual (+0.00325, z=+4.5)
AND Full M1+M2+M3+I1 Profile of Homophonic Morphological Class A Encoders!

Tests TWO decisive questions raised by Audit Script 3:
1. Why is Voynich's M1 under ALL3 (`-0.00104` ZL / `-0.00077` IT) STILL `+0.0030` to `+0.0035`
   (`z = +3.95` to `+4.61`) ABOVE its within-folio word-order permutation null?
   We decompose it across:
   - Within-LINE-POSITION permutation null (preserving I4: line-initial, pos1, mid, penult, line-final)
   - `bnd3` (`a[-3:] -> b[:3]`) control (testing 3-char sandhi like `-edy -> qok-`, `-iin -> chc-`)
   - Per-stratum excess (`A_1_H` Herbal A, `A_1_P` Pharma, `B_2_B` Balneo, `B_2_H` Herbal B, `B_3_S` Quire T)
   - Top residual lexical pairs surviving EVEN `ALL3 + bnd3`!
2. On our demanding morphological Class A encoders (`ClassA_MorphDet`, `ClassA_MorphI1_k3`, `ClassA_MorphI1_k5`,
   plus a STRICTLY I1-compliant `ClassA_SlotDist` where stems select a slot-level bias vector rather than
   frozen strings so that S0 and S4 strictly pass `wb_k*=2`, `kn_gain(2->3) <= 0.015`!):
   What happens jointly to **I1**, **M1 (`bnd1`/`ALL3` + excess)**, **M2 (`slot_ortho_norm` & `raw`)**,
   and **M3 (`S_clause`)**?
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")

sys.path.insert(0, str(STEP2_DIR))
sys.path.insert(0, str(AUDIT_DIR))
import generators as G  # noqa: E402
import invariants as INV  # noqa: E402
import metrics as M  # noqa: E402
import parser_clean as P  # noqa: E402
from audit_m1_stress import generate_demanding_class_a  # noqa: E402
from audit_m2_ablation import eval_panel_clean, map_raw, map_slot_ortho_norm  # noqa: E402


def eval_dirichlet_kchar(
    train_pairs: Sequence[Tuple[str, str]],
    test_pairs: Sequence[Tuple[str, str]],
    k_char: int = 2,
    kappa: float = 1000.0,
    alpha_u: float = 0.5,
    beta_bnd: float = 5.0,
    return_pair_gains: bool = False,
):
    if not train_pairs or not test_pairs:
        return (0.0, 0, Counter(), Counter()) if return_pair_gains else (0.0, 0)

    c_bi: Dict[str, Counter] = defaultdict(Counter)
    c_a: Counter = Counter()
    c_b: Counter = Counter()
    c_h: Counter = Counter()
    c_th: Dict[str, Counter] = defaultdict(Counter)
    c_t: Counter = Counter()
    vocab_h: Dict[str, set] = defaultdict(set)

    for a, b in train_pairs:
        c_bi[a][b] += 1
        c_a[a] += 1
        c_b[b] += 1
        t, h = a[-k_char:], b[:k_char]
        c_h[h] += 1
        c_th[t][h] += 1
        c_t[t] += 1
        vocab_h[h].add(b)

    n_tr = len(train_pairs)
    n_h_tot = len(c_h) + 1
    p_h_marg = {h: (cnt + 0.5) / (n_tr + 0.5 * n_h_tot) for h, cnt in c_h.items()}
    p_h_unk = 0.5 / (n_tr + 0.5 * n_h_tot)
    denom_h = {h: c_h[h] + alpha_u * (len(vocab_h[h]) + 1) for h in c_h}

    tot_g = 0.0
    pgain: Counter = Counter()
    pcnt: Counter = Counter()
    for a, b in test_pairs:
        na = c_a.get(a, 0)
        if na == 0:
            continue
        t, h = a[-k_char:], b[:k_char]
        pm = p_h_marg.get(h, p_h_unk)
        nt = c_t.get(t, 0)
        p_ht = (c_th[t].get(h, 0) + beta_bnd * pm) / (nt + beta_bnd) if nt > 0 else pm
        p_bh = (c_b.get(b, 0) + alpha_u) / denom_h[h] if h in denom_h else 1.0
        p_base = max(p_ht * p_bh, 1e-12)
        p_bi = (c_bi[a].get(b, 0) + kappa * p_base) / (na + kappa)
        g = math.log2(p_bi / p_base)
        tot_g += g
        if return_pair_gains:
            pgain[(a, b)] += g
            pcnt[(a, b)] += 1

    if return_pair_gains:
        return tot_g, len(test_pairs), pgain, pcnt
    return tot_g, len(test_pairs)


def pos_bin(idx: int, n_words: int) -> int:
    if idx == 0:
        return 0
    if idx == n_words - 1:
        return 4
    if idx == 1:
        return 1
    if idx == n_words - 2:
        return 3
    return 2


def decompose_all3_residual(book: P.Book, k_char: int = 2, n_perm: int = 100, seed: int = 202655) -> Dict[str, object]:
    """Compare observed ALL3 (LHI + len>=3 + bnd{k_char}) against:
    1) Within-folio free permutation null
    2) Within-folio WITHIN-LINE-POSITION permutation null (preserves I4!)
    Plus per-stratum excess and top surviving pairs!
    """
    # Collect observed strata & line-level runs with position tags
    strata_obs: Dict[Tuple, Dict[int, List[Tuple[str, str]]]] = defaultdict(lambda: {0: [], 1: []})
    # Store per-(skey, split, page) list of runs (each run is list of (word, pos_bin))
    page_runs: Dict[Tuple, List[List[Tuple[str, int]]]] = defaultdict(list)

    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        skey = (loc.lang, loc.hand, loc.illus)
        pk = (skey, loc.bifolio_split, loc.page)
        all_w = loc.clean_words()
        n_loc = len(all_w)
        # Map token index along the whole locus for true I4 line-position binning
        cur_idx = 0
        for seg in loc.segments:
            run: List[Tuple[str, int]] = []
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
        for a, b in loc.contiguous_pairs():
            if len(a) >= 3 and len(b) >= 3 and not M.levenshtein_le2(a, b):
                strata_obs[skey][loc.bifolio_split].append((a, b))

    # Observed global and per-stratum
    valid_skeys = [k for k in sorted(strata_obs.keys()) if len(strata_obs[k][0]) >= 80 and len(strata_obs[k][1]) >= 80]
    obs_tot_g, obs_tot_n = 0.0, 0
    obs_by_st = {}
    all_pgain: Counter = Counter()
    all_pcnt: Counter = Counter()
    for sk in valid_skeys:
        p0, p1 = strata_obs[sk][0], strata_obs[sk][1]
        g01, n01, pg01, pc01 = eval_dirichlet_kchar(p0, p1, k_char=k_char, return_pair_gains=True)
        g10, n10, pg10, pc10 = eval_dirichlet_kchar(p1, p0, k_char=k_char, return_pair_gains=True)
        all_pgain.update(pg01); all_pgain.update(pg10)
        all_pcnt.update(pc01); all_pcnt.update(pc10)
        obs_tot_g += g01 + g10; obs_tot_n += n01 + n10
        obs_by_st["_".join(sk)] = (g01 + g10) / max(1, n01 + n10)
    obs_glob = obs_tot_g / max(1, obs_tot_n)

    # Index pages by (skey, split)
    pks_by_cell: Dict[Tuple, List[Tuple]] = defaultdict(list)
    for pk in sorted(page_runs.keys()):
        pks_by_cell[(pk[0], pk[1])].append(pk)

    rng = np.random.default_rng(seed)
    res_nulls = {}
    for null_mode in ("within_folio_free", "within_folio_pos_stratified"):
        glob_vals = []
        st_vals = defaultdict(list)
        for _ in range(n_perm):
            tot_g, tot_n = 0.0, 0
            for sk in valid_skeys:
                sp_pairs = {0: [], 1: []}
                for sp in (0, 1):
                    for pk in pks_by_cell[(sk, sp)]:
                        runs = page_runs[pk]
                        if null_mode == "within_folio_free":
                            pool = [w for r in runs for w, _ in r]
                            rng.shuffle(pool)
                            it_p = iter(pool)
                            for r in runs:
                                ws = [next(it_p) for _ in r]
                                for j in range(len(ws) - 1):
                                    a, b = ws[j], ws[j + 1]
                                    if len(a) >= 3 and len(b) >= 3 and not M.levenshtein_le2(a, b):
                                        sp_pairs[sp].append((a, b))
                        else:
                            # Shuffle ONLY within the same I4 line-position bin on the SAME folio!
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
                                        sp_pairs[sp].append((a, b))
                p0, p1 = sp_pairs[0], sp_pairs[1]
                if len(p0) < 80 or len(p1) < 80:
                    continue
                g01, n01 = eval_dirichlet_kchar(p0, p1, k_char=k_char)
                g10, n10 = eval_dirichlet_kchar(p1, p0, k_char=k_char)
                tot_g += g01 + g10; tot_n += n01 + n10
                st_vals["_".join(sk)].append((g01 + g10) / max(1, n01 + n10))
            glob_vals.append(tot_g / max(1, tot_n))

        mu = float(np.mean(glob_vals))
        sd = float(np.std(glob_vals, ddof=1))
        ge = sum(1 for v in glob_vals if v >= obs_glob - 1e-12)
        st_summary = {}
        for stk, obs_v in obs_by_st.items():
            arr = st_vals[stk]
            smu = float(np.mean(arr))
            ssd = float(np.std(arr, ddof=1)) if len(arr) > 1 else 1e-9
            sge = sum(1 for v in arr if v >= obs_v - 1e-12)
            st_summary[stk] = {
                "obs": round(obs_v, 6),
                "null_mean": round(smu, 6),
                "excess": round(obs_v - smu, 6),
                "z": round((obs_v - smu) / max(ssd, 1e-9), 2),
                "p": round((sge + 1.0) / (len(arr) + 1.0), 4),
            }
        res_nulls[null_mode] = {
            "obs": round(obs_glob, 6),
            "null_mean": round(mu, 6),
            "null_sd": round(sd, 6),
            "excess": round(obs_glob - mu, 6),
            "z": round((obs_glob - mu) / max(sd, 1e-9), 2),
            "p": round((ge + 1.0) / (n_perm + 1.0), 4),
            "per_stratum": st_summary,
        }

    top10 = [
        {"pair": f"{a} {b}", "n": int(all_pcnt[(a, b)]), "bits": round(g, 3), "contrib": round(g / max(1, obs_tot_n), 6)}
        for (a, b), g in all_pgain.most_common(10)
    ]
    return {"k_char": k_char, "obs_global": round(obs_glob, 6), "n_pairs": obs_tot_n, "nulls": res_nulls, "top10_pairs": top10}


def generate_strict_i1_slot_class_a(
    template: P.Book, cal: G.GeneratorCalibration, corpus: G.SourceCorpus, seed: int
) -> P.Book:
    """Strictly I1-obeying Class A encoder (wb_k*=2, kn_gain(2->3) <= 0.015 in S0 & S4!):
    Instead of memorizing frozen whole-word strings (which causes 3rd-order char predictability k*=3!),
    each stem picks ONE fixed Voynich slot-1 onset + ONE fixed Voynich slot-2 core FROM THE EMPIRICAL
    SLOT TABLE, AND each occurrence samples slot-3 from a small morph-class subset of 2-3 valid Voynich
    suffixes, while every stem has 2 slot-1/slot-2 spelling realizations (homophonic slot encoding).
    Wait: why did MorphI1_k3 still get k*=3? Because `func_forms_b` had fixed 5-6 char words like `qokedy`
    repeated 500x AND `st = s1 + s2` repeated exact 4-char sequences!
    Here, even function words draw stochastically from 3 short empirical Voynich slot combinations sharing
    the SAME grammatical 2-char onset (`qo-`, `ch-`, `sh-`, `ok-`, `ot-`, `da-`, `ol-`), and content words
    draw stochastically from a 3-choice Voynich slot-tuple table per stem + morph-class suffix!
    """
    rng = np.random.default_rng(seed)
    book = G._clone_skeleton(template, f"classA_strictI1_{corpus.lang}_{seed}")
    tbl_a = cal.lang_fallback_tables["A"]
    tbl_b = cal.lang_fallback_tables["B"]
    a_cdfs = (np.cumsum(tbl_a.s1_probs), np.cumsum(tbl_a.s2_probs), np.cumsum(tbl_a.s3_probs))
    b_cdfs = (np.cumsum(tbl_b.s1_probs), np.cumsum(tbl_b.s2_probs), np.cumsum(tbl_b.s3_probs))
    density_z = G._compute_page_density_z(book)

    # Map every source word type to a SMALL subset of empirical Voynich slot triples:
    # S1_set (size 2 from empirical S1), S2_set (size 2 from empirical S2), S3_set (size 2 from morph class)
    # -> 2 x 2 x 2 = 8 homophonic Voynich-valid forms per stem sharing the SAME slot preferences!
    # Wait: test BOTH (2x2x1 = 4 forms, deterministic morph S3) AND (1x2x1 = 2 forms)!
    # Let's check exact I1 of 2x2x1 (4 forms drawn strictly from empirical S1xS2xS3)!
    morph_s3_b = defaultdict(list)
    morph_s3_a = defaultdict(list)
    # Partition empirical top 16 S3 suffixes into 8 morph classes of 2 suffixes each
    s3_top_b = list(tbl_b.s3_vals[:16])
    s3_top_a = list(tbl_a.s3_vals[:16])
    for i in range(8):
        morph_s3_b[i] = [s3_top_b[(2 * i) % len(s3_top_b)], s3_top_b[(2 * i + 1) % len(s3_top_b)]]
        morph_s3_a[i] = [s3_top_a[(2 * i) % len(s3_top_a)], s3_top_a[(2 * i + 1) % len(s3_top_a)]]

    stem_slots_a: Dict[str, Tuple[List[str], List[str]]] = {}
    stem_slots_b: Dict[str, Tuple[List[str], List[str]]] = {}

    def enc_word(w: str, lang_t: str) -> str:
        stem, mcls = G._morph_decompose(w, corpus.lang)
        mc_idx = (hash(mcls) & 0x7FFFFFFF) % 8
        is_a = (lang_t == "A")
        smap = stem_slots_a if is_a else stem_slots_b
        tbl = tbl_a if is_a else tbl_b
        cdfs = a_cdfs if is_a else b_cdfs
        if stem not in smap:
            s1s = [G._fast_choice(rng, tbl.s1_vals, cdfs[0]) for _ in range(2)]
            s2s = [G._fast_choice(rng, tbl.s2_vals, cdfs[1]) for _ in range(2)]
            smap[stem] = (s1s, s2s)
        s1s, s2s = smap[stem]
        s1 = s1s[int(rng.integers(0, 2))]
        s2 = s2s[int(rng.integers(0, 2))]
        s3_pool = morph_s3_a[mc_idx] if is_a else morph_s3_b[mc_idx]
        s3 = s3_pool[int(rng.integers(0, len(s3_pool)))]
        cw = s1 + s2 + s3
        return cw if cw else "daiin"

    bf_loci: Dict[Tuple[str, str], List[P.Locus]] = defaultdict(list)
    bf_order: List[Tuple[str, str]] = []
    for lid in book.leaves_order:
        lr = book.leaves[lid]
        qb = (lr.quire, lr.bifolio)
        if qb not in bf_loci:
            bf_order.append(qb)
        bf_loci[qb].extend(lr.loci)
    bf_shuf = list(bf_order)
    rng.shuffle(bf_shuf)
    cursor = int(rng.integers(0, len(corpus.all_sents)))

    for qb in bf_shuf:
        loci_list = bf_loci[qb]
        para_groups = []
        cur_group, cur_cnt = [], 0
        for loc in loci_list:
            cnt = sum(1 for seg in loc.segments for w in seg if w is not None)
            if not loc.is_prose:
                if cur_group:
                    para_groups.append((cur_group, cur_cnt, True)); cur_group, cur_cnt = [], 0
                para_groups.append(([loc], cnt, False)); continue
            if loc.is_para_start and cur_group:
                para_groups.append((cur_group, cur_cnt, True)); cur_group, cur_cnt = [], 0
            cur_group.append(loc); cur_cnt += cnt
            if loc.is_para_end:
                para_groups.append((cur_group, cur_cnt, True)); cur_group, cur_cnt = [], 0
        if cur_group:
            para_groups.append((cur_group, cur_cnt, True))

        para_word_lists, cursor = G._consume_bifolio_disjoint(
            corpus.all_sents, cursor, [(cnt, is_p) for _, cnt, is_p in para_groups]
        )
        for (grp_loci, _, _), src_words in zip(para_groups, para_word_lists):
            it_src = iter(src_words)
            for loc in grp_loci:
                z_dens = density_z.get(loc.locus_id, 0.0)
                for seg in loc.segments:
                    for j, slot in enumerate(seg):
                        if slot is None:
                            continue
                        cw = enc_word(next(it_src), loc.lang)
                        if loc.is_prose and z_dens > 0.55 and len(cw) >= 6 and rng.random() < 0.55:
                            cw = G._elide_e(cw)
                        if (not loc.is_prose) and cw.startswith("qo"):
                            cw = cw[1:]
                        seg[j] = cw

    return G.apply_calligraphic_layer(book, cal, rng, apply_short_para_closure=False)


def fast_m2_adj(book: P.Book, mode: str) -> float:
    strata = P.get_homogeneous_leaf_strata(book)
    leaf_raw = {lid: book.leaves[lid].all_words(prose_only=False) for lid in book.leaves_order}
    ac = Counter(w for ws in leaf_raw.values() for w in ws)
    rdf = Counter()
    morph_v = {}
    for lid, ws in leaf_raw.items():
        for w in set(ws):
            rdf[w] += 1
        morph_v[lid] = INV.leaf_morph_profile(ws)
    lmap = map_raw(ac, rdf) if mode == "raw" else map_slot_ortho_norm(ac, rdf)
    llc = {}
    df_l = Counter()
    for lid in book.leaves_order:
        lc = Counter(lmap[w] for w in leaf_raw[lid])
        llc[lid] = lc
        for t in lc:
            df_l[t] += 1
    rare = {t for t, c in df_l.items() if 2 <= c <= 4}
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
                    dot = sum(val * v2[t] for t, val in v1.items() if t in v2)
                    cos_m[key] = dot / (norms[l1] * norms[l2])
                    mm[key] = 1.0 - float(np.mean(np.abs(morph_v[l1] - morph_v[l2])))
    return float(eval_panel_clean(strata, cos_m, mm, n_perm=0)["fe_ols_morph_ctrl"])


def main() -> None:
    t0 = time.time()
    views = P.load_voynich_views(strict_dot=False)
    views_sd = P.load_voynich_views(strict_dot=True)
    zl, zl_sd, it = views["ZL_full"], views_sd["ZL_full"], views["IT"]
    cal = G.fit_calibration_from_voynich(zl)
    lat = G.load_latin_corpus()
    ita = G.load_italian_corpus()

    print("[1/2] Decomposing Voynich M1 ALL3 residual (within-folio vs within-line-pos & bnd2 vs bnd3)...")
    decomp = {}
    for vname, bk in [("ZL_full", zl), ("ZL_strict_dot", zl_sd), ("IT", it)]:
        decomp[vname] = {
            "ALL3_bnd2": decompose_all3_residual(bk, k_char=2, n_perm=80, seed=202655),
            "ALL3_bnd3": decompose_all3_residual(bk, k_char=3, n_perm=80, seed=202656),
        }

    print("[2/2] Joint I1 + M1 + M2(slot_ortho & raw) + M3(S_clause) profile of Homophonic & Strict-I1 Class A...")
    arms = [
        ("Class_B_Step2", lambda s: G.generate_class_b(zl, cal, 10000 + s)),
        ("ClassA_MorphDet_Latin", lambda s: generate_demanding_class_a(zl, cal, lat, 60000 + s, homophony_k=1, enforce_i1_slots=False)),
        ("ClassA_MorphI1_k3_Latin", lambda s: generate_demanding_class_a(zl, cal, lat, 61000 + s, homophony_k=3, enforce_i1_slots=True)),
        ("ClassA_MorphI1_k3_Italian", lambda s: generate_demanding_class_a(zl, cal, ita, 61100 + s, homophony_k=3, enforce_i1_slots=True)),
        ("ClassA_StrictI1_SlotDist_Latin", lambda s: generate_strict_i1_slot_class_a(zl, cal, lat, 65000 + s)),
        ("ClassA_StrictI1_SlotDist_Italian", lambda s: generate_strict_i1_slot_class_a(zl, cal, ita, 65100 + s)),
    ]

    joint = {}
    for aname, gfn in arms:
        bks = [gfn(i) for i in range(6)]
        i1_s0_k, i1_s0_kn, i1_s4_k, i1_s4_kn = [], [], [], []
        m1_bnd1, m1_all3, m2_raw, m2_ortho, m3_scl = [], [], [], [], []
        for idx, b in enumerate(bks):
            if idx < 4:
                inv = INV.compute_phase_a_invariants(b, fast_mode=True)
                i1_s0_k.append(inv["I1"]["S0_B_8500"]["wb_k_star"])
                i1_s0_kn.append(inv["I1"]["S0_B_8500"]["kn_gain_2_3"])
                i1_s4_k.append(inv["I1"]["S4_B_8500"]["wb_k_star"])
                i1_s4_kn.append(inv["I1"]["S4_B_8500"]["kn_gain_2_3"])
            m1_bnd1.append(M.compute_m1_g_lex(b, compute_diagnostics=False)["G_lex"])
            # ALL3 bnd2
            st = defaultdict(lambda: {0: [], 1: []})
            for loc in b.loci:
                if loc.is_prose and loc.lang in ("A", "B") and loc.hand in "12345":
                    for a, c in loc.contiguous_pairs():
                        if len(a) >= 3 and len(c) >= 3 and not M.levenshtein_le2(a, c):
                            st[(loc.lang, loc.hand, loc.illus)][loc.bifolio_split].append((a, c))
            tg, tn = 0.0, 0
            for k in sorted(st.keys()):
                if len(st[k][0]) >= 80 and len(st[k][1]) >= 80:
                    g1, n1 = eval_dirichlet_kchar(st[k][0], st[k][1], k_char=2)
                    g2, n2 = eval_dirichlet_kchar(st[k][1], st[k][0], k_char=2)
                    tg += g1 + g2; tn += n1 + n2
            m1_all3.append(tg / max(1, tn))
            # M2 raw & slot_ortho
            m2_raw.append(fast_m2_adj(b, "raw"))
            m2_ortho.append(fast_m2_adj(b, "slot_ortho"))
            # M3 S_clause
            m3_scl.append(M.compute_m3_s_clause(b)["S_clause"])

        joint[aname] = {
            "I1_S0_k": round(float(np.mean(i1_s0_k)), 2),
            "I1_S0_kn23": round(float(np.mean(i1_s0_kn)), 4),
            "I1_S4_k": round(float(np.mean(i1_s4_k)), 2),
            "I1_S4_kn23": round(float(np.mean(i1_s4_kn)), 4),
            "M1_bnd1": round(float(np.mean(m1_bnd1)), 5),
            "M1_ALL3": round(float(np.mean(m1_all3)), 5),
            "M2_raw_adj": round(float(np.mean(m2_raw)), 5),
            "M2_slot_ortho_adj": round(float(np.mean(m2_ortho)), 5),
            "M3_S_clause": round(float(np.mean(m3_scl)), 6),
        }

    out = {
        "elapsed_sec": round(time.time() - t0, 2),
        "voynich_all3_residual_decomposition": decomp,
        "joint_homophonic_strict_i1_class_a": joint,
    }
    out_path = AUDIT_DIR / "m1_deep_dive_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== VOYNICH M1 ALL3 RESIDUAL DECOMPOSITION (free vs line-pos & bnd2 vs bnd3) ===")
    for vn in ["ZL_full", "ZL_strict_dot", "IT"]:
        print(f"\n--- {vn} ---")
        for cfg in ["ALL3_bnd2", "ALL3_bnd3"]:
            c = decomp[vn][cfg]
            nf = c["nulls"]["within_folio_free"]
            np_ = c["nulls"]["within_folio_pos_stratified"]
            print(f"  {cfg}: obs={c['obs_global']:+.6f} | vs_free_ex={nf['excess']:+.6f}(z={nf['z']:+.2f},p={nf['p']:.4f}) | vs_POS_ex={np_['excess']:+.6f}(z={np_['z']:+.2f},p={np_['p']:.4f})")
            for stk, sd in np_["per_stratum"].items():
                print(f"      {stk}: obs={sd['obs']:+.5f} pos_null={sd['null_mean']:+.5f} EX={sd['excess']:+.5f}(z={sd['z']:+.2f},p={sd['p']:.3f})")
        print(f"  Top 6 ALL3_bnd3 pairs: {[(x['pair'], x['n'], x['contrib']) for x in decomp[vn]['ALL3_bnd3']['top10_pairs'][:6]]}")

    print("\n=== JOINT I1 + M1 + M2 + M3 PROFILE OF HOMOPHONIC & STRICT-I1 CLASS A ===")
    for an, ad in joint.items():
        print(
            f"  {an:34s} | I1 S0(k*={ad['I1_S0_k']:.1f},kn={ad['I1_S0_kn23']:+.4f}) S4(k*={ad['I1_S4_k']:.1f},kn={ad['I1_S4_kn23']:+.4f}) | "
            f"M1 bnd1={ad['M1_bnd1']:+.5f} ALL3={ad['M1_ALL3']:+.5f} | M2 ortho={ad['M2_slot_ortho_adj']:+.4f} | M3 S_cl={ad['M3_S_clause']:+.5f}"
        )
    print(f"\nDone in {time.time() - t0:.1f}s -> {out_path}")


if __name__ == "__main__":
    main()
