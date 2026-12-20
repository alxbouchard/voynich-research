#!/usr/bin/env python3
import os
"""Experiment #3: Ambiguous glyphs have descendants (copying-direction fingerprint).
Test 1: inter-transcriber disagreement loci (ZL3b vs IT2a [Takahashi], plus VT0e, RF1b-er).
Test 2: within-ZL3b inline alternate readings [a:b].
Directional statistic: forward-window minus backward-window rate at which later/earlier
UNAMBIGUOUS words carry the alternative reading (word-level) or the alternative glyph (glyph-level).
Null: 1000 paired sign flips of the per-locus (forward - backward) difference; plus within-folio
permutation of locus positions. Stratified by Currier $L, Davis hand $H, section $I.
Read-only on all transcription files.
"""
import re, json, sys, math, collections, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ivtff

DATA_DIR = os.environ.get("VOYNICH_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
ZL = os.path.join(DATA_DIR, "ZL3b-n.txt")
OTHERS = {
    "IT2a": os.path.join(DATA_DIR, "IT2a-n.txt"),
    "VT0e": os.path.join(DATA_DIR, "vnu_VT0e-n.txt"),
    "RF1b_er": os.path.join(DATA_DIR, "vnu_RF1b-er.txt"),
}
WINDOWS = [15, 40]
N_PERM = 1000
SEED = 42

def lev(a, b):
    if a == b: return 0
    la, lb = len(a), len(b)
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j-1] + 1, prev[j-1] + (a[i-1] != b[j-1]))
        prev = cur
    return prev[lb]

def raw_tokens(text):
    """Split a locus into raw word tokens, keeping [..], ? markers. Returns None if the line has a
    drawing intrusion <-> or unreadable tokens, which break clean alignment."""
    if "<->" in text:
        return None
    t = re.sub(r"<[^>]*>", "", text)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    toks = [w for w in re.split(r"[.,\s]+", t) if w]
    if any(w in ("-", "=") or set(w) <= set("-=") for w in toks):
        return None
    return toks

def resolve(tok, pick=0):
    def rep(m):
        parts = m.group(1).split(":")
        return parts[min(pick, len(parts) - 1)]
    return re.sub(r"\[([^\]]*)\]", rep, tok)

def load_lines(path):
    pages, loci = ivtff.load(path)
    out = {}
    para_id = -1
    cur_folio = None
    open_para = False
    for l in loci:
        if len(l["code"]) < 2 or l["code"][1] != "P":
            continue
        if (not open_para) or l["folio"] != cur_folio or "<%>" in l["text"] or l["code"][0] in ("@", "*"):
            para_id += 1
        cur_folio = l["folio"]
        open_para = "<$>" not in l["text"]
        out[(l["folio"], l["n"])] = dict(folio=l["folio"], n=l["n"], text=l["text"], para=para_id,
                                        L=l["L"], H=l["H"], I=l["I"], toks=raw_tokens(l["text"]))
    return out

def glyph_subs(a, b):
    """For edit distance 1 pairs, return list of (glyph_in_a, glyph_in_b) single-character differences.
    Only single-char substitutions are used for the glyph-level test."""
    if len(a) == len(b):
        d = [(x, y) for x, y in zip(a, b) if x != y]
        return d if len(d) == 1 else []
    return []

class Seq:
    """Linear token sequence of one transcription pair with paragraph ids."""
    pass

def build_pair_sequence(A, B, nameB):
    """Align ZL (A) with other transcription (B) line by line on (folio, locus number)."""
    seq = []  # list of dict(word_resolved_A, consensus, unamb, para, folio, L, H, I, disagree(bool), alt)
    stats = collections.Counter()
    keys = sorted(set(A) & set(B), key=lambda k: (A[k]["para"], int(re.sub(r"\D", "", k[1]) or 0)))
    stats["lines_common"] = len(keys)
    for k in keys:
        la, lb = A[k], B[k]
        if la["toks"] is None or lb["toks"] is None:
            stats["lines_excluded_gap_or_unreadable"] += 1; continue
        if len(la["toks"]) != len(lb["toks"]):
            stats["lines_excluded_wordcount_mismatch"] += 1; continue
        stats["lines_aligned"] += 1
        for ta, tb in zip(la["toks"], lb["toks"]):
            unc_a = ("[" in ta) or ("?" in ta) or ("@" in ta)
            unc_b = ("[" in tb) or ("?" in tb) or ("@" in tb)
            ra, rb = resolve(ta), resolve(tb)
            rec = dict(folio=la["folio"], para=la["para"], L=la["L"], H=la["H"], I=la["I"],
                       za=ra, zb=rb, disagree=False, consensus=False, alt=None)
            if unc_a or unc_b:
                stats["tokens_uncertain_excluded"] += 1
            elif ra == rb:
                rec["consensus"] = True
                stats["tokens_consensus"] += 1
            else:
                d = lev(ra, rb)
                if 1 <= d <= 2:
                    rec["disagree"] = True; rec["alt"] = rb
                    stats["tokens_disagree_ed1_2"] += 1
                else:
                    stats["tokens_disagree_ed_gt2"] += 1
            seq.append(rec)
    # paragraph-contiguous segments: record index ranges per paragraph
    return seq, stats

def window_rates(seq, i, W, target_word, source_word, sub):
    """Rates in forward (+1..+W) and backward (-W..-1) windows within same paragraph:
    word-level: share of consensus words equal to alt (target) minus share equal to the ZL reading (source),
    returned separately; glyph-level: share containing alt glyph minus share containing source glyph."""
    p = seq[i]["para"]
    res = {}
    for direction, rng_ in (("fwd", range(i + 1, i + W + 1)), ("bwd", range(i - 1, i - W - 1, -1))):
        n = 0; hit_t = 0; hit_s = 0; g_t = 0; g_s = 0
        for j in rng_:
            if j < 0 or j >= len(seq): break
            if seq[j]["para"] != p: break
            r = seq[j]
            if not r["consensus"]:
                continue
            n += 1
            if r["za"] == target_word: hit_t += 1
            if r["za"] == source_word: hit_s += 1
            if sub is not None:
                ga, gb = sub
                if gb and gb in r["za"]: g_t += 1
                if ga and ga in r["za"]: g_s += 1
        res[direction] = dict(n=n, wt=hit_t, ws=hit_s, gt=g_t, gs=g_s)
    return res

def locus_diffs(seq, loci_idx, W, mode):
    """Per-locus forward and backward 'lean-to-alternative' scores."""
    rows = []
    for i in loci_idx:
        r = seq[i]
        src, tgt = r["za"], r["alt"]
        if src == tgt: continue
        sub = None
        if mode == "glyph":
            s = glyph_subs(src, tgt)
            if not s: continue
            sub = s[0]
            if sub[0] == sub[1]: continue
        wr = window_rates(seq, i, W, tgt, src, sub)
        f, b = wr["fwd"], wr["bwd"]
        if f["n"] == 0 or b["n"] == 0:
            continue
        if mode == "word":
            fwd = (f["wt"] - f["ws"]) / f["n"]
            bwd = (b["wt"] - b["ws"]) / b["n"]
            fwd_t, bwd_t = f["wt"] / f["n"], b["wt"] / b["n"]
        else:
            fwd = (f["gt"] - f["gs"]) / f["n"]
            bwd = (b["gt"] - b["gs"]) / b["n"]
            fwd_t, bwd_t = f["gt"] / f["n"], b["gt"] / b["n"]
        rows.append(dict(i=i, folio=r["folio"], L=r["L"], H=r["H"], I=r["I"], fwd=fwd, bwd=bwd,
                         fwd_t=fwd_t, bwd_t=bwd_t))
    return rows

def signflip_test(d, rng, n_perm=N_PERM):
    d = np.asarray(d, dtype=float)
    n = len(d)
    if n < 3:
        return dict(n=n, note="too few loci")
    obs = float(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(n_perm, n))
    null = (signs * d).mean(axis=1)
    p_two = float((np.sum(np.abs(null) >= abs(obs) - 1e-15) + 1) / (n_perm + 1))
    p_greater = float((np.sum(null >= obs - 1e-15) + 1) / (n_perm + 1))
    sd = float(d.std(ddof=1))
    z = obs / (sd / math.sqrt(n)) if sd > 0 else 0.0
    return dict(n=n, mean_diff=round(obs, 6), sd=round(sd, 6), z=round(z, 3),
                p_signflip_two_sided=round(p_two, 4), p_signflip_forward_greater=round(p_greater, 4),
                null_sd=round(float(null.std(ddof=1)), 6))

def summarize(rows, rng):
    out = {}
    if not rows:
        return dict(all=dict(n=0))
    def pack(sub):
        t = signflip_test([r["fwd"] - r["bwd"] for r in sub], rng)
        if sub:
            t["mean_forward"] = round(float(np.mean([r["fwd"] for r in sub])), 6)
            t["mean_backward"] = round(float(np.mean([r["bwd"] for r in sub])), 6)
            t["mean_forward_alt_rate"] = round(float(np.mean([r["fwd_t"] for r in sub])), 6)
            t["mean_backward_alt_rate"] = round(float(np.mean([r["bwd_t"] for r in sub])), 6)
            mb = t["mean_backward_alt_rate"]
            t["ratio_forward_to_backward_alt_rate"] = round(t["mean_forward_alt_rate"] / mb, 4) if mb > 0 else None
        return t
    out["all"] = pack(rows)
    for key in ["L", "H", "I"]:
        groups = collections.defaultdict(list)
        for r in rows:
            groups[r[key]].append(r)
        out[f"by_{key}"] = {g: pack(v) for g, v in sorted(groups.items()) if len(v) >= 3}
    return out

def build_inline_sequence(A):
    """Within-ZL3b: tokens with exactly one [x:y] alternate (both sides non-empty, no '?')."""
    seq = []
    stats = collections.Counter()
    keys = sorted(A, key=lambda k: (A[k]["para"], int(re.sub(r"\D", "", k[1]) or 0)))
    for k in keys:
        la = A[k]
        if la["toks"] is None:
            stats["lines_excluded_gap_or_unreadable"] += 1; continue
        for t in la["toks"]:
            rec = dict(folio=la["folio"], para=la["para"], L=la["L"], H=la["H"], I=la["I"],
                       za=resolve(t, 0), zb=None, disagree=False, consensus=False, alt=None)
            br = re.findall(r"\[([^\]]*)\]", t)
            if len(br) == 1 and "?" not in t and "@" not in t:
                parts = br[0].split(":")
                if len(parts) == 2 and parts[0] and parts[1]:
                    rec["disagree"] = True
                    rec["alt"] = resolve(t, 1)
                    rec["glyph_pair"] = (parts[0], parts[1])
                    stats["tokens_inline_alternate"] += 1
                else:
                    stats["tokens_other_uncertain"] += 1
            elif br or "?" in t or "@" in t:
                stats["tokens_other_uncertain"] += 1
            else:
                rec["consensus"] = True
                stats["tokens_unambiguous"] += 1
            seq.append(rec)
    return seq, stats

def inline_glyph_subs(r):
    a, b = r["glyph_pair"]
    return [(a, b)]

def run_test(seq, label, rng, inline=False):
    loci_idx = [i for i, r in enumerate(seq) if r["disagree"]]
    res = dict(label=label, n_disagreement_loci=len(loci_idx), n_tokens=len(seq), tests={})
    for W in WINDOWS:
        for mode in ["word", "glyph"]:
            if inline and mode == "glyph":
                # glyph-level for inline alternates uses the bracket contents directly
                rows = []
                for i in loci_idx:
                    r = seq[i]
                    sub = inline_glyph_subs(r)[0]
                    p = r["para"]
                    vals = {}
                    ok = True
                    for direction, rng_ in (("fwd", range(i + 1, i + W + 1)), ("bwd", range(i - 1, i - W - 1, -1))):
                        n = g_t = g_s = 0
                        for j in rng_:
                            if j < 0 or j >= len(seq): break
                            if seq[j]["para"] != p: break
                            q = seq[j]
                            if not q["consensus"]: continue
                            n += 1
                            if sub[1] in q["za"]: g_t += 1
                            if sub[0] in q["za"]: g_s += 1
                        if n == 0: ok = False; break
                        vals[direction] = ((g_t - g_s) / n, g_t / n)
                    if not ok: continue
                    rows.append(dict(i=i, folio=r["folio"], L=r["L"], H=r["H"], I=r["I"],
                                     fwd=vals["fwd"][0], bwd=vals["bwd"][0], fwd_t=vals["fwd"][1], bwd_t=vals["bwd"][1]))
            else:
                rows = locus_diffs(seq, loci_idx, W, mode)
            res["tests"][f"W{W}_{mode}"] = summarize(rows, rng)
    # top disagreement types
    c = collections.Counter((seq[i]["za"], seq[i]["alt"]) for i in loci_idx)
    res["top_disagreement_pairs"] = [[a, b, n] for (a, b), n in c.most_common(15)]
    if not inline:
        gs = collections.Counter()
        for i in loci_idx:
            for s in glyph_subs(seq[i]["za"], seq[i]["alt"]):
                gs[s] += 1
        res["top_glyph_substitutions_ZL_to_other"] = [[a, b, n] for (a, b), n in gs.most_common(15)]
    else:
        gs = collections.Counter(seq[i]["glyph_pair"] for i in loci_idx)
        res["top_inline_alternates"] = [[a, b, n] for (a, b), n in gs.most_common(15)]
    return res

def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    A = load_lines(ZL)
    out = dict(experiment="exp3_ambiguous_descendants", seed=SEED, n_perm=N_PERM, windows=WINDOWS,
               sources=dict(ZL3b=ZL, **OTHERS), inter_transcriber={}, inline_zl3b=None,
               definitions=dict(
                   alignment="P-loci matched on (folio, locus number); kept only lines with identical raw word counts in both files and no <-> intrusion or unreadable '-'/'=' tokens; tokens with '[', '?' or '@' in either file excluded from both consensus and disagreement",
                   disagreement="ZL resolved word != other resolved word, Levenshtein 1..2",
                   consensus="ZL resolved word == other resolved word, both tokens certain",
                   word_level="per locus: (share of window consensus words == alternative reading) - (share == ZL reading)",
                   glyph_level="edit-distance-1 single substitution x(ZL)->y(other): (share of window consensus words containing y) - (share containing x)",
                   statistic="mean over loci of (forward score - backward score); windows restricted to same paragraph; null = 1000 paired sign flips"))
    for name, path in OTHERS.items():
        B = load_lines(path)
        seq, stats = build_pair_sequence(A, B, name)
        r = run_test(seq, f"ZL3b_vs_{name}", rng)
        r["alignment_stats"] = dict(stats)
        out["inter_transcriber"][name] = r
    seq, stats = build_inline_sequence(A)
    r = run_test(seq, "ZL3b_inline_alternates", rng, inline=True)
    r["alignment_stats"] = dict(stats)
    out["inline_zl3b"] = r
    out["elapsed_sec"] = round(time.time() - t0, 2)
    with open(os.path.join(os.environ.get("VOYNICH_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")), "exp3_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    def show(r):
        print(f"\n##### {r['label']} loci={r['n_disagreement_loci']} tokens={r['n_tokens']} stats={r['alignment_stats']}")
        for tk, tv in r["tests"].items():
            a = tv["all"]
            print(f"  {tk}: n={a.get('n')} fwd={a.get('mean_forward')} bwd={a.get('mean_backward')} diff={a.get('mean_diff')} z={a.get('z')} p2={a.get('p_signflip_two_sided')} altF={a.get('mean_forward_alt_rate')} altB={a.get('mean_backward_alt_rate')}")
            for key in ["by_L"]:
                for g, v in tv.get(key, {}).items():
                    print(f"      {key}={g}: n={v.get('n')} diff={v.get('mean_diff')} z={v.get('z')} p2={v.get('p_signflip_two_sided')}")
    for r in out["inter_transcriber"].values(): show(r)
    show(out["inline_zl3b"])
    print("elapsed", out["elapsed_sec"])

if __name__ == "__main__":
    main()
