#!/usr/bin/env python3
"""Shared read-only IVTFF loader, strict cleaner, leaf splitter, and null generators."""
import os, re, sys, math, collections
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ivtff

DATA_DIR = os.environ.get("VOYNICH_DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
DEFAULT_ZL = os.path.join(DATA_DIR, "ZL3b-n.txt")

def tokenize_strict(text, drop_uncertain=True):
    """Strict tokenizer: removes comments/ligatures, splits on <-> and punctuation.
    If drop_uncertain=True, drops any raw word token containing '[', ']', or '?'."""
    t = re.sub(r"<->", ".", text)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    raw = [w for w in re.split(r"[.,\s]+", t) if w and w not in ("-", "=")]
    out = []
    for w in raw:
        if drop_uncertain and ("[" in w or "]" in w or "?" in w):
            continue
        w2 = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", w).replace("?", "")
        if w2 and w2 not in ("-", "="):
            out.append(w2)
    return out

def leaf_id(folio):
    m = re.match(r"(f\d+)", folio)
    return m.group(1) if m else folio

def load_paragraphs(path=DEFAULT_ZL, drop_uncertain=True, require_complete=True):
    """Load P-loci grouped into paragraphs using <%> and <$> markers."""
    pages, loci = ivtff.load(path)
    p_loci = [l for l in loci if len(l["code"]) >= 2 and l["code"][1] == "P"]
    paras = []
    cur = None
    for l in p_loci:
        has_start = "<%>" in l["text"]
        has_end = "<$>" in l["text"]
        if cur is None or l["folio"] != cur["folio"] or has_start or l["code"][0] in ("@", "*"):
            if cur and cur["lines"]:
                paras.append(cur)
            cur = dict(
                folio=l["folio"], leaf=leaf_id(l["folio"]),
                L=l["L"], H=l["H"], I=l["I"], Q=l["Q"],
                has_start=has_start, has_end=False, lines=[]
            )
        w_strict = tokenize_strict(l["text"], drop_uncertain=drop_uncertain)
        cur["lines"].append(dict(
            folio=l["folio"], n=l["n"], code=l["code"],
            text=l["text"], words=w_strict,
            has_gap="<->" in l["text"],
            has_uncertain=("[" in l["text"] or "?" in l["text"]),
        ))
        if has_end:
            cur["has_end"] = True
            paras.append(cur)
            cur = None
    if cur and cur["lines"]:
        paras.append(cur)

    result = []
    for idx, p in enumerate(paras):
        if require_complete and not (p["has_start"] and p["has_end"]):
            continue
        words = [w for ln in p["lines"] for w in ln["words"]]
        if not words:
            continue
        p["id"] = idx
        p["words"] = words
        result.append(p)
    return result

def split_by_leaf(paras, seed=42, test_frac=0.5):
    """Deterministic 50/50 split by physical leaf fNNN."""
    leaves = sorted({p["leaf"] for p in paras})
    rng = np.random.default_rng(seed)
    perm = list(leaves)
    rng.shuffle(perm)
    n_test = max(1, int(round(len(perm) * test_frac)))
    test_leaves = set(perm[:n_test])
    train = [p for p in paras if p["leaf"] not in test_leaves]
    test = [p for p in paras if p["leaf"] in test_leaves]
    return train, test, sorted(test_leaves)

def shuffle_paragraphs_fixed_margin(para_word_lists, rng):
    """Permute all tokens across paragraphs, preserving exact paragraph lengths & total word counts."""
    flat = [w for pw in para_word_lists for w in pw]
    idx = rng.permutation(len(flat))
    out = []
    pos = 0
    for pw in para_word_lists:
        L = len(pw)
        out.append([flat[i] for i in idx[pos:pos+L]])
        pos += L
    return out

def fit_word_markov(para_word_lists):
    """Fit word bigram model with unigram fallback."""
    BOS = "<BOS>"
    trans = collections.defaultdict(collections.Counter)
    unigram = collections.Counter()
    for pw in para_word_lists:
        prev = BOS
        for w in pw:
            trans[prev][w] += 1
            unigram[w] += 1
            prev = w
    uni_w = list(unigram.keys())
    uni_p = np.array([unigram[w] for w in uni_w], dtype=float)
    uni_p /= uni_p.sum()
    trans_arr = {}
    for k, c in trans.items():
        ws = list(c.keys())
        ps = np.array([c[w] for w in ws], dtype=float)
        ps /= ps.sum()
        trans_arr[k] = (ws, ps)
    return BOS, trans_arr, (uni_w, uni_p)

def sample_word_markov(lengths, model, rng):
    BOS, trans_arr, (uni_w, uni_p) = model
    out = []
    for L in lengths:
        pw = []
        prev = BOS
        for _ in range(L):
            if prev in trans_arr:
                ws, ps = trans_arr[prev]
                w = ws[rng.choice(len(ws), p=ps)]
            else:
                w = uni_w[rng.choice(len(uni_w), p=uni_p)]
            pw.append(w)
            prev = w
        out.append(pw)
    return out

def mutate_word(w, char_pool, rng):
    """Single-edit mutation (sub/ins/del) preserving plausible EVA length."""
    op = rng.integers(0, 3)
    if op == 0 and len(w) >= 1:
        pos = rng.integers(0, len(w))
        ch = char_pool[rng.integers(0, len(char_pool))]
        return w[:pos] + ch + w[pos+1:]
    elif op == 1 and len(w) < 12:
        pos = rng.integers(0, len(w) + 1)
        ch = char_pool[rng.integers(0, len(char_pool))]
        return w[:pos] + ch + w[pos:]
    elif len(w) > 2:
        pos = rng.integers(0, len(w))
        return w[:pos] + w[pos+1:]
    return w

def sample_timm_schinner(lengths, vocab_words, vocab_probs, char_pool, rng,
                         window=25, p_copy=0.35, p_mutate=0.45):
    """Timm-Schinner style copy-and-mutate generator over recent window."""
    out = []
    for L in lengths:
        pw = []
        for _ in range(L):
            if len(pw) >= 2 and rng.random() < p_copy:
                lo = max(0, len(pw) - window)
                src = pw[rng.integers(lo, len(pw))]
                if rng.random() < p_mutate:
                    w = mutate_word(src, char_pool, rng)
                else:
                    w = src
            else:
                w = vocab_words[rng.choice(len(vocab_words), p=vocab_probs)]
            pw.append(w)
        out.append(pw)
    return out

def normal_p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))

def normal_p_greater(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))
