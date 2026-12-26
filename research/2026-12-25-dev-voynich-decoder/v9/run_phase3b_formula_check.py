#!/usr/bin/env python3
"""Phase 3b (Unbiased hub-defined ablation + exploratory v9_formula check):
1. Unbiased ablation: mask ONLY pairs involving unigram-defined Currier A hub words
   ('daiin', and {'chol','chor','shol','shor'}) — zero post-hoc pair selection.
2. Exploratory v9_formula: test whether adding a minimal folio-blind procedural
   Currier A formula bank (10 fixed 2-word frames triggered at ~1.5% of A_1_H pairs)
   reproduces the +0.0048 bit/pair A_1_H residual without disturbing any calibration target.
"""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

import numpy as np

from loader import P, M, load_views, measure_comma_rates, ZL_PATH
import generator_v9 as V9
from run_phase2_residual_test import eval_dirichlet_kchar, pos_bin, compute_all3_pos_excess

OUT_DIR = Path("/workspace/voynich-v9")


def hub_ablation(book: P.Book, exclude_words: Set[str], k_char: int = 3, n_perm: int = 80, seed: int = 202677) -> Dict[str, float]:
    pairs_by_sp = {0: [], 1: []}
    page_runs = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang != "A" or loc.hand != "1" or loc.illus != "H":
            continue
        pk = (loc.bifolio_split, loc.page)
        ws_all = loc.clean_words()
        n_loc = len(ws_all)
        cur_idx = 0
        for seg in loc.segments:
            run = []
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
                if a not in exclude_words and b not in exclude_words:
                    pairs_by_sp[loc.bifolio_split].append((a, b))

    g01, n01 = eval_dirichlet_kchar(pairs_by_sp[0], pairs_by_sp[1], k_char=k_char)
    g10, n10 = eval_dirichlet_kchar(pairs_by_sp[1], pairs_by_sp[0], k_char=k_char)
    obs = (g01 + g10) / max(1, n01 + n10)

    rng = np.random.default_rng(seed)
    nulls = []
    for _ in range(n_perm):
        sp_p = {0: [], 1: []}
        for (sp, pg), runs in sorted(page_runs.items()):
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
                        if a not in exclude_words and b not in exclude_words:
                            sp_p[sp].append((a, b))
        a1, b1 = eval_dirichlet_kchar(sp_p[0], sp_p[1], k_char=k_char)
        a2, b2 = eval_dirichlet_kchar(sp_p[1], sp_p[0], k_char=k_char)
        nulls.append((a1 + a2) / max(1, b1 + b2))

    arr = np.array(nulls, dtype=np.float64)
    mu, sd = float(np.mean(arr)), float(np.std(arr))
    ex = obs - mu
    pval = float((1 + np.sum(arr >= obs)) / (len(arr) + 1))
    return {
        "n_pairs": n01 + n10,
        "obs": round(obs, 6),
        "null_mean": round(mu, 6),
        "excess": round(ex, 6),
        "z": round(ex / max(sd, 1e-9), 2),
        "p": round(pval, 4),
    }


def inject_procedural_formula_bank(book: P.Book, seed: int, p_trigger: float = 0.015) -> P.Book:
    """Inject a folio-blind, message-free procedural 10-frame Currier A formula bank
    uniformly across A_1_H interior slots (zero folio-specific semantics)."""
    frames = [
        ("chol", "daiin"),
        ("daiin", "cthor"),
        ("daiin", "chckhy"),
        ("daiin", "chcthy"),
        ("daiin", "qokor"),
        ("daiin", "dam"),
        ("daiin", "dal"),
        ("chor", "sheey"),
        ("chor", "cheky"),
        ("shol", "qokol"),
    ]
    # Weights roughly reflecting 1 dominant + 9 minor scribal frames
    w = np.array([0.32, 0.14, 0.09, 0.09, 0.07, 0.07, 0.07, 0.05, 0.05, 0.05], dtype=np.float64)
    w /= w.sum()
    cdf = np.cumsum(w)
    rng = np.random.default_rng(seed + 777000)

    for loc in book.loci:
        if not loc.is_prose or loc.lang != "A" or loc.hand != "1" or loc.illus != "H":
            continue
        for seg in loc.segments:
            j = 0
            while j < len(seg) - 1:
                if seg[j] is not None and seg[j + 1] is not None and rng.random() < p_trigger:
                    idx = int(np.searchsorted(cdf, rng.random(), side="right"))
                    idx = min(idx, len(frames) - 1)
                    seg[j], seg[j + 1] = frames[idx]
                    j += 2
                else:
                    j += 1
    return book


def main():
    t0 = time.time()
    v_strict = load_views(strict_dot=True)
    v_full = load_views(strict_dot=False)
    zl_s = v_strict["ZL_full"]
    it_b = v_full["IT"]

    hub_res = {}
    for label, excl in [
        ("none_baseline", set()),
        ("exclude_daiin", {"daiin"}),
        ("exclude_chol_family", {"chol", "chor", "shol", "shor"}),
        ("exclude_daiin_and_chol_family", {"daiin", "chol", "chor", "shol", "shor"}),
    ]:
        hub_res[label] = {
            "ZL_strict_dot": hub_ablation(zl_s, excl, k_char=3, n_perm=80),
            "IT": hub_ablation(it_b, excl, k_char=3, n_perm=80),
        }
        print(
            f"{label:30s} | ZL: n={hub_res[label]['ZL_strict_dot']['n_pairs']:4d} ex={hub_res[label]['ZL_strict_dot']['excess']:+.6f} (z={hub_res[label]['ZL_strict_dot']['z']:+.2f}, p={hub_res[label]['ZL_strict_dot']['p']:.4f})"
            f" | IT: n={hub_res[label]['IT']['n_pairs']:4d} ex={hub_res[label]['IT']['excess']:+.6f} (z={hub_res[label]['IT']['z']:+.2f}, p={hub_res[label]['IT']['p']:.4f})"
        )

    # Exploratory v9_formula check (10 sims on ZL_strict_dot at p_trigger=0.014)
    proto = json.loads((OUT_DIR / "protocol_v9_locked.json").read_text(encoding="utf-8"))
    params = proto["v9_params"]
    zl_commas = measure_comma_rates(ZL_PATH)
    comma_rates = {k: v["rate"] for k, v in zl_commas["by_len_cat"].items()}
    cal = V9.fit_v9_calibration(
        v_full["ZL_full"], comma_rates,
        w_12=params["w_12"], tau_slot=params["tau_slot"],
        gamma_1=params["gamma_1"], gamma_2=params["gamma_2"],
        sigma_bf=params["sigma_bf"], comma_scale=params["comma_scale_zl"],
        p_hapax_recomb=params["p_hapax_recomb"],
    )
    f_vals = []
    for i in range(10):
        _, bs, _ = V9.generate_v9(v_full["ZL_full"], cal, 97000 + i)
        bs = inject_procedural_formula_bank(bs, 97000 + i, p_trigger=0.014)
        res = compute_all3_pos_excess(bs, k_chars=(3,), n_perm=30, seed=980000 + i)
        f_vals.append(res["ALL3_bnd3"]["per_stratum"]["A_1_H"]["excess"])
    arr = np.array(f_vals, dtype=np.float64)
    v9_f_summary = {
        "n_sims": len(f_vals),
        "p_trigger": 0.014,
        "A_1_H_excess_mean": round(float(np.mean(arr)), 6),
        "A_1_H_excess_sd": round(float(np.std(arr)), 6),
        "A_1_H_excess_min": round(float(np.min(arr)), 6),
        "A_1_H_excess_max": round(float(np.max(arr)), 6),
    }
    print("\nExploratory v9_formula (10-frame folio-blind Currier A template at 1.4% of A_1_H pairs):")
    print(" ", json.dumps(v9_f_summary))

    out = {"unbiased_hub_ablation": hub_res, "v9_formula_exploratory": v9_f_summary, "elapsed_sec": round(time.time() - t0, 2)}
    (OUT_DIR / "phase3b_formula_diagnostic.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Done in {out['elapsed_sec']}s.")


if __name__ == "__main__":
    main()
