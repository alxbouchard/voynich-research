import os
#!/usr/bin/env python3
"""Experiment #9b: 10-constraint message-free stress test on ZL3b.
Reuses the EXACT battery, grading, seeds, bootstrap and replicate protocol of exp9_tournament.py.
Adds three purely message-free generators M8, M9, M10 (no lexicon semantics, no hidden plaintext).
Hyper-parameters are tuned on a TRAIN half of leaves (split_by_leaf seed 42) and evaluated on the
HELD-OUT half, plus the full corpus, to expose in-sample overfitting.
"""
import json, math, collections, time, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp9_tournament as T
from common import load_paragraphs, mutate_word, split_by_leaf
from exp9_tournament import levenshtein_le1

SEED = 42
N_REPS = T.N_REPS

def to_arr(c):
    ks = list(c.keys())
    if not ks:
        return [], np.array([])
    ps = np.array([c[k] for k in ks], dtype=float); ps /= ps.sum()
    return ks, ps

class Tables:
    def __init__(self, real_paras):
        all_w = [w for lines in real_paras for ln in lines for w in ln]
        self.cnt = collections.Counter(all_w)
        self.vocab = [w for w, _ in self.cnt.most_common()]
        self.base_p = np.array([self.cnt[w] for w in self.vocab], dtype=float); self.base_p /= self.base_p.sum()
        self.vidx = {w: i for i, w in enumerate(self.vocab)}
        self.char_pool = list("".join(w for w, c in self.cnt.most_common(120) for _ in range(min(c, 5))))
        init_c, fin_c = collections.Counter(), collections.Counter()
        bg = collections.defaultdict(collections.Counter)       # within-line word bigram
        bg_fin = collections.defaultdict(collections.Counter)   # within-line bigram into the line-final word
        for lines in real_paras:
            for ln in lines:
                if not ln: continue
                init_c[ln[0]] += 1
                if len(ln) >= 2:
                    fin_c[ln[-1]] += 1
                for i in range(len(ln) - 1):
                    bg[ln[i]][ln[i+1]] += 1
                    if i + 1 == len(ln) - 1:
                        bg_fin[ln[i]][ln[i+1]] += 1
        self.init = to_arr(init_c); self.fin = to_arr(fin_c)
        self.fin_set = set(fin_c)
        self.bg = {k: to_arr(c) for k, c in bg.items()}
        self.bg_fin = {k: to_arr(c) for k, c in bg_fin.items()}

def draw(arr, rng):
    ks, ps = arr
    return ks[rng.choice(len(ks), p=ps)]

def lev_le1_py(a, b):
    return levenshtein_le1(a, b)

_TABLE_CACHE = {}
def get_tables(real_paras):
    key = id(real_paras)
    if key not in _TABLE_CACHE:
        _TABLE_CACHE[key] = FastTables(real_paras)
    return _TABLE_CACHE[key]

class FastTables(Tables):
    """Same statistics as Tables, stored as integer ids + numpy arrays, plus a precomputed
    1-edit neighbour table (identical semantics to calling levenshtein_le1 on every candidate)."""
    def __init__(self, real_paras):
        super().__init__(real_paras)
        extra = set()
        for arr in [self.init, self.fin] + list(self.bg.values()) + list(self.bg_fin.values()):
            extra.update(arr[0])
        self.all_words = list(self.vocab) + sorted(w for w in extra if w not in self.vidx)
        self.idx = {w: i for i, w in enumerate(self.all_words)}
        self.base_cnt = np.array([self.cnt[w] for w in self.vocab], dtype=float)
        def conv(arr):
            ks, ps = arr
            ids = np.array([self.idx[k] for k in ks], dtype=int)
            order = np.argsort(ids, kind="stable")
            return ids[order], np.asarray(ps, dtype=float)[order], list(np.array(ks, dtype=object)[order])
        self.init_f = conv(self.init); self.fin_f = conv(self.fin)
        self.bg_f = {k: conv(v) for k, v in self.bg.items()}
        self.bg_fin_f = {k: conv(v) for k, v in self.bg_fin.items()}
        self.vocab_f = (np.arange(len(self.vocab)), self.base_p.copy(), list(self.vocab))
        # 1-edit neighbours: exact Damerau-free Levenshtein<=1 relation, via
        # (a) substitution/identity buckets keyed by (length, position, word with that char wildcarded)
        # (b) insertion/deletion: word w linked to the word obtained by deleting one of its chars.
        buckets = collections.defaultdict(list)
        for i, w in enumerate(self.all_words):
            for q in range(len(w)):
                buckets[(len(w), q, w[:q] + "*" + w[q+1:])].append(i)
        nb = [set([i]) for i in range(len(self.all_words))]
        for key, ids in buckets.items():
            if len(ids) < 2:
                continue
            for i in ids:
                nb[i].update(ids)
        pos_of = {w: i for i, w in enumerate(self.all_words)}
        for i, w in enumerate(self.all_words):
            for q in range(len(w)):
                j = pos_of.get(w[:q] + w[q+1:])
                if j is not None:
                    nb[i].add(j); nb[j].add(i)
        self.neigh = [np.array(sorted(x), dtype=int) for x in nb]
        self.n_all = len(self.all_words)

def draw_fast(arr, ft, counts, boost, rng, banned=None):
    ids, ps, ks = arr
    if boost > 0:
        w = ps * (1.0 + boost * counts[ids])
    else:
        w = ps
    if banned is not None:
        m = ~banned[ids]
        w2 = w * m
        if w2.sum() > 0:
            w = w2
    s = w.sum()
    c = np.cumsum(w)
    u = rng.random() * s
    j = int(np.searchsorted(c, u, side="right"))
    if j >= len(ks):
        j = len(ks) - 1
    return int(ids[j]), ks[j]

def generate(real_paras, rng, boost=0.0, echo_p=0.0, echo_mut=0.55, cap_adjacent=False):
    ft = get_tables(real_paras)
    out = []
    for lines in real_paras:
        counts = np.zeros(ft.n_all)
        pl = []
        for ln in lines:
            L = len(ln)
            if L == 0:
                pl.append([]); continue
            g = []; gid = []
            wid, w = draw_fast(ft.init_f, ft, counts, boost, rng)
            g.append(w); gid.append(wid); counts[wid] += 1
            for pos in range(1, L):
                prev = g[-1]
                last = (pos == L - 1 and L >= 3)
                if last and prev in ft.bg_fin_f:
                    arr = ft.bg_fin_f[prev]
                elif last:
                    arr = ft.fin_f
                elif prev in ft.bg_f:
                    arr = ft.bg_f[prev]
                else:
                    arr = ft.vocab_f
                banned = None
                if cap_adjacent:
                    banned = np.zeros(ft.n_all, dtype=bool)
                    for r in gid[max(0, pos - 3):pos]:
                        banned[ft.neigh[r]] = True
                if (not last) and echo_p > 0 and rng.random() < echo_p:
                    src = g[rng.integers(max(0, pos - 3), pos)]
                    w = mutate_word(src, ft.char_pool, rng) if rng.random() < echo_mut else src
                    wid = ft.idx.get(w)
                    if wid is None:
                        wid = ft.n_all; ft.n_all += 1
                        counts = np.append(counts, 0.0)
                        ft.idx[w] = wid
                        ft.all_words.append(w)
                        ft.neigh.append(np.array([j for j, x in enumerate(ft.all_words) if levenshtein_le1(w, x)], dtype=int))
                        for j, x in enumerate(ft.all_words[:-1]):
                            if levenshtein_le1(w, x) and wid not in ft.neigh[j]:
                                ft.neigh[j] = np.append(ft.neigh[j], wid)
                else:
                    wid, w = draw_fast(arr, ft, counts, boost, rng, banned)
                g.append(w); gid.append(wid); counts[wid] += 1
            pl.append(g)
        out.append(pl)
    return out

# Hyper-parameters (set by tune() on training leaves)
HP = dict(boost9=None, boost10=None, echo10=None)

def make_models():
    return [
        ("M8_LineResetBigramEdge", lambda rp, rng: generate(rp, rng, boost=0.0)),
        ("M9_LineResetBigramEdgePool", lambda rp, rng: generate(rp, rng, boost=HP["boost9"])),
        ("M10_FullMessageFreeHybrid", lambda rp, rng: generate(rp, rng, boost=HP["boost10"], echo_p=HP["echo10"], cap_adjacent=True)),
    ]

def real_struct(paras):
    rl = [[ln["words"] for ln in p["lines"] if ln["words"]] for p in paras]
    keep = [i for i, pl in enumerate(rl) if pl]
    return [rl[i] for i in keep], [paras[i]["leaf"] for i in keep]

def score_model(fn, real_lines, real_leaves, real_m, real_sd, rng, n_reps=N_REPS):
    rep_vals = {c: [] for c in T.CONSTRAINTS}
    for _ in range(n_reps):
        syn = fn(real_lines, rng)
        sm = T.evaluate_battery(syn, real_leaves, rng)
        for c in T.CONSTRAINTS:
            rep_vals[c].append(sm[c])
    means = {c: float(np.mean(rep_vals[c])) for c in T.CONSTRAINTS}
    sds = {c: float(np.std(rep_vals[c], ddof=1)) for c in T.CONSTRAINTS}
    scores = {}; z_list = []; n_pass = n_part = n_fail = 0; killers = []; partials = []
    for c in T.CONSTRAINTS:
        floor = 0.05 if c == "C2_R47_beta_break" else (5.0 if c == "C1_R47_inline_MI" else max(0.05 * abs(real_m[c]), 0.005))
        denom = max(math.sqrt(real_sd[c]**2 + sds[c]**2), floor)
        z = abs(means[c] - real_m[c]) / denom
        z_list.append(min(z, 25.0))
        if z <= 2.0: grade = "PASS"; n_pass += 1
        elif z <= 5.0: grade = "PARTIAL"; n_part += 1; partials.append(c)
        else: grade = "FAIL"; n_fail += 1; killers.append(c)
        scores[c] = dict(mean=round(means[c], 4), sd=round(sds[c], 4), z=round(z, 2), grade=grade)
    return dict(n_pass=n_pass, n_partial=n_part, n_fail=n_fail,
                rmse_z=round(float(np.sqrt(np.mean(np.array(z_list)**2))), 2),
                killers=killers, partials=partials, metrics=scores)

def real_and_boot(real_lines, real_leaves, rng):
    real_m = T.evaluate_battery(real_lines, real_leaves, rng)
    leaves_uniq = sorted(set(real_leaves))
    by_leaf = collections.defaultdict(list)
    for pl, lf in zip(real_lines, real_leaves):
        by_leaf[lf].append(pl)
    boot_vals = {c: [] for c in T.CONSTRAINTS}
    for _ in range(T.N_BOOT):
        drawn = rng.choice(leaves_uniq, size=len(leaves_uniq), replace=True)
        b_lines, b_leaves = [], []
        for idx, lf in enumerate(drawn):
            for pl in by_leaf[lf]:
                b_lines.append(pl); b_leaves.append(f"{lf}_{idx}")
        bm = T.evaluate_battery(b_lines, b_leaves, rng)
        for c in T.CONSTRAINTS:
            boot_vals[c].append(bm[c])
    real_sd = {c: float(np.std(boot_vals[c], ddof=1)) for c in T.CONSTRAINTS}
    return real_m, real_sd

def tune(train_paras, label):
    """Grid search on TRAIN leaves only. Objective: minimise FAIL count, then PARTIAL count, then RMSE z."""
    rng = np.random.default_rng(SEED + 7)
    rl, lf = real_struct(train_paras)
    rm, rsd = real_and_boot(rl, lf, rng)
    log = []
    best9 = None
    for b in [0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0]:
        s = score_model(lambda rp, r, b=b: generate(rp, r, boost=b), rl, lf, rm, rsd, rng, n_reps=4)
        log.append(dict(model="M9", boost=b, n_fail=s["n_fail"], n_partial=s["n_partial"], rmse_z=s["rmse_z"],
                        C10=s["metrics"]["C10_para_burst"]["mean"], C9=s["metrics"]["C9_local_echo"]["mean"], C6=s["metrics"]["C6_ttr"]["mean"]))
        key = (s["n_fail"], s["n_partial"], s["rmse_z"])
        if best9 is None or key < best9[0]: best9 = (key, b)
    best10 = None
    for b in [0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0]:
        for e in [0.0, 0.02, 0.04, 0.06, 0.08]:
            s = score_model(lambda rp, r, b=b, e=e: generate(rp, r, boost=b, echo_p=e, cap_adjacent=True), rl, lf, rm, rsd, rng, n_reps=4)
            log.append(dict(model="M10", boost=b, echo_p=e, n_fail=s["n_fail"], n_partial=s["n_partial"], rmse_z=s["rmse_z"],
                            C10=s["metrics"]["C10_para_burst"]["mean"], C9=s["metrics"]["C9_local_echo"]["mean"], C6=s["metrics"]["C6_ttr"]["mean"]))
            key = (s["n_fail"], s["n_partial"], s["rmse_z"])
            if best10 is None or key < best10[0]: best10 = (key, b, e)
    return dict(corpus=label, best_M9_boost=best9[1], best_M10_boost=best10[1], best_M10_echo_p=best10[2], grid=log,
                train_real={c: round(rm[c], 4) for c in T.CONSTRAINTS})

def eval_set(label, paras, rng, include_m7=True):
    rl, lf = real_struct(paras)
    rm, rsd = real_and_boot(rl, lf, rng)
    models = []
    fns = make_models()
    if include_m7:
        fns = [("M7_LineResetHybrid(ref)", T.fit_and_sample_M7_linereset_hybrid)] + fns
    for mname, mfn in fns:
        s = score_model(mfn, rl, lf, rm, rsd, rng)
        s["model"] = mname
        models.append(s)
    return dict(corpus=label, n_paras=len(rl), n_words=sum(len(ln) for pl in rl for ln in pl),
                real={c: dict(val=round(rm[c], 4), boot_sd=round(rsd[c], 4)) for c in T.CONSTRAINTS}, models=models)

def main():
    t0 = time.time()
    paras = load_paragraphs(drop_uncertain=True, require_complete=True)
    out = dict(experiment="exp9b_stress_test", seed=SEED, n_reps=N_REPS, n_boot=T.N_BOOT,
               grading="z<=2 PASS, 2<z<=5 PARTIAL, z>5 FAIL (identical to exp9)", hp={}, evals=[])
    for L in ["B", "A"]:
        cp = [p for p in paras if p["L"] == L]
        train, test, test_leaves = split_by_leaf(cp, seed=42, test_frac=0.5)
        tn = tune(train, f"Currier_{L}")
        HP["boost9"] = tn["best_M9_boost"]; HP["boost10"] = tn["best_M10_boost"]; HP["echo10"] = tn["best_M10_echo_p"]
        out["hp"][f"Currier_{L}"] = tn
        print(f"[{L}] tuned: M9 boost={HP['boost9']} M10 boost={HP['boost10']} echo={HP['echo10']}", flush=True)
        rng = np.random.default_rng(SEED)
        out["evals"].append(dict(split="full", **eval_set(f"Currier_{L}", cp, rng)))
        rng = np.random.default_rng(SEED + 1)
        out["evals"].append(dict(split="heldout_leaves", test_leaves=test_leaves, **eval_set(f"Currier_{L}", test, rng)))
        rng = np.random.default_rng(SEED + 2)
        out["evals"].append(dict(split="train_leaves", **eval_set(f"Currier_{L}", train, rng)))
    out["elapsed_sec"] = round(time.time() - t0, 2)
    with open(os.path.join(os.environ.get("VOYNICH_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")), "exp9b_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    for ev in out["evals"]:
        print(f"\n=== {ev['corpus']} [{ev['split']}] {ev['n_paras']} paras {ev['n_words']} words ===")
        print("REAL:", {c: ev["real"][c]["val"] for c in T.CONSTRAINTS})
        for m in ev["models"]:
            print(f"  {m['model']:<28} P={m['n_pass']} PT={m['n_partial']} F={m['n_fail']} rmse={m['rmse_z']} kill={m['killers']} part={m['partials']}")
            print("     ", {c: (v["mean"], v["z"], v["grade"][0]) for c, v in m["metrics"].items()})
    print("elapsed", out["elapsed_sec"])

if __name__ == "__main__":
    main()
