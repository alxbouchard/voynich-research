#!/usr/bin/env python3
import time
import numpy as np
from loader import load_views, measure_comma_rates, ZL_PATH
import generator_v9 as V9
from calibrate_v9 import compute_calibration_metrics

t0 = time.time()
views = load_views(strict_dot=False)
zl = views["ZL_full"]
zl_commas = measure_comma_rates(ZL_PATH)
comma_rates = {k: v["rate"] for k, v in zl_commas["by_len_cat"].items()}

# Fine-tune (g1, g2) onto MI1=0.2486, MI2=0.4197 and (w12, tau, p_hap) onto H2=1.756, k*=2/2, kn<=0.015, top50=0.376
configs = [
    # (w_12, tau_slot, gamma_1, gamma_2, sigma_bf, comma_scale, p_hap)
    (0.35, 1.06, 1.03, 0.72, 0.33, 0.91, 0.06),
    (0.30, 1.07, 1.03, 0.72, 0.33, 0.91, 0.08),
    (0.25, 1.08, 1.03, 0.72, 0.33, 0.91, 0.08),
    (0.30, 1.08, 1.00, 0.75, 0.33, 0.91, 0.09),
    (0.20, 1.09, 1.00, 0.75, 0.33, 0.91, 0.10),
]
print("Target ZL: H2=1.7564 (k*=2/2, kn=+0.0096/-0.0091) | MI1=0.2486 MI2=0.4197 | top50=0.3758 types=4762 | I8_tf=0.0490 mL1=0.0159 | comma=0.0815")
for cfg in configs:
    w12, tau, g1, g2, sig, cs, ph = cfg
    c = V9.fit_v9_calibration(zl, comma_rates, w_12=w12, tau_slot=tau, gamma_1=g1, gamma_2=g2, sigma_bf=sig, comma_scale=cs, p_hapax_recomb=ph)
    ms = []
    for s in range(3):
        bf, _, cstats = V9.generate_v9(zl, c, 9200 + s)
        ms.append(compute_calibration_metrics(bf, cstats))
    avg = {k: round(float(np.mean([m[k] for m in ms])), 4) for k in ms[0]}
    print(
        f"w12={w12:.2f} tau={tau:.2f} g1={g1:.2f} g2={g2:.2f} ph={ph:.2f} | "
        f"H2={avg['H2_S0']:.4f} (k*={avg['S0_k_star']:.1f}/{avg['S4_k_star']:.1f}, kn={avg['S0_kn_gain_2_3']:+.4f}/{avg['S4_kn_gain_2_3']:+.4f}) | "
        f"MI1={avg['MI_1char_B']:.4f} MI2={avg['MI_2char_B_mm']:.4f} | "
        f"top50={avg['B_top50']:.4f} types={avg['B_types']:.0f} | "
        f"I8_tf={avg['I8_delta_tfidf']:.4f} mL1={avg['I8_delta_morph_L1']:.4f} | "
        f"comma={avg['comma_rate']:.4f}"
    )
print(f"Done in {time.time() - t0:.1f}s")
