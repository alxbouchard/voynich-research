#!/usr/bin/env python3
"""Phase A: Build and verify realistic controls (Class B, Class A, Intermediate).

Computes invariants I1, I2, I3, I5, I6, I8 on:
- Voynich ZL_full, ZL_aligned, IT (structural invariants ONLY; ZERO M1/M2/M3!)
- 30 Class B (v8_slots_bifolio) simulations (seeds 10000..10029)
- 30 Class A Latin simulations (seeds 20000..20029)
- 30 Class A Italian simulations (seeds 20100..20129)
- 20 Intermediate (thematic catalogue without syntax) simulations (seeds 30000..30019)

Saves complete summary (mean, std, p05, median, p95) to `phase_a_invariants.json`.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

import generators as G
import invariants as INV
import parser_clean as P

OUT_DIR = Path(__file__).resolve().parent

_G_TEMPLATE = None
_G_CAL = None
_G_LAT = None
_G_ITA = None


def _init_worker(template, cal, lat, ita):
    global _G_TEMPLATE, _G_CAL, _G_LAT, _G_ITA
    _G_TEMPLATE = template
    _G_CAL = cal
    _G_LAT = lat
    _G_ITA = ita


def _eval_one(task: Tuple[str, int]) -> Tuple[str, Dict]:
    arm, seed = task
    if arm == "Class_B":
        bk = G.generate_class_b(_G_TEMPLATE, _G_CAL, seed)
    elif arm == "Class_A_Latin":
        bk = G.generate_class_a(_G_TEMPLATE, _G_CAL, _G_LAT, seed)
    elif arm == "Class_A_Italian":
        bk = G.generate_class_a(_G_TEMPLATE, _G_CAL, _G_ITA, seed)
    elif arm == "Intermediate":
        corp = _G_LAT if (seed % 2 == 0) else _G_ITA
        bk = G.generate_intermediate(_G_TEMPLATE, _G_CAL, corp, seed)
    else:
        raise ValueError(arm)
    return arm, INV.compute_phase_a_invariants(bk, fast_mode=True)


def _flatten_metrics(d: Dict) -> Dict[str, float]:
    return {
        "I1_S0_wb_h2": d["I1"]["S0_B_8500"]["wb_h"]["h2"],
        "I1_S0_wb_h3": d["I1"]["S0_B_8500"]["wb_h"]["h3"],
        "I1_S0_wb_k_star": float(d["I1"]["S0_B_8500"]["wb_k_star"]),
        "I1_S0_wb_delta_2_3": d["I1"]["S0_B_8500"]["wb_delta_2_3"],
        "I1_S0_kn_gain_2_3": d["I1"]["S0_B_8500"]["kn_gain_2_3"],
        "I1_S4_wb_h2": d["I1"]["S4_B_8500"]["wb_h"]["h2"],
        "I1_S4_wb_k_star": float(d["I1"]["S4_B_8500"]["wb_k_star"]),
        "I1_S4_wb_delta_2_3": d["I1"]["S4_B_8500"]["wb_delta_2_3"],
        "I1_S4_kn_gain_2_3": d["I1"]["S4_B_8500"]["kn_gain_2_3"],
        "I2_B_S0_mean": d["I2"]["B_S0_mean"],
        "I2_B_S0_fano": d["I2"]["B_S0_fano"],
        "I2_B_S4_fano": d["I2"]["B_S4_fano"],
        "I2_A_S0_mean": d["I2"]["A_S0_mean"],
        "I2_A_S0_fano": d["I2"]["A_S0_fano"],
        "I2_B_r_within_folio": d["I2"]["B_r_within_folio"],
        "I3_MI_within_line_B": d["I3"]["MI_within_line_B"],
        "I3_MI_across_linebreak_B": d["I3"]["MI_across_linebreak_B"],
        "I3_delta_qo_sandhi_pp": d["I3"]["delta_qo_sandhi_pp"],
        "I3_contrast_I_delta_pp": d["I3"]["contrast_I_delta_pp"],
        "I5_after_draw_dys": d["I5"]["after_draw_dys"],
        "I5_after_draw_qo": d["I5"]["after_draw_qo"],
        "I5_after_draw_kt": d["I5"]["after_draw_kt"],
        "I5_after_draw_pf": d["I5"]["after_draw_pf"],
        "I5_line_init_kt": d["I5"]["line_init_kt"],
        "I5_line_init_pf": d["I5"]["line_init_pf"],
        "I5_before_draw_edy_ratio": d["I5"]["before_draw_edy_ratio"],
        "I5_before_draw_mg": d["I5"]["before_draw_mg"],
        "I5_margin_wrap_mg": d["I5"]["margin_wrap_mg"],
        "I5_margin_wrap_m_over_mn": d["I5"]["margin_wrap_m_over_mn"],
        "I5_margin_wrap_edy_ratio": d["I5"]["margin_wrap_edy_ratio"],
        "I5_margin_wrap_len": d["I5"]["margin_wrap_len"],
        "I5_mid_line_edy_ratio": d["I5"]["mid_line_edy_ratio"],
        "I5_mid_line_mg": d["I5"]["mid_line_mg"],
        "I6_short_para_len": d["I6"]["short_para_len"],
        "I6_mid_line_len": d["I6"]["mid_line_len"],
        "I6_delta_len": d["I6"]["delta_len"],
        "I6_short_para_le2": d["I6"]["short_para_le2"],
        "I6_mid_line_le2": d["I6"]["mid_line_le2"],
        "I6_short_para_qo": d["I6"]["short_para_qo"],
        "I6_mid_line_qo": d["I6"]["mid_line_qo"],
        "I6_short_para_mg": d["I6"]["short_para_mg"],
        "I8_global_delta_tfidf": d["I8"]["global_11_strata"]["delta_tfidf"],
        "I8_global_delta_morph_L1": d["I8"]["global_11_strata"]["delta_morph_L1"],
        "I8_herbal_A_delta_tfidf": d["I8"]["herbal_A"]["delta_tfidf"],
        "I8_quire_M_delta_tfidf": d["I8"]["quire_M"]["delta_tfidf"],
        "I8_quire_T_delta_tfidf": d["I8"]["quire_T"]["delta_tfidf"],
    }


def _aggregate(records: List[Dict]) -> Dict[str, Dict[str, float]]:
    flats = [_flatten_metrics(r) for r in records]
    keys = list(flats[0].keys())
    out = {}
    for k in keys:
        arr = np.array([f[k] for f in flats], dtype=np.float64)
        out[k] = {
            "mean": round(float(np.mean(arr)), 4),
            "std": round(float(np.std(arr)), 4),
            "p05": round(float(np.percentile(arr, 5)), 4),
            "median": round(float(np.median(arr)), 4),
            "p95": round(float(np.percentile(arr, 95)), 4),
        }
    return out


def main() -> None:
    t0 = time.time()
    views = P.load_voynich_views(strict_dot=False)
    zl = views["ZL_full"]
    cal = G.fit_calibration_from_voynich(zl)
    lat = G.load_latin_corpus()
    ita = G.load_italian_corpus()

    # Compute structural invariants I1-I8 on Voynich views (NO M1/M2/M3!)
    voynich_invs = {
        vname: _flatten_metrics(INV.compute_phase_a_invariants(bk, fast_mode=True))
        for vname, bk in views.items()
    }

    tasks = (
        [("Class_B", 10000 + i) for i in range(30)]
        + [("Class_A_Latin", 20000 + i) for i in range(30)]
        + [("Class_A_Italian", 20100 + i) for i in range(30)]
        + [("Intermediate", 30000 + i) for i in range(20)]
    )

    by_arm: Dict[str, List[Dict]] = {
        "Class_B": [],
        "Class_A_Latin": [],
        "Class_A_Italian": [],
        "Intermediate": [],
    }
    with mp.Pool(processes=4, initializer=_init_worker, initargs=(zl, cal, lat, ita)) as pool:
        for arm, inv in pool.imap_unordered(_eval_one, tasks, chunksize=2):
            by_arm[arm].append(inv)

    summary_arms = {arm: _aggregate(recs) for arm, recs in by_arm.items()}
    # Also combined Class_A (30 Latin + 30 Italian)
    summary_arms["Class_A_combined"] = _aggregate(
        by_arm["Class_A_Latin"] + by_arm["Class_A_Italian"]
    )

    output = {
        "phase": "Phase_A_control_invariant_verification",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(time.time() - t0, 2),
        "calibration_params": {
            "bifolio_drift_sigma": cal.bifolio_drift_sigma,
            "class_b_echo_prob": cal.class_b_echo_prob,
            "p_sandhi_qo_after_y": cal.p_sandhi_qo_after_y,
            "p_sandhi_strip_qo_after_rlns": cal.p_sandhi_strip_qo_after_rlns,
            "p_sandhi_contrast_i_after_n": cal.p_sandhi_contrast_i_after_n,
            "p_sandhi_contrast_i_after_l": cal.p_sandhi_contrast_i_after_l,
            "p_after_draw_dys": cal.p_after_draw_dys,
            "p_before_draw_elide_e": cal.p_before_draw_elide_e,
            "p_margin_elide_e": cal.p_margin_elide_e,
            "p_margin_mg": cal.p_margin_mg,
            "p_short_para_mg": cal.p_short_para_mg,
        },
        "n_verified_per_arm": {k: len(v) for k, v in by_arm.items()},
        "voynich_structural_invariants": voynich_invs,
        "controls_invariants": summary_arms,
    }

    out_path = OUT_DIR / "phase_a_invariants.json"
    out_path.write_text(json.dumps(output, indent=2, sort_keys=True), encoding="utf-8")

    # Print concise comparison table
    keys_show = [
        "I1_S0_wb_h2", "I1_S0_wb_delta_2_3", "I1_S0_kn_gain_2_3", "I1_S4_wb_delta_2_3",
        "I2_B_S0_mean", "I2_B_S0_fano", "I2_B_S4_fano", "I2_B_r_within_folio",
        "I3_MI_within_line_B", "I3_MI_across_linebreak_B", "I3_delta_qo_sandhi_pp", "I3_contrast_I_delta_pp",
        "I5_after_draw_dys", "I5_after_draw_kt", "I5_after_draw_pf", "I5_after_draw_qo",
        "I5_before_draw_edy_ratio", "I5_margin_wrap_mg", "I5_margin_wrap_edy_ratio", "I5_mid_line_edy_ratio",
        "I6_delta_len", "I6_short_para_le2", "I6_mid_line_le2", "I6_short_para_qo", "I6_short_para_mg",
        "I8_global_delta_tfidf", "I8_global_delta_morph_L1",
        "I8_herbal_A_delta_tfidf", "I8_quire_M_delta_tfidf", "I8_quire_T_delta_tfidf",
    ]
    print(f"{'Invariant':26s} | {'ZL_full':>8s} | {'IT':>8s} | {'Class_B':>8s} | {'ClassA_L':>8s} | {'ClassA_I':>8s} | {'Interm':>8s}")
    print("-" * 92)
    for k in keys_show:
        print(
            f"{k:26s} | {voynich_invs['ZL_full'][k]:8.4f} | {voynich_invs['IT'][k]:8.4f} "
            f"| {summary_arms['Class_B'][k]['mean']:8.4f} "
            f"| {summary_arms['Class_A_Latin'][k]['mean']:8.4f} "
            f"| {summary_arms['Class_A_Italian'][k]['mean']:8.4f} "
            f"| {summary_arms['Intermediate'][k]['mean']:8.4f}"
        )
    print(f"\nSaved {out_path} in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
