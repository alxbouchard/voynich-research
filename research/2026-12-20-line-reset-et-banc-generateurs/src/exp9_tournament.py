import os
#!/usr/bin/env python3
"""Experiment #9: Inverse Generative-Model Tournament on ZL3b.
Evaluates 7 calibrated generative mechanisms against real Currier B and Currier A
across a 10-constraint battery grounded in R47 (VERIFIED_FINDING), R3/R5,
and Exp #1/#2 burstiness findings.
"""
import json, math, collections, time
import numpy as np
from common import load_paragraphs, mutate_word

SEED = 42
N_REPS = 10
N_BOOT = 30

# ---------- Constraint Battery (10 metrics) ----------

def levenshtein_le1(a, b):
    """Fast check whether Levenshtein edit distance(a, b) <= 1."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = 0
        for ca, cb in zip(a, b):
            if ca != cb:
                diff += 1
                if diff > 1:
                    return False
        return True
    # Ensure a is shorter
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    i = j = diff = 0
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1; j += 1
        else:
            diff += 1
            if diff > 1:
                return False
            j += 1
    return True

def jsd_bits(c1, c2):
    """Jensen-Shannon divergence in bits between two Counters."""
    keys = set(c1.keys()) | set(c2.keys())
    if not keys:
        return 0.0
    s1 = sum(c1.values()) or 1
    s2 = sum(c2.values()) or 1
    js = 0.0
    for k in keys:
        p = c1[k] / s1
        q = c2[k] / s2
        m = 0.5 * (p + q)
        if p > 0:
            js += 0.5 * p * math.log2(p / m)
        if q > 0:
            js += 0.5 * q * math.log2(q / m)
    return js

def compute_r47_metrics(paras_lines, para_leaves):
    """5-fold leaf-grouped CV for R47:
    C1: in-line final->initial predictive gain T_MID (mnats/join)
    C2: cross-line reset ratio beta_BREAK = T_BREAK / T_MID
    """
    leaves = sorted(set(para_leaves))
    if len(leaves) < 5:
        fold_map = {lf: i % max(1, len(leaves)) for i, lf in enumerate(leaves)}
        n_folds = max(1, len(leaves))
    else:
        fold_map = {lf: i % 5 for i, lf in enumerate(leaves)}
        n_folds = 5

    # Extract MID joins (within line) and BREAK joins (last word of line k -> first word of line k+1 in same para)
    mid_by_fold = [[] for _ in range(n_folds)]
    brk_by_fold = [[] for _ in range(n_folds)]
    for lines, lf in zip(paras_lines, para_leaves):
        f = fold_map[lf]
        for idx, ln in enumerate(lines):
            if len(ln) >= 2:
                for i in range(len(ln) - 1):
                    mid_by_fold[f].append((ln[i][-1], ln[i+1][0]))
            if idx + 1 < len(lines) and len(ln) >= 1 and len(lines[idx+1]) >= 1:
                brk_by_fold[f].append((ln[-1][-1], lines[idx+1][0][0]))

    alpha = 0.5  # Laplace smoothing
    all_init = set(b for fl in mid_by_fold for _, b in fl) | set(b for fl in brk_by_fold for _, b in fl)
    V = max(1, len(all_init))

    mid_gains = []
    brk_gains = []
    for f in range(n_folds):
        # Train ONLY on in-line joins from other folds (exact R47 protocol)
        tr_joint = collections.Counter()
        tr_prev = collections.Counter()
        tr_next = collections.Counter()
        tr_tot = 0
        for g in range(n_folds):
            if g == f and n_folds > 1:
                continue
            for a, b in mid_by_fold[g]:
                tr_joint[(a, b)] += 1
                tr_prev[a] += 1
                tr_next[b] += 1
                tr_tot += 1
        if tr_tot == 0:
            continue
        # Exact R47 marginal-corrected excess log-likelihood (subtracting independent-pairing baseline)
        def excess_ll(pairs):
            if not pairs:
                return []
            a_cnt = collections.Counter(a for a, _ in pairs)
            b_cnt = collections.Counter(b for _, b in pairs)
            n_p = len(pairs)
            # Expected log P_cond(b|a) under independent pairing of observed a and b marginals
            exp_ll = 0.0
            for a, ca in a_cnt.items():
                denom = tr_prev[a] + alpha * V
                pa = ca / n_p
                for b, cb in b_cnt.items():
                    p_cond = (tr_joint[(a, b)] + alpha) / denom
                    exp_ll += pa * (cb / n_p) * math.log(p_cond)
            return [math.log((tr_joint[(a, b)] + alpha) / (tr_prev[a] + alpha * V)) - exp_ll for a, b in pairs]
        mid_gains.extend(excess_ll(mid_by_fold[f]))
        brk_gains.extend(excess_ll(brk_by_fold[f]))

    t_mid = 1000.0 * float(np.mean(mid_gains)) if mid_gains else 0.0
    t_brk = 1000.0 * float(np.mean(brk_gains)) if brk_gains else 0.0
    beta = t_brk / t_mid if abs(t_mid) > 5.0 else (0.0 if abs(t_brk) < 5.0 else 1.0)
    return t_mid, beta

def evaluate_battery(paras_lines, para_leaves, rng):
    """Compute all 10 constraints on a corpus represented as list of paragraphs,
    each paragraph = list of lines, each line = list of words."""
    all_words = [w for lines in paras_lines for ln in lines for w in ln]
    N = len(all_words)
    if N == 0:
        return {}
    cnt = collections.Counter(all_words)
    V = len(cnt)

    # C1 & C2: R47 in-line MI and cross-line beta_BREAK
    c1_mid, c2_beta = compute_r47_metrics(paras_lines, para_leaves)

    # C3: Character conditional entropy h2 = H(c_t | c_{t-1}) within words (^...$)
    c_prev = collections.Counter()
    c_pair = collections.Counter()
    for w in all_words:
        s = "^" + w + "$"
        for i in range(len(s) - 1):
            c_prev[s[i]] += 1
            c_pair[(s[i], s[i+1])] += 1
    tot_pairs = sum(c_pair.values())
    h2 = 0.0
    for (a, b), c in c_pair.items():
        p_ab = c / tot_pairs
        p_b_given_a = c / c_prev[a]
        h2 -= p_ab * math.log2(p_b_given_a)

    # C4: Word-length CV = std(len) / mean(len)
    lens = np.array([len(w) for w in all_words], dtype=float)
    c4_cv = float(lens.std() / max(lens.mean(), 1e-6))

    # C5: Zipf slope (log-log OLS on ranks 1..min(500, V))
    freqs = np.array([c for _, c in cnt.most_common(500)], dtype=float)
    ranks = np.arange(1, len(freqs) + 1, dtype=float)
    if len(freqs) >= 10:
        lr = np.log(ranks)
        lf = np.log(freqs)
        slope = -float(np.polyfit(lr, lf, 1)[0])
    else:
        slope = 0.0

    # C6: Type-Token Ratio V / N
    c6_ttr = V / N

    # C7: Character positional locking = 1 - weighted H(start/mid/end | char) / log2(3)
    pos_counts = collections.defaultdict(lambda: [0, 0, 0])
    char_tot = collections.Counter()
    for w in all_words:
        Lw = len(w)
        if Lw == 1:
            pos_counts[w[0]][0] += 1
            char_tot[w[0]] += 1
        elif Lw == 2:
            pos_counts[w[0]][0] += 1; char_tot[w[0]] += 1
            pos_counts[w[1]][2] += 1; char_tot[w[1]] += 1
        else:
            pos_counts[w[0]][0] += 1; char_tot[w[0]] += 1
            for ch in w[1:-1]:
                pos_counts[ch][1] += 1; char_tot[ch] += 1
            pos_counts[w[-1]][2] += 1; char_tot[w[-1]] += 1
    tot_ch = sum(char_tot.values()) or 1
    weighted_h = 0.0
    for ch, tot in char_tot.items():
        h_ch = 0.0
        for pc in pos_counts[ch]:
            if pc > 0:
                p = pc / tot
                h_ch -= p * math.log2(p)
        weighted_h += (tot / tot_ch) * h_ch
    c7_slot = 1.0 - weighted_h / math.log2(3.0)

    # C8: Line-edge specialization: JSD(line-initial char vs interior) + JSD(line-final char vs interior)
    init_edge, init_mid = collections.Counter(), collections.Counter()
    fin_edge, fin_mid = collections.Counter(), collections.Counter()
    for lines in paras_lines:
        for ln in lines:
            if len(ln) < 3:
                continue
            init_edge[ln[0][0]] += 1
            fin_edge[ln[-1][-1]] += 1
            for w in ln[1:-1]:
                init_mid[w[0]] += 1
                fin_mid[w[-1]] += 1
    c8_edge = jsd_bits(init_edge, init_mid) + jsd_bits(fin_edge, fin_mid)

    # C9: Within-line local near-copy echo (lag 1..3, exact or 1-edit), excess over shuffled baseline
    echo_hits = echo_tot = 0
    for lines in paras_lines:
        for ln in lines:
            Lln = len(ln)
            for i in range(Lln):
                for d in (1, 2, 3):
                    if i + d < Lln:
                        echo_tot += 1
                        if levenshtein_le1(ln[i], ln[i+d]):
                            echo_hits += 1
    obs_echo = echo_hits / echo_tot if echo_tot > 0 else 0.0
    # Baseline random-pair 1-edit rate (sample 3000 random pairs)
    idx1 = rng.integers(0, N, size=3000)
    idx2 = rng.integers(0, N, size=3000)
    base_echo = float(np.mean([levenshtein_le1(all_words[i], all_words[j]) for i, j in zip(idx1, idx2)]))
    c9_echo = obs_echo - base_echo

    # C10: Paragraph-level word burstiness (top-50 Fano factor ratio vs fixed-margin shuffle)
    top50 = [w for w, _ in cnt.most_common(50)]
    w2i = {w: i for i, w in enumerate(top50)}
    para_words = [[w for ln in lines for w in ln] for lines in paras_lines]
    mat = np.zeros((len(para_words), len(top50)), dtype=float)
    for r, pw in enumerate(para_words):
        for w in pw:
            j = w2i.get(w)
            if j is not None:
                mat[r, j] += 1
    means = mat.mean(axis=0)
    vars_ = mat.var(axis=0, ddof=1) if len(para_words) > 1 else np.zeros_like(means)
    fano_obs = float(np.mean(vars_ / np.maximum(means, 1e-6)))
    # Fixed-margin shuffle baseline (5 quick shuffles)
    flat = [w for pw in para_words for w in pw]
    fano_shufs = []
    for _ in range(5):
        perm = rng.permutation(len(flat))
        smat = np.zeros_like(mat)
        pos = 0
        for r, pw in enumerate(para_words):
            Lp = len(pw)
            for idx in perm[pos:pos+Lp]:
                j = w2i.get(flat[idx])
                if j is not None:
                    smat[r, j] += 1
            pos += Lp
        sm = smat.mean(axis=0)
        sv = smat.var(axis=0, ddof=1) if len(para_words) > 1 else np.zeros_like(sm)
        fano_shufs.append(float(np.mean(sv / np.maximum(sm, 1e-6))))
    c10_burst = fano_obs / max(float(np.mean(fano_shufs)), 1e-6)

    return dict(
        C1_R47_inline_MI=c1_mid,
        C2_R47_beta_break=c2_beta,
        C3_char_h2=h2,
        C4_word_len_cv=c4_cv,
        C5_zipf_slope=slope,
        C6_ttr=c6_ttr,
        C7_slot_rigidity=c7_slot,
        C8_line_edge_JSD=c8_edge,
        C9_local_echo=c9_echo,
        C10_para_burst=c10_burst,
    )

# ---------- 7 Calibrated Generative Mechanisms ----------

def pack_into_structure(flat_words, template_paras_lines):
    """Pack flat word stream into exact same paragraph/line-length structure."""
    out = []
    pos = 0
    for lines in template_paras_lines:
        pl = []
        for ln in lines:
            Lln = len(ln)
            pl.append(flat_words[pos:pos+Lln])
            pos += Lln
        out.append(pl)
    return out

def fit_and_sample_M1_char_markov3(real_paras, rng):
    """M1: Continuous 3-gram character Markov across spaces (continuous across line breaks)."""
    trans = collections.defaultdict(collections.Counter)
    for lines in real_paras:
        stream = " ".join(w for ln in lines for w in ln)
        s = "  " + stream + " "
        for i in range(len(s) - 2):
            trans[s[i:i+2]][s[i+2]] += 1
    t_arr = {}
    for k, c in trans.items():
        ks = list(c.keys())
        ps = np.array([c[x] for x in ks], dtype=float)
        ps /= ps.sum()
        t_arr[k] = (ks, ps)
    total_needed = sum(len(ln) for lines in real_paras for ln in lines)
    words = []
    ctx = "  "
    cur = []
    while len(words) < total_needed:
        if ctx in t_arr:
            ks, ps = t_arr[ctx]
            ch = ks[rng.choice(len(ks), p=ps)]
        else:
            ch = " "
        if ch == " ":
            if cur:
                words.append("".join(cur))
                cur = []
        else:
            if len(cur) < 15:
                cur.append(ch)
        ctx = ctx[1] + ch
    return pack_into_structure(words, real_paras)

def fit_and_sample_M2_word_markov2(real_paras, rng):
    """M2: Continuous word-level bigram Markov across line breaks."""
    trans = collections.defaultdict(collections.Counter)
    uni = collections.Counter()
    for lines in real_paras:
        pw = [w for ln in lines for w in ln]
        for i, w in enumerate(pw):
            uni[w] += 1
            if i > 0:
                trans[pw[i-1]][w] += 1
    uni_w = list(uni.keys())
    uni_p = np.array([uni[w] for w in uni_w], dtype=float); uni_p /= uni_p.sum()
    t_arr = {}
    for k, c in trans.items():
        ws = list(c.keys())
        ps = np.array([c[x] for x in ws], dtype=float); ps /= ps.sum()
        t_arr[k] = (ws, ps)
    out = []
    for lines in real_paras:
        n_p = sum(len(ln) for ln in lines)
        pw = []
        prev = None
        for _ in range(n_p):
            if prev in t_arr:
                ws, ps = t_arr[prev]
                w = ws[rng.choice(len(ws), p=ps)]
            else:
                w = uni_w[rng.choice(len(uni_w), p=uni_p)]
            pw.append(w)
            prev = w
        # pack into lines
        pl = []
        pos = 0
        for ln in lines:
            pl.append(pw[pos:pos+len(ln)])
            pos += len(ln)
        out.append(pl)
    return out

def fit_and_sample_M3_timm_schinner(real_paras, rng):
    """M3: Timm-Schinner copy-and-mutate (W=25, continuous across line breaks)."""
    all_w = [w for lines in real_paras for ln in lines for w in ln]
    cnt = collections.Counter(all_w)
    vw = list(cnt.keys())
    vp = np.array([cnt[w] for w in vw], dtype=float); vp /= vp.sum()
    char_pool = list("".join(w for w, c in cnt.most_common(120) for _ in range(min(c, 5))))
    out = []
    for lines in real_paras:
        n_p = sum(len(ln) for ln in lines)
        pw = []
        for _ in range(n_p):
            if len(pw) >= 2 and rng.random() < 0.40:
                lo = max(0, len(pw) - 25)
                src = pw[rng.integers(lo, len(pw))]
                w = mutate_word(src, char_pool, rng) if rng.random() < 0.50 else src
            else:
                w = vw[rng.choice(len(vw), p=vp)]
            pw.append(w)
        pl = []
        pos = 0
        for ln in lines:
            pl.append(pw[pos:pos+len(ln)])
            pos += len(ln)
        out.append(pl)
    return out

def decompose_slot(w):
    """Simple empirical 3-slot (prefix, core, suffix) split of an EVA word."""
    Lw = len(w)
    if Lw <= 2:
        return ("", w, "")
    p_len = 2 if w[:2] in ("qo", "ch", "sh", "ot", "ok", "ct", "ck", "cp", "cf") else 1
    s_len = 2 if w[-2:] in ("dy", "ey", "in", "ar", "or", "al", "ol", "am", "hy") else 1
    if p_len + s_len >= Lw:
        return (w[:1], w[1:-1], w[-1:])
    return (w[:p_len], w[p_len:Lw-s_len], w[Lw-s_len:])

def fit_and_sample_M4_rigid_slot(real_paras, rng):
    """M4: Rigid Prefix-Core-Suffix Slot Grammar / Cardan table (independent draws)."""
    all_w = [w for lines in real_paras for ln in lines for w in ln]
    pref_c, core_c, suff_c = collections.Counter(), collections.Counter(), collections.Counter()
    for w in all_w:
        p, c, s = decompose_slot(w)
        pref_c[p] += 1; core_c[c] += 1; suff_c[s] += 1
    def to_arr(c):
        ks = list(c.keys())
        ps = np.array([c[k] for k in ks], dtype=float); ps /= ps.sum()
        return ks, ps
    pk, pp = to_arr(pref_c)
    ck, cp = to_arr(core_c)
    sk, sp = to_arr(suff_c)
    total_needed = len(all_w)
    ps_draw = rng.choice(len(pk), size=total_needed, p=pp)
    cs_draw = rng.choice(len(ck), size=total_needed, p=cp)
    ss_draw = rng.choice(len(sk), size=total_needed, p=sp)
    words = [pk[i] + ck[j] + sk[k] for i, j, k in zip(ps_draw, cs_draw, ss_draw)]
    return pack_into_structure(words, real_paras)

def fit_and_sample_M5_homophonic_zipf(real_paras, rng):
    """M5: Homophonic / Syllabary substitution of topic-bursty natural-language-like Zipfian text.
    Generates latent Zipfian words with Dirichlet paragraph topics + bigram syntax,
    maps each latent word to 1..3 EVA codewords (homophones) from real vocabulary, continuous across lines."""
    all_w = [w for lines in real_paras for ln in lines for w in ln]
    cnt = collections.Counter(all_w)
    eva_vocab = [w for w, _ in cnt.most_common()]
    # Build K_lat = len(eva_vocab)//2 latent words, each mapped to 1..3 EVA homophones
    K_lat = max(200, len(eva_vocab) // 2)
    homophones = [[] for _ in range(K_lat)]
    for idx, w in enumerate(eva_vocab):
        homophones[idx % K_lat].append(w)
    # Zipfian base weights over latent words (alpha ~ 1.05)
    ranks = np.arange(1, K_lat + 1, dtype=float)
    base_p = ranks ** (-1.05)
    base_p /= base_p.sum()
    # Sparse syntactic bigram preference among top 80 function words
    func_next = [rng.choice(K_lat, size=15, p=base_p) for _ in range(80)]
    out = []
    for lines in real_paras:
        # Paragraph topic boost (Dirichlet-like sparse boost on 25 latent words)
        topic_ids = rng.choice(K_lat, size=25, replace=False, p=base_p)
        p_para = base_p.copy()
        p_para[topic_ids] *= 4.0
        p_para /= p_para.sum()
        n_p = sum(len(ln) for ln in lines)
        pw = []
        prev_lat = -1
        for _ in range(n_p):
            if 0 <= prev_lat < 80 and rng.random() < 0.30:
                lat = int(func_next[prev_lat][rng.integers(0, 15)])
            else:
                lat = int(rng.choice(K_lat, p=p_para))
            hs = homophones[lat]
            w = hs[rng.integers(0, len(hs))]
            pw.append(w)
            prev_lat = lat
        pl = []
        pos = 0
        for ln in lines:
            pl.append(pw[pos:pos+len(ln)])
            pos += len(ln)
        out.append(pl)
    return out

def fit_and_sample_M6_shorthand_abbrev(real_paras, rng):
    """M6: Medieval shorthand / abbreviation-compressed structured text.
    Generates latent stem+affix clauses with paragraph topics; compresses frequent stems
    via deterministic prefix/suffix abbreviation into EVA-like slot forms, continuous across lines."""
    all_w = [w for lines in real_paras for ln in lines for w in ln]
    pref_c, core_c, suff_c = collections.Counter(), collections.Counter(), collections.Counter()
    for w in all_w:
        p, c, s = decompose_slot(w)
        pref_c[p] += 1; core_c[c] += 1; suff_c[s] += 1
    prefs = [k for k, _ in pref_c.most_common(25)]
    cores = [k for k, _ in core_c.most_common(400)]
    suffs = [k for k, _ in suff_c.most_common(25)]
    # Stem->preferred prefix/suffix (shorthand deterministic abbreviation rules)
    stem_pref = [prefs[rng.integers(0, min(8, len(prefs)))] for _ in cores]
    stem_suff = [suffs[rng.integers(0, min(8, len(suffs)))] for _ in cores]
    ranks = np.arange(1, len(cores) + 1, dtype=float)
    base_p = ranks ** (-1.0)
    base_p /= base_p.sum()
    out = []
    for lines in real_paras:
        t_ids = rng.choice(len(cores), size=18, replace=False, p=base_p)
        p_para = base_p.copy(); p_para[t_ids] *= 4.5; p_para /= p_para.sum()
        n_p = sum(len(ln) for ln in lines)
        pw = []
        for _ in range(n_p):
            sid = int(rng.choice(len(cores), p=p_para))
            p = stem_pref[sid] if rng.random() < 0.70 else prefs[rng.integers(0, len(prefs))]
            s = stem_suff[sid] if rng.random() < 0.70 else suffs[rng.integers(0, len(suffs))]
            w = p + cores[sid] + s
            pw.append(w)
        pl = []
        pos = 0
        for ln in lines:
            pl.append(pw[pos:pos+len(ln)])
            pos += len(ln)
        out.append(pl)
    return out

def fit_and_sample_M7_linereset_hybrid(real_paras, rng):
    """M7: Line-Resetting Copy-Mutate + Edge-Specialized + Paragraph-Bursty Hybrid.
    Message-free hybrid that explicitly includes:
    (a) paragraph-level topic burstiness (Dirichlet boost on 30 words),
    (b) line-initial and line-final position-specific word pools,
    (c) within-line final->initial char-conditioned word selection (resets at every line break!),
    (d) within-line copy-and-mutate echo (lag 1..3)."""
    all_w = [w for lines in real_paras for ln in lines for w in ln]
    cnt = collections.Counter(all_w)
    vocab = [w for w, _ in cnt.most_common()]
    base_p = np.array([cnt[w] for w in vocab], dtype=float); base_p /= base_p.sum()
    char_pool = list("".join(w for w, c in cnt.most_common(120) for _ in range(min(c, 5))))

    # Position-specific pools
    init_c, fin_c = collections.Counter(), collections.Counter()
    # Final-char -> next initial-char transition (learned strictly in-line)
    fi_trans = collections.defaultdict(collections.Counter)
    words_by_init = collections.defaultdict(list)
    for w in vocab:
        words_by_init[w[0]].append(w)
    w_by_init_probs = {}
    for ch, ws in words_by_init.items():
        ps = np.array([cnt[w] for w in ws], dtype=float); ps /= ps.sum()
        w_by_init_probs[ch] = (ws, ps)

    for lines in real_paras:
        for ln in lines:
            if not ln: continue
            init_c[ln[0]] += 1
            fin_c[ln[-1]] += 1
            for i in range(len(ln) - 1):
                fi_trans[ln[i][-1]][ln[i+1][0]] += 1

    def to_arr(c):
        ks = list(c.keys())
        ps = np.array([c[k] for k in ks], dtype=float); ps /= ps.sum()
        return ks, ps
    init_w, init_p = to_arr(init_c)
    fin_w, fin_p = to_arr(fin_c)
    fi_arr = {a: to_arr(c) for a, c in fi_trans.items()}

    out = []
    for lines in real_paras:
        # Paragraph-local bursty pool
        t_ids = rng.choice(len(vocab), size=min(30, len(vocab)), replace=False, p=base_p)
        p_para = base_p.copy(); p_para[t_ids] *= 5.0; p_para /= p_para.sum()
        pl = []
        for ln in lines:
            Lln = len(ln)
            if Lln == 0:
                pl.append([]); continue
            gen_ln = []
            # Reset at line start! Draw line-initial from init pool
            gen_ln.append(init_w[rng.choice(len(init_w), p=init_p)])
            for pos in range(1, Lln):
                if pos == Lln - 1 and Lln >= 3:
                    # Line-final specialized pool (still conditioned loosely on prev final)
                    w = fin_w[rng.choice(len(fin_w), p=fin_p)]
                elif pos >= 1 and rng.random() < 0.14:
                    # Within-line local echo (lag 1..3)
                    lo = max(0, pos - 3)
                    src = gen_ln[rng.integers(lo, pos)]
                    w = mutate_word(src, char_pool, rng) if rng.random() < 0.55 else src
                else:
                    # Final->initial conditioned draw (within line ONLY!)
                    prev_fin = gen_ln[-1][-1]
                    if prev_fin in fi_arr and rng.random() < 0.85:
                        chs, cps = fi_arr[prev_fin]
                        next_init = chs[rng.choice(len(chs), p=cps)]
                        if next_init in w_by_init_probs and rng.random() < 0.75:
                            ws, ps = w_by_init_probs[next_init]
                            w = ws[rng.choice(len(ws), p=ps)]
                        else:
                            w = vocab[rng.choice(len(vocab), p=p_para)]
                    else:
                        w = vocab[rng.choice(len(vocab), p=p_para)]
                gen_ln.append(w)
            pl.append(gen_ln)
        out.append(pl)
    return out

MODELS = [
    ("M1_CharMarkov3",    fit_and_sample_M1_char_markov3),
    ("M2_WordMarkov2",    fit_and_sample_M2_word_markov2),
    ("M3_TimmSchinner",   fit_and_sample_M3_timm_schinner),
    ("M4_RigidSlot",      fit_and_sample_M4_rigid_slot),
    ("M5_HomophonicZipf", fit_and_sample_M5_homophonic_zipf),
    ("M6_ShorthandAbbrev",fit_and_sample_M6_shorthand_abbrev),
    ("M7_LineResetHybrid",fit_and_sample_M7_linereset_hybrid),
]

CONSTRAINTS = [
    "C1_R47_inline_MI",
    "C2_R47_beta_break",
    "C3_char_h2",
    "C4_word_len_cv",
    "C5_zipf_slope",
    "C6_ttr",
    "C7_slot_rigidity",
    "C8_line_edge_JSD",
    "C9_local_echo",
    "C10_para_burst",
]

def run_corpus(label, paras, rng):
    real_lines = [[ln["words"] for ln in p["lines"] if ln["words"]] for p in paras]
    real_lines = [pl for pl in real_lines if pl]
    real_leaves = [p["leaf"] for p in paras if any(ln["words"] for ln in p["lines"])]

    real_m = evaluate_battery(real_lines, real_leaves, rng)

    # Leaf-block bootstrap SD of real ZL3b (N_BOOT resamples)
    leaves_uniq = sorted(set(real_leaves))
    by_leaf = collections.defaultdict(list)
    for pl, lf in zip(real_lines, real_leaves):
        by_leaf[lf].append(pl)
    boot_vals = {c: [] for c in CONSTRAINTS}
    for _ in range(N_BOOT):
        drawn = rng.choice(leaves_uniq, size=len(leaves_uniq), replace=True)
        b_lines, b_leaves = [], []
        for idx, lf in enumerate(drawn):
            for pl in by_leaf[lf]:
                b_lines.append(pl)
                b_leaves.append(f"{lf}_{idx}")
        bm = evaluate_battery(b_lines, b_leaves, rng)
        for c in CONSTRAINTS:
            boot_vals[c].append(bm[c])
    real_sd = {c: float(np.std(boot_vals[c], ddof=1)) for c in CONSTRAINTS}

    model_results = []
    for mname, mfn in MODELS:
        rep_vals = {c: [] for c in CONSTRAINTS}
        for _ in range(N_REPS):
            syn = mfn(real_lines, rng)
            sm = evaluate_battery(syn, real_leaves, rng)
            for c in CONSTRAINTS:
                rep_vals[c].append(sm[c])
        means = {c: float(np.mean(rep_vals[c])) for c in CONSTRAINTS}
        sds = {c: float(np.std(rep_vals[c], ddof=1)) for c in CONSTRAINTS}
        scores = {}
        z_list = []
        n_pass = n_part = n_fail = 0
        killers = []
        for c in CONSTRAINTS:
            # Scale denominator: combined SD with sensible minimum floor (5% of real or fixed epsilon)
            floor = 0.05 if c == "C2_R47_beta_break" else (5.0 if c == "C1_R47_inline_MI" else max(0.05 * abs(real_m[c]), 0.005))
            denom = max(math.sqrt(real_sd[c]**2 + sds[c]**2), floor)
            z = abs(means[c] - real_m[c]) / denom
            z_list.append(min(z, 25.0))
            if z <= 2.0:
                grade = "PASS"; n_pass += 1
            elif z <= 5.0:
                grade = "PARTIAL"; n_part += 1
            else:
                grade = "FAIL"; n_fail += 1; killers.append(c)
            scores[c] = dict(mean=round(means[c], 4), sd=round(sds[c], 4), z=round(z, 2), grade=grade)
        rmse_z = float(np.sqrt(np.mean(np.array(z_list)**2)))
        r47_ok = (scores["C1_R47_inline_MI"]["grade"] != "FAIL") and (scores["C2_R47_beta_break"]["grade"] != "FAIL")
        model_results.append(dict(
            model=mname,
            n_pass=n_pass, n_partial=n_part, n_fail=n_fail,
            r47_survives=r47_ok,
            rmse_z=round(rmse_z, 2),
            killers=killers,
            metrics=scores,
        ))
    model_results.sort(key=lambda x: (x["n_fail"], x["rmse_z"]))
    return dict(
        corpus=label,
        n_paras=len(real_lines),
        n_words=sum(len(ln) for pl in real_lines for ln in pl),
        real={c: dict(val=round(real_m[c], 4), boot_sd=round(real_sd[c], 4)) for c in CONSTRAINTS},
        models=model_results,
    )

def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    paras = load_paragraphs(drop_uncertain=True, require_complete=True)
    res_B = run_corpus("Currier_B", [p for p in paras if p["L"] == "B"], rng)
    res_A = run_corpus("Currier_A", [p for p in paras if p["L"] == "A"], rng)
    out = dict(experiment="exp9_tournament", seed=SEED, n_reps=N_REPS, n_boot=N_BOOT,
               corpora=[res_B, res_A], elapsed_sec=round(time.time() - t0, 2))
    with open(os.path.join(os.environ.get("VOYNICH_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")), "exp9_results.json"), "w") as f:
        json.dump(out, f, indent=2)

    for corp in out["corpora"]:
        print(f"\n================ {corp['corpus']} ({corp['n_paras']} paras, {corp['n_words']} words) ================")
        print("REAL ZL3b:", {c: f"{corp['real'][c]['val']}±{corp['real'][c]['boot_sd']}" for c in CONSTRAINTS})
        for m in corp["models"]:
            print(f"  {m['model']:<20} | PASS={m['n_pass']:2d} PART={m['n_partial']:2d} FAIL={m['n_fail']:2d} | R47={str(m['r47_survives']):<5} | RMSE_z={m['rmse_z']:5.2f} | Killers={m['killers']}")
    print(f"\nSaved results/exp9_results.json in {out['elapsed_sec']}s")

if __name__ == "__main__":
    main()
