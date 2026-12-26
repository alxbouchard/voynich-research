#!/usr/bin/env python3
import time
import numpy as np
from loader import load_views, measure_comma_rates, ZL_PATH
import generator_v9 as V9
from calibrate_v9 import compute_calibration_metrics

t0 = time.time()
views = load_views(strict_dot=False)
zl = views["ZL_full"]
it = views["IT"]
zl_commas = measure_comma_rates(ZL_PATH)
comma_rates = {k: v["rate"] for k, v in zl_commas["by_len_cat"].items()}

configs = [
    # (w_12, tau_slot, gamma_1, gamma_2, sigma_bf, comma_scale, p_hap)
    (0.40, 1.04, 1.08, 0.80, 0.33, 0.91, 0.02),
    (0.35, 1.05, 1.08, 0.80, 0.33, 0.91, 0.02),
    (0.25, 1.06, 1.08, 0.80, 0.33, 0.91, 0.02),
]
print("Target ZL: H2=1.7564 (k*=2/2, kn=+0.0096/-0.0091) | MI1=0.2486 MI2=0.4197 | top50=0.3758 types=4762 | I8_tf=0.0490 mL1=0.0159 | comma=0.0815")
for cfg in configs:
    w12, tau, g1, g2, sig, cs, ph = cfg
    c = V9.fit_v9_calibration(zl, comma_rates, w_12=w12, tau_slot=tau, gamma_1=g1, gamma_2=g2, sigma_bf=sig, comma_scale=cs, p_hapax_recomb=ph)
    ms = []
    for s in range(5):
        bf, _, cstats = V9.generate_v9(zl, c, 9300 + s)
        ms.append(compute_calibration_metrics(bf, cstats))
    avg = {k: round(float(np.mean([m[k] for m in ms])), 4) for k in ms[0]}
    print(
        f"ZL w12={w12:.2f} tau={tau:.2f} g1={g1:.2f} g2={g2:.2f} ph={ph:.2f} | "
        f"H2={avg['H2_S0']:.4f} (k*={avg['S0_k_star']:.1f}/{avg['S4_k_star']:.1f}, kn={avg['S0_kn_gain_2_3']:+.4f}/{avg['S4_kn_gain_2_3']:+.4f}) | "
        f"MI1={avg['MI_1char_B']:.4f} MI2={avg['MI_2char_B_mm']:.4f} | "
        f"top50={avg['B_top50']:.4f} types={avg['B_types']:.0f} | "
        f"I8_tf={avg['I8_delta_tfidf']:.4f} mL1={avg['I8_delta_morph_L1']:.4f} | "
        f"comma={avg['comma_rate']:.4f}"
    )

# Also check best config on IT template (zero commas in IT)
w12, tau, g1, g2, sig, cs, ph = (0.35, 1.05, 1.08, 0.80, 0.33, 0.0, 0.02)
c_it = V9.fit_v9_calibration(it, comma_rates, w_12=w12, tau_slot=tau, gamma_1=g1, gamma_2=g2, sigma_bf=sig, comma_scale=cs, p_hapax_recomb=ph)
ms_it = [compute_calibration_metrics(V9.generate_v9(it, c_it, 9400 + s)[0]) for s in range(5)]
avg_it = {k: round(float(np.mean([m[k] for m in ms_it])), 4) for k in ms_it[0]}
print("Target IT: H2=1.7380 (k*=2/2, kn=+0.0082/-0.0103) | MI1=0.2325 MI2=0.3814 | top50=0.3691 types=4813 | I8_tf=0.0485 mL1=0.0146")
print(
    f"IT w12={w12:.2f} tau={tau:.2f} g1={g1:.2f} g2={g2:.2f} ph={ph:.2f} | "
    f"H2={avg_it['H2_S0']:.4f} (k*={avg_it['S0_k_star']:.1f}/{avg_it['S4_k_star']:.1f}, kn={avg_it['S0_kn_gain_2_3']:+.4f}/{avg_it['S4_kn_gain_2_3']:+.4f}) | "
    f"MI1={avg_it['MI_1char_B']:.4f} MI2={avg_it['MI_2char_B_mm']:.4f} | "
    f"top50={avg_it['B_top50']:.4f} types={avg_it['B_types']:.0f} | "
    f"I8_tf={avg_it['I8_delta_tfidf']:.4f} mL1={avg_it['I8_delta_morph_L1']:.4f}"
)
print(f"Done in {time.time() - t0:.1f}s")
