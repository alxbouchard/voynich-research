#!/usr/bin/env python3
"""Phase 1: Blind calibration of Class B generator v9 on the 5 calibration targets
(H2 + I1, MI_1char, MI_2char, top50, comma rate) and I8 guardrails.

NEVER computes M1, ALL3_bnd2, ALL3_bnd3, or Herbal A residual.
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter
from pathlib import Path
from typing import Dict, List

import numpy as np

from loader import P, INV, G, load_views, measure_comma_rates, ZL_PATH
import generator_v9 as V9


def compute_calibration_metrics(book: P.Book, comma_stats: Dict = None) -> Dict[str, float]:
    wb = [w for l in book.prose_loci(lang="B") for w in l.clean_words()]
    wa = [w for l in book.prose_loci(lang="A") for w in l.clean_words()]
    cb = Counter(wb)
    ca = Counter(wa)

    # I1: S0 and S4 on first 8500 Currier B prose words (exact match to invariants.py)
    sub_b = wb[:8500] if len(wb) >= 8500 else wb
    s0 = INV._eval_markov_entropies(sub_b, mode="S0", max_order=4)
    s4 = INV._eval_markov_entropies(sub_b, mode="S4", max_order=4)

    # MI_1char and MI_2char (Miller-Madow, exact match to audit_integrity.py)
    pairs_b = [p for l in book.prose_loci(lang="B") for p in l.contiguous_pairs()]
    mi1 = float(INV._mi_boundary(pairs_b))
    n = len(pairs_b)
    c_xy = Counter((a[-2:], b[:2]) for a, b in pairs_b)
    c_x = Counter(a[-2:] for a, _ in pairs_b)
    c_y = Counter(b[:2] for _, b in pairs_b)
    mi2_raw = sum((cnt / n) * math.log2((cnt / n) / ((c_x[x] / n) * (c_y[y] / n))) for (x, y), cnt in c_xy.items())
    corr2 = max(0, len(c_xy) - len(c_x) - len(c_y) + 1) / (2.0 * n * math.log(2.0))
    mi2_mm = float(mi2_raw - corr2)

    # I8 bifolio locality
    i8 = INV.compute_i8_bifolio_locality(book)["global_11_strata"]

    # Word length stats (I2)
    lens_b = np.array([len(w) for w in wb], dtype=np.float64)

    out = {
        "H2_S0": float(s0["wb_h"]["h2"]),
        "S0_k_star": float(s0["wb_k_star"]),
        "S0_kn_gain_2_3": float(s0["kn_gain_2_3"]),
        "S4_k_star": float(s4["wb_k_star"]),
        "S4_kn_gain_2_3": float(s4["kn_gain_2_3"]),
        "MI_1char_B": round(mi1, 4),
        "MI_2char_B_mm": round(mi2_mm, 4),
        "B_top50": round(sum(v for _, v in cb.most_common(50)) / max(1, len(wb)), 4),
        "B_top10": round(sum(v for _, v in cb.most_common(10)) / max(1, len(wb)), 4),
        "A_top50": round(sum(v for _, v in ca.most_common(50)) / max(1, len(wa)), 4),
        "B_types": float(len(cb)),
        "A_types": float(len(ca)),
        "B_len_mean": round(float(np.mean(lens_b)), 3),
        "B_len_fano": round(float(np.var(lens_b) / max(1e-9, np.mean(lens_b))), 4),
        "I8_delta_tfidf": float(i8["delta_tfidf"]),
        "I8_delta_morph_L1": float(i8["delta_morph_L1"]),
    }
    if comma_stats is not None:
        out["comma_rate"] = float(comma_stats["comma_rate"])
        out["comma_short_left"] = float(comma_stats["by_len_cat"]["short_left"])
        out["comma_both_long"] = float(comma_stats["by_len_cat"]["both_long"])
    return out


def main():
    t0 = time.time()
    views = load_views(strict_dot=False)
    zl = views["ZL_full"]
    it = views["IT"]
    zl_commas = measure_comma_rates(ZL_PATH)
    comma_rates = {k: v["rate"] for k, v in zl_commas["by_len_cat"].items()}

    print("=== Voynich Targets ===")
    m_zl = compute_calibration_metrics(zl)
    m_zl["comma_rate"] = zl_commas["comma_rate"]
    m_it = compute_calibration_metrics(it)
    print("ZL_full:", json.dumps(m_zl))
    print("IT:     ", json.dumps(m_it))

    # v8 baseline (3 seeds)
    v8_cal = G.fit_calibration_from_voynich(zl)
    v8_ms = [compute_calibration_metrics(G.generate_class_b(zl, v8_cal, 8000 + i)) for i in range(3)]
    v8_mean = {k: round(float(np.mean([m[k] for m in v8_ms])), 4) for k in v8_ms[0]}
    print("v8_mean:", json.dumps(v8_mean))

    # Sweep v9 hyperparameters (2 seeds per config for fast screening)
    configs = [
        # (w_12, tau_slot, gamma_sandhi, sigma_bf)
        (0.75, 1.00, 1.00, 0.24),
        (0.85, 1.00, 1.00, 0.24),
        (0.85, 1.00, 1.20, 0.24),
        (0.85, 1.00, 1.35, 0.24),
        (0.85, 1.03, 1.20, 0.22),
        (0.90, 1.00, 1.20, 0.22),
        (0.90, 1.02, 1.15, 0.20),
    ]
    print("\n=== v9 Calibration Sweep (2 seeds each, ZL template) ===")
    for w12, tau, gam, sig in configs:
        c = V9.fit_v9_calibration(zl, comma_rates, w_12=w12, tau_slot=tau, gamma_sandhi=gam, sigma_bf=sig)
        ms = []
        for s in range(2):
            bf, _, cs = V9.generate_v9(zl, c, 9000 + s)
            ms.append(compute_calibration_metrics(bf, cs))
        avg = {k: round(float(np.mean([m[k] for m in ms])), 4) for k in ms[0]}
        print(
            f"w12={w12:.2f} tau={tau:.2f} gam={gam:.2f} sig={sig:.2f} | "
            f"H2={avg['H2_S0']:.4f} (k*={avg['S0_k_star']:.0f}/{avg['S4_k_star']:.0f}, kn={avg['S0_kn_gain_2_3']:+.4f}/{avg['S4_kn_gain_2_3']:+.4f}) | "
            f"MI1={avg['MI_1char_B']:.4f} MI2={avg['MI_2char_B_mm']:.4f} | "
            f"top50={avg['B_top50']:.4f} types={avg['B_types']:.0f} | "
            f"I8_tf={avg['I8_delta_tfidf']:.4f} mL1={avg['I8_delta_morph_L1']:.4f} | "
            f"comma={avg['comma_rate']:.4f}"
        )
    print(f"Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
