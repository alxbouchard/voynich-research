import os
#!/usr/bin/env python3
"""Experiment #2: Working-memory eviction (reuse distance K at fixed token lag d)
and LRU vs FIFO refresh test on ZL3b paragraphs.
"""
import json, math, collections, time
import numpy as np
from common import (
    load_paragraphs, split_by_leaf, shuffle_paragraphs_fixed_margin,
    sample_timm_schinner
)

SEED = 42
LAGS = list(range(5, 25))  # d = 5..24
N_NULL = 100

def compute_eviction_stats(para_word_lists, word_freq_map):
    """Compute unconfounded first-return probability as a function of distinct
    intervening word types K, controlling for exact lag d and word frequency quartile.
    Also compute LRU vs FIFO refresh test.
    """
    # Assign frequency quartiles based on word_freq_map
    freqs = sorted(word_freq_map.values())
    q25, q50, q75 = np.percentile(freqs, [25, 50, 75]) if freqs else (1, 2, 5)
    def fbin(w):
        f = word_freq_map.get(w, 1)
        if f <= q25: return 0
        if f <= q50: return 1
        if f <= q75: return 2
        return 3

    # Collect (d, fb, K, hit) for first-return candidates (w not in w[t+1:t+d])
    # Group by (d, fb) to compute exact within-(d, fb) partial slope of hit on K
    cell_K = collections.defaultdict(list)
    cell_hit = collections.defaultdict(list)
    # Also binned K for mid-lags d in [10..18]
    mid_bins = collections.defaultdict(lambda: [0, 0])  # bin -> [hits, total]

    # LRU vs FIFO: at fixed d_last in [4..10], compare:
    # - unrefreshed (no earlier occurrence of w in [t2-15, t2-1])
    # - refreshed recent (earlier occ at t1 with t2-t1 in [1..5])
    # - refreshed older  (earlier occ at t1 with t2-t1 in [6..15])
    lru_counts = {"fresh": [0, 0], "ref_recent": [0, 0], "ref_older": [0, 0]}

    # Track empirical lag return curve for distance-decay generator
    lag_hits = np.zeros(26, dtype=np.int64)
    lag_tot = np.zeros(26, dtype=np.int64)

    for pw in para_word_lists:
        L = len(pw)
        if L < 6:
            continue
        # Precompute last occurrence positions for fast exact gap lookup
        last_pos = {}
        prev_occ = [-1] * L
        for i, w in enumerate(pw):
            prev_occ[i] = last_pos.get(w, -1)
            last_pos[w] = i

        # For each position t2, check exact next return or non-return at lag d
        for t in range(L):
            w = pw[t]
            fb = fbin(w)
            seen = set()
            max_d = min(25, L - 1 - t)
            for d in range(1, max_d + 1):
                wt_d = pw[t + d]
                if d <= 25:
                    lag_tot[d] += 1
                    if wt_d == w:
                        lag_hits[d] += 1
                if d >= 5 and d <= 24:
                    # Unconfounded: w has NOT appeared in (t, t+d)
                    if w not in seen:
                        K = len(seen)
                        hit = 1 if wt_d == w else 0
                        cell_K[(d, fb)].append(K)
                        cell_hit[(d, fb)].append(hit)
                        if 10 <= d <= 18:
                            if K <= 6: bk = "K<=6"
                            elif K <= 9: bk = "K=7..9"
                            elif K <= 12: bk = "K=10..12"
                            else: bk = "K>=13"
                            mid_bins[bk][0] += hit
                            mid_bins[bk][1] += 1
                # LRU/FIFO check for d in [4..10]
                if 4 <= d <= 10 and (w not in seen):
                    hit = 1 if wt_d == w else 0
                    p1 = prev_occ[t]
                    if p1 == -1 or (t - p1) > 15:
                        lru_counts["fresh"][0] += hit
                        lru_counts["fresh"][1] += 1
                    elif (t - p1) <= 5:
                        lru_counts["ref_recent"][0] += hit
                        lru_counts["ref_recent"][1] += 1
                    else:
                        lru_counts["ref_older"][0] += hit
                        lru_counts["ref_older"][1] += 1
                seen.add(wt_d)
                if wt_d == w:
                    # w just recurred; further lags from t are no longer first-return
                    break

    # Compute exact within-(d, fb) OLS slope beta_K = sum((K - Kbar)*(y - ybar)) / sum((K - Kbar)^2)
    num = 0.0
    den = 0.0
    n_obs = 0
    low_hits, low_tot = 0, 0
    high_hits, high_tot = 0, 0
    for key in cell_K:
        ks = np.array(cell_K[key], dtype=float)
        ys = np.array(cell_hit[key], dtype=float)
        if len(ks) < 5:
            continue
        kbar = ks.mean()
        ybar = ys.mean()
        dk = ks - kbar
        dy = ys - ybar
        num += float(np.dot(dk, dy))
        den += float(np.dot(dk, dk))
        n_obs += len(ks)
        med = np.median(ks)
        lo = ks <= med
        hi = ks > med
        low_hits += int(ys[lo].sum()); low_tot += int(lo.sum())
        high_hits += int(ys[hi].sum()); high_tot += int(hi.sum())

    beta_K = num / den if den > 0 else 0.0
    p_low = low_hits / low_tot if low_tot > 0 else 0.0
    p_high = high_hits / high_tot if high_tot > 0 else 0.0

    # Binned rates for d in [10..18]
    bin_rates = {}
    for bk in ("K<=6", "K=7..9", "K=10..12", "K>=13"):
        h, tot = mid_bins[bk]
        bin_rates[bk] = dict(rate=round(h / tot, 5) if tot > 0 else None, hits=h, n=tot)

    # LRU rates
    lru_rates = {}
    for k, (h, tot) in lru_counts.items():
        lru_rates[k] = dict(rate=round(h / tot, 5) if tot > 0 else None, hits=h, n=tot)

    # Lag curve p(d) for d=1..25
    lag_curve = [float(lag_hits[d] / lag_tot[d]) if lag_tot[d] > 0 else 0.0 for d in range(26)]

    return dict(
        n_obs=n_obs,
        beta_K=beta_K,
        p_low_K=p_low,
        p_high_K=p_high,
        diff_high_minus_low=p_high - p_low,
        mid_bins=bin_rates,
        lru=lru_rates,
        lag_curve=lag_curve,
    )

def sample_distance_decay(lengths, vocab_words, vocab_probs, lag_curve, rng):
    """Pure token-distance recency generator: copies from lag d with probability
    calibrated to excess lag_curve(d) above unigram chance, with ZERO dependence on
    distinct intervening types K."""
    # Baseline unigram repeat probability = sum(p_i^2)
    base_rep = float(np.sum(vocab_probs ** 2))
    # Excess copy probability at lag d = max(0, lag_curve[d] - base_rep)
    excess = np.array([max(0.0, lag_curve[d] - base_rep) for d in range(1, 26)], dtype=float)
    total_copy = min(0.85, float(excess.sum()))
    if total_copy > 1e-6:
        lag_weights = excess / excess.sum()
    else:
        lag_weights = np.ones(25) / 25.0
        total_copy = 0.0

    out = []
    for L in lengths:
        pw = []
        for i in range(L):
            if i >= 1 and total_copy > 0 and rng.random() < total_copy:
                # Sample lag d in 1..min(25, i)
                max_d = min(25, i)
                w_sub = lag_weights[:max_d]
                s = w_sub.sum()
                if s > 0:
                    d = int(rng.choice(max_d, p=w_sub / s)) + 1
                    pw.append(pw[i - d])
                    continue
            pw.append(vocab_words[rng.choice(len(vocab_words), p=vocab_probs)])
        out.append(pw)
    return out

def run_stratum(name, paras, rng):
    train_p, test_p, test_leaves = split_by_leaf(paras, seed=SEED)
    train_pw = [p["words"] for p in train_p]
    test_pw = [p["words"] for p in test_p]
    test_lens = [len(pw) for pw in test_pw]

    cnt_tr = collections.Counter(w for pw in train_pw for w in pw)
    cnt_te = collections.Counter(w for pw in test_pw for w in pw)
    vocab_w = list(cnt_tr.keys())
    vocab_p = np.array([cnt_tr[w] for w in vocab_w], dtype=float)
    vocab_p /= vocab_p.sum()
    char_pool = list("".join(w for w, c in cnt_tr.most_common(100) for _ in range(min(c, 5))))

    tr_stats = compute_eviction_stats(train_pw, cnt_tr)
    te_stats = compute_eviction_stats(test_pw, cnt_te)

    # Null A: fixed-margin shuffle of test paragraphs
    shuf_betas = []
    for _ in range(N_NULL):
        spw = shuffle_paragraphs_fixed_margin(test_pw, rng)
        shuf_betas.append(compute_eviction_stats(spw, cnt_te)["beta_K"])

    # Null B: pure distance-decay generator fitted on TRAIN lag curve, sampled at TEST lengths
    dd_betas = []
    dd_lru_diffs = []
    for _ in range(N_NULL):
        dpw = sample_distance_decay(test_lens, vocab_w, vocab_p, tr_stats["lag_curve"], rng)
        dcnt = collections.Counter(w for pw in dpw for w in pw)
        ds = compute_eviction_stats(dpw, dcnt)
        dd_betas.append(ds["beta_K"])
        rr = ds["lru"]["ref_recent"]["rate"] or 0.0
        ro = ds["lru"]["ref_older"]["rate"] or 0.0
        dd_lru_diffs.append(rr - ro)

    # Null C: Timm-Schinner copy-mutate
    ts_betas = []
    for _ in range(N_NULL):
        tpw = sample_timm_schinner(test_lens, vocab_w, vocab_p, char_pool, rng)
        tcnt = collections.Counter(w for pw in tpw for w in pw)
        ts_betas.append(compute_eviction_stats(tpw, tcnt)["beta_K"])

    obs_b = te_stats["beta_K"]
    def summarize_null(arr, obs):
        mu = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        z = (obs - mu) / max(sd, 1e-8)
        # Working-memory eviction predicts NEGATIVE beta_K (more distinct types -> lower return prob)
        p_less = (1 + sum(1 for x in arr if x <= obs)) / (len(arr) + 1)
        p_two = 2 * min(p_less, 1.0 - p_less + 1.0 / (len(arr) + 1))
        return dict(mean=round(mu, 6), sd=round(sd, 6), z=round(z, 2), p_less=round(p_less, 4), p_two=round(min(1.0, p_two), 4))

    return dict(
        stratum=name,
        n_train_paras=len(train_pw), n_test_paras=len(test_pw),
        train_beta_K=round(tr_stats["beta_K"], 6),
        train_n_obs=tr_stats["n_obs"],
        test_beta_K=round(obs_b, 6),
        test_n_obs=te_stats["n_obs"],
        test_p_low_K=round(te_stats["p_low_K"], 5),
        test_p_high_K=round(te_stats["p_high_K"], 5),
        test_mid_bins=te_stats["mid_bins"],
        test_lru=te_stats["lru"],
        null_shuffle=summarize_null(shuf_betas, obs_b),
        null_dist_decay=summarize_null(dd_betas, obs_b),
        null_timm_schinner=summarize_null(ts_betas, obs_b),
        dd_lru_diff_mean=round(float(np.mean(dd_lru_diffs)), 5),
    )

def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    paras = load_paragraphs(drop_uncertain=True, require_complete=True)
    strata_defs = [
        ("B/3/S (Stars-Recipes)", [p for p in paras if p["L"]=="B" and p["H"]=="3" and p["I"]=="S"]),
        ("A/1/H (Herbal-A)",      [p for p in paras if p["L"]=="A" and p["H"]=="1" and p["I"]=="H"]),
        ("B/2/B (Balneo)",        [p for p in paras if p["L"]=="B" and p["H"]=="2" and p["I"]=="B"]),
        ("ALL_B (Currier B)",     [p for p in paras if p["L"]=="B"]),
        ("ALL_A (Currier A)",     [p for p in paras if p["L"]=="A"]),
    ]
    out = dict(experiment="exp2_eviction", seed=SEED, lags="5..24", n_null=N_NULL, strata=[])
    for name, sp in strata_defs:
        res = run_stratum(name, sp, rng)
        out["strata"].append(res)
        print(f"\n=== {name} (test={res['n_test_paras']}p, n_obs={res['test_n_obs']}) ===")
        print(f"  Train beta_K={res['train_beta_K']} | Test beta_K={res['test_beta_K']} (p_lowK={res['test_p_low_K']}, p_highK={res['test_p_high_K']})")
        print(f"  vs Shuffle      : null={res['null_shuffle']['mean']} (z={res['null_shuffle']['z']}, p_less={res['null_shuffle']['p_less']})")
        print(f"  vs Dist-Decay   : null={res['null_dist_decay']['mean']} (z={res['null_dist_decay']['z']}, p_less={res['null_dist_decay']['p_less']})")
        print(f"  vs Timm-Schinner: null={res['null_timm_schinner']['mean']} (z={res['null_timm_schinner']['z']}, p_less={res['null_timm_schinner']['p_less']})")
        print(f"  Mid-lag (d=10..18) bins:", {k: (v["rate"], v["n"]) for k, v in res["test_mid_bins"].items()})
        print(f"  LRU (d_last=4..10)     :", {k: (v["rate"], v["n"]) for k, v in res["test_lru"].items()}, f"| DD diff={res['dd_lru_diff_mean']}")

    out["elapsed_sec"] = round(time.time() - t0, 2)
    with open(os.path.join(os.environ.get("VOYNICH_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")), "exp2_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved results/exp2_results.json in {out['elapsed_sec']}s")

if __name__ == "__main__":
    main()
