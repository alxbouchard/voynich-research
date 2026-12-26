#!/usr/bin/env python3
"""Phase 2: Pre-registered Herbal A (A_1_H) residual test comparing Voynich against
calibrated Class B generator v9 under the audit's exact ALL3_bnd3 / ALL3_bnd2
within-folio intra-position (I4) permutation null.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

from loader import P, M, G, load_views, measure_comma_rates, ZL_PATH
import generator_v9 as V9

OUT_DIR = Path("/workspace/voynich-v9")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def eval_dirichlet_kchar(
    train_pairs: Sequence[Tuple[str, str]],
    test_pairs: Sequence[Tuple[str, str]],
    k_char: int = 3,
    kappa: float = 1000.0,
    alpha_u: float = 0.5,
    beta_bnd: float = 5.0,
) -> Tuple[float, int]:
    """Exact match to step2-audit/audit_m1_deep_dive.py::eval_dirichlet_kchar."""
    if not train_pairs or not test_pairs:
        return (0.0, 0)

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
        tot_g += math.log2(p_bi / p_base)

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


def compute_all3_pos_excess(
    book: P.Book,
    k_chars: Tuple[int, ...] = (3, 2),
    n_perm: int = 40,
    seed: int = 202655,
) -> Dict[str, Dict[str, object]]:
    """Compute exact ALL3_bnd{k} observed, within-folio intra-position null, and excess
    globally and per stratum (especially A_1_H). Matches audit_m1_deep_dive.py."""
    strata_obs: Dict[Tuple, Dict[int, List[Tuple[str, str]]]] = defaultdict(lambda: {0: [], 1: []})
    page_runs: Dict[Tuple, List[List[Tuple[str, int]]]] = defaultdict(list)

    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        skey = (loc.lang, loc.hand, loc.illus)
        pk = (skey, loc.bifolio_split, loc.page)
        all_w = loc.clean_words()
        n_loc = len(all_w)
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

    valid_skeys = [k for k in sorted(strata_obs.keys()) if len(strata_obs[k][0]) >= 80 and len(strata_obs[k][1]) >= 80]
    pks_by_cell: Dict[Tuple, List[Tuple]] = defaultdict(list)
    for pk in sorted(page_runs.keys()):
        pks_by_cell[(pk[0], pk[1])].append(pk)

    # Generate n_perm intra-position permuted pair sets once and evaluate all k_chars on them
    rng = np.random.default_rng(seed)
    perm_sets: List[Dict[Tuple, Dict[int, List[Tuple[str, str]]]]] = []
    for _ in range(n_perm):
        p_map: Dict[Tuple, Dict[int, List[Tuple[str, str]]]] = {}
        for sk in valid_skeys:
            sp_pairs = {0: [], 1: []}
            for sp in (0, 1):
                for pk in pks_by_cell[(sk, sp)]:
                    runs = page_runs[pk]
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
            p_map[sk] = sp_pairs
        perm_sets.append(p_map)

    results: Dict[str, Dict[str, object]] = {}
    for kc in k_chars:
        obs_tot_g, obs_tot_n = 0.0, 0
        obs_by_st: Dict[str, float] = {}
        for sk in valid_skeys:
            p0, p1 = strata_obs[sk][0], strata_obs[sk][1]
            g01, n01 = eval_dirichlet_kchar(p0, p1, k_char=kc)
            g10, n10 = eval_dirichlet_kchar(p1, p0, k_char=kc)
            obs_tot_g += g01 + g10
            obs_tot_n += n01 + n10
            obs_by_st["_".join(sk)] = (g01 + g10) / max(1, n01 + n10)
        obs_glob = obs_tot_g / max(1, obs_tot_n)

        null_glob: List[float] = []
        null_st: Dict[str, List[float]] = defaultdict(list)
        for p_map in perm_sets:
            tg, tn = 0.0, 0
            for sk in valid_skeys:
                p0, p1 = p_map[sk][0], p_map[sk][1]
                g01, n01 = eval_dirichlet_kchar(p0, p1, k_char=kc)
                g10, n10 = eval_dirichlet_kchar(p1, p0, k_char=kc)
                tg += g01 + g10
                tn += n01 + n10
                null_st["_".join(sk)].append((g01 + g10) / max(1, n01 + n10))
            null_glob.append(tg / max(1, tn))

        arr_g = np.array(null_glob, dtype=np.float64)
        mu_g, sd_g = float(np.mean(arr_g)), float(np.std(arr_g))
        ex_g = obs_glob - mu_g
        p_g = float((1 + np.sum(arr_g >= obs_glob)) / (len(arr_g) + 1))

        st_out = {}
        for st_name, obs_s in obs_by_st.items():
            arr_s = np.array(null_st[st_name], dtype=np.float64)
            mu_s, sd_s = float(np.mean(arr_s)), float(np.std(arr_s))
            ex_s = obs_s - mu_s
            p_s = float((1 + np.sum(arr_s >= obs_s)) / (len(arr_s) + 1))
            st_out[st_name] = {
                "obs": round(obs_s, 6),
                "null_mean": round(mu_s, 6),
                "excess": round(ex_s, 6),
                "z": round(ex_s / max(sd_s, 1e-9), 2),
                "p": round(p_s, 4),
            }

        results[f"ALL3_bnd{kc}"] = {
            "global": {
                "obs": round(obs_glob, 6),
                "null_mean": round(mu_g, 6),
                "excess": round(ex_g, 6),
                "z": round(ex_g / max(sd_g, 1e-9), 2),
                "p": round(p_g, 4),
            },
            "per_stratum": st_out,
        }
    return results


# Worker globals
_G_TEMPLATE = None
_G_CAL = None
_G_MODE = None
_G_NPERM = 40


def _init_worker(view_name: str, mode: str, params: Dict, comma_rates: Dict[str, float], n_perm: int):
    global _G_TEMPLATE, _G_CAL, _G_MODE, _G_NPERM
    views = load_views(strict_dot=(mode == "v8_strict"))
    _G_TEMPLATE = views[view_name]
    _G_MODE = mode
    _G_NPERM = n_perm
    if mode.startswith("v8"):
        _G_CAL = G.fit_calibration_from_voynich(_G_TEMPLATE)
    else:
        cs = params["comma_scale_zl"] if view_name == "ZL_full" else params["comma_scale_it"]
        _G_CAL = V9.fit_v9_calibration(
            _G_TEMPLATE,
            comma_rates,
            w_12=params["w_12"],
            tau_slot=params["tau_slot"],
            gamma_1=params["gamma_1"],
            gamma_2=params["gamma_2"],
            sigma_bf=params["sigma_bf"],
            comma_scale=cs,
            p_hapax_recomb=params["p_hapax_recomb"],
        )


def _eval_sim(seed: int) -> Dict[str, object]:
    if _G_MODE.startswith("v8"):
        bk = G.generate_class_b(_G_TEMPLATE, _G_CAL, seed)
        return {"seed": seed, "strict": compute_all3_pos_excess(bk, k_chars=(3, 2), n_perm=_G_NPERM, seed=seed + 500000)}
    bf, bs, _ = V9.generate_v9(_G_TEMPLATE, _G_CAL, seed)
    out = {"seed": seed, "full": compute_all3_pos_excess(bf, k_chars=(3, 2), n_perm=_G_NPERM, seed=seed + 500000)}
    if _G_MODE == "v9_zl":
        out["strict"] = compute_all3_pos_excess(bs, k_chars=(3, 2), n_perm=_G_NPERM, seed=seed + 600000)
    return out


def summarize_dist(vals: List[float], voy_val: float) -> Dict[str, float]:
    arr = np.array(vals, dtype=np.float64)
    return {
        "n": len(vals),
        "mean": round(float(np.mean(arr)), 6),
        "sd": round(float(np.std(arr)), 6),
        "q50": round(float(np.percentile(arr, 50)), 6),
        "q95": round(float(np.percentile(arr, 95)), 6),
        "q99": round(float(np.percentile(arr, 99)), 6),
        "max": round(float(np.max(arr)), 6),
        "voynich": round(voy_val, 6),
        "gap_voy_minus_mean": round(voy_val - float(np.mean(arr)), 6),
        "p_empirical": round(float((1 + np.sum(arr >= voy_val)) / (len(arr) + 1)), 4),
        "z_vs_v9": round((voy_val - float(np.mean(arr))) / max(float(np.std(arr)), 1e-9), 2),
    }


def main():
    t0 = time.time()
    proto = json.loads((OUT_DIR / "protocol_v9_locked.json").read_text(encoding="utf-8"))
    # Verify code integrity against locked SHA-256
    for fname, exp in proto["code_sha256"].items():
        act = sha256_file(OUT_DIR / fname)
        assert act == exp, f"SHA-256 mismatch on {fname}: {act} != {exp}"
    print("SHA-256 integrity verified against protocol_v9_locked.json.")

    params = proto["v9_params"]
    prereg = proto["residual_test_preregistration"]
    n_sims = prereg["n_v9_sims_per_view"]
    n_perm = prereg["n_perm_per_sim"]
    n_perm_voy = prereg["n_perm_voynich"]

    zl_commas = measure_comma_rates(ZL_PATH)
    comma_rates = {k: v["rate"] for k, v in zl_commas["by_len_cat"].items()}

    # 1. Score Voynich views
    v_full = load_views(strict_dot=False)
    v_strict = load_views(strict_dot=True)
    voy_res = {
        "ZL_strict_dot": compute_all3_pos_excess(v_strict["ZL_full"], k_chars=(3, 2), n_perm=n_perm_voy, seed=202655),
        "ZL_full": compute_all3_pos_excess(v_full["ZL_full"], k_chars=(3, 2), n_perm=n_perm_voy, seed=202655),
        "IT": compute_all3_pos_excess(v_full["IT"], k_chars=(3, 2), n_perm=n_perm_voy, seed=202655),
    }
    print(f"Voynich scored in {time.time() - t0:.1f}s.")

    # 2. Score v9 on ZL (full + strict_dot) and IT (40 sims each) + v8 reference (10 sims)
    t1 = time.time()
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=("ZL_full", "v9_zl", params, comma_rates, n_perm)) as ex:
        v9_zl_sims = list(ex.map(_eval_sim, [prereg["seed_base_zl"] + i for i in range(n_sims)]))
    print(f"v9 ZL ({n_sims} sims x {n_perm} perms) done in {time.time() - t1:.1f}s.")

    t2 = time.time()
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=("IT", "v9_it", params, comma_rates, n_perm)) as ex:
        v9_it_sims = list(ex.map(_eval_sim, [prereg["seed_base_it"] + i for i in range(n_sims)]))
    print(f"v9 IT ({n_sims} sims x {n_perm} perms) done in {time.time() - t2:.1f}s.")

    t3 = time.time()
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=("ZL_full", "v8_strict", params, comma_rates, n_perm)) as ex:
        v8_zl_sims = list(ex.map(_eval_sim, [85000 + i for i in range(10)]))
    print(f"v8 ZL_strict_dot (10 sims) done in {time.time() - t3:.1f}s.")

    # 3. Compile summaries
    summary = {}
    for kmode in ("ALL3_bnd3", "ALL3_bnd2"):
        summary[kmode] = {
            "ZL_strict_dot": {
                "A_1_H": summarize_dist(
                    [r["strict"][kmode]["per_stratum"]["A_1_H"]["excess"] for r in v9_zl_sims],
                    voy_res["ZL_strict_dot"][kmode]["per_stratum"]["A_1_H"]["excess"],
                ),
                "global": summarize_dist(
                    [r["strict"][kmode]["global"]["excess"] for r in v9_zl_sims],
                    voy_res["ZL_strict_dot"][kmode]["global"]["excess"],
                ),
                "v8_ref_A_1_H": summarize_dist(
                    [r["strict"][kmode]["per_stratum"]["A_1_H"]["excess"] for r in v8_zl_sims],
                    voy_res["ZL_strict_dot"][kmode]["per_stratum"]["A_1_H"]["excess"],
                ),
            },
            "ZL_full": {
                "A_1_H": summarize_dist(
                    [r["full"][kmode]["per_stratum"]["A_1_H"]["excess"] for r in v9_zl_sims],
                    voy_res["ZL_full"][kmode]["per_stratum"]["A_1_H"]["excess"],
                ),
                "global": summarize_dist(
                    [r["full"][kmode]["global"]["excess"] for r in v9_zl_sims],
                    voy_res["ZL_full"][kmode]["global"]["excess"],
                ),
            },
            "IT": {
                "A_1_H": summarize_dist(
                    [r["full"][kmode]["per_stratum"]["A_1_H"]["excess"] for r in v9_it_sims],
                    voy_res["IT"][kmode]["per_stratum"]["A_1_H"]["excess"],
                ),
                "global": summarize_dist(
                    [r["full"][kmode]["global"]["excess"] for r in v9_it_sims],
                    voy_res["IT"][kmode]["global"]["excess"],
                ),
            },
        }
        # Also per-stratum summary on ZL_strict_dot for all 6 strata
        strata_comp = {}
        for st in sorted(voy_res["ZL_strict_dot"][kmode]["per_stratum"].keys()):
            v_vals = [r["strict"][kmode]["per_stratum"][st]["excess"] for r in v9_zl_sims if st in r["strict"][kmode]["per_stratum"]]
            if v_vals:
                strata_comp[st] = summarize_dist(v_vals, voy_res["ZL_strict_dot"][kmode]["per_stratum"][st]["excess"])
        summary[kmode]["ZL_strict_dot_all_strata"] = strata_comp

    # 4. Apply exact pre-registered decision rule on ALL3_bnd3 A_1_H
    zl_a1h = summary["ALL3_bnd3"]["ZL_strict_dot"]["A_1_H"]
    it_a1h = summary["ALL3_bnd3"]["IT"]["A_1_H"]

    if zl_a1h["voynich"] <= zl_a1h["q95"] and it_a1h["voynich"] <= it_a1h["q95"]:
        verdict = "ABSORBED"
    elif (
        zl_a1h["voynich"] > zl_a1h["q95"]
        and it_a1h["voynich"] > it_a1h["q95"]
        and zl_a1h["gap_voy_minus_mean"] >= 0.0020
        and it_a1h["gap_voy_minus_mean"] >= 0.0020
    ):
        verdict = "NOT_ABSORBED"
    else:
        verdict = "INCONCLUSIVE"

    out_data = {
        "scored_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_sec": round(time.time() - t0, 2),
        "verdict_preregistered": verdict,
        "voynich_results": voy_res,
        "summary": summary,
    }
    out_path = OUT_DIR / "phase2_residual_results.json"
    out_path.write_text(json.dumps(out_data, indent=2), encoding="utf-8")

    print(f"\n=== PRE-REGISTERED VERDICT (ALL3_bnd3 A_1_H): {verdict} ===")
    for kmode in ("ALL3_bnd3", "ALL3_bnd2"):
        print(f"\n--- {kmode} ---")
        for view in ("ZL_strict_dot", "ZL_full", "IT"):
            a = summary[kmode][view]["A_1_H"]
            g = summary[kmode][view]["global"]
            print(
                f"  {view:13s} | A_1_H: voy={a['voynich']:+.6f} vs v9 mean={a['mean']:+.6f} (sd={a['sd']:.6f}, q95={a['q95']:+.6f}, gap={a['gap_voy_minus_mean']:+.6f}, z={a['z_vs_v9']:+.2f}, p={a['p_empirical']:.4f})"
                f" || GLOB: voy={g['voynich']:+.6f} vs v9 mean={g['mean']:+.6f} (q95={g['q95']:+.6f}, p={g['p_empirical']:.4f})"
            )
    print(f"\nSaved to {out_path} in {out_data['elapsed_sec']}s.")


if __name__ == "__main__":
    main()
