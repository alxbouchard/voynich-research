import os
#!/usr/bin/env python3
"""Experiment #1: Conservation laws in Voynich paragraphs (ZL3b only).
Tests whether small-integer linear combinations of frequent word counts
(a*N(w1) + b*N(w2) + c*N(w3) = 0, coeffs in {-2,-1,1,2}) balance exactly
on held-out paragraphs above fixed-margin shuffle, word-Markov, and copy-mutate nulls.
"""
import json, math, collections, time
import numpy as np
from common import (
    load_paragraphs, split_by_leaf, shuffle_paragraphs_fixed_margin,
    fit_word_markov, sample_word_markov, sample_timm_schinner,
    normal_p_greater
)

SEED = 42
TOP_M = 25
MIN_ACTIVE_TRAIN = 15
MIN_ACTIVE_TEST = 10
N_SHUFFLE_TRAIN_NULL = 100
N_SHUFFLE_TEST = 1000
N_MODEL_NULL = 200

def build_count_matrix(paras, vocab):
    w2i = {w: i for i, w in enumerate(vocab)}
    mat = np.zeros((len(paras), len(vocab)), dtype=np.int32)
    for r, pw in enumerate(paras):
        for w in pw:
            j = w2i.get(w)
            if j is not None:
                mat[r, j] += 1
    return mat

def generate_relations(M):
    """Canonical 2-word and 3-word small-integer relations with coeffs in {-2,-1,1,2}."""
    rels = []
    # 2-word: a > 0, b < 0, gcd(a, |b|) == 1
    c2 = [(1, -1), (1, -2), (2, -1)]
    for i in range(M):
        for j in range(i + 1, M):
            for a, b in c2:
                rels.append(((i, j), (a, b)))
    # 3-word: a > 0, not all same sign, gcd(|a|,|b|,|c|) == 1
    c3 = []
    for a in (1, 2):
        for b in (-2, -1, 1, 2):
            for c in (-2, -1, 1, 2):
                if b > 0 and c > 0:
                    continue
                if math.gcd(math.gcd(abs(a), abs(b)), abs(c)) != 1:
                    continue
                c3.append((a, b, c))
    for i in range(M):
        for j in range(i + 1, M):
            for k in range(j + 1, M):
                for a, b, c in c3:
                    rels.append(((i, j, k), (a, b, c)))
    return rels

def eval_relation_on_matrix(mat, idxs, coeffs):
    if len(idxs) == 2:
        i, j = idxs
        a, b = coeffs
        active = (mat[:, i] + mat[:, j]) >= 2
        res = a * mat[:, i] + b * mat[:, j]
    else:
        i, j, k = idxs
        a, b, c = coeffs
        active = (mat[:, i] + mat[:, j] + mat[:, k]) >= 2
        res = a * mat[:, i] + b * mat[:, j] + c * mat[:, k]
    n_act = int(active.sum())
    if n_act == 0:
        return 0, 0.0, 0.0, 0.0
    r_act = np.abs(res[active])
    exact = float((r_act == 0).mean())
    near = float((r_act <= 1).mean())
    mae = float(r_act.mean())
    return n_act, exact, near, mae

def search_train_relations(train_pw, vocab, rng):
    """Search all 2-word and 3-word relations on train; score excess exact-balance
    rate vs within-train fixed-margin shuffles."""
    M = len(vocab)
    mat = build_count_matrix(train_pw, vocab)
    # Precompute null matrices
    null_mats = [build_count_matrix(shuffle_paragraphs_fixed_margin(train_pw, rng), vocab)
                 for _ in range(N_SHUFFLE_TRAIN_NULL)]

    # Fast vectorized search over pairs & triples
    # Group by index tuple to avoid recomputing active mask
    candidates = []
    # 2-word
    c2 = [(1, -1), (1, -2), (2, -1)]
    for i in range(M):
        ci = mat[:, i]
        for j in range(i + 1, M):
            cj = mat[:, j]
            act = (ci + cj) >= 2
            n_act = int(act.sum())
            if n_act < MIN_ACTIVE_TRAIN:
                continue
            for a, b in c2:
                obs_ex = float(((a * ci[act] + b * cj[act]) == 0).mean())
                if obs_ex < 0.15:
                    continue
                null_exs = []
                for nm in null_mats:
                    na = (nm[:, i] + nm[:, j]) >= 2
                    if na.sum() > 0:
                        null_exs.append(float(((a * nm[na, i] + b * nm[na, j]) == 0).mean()))
                mu = float(np.mean(null_exs)) if null_exs else 0.0
                sd = float(np.std(null_exs, ddof=1)) if len(null_exs) > 1 else 1e-6
                z = (obs_ex - mu) / max(sd, 1e-4)
                candidates.append((z, obs_ex - mu, obs_ex, mu, n_act, (i, j), (a, b)))

    # 3-word: pre-filter by quick obs_ex >= 0.20 before computing null
    c3 = []
    for a in (1, 2):
        for b in (-2, -1, 1, 2):
            for c in (-2, -1, 1, 2):
                if b > 0 and c > 0:
                    continue
                if math.gcd(math.gcd(abs(a), abs(b)), abs(c)) != 1:
                    continue
                c3.append((a, b, c))
    c3_arr = np.array(c3, dtype=np.int32)  # (K, 3)

    # First pass: compute exact rate on real train only, keep top 200 by exact rate
    pre = []
    for i in range(M):
        ci = mat[:, i]
        for j in range(i + 1, M):
            cj = mat[:, j]
            s_ij = ci + cj
            for k in range(j + 1, M):
                ck = mat[:, k]
                act = (s_ij + ck) >= 2
                n_act = int(act.sum())
                if n_act < MIN_ACTIVE_TRAIN:
                    continue
                sub = np.stack([ci[act], cj[act], ck[act]], axis=0)  # (3, n_act)
                res = c3_arr @ sub  # (K, n_act)
                exs = (res == 0).mean(axis=1)
                best_idx = int(np.argmax(exs))
                if exs[best_idx] >= 0.22:
                    pre.append((float(exs[best_idx]), n_act, (i, j, k), tuple(int(x) for x in c3_arr[best_idx])))
    pre.sort(key=lambda x: -x[0])
    for obs_ex, n_act, (i, j, k), (a, b, c) in pre[:300]:
        null_exs = []
        for nm in null_mats:
            na = (nm[:, i] + nm[:, j] + nm[:, k]) >= 2
            if na.sum() > 0:
                null_exs.append(float(((a * nm[na, i] + b * nm[na, j] + c * nm[na, k]) == 0).mean()))
        mu = float(np.mean(null_exs)) if null_exs else 0.0
        sd = float(np.std(null_exs, ddof=1)) if len(null_exs) > 1 else 1e-6
        z = (obs_ex - mu) / max(sd, 1e-4)
        candidates.append((z, obs_ex - mu, obs_ex, mu, n_act, (i, j, k), (a, b, c)))

    candidates.sort(key=lambda x: -x[0])
    return candidates

def fmt_rel(vocab, idxs, coeffs):
    parts = []
    for idx, c in zip(idxs, coeffs):
        sign = "+" if c > 0 else "-"
        mag = "" if abs(c) == 1 else f"{abs(c)}*"
        parts.append(f"{sign}{mag}N({vocab[idx]})")
    s = " ".join(parts)
    if s.startswith("+"):
        s = s[1:]
    return s + " = 0"

def run_stratum(name, paras, rng):
    train_p, test_p, test_leaves = split_by_leaf(paras, seed=SEED)
    train_pw = [p["words"] for p in train_p]
    test_pw = [p["words"] for p in test_p]
    test_lens = [len(pw) for pw in test_pw]

    # Top M words from TRAIN only (no leakage!)
    cnt = collections.Counter(w for pw in train_pw for w in pw)
    vocab = [w for w, _ in cnt.most_common(TOP_M)]

    cands = search_train_relations(train_pw, vocab, rng)
    if not cands:
        return dict(stratum=name, error="no_candidates")

    # Pre-build test null ensembles
    test_mat = build_count_matrix(test_pw, vocab)
    shuf_mats = [build_count_matrix(shuffle_paragraphs_fixed_margin(test_pw, rng), vocab)
                 for _ in range(N_SHUFFLE_TEST)]

    # Fit word Markov and Timm-Schinner on TRAIN, sample TEST lengths
    mk_model = fit_word_markov(train_pw)
    mk_mats = [build_count_matrix(sample_word_markov(test_lens, mk_model, rng), vocab)
               for _ in range(N_MODEL_NULL)]

    all_w = list(cnt.keys())
    all_p = np.array([cnt[w] for w in all_w], dtype=float)
    all_p /= all_p.sum()
    char_pool = list("".join(w for w, c in cnt.most_common(100) for _ in range(min(c, 5))))
    ts_mats = [build_count_matrix(sample_timm_schinner(test_lens, all_w, all_p, char_pool, rng), vocab)
               for _ in range(N_MODEL_NULL)]

    top_results = []
    for rank, (z_tr, diff_tr, ex_tr, mu_tr, n_tr, idxs, coeffs) in enumerate(cands[:10], 1):
        n_te, ex_te, near_te, mae_te = eval_relation_on_matrix(test_mat, idxs, coeffs)
        if n_te < MIN_ACTIVE_TEST:
            continue
        shuf_ex = [eval_relation_on_matrix(m, idxs, coeffs)[1] for m in shuf_mats]
        shuf_mae = [eval_relation_on_matrix(m, idxs, coeffs)[3] for m in shuf_mats]
        mk_ex = [eval_relation_on_matrix(m, idxs, coeffs)[1] for m in mk_mats]
        ts_ex = [eval_relation_on_matrix(m, idxs, coeffs)[1] for m in ts_mats]

        shuf_mu, shuf_sd = float(np.mean(shuf_ex)), float(np.std(shuf_ex, ddof=1))
        z_shuf = (ex_te - shuf_mu) / max(shuf_sd, 1e-4)
        p_shuf = (1 + sum(1 for x in shuf_ex if x >= ex_te)) / (len(shuf_ex) + 1)
        p_mae = (1 + sum(1 for x in shuf_mae if x <= mae_te)) / (len(shuf_mae) + 1)

        mk_mu = float(np.mean(mk_ex))
        p_mk = (1 + sum(1 for x in mk_ex if x >= ex_te)) / (len(mk_ex) + 1)
        ts_mu = float(np.mean(ts_ex))
        p_ts = (1 + sum(1 for x in ts_ex if x >= ex_te)) / (len(ts_ex) + 1)

        top_results.append(dict(
            rank=rank,
            relation=fmt_rel(vocab, idxs, coeffs),
            train_n_active=n_tr, train_exact=round(ex_tr, 4), train_null=round(mu_tr, 4), train_z=round(z_tr, 2),
            test_n_active=n_te, test_exact=round(ex_te, 4), test_near1=round(near_te, 4), test_mae=round(mae_te, 4),
            shuf_null_exact=round(shuf_mu, 4), shuf_z=round(z_shuf, 2), shuf_p=round(p_shuf, 4), shuf_mae_p=round(p_mae, 4),
            markov_null_exact=round(mk_mu, 4), markov_p=round(p_mk, 4),
            timm_null_exact=round(ts_mu, 4), timm_p=round(p_ts, 4),
        ))

    # Summary: mean z across frozen top-5 and best single (#1)
    best = top_results[0] if top_results else None
    mean_top5_z = float(np.mean([r["shuf_z"] for r in top_results[:5]])) if top_results else 0.0
    n_sig_bonf = sum(1 for r in top_results if r["shuf_p"] < 0.05 / max(1, len(top_results)))
    return dict(
        stratum=name,
        n_train_paras=len(train_pw), n_test_paras=len(test_pw),
        n_train_words=sum(len(pw) for pw in train_pw), n_test_words=sum(len(pw) for pw in test_pw),
        n_test_leaves=len(test_leaves),
        n_evaluated=len(top_results),
        mean_top5_shuf_z=round(mean_top5_z, 3),
        n_bonf_sig_top10=n_sig_bonf,
        top1=best,
        top10=top_results,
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
    out = dict(experiment="exp1_conservation", seed=SEED, top_m=TOP_M, strata=[])
    for name, sp in strata_defs:
        res = run_stratum(name, sp, rng)
        out["strata"].append(res)
        b = res.get("top1")
        print(f"\n=== {name} (train={res['n_train_paras']}p, test={res['n_test_paras']}p) ===")
        print(f"  Mean top-5 test z (vs shuffle): {res['mean_top5_shuf_z']} | Bonf-sig in top10: {res['n_bonf_sig_top10']}/{res['n_evaluated']}")
        if b:
            print(f"  #1 frozen: {b['relation']}")
            print(f"     Train: exact={b['train_exact']} (null={b['train_null']}, z={b['train_z']}, n={b['train_n_active']})")
            print(f"     Test : exact={b['test_exact']} (n={b['test_n_active']}) vs Shuf={b['shuf_null_exact']} (z={b['shuf_z']}, p={b['shuf_p']}, mae_p={b['shuf_mae_p']})")
            print(f"            vs Markov={b['markov_null_exact']} (p={b['markov_p']}), Timm-Schinner={b['timm_null_exact']} (p={b['timm_p']})")
        for r in res["top10"][1:4]:
            print(f"  #{r['rank']}: {r['relation']} | Test exact={r['test_exact']} vs Shuf={r['shuf_null_exact']} (z={r['shuf_z']}, p={r['shuf_p']})")

    out["elapsed_sec"] = round(time.time() - t0, 2)
    with open(os.path.join(os.environ.get("VOYNICH_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")), "exp1_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved results/exp1_results.json in {out['elapsed_sec']}s")

if __name__ == "__main__":
    main()
