#!/usr/bin/env python3
"""Phase B: Run 450 deterministic simulations (200 Class B + 200 Class A + 50 Intermediate),
calibrate thresholds strictly on simulations (100+100 cal -> 100+100 OOS val -> 200+200 full),
evaluate the pre-registered >=95% / <=5% abstention gate, and write `protocol_locked.json`
BEFORE any Voynich scoring occurs.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

from generators import (
    GeneratorCalibration,
    SourceCorpus,
    fit_calibration_from_voynich,
    generate_class_a,
    generate_class_b,
    generate_intermediate,
    load_italian_corpus,
    load_latin_corpus,
)
from metrics import compute_all_metrics
from parser_clean import Book, REPO_ROOT, load_voynich_views

OUT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")

# Global worker state initialized once per worker process
_W_ZL: Book | None = None
_W_CAL: GeneratorCalibration | None = None
_W_LAT: SourceCorpus | None = None
_W_ITA: SourceCorpus | None = None

KAPPA_M1 = 1000.0


def _init_worker() -> None:
    global _W_ZL, _W_CAL, _W_LAT, _W_ITA
    _W_ZL = load_voynich_views()["ZL_full"]
    _W_CAL = fit_calibration_from_voynich(_W_ZL)
    _W_LAT = load_latin_corpus()
    _W_ITA = load_italian_corpus()


def _run_one(task: Tuple[str, str, int]) -> Dict[str, object]:
    arm, split_role, seed = task
    assert _W_ZL is not None and _W_CAL is not None and _W_LAT is not None and _W_ITA is not None
    if arm == "class_B":
        bk = generate_class_b(_W_ZL, _W_CAL, seed)
    elif arm == "class_A_latin":
        bk = generate_class_a(_W_ZL, _W_CAL, _W_LAT, seed)
    elif arm == "class_A_italian":
        bk = generate_class_a(_W_ZL, _W_CAL, _W_ITA, seed)
    elif arm == "interm_latin":
        bk = generate_intermediate(_W_ZL, _W_CAL, _W_LAT, seed)
    elif arm == "interm_italian":
        bk = generate_intermediate(_W_ZL, _W_CAL, _W_ITA, seed)
    else:
        raise ValueError(arm)

    res = compute_all_metrics(
        bk,
        kappa_m1=KAPPA_M1,
        m2_n_perm=0,
        compute_diagnostics=False,
        include_fros=False,
    )
    return {
        "arm": arm,
        "split_role": split_role,
        "seed": seed,
        "M1_G_lex": float(res["M1"]["G_lex"]),
        "M1_G_lex_B": float(res["M1"]["G_lex_B_strat"]),
        "M1_G_lex_A": float(res["M1"]["G_lex_A_strat"]),
        "M2_R_conj": float(res["M2"]["R_conj"]),
        "M2_R_conj_unadj": float(res["M2"]["global_11_strata"]["R_conj_unadj"]),
        "M2_R_conj_herbal_A": float(res["M2"]["herbal_A"]["R_conj"]),
        "M2_R_conj_quire_M": float(res["M2"]["quire_M"]["R_conj"]),
        "M2_R_conj_quire_T": float(res["M2"]["quire_T"]["R_conj"]),
        "M2_n_rare_2_4": int(res["M2"]["n_rare_lemmas_2_4"]),
        "M3_S_clause": float(res["M3"]["S_clause"]),
        "M3_S_clause_B": float(res["M3"]["S_clause_B"]),
        "M3_S_pi_reset": float(res["M3"]["S_pi_reset"]),
        "M3_S_reset_3bin": float(res["M3"]["S_reset_3bin"]),
    }


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _dist_summary(vals: Sequence[float]) -> Dict[str, float]:
    a = np.array(vals, dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean": round(float(np.mean(a)), 6),
        "sd": round(float(np.std(a, ddof=1)), 6) if len(a) > 1 else 0.0,
        "min": round(float(np.min(a)), 6),
        "p05": round(float(np.percentile(a, 5)), 6),
        "p25": round(float(np.percentile(a, 25)), 6),
        "median": round(float(np.percentile(a, 50)), 6),
        "p75": round(float(np.percentile(a, 75)), 6),
        "p95": round(float(np.percentile(a, 95)), 6),
        "p99": round(float(np.percentile(a, 99)), 6),
        "max": round(float(np.max(a)), 6),
    }


def _calibrate_and_gate_metric(
    key: str,
    rows: List[Dict[str, object]],
) -> Dict[str, object]:
    cal_b = np.array([r[key] for r in rows if r["arm"] == "class_B" and r["split_role"] == "cal"], dtype=np.float64)
    val_b = np.array([r[key] for r in rows if r["arm"] == "class_B" and r["split_role"] == "val"], dtype=np.float64)
    all_b = np.concatenate([cal_b, val_b])

    cal_a_l = np.array([r[key] for r in rows if r["arm"] == "class_A_latin" and r["split_role"] == "cal"], dtype=np.float64)
    cal_a_i = np.array([r[key] for r in rows if r["arm"] == "class_A_italian" and r["split_role"] == "cal"], dtype=np.float64)
    val_a_l = np.array([r[key] for r in rows if r["arm"] == "class_A_latin" and r["split_role"] == "val"], dtype=np.float64)
    val_a_i = np.array([r[key] for r in rows if r["arm"] == "class_A_italian" and r["split_role"] == "val"], dtype=np.float64)

    cal_a = np.concatenate([cal_a_l, cal_a_i])
    val_a = np.concatenate([val_a_l, val_a_i])
    all_a_l = np.concatenate([cal_a_l, val_a_l])
    all_a_i = np.concatenate([cal_a_i, val_a_i])
    all_a = np.concatenate([cal_a, val_a])

    int_l = np.array([r[key] for r in rows if r["arm"] == "interm_latin"], dtype=np.float64)
    int_i = np.array([r[key] for r in rows if r["arm"] == "interm_italian"], dtype=np.float64)
    all_int = np.concatenate([int_l, int_i])

    # Pre-registered deterministic threshold rule fitted ONLY on calibration split (100 B + 100 A)
    max_cal_b = float(np.max(cal_b))
    min_cal_a = float(np.min(cal_a))
    if max_cal_b < min_cal_a:
        tau = 0.5 * (max_cal_b + min_cal_a)
        rule_used = "max_margin_midpoint(max_cal_B, min_cal_A)"
    else:
        # Target <= 4% calibration FPR to leave clean margin for <= 5% OOS FPR
        tau = float(np.percentile(cal_b, 96.0))
        rule_used = "cal_B_p96_fpr_cap"

    def rate_ge(arr: np.ndarray) -> Tuple[int, int, float]:
        hits = int(np.sum(arr >= tau))
        n = int(len(arr))
        return hits, n, round(hits / max(1, n), 4)

    cal_tpr_h, cal_tpr_n, cal_tpr = rate_ge(cal_a)
    cal_fpr_h, cal_fpr_n, cal_fpr = rate_ge(cal_b)

    val_tpr_h, val_tpr_n, val_tpr = rate_ge(val_a)
    val_fpr_h, val_fpr_n, val_fpr = rate_ge(val_b)
    val_tpr_l_h, val_tpr_l_n, val_tpr_l = rate_ge(val_a_l)
    val_tpr_i_h, val_tpr_i_n, val_tpr_i = rate_ge(val_a_i)

    full_tpr_h, full_tpr_n, full_tpr = rate_ge(all_a)
    full_fpr_h, full_fpr_n, full_fpr = rate_ge(all_b)
    full_tpr_l_h, full_tpr_l_n, full_tpr_l = rate_ge(all_a_l)
    full_tpr_i_h, full_tpr_i_n, full_tpr_i = rate_ge(all_a_i)
    int_pos_h, int_pos_n, int_pos = rate_ge(all_int)

    # Also compute exact ROC-AUC on full 200+200 (Mann-Whitney U)
    auc_full = float(np.mean((all_a[:, None] > all_b[None, :]) + 0.5 * (all_a[:, None] == all_b[None, :])))
    auc_lat = float(np.mean((all_a_l[:, None] > all_b[None, :]) + 0.5 * (all_a_l[:, None] == all_b[None, :])))
    auc_ita = float(np.mean((all_a_i[:, None] > all_b[None, :]) + 0.5 * (all_a_i[:, None] == all_b[None, :])))
    auc_int_vs_b = float(np.mean((all_int[:, None] > all_b[None, :]) + 0.5 * (all_int[:, None] == all_b[None, :])))

    gate_oos_pass = (val_tpr >= 0.95) and (val_fpr <= 0.05)
    gate_full_pass = (full_tpr >= 0.95) and (full_fpr <= 0.05)
    gate_both_langs_pass = (full_tpr_l >= 0.95) and (full_tpr_i >= 0.95)
    passed = gate_oos_pass and gate_full_pass

    return {
        "metric_key": key,
        "threshold_tau": round(tau, 6),
        "threshold_rule": rule_used,
        "gate_oos_100x100_pass": gate_oos_pass,
        "gate_full_200x200_pass": gate_full_pass,
        "gate_both_languages_pass": gate_both_langs_pass,
        "status": "CONFIRMATORY_PASS" if passed else "FAILED_GATE_ABSTAIN_EXPLORATORY",
        "rates": {
            "cal_100_class_A": {"hits": cal_tpr_h, "n": cal_tpr_n, "rate": cal_tpr},
            "cal_100_class_B_fp": {"hits": cal_fpr_h, "n": cal_fpr_n, "rate": cal_fpr},
            "val_100_class_A": {"hits": val_tpr_h, "n": val_tpr_n, "rate": val_tpr},
            "val_50_class_A_latin": {"hits": val_tpr_l_h, "n": val_tpr_l_n, "rate": val_tpr_l},
            "val_50_class_A_italian": {"hits": val_tpr_i_h, "n": val_tpr_i_n, "rate": val_tpr_i},
            "val_100_class_B_fp": {"hits": val_fpr_h, "n": val_fpr_n, "rate": val_fpr},
            "full_200_class_A": {"hits": full_tpr_h, "n": full_tpr_n, "rate": full_tpr},
            "full_100_class_A_latin": {"hits": full_tpr_l_h, "n": full_tpr_l_n, "rate": full_tpr_l},
            "full_100_class_A_italian": {"hits": full_tpr_i_h, "n": full_tpr_i_n, "rate": full_tpr_i},
            "full_200_class_B_fp": {"hits": full_fpr_h, "n": full_fpr_n, "rate": full_fpr},
            "full_50_intermediate_pos": {"hits": int_pos_h, "n": int_pos_n, "rate": int_pos},
        },
        "roc_auc": {
            "class_A_vs_B_200x200": round(auc_full, 5),
            "class_A_latin_vs_B": round(auc_lat, 5),
            "class_A_italian_vs_B": round(auc_ita, 5),
            "intermediate_vs_B": round(auc_int_vs_b, 5),
        },
        "distributions": {
            "class_B_200": _dist_summary(all_b),
            "class_A_200": _dist_summary(all_a),
            "class_A_latin_100": _dist_summary(all_a_l),
            "class_A_italian_100": _dist_summary(all_a_i),
            "intermediate_50": _dist_summary(all_int),
            "intermediate_latin_25": _dist_summary(int_l),
            "intermediate_italian_25": _dist_summary(int_i),
        },
    }


def main() -> None:
    t0 = time.time()
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), text=True).strip()
    git_status = subprocess.check_output(["git", "status", "--short"], cwd=str(REPO_ROOT), text=True).strip()
    assert git_status == "", f"Repository not clean: {git_status}"

    tasks: List[Tuple[str, str, int]] = []
    # 200 Class B: 100 cal (10000..10099) + 100 val (10100..10199)
    for i in range(100):
        tasks.append(("class_B", "cal", 10000 + i))
    for i in range(100):
        tasks.append(("class_B", "val", 10100 + i))
    # 200 Class A: 100 Latin (50 cal + 50 val) + 100 Italian (50 cal + 50 val)
    for i in range(50):
        tasks.append(("class_A_latin", "cal", 20000 + i))
    for i in range(50):
        tasks.append(("class_A_latin", "val", 20050 + i))
    for i in range(50):
        tasks.append(("class_A_italian", "cal", 20100 + i))
    for i in range(50):
        tasks.append(("class_A_italian", "val", 20150 + i))
    # 50 Intermediate: 25 Latin + 25 Italian
    for i in range(25):
        tasks.append(("interm_latin", "diag", 30000 + i))
    for i in range(25):
        tasks.append(("interm_italian", "diag", 30025 + i))

    n_workers = min(4, os.cpu_count() or 2)
    print(f"Launching {len(tasks)} deterministic simulations across {n_workers} workers (ZERO Voynich scoring)...")
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker) as ex:
        rows = list(ex.map(_run_one, tasks, chunksize=5))

    elapsed = time.time() - t0
    print(f"Completed {len(rows)} simulations in {elapsed:.2f}s.\n")

    # Calibrate & evaluate abstention gate on primary and diagnostic metrics
    gates = {
        "M1_G_lex": _calibrate_and_gate_metric("M1_G_lex", rows),
        "M1_G_lex_B": _calibrate_and_gate_metric("M1_G_lex_B", rows),
        "M2_R_conj": _calibrate_and_gate_metric("M2_R_conj", rows),
        "M2_R_conj_unadj": _calibrate_and_gate_metric("M2_R_conj_unadj", rows),
        "M3_S_clause": _calibrate_and_gate_metric("M3_S_clause", rows),
        "M3_S_pi_reset": _calibrate_and_gate_metric("M3_S_pi_reset", rows),
        "M3_S_reset_3bin": _calibrate_and_gate_metric("M3_S_reset_3bin", rows),
    }

    # Global gate summary
    m1_pass = gates["M1_G_lex"]["status"] == "CONFIRMATORY_PASS"
    m2_pass = gates["M2_R_conj"]["status"] == "CONFIRMATORY_PASS"
    m3_pass = gates["M3_S_clause"]["status"] == "CONFIRMATORY_PASS"
    all3_pass = m1_pass and m2_pass and m3_pass

    print("=== PHASE B ABSTENTION GATE AUDIT (>=95% Class A TPR, <=5% Class B FPR) ===")
    for name in ["M1_G_lex", "M1_G_lex_B", "M2_R_conj", "M3_S_clause", "M3_S_pi_reset", "M3_S_reset_3bin"]:
        g = gates[name]
        r = g["rates"]
        print(
            f"{name:16s} | tau={g['threshold_tau']:+.6f} | "
            f"OOS A={r['val_100_class_A']['hits']:3d}/100 (L={r['val_50_class_A_latin']['hits']:2d}/50, I={r['val_50_class_A_italian']['hits']:2d}/50) "
            f"B_FP={r['val_100_class_B_fp']['hits']:2d}/100 | "
            f"FULL A={r['full_200_class_A']['hits']:3d}/200 B_FP={r['full_200_class_B_fp']['hits']:2d}/200 "
            f"Int={r['full_50_intermediate_pos']['hits']:2d}/50 | "
            f"AUC={g['roc_auc']['class_A_vs_B_200x200']:.4f} | {g['status']}"
        )

    print(f"\nGlobal 3-of-3 individual gates passed: {all3_pass}")
    print(f"Primary confirmatory sequential-syntax gate (M1 G_lex): {m1_pass}")

    # Write locked protocol BEFORE touching Voynich!
    code_hashes = {
        fname: _sha256(OUT_DIR / fname)
        for fname in ["parser_clean.py", "invariants.py", "generators.py", "metrics.py", "run_phase_b_calibrate_and_gate.py"]
    }

    locked = {
        "locked_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "repo_head": git_head,
        "voynich_scored_yet": False,
        "code_sha256": code_hashes,
        "hyperparameters": {
            "kappa_m1": KAPPA_M1,
            "m3_m0_prior": 20.0,
            "m3_lam_reset": 0.15,
            "m3_topk": 60,
            "bifolio_drift_sigma_class_B": 0.41,
            "class_b_echo_prob": 0.055,
            "seeds": {
                "class_B_cal": "10000..10099",
                "class_B_val": "10100..10199",
                "class_A_latin_cal": "20000..20049",
                "class_A_latin_val": "20050..20099",
                "class_A_italian_cal": "20100..20149",
                "class_A_italian_val": "20150..20199",
                "interm_latin": "30000..30024",
                "interm_italian": "30025..30049",
            },
        },
        "abstention_gate_requirement": {
            "min_class_A_detection": 0.95,
            "max_class_B_false_positive": 0.05,
        },
        "global_gate_summary": {
            "all_3_metrics_individually_passed": all3_pass,
            "M1_G_lex_status": gates["M1_G_lex"]["status"],
            "M2_R_conj_status": gates["M2_R_conj"]["status"],
            "M3_S_clause_status": gates["M3_S_clause"]["status"],
            "confirmatory_metrics": [k for k in ("M1_G_lex", "M2_R_conj", "M3_S_clause") if gates[k]["status"] == "CONFIRMATORY_PASS"],
            "abstained_exploratory_metrics": [k for k in ("M1_G_lex", "M2_R_conj", "M3_S_clause") if gates[k]["status"] != "CONFIRMATORY_PASS"],
        },
        "gates": gates,
        "pre_registered_decision_rules": {
            "inter_transcription_consistency": "Primary confirmatory calls must agree in direction and decision across ZL_full, ZL_aligned, and IT2a-n; divergence triggers ABSTENTION.",
            "CLASS_A": "M1 >= tau_M1 (confirmatory) replicated on ZL_full, ZL_aligned, IT AND concordant positive M2 (p_perm < 0.01 on ZL & IT) + fRos/f85-86 excess; if M2/M3 failed gate, M1 alone can only support sequential lexical coupling (Class A syntax) while M2/M3 remain exploratory.",
            "INTERMEDIATE_CATALOGUE": "M1 < tau_M1 (refutes continuous Class A syntax on ZL & IT) AND M2 R_conj persists significantly (p_perm < 0.01 on both ZL and IT after Lev<=1 + morph_L1 control, plus fRos/f85-86 cross-hand excess). Note: if M2 failed the simulation gate vs Class B, an elevated M2 against permutation null alone must be qualified carefully against the Class B bifolio-drift distribution.",
            "CLASS_B": "M1 < tau_M1 (<= p95 of Class B, replicated on ZL_full, ZL_aligned, IT) AND M2 non-significant (p_perm > 0.05) AND M3 null/within Class B distribution (p > 0.05) on ZL and IT.",
            "ABSTENTION": "Triggered if confirmatory gate fails globally, OR if ZL and IT disagree on confirmatory decision, OR if confirmatory M1 and exploratory M2/M3 point to contradictory / non-separable regimes (e.g., M1 strictly inside Class B/Intermediate band while M2 exceeds permutation null inside or above Class B drift).",
        },
    }

    lock_path = OUT_DIR / "protocol_locked.json"
    lock_path.write_text(json.dumps(locked, indent=2, ensure_ascii=False), encoding="utf-8")

    sim_path = OUT_DIR / "phase_b_simulations.json"
    sim_path.write_text(
        json.dumps(
            {
                "locked_utc": locked["locked_utc"],
                "repo_head": git_head,
                "elapsed_sec": round(elapsed, 2),
                "n_simulations": len(rows),
                "rows": rows,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"\nLocked protocol written to {lock_path}")
    print(f"All 450 simulation rows written to {sim_path}")


if __name__ == "__main__":
    main()
