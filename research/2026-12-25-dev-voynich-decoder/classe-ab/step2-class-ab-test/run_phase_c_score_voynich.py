#!/usr/bin/env python3
"""Phase C: Verify `protocol_locked.json` checksums, score Voynich views
(`ZL_full`, `ZL_aligned`, `IT`, `ZL_full_strict_dot`), compute bifolio-cluster CIs,
exact permutation p-values, and exact empirical positions vs the 450 Phase B simulations.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

from metrics import (
    _dirichlet_bigram_fold,
    compute_all_metrics,
    compute_m1_g_lex,
    compute_m2_r_conj,
    compute_m3_s_clause,
    levenshtein_le2,
)
from parser_clean import (
    Book,
    Locus,
    REPO_ROOT,
    load_timm_clean,
    load_voynich_views,
)

OUT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _position_vs_sim(val: float, sim_vals: Sequence[float]) -> Dict[str, object]:
    a = np.array(sim_vals, dtype=np.float64)
    n = len(a)
    n_le = int(np.sum(a <= val))
    n_ge = int(np.sum(a >= val))
    mu = float(np.mean(a))
    sd = float(np.std(a, ddof=1)) if n > 1 else 1e-12
    return {
        "n": n,
        "sim_mean": round(mu, 6),
        "sim_sd": round(sd, 6),
        "sim_p05": round(float(np.percentile(a, 5)), 6),
        "sim_median": round(float(np.percentile(a, 50)), 6),
        "sim_p95": round(float(np.percentile(a, 95)), 6),
        "sim_min": round(float(np.min(a)), 6),
        "sim_max": round(float(np.max(a)), 6),
        "z_score": round((val - mu) / max(sd, 1e-12), 3),
        "empirical_pct_le": round(100.0 * n_le / max(1, n), 2),
        "p_sim_ge": round((n_ge + 1.0) / (n + 1.0), 5),
        "p_sim_le": round((n_le + 1.0) / (n + 1.0), 5),
    }


def bootstrap_m1_by_bifolio(
    book: Book,
    kappa: float = 1000.0,
    n_boot: int = 500,
    seed: int = 202601,
) -> Dict[str, object]:
    """Bifolio-cluster bootstrap 95% CI for M1 (resampling whole physical bifolios per (L, H, split))."""
    # Group Lev>2 prose pairs by (L, H, split, bifolio_key)
    cell_bf_pairs: Dict[Tuple[str, str, int], List[List[Tuple[str, str]]]] = defaultdict(list)
    tmp: Dict[Tuple[str, str, int, str, str], List[Tuple[str, str]]] = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        k = (loc.lang, loc.hand, loc.bifolio_split, loc.quire, loc.bifolio)
        for a, b in loc.contiguous_pairs():
            if not levenshtein_le2(a, b):
                tmp[k].append((a, b))
    for (L, H, sp, q, bf), plist in sorted(tmp.items()):
        if plist:
            cell_bf_pairs[(L, H, sp)].append(plist)

    valid_lh = sorted({(L, H) for (L, H, sp) in cell_bf_pairs if (L, H, 0) in cell_bf_pairs and (L, H, 1) in cell_bf_pairs})
    rng = np.random.default_rng(seed)
    boot_all = np.empty(n_boot, dtype=np.float64)
    boot_b = np.empty(n_boot, dtype=np.float64)

    for bi in range(n_boot):
        tot_g = 0.0; tot_n = 0
        tot_gb = 0.0; tot_nb = 0
        for L, H in valid_lh:
            c0 = cell_bf_pairs[(L, H, 0)]
            c1 = cell_bf_pairs[(L, H, 1)]
            idx0 = rng.integers(0, len(c0), size=len(c0))
            idx1 = rng.integers(0, len(c1), size=len(c1))
            p0 = [p for ii in idx0 for p in c0[int(ii)]]
            p1 = [p for ii in idx1 for p in c1[int(ii)]]
            if len(p0) < 80 or len(p1) < 80:
                continue
            g01, n01 = _dirichlet_bigram_fold(p0, p1, kappa=kappa, mode="bnd1")
            g10, n10 = _dirichlet_bigram_fold(p1, p0, kappa=kappa, mode="bnd1")
            tot_g += g01 + g10; tot_n += n01 + n10
            if L == "B":
                tot_gb += g01 + g10; tot_nb += n01 + n10
        boot_all[bi] = tot_g / max(1, tot_n)
        boot_b[bi] = tot_gb / max(1, tot_nb)

    return {
        "n_boot": n_boot,
        "G_lex_ci95": [round(float(np.percentile(boot_all, 2.5)), 6), round(float(np.percentile(boot_all, 97.5)), 6)],
        "G_lex_boot_se": round(float(np.std(boot_all, ddof=1)), 6),
        "G_lex_B_ci95": [round(float(np.percentile(boot_b, 2.5)), 6), round(float(np.percentile(boot_b, 97.5)), 6)],
    }


def permute_m1_within_folio_order(
    book: Book,
    obs_val: float,
    kappa: float = 1000.0,
    n_perm: int = 300,
    seed: int = 202602,
) -> Dict[str, object]:
    """Within-folio word-order permutation null for M1 (preserves folio/bifolio unigrams & segment lengths, destroys syntax)."""
    # Pre-extract prose segments per (L, H, split, page)
    page_segs: Dict[Tuple[str, str, int, str], List[int]] = defaultdict(list)
    page_words: Dict[Tuple[str, str, int, str], List[str]] = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        k = (loc.lang, loc.hand, loc.bifolio_split, loc.page)
        for seg in loc.segments:
            # Break segment around None (unreadable) just like contiguous_pairs()
            run: List[str] = []
            for w in seg:
                if w is None:
                    if len(run) >= 2:
                        page_segs[k].append(len(run))
                        page_words[k].extend(run)
                    run = []
                else:
                    run.append(w)
            if len(run) >= 2:
                page_segs[k].append(len(run))
                page_words[k].extend(run)

    keys_by_lh_sp: Dict[Tuple[str, str, int], List[Tuple[str, str, int, str]]] = defaultdict(list)
    for k in sorted(page_words.keys()):
        keys_by_lh_sp[(k[0], k[1], k[2])].append(k)
    valid_lh = sorted({(k[0], k[1]) for k in page_words.keys() if (k[0], k[1], 0) in keys_by_lh_sp and (k[0], k[1], 1) in keys_by_lh_sp})

    rng = np.random.default_rng(seed)
    perm_vals = np.empty(n_perm, dtype=np.float64)
    ge = 0
    for pi in range(n_perm):
        tot_g = 0.0; tot_n = 0
        for L, H in valid_lh:
            sp_pairs = {0: [], 1: []}
            for sp in (0, 1):
                for pk in keys_by_lh_sp[(L, H, sp)]:
                    ws = list(page_words[pk])
                    rng.shuffle(ws)
                    pos = 0
                    for slen in page_segs[pk]:
                        for j in range(pos, pos + slen - 1):
                            a, b = ws[j], ws[j + 1]
                            if not levenshtein_le2(a, b):
                                sp_pairs[sp].append((a, b))
                        pos += slen
            p0, p1 = sp_pairs[0], sp_pairs[1]
            if len(p0) < 80 or len(p1) < 80:
                continue
            g01, n01 = _dirichlet_bigram_fold(p0, p1, kappa=kappa, mode="bnd1")
            g10, n10 = _dirichlet_bigram_fold(p1, p0, kappa=kappa, mode="bnd1")
            tot_g += g01 + g10; tot_n += n01 + n10
        v = tot_g / max(1, tot_n)
        perm_vals[pi] = v
        if v >= obs_val - 1e-12:
            ge += 1

    return {
        "n_perm": n_perm,
        "perm_null_mean": round(float(np.mean(perm_vals)), 6),
        "perm_null_sd": round(float(np.std(perm_vals, ddof=1)), 6),
        "perm_null_p95": round(float(np.percentile(perm_vals, 95)), 6),
        "p_perm": round((ge + 1.0) / (n_perm + 1.0), 6),
    }


def permute_m3_short_para_labels(
    book: Book,
    obs_s_clause: float,
    obs_s_pi: float,
    kappa_bi: float = 1000.0,
    n_perm: int = 200,
    seed: int = 202603,
) -> Dict[str, object]:
    """Exact permutation null for M3: permute which prose lines carry `is_short_para` within each (L, H, split).

    Preserves 100% of real Voynich text, word order, sandhi, and bigrams while destroying
    any true association between Short_PARA closure types and MID_LINE syntagmatic breaks!
    """
    prose_by_cell: Dict[Tuple[str, str, int], List[Locus]] = defaultdict(list)
    orig_flags: Dict[int, bool] = {}
    for idx, loc in enumerate(book.loci):
        if loc.is_prose and loc.lang in ("A", "B") and loc.hand in "12345":
            prose_by_cell[(loc.lang, loc.hand, loc.bifolio_split)].append(loc)
            orig_flags[id(loc)] = loc.is_short_para

    rng = np.random.default_rng(seed)
    p_sc = np.empty(n_perm, dtype=np.float64)
    p_pi = np.empty(n_perm, dtype=np.float64)
    ge_sc = 0
    ge_pi = 0

    try:
        for i in range(n_perm):
            for locs in prose_by_cell.values():
                flags = [orig_flags[id(l)] for l in locs]
                rng.shuffle(flags)
                for l, fl in zip(locs, flags):
                    l.is_short_para = fl
            r = compute_m3_s_clause(book, kappa_bi=kappa_bi)
            v_sc = float(r["S_clause"])
            v_pi = float(r["S_pi_reset"])
            p_sc[i] = v_sc
            p_pi[i] = v_pi
            if v_sc >= obs_s_clause - 1e-12:
                ge_sc += 1
            if v_pi >= obs_s_pi - 1e-12:
                ge_pi += 1
    finally:
        # Always restore exact original flags
        for locs in prose_by_cell.values():
            for l in locs:
                l.is_short_para = orig_flags[id(l)]

    return {
        "n_perm": n_perm,
        "S_clause_perm_null_mean": round(float(np.mean(p_sc)), 6),
        "S_clause_perm_null_p95": round(float(np.percentile(p_sc, 95)), 6),
        "S_clause_p_perm": round((ge_sc + 1.0) / (n_perm + 1.0), 6),
        "S_pi_reset_perm_null_mean": round(float(np.mean(p_pi)), 6),
        "S_pi_reset_perm_null_p95": round(float(np.percentile(p_pi, 95)), 6),
        "S_pi_reset_p_perm": round((ge_pi + 1.0) / (n_perm + 1.0), 6),
    }


def jackknife_m1_by_bifolio(
    book: Book,
    obs_val: float,
    obs_val_b: float,
    kappa: float = 1000.0,
) -> Dict[str, object]:
    """Exact delete-1-bifolio jackknife SE & 95% CI for M1 (zero duplication bias!)."""
    bf_pairs: Dict[Tuple[str, str], Dict[Tuple[str, str, int], List[Tuple[str, str]]]] = defaultdict(lambda: defaultdict(list))
    all_cell: Dict[Tuple[str, str, int], List[Tuple[str, str]]] = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        qb = (loc.quire, loc.bifolio)
        cell = (loc.lang, loc.hand, loc.bifolio_split)
        for a, b in loc.contiguous_pairs():
            if not levenshtein_le2(a, b):
                bf_pairs[qb][cell].append((a, b))
                all_cell[cell].append((a, b))

    valid_lh = sorted({(L, H) for (L, H, sp) in all_cell if (L, H, 0) in all_cell and (L, H, 1) in all_cell})
    bifolios = sorted(bf_pairs.keys())
    jk_all = []
    jk_b = []
    for drop_qb in bifolios:
        tot_g = 0.0; tot_n = 0
        tot_gb = 0.0; tot_nb = 0
        for L, H in valid_lh:
            # Reconstruct pairs excluding drop_qb
            p0 = [p for qb, d in bf_pairs.items() if qb != drop_qb for p in d.get((L, H, 0), ())]
            p1 = [p for qb, d in bf_pairs.items() if qb != drop_qb for p in d.get((L, H, 1), ())]
            if len(p0) < 80 or len(p1) < 80:
                continue
            g01, n01 = _dirichlet_bigram_fold(p0, p1, kappa=kappa, mode="bnd1")
            g10, n10 = _dirichlet_bigram_fold(p1, p0, kappa=kappa, mode="bnd1")
            tot_g += g01 + g10; tot_n += n01 + n10
            if L == "B":
                tot_gb += g01 + g10; tot_nb += n01 + n10
        jk_all.append(tot_g / max(1, tot_n))
        jk_b.append(tot_gb / max(1, tot_nb))

    a_all = np.array(jk_all, dtype=np.float64)
    a_b = np.array(jk_b, dtype=np.float64)
    n = len(a_all)
    se_all = float(np.sqrt(((n - 1.0) / n) * np.sum((a_all - np.mean(a_all)) ** 2)))
    se_b = float(np.sqrt(((n - 1.0) / n) * np.sum((a_b - np.mean(a_b)) ** 2)))
    return {
        "n_bifolios": n,
        "G_lex_jk_se": round(se_all, 6),
        "G_lex_jk_ci95": [round(obs_val - 1.96 * se_all, 6), round(obs_val + 1.96 * se_all, 6)],
        "G_lex_B_jk_se": round(se_b, 6),
        "G_lex_B_jk_ci95": [round(obs_val_b - 1.96 * se_b, 6), round(obs_val_b + 1.96 * se_b, 6)],
    }


def score_timm_m1_reference(kappa: float = 1000.0) -> Dict[str, object]:
    """Reference diagnostic on clean Timm synthetic text (#Properties stripped, 10,832 tokens).

    Splits into 20 alternating sequential blocks (even vs odd blocks) to mirror bifolio split.
    """
    lines = load_timm_clean()
    ws = [w for ln in lines for w in ln]
    block_size = max(1, len(ws) // 20)
    p0: List[Tuple[str, str]] = []
    p1: List[Tuple[str, str]] = []
    p0_raw: List[Tuple[str, str]] = []
    p1_raw: List[Tuple[str, str]] = []
    for b_idx in range(20):
        lo = b_idx * block_size
        hi = len(ws) if b_idx == 19 else (b_idx + 1) * block_size
        chunk = ws[lo:hi]
        tgt = p0 if (b_idx % 2 == 0) else p1
        tgt_r = p0_raw if (b_idx % 2 == 0) else p1_raw
        for j in range(len(chunk) - 1):
            a, b = chunk[j], chunk[j + 1]
            tgt_r.append((a, b))
            if not levenshtein_le2(a, b):
                tgt.append((a, b))
    g01, n01 = _dirichlet_bigram_fold(p0, p1, kappa=kappa, mode="bnd1")
    g10, n10 = _dirichlet_bigram_fold(p1, p0, kappa=kappa, mode="bnd1")
    u01, nu01 = _dirichlet_bigram_fold(p0_raw, p1_raw, kappa=kappa, mode="unigram")
    u10, nu10 = _dirichlet_bigram_fold(p1_raw, p0_raw, kappa=kappa, mode="unigram")
    return {
        "n_tokens_clean": len(ws),
        "n_pairs_lev_gt2": n01 + n10,
        "G_lex_bnd1_lev_gt2": round((g01 + g10) / max(1, n01 + n10), 6),
        "G_lex_unigram_raw": round((u01 + u10) / max(1, nu01 + nu10), 6),
    }


def main() -> None:
    t0 = time.time()
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), text=True).strip()
    git_status = subprocess.check_output(["git", "status", "--short"], cwd=str(REPO_ROOT), text=True).strip()
    assert git_status == "", f"Repository not clean: {git_status}"

    lock_path = OUT_DIR / "protocol_locked.json"
    sim_path = OUT_DIR / "phase_b_simulations.json"
    locked = json.loads(lock_path.read_text(encoding="utf-8"))
    sims = json.loads(sim_path.read_text(encoding="utf-8"))["rows"]

    # 1. Verify exact SHA-256 lock before scoring Voynich!
    assert locked["repo_head"] == git_head, f"HEAD mismatch: {locked['repo_head']} != {git_head}"
    for fname, expected_sha in locked["code_sha256"].items():
        actual_sha = _sha256(OUT_DIR / fname)
        assert actual_sha == expected_sha, f"Lock broken! {fname} modified after Phase B!"
    print("Protocol lock SHA-256 integrity verified (0 post-hoc edits).")

    kappa_m1 = float(locked["hyperparameters"]["kappa_m1"])
    tau_m1 = float(locked["gates"]["M1_G_lex"]["threshold_tau"])
    tau_m1_b = float(locked["gates"]["M1_G_lex_B"]["threshold_tau"])
    tau_m2 = float(locked["gates"]["M2_R_conj"]["threshold_tau"])
    tau_m3 = float(locked["gates"]["M3_S_clause"]["threshold_tau"])
    tau_m3_pi = float(locked["gates"]["M3_S_pi_reset"]["threshold_tau"])

    # Organize Phase B simulation arrays for empirical ranking
    sim_by_arm: Dict[str, List[Dict[str, object]]] = defaultdict(list)
    for r in sims:
        sim_by_arm[r["arm"]].append(r)
    sim_a_all = sim_by_arm["class_A_latin"] + sim_by_arm["class_A_italian"]
    sim_int_all = sim_by_arm["interm_latin"] + sim_by_arm["interm_italian"]

    def rank_against_all(metric_key: str, val: float) -> Dict[str, object]:
        return {
            "vs_class_B_200": _position_vs_sim(val, [r[metric_key] for r in sim_by_arm["class_B"]]),
            "vs_class_A_200": _position_vs_sim(val, [r[metric_key] for r in sim_a_all]),
            "vs_class_A_latin_100": _position_vs_sim(val, [r[metric_key] for r in sim_by_arm["class_A_latin"]]),
            "vs_class_A_italian_100": _position_vs_sim(val, [r[metric_key] for r in sim_by_arm["class_A_italian"]]),
            "vs_intermediate_50": _position_vs_sim(val, [r[metric_key] for r in sim_int_all]),
        }

    # 2. Load Voynich views
    views = load_voynich_views(strict_dot=False)
    views_strict = load_voynich_views(strict_dot=True)
    target_books = {
        "ZL_full": views["ZL_full"],
        "ZL_aligned": views["ZL_aligned"],
        "IT": views["IT"],
        "ZL_full_strict_dot": views_strict["ZL_full"],
    }

    voynich_results: Dict[str, object] = {}
    for vname, bk in target_books.items():
        tv = time.time()
        include_fros = (vname in ("ZL_full", "ZL_full_strict_dot"))
        res = compute_all_metrics(
            bk,
            kappa_m1=kappa_m1,
            m2_n_perm=5000,
            m2_perm_seed=20261225,
            compute_diagnostics=True,
            include_fros=include_fros,
        )
        # M2 prose-only sensitivity check
        m2_prose = compute_m2_r_conj(bk, n_perm=5000, perm_seed=20261299, prose_only=True, include_fros=False)

        # CIs & permutation tests on main 3 views
        if vname in ("ZL_full", "ZL_aligned", "IT"):
            m1_jk = jackknife_m1_by_bifolio(bk, float(res["M1"]["G_lex"]), float(res["M1"]["G_lex_B_strat"]), kappa=kappa_m1)
            m1_perm = permute_m1_within_folio_order(bk, float(res["M1"]["G_lex"]), kappa=kappa_m1, n_perm=300, seed=202602)
            m3_perm = permute_m3_short_para_labels(
                bk, float(res["M3"]["S_clause"]), float(res["M3"]["S_pi_reset"]),
                kappa_bi=kappa_m1, n_perm=200, seed=202603,
            )
        else:
            m1_jk = jackknife_m1_by_bifolio(bk, float(res["M1"]["G_lex"]), float(res["M1"]["G_lex_B_strat"]), kappa=kappa_m1)
            m1_perm = permute_m1_within_folio_order(bk, float(res["M1"]["G_lex"]), kappa=kappa_m1, n_perm=200, seed=202602)
            m3_perm = None

        m1_val = float(res["M1"]["G_lex"])
        m1_b_val = float(res["M1"]["G_lex_B_strat"])
        m2_val = float(res["M2"]["R_conj"])
        m3_val = float(res["M3"]["S_clause"])
        m3_pi_val = float(res["M3"]["S_pi_reset"])

        voynich_results[vname] = {
            "metrics": res,
            "M2_prose_only": {
                "R_conj": m2_prose["R_conj"],
                "global_11_strata": m2_prose["global_11_strata"],
                "herbal_A": m2_prose["herbal_A"],
                "quire_M": m2_prose["quire_M"],
                "quire_T": m2_prose["quire_T"],
                "n_rare_lemmas_2_4": m2_prose["n_rare_lemmas_2_4"],
            },
            "uncertainty": {
                "M1_bifolio_jackknife": m1_jk,
                "M1_within_folio_order_perm": m1_perm,
                "M3_short_para_label_perm": m3_perm,
            },
            "vs_locked_thresholds": {
                "M1_G_lex": {
                    "value": m1_val,
                    "tau": tau_m1,
                    "above_tau": bool(m1_val >= tau_m1),
                    "gate_status": locked["gates"]["M1_G_lex"]["status"],
                },
                "M1_G_lex_B": {
                    "value": m1_b_val,
                    "tau": tau_m1_b,
                    "above_tau": bool(m1_b_val >= tau_m1_b),
                    "gate_status": locked["gates"]["M1_G_lex_B"]["status"],
                },
                "M2_R_conj": {
                    "value": m2_val,
                    "tau": tau_m2,
                    "above_tau": bool(m2_val >= tau_m2),
                    "p_perm_global": res["M2"]["global_11_strata"].get("p_perm"),
                    "gate_status": locked["gates"]["M2_R_conj"]["status"],
                },
                "M3_S_clause": {
                    "value": m3_val,
                    "tau": tau_m3,
                    "above_tau": bool(m3_val >= tau_m3),
                    "p_perm": m3_perm["S_clause_p_perm"] if m3_perm else None,
                    "gate_status": locked["gates"]["M3_S_clause"]["status"],
                },
                "M3_S_pi_reset": {
                    "value": m3_pi_val,
                    "tau": tau_m3_pi,
                    "above_tau": bool(m3_pi_val >= tau_m3_pi),
                    "p_perm": m3_perm["S_pi_reset_p_perm"] if m3_perm else None,
                    "gate_status": locked["gates"]["M3_S_pi_reset"]["status"],
                },
            },
            "positions_vs_simulations": {
                "M1_G_lex": rank_against_all("M1_G_lex", m1_val),
                "M1_G_lex_B": rank_against_all("M1_G_lex_B", m1_b_val),
                "M2_R_conj": rank_against_all("M2_R_conj", m2_val),
                "M3_S_clause": rank_against_all("M3_S_clause", m3_val),
                "M3_S_pi_reset": rank_against_all("M3_S_pi_reset", m3_pi_val),
            },
            "elapsed_sec": round(time.time() - tv, 2),
        }

        print(f"\n=== VOYNICH {vname} ({time.time()-tv:.1f}s) ===")
        print(f"  M1 G_lex (all)  = {m1_val:+.6f} (tau={tau_m1:+.6f}, above={m1_val>=tau_m1}) | B={m1_b_val:+.6f} | A={res['M1']['G_lex_A_strat']:+.6f} | ext={res['M1']['G_lex_ext']:+.6f}")
        print(f"     M1 diag      : k500={res['M1']['G_lex_k500']:+.6f}, k2000={res['M1']['G_lex_k2000']:+.6f}, uni_B_filt={res['M1']['G_lex_unigram_B_filt']:+.6f}, uni_B_raw={res['M1']['G_lex_unigram_B_raw']:+.6f}, uni_B_pool={res['M1']['G_lex_unigram_B_pooled_raw']:+.6f}")
        if m1_jk:
            print(f"     M1 95% JK-CI : {m1_jk['G_lex_jk_ci95']} (SE={m1_jk['G_lex_jk_se']}) | within-folio order p_perm={m1_perm['p_perm']} (null={m1_perm['perm_null_mean']:+.6f})", flush=True)
        g2 = res["M2"]["global_11_strata"]
        h2 = res["M2"]["herbal_A"]
        m2q = res["M2"]["quire_M"]
        t2 = res["M2"]["quire_T"]
        print(f"  M2 R_conj (glob)= {g2['R_conj']:+.6f} (p={g2['p_perm']}, unadj={g2['R_conj_unadj']:+.6f}, p_u={g2['p_perm_unadj']}) | tau={tau_m2:+.6f} [EXPLORATORY/GATE_FAIL]")
        print(f"     Herbal A={h2['R_conj']:+.5f} (p={h2['p_perm']}) | Quire M={m2q['R_conj']:+.5f} (p={m2q['p_perm']}) | Quire T={t2['R_conj']:+.5f} (p={t2['p_perm']}) | n_rare={res['M2']['n_rare_lemmas_2_4']}")
        print(f"     M2 prose_only= {m2_prose['R_conj']:+.6f} (p={m2_prose['global_11_strata']['p_perm']})")
        if include_fros and res["M2"].get("fRos_cross_hand"):
            fr4_all = res["M2"]["fRos_cross_hand"]["df_2_to_4_all_pages"]
            fr4_b = res["M2"]["fRos_cross_hand"]["df_2_to_4_currier_B"]
            fr6_b = res["M2"]["fRos_cross_hand"]["df_2_to_6_currier_B"]
            print(f"     fRos vs f85-86 (df 2-4 all): R={fr4_all['R_fRos_morph_ctrl']:+.5f} (p={fr4_all['p_perm']}, shared={fr4_all['n_shared_rare_lemmas']})")
            print(f"     fRos vs f85-86 (df 2-4 B)  : R={fr4_b['R_fRos_morph_ctrl']:+.5f} (p={fr4_b['p_perm']}, shared={fr4_b['n_shared_rare_lemmas']})")
            print(f"     fRos vs f85-86 (df 2-6 B)  : R={fr6_b['R_fRos_morph_ctrl']:+.5f} (p={fr6_b['p_perm']}, shared={fr6_b['n_shared_rare_lemmas']})")
        print(f"  M3 S_clause     = {m3_val:+.6f} (tau={tau_m3:+.6f}, B={res['M3']['S_clause_B']:+.6f}) | S_pi_reset={m3_pi_val:+.6f} | S_reset_3bin={res['M3']['S_reset_3bin']:+.6f} [EXPLORATORY/GATE_FAIL]")
        if m3_perm:
            print(f"     M3 p_perm    : S_clause p={m3_perm['S_clause_p_perm']} (null={m3_perm['S_clause_perm_null_mean']:+.6f}) | S_pi_reset p={m3_perm['S_pi_reset_p_perm']} (null={m3_perm['S_pi_reset_perm_null_mean']:+.6f})")

    timm_ref = score_timm_m1_reference(kappa=kappa_m1)
    print(f"\n=== TIMM CLEAN REFERENCE (#Properties stripped, n={timm_ref['n_tokens_clean']}) ===")
    print(f"  G_lex_bnd1_lev_gt2 = {timm_ref['G_lex_bnd1_lev_gt2']:+.6f} | G_lex_unigram_raw = {timm_ref['G_lex_unigram_raw']:+.6f}")

    # 3. Save complete Phase C results
    out = {
        "scored_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "repo_head": git_head,
        "protocol_locked_utc": locked["locked_utc"],
        "code_sha256_verified": True,
        "global_gate_summary": locked["global_gate_summary"],
        "voynich": voynich_results,
        "timm_clean_reference": timm_ref,
        "total_elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = OUT_DIR / "phase_c_voynich_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved complete Phase C Voynich results to {out_path} in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    main()
