#!/usr/bin/env python3
"""Phase 1: Final v9 calibration verification (N=20 seeds on ZL and IT, N=10 on v8)
and cryptographic locking of protocol_v9_locked.json BEFORE scoring Herbal A residual.
"""
from __future__ import annotations

import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import numpy as np

from loader import load_views, measure_comma_rates, ZL_PATH, P, G
import generator_v9 as V9
from calibrate_v9 import compute_calibration_metrics

OUT_DIR = Path("/workspace/voynich-v9")

V9_PARAMS = {
    "w_12": 0.35,
    "tau_slot": 1.05,
    "gamma_1": 1.07,
    "gamma_2": 0.78,
    "sigma_bf": 0.33,
    "comma_scale_zl": 0.91,
    "comma_scale_it": 0.0,
    "p_hapax_recomb": 0.02,
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


# Worker globals for multiprocessing
_G_TEMPLATE = None
_G_CAL = None
_G_MODE = None


def _init_worker(view_name: str, mode: str, comma_rates: Dict[str, float]):
    global _G_TEMPLATE, _G_CAL, _G_MODE
    views = load_views(strict_dot=False)
    _G_TEMPLATE = views[view_name]
    _G_MODE = mode
    if mode == "v8":
        _G_CAL = G.fit_calibration_from_voynich(_G_TEMPLATE)
    else:
        cs = V9_PARAMS["comma_scale_zl"] if view_name == "ZL_full" else V9_PARAMS["comma_scale_it"]
        _G_CAL = V9.fit_v9_calibration(
            _G_TEMPLATE,
            comma_rates,
            w_12=V9_PARAMS["w_12"],
            tau_slot=V9_PARAMS["tau_slot"],
            gamma_1=V9_PARAMS["gamma_1"],
            gamma_2=V9_PARAMS["gamma_2"],
            sigma_bf=V9_PARAMS["sigma_bf"],
            comma_scale=cs,
            p_hapax_recomb=V9_PARAMS["p_hapax_recomb"],
        )


def _run_one_cal(seed: int) -> Dict[str, float]:
    if _G_MODE == "v8":
        bk = G.generate_class_b(_G_TEMPLATE, _G_CAL, seed)
        return compute_calibration_metrics(bk)
    bf, _, cstats = V9.generate_v9(_G_TEMPLATE, _G_CAL, seed)
    return compute_calibration_metrics(bf, cstats if V9_PARAMS["comma_scale_zl"] > 0 else None)


def summarize(rows: List[Dict[str, float]]) -> Dict[str, Dict[str, float]]:
    out = {}
    for k in rows[0]:
        arr = np.array([r[k] for r in rows], dtype=np.float64)
        out[k] = {
            "mean": round(float(np.mean(arr)), 4),
            "sd": round(float(np.std(arr)), 4),
            "min": round(float(np.min(arr)), 4),
            "max": round(float(np.max(arr)), 4),
        }
    return out


def main():
    t0 = time.time()
    views = load_views(strict_dot=False)
    zl = views["ZL_full"]
    it = views["IT"]
    zl_commas = measure_comma_rates(ZL_PATH)
    comma_rates = {k: v["rate"] for k, v in zl_commas["by_len_cat"].items()}

    m_zl = compute_calibration_metrics(zl)
    m_zl["comma_rate"] = zl_commas["comma_rate"]
    m_zl["comma_short_left"] = zl_commas["by_len_cat"]["short_left"]["rate"]
    m_zl["comma_both_long"] = zl_commas["by_len_cat"]["both_long"]["rate"]

    m_it = compute_calibration_metrics(it)

    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=("ZL_full", "v8", comma_rates)) as ex:
        v8_zl_rows = list(ex.map(_run_one_cal, [80000 + i for i in range(10)]))
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=("ZL_full", "v9", comma_rates)) as ex:
        v9_zl_rows = list(ex.map(_run_one_cal, [90000 + i for i in range(20)]))
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=("IT", "v9", comma_rates)) as ex:
        v9_it_rows = list(ex.map(_run_one_cal, [91000 + i for i in range(20)]))

    s_v8_zl = summarize(v8_zl_rows)
    s_v9_zl = summarize(v9_zl_rows)
    s_v9_it = summarize(v9_it_rows)

    # Check pre-registered calibration targets on ZL and IT
    def check_targets(s_v9, target, is_zl: bool) -> Dict[str, object]:
        checks = {
            "T1_H2_S0": {
                "v9": s_v9["H2_S0"]["mean"], "target": target["H2_S0"],
                "diff": round(s_v9["H2_S0"]["mean"] - target["H2_S0"], 4),
                "tol": 0.06,
                "pass": abs(s_v9["H2_S0"]["mean"] - target["H2_S0"]) <= 0.06,
            },
            "T2_MI_1char_B": {
                "v9": s_v9["MI_1char_B"]["mean"], "target": target["MI_1char_B"],
                "diff": round(s_v9["MI_1char_B"]["mean"] - target["MI_1char_B"], 4),
                "tol": 0.025,
                "pass": abs(s_v9["MI_1char_B"]["mean"] - target["MI_1char_B"]) <= 0.025,
            },
            "T3_MI_2char_B_mm": {
                "v9": s_v9["MI_2char_B_mm"]["mean"], "target": target["MI_2char_B_mm"],
                "diff": round(s_v9["MI_2char_B_mm"]["mean"] - target["MI_2char_B_mm"], 4),
                "tol": 0.042,
                "pass": abs(s_v9["MI_2char_B_mm"]["mean"] - target["MI_2char_B_mm"]) <= 0.042,
            },
            "T4_B_top50": {
                "v9": s_v9["B_top50"]["mean"], "target": target["B_top50"],
                "diff": round(s_v9["B_top50"]["mean"] - target["B_top50"], 4),
                "tol": 0.030,
                "pass": abs(s_v9["B_top50"]["mean"] - target["B_top50"]) <= 0.030,
            },
            "Guardrail_I8_tfidf": {
                "v9": s_v9["I8_delta_tfidf"]["mean"], "target": target["I8_delta_tfidf"],
                "diff": round(s_v9["I8_delta_tfidf"]["mean"] - target["I8_delta_tfidf"], 4),
                "tol": 0.015,
                "pass": abs(s_v9["I8_delta_tfidf"]["mean"] - target["I8_delta_tfidf"]) <= 0.015,
            },
            "Guardrail_I8_morph_L1": {
                "v9": s_v9["I8_delta_morph_L1"]["mean"], "target": target["I8_delta_morph_L1"],
                "diff": round(s_v9["I8_delta_morph_L1"]["mean"] - target["I8_delta_morph_L1"], 4),
                "tol": 0.008,
                "pass": abs(s_v9["I8_delta_morph_L1"]["mean"] - target["I8_delta_morph_L1"]) <= 0.008,
            },
        }
        if is_zl:
            ratio = s_v9["comma_short_left"]["mean"] / max(1e-6, s_v9["comma_both_long"]["mean"])
            checks["T5_comma_rate"] = {
                "v9": s_v9["comma_rate"]["mean"], "target": target["comma_rate"],
                "diff": round(s_v9["comma_rate"]["mean"] - target["comma_rate"], 4),
                "tol": 0.0165,
                "short_over_long_ratio": round(ratio, 2),
                "pass": abs(s_v9["comma_rate"]["mean"] - target["comma_rate"]) <= 0.0165 and ratio >= 3.0,
            }
        return checks

    cal_checks_zl = check_targets(s_v9_zl, m_zl, is_zl=True)
    cal_checks_it = check_targets(s_v9_it, m_it, is_zl=False)

    protocol = {
        "locked_utc": datetime.now(timezone.utc).isoformat(),
        "herbal_a_residual_scored_yet": False,
        "code_sha256": {
            "loader.py": sha256_file(OUT_DIR / "loader.py"),
            "generator_v9.py": sha256_file(OUT_DIR / "generator_v9.py"),
        },
        "v9_params": V9_PARAMS,
        "voynich_targets": {"ZL_full": m_zl, "IT": m_it},
        "v8_baseline_ZL_N10": s_v8_zl,
        "v9_calibration_ZL_N20": s_v9_zl,
        "v9_calibration_IT_N20": s_v9_it,
        "calibration_checks": {
            "ZL_full": cal_checks_zl,
            "IT": cal_checks_it,
            "ZL_all_pass": all(v["pass"] for v in cal_checks_zl.values()),
            "IT_all_pass": all(v["pass"] for v in cal_checks_it.values()),
        },
        "residual_test_preregistration": {
            "primary_metric": "ALL3_bnd3_excess_intra_pos_A_1_H",
            "secondary_metrics": [
                "ALL3_bnd2_excess_intra_pos_A_1_H",
                "ALL3_bnd3_excess_intra_pos_global",
                "ALL3_bnd2_excess_intra_pos_global",
            ],
            "views": ["ZL_strict_dot", "ZL_full", "IT"],
            "n_v9_sims_per_view": 40,
            "n_perm_per_sim": 40,
            "n_perm_voynich": 100,
            "seed_base_zl": 95000,
            "seed_base_it": 96000,
            "decision_rule": {
                "ABSORBED": "E_voy(A_1_H) <= q95(E_v9(A_1_H)) (i.e. p_v9 > 0.05) on BOTH ZL_strict_dot and IT under ALL3_bnd3",
                "NOT_ABSORBED": "E_voy(A_1_H) > q95(E_v9(A_1_H)) (p_v9 <= 0.05) AND E_voy - mean(E_v9) >= 0.0020 bit/pair on BOTH ZL_strict_dot and IT under ALL3_bnd3",
                "INCONCLUSIVE": "Any other outcome (disagreement between ZL_strict_dot and IT, gap < 0.0020 bit/pair, or calibration gate failure)",
            },
        },
        "elapsed_sec": round(time.time() - t0, 2),
    }

    out_path = OUT_DIR / "protocol_v9_locked.json"
    out_path.write_text(json.dumps(protocol, indent=2), encoding="utf-8")
    print(f"Locked protocol saved to {out_path} in {protocol['elapsed_sec']}s")
    print("ZL calibration checks:")
    for k, v in cal_checks_zl.items():
        print(f"  {k}: v9={v['v9']} vs target={v['target']} (diff={v['diff']:+.4f}, pass={v['pass']})")
    print("IT calibration checks:")
    for k, v in cal_checks_it.items():
        print(f"  {k}: v9={v['v9']} vs target={v['target']} (diff={v['diff']:+.4f}, pass={v['pass']})")
    print(f"I1 Markov wall (ZL): S0 k*={s_v9_zl['S0_k_star']['mean']} (kn={s_v9_zl['S0_kn_gain_2_3']['mean']:+.4f}), S4 k*={s_v9_zl['S4_k_star']['mean']} (kn={s_v9_zl['S4_kn_gain_2_3']['mean']:+.4f})")
    print(f"I1 Markov wall (IT): S0 k*={s_v9_it['S0_k_star']['mean']} (kn={s_v9_it['S0_kn_gain_2_3']['mean']:+.4f}), S4 k*={s_v9_it['S4_k_star']['mean']} (kn={s_v9_it['S4_kn_gain_2_3']['mean']:+.4f})")


if __name__ == "__main__":
    main()
