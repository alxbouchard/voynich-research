#!/usr/bin/env python3
"""Independent Audit Script 5: Supplementary Targeted Checks.
1. Exact Study 1 (`rare_tfidf`) df-scope check (within-section df vs global df) + IT fRos H4 vs f85-86 H2.
2. M3 Allen truncation audit (`exact_allen_last_dx350`), a[-3:] FE for `qo-`, and per-stratum breakdown.
3. Complete I1-I8 controls realism table from `phase_a_invariants.json` + independent verification.
"""

from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")

sys.path.insert(0, str(STEP2_DIR))
sys.path.insert(0, str(AUDIT_DIR))
import metrics as M  # noqa: E402
import parser_clean as P  # noqa: E402
from audit_m2_ablation import (  # noqa: E402
    eval_fros_with_lmap,
    map_diam1_clique,
    map_rare_only_diam1,
    map_raw,
    map_slot_ortho_norm,
    map_step2_star,
)
from audit_m3_clause import _fe_ols_slope_and_t  # noqa: E402


def check_study1_df_scope(bk: P.Book, section: str) -> Dict[str, object]:
    """Compare global df in [2..4] vs section-local df in [2..4] for Herbal A and Quire T."""
    # Gather leaves in section
    if section == "herbal_A":
        lids = [lid for lid in bk.leaves_order if bk.leaves[lid].lang == "A" and bk.leaves[lid].hand == "1" and bk.leaves[lid].illus == "H"]
    elif section == "quire_T":
        lids = [lid for lid in bk.leaves_order if bk.leaves[lid].quire == "T"]
    else:
        raise ValueError(section)

    out = {}
    for scope in ("global_df", "section_df"):
        if scope == "global_df":
            df_lids = list(bk.leaves_order)
        else:
            df_lids = lids
        df = Counter()
        leaf_cnts = {}
        for lid in df_lids:
            c = Counter(bk.leaves[lid].all_words())
            leaf_cnts[lid] = c
            for w in c:
                df[w] += 1
        n_docs = len(df_lids)
        rare = {w for w, d in df.items() if 2 <= d <= 4}
        idf = {w: math.log(n_docs / df[w]) for w in rare}
        vecs = {}
        for lid in lids:
            v = {w: (1.0 + math.log(cnt)) * idf[w] for w, cnt in leaf_cnts[lid].items() if w in rare}
            nrm = math.sqrt(sum(x * x for x in v.values()))
            vecs[lid] = {w: x / nrm for w, x in v.items()} if nrm > 0 else {}

        # Group by stratum (Q, H, L, I)
        strata = defaultdict(list)
        for lid in lids:
            lr = bk.leaves[lid]
            strata[(lr.quire, lr.hand, lr.lang, lr.illus)].append(lid)

        # Evaluate raw cosine diff (d>=2) + 5000 exact permutations
        conj_vals, non_vals = [], []
        stratum_data = []
        for sk, slids in sorted(strata.items()):
            pos = {lid: i for i, lid in enumerate(slids)}
            pairs = []
            for i in range(len(slids)):
                for j in range(i + 1, len(slids)):
                    l1, l2 = slids[i], slids[j]
                    if abs(pos[l1] - pos[l2]) < 2:
                        continue
                    v1, v2 = vecs[l1], vecs[l2]
                    if len(v1) > len(v2):
                        v1, v2 = v2, v1
                    sim = sum(val * v2[w] for w, val in v1.items() if w in v2)
                    c = 1 if (bk.leaves[l1].quire == bk.leaves[l2].quire and bk.leaves[l1].bifolio == bk.leaves[l2].bifolio) else 0
                    pairs.append((i, j, sim, c))
                    (conj_vals if c else non_vals).append(sim)
            if any(p[3] == 1 for p in pairs) and any(p[3] == 0 for p in pairs):
                stratum_data.append((len(slids), pairs, [bk.leaves[l].bifolio for l in slids]))

        obs = float(np.mean(conj_vals) - np.mean(non_vals)) if conj_vals and non_vals else 0.0
        rng = np.random.default_rng(202677)
        ge = 0
        n_perm = 5000
        for _ in range(n_perm):
            sc, sn = [], []
            for n_l, pairs, bfs in stratum_data:
                pbf = list(bfs)
                rng.shuffle(pbf)
                for i, j, sim, _ in pairs:
                    if pbf[i] == pbf[j]:
                        sc.append(sim)
                    else:
                        sn.append(sim)
            val = (float(np.mean(sc)) - float(np.mean(sn))) if sc and sn else 0.0
            if val >= obs - 1e-12:
                ge += 1
        out[scope] = {
            "n_rare": len(rare),
            "n_conj": len(conj_vals),
            "n_nonconj": len(non_vals),
            "diff_mean": round(obs, 5),
            "p_perm_5000": round((ge + 1.0) / (n_perm + 1.0), 5),
        }
    return out


def check_m3_clean_allen_and_tail3(bk: P.Book, name: str) -> Dict[str, object]:
    allen = P.load_allen_boxes()
    cats = Counter()
    by_lh = defaultdict(Counter)
    for l in bk.loci:
        if l.is_prose and l.is_p0 and l.is_para_end and l.dx1 is not None and l.dx1 > 350.0:
            wb = allen.get(l.locus_id)
            lw = l.last_word()
            if not wb or not lw:
                continue
            ae = P._clean_token(wb[-1][1]) or wb[-1][1]
            ws = l.clean_words()
            k = f"{l.lang}_H{l.hand}"
            if ae == lw:
                cats["exact"] += 1; by_lh[k]["exact"] += 1
            elif ae.endswith(lw) or lw.endswith(ae):
                cats["split_or_merged_space"] += 1; by_lh[k]["split_space"] += 1
            elif M.levenshtein_le1(ae, lw):
                cats["lev1_trans_diff"] += 1; by_lh[k]["lev1"] += 1
            elif ae in ws:
                cats["allen_truncated_earlier_in_line"] += 1; by_lh[k]["allen_truncated"] += 1
            else:
                cats["other_mismatch"] += 1; by_lh[k]["other"] += 1

    # Run intra-hand dx350 under ALL vs EXACT-ALLEN-LAST, computing S_clause + qo(t1, t2, t3) + gal + len + per-stratum
    modes = {}
    for mname, require_exact in [("intra_hand_all_dx350", False), ("intra_hand_exact_allen_dx350", True)]:
        sp_by_lh = defaultdict(lambda: {0: [], 1: []})
        mid_by_lh = defaultdict(lambda: {0: [], 1: []})
        n_sp_used = 0
        for l in bk.loci:
            if not l.is_prose or l.lang not in ("A", "B") or l.hand not in "12345":
                continue
            lh = (l.lang, l.hand)
            sp = l.bifolio_split
            if l.is_short_para:
                lw = l.last_word()
                if require_exact:
                    wb = allen.get(l.locus_id)
                    ae = (P._clean_token(wb[-1][1]) or wb[-1][1]) if wb else ""
                    if not lw or (ae != lw and not ae.endswith(lw) and not lw.endswith(ae)):
                        continue
                if lw and len(lw) >= 3 and not lw.startswith("qo") and not lw.endswith(("m", "g")):
                    sp_by_lh[lh][sp].append(lw)
                    n_sp_used += 1
            for a, b in l.interior_pairs():
                if len(a) < 3 or a.startswith("qo") or a.endswith(("m", "g")) or M.levenshtein_le2(a, b):
                    continue
                mid_by_lh[lh][sp].append((a, b))

        rows_fol = []
        rows_ent = []
        per_stratum_ent = defaultdict(list)
        per_stratum_qo = defaultdict(list)
        for lh in sorted(mid_by_lh.keys()):
            st = f"{lh[0]}_H{lh[1]}"
            for tr, te in ((0, 1), (1, 0)):
                sptr = sp_by_lh[lh][tr]; mtr = mid_by_lh[lh][tr]; mte = mid_by_lh[lh][te]
                if len(sptr) < 10 or len(mtr) < 80 or len(mte) < 80:
                    continue
                csp = Counter(sptr); nsp = len(sptr)
                cma = Counter(a for a, _ in mtr); nma = len(mtr); v = len(cma) + 1
                c_bi = defaultdict(Counter); c_a = Counter(); c_b = Counter(); c_c2 = Counter()
                c_bnd = defaultdict(Counter); c_tail = Counter(); vc2 = defaultdict(set)
                for a, b in mtr:
                    c2 = b[0]; c_bi[a][b] += 1; c_a[a] += 1; c_b[b] += 1; c_c2[c2] += 1
                    c_bnd[a[-1]][c2] += 1; c_tail[a[-1]] += 1; vc2[c2].add(b)
                ntr = len(mtr); nc2 = len(c_c2) + 1
                pm_c2 = {c2: (cnt + 0.5) / (ntr + 0.5 * nc2) for c2, cnt in c_c2.items()}
                pu_c2 = 0.5 / (ntr + 0.5 * nc2)
                dr = {c2: c_c2[c2] + 0.5 * (len(vc2[c2]) + 1) for c2 in c_c2}
                for a, b in mte:
                    pm = (cma.get(a, 0) + 0.5) / (nma + 0.5 * v)
                    ps = (csp.get(a, 0) + 20.0 * pm) / (nsp + 20.0)
                    sa = math.log(ps / pm)
                    fr = (
                        1.0 if b.startswith("qo") else 0.0,
                        1.0 if b[0] in "ktpf" else 0.0,
                        float(len(b)),
                        sa, float(len(a)),
                        f"{st}_{a[-1]}", f"{st}_{a[-2:]}", f"{st}_{a[-3:]}",
                    )
                    rows_fol.append(fr)
                    per_stratum_qo[st].append(fr)
                    na = c_a.get(a, 0); c2 = b[0]
                    if na > 0 and c2 in c_c2:
                        t = a[-1]; nt = c_tail.get(t, 0); pmm = pm_c2.get(c2, pu_c2)
                        pc2t = (c_bnd[t].get(c2, 0) + 5.0 * pmm) / (nt + 5.0) if nt > 0 else pmm
                        p_base = max(pc2t * ((c_b.get(b, 0) + 0.5) / dr[c2]), 1e-12)
                        p_bi = (c_bi[a].get(b, 0) + 1000.0 * p_base) / (na + 1000.0)
                        w = na / (na + 1000.0)
                        er = (-math.log2(p_bi / p_base), sa, math.log1p(na), w, w * w, float(len(a)), f"{st}_{t}")
                        rows_ent.append(er)
                        per_stratum_ent[st].append(er)

        ye = np.array([r[0] for r in rows_ent]); Xe = np.array([[r[1], r[2], r[3], r[4], r[5]] for r in rows_ent])
        yq = np.array([r[0] for r in rows_fol]); yg = np.array([r[1] for r in rows_fol]); yl = np.array([r[2] for r in rows_fol])
        Xf = np.array([[r[3], r[4]] for r in rows_fol])
        ps_out = {}
        for st in sorted(per_stratum_ent.keys()):
            ers = per_stratum_ent[st]; frs = per_stratum_qo[st]
            ps_out[st] = {
                "S_clause": _fe_ols_slope_and_t(
                    np.array([r[0] for r in ers]),
                    np.array([[r[1], r[2], r[3], r[4], r[5]] for r in ers]),
                    [r[6] for r in ers],
                ),
                "qo_t3": _fe_ols_slope_and_t(
                    np.array([r[0] for r in frs]),
                    np.array([[r[3], r[4]] for r in frs]),
                    [r[7] for r in frs],
                ),
            }
        modes[mname] = {
            "n_short_para_used": n_sp_used,
            "S_clause": _fe_ols_slope_and_t(ye, Xe, [r[6] for r in rows_ent]),
            "qo_FE_t1": _fe_ols_slope_and_t(yq, Xf, [r[5] for r in rows_fol]),
            "qo_FE_t2": _fe_ols_slope_and_t(yq, Xf, [r[6] for r in rows_fol]),
            "qo_FE_t3": _fe_ols_slope_and_t(yq, Xf, [r[7] for r in rows_fol]),
            "gal_init_FE_t3": _fe_ols_slope_and_t(yg, Xf, [r[7] for r in rows_fol]),
            "len_b_FE_t3": _fe_ols_slope_and_t(yl, Xf, [r[7] for r in rows_fol]),
            "per_stratum": ps_out,
        }

    return {
        "allen_last_word_categories": dict(cats),
        "allen_last_word_by_lh": {k: dict(v) for k, v in sorted(by_lh.items())},
        "modes": modes,
    }


def extract_full_i1_i8_table() -> Dict[str, object]:
    pa = json.loads((STEP2_DIR / "phase_a_invariants.json").read_text(encoding="utf-8"))
    out = {}
    for arm in ("ZL_full", "ZL_aligned", "IT"):
        out[f"voynich_{arm}"] = {k: round(float(v), 4) for k, v in pa["voynich_structural_invariants"][arm].items()}
    for arm in ("Class_B", "Class_A_Latin", "Class_A_Italian", "Intermediate"):
        out[arm] = {k: round(float(v["mean"]), 4) for k, v in pa["controls_invariants"][arm].items() if isinstance(v, dict) and "mean" in v}
    return out


def main() -> None:
    views = P.load_voynich_views(strict_dot=False)
    zl, it = views["ZL_full"], views["IT"]

    # 1. Study 1 df-scope check
    s1_check = {
        "ZL_herbal_A": check_study1_df_scope(zl, "herbal_A"),
        "ZL_quire_T": check_study1_df_scope(zl, "quire_T"),
        "IT_herbal_A": check_study1_df_scope(it, "herbal_A"),
        "IT_quire_T": check_study1_df_scope(it, "quire_T"),
    }

    # 2. IT fRos H4 vs f85-86 H2
    it_wc = Counter(w for lid in it.leaves_order for w in it.leaves[lid].all_words())
    it_df = Counter()
    for lid in it.leaves_order:
        for w in set(it.leaves[lid].all_words()):
            it_df[w] += 1
    it_fros = {
        "raw_no_lev": eval_fros_with_lmap(it, map_raw(it_wc, it_df)),
        "step2_star_lev1": eval_fros_with_lmap(it, map_step2_star(it_wc, it_df)),
        "diam1_clique_lev1": eval_fros_with_lmap(it, map_diam1_clique(it_wc, it_df)),
        "rare_only_diam1_lev1": eval_fros_with_lmap(it, map_rare_only_diam1(it_wc, it_df)),
        "slot_ortho_norm": eval_fros_with_lmap(it, map_slot_ortho_norm(it_wc, it_df)),
    }

    # 3. M3 clean Allen + a[-3:] FE + per-stratum
    m3_supp = {
        "ZL_full": check_m3_clean_allen_and_tail3(zl, "ZL_full"),
        "IT": check_m3_clean_allen_and_tail3(it, "IT"),
    }

    # 4. Complete I1-I8 table
    i1_i8 = extract_full_i1_i8_table()

    out = {
        "study1_df_scope_reproduction": s1_check,
        "IT_fRos_H4_vs_f85_86_H2": it_fros,
        "m3_allen_truncation_and_tail3": m3_supp,
        "phase_a_full_I1_I8_table": i1_i8,
    }
    out_path = AUDIT_DIR / "supplementary_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== STUDY 1 DF-SCOPE REPRODUCTION ===")
    for k, v in s1_check.items():
        print(f"  {k:14s}: global_df={v['global_df']} | section_df={v['section_df']}")
    print("\n=== IT fRos H4 vs f85-86 H2 ===")
    for m, fr in it_fros.items():
        print(f"  {m:21s} | {fr}")
    print("\n=== M3 ALLEN TRUNCATION & a[-3:] FE ===")
    for vn in ["ZL_full", "IT"]:
        print(f"  {vn}: cats={m3_supp[vn]['allen_last_word_categories']}")
        for mn, md in m3_supp[vn]["modes"].items():
            print(f"    {mn:30s} (n_sp={md['n_short_para_used']}) | S_cl={md['S_clause']['beta']:+.6f}(t={md['S_clause']['t']:+.2f}) | qo_t2={md['qo_FE_t2']['beta']:+.4f}(t={md['qo_FE_t2']['t']:+.2f}) | qo_t3={md['qo_FE_t3']['beta']:+.4f}(t={md['qo_FE_t3']['t']:+.2f}) | gal_t3={md['gal_init_FE_t3']['beta']:+.4f}(t={md['gal_init_FE_t3']['t']:+.2f}) | len_t3={md['len_b_FE_t3']['beta']:+.4f}(t={md['len_b_FE_t3']['t']:+.2f})")
            for st, psd in md["per_stratum"].items():
                print(f"      {st}: S_cl={psd['S_clause']['beta']:+.6f}(t={psd['S_clause']['t']:+.2f}) qo_t3={psd['qo_t3']['beta']:+.4f}(t={psd['qo_t3']['t']:+.2f})")
    print(f"\nSaved -> {out_path}")


if __name__ == "__main__":
    main()
