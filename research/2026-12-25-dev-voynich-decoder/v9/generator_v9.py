#!/usr/bin/env python3
"""Class B Generator v9: Coupled-Slot Automaton + Decomposed (1-char, 2-char) Boundary Sandhi +
I4 Line-Position Profiles + Bifolio Drift + Uncertain Comma (',') Layer.

Strictly message-free Class B:
- Zero whole-word bigram memory: word w_i sees previous word w_{i-1} ONLY through
  its 1-char and 2-char tail (a[-1:], a[-2:]) — pure boundary sandhi.
- Within-word structure is a 3-slot coupled automaton (Prefix, Core, Rhyme)
  fitted solely from unigram word frequencies per (L, H, pos_class).
- Uncertain comma separators ',' are modeled per adjacent pair so each simulated
  Book can be evaluated in both 'full' and 'strict_dot' modes.
"""
from __future__ import annotations

import copy
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from loader import P, G

SLOT3_RE = G.SLOT3_RE


def decompose_3slot(w: str) -> Tuple[str, str, str]:
    """Decompose any clean Voynich word into (s1_prefix, s2_core, s3_rhyme)."""
    m = SLOT3_RE.match(w)
    if m:
        a, b, c = (x or "" for x in m.groups())
        if c.endswith("m") and len(c) >= 2:
            c = c[:-1] + "n"
        elif c in ("m", "g"):
            c = "n"
        return (a, b, c)
    n = len(w)
    if n <= 2:
        return (w, "", "")
    if n <= 4:
        return (w[:1], w[1:-1], w[-1:])
    return (w[:2], w[2:-2], w[-2:])


@dataclass
class CoupledSlotModel:
    """Within-word coupled 3-slot model partitioned by 2-char head h2 = w[:2]."""
    h2_vals: List[str]
    h2_probs: np.ndarray
    h2_words: Dict[str, List[str]]
    h2_word_probs: Dict[str, np.ndarray]
    h2_word_s1: Dict[str, List[str]]
    h2_word_s3: Dict[str, List[str]]
    s1_vocab: List[str]
    s3_vocab: List[str]


@dataclass
class SandhiKernel:
    """Pure 1-char + 2-char boundary sandhi log-lift (zero whole-word identity)."""
    lift1: Dict[str, Dict[str, float]]       # t1 -> {h1: log(P(h1|t1)/P(h1))}
    lift2_res: Dict[str, Dict[str, float]]   # t2 -> {h2: log(P(h2|t2)/P(h2)) - lift1(t2[-1:], h2[:1])}


@dataclass
class V9Calibration:
    slot_models: Dict[Tuple[str, str, str], CoupledSlotModel]
    fallback_models: Dict[Tuple[str, str], CoupledSlotModel]
    sandhi_kernels: Dict[Tuple[str, str], SandhiKernel]
    sandhi_fallback: Dict[str, SandhiKernel]
    base_cal: G.GeneratorCalibration
    comma_rates: Dict[str, float]
    w_12: float = 0.50
    tau_slot: float = 1.05
    gamma_1: float = 1.25
    gamma_2: float = 0.85
    sigma_bf: float = 0.34
    comma_scale: float = 0.94
    p_hapax_recomb: float = 0.04
    apply_calligraphy: bool = True


def _build_coupled_slot_model(
    words: Sequence[str],
    w_12: float = 0.50,
    tau_slot: float = 1.05,
    max_novel_per_s1s2: int = 24,
) -> CoupledSlotModel:
    """Build a coupled 3-slot generative model from unigram words ONLY."""
    c_s1: Counter = Counter()
    c_s12: Dict[str, Counter] = defaultdict(Counter)
    c_s23: Dict[str, Counter] = defaultdict(Counter)
    c_s123: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    c_short: Counter = Counter()
    n_tot = max(1, len(words))

    for w in words:
        if len(w) <= 2:
            c_short[w] += 1
            continue
        s1, s2, s3 = decompose_3slot(w)
        c_s1[s1] += 1
        c_s12[s1][s2] += 1
        c_s23[s2][s3] += 1
        c_s123[(s1, s2)][s3] += 1

    word_prob: Dict[str, float] = defaultdict(float)
    word_slots: Dict[str, Tuple[str, str]] = {}

    for w, cnt in c_short.items():
        word_prob[w] += cnt / n_tot
        word_slots[w] = (w, "")

    n_long = sum(c_s1.values())
    p_long_mass = n_long / n_tot

    if n_long > 0:
        top_s3_by_s2: Dict[str, List[Tuple[str, float]]] = {}
        for s2, ctr in c_s23.items():
            tot2 = sum(ctr.values())
            top_s3_by_s2[s2] = [(s3, cnt / tot2) for s3, cnt in ctr.most_common(max_novel_per_s1s2)]

        for s1, cnt1 in c_s1.items():
            p1 = (cnt1 / n_long) * p_long_mass
            s2_map = c_s12[s1]
            tot12 = sum(s2_map.values())
            for s2, cnt12 in s2_map.items():
                p12 = p1 * (cnt12 / tot12)
                s3_obs_map = c_s123[(s1, s2)]
                tot123 = sum(s3_obs_map.values())
                s3_marg_map = c_s23[s2]
                tot23 = max(1, sum(s3_marg_map.values()))

                cand_s3 = set(s3_obs_map.keys())
                if w_12 < 0.999:
                    for s3_nov, _ in top_s3_by_s2.get(s2, []):
                        cand_s3.add(s3_nov)

                raw_s3 = {}
                for s3 in cand_s3:
                    p_cond = s3_obs_map.get(s3, 0) / tot123
                    p_back = s3_marg_map.get(s3, 0) / tot23
                    raw_s3[s3] = w_12 * p_cond + (1.0 - w_12) * p_back
                z_s3 = sum(raw_s3.values())
                if z_s3 <= 0:
                    continue
                for s3, prob_s3 in raw_s3.items():
                    w = s1 + s2 + s3
                    if len(w) < 2 or len(w) > 12:
                        continue
                    word_prob[w] += p12 * (prob_s3 / z_s3)
                    if w not in word_slots:
                        word_slots[w] = (s1, s3)

    if abs(tau_slot - 1.0) > 1e-6:
        word_prob = {w: (p ** tau_slot) for w, p in word_prob.items() if p > 0}
    z_all = sum(word_prob.values())
    if z_all <= 0:
        word_prob = {"daiin": 0.5, "chedy": 0.5}
        word_slots = {"daiin": ("d", "aiin"), "chedy": ("ch", "edy")}
        z_all = 1.0

    by_h2: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
    s1_set = set()
    s3_set = set()
    for w, p in word_prob.items():
        h2 = w[:2]
        by_h2[h2].append((w, p / z_all))
        s1, s3 = word_slots.get(w, (w[:2], w[-2:]))
        s1_set.add(s1)
        s3_set.add(s3)

    h2_vals = sorted(by_h2.keys())
    h2_probs_list = []
    h2_words: Dict[str, List[str]] = {}
    h2_word_probs: Dict[str, np.ndarray] = {}
    h2_word_s1: Dict[str, List[str]] = {}
    h2_word_s3: Dict[str, List[str]] = {}

    for h2 in h2_vals:
        items = sorted(by_h2[h2], key=lambda x: -x[1])
        mass = sum(p for _, p in items)
        h2_probs_list.append(mass)
        ws = [w for w, _ in items]
        ps = np.array([p / mass for _, p in items], dtype=np.float64)
        ps /= ps.sum()
        h2_words[h2] = ws
        h2_word_probs[h2] = ps
        h2_word_s1[h2] = [word_slots.get(w, (w[:2], ""))[0] for w in ws]
        h2_word_s3[h2] = [word_slots.get(w, ("", w[-2:]))[1] for w in ws]

    h2_probs = np.array(h2_probs_list, dtype=np.float64)
    h2_probs /= h2_probs.sum()

    return CoupledSlotModel(
        h2_vals=h2_vals,
        h2_probs=h2_probs,
        h2_words=h2_words,
        h2_word_probs=h2_word_probs,
        h2_word_s1=h2_word_s1,
        h2_word_s3=h2_word_s3,
        s1_vocab=sorted(s1_set),
        s3_vocab=sorted(s3_set),
    )


def _fit_sandhi_kernel(pairs: Sequence[Tuple[str, str]], beta1: float = 5.0, beta2: float = 8.0) -> SandhiKernel:
    """Fit decomposed 1-char + 2-char residual boundary log-lift (zero whole-word identity)."""
    n = len(pairs)
    if n < 50:
        return SandhiKernel(lift1={}, lift2_res={})

    c1_th: Dict[str, Counter] = defaultdict(Counter)
    c1_t: Counter = Counter()
    c1_h: Counter = Counter()

    c2_th: Dict[str, Counter] = defaultdict(Counter)
    c2_t: Counter = Counter()
    c2_h: Counter = Counter()

    for a, b in pairs:
        t1, h1 = a[-1:], b[:1]
        t2, h2 = a[-2:], b[:2]
        c1_th[t1][h1] += 1
        c1_t[t1] += 1
        c1_h[h1] += 1
        c2_th[t2][h2] += 1
        c2_t[t2] += 1
        c2_h[h2] += 1

    n_h1 = len(c1_h) + 1
    p_h1 = {h: (cnt + 0.5) / (n + 0.5 * n_h1) for h, cnt in c1_h.items()}
    lift1: Dict[str, Dict[str, float]] = {}
    for t1, nt in c1_t.items():
        if nt < 5:
            continue
        row: Dict[str, float] = {}
        denom = nt + beta1
        for h1, ph in p_h1.items():
            p_cond = (c1_th[t1].get(h1, 0) + beta1 * ph) / denom
            val = math.log(max(p_cond, 1e-9) / max(ph, 1e-9))
            if abs(val) > 0.01:
                row[h1] = val
        lift1[t1] = row

    n_h2 = len(c2_h) + 1
    p_h2 = {h: (cnt + 0.5) / (n + 0.5 * n_h2) for h, cnt in c2_h.items()}
    lift2_res: Dict[str, Dict[str, float]] = {}
    for t2, nt in c2_t.items():
        if nt < 5:
            continue
        t1 = t2[-1:]
        l1_row = lift1.get(t1, {})
        row2: Dict[str, float] = {}
        denom = nt + beta2
        for h2, ph in p_h2.items():
            p_cond = (c2_th[t2].get(h2, 0) + beta2 * ph) / denom
            val2 = math.log(max(p_cond, 1e-9) / max(ph, 1e-9))
            res = val2 - l1_row.get(h2[:1], 0.0)
            if abs(res) > 0.02:
                row2[h2] = res
        lift2_res[t2] = row2

    return SandhiKernel(lift1=lift1, lift2_res=lift2_res)


def fit_v9_calibration(
    template_book: P.Book,
    comma_rates: Dict[str, float],
    w_12: float = 0.50,
    tau_slot: float = 1.05,
    gamma_1: float = 1.25,
    gamma_2: float = 0.85,
    sigma_bf: float = 0.34,
    comma_scale: float = 0.94,
    p_hapax_recomb: float = 0.04,
) -> V9Calibration:
    base_cal = G.fit_calibration_from_voynich(template_book, bifolio_drift_sigma=sigma_bf)

    words_lhp: Dict[Tuple[str, str, str], List[str]] = defaultdict(list)
    words_lp: Dict[Tuple[str, str], List[str]] = defaultdict(list)
    pairs_lh: Dict[Tuple[str, str], List[Tuple[str, str]]] = defaultdict(list)
    pairs_l: Dict[str, List[Tuple[str, str]]] = defaultdict(list)

    for loc in template_book.loci:
        ws = loc.clean_words()
        if not ws:
            continue
        n_w = len(ws)
        for idx, w in enumerate(ws):
            if not loc.is_prose:
                pcls = "mid"
            elif idx == 0 and not loc.is_continuation:
                pcls = "init"
            elif idx == n_w - 1 and n_w >= 2:
                pcls = "final"
            else:
                pcls = "mid"
            words_lhp[(loc.lang, loc.hand, pcls)].append(w)
            words_lp[(loc.lang, pcls)].append(w)
        if loc.is_prose:
            ps = loc.contiguous_pairs()
            pairs_lh[(loc.lang, loc.hand)].extend(ps)
            pairs_l[loc.lang].extend(ps)

    fallback_models: Dict[Tuple[str, str], CoupledSlotModel] = {}
    for lk in ("A", "B", "?"):
        for pcls in ("init", "mid", "final"):
            pool = words_lp.get((lk, pcls)) or words_lp.get((lk, "mid")) or words_lp.get(("B", "mid"))
            fallback_models[(lk, pcls)] = _build_coupled_slot_model(pool, w_12=w_12, tau_slot=tau_slot)

    slot_models: Dict[Tuple[str, str, str], CoupledSlotModel] = {}
    for (lk, hk, pcls), pool in words_lhp.items():
        if len(pool) >= 250:
            slot_models[(lk, hk, pcls)] = _build_coupled_slot_model(pool, w_12=w_12, tau_slot=tau_slot)
        else:
            slot_models[(lk, hk, pcls)] = fallback_models[(lk, pcls)]

    sandhi_fallback: Dict[str, SandhiKernel] = {}
    for lk in ("A", "B", "?"):
        pool_p = pairs_l.get(lk) or pairs_l.get("B") or pairs_l.get("A")
        sandhi_fallback[lk] = _fit_sandhi_kernel(pool_p)

    sandhi_kernels: Dict[Tuple[str, str], SandhiKernel] = {}
    for (lk, hk), pool_p in pairs_lh.items():
        if len(pool_p) >= 300:
            sandhi_kernels[(lk, hk)] = _fit_sandhi_kernel(pool_p)
        else:
            sandhi_kernels[(lk, hk)] = sandhi_fallback[lk]

    return V9Calibration(
        slot_models=slot_models,
        fallback_models=fallback_models,
        sandhi_kernels=sandhi_kernels,
        sandhi_fallback=sandhi_fallback,
        base_cal=base_cal,
        comma_rates=dict(comma_rates),
        w_12=w_12,
        tau_slot=tau_slot,
        gamma_1=gamma_1,
        gamma_2=gamma_2,
        sigma_bf=sigma_bf,
        comma_scale=comma_scale,
        p_hapax_recomb=p_hapax_recomb,
    )


def _fast_idx(rng: np.random.Generator, cdf: np.ndarray) -> int:
    u = rng.random()
    idx = int(np.searchsorted(cdf, u, side="right"))
    if idx >= len(cdf):
        idx = len(cdf) - 1
    return idx


def generate_v9(
    template: P.Book,
    cal: V9Calibration,
    seed: int,
) -> Tuple[P.Book, P.Book, Dict[str, object]]:
    rng = np.random.default_rng(seed)
    book = G._clone_skeleton(template, f"v9_classB_{seed}")

    sigma = cal.sigma_bf
    bf_s1_mult: Dict[Tuple[str, str, str, str], Dict[str, float]] = {}
    bf_s3_mult: Dict[Tuple[str, str, str, str], Dict[str, float]] = {}
    bf_model_cache: Dict[Tuple[str, str, str, str, str], Tuple[np.ndarray, Dict[str, np.ndarray]]] = {}

    def get_model(lang: str, hand: str, pcls: str) -> CoupledSlotModel:
        return cal.slot_models.get(
            (lang, hand, pcls),
            cal.fallback_models.get((lang, pcls), cal.fallback_models[("B", "mid")]),
        )

    def get_drifted(quire: str, bifolio: str, lang: str, hand: str, pcls: str):
        key = (quire, bifolio, lang, hand, pcls)
        if key in bf_model_cache:
            return bf_model_cache[key]
        mdl = get_model(lang, hand, pcls)
        bf_key = (quire, bifolio, lang, hand)
        if bf_key not in bf_s1_mult:
            bf_s1_mult[bf_key] = {}
            bf_s3_mult[bf_key] = {}
        s1m = bf_s1_mult[bf_key]
        s3m = bf_s3_mult[bf_key]
        for s1 in mdl.s1_vocab:
            if s1 not in s1m:
                s1m[s1] = float(math.exp(rng.normal(0.0, sigma)))
        for s3 in mdl.s3_vocab:
            if s3 not in s3m:
                s3m[s3] = float(math.exp(rng.normal(0.0, sigma)))

        h2_mass = np.empty(len(mdl.h2_vals), dtype=np.float64)
        word_cdfs: Dict[str, np.ndarray] = {}
        for idx_h, h2 in enumerate(mdl.h2_vals):
            base_p = mdl.h2_word_probs[h2]
            s1s = mdl.h2_word_s1[h2]
            s3s = mdl.h2_word_s3[h2]
            mults = np.fromiter((s1m[a] * s3m[c] for a, c in zip(s1s, s3s)), dtype=np.float64, count=len(base_p))
            w_p = base_p * mults
            s_w = float(w_p.sum())
            if s_w <= 0:
                w_p = base_p
                s_w = 1.0
            h2_mass[idx_h] = mdl.h2_probs[idx_h] * s_w
            word_cdfs[h2] = np.cumsum(w_p / s_w)

        h2_mass /= max(1e-12, float(h2_mass.sum()))
        bf_model_cache[key] = (h2_mass, word_cdfs)
        return bf_model_cache[key]

    g1 = cal.gamma_1
    g2 = cal.gamma_2
    p_hap = cal.p_hapax_recomb

    for loc in book.loci:
        kern = cal.sandhi_kernels.get(
            (loc.lang, loc.hand),
            cal.sandhi_fallback.get(loc.lang, cal.sandhi_fallback["B"]),
        )
        n_segs = len(loc.segments)
        total_slots = sum(len(seg) for seg in loc.segments)
        flat_idx = 0

        for s_idx, seg in enumerate(loc.segments):
            prev_w: Optional[str] = None
            for j, slot in enumerate(seg):
                g_idx = flat_idx + j
                if slot is None:
                    prev_w = None
                    continue
                if not loc.is_prose:
                    pcls = "mid"
                elif g_idx == 0 and not loc.is_continuation:
                    pcls = "init"
                elif g_idx == total_slots - 1 and total_slots >= 2:
                    pcls = "final"
                else:
                    pcls = "mid"

                mdl = get_model(loc.lang, loc.hand, pcls)
                h2_base_probs, word_cdfs = get_drifted(loc.quire, loc.bifolio, loc.lang, loc.hand, pcls)

                if prev_w is not None and loc.is_prose and (g1 > 1e-6 or g2 > 1e-6):
                    t1 = prev_w[-1:]
                    t2 = prev_w[-2:]
                    row1 = kern.lift1.get(t1)
                    row2 = kern.lift2_res.get(t2)
                    if row1 or row2:
                        weights = h2_base_probs.copy()
                        for idx_h, h2 in enumerate(mdl.h2_vals):
                            lv = 0.0
                            if row1:
                                lv += g1 * row1.get(h2[:1], 0.0)
                            if row2:
                                lv += g2 * row2.get(h2, 0.0)
                            if lv != 0.0:
                                weights[idx_h] *= math.exp(lv)
                        z = float(weights.sum())
                        h2_cdf = np.cumsum(weights / z) if z > 0 else np.cumsum(h2_base_probs)
                    else:
                        h2_cdf = np.cumsum(h2_base_probs)
                else:
                    h2_cdf = np.cumsum(h2_base_probs)

                h2 = mdl.h2_vals[_fast_idx(rng, h2_cdf)]
                w_idx = _fast_idx(rng, word_cdfs[h2])
                w = mdl.h2_words[h2][w_idx]

                # Mild productive slot-end recombination on longer words (reproduces Voynich hapax tail & I1 k*=2)
                if p_hap > 0.0 and len(w) >= 5 and rng.random() < p_hap:
                    # Preserve w[:2] (sandhi head) and swap/extend internal glyph minimally
                    s1, s2, s3 = decompose_3slot(w)
                    if s2 and len(s1) >= 1:
                        alt_w = mdl.h2_words[h2][int(rng.integers(0, len(mdl.h2_words[h2])))]
                        _, _, alt_s3 = decompose_3slot(alt_w)
                        cand = s1 + s2 + alt_s3
                        if 3 <= len(cand) <= 10:
                            w = cand

                is_sp_end = (s_idx == n_segs - 1 and j == len(seg) - 1 and loc.is_short_para)
                if (is_sp_end and rng.random() < 0.30 or not loc.is_prose) and w.startswith("qo") and len(w) > 2:
                    w = w[1:]

                seg[j] = w
                prev_w = w
            flat_idx += len(seg)

    if cal.apply_calligraphy:
        _apply_v9_calligraphic_margins(book, cal.base_cal, rng)

    # Simulate uncertain comma separators ',' and build strict_dot view
    book_strict = copy.deepcopy(book)
    book_strict.name = f"v9_classB_{seed}_strict_dot"
    tot_p = 0
    c_p = 0
    by_cat = {k: [0, 0] for k in ("both_short", "short_left", "short_right", "both_long")}

    for loc_s in book_strict.loci:
        if not loc_s.is_prose:
            continue
        new_segs: List[List[Optional[str]]] = []
        for seg in loc_s.segments:
            if len(seg) <= 1:
                new_segs.append(seg)
                continue
            cur: List[Optional[str]] = [seg[0]]
            for j in range(1, len(seg)):
                a, b = seg[j - 1], seg[j]
                if a is not None and b is not None:
                    la, lb = len(a) <= 2, len(b) <= 2
                    cat = "both_short" if (la and lb) else ("short_left" if la else ("short_right" if lb else "both_long"))
                    p_c = min(0.95, cal.comma_rates.get(cat, 0.04) * cal.comma_scale)
                    is_comma = rng.random() < p_c
                    tot_p += 1
                    by_cat[cat][1] += 1
                    if is_comma:
                        c_p += 1
                        by_cat[cat][0] += 1
                        new_segs.append(cur)
                        cur = [b]
                        continue
                cur.append(b)
            new_segs.append(cur)
        loc_s.segments = new_segs

    comma_stats = {
        "total_pairs": tot_p,
        "comma_pairs": c_p,
        "comma_rate": round(c_p / max(1, tot_p), 5),
        "by_len_cat": {k: round(v[0] / max(1, v[1]), 5) for k, v in by_cat.items()},
    }
    return book, book_strict, comma_stats


def _apply_v9_calligraphic_margins(book: P.Book, cal: G.GeneratorCalibration, rng: np.random.Generator) -> None:
    dys_pool = ("d", "y", "s")
    dys_cdf = np.array([0.45, 0.80, 1.00], dtype=np.float64)

    for loc in book.loci:
        if not loc.is_prose:
            continue
        segs = loc.segments
        n_segs = len(segs)
        for s_idx, seg in enumerate(segs):
            if not seg:
                continue
            first_w = seg[0]
            if first_w is not None:
                if s_idx == 0 and not loc.is_continuation and loc.is_p0 and loc.is_para_start:
                    if first_w[0] not in "pf" and rng.random() < cal.p_para_top_pf * 0.5:
                        g = "p" if rng.random() < 0.72 else "f"
                        first_w = g + (first_w[1:] if first_w[0] in "kt" else first_w)
                elif s_idx > 0 and loc.has_draw_break:
                    if first_w.startswith("qo") and rng.random() < 0.70:
                        first_w = first_w[1:]
                    if first_w[0] not in "dys" and rng.random() < 0.35:
                        first_w = dys_pool[_fast_idx(rng, dys_cdf)] + first_w
                seg[0] = first_w

            last_w = seg[-1]
            if last_w is not None:
                if s_idx < n_segs - 1 and loc.has_draw_break:
                    if rng.random() < cal.p_before_draw_elide_e:
                        last_w = G._elide_e(last_w)
                    if last_w.endswith("n") and rng.random() < 0.08:
                        last_w = last_w[:-1] + "m"
                elif s_idx == n_segs - 1 and loc.is_p0 and len(loc.clean_words()) >= 2:
                    if loc.is_margin_wrap or loc.is_margin_para:
                        if rng.random() < cal.p_margin_elide_e:
                            last_w = G._elide_e(last_w)
                        last_w = G._apply_mg_allograph(last_w, rng, cal.p_margin_mg, strong_margin=True)
                    elif loc.is_short_para:
                        last_w = G._apply_mg_allograph(last_w, rng, cal.p_short_para_mg, strong_margin=False)
                    elif loc.is_wrap:
                        last_w = G._apply_mg_allograph(last_w, rng, 0.13, strong_margin=False)
                seg[-1] = last_w
