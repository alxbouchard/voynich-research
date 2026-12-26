#!/usr/bin/env python3
"""Independent Audit Script 3: M1 (G_lex) Independent Verification, Permutation Nulls under bnd2/ALL3,
Top Pairs Forensics, and Demanding Morphological Class A Stress Test.

Addresses Critical Verification #2:
1. Independently verifies M1 G_lex on ZL_full, ZL_aligned, ZL_strict_dot, IT2a-n across:
   - bnd1 (locked), sec_LHI, no_short (len>=3), bnd2 (a[-2:]->b[:2]), ALL3 (LHI + len>=3 + bnd2),
   - plus bnd2_no_short (without LHI) and strict_dot + ALL3.
2. CRITICAL: Computes EXACT within-folio word-order permutation nulls (200 perms) and
   Jensen-bias-corrected excess `Delta_G = G_obs - G_perm_null` across ALL modes (base, sec_LHI,
   no_short, bnd2, ALL3) on Voynich AND simulated Class B / Class A!
   (Tests whether Voynich's negative `-0.00104` in ALL3 is truly null or STILL above its own
   word-order permutation null due to Dirichlet shrinkage bias!)
3. Inspects top contributing lexical pairs under bnd1, bnd2, and ALL3, plus exact comma `,` vs dot `.`
   breakdown for the dominant pairs (`or aiin`, `s aiin`, `ol sheey`, `shedy qokedy`, `daiin cthor`, etc.).
4. Audits `generators.py`'s `CompositionalSlotEncoder` for grammatical information in `a[-2:]` and `b[:2]`,
   then builds TWO demanding morphological Class A encoders (tested on Latin & Italian, 15 seeds each):
   - `ClassA_MorphDet`: explicitly maps Latin/Italian inflectional endings onto Voynich's exact 2-char
     suffixes `a[-2:]` (`-dy/-ey/-in/-ol/-ar/-or/-al/-am`) AND function words/prefixes onto Voynich's
     exact 2-char onsets `b[:2]` (`qo-/ch-/sh-/ok-/ot-/da-/ol-`).
   - `ClassA_Morph_I1`: SAME grammatical alignment on `a[-2:]` and `b[:2]`, PLUS factorized homophonic
     slot realization (2-3 variants per stem/rhyme) so that it ACTUALLY RESPECTS Voynich's I1 Markov
     wall (`wb_k_star = 2`, `kn_gain(2->3) <= 0.015` in S0 and S4)!
   Tests whether G_lex under bnd2 and ALL3 stays clearly positive (from stem co-occurrence) or collapses!
"""

from __future__ import annotations

import json
import math
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")

sys.path.insert(0, str(STEP2_DIR))
import generators as G  # noqa: E402
import invariants as INV  # noqa: E402
import metrics as M  # noqa: E402
import parser_clean as P  # noqa: E402


# ---------------------------------------------------------------------------
# Completely independent M1 Dirichlet evaluator (bnd1, bnd2, bnd_ext, unigram)
# ---------------------------------------------------------------------------

def eval_dirichlet_fold_indep(
    train_pairs: Sequence[Tuple[str, str]],
    test_pairs: Sequence[Tuple[str, str]],
    kappa: float = 1000.0,
    mode: str = "bnd1",
    alpha_u: float = 0.5,
    beta_bnd: float = 5.0,
    return_pair_gains: bool = False,
):
    if not train_pairs or not test_pairs:
        return (0.0, 0, Counter(), Counter()) if return_pair_gains else (0.0, 0)

    def tail_fn(w: str) -> str:
        if mode == "bnd2":
            return w[-2:] if len(w) >= 2 else w
        return w[-1]

    def head_fn(w: str) -> str:
        if mode == "bnd2":
            return w[:2] if len(w) >= 2 else w
        if mode == "bnd_ext":
            return M._onset_class_ext(w)
        return w[0]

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
        if mode != "unigram":
            t, h = tail_fn(a), head_fn(b)
            c_h[h] += 1
            c_th[t][h] += 1
            c_t[t] += 1
            vocab_h[h].add(b)

    n_tr = len(train_pairs)
    if mode == "unigram":
        denom_u = n_tr + alpha_u * (len(c_b) + 1)
    else:
        n_h_tot = len(c_h) + 1
        p_h_marg = {h: (cnt + 0.5) / (n_tr + 0.5 * n_h_tot) for h, cnt in c_h.items()}
        p_h_unk = 0.5 / (n_tr + 0.5 * n_h_tot)
        denom_h = {h: c_h[h] + alpha_u * (len(vocab_h[h]) + 1) for h in c_h}

    tot_g = 0.0
    pgain: Counter = Counter()
    pcnt: Counter = Counter()
    for a, b in test_pairs:
        na = c_a.get(a, 0)
        if na == 0:
            continue
        if mode == "unigram":
            p_base = (c_b.get(b, 0) + alpha_u) / denom_u
        else:
            t, h = tail_fn(a), head_fn(b)
            pm = p_h_marg.get(h, p_h_unk)
            nt = c_t.get(t, 0)
            p_ht = (c_th[t].get(h, 0) + beta_bnd * pm) / (nt + beta_bnd) if nt > 0 else pm
            p_bh = (c_b.get(b, 0) + alpha_u) / denom_h[h] if h in denom_h else 1.0
            p_base = max(p_ht * p_bh, 1e-12)
        p_bi = (c_bi[a].get(b, 0) + kappa * p_base) / (na + kappa)
        g = math.log2(p_bi / p_base)
        tot_g += g
        if return_pair_gains:
            pgain[(a, b)] += g
            pcnt[(a, b)] += 1

    if return_pair_gains:
        return tot_g, len(test_pairs), pgain, pcnt
    return tot_g, len(test_pairs)


def eval_book_config(
    book: P.Book,
    by_sec: bool = False,
    min_len: int = 1,
    mode: str = "bnd1",
    kappa: float = 1000.0,
    return_top_n: int = 0,
) -> Dict[str, object]:
    strata: Dict[Tuple, Dict[int, List[Tuple[str, str]]]] = defaultdict(lambda: {0: [], 1: []})
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        key = (loc.lang, loc.hand, loc.illus) if by_sec else (loc.lang, loc.hand)
        for a, b in loc.contiguous_pairs():
            if M.levenshtein_le2(a, b):
                continue
            if len(a) < min_len or len(b) < min_len:
                continue
            strata[key][loc.bifolio_split].append((a, b))

    tot_g = 0.0
    tot_n = 0
    all_pgain: Counter = Counter()
    all_pcnt: Counter = Counter()
    per_stratum = {}
    for key in sorted(strata.keys()):
        p0, p1 = strata[key][0], strata[key][1]
        if len(p0) < 80 or len(p1) < 80:
            continue
        if return_top_n > 0:
            g01, n01, pg01, pc01 = eval_dirichlet_fold_indep(p0, p1, kappa=kappa, mode=mode, return_pair_gains=True)
            g10, n10, pg10, pc10 = eval_dirichlet_fold_indep(p1, p0, kappa=kappa, mode=mode, return_pair_gains=True)
            all_pgain.update(pg01); all_pgain.update(pg10)
            all_pcnt.update(pc01); all_pcnt.update(pc10)
        else:
            g01, n01 = eval_dirichlet_fold_indep(p0, p1, kappa=kappa, mode=mode)
            g10, n10 = eval_dirichlet_fold_indep(p1, p0, kappa=kappa, mode=mode)
        tot_g += g01 + g10
        tot_n += n01 + n10
        per_stratum["_".join(key)] = {"G": round((g01 + g10) / max(1, n01 + n10), 6), "n": n01 + n10}

    res = {
        "G": round(tot_g / max(1, tot_n), 6),
        "n_pairs": tot_n,
        "per_stratum": per_stratum,
    }
    if return_top_n > 0:
        # Top positive AND most negative pairs
        pos_top = [
            {
                "pair": f"{a} {b}",
                "test_n": int(all_pcnt[(a, b)]),
                "total_bits": round(g, 3),
                "contrib": round(g / max(1, tot_n), 6),
                "a_tail2": a[-2:],
                "b_head2": b[:2],
            }
            for (a, b), g in all_pgain.most_common(return_top_n)
        ]
        # Sum of top 15 positive pairs' contribution
        res["top_pairs"] = pos_top
        res["top15_sum_contrib"] = round(sum(r["contrib"] for r in pos_top[:15]), 6)
        res["n_unique_test_pairs"] = len(all_pcnt)
        res["n_positive_gain_types"] = sum(1 for g in all_pgain.values() if g > 0)
        res["n_negative_gain_types"] = sum(1 for g in all_pgain.values() if g < 0)
    return res


def permute_within_folio_config(
    book: P.Book,
    obs_val: float,
    by_sec: bool = False,
    min_len: int = 1,
    mode: str = "bnd1",
    kappa: float = 1000.0,
    n_perm: int = 200,
    seed: int = 202699,
) -> Dict[str, object]:
    """Exact within-folio word-order permutation null for ANY M1 config (base, LHI, no_short, bnd2, ALL3)!"""
    page_segs: Dict[Tuple, List[int]] = defaultdict(list)
    page_words: Dict[Tuple, List[str]] = defaultdict(list)
    for loc in book.loci:
        if not loc.is_prose or loc.lang not in ("A", "B") or loc.hand not in "12345":
            continue
        skey = (loc.lang, loc.hand, loc.illus) if by_sec else (loc.lang, loc.hand)
        pk = (skey, loc.bifolio_split, loc.page)
        for seg in loc.segments:
            run: List[str] = []
            for w in seg:
                if w is None:
                    if len(run) >= 2:
                        page_segs[pk].append(len(run))
                        page_words[pk].extend(run)
                    run = []
                else:
                    run.append(w)
            if len(run) >= 2:
                page_segs[pk].append(len(run))
                page_words[pk].extend(run)

    keys_by_cell: Dict[Tuple, List[Tuple]] = defaultdict(list)
    for pk in sorted(page_words.keys()):
        keys_by_cell[(pk[0], pk[1])].append(pk)
    valid_skeys = sorted({pk[0] for pk in page_words.keys() if (pk[0], 0) in keys_by_cell and (pk[0], 1) in keys_by_cell})

    rng = np.random.default_rng(seed)
    pvals = np.empty(n_perm, dtype=np.float64)
    ge = 0
    for pi in range(n_perm):
        tot_g = 0.0
        tot_n = 0
        for skey in valid_skeys:
            sp_pairs = {0: [], 1: []}
            for sp in (0, 1):
                for pk in keys_by_cell[(skey, sp)]:
                    ws = list(page_words[pk])
                    rng.shuffle(ws)
                    pos = 0
                    for slen in page_segs[pk]:
                        for j in range(pos, pos + slen - 1):
                            a, b = ws[j], ws[j + 1]
                            if len(a) >= min_len and len(b) >= min_len and not M.levenshtein_le2(a, b):
                                sp_pairs[sp].append((a, b))
                        pos += slen
            p0, p1 = sp_pairs[0], sp_pairs[1]
            if len(p0) < 80 or len(p1) < 80:
                continue
            g01, n01 = eval_dirichlet_fold_indep(p0, p1, kappa=kappa, mode=mode)
            g10, n10 = eval_dirichlet_fold_indep(p1, p0, kappa=kappa, mode=mode)
            tot_g += g01 + g10
            tot_n += n01 + n10
        v = tot_g / max(1, tot_n)
        pvals[pi] = v
        if v >= obs_val - 1e-12:
            ge += 1

    null_mu = float(np.mean(pvals))
    null_sd = float(np.std(pvals, ddof=1)) if n_perm > 1 else 1e-9
    return {
        "n_perm": n_perm,
        "obs": round(obs_val, 6),
        "perm_null_mean": round(null_mu, 6),
        "perm_null_sd": round(null_sd, 6),
        "perm_null_p95": round(float(np.percentile(pvals, 95)), 6),
        "excess_above_null": round(obs_val - null_mu, 6),
        "z_above_null": round((obs_val - null_mu) / max(null_sd, 1e-9), 2),
        "p_perm": round((ge + 1.0) / (n_perm + 1.0), 5),
    }


def inspect_comma_vs_dot_for_top_pairs() -> Dict[str, object]:
    """Check raw ZL3b-n lines to measure exact `,` vs `.` separator rates for top pairs!"""
    raw_lines = P.ZL_PATH.read_text(encoding="utf-8", errors="replace").splitlines()
    target_pairs = [
        ("or", "aiin"), ("s", "aiin"), ("ol", "sheey"), ("ol", "shedy"), ("ol", "olaiin"),
        ("shedy", "qokedy"), ("chedy", "qokain"), ("chedy", "qokeey"), ("chedy", "qol"),
        ("shedy", "qokeedy"), ("shedy", "qokaiin"), ("daiin", "cthor"), ("daiin", "cthol"),
        ("chol", "daiin"), ("chey", "kal"), ("chey", "kain"), ("qol", "chedy"), ("daiin", "chckhy"),
    ]
    tset = set(target_pairs)
    counts = {f"{a} {b}": {"dot": 0, "comma": 0} for a, b in target_pairs}
    tot_dot = 0
    tot_comma = 0

    for raw in raw_lines:
        lm = P.LOCUS_RE.match(raw)
        if not lm:
            continue
        _, _, _, loc_type, body = lm.groups()
        if "P" not in loc_type:
            continue
        b = re.sub(r"<![^>]*>", "", body)
        b = re.sub(r"<(?:%|\$|@[^>]*)>", "", b)
        for seg in re.split(r"<[-~]>", b):
            # Tokenize preserving exact separator '.' vs ','
            parts = re.split(r"([.,])", seg.strip())
            toks = []
            seps = []
            for p in parts:
                if p in (".", ","):
                    seps.append(p)
                else:
                    toks.append(P._clean_token(p.strip()))
            for idx in range(min(len(seps), len(toks) - 1)):
                a, c = toks[idx], toks[idx + 1]
                if a is None or c is None:
                    continue
                sep = seps[idx]
                if sep == ".":
                    tot_dot += 1
                else:
                    tot_comma += 1
                if (a, c) in tset:
                    counts[f"{a} {c}"]["dot" if sep == "." else "comma"] += 1

    return {
        "total_prose_dot_pairs": tot_dot,
        "total_prose_comma_pairs": tot_comma,
        "comma_frac_all_prose": round(tot_comma / max(1, tot_dot + tot_comma), 4),
        "target_pair_separators": counts,
    }


# ---------------------------------------------------------------------------
# Audit generators.py's encoder + Build Demanding Morphological Class A Encoders!
# ---------------------------------------------------------------------------

def audit_step2_encoder_boundary_info(zl: P.Book, cal: G.GeneratorCalibration, lat: G.SourceCorpus, ita: G.SourceCorpus) -> Dict[str, object]:
    """Measure how much grammatical/inflectional info Step 2's CompositionalSlotEncoder puts into a[-2:] and b[:2]."""
    out = {}
    for lang_name, corpus in [("latin", lat), ("italian", ita)]:
        rng = np.random.default_rng(20000)
        enc = G.CompositionalSlotEncoder(corpus, cal, rng)
        # Sample 10000 consecutive words from corpus
        ws = [w for s in corpus.all_sents for w in s][:10000]
        cws = [enc.encode_word(w, "B") for w in ws]

        # 1. Mutual information I(morph_class(w); cw[-2:])
        m_classes = [G._morph_decompose(w, lang_name)[1] for w in ws]
        t2s = [cw[-2:] for cw in cws]
        h2s = [cw[:2] for cw in cws]
        is_func = [1 if w in enc.func_map_b else 0 for w in ws]

        def mi_discrete(xs, ys):
            n = len(xs)
            cxy = Counter(zip(xs, ys))
            cx = Counter(xs); cy = Counter(ys)
            mi = sum((c / n) * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in cxy.items())
            hx = -sum((c / n) * math.log2(c / n) for c in cx.values())
            hy = -sum((c / n) * math.log2(c / n) for c in cy.values())
            return round(mi, 4), round(hx, 4), round(hy, 4), round(mi / max(hx, 1e-9), 4)

        mi_m_t2, h_m, h_t2, nmi_m_t2 = mi_discrete(m_classes, t2s)
        mi_f_h2, h_f, h_h2, nmi_f_h2 = mi_discrete(is_func, h2s)
        # Check what fraction of function words start with qo-/ch-/sh-
        func_h2 = Counter(cw[:2] for w, cw in zip(ws, cws) if w in enc.func_map_b)
        func_tot = sum(func_h2.values())
        func_qochsh = sum(func_h2[p] for p in ("qo", "ch", "sh")) / max(1, func_tot)
        # Check MI(a[-2:]; b[:2]) BEFORE calligraphic layer vs Voynich!
        mi_b2_pre, _, _, _ = mi_discrete([cws[i][-2:] for i in range(len(cws) - 1)], [cws[i + 1][:2] for i in range(len(cws) - 1)])

        out[lang_name] = {
            "n_func_words_mapped": len(enc.func_map_b),
            "MI_morphClass_to_tail2": mi_m_t2,
            "H_morphClass": h_m,
            "frac_morph_info_in_tail2": nmi_m_t2,
            "MI_isFunc_to_head2": mi_f_h2,
            "frac_func_starting_qo_ch_sh": round(func_qochsh, 4),
            "MI_tail2_to_head2_before_calligraphy": mi_b2_pre,
        }
    return out


# Demanding Morphological Class A Encoder:
# Explicitly maps Latin/Italian grammatical endings -> exact Voynich 2-char tails (-dy, -ey, -in, -ol, -ar, -or, -al, -am)
# AND maps Latin/Italian function words / prepositions / conjunctions / articles / prefixes -> exact Voynich 2-char heads (qo-, ch-, sh-, ok-, ot-, da-, ol-)!
# PLUS optional homophonic slot realizations (`n_homophones >= 2`) to strictly satisfy I1 (k*=2, kn_gain(2->3) <= 0.015)!

MORPH_TAIL2_B = ["edy", "dy", "ey", "eey", "aiin", "iin", "in", "ol", "or", "ar", "al", "ain", "ody", "am", "eol", "ear"]
MORPH_TAIL2_A = ["ol", "or", "al", "ar", "aiin", "iin", "in", "ey", "dy", "ody", "ain", "am", "eol", "ear", "eey", "edy"]

FUNC_ONSETS = ["qo", "ch", "sh", "ok", "ot", "da", "ol"]
CONTENT_S1 = ["o", "d", "y", "s", "l", "r", "c", "t", "k", "p", "f", "ch", "sh", "ok", "ot", "qo"]
CONTENT_S2 = ["k", "t", "ch", "sh", "ckh", "cth", "kch", "tch", "l", "r", "d", "e", "o", "ke", "te", "he", "ee", "al", "ol", "ar"]

# Group Latin/Italian function words by grammatical category -> assigned to exact Voynich b[:2] prefixes!
LATIN_FUNC_GROUPS = {
    "qo": ["et", "ac", "atque", "que", "sed", "aut", "vel", "nec", "neque", "nam", "enim", "autem", "vero", "igitur"],
    "ch": ["in", "ad", "cum", "per", "de", "ex", "ab", "sub", "pro", "inter", "ante", "post", "sine", "contra", "super"],
    "sh": ["qui", "quae", "quod", "quem", "quam", "cuius", "quibus", "ut", "si", "ne", "quod", "quia", "dum", "ubi", "quando"],
    "ok": ["non", "iam", "nunc", "tunc", "etiam", "quoque", "tamen", "sic", "ita", "magis", "plus", "minus", "semper", "numquam"],
    "ot": ["est", "sunt", "erat", "esse", "fuit", "sit", "esset", "erant", "fuerat", "sibi", "me", "te", "se", "nos", "vos"],
    "da": ["hic", "haec", "hoc", "ille", "illa", "illud", "is", "ea", "id", "ipse", "ipsa", "suus", "sua", "meus", "tuus"],
    "ol": ["a", "e", "o", "ei", "eo", "ea", "ii", "hi", "id", "is", "ut", "si", "ne", "in", "ad"],
}
ITALIAN_FUNC_GROUPS = {
    "qo": ["e", "ed", "ma", "o", "od", "che", "se", "perche", "mentre", "quando", "come", "dove", "poi", "dunque", "pero"],
    "ch": ["di", "a", "da", "in", "con", "su", "per", "tra", "fra", "del", "della", "dei", "delle", "nel", "nella", "al", "alla", "dal", "dalla", "sul"],
    "sh": ["il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "questo", "questa", "quello", "quella", "tutto", "tutta", "ogni"],
    "ok": ["non", "piu", "gia", "ancora", "sempre", "mai", "anche", "molto", "poco", "bene", "male", "cosi", "ora", "allora", "qui", "li"],
    "ot": ["era", "erano", "fu", "essere", "stato", "stata", "aveva", "avevano", "ha", "hanno", "sono", "siamo", "sia", "fosse", "fare"],
    "da": ["si", "ci", "vi", "ne", "mi", "ti", "gli", "le", "lo", "la", "lui", "lei", "loro", "noi", "voi", "io", "tu", "suo", "sua", "mio"],
    "ol": ["e", "a", "i", "o", "di", "da", "in", "su", "il", "la", "lo", "le", "un", "si", "ci"],
}

# Semantic-grammatical Latin/Italian suffix clusters -> fixed Voynich -dy/-ey/-in/-ol/-ar/-or endings!
LATIN_MORPH_TO_TAIL = [
    (("ibus", "orum", "arum"), "aiin"),
    (("ntur", "atur", "etur", "itur", "tur"), "edy"),
    (("bant", "bat", "vit", "unt", "ant", "ent", "at", "et", "it", "nt"), "edy"),
    (("isse", "re", "ri"), "ey"),
    (("ius", "ium", "um"), "in"),
    (("am", "em"), "in"),
    (("us", "os"), "ol"),
    (("is", "es"), "ey"),
    (("ae", "as", "a"), "ar"),
    (("o", "u"), "or"),
    (("i", "e"), "dy"),
]
ITALIAN_MORPH_TO_TAIL = [
    (("mente",), "aiin"),
    (("zione", "azioni", "ioni"), "in"),
    (("avano", "evano", "vano", "anno", "sono", "ono", "ero"), "edy"),
    (("ato", "ata", "ati", "ate", "ito", "ita", "iti", "ite", "uto", "uta"), "dy"),
    (("are", "ere", "ire"), "ey"),
    (("ava", "eva", "iva"), "eey"),
    (("o",), "ol"),
    (("a",), "ar"),
    (("i",), "in"),
    (("e",), "ey"),
]


class DemandingMorphologicalEncoder:
    """Adversarial Class A stress-test encoder:
    1. Puts grammatical endings DETERMINISTICALLY into Voynich's exact 2-char tails `a[-2:]` (-dy/-ey/-in/-ol/-ar/-or).
    2. Puts grammatical function words/proclitics/prefixes DETERMINISTICALLY into Voynich's exact 2-char onsets `b[:2]` (qo-/ch-/sh-/ok-/ot-/da-/ol-).
    3. Optional `homophony_k` (e.g. 1 = deterministic 1-to-1; 3 = factorized 3-variant homophonic slots
       strictly obeying Voynich's I1 Markov wall k*=2 and kn_gain(2->3) <= 0.015!).
    """

    def __init__(
        self,
        corpus: G.SourceCorpus,
        cal: G.GeneratorCalibration,
        rng: np.random.Generator,
        homophony_k: int = 1,
        enforce_i1_slots: bool = False,
    ) -> None:
        self.corpus = corpus
        self.rng = rng
        self.homophony_k = homophony_k
        self.enforce_i1_slots = enforce_i1_slots
        self.tbl_a = cal.lang_fallback_tables["A"]
        self.tbl_b = cal.lang_fallback_tables["B"]
        self.a_cdfs = (np.cumsum(self.tbl_a.s1_probs), np.cumsum(self.tbl_a.s2_probs), np.cumsum(self.tbl_a.s3_probs))
        self.b_cdfs = (np.cumsum(self.tbl_b.s1_probs), np.cumsum(self.tbl_b.s2_probs), np.cumsum(self.tbl_b.s3_probs))

        # Build grammatical function-word map with exact Voynich 2-char onsets (qo-, ch-, sh-, ok-, ot-, da-, ol-)!
        fgroups = LATIN_FUNC_GROUPS if corpus.lang == "latin" else ITALIAN_FUNC_GROUPS
        self.func_forms_a: Dict[str, List[str]] = {}
        self.func_forms_b: Dict[str, List[str]] = {}
        used_a: set = set()
        used_b: set = set()

        # Assign top short proclitics (<~8% token mass) to len=2 particles starting with ol/or/al/ar/da
        func_mids_b = ["kedy", "keey", "kaiin", "kain", "l", "r", "edy", "ey", "in", "ol", "or", "ar", "al", "dy", "ain", "aiin", "eey", "am", "chy", "shy"]
        func_mids_a = ["ol", "or", "al", "ar", "aiin", "iin", "in", "ey", "dy", "ody", "ain", "am", "chol", "shol", "kor", "tor", "kar", "tar", "eey", "edy"]

        for pref, wlist in fgroups.items():
            for idx_w, w in enumerate(wlist):
                if w in self.func_forms_b:
                    continue
                if pref == "ol" and idx_w < 5:
                    # Short len=2 particles
                    sh_cands = ["ol", "or", "al", "ar", "am", "dy", "ey", "in"]
                    tok = sh_cands[idx_w % len(sh_cands)]
                    self.func_forms_a[w] = [tok]
                    self.func_forms_b[w] = [tok]
                    used_a.add(tok); used_b.add(tok)
                    continue
                # Generate `homophony_k` forms all starting with exact 2-char prefix `pref`!
                forms_b, forms_a = [], []
                for h_i in range(homophony_k):
                    m_b = func_mids_b[(idx_w * 3 + h_i) % len(func_mids_b)]
                    m_a = func_mids_a[(idx_w * 3 + h_i) % len(func_mids_a)]
                    fb = pref + m_b
                    fa = pref + m_a
                    if fb in used_b:
                        fb = pref + "o" + m_b
                    if fa in used_a:
                        fa = pref + "o" + m_a
                    used_b.add(fb); used_a.add(fa)
                    forms_b.append(fb); forms_a.append(fa)
                self.func_forms_b[w] = forms_b
                self.func_forms_a[w] = forms_a

        self.stem_variants_a: Dict[str, List[str]] = {}
        self.stem_variants_b: Dict[str, List[str]] = {}

    def _morph_split_strict(self, word: str) -> Tuple[str, str]:
        rules = LATIN_MORPH_TO_TAIL if self.corpus.lang == "latin" else ITALIAN_MORPH_TO_TAIL
        for sufs, v_tail in rules:
            for suf in sufs:
                if len(word) > len(suf) + 2 and word.endswith(suf):
                    return word[: -len(suf)], v_tail
        # Fallback: map last char deterministically to Voynich 2-char tail
        fallback = ["dy", "ey", "in", "ol", "ar", "or", "al", "edy"]
        return word, fallback[ord(word[-1]) % len(fallback)]

    def _draw_stem_prefix(self, tbl: G.SlotTable, cdfs) -> str:
        # Tight 2-slot Voynichian stem obeying I1 (drawn purely from empirical S1 x S2 marginals!)
        for _ in range(12):
            s1 = G._fast_choice(self.rng, tbl.s1_vals, cdfs[0])
            s2 = G._fast_choice(self.rng, tbl.s2_vals, cdfs[1])
            if self.enforce_i1_slots:
                st = s1 + s2
            else:
                ext = G._fast_choice(self.rng, G.EXT_SLOT_VALS, G.EXT_SLOT_CDF) if self.rng.random() < 0.25 else ""
                st = s1 + s2 + ext
            if 2 <= len(st) <= 5 and "qq" not in st and "dd" not in st and "yy" not in st and "ooo" not in st:
                return st
        return "ch"

    def encode_word(self, word: str, lang_table: str) -> str:
        is_a = (lang_table == "A")
        fmap = self.func_forms_a if is_a else self.func_forms_b
        if word in fmap:
            forms = fmap[word]
            return forms[int(self.rng.integers(0, len(forms)))] if len(forms) > 1 else forms[0]

        stem, v_tail = self._morph_split_strict(word)
        if is_a and v_tail == "edy":
            v_tail = "ol"  # Currier A shifts -edy -> -ol!
        elif is_a and v_tail == "eey":
            v_tail = "ey"

        smap = self.stem_variants_a if is_a else self.stem_variants_b
        tbl = self.tbl_a if is_a else self.tbl_b
        cdfs = self.a_cdfs if is_a else self.b_cdfs

        if stem not in smap:
            k = self.homophony_k
            if self.enforce_i1_slots:
                # Homophonic variants drawn independently from empirical S1 x S2 slot marginals
                # -> destroys 3rd-order char predictability (enforces I1 k*=2!) while preserving
                # stem identity (within a small homophone set) AND exact grammatical suffix in a[-2:]!
                variants = [self._draw_stem_prefix(tbl, cdfs) for _ in range(k)]
            else:
                variants = [self._draw_stem_prefix(tbl, cdfs) for _ in range(k)]
            smap[stem] = variants

        st_list = smap[stem]
        st = st_list[int(self.rng.integers(0, len(st_list)))] if len(st_list) > 1 else st_list[0]
        cw = st + v_tail
        return cw


def generate_demanding_class_a(
    template: P.Book,
    cal: G.GeneratorCalibration,
    corpus: G.SourceCorpus,
    seed: int,
    homophony_k: int = 1,
    enforce_i1_slots: bool = False,
) -> P.Book:
    rng = np.random.default_rng(seed)
    book = G._clone_skeleton(template, f"classA_morph_k{homophony_k}_{corpus.lang}_{seed}")
    enc = DemandingMorphologicalEncoder(corpus, cal, rng, homophony_k=homophony_k, enforce_i1_slots=enforce_i1_slots)
    density_z = G._compute_page_density_z(book)

    bf_loci: Dict[Tuple[str, str], List[P.Locus]] = defaultdict(list)
    bf_order: List[Tuple[str, str]] = []
    for lid in book.leaves_order:
        lr = book.leaves[lid]
        qb = (lr.quire, lr.bifolio)
        if qb not in bf_loci:
            bf_order.append(qb)
        bf_loci[qb].extend(lr.loci)
    bf_shuf = list(bf_order)
    rng.shuffle(bf_shuf)
    n_sents = len(corpus.all_sents)
    start_cursor = int(rng.integers(0, n_sents))
    cursor = start_cursor

    for qb in bf_shuf:
        loci_list = bf_loci[qb]
        para_groups = []
        cur_group, cur_cnt = [], 0
        for loc in loci_list:
            cnt = sum(1 for seg in loc.segments for w in seg if w is not None)
            if not loc.is_prose:
                if cur_group:
                    para_groups.append((cur_group, cur_cnt, True))
                    cur_group, cur_cnt = [], 0
                para_groups.append(([loc], cnt, False))
                continue
            if loc.is_para_start and cur_group:
                para_groups.append((cur_group, cur_cnt, True))
                cur_group, cur_cnt = [], 0
            cur_group.append(loc)
            cur_cnt += cnt
            if loc.is_para_end:
                para_groups.append((cur_group, cur_cnt, True))
                cur_group, cur_cnt = [], 0
        if cur_group:
            para_groups.append((cur_group, cur_cnt, True))

        para_word_lists, cursor = G._consume_bifolio_disjoint(
            corpus.all_sents, cursor, [(cnt, is_p) for _, cnt, is_p in para_groups]
        )
        for (grp_loci, _, _), src_words in zip(para_groups, para_word_lists):
            it_src = iter(src_words)
            for loc in grp_loci:
                z_dens = density_z.get(loc.locus_id, 0.0)
                for seg in loc.segments:
                    for j, slot in enumerate(seg):
                        if slot is None:
                            continue
                        cw = enc.encode_word(next(it_src), loc.lang)
                        if loc.is_prose and z_dens > 0.55 and len(cw) >= 6 and rng.random() < 0.55:
                            cw = G._elide_e(cw)
                        if (not loc.is_prose) and cw.startswith("qo"):
                            cw = cw[1:]
                        seg[j] = cw

    return G.apply_calligraphic_layer(book, cal, rng, apply_short_para_closure=False)


def main() -> None:
    t0 = time.time()
    views = P.load_voynich_views(strict_dot=False)
    views_sd = P.load_voynich_views(strict_dot=True)
    zl = views["ZL_full"]
    zla = views["ZL_aligned"]
    zl_sd = views_sd["ZL_full"]
    it = views["IT"]

    cal = G.fit_calibration_from_voynich(zl)
    lat = G.load_latin_corpus()
    ita = G.load_italian_corpus()

    configs = [
        ("base_LH_bnd1", False, 1, "bnd1"),
        ("sec_LHI_bnd1", True, 1, "bnd1"),
        ("no_short_len3_bnd1", False, 3, "bnd1"),
        ("bnd2_LH", False, 1, "bnd2"),
        ("bnd2_no_short", False, 3, "bnd2"),
        ("ALL3_LHI_len3_bnd2", True, 3, "bnd2"),
    ]

    print("[1/4] Independent verification + within-folio permutation nulls across ALL configs...")
    voynich_audit = {}
    for vname, bk in [("ZL_full", zl), ("ZL_aligned", zla), ("ZL_strict_dot", zl_sd), ("IT", it)]:
        voynich_audit[vname] = {}
        for cname, by_sec, min_len, mode in configs:
            top_n = 20 if (vname in ("ZL_full", "ZL_strict_dot", "IT") and cname in ("base_LH_bnd1", "bnd2_LH", "ALL3_LHI_len3_bnd2")) else 0
            ev = eval_book_config(bk, by_sec=by_sec, min_len=min_len, mode=mode, return_top_n=top_n)
            perm = permute_within_folio_config(
                bk, float(ev["G"]), by_sec=by_sec, min_len=min_len, mode=mode, n_perm=200, seed=202699
            )
            voynich_audit[vname][cname] = {"eval": ev, "perm_null": perm}

    print("[2/4] Checking comma vs dot breakdown for top pairs...")
    comma_audit = inspect_comma_vs_dot_for_top_pairs()

    print("[3/4] Auditing Step 2's Class A encoder boundary information...")
    enc_audit = audit_step2_encoder_boundary_info(zl, cal, lat, ita)

    print("[4/4] Running Demanding Morphological Class A Stress Tests (Latin & Italian, I1 + bnd1/bnd2/ALL3)...")
    # Test 5 arms (10 seeds each):
    # - Class B (Step 2)
    # - Class A Step 2 (Latin, Italian)
    # - Class A Morph-Det (homophony_k=1: exact inflection->a[-2:], func->b[:2])
    # - Class A Morph-I1 (homophony_k=3 + tight 2-slot stems: satisfies I1 k*=2 AND inflection->a[-2:], func->b[:2])
    # - Class A Morph-I1-Strong (homophony_k=5: heavy homophony obeying I1 k*=2!)
    stress_arms = [
        ("Class_B_Step2", lambda s: G.generate_class_b(zl, cal, 10000 + s)),
        ("ClassA_Step2_Latin", lambda s: G.generate_class_a(zl, cal, lat, 20000 + s)),
        ("ClassA_Step2_Italian", lambda s: G.generate_class_a(zl, cal, ita, 20100 + s)),
        ("ClassA_MorphDet_Latin", lambda s: generate_demanding_class_a(zl, cal, lat, 60000 + s, homophony_k=1, enforce_i1_slots=False)),
        ("ClassA_MorphDet_Italian", lambda s: generate_demanding_class_a(zl, cal, ita, 60100 + s, homophony_k=1, enforce_i1_slots=False)),
        ("ClassA_MorphI1_k3_Latin", lambda s: generate_demanding_class_a(zl, cal, lat, 61000 + s, homophony_k=3, enforce_i1_slots=True)),
        ("ClassA_MorphI1_k3_Italian", lambda s: generate_demanding_class_a(zl, cal, ita, 61100 + s, homophony_k=3, enforce_i1_slots=True)),
        ("ClassA_MorphI1_k5_Latin", lambda s: generate_demanding_class_a(zl, cal, lat, 62000 + s, homophony_k=5, enforce_i1_slots=True)),
        ("ClassA_MorphI1_k5_Italian", lambda s: generate_demanding_class_a(zl, cal, ita, 62100 + s, homophony_k=5, enforce_i1_slots=True)),
    ]

    stress_results = {}
    n_seeds = 10
    for arm_name, gen_fn in stress_arms:
        books = [gen_fn(i) for i in range(n_seeds)]
        cfg_means = {}
        for cname, by_sec, min_len, mode in configs:
            vals = [float(eval_book_config(b, by_sec=by_sec, min_len=min_len, mode=mode)["G"]) for b in books]
            # Compute within-folio perm null on seed 0 for Jensen-bias comparison!
            p0 = permute_within_folio_config(books[0], vals[0], by_sec=by_sec, min_len=min_len, mode=mode, n_perm=60, seed=777)
            cfg_means[cname] = {
                "mean": round(float(np.mean(vals)), 6),
                "sd": round(float(np.std(vals, ddof=1)), 6),
                "min": round(float(np.min(vals)), 6),
                "max": round(float(np.max(vals)), 6),
                "seed0_perm_null_mean": p0["perm_null_mean"],
                "seed0_excess_above_null": p0["excess_above_null"],
            }
        # Also verify I1 (S0 and S4) and I2 Fano on first 5 seeds!
        i1_s0_k, i1_s0_wb_d, i1_s0_kn, i1_s0_h2 = [], [], [], []
        i1_s4_k, i1_s4_wb_d, i1_s4_kn = [], [], []
        fano_s0 = []
        mi1_vals, mi2_vals = [], []
        for b in books[:5]:
            inv = INV.compute_phase_a_invariants(b, fast_mode=True)
            s0 = inv["I1"]["S0_B_8500"]
            s4 = inv["I1"]["S4_B_8500"]
            i1_s0_k.append(s0["wb_k_star"])
            i1_s0_wb_d.append(s0["wb_delta_2_3"])
            i1_s0_kn.append(s0["kn_gain_2_3"])
            i1_s0_h2.append(s0["wb_h"]["h2"])
            i1_s4_k.append(s4["wb_k_star"])
            i1_s4_wb_d.append(s4["wb_delta_2_3"])
            i1_s4_kn.append(s4["kn_gain_2_3"])
            fano_s0.append(inv["I2"]["B_S0_fano"])
            mi1_vals.append(inv["I3"]["MI_within_line_B"])
            pairs_b = [p for l in b.prose_loci(lang="B") for p in l.contiguous_pairs()]
            n = len(pairs_b)
            c_xy = Counter((a[-2:], c[:2]) for a, c in pairs_b)
            c_x = Counter(a[-2:] for a, _ in pairs_b)
            c_y = Counter(c[:2] for _, c in pairs_b)
            mi2 = sum((cnt / n) * math.log2((cnt / n) / ((c_x[x] / n) * (c_y[y] / n))) for (x, y), cnt in c_xy.items())
            corr2 = max(0, len(c_xy) - len(c_x) - len(c_y) + 1) / (2.0 * n * math.log(2.0))
            mi2_vals.append(mi2 - corr2)

        stress_results[arm_name] = {
            "n_seeds": n_seeds,
            "M1_configs": cfg_means,
            "invariants_5seeds": {
                "I1_S0_wb_h2": round(float(np.mean(i1_s0_h2)), 4),
                "I1_S0_wb_k_star": round(float(np.mean(i1_s0_k)), 2),
                "I1_S0_wb_delta_2_3": round(float(np.mean(i1_s0_wb_d)), 4),
                "I1_S0_kn_gain_2_3": round(float(np.mean(i1_s0_kn)), 4),
                "I1_S4_wb_k_star": round(float(np.mean(i1_s4_k)), 2),
                "I1_S4_wb_delta_2_3": round(float(np.mean(i1_s4_wb_d)), 4),
                "I1_S4_kn_gain_2_3": round(float(np.mean(i1_s4_kn)), 4),
                "I2_B_S0_fano": round(float(np.mean(fano_s0)), 4),
                "I3_MI_1char_B": round(float(np.mean(mi1_vals)), 4),
                "I3_MI_2char_B_mm": round(float(np.mean(mi2_vals)), 4),
            },
        }

    out = {
        "elapsed_sec": round(time.time() - t0, 2),
        "voynich_m1_audit_with_perm_nulls": voynich_audit,
        "comma_vs_dot_top_pairs": comma_audit,
        "step2_encoder_boundary_audit": enc_audit,
        "demanding_class_a_stress_test": stress_results,
    }
    out_path = AUDIT_DIR / "m1_stress_results.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # Print crisp summary tables
    print("\n=== VOYNICH M1 OBSERVED vs WITHIN-FOLIO PERM NULL (JENSEN-CORRECTED EXCESS!) ===")
    for vname in ["ZL_full", "ZL_strict_dot", "IT"]:
        print(f"\n--- {vname} ---")
        for cname, _, _, _ in configs:
            p = voynich_audit[vname][cname]["perm_null"]
            print(f"  {cname:20s} | obs={p['obs']:+.6f} | perm_null={p['perm_null_mean']:+.6f} | EXCESS={p['excess_above_null']:+.6f} (z={p['z_above_null']:+6.2f}, p={p['p_perm']:.4f})")

    print("\n=== DEMANDING MORPHOLOGICAL CLASS A STRESS TEST ===")
    for aname, ad in stress_results.items():
        iv = ad["invariants_5seeds"]
        mc = ad["M1_configs"]
        print(
            f"  {aname:26s} | S0 k*={iv['I1_S0_wb_k_star']:.1f} kn={iv['I1_S0_kn_gain_2_3']:+.4f} S4_kn={iv['I1_S4_kn_gain_2_3']:+.4f} MI2={iv['I3_MI_2char_B_mm']:.3f} | "
            f"bnd1={mc['base_LH_bnd1']['mean']:+.5f} bnd2={mc['bnd2_LH']['mean']:+.5f} ALL3={mc['ALL3_LHI_len3_bnd2']['mean']:+.5f} (ex={mc['ALL3_LHI_len3_bnd2']['seed0_excess_above_null']:+.5f})"
        )

    print(f"\nDone in {time.time() - t0:.1f}s -> {out_path}")


if __name__ == "__main__":
    main()
