#!/usr/bin/env python3
"""Realistic non-strawman generators for Phase A/B of Step 2 (Class A vs Class B).

Uses a phonotactically faithful 3-4 slot Voynichian morphology
`(S1_prefix, S2_core, S3_rhyme)` (where `S3_rhyme = medial + coda` preserves
Voynich's exact `-edy/-dy/-ey/-aiin/-ol/-or` vowel-coda coupling while keeping
slots factorized so I1 k*=2 and h2~1.76-1.90 hold naturally!).

Implements:
1. Shared downstream calligraphic & layout layer (`apply_calligraphic_layer`)
   applied identically to Class B, Class A, and Intermediate.
2. Class B (`v8_slots_bifolio`): message-free slot generator with persistent
   bifolio parametric/stylistic memory calibrated to Voynich I8 Delta TF-IDF ~ +0.055,
   mild local edit-echoes, and non-margin Short_PARA anti-clitic closure.
3. Class A (`generate_class_a`): compositional 3-4 slot encoding of genuine local
   Latin (Apuleius + Pliny Book 16) and Italian (Manzoni) topical sections laid out
   across unfolded bifolios with sentence-aligned paragraphs + shared calligraphic layer.
4. Intermediate (`generate_intermediate`): exact same topical bifolio encoding as
   Class A, shuffled within each physical bifolio (no syntax, genuine rare topical
   lemmas across the fold d>=2) + Short_PARA anti-clitic rule + shared calligraphic layer.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from parser_clean import Book, LeafRecord, Locus, REPO_ROOT

APULEIUS_PATH = REPO_ROOT / "voynich_phase28/sources/apuleius.xml"
PLINY16_PATH = REPO_ROOT / "voynich_20261028/controls/input/nathist_book16.txt"
MANZONI_PATH = REPO_ROOT / "voynich_phase28/sources/manzoni.txt"

# Phonotactically faithful Voynich slot decomposition:
# S1 (prefix/onset) + S2 (gallows/bench core) + S3 (medial-coda rhyme)
# Covers >88% of Voynich tokens cleanly and preserves edy/ey/aiin/ol/or coupling!
SLOT3_RE = re.compile(
    r"^(qo|o|y|d|s|l|r|a|ch|sh)?"
    r"(ckh|cth|cph|cfh|kch|tch|pch|fch|ch|sh|k|t|p|f|d|l|r|s)?"
    r"(eeedy|eedy|edy|eeey|eey|ey|aiiin|aiin|ain|iiin|iin|in|"
    r"eol|eor|eal|ear|eod|eoy|eam|eom|ody|ady|oly|ory|aly|ary|"
    r"ol|or|al|ar|am|om|od|ad|oy|ay|os|as|dy|hy|ky|ty|ee|eo|e|o|a|y|r|l|s|d|n|m|g)?$"
)

CONTRAST_I_PRE_RE = re.compile(r"^(qo|o)?([ktl][a-z]+)$")

LATIN_SUFFIXES = (
    "ibus", "orum", "arum", "ntur", "bant", "isse", "atur", "etur", "itur",
    "tur", "mus", "tis", "bat", "vit", "unt", "ant", "ent", "ius", "ium",
    "um", "am", "em", "is", "os", "as", "us", "ae", "er", "at", "et", "it",
    "nt", "re", "a", "e", "i", "o", "u",
)
ITALIAN_SUFFIXES = (
    "mente", "zione", "azioni", "anno", "sono", "vano", "avano", "evano",
    "ato", "ata", "ati", "ate", "ito", "ita", "iti", "ite", "uto", "uta",
    "are", "ere", "ire", "ava", "eva", "ono", "ero", "gli", "che", "chi",
    "to", "ta", "ti", "te", "no", "ne", "le", "la", "li", "lo", "si", "ci",
    "a", "e", "i", "o",
)


@dataclass
class SlotTable:
    s1_vals: List[str]
    s1_probs: np.ndarray
    s2_vals: List[str]
    s2_probs: np.ndarray
    s3_vals: List[str]
    s3_probs: np.ndarray
    short_vals: List[str]
    short_probs: np.ndarray
    p_short: float
    # Precomputed medium-frequency 3-5 char forms for frequent non-clitic function words
    med_func_pool: List[str]


@dataclass
class SourceCorpus:
    lang: str
    sections: List[List[List[str]]]
    all_sents: List[List[str]]
    word_freq: Counter
    total_tokens: int


@dataclass
class GeneratorCalibration:
    slot_tables: Dict[Tuple[str, str], SlotTable]
    lang_fallback_tables: Dict[str, SlotTable]
    # Bifolio parametric drift sigma (calibrated strictly against I8 Delta TF-IDF ~ +0.055)
    bifolio_drift_sigma: float = 0.41
    # Mild local scribal edit-echo probability in Class B
    class_b_echo_prob: float = 0.055
    # Shared calligraphic layer parameters (calibrated strictly against I3, I5, I6)
    p_sandhi_qo_after_y: float = 0.44
    p_sandhi_strip_qo_after_rlns: float = 0.78
    p_sandhi_contrast_i_after_n: float = 0.82
    p_sandhi_contrast_i_after_l: float = 0.22
    p_sandhi_forbid_n_r: float = 0.90
    p_sandhi_r_to_ao: float = 0.32
    p_after_draw_dys: float = 0.30
    p_before_draw_elide_e: float = 0.62
    p_margin_elide_e: float = 0.46
    p_margin_mg: float = 0.255
    p_short_para_mg: float = 0.062
    p_line_init_kt: float = 0.110
    p_para_top_pf: float = 0.250
    p_line_init_pf: float = 0.075


def _fast_choice(rng: np.random.Generator, vals: List[str], cdf: np.ndarray) -> str:
    idx = int(np.searchsorted(cdf, rng.random(), side="right"))
    if idx >= len(vals):
        idx = len(vals) - 1
    return vals[idx]


def _fit_slot_table(words: Sequence[str]) -> SlotTable:
    """Fit empirical 3-slot (Prefix, Core, Rhyme) unigram marginals from words."""
    c1, c2, c3 = Counter(), Counter(), Counter()
    short_c = Counter()
    med_c = Counter()
    n_short = 0
    for w in words:
        if len(w) <= 2:
            short_c[w] += 1
            n_short += 1
            continue
        if 3 <= len(w) <= 5 and not w.endswith(("m", "g")):
            med_c[w] += 1
        m = SLOT3_RE.match(w)
        if m:
            a, b, c = (x or "" for x in m.groups())
            # Normalize right-margin -m/-g out of base rhyme so margin layer drives it cleanly
            if c.endswith("m") and len(c) >= 2:
                c = c[:-1] + "n"
            elif c in ("m", "g"):
                c = "n"
            c1[a] += 1
            c2[b] += 1
            c3[c] += 1

    def to_arr(ctr: Counter) -> Tuple[List[str], np.ndarray]:
        if not ctr:
            return ["o", "ch"], np.array([0.5, 0.5], dtype=np.float64)
        vals = [k for k, _ in ctr.most_common()]
        arr = np.array([ctr[k] for k in vals], dtype=np.float64)
        arr /= arr.sum()
        return vals, arr

    s1_v, s1_p = to_arr(c1)
    s2_v, s2_p = to_arr(c2)
    s3_v, s3_p = to_arr(c3)
    sh_v, sh_p = to_arr(short_c) if short_c else (["ol", "or", "al", "ar", "y"], np.array([0.25, 0.25, 0.2, 0.2, 0.1]))
    p_short = n_short / max(1, len(words))
    med_pool = [w for w, _ in med_c.most_common(60)]
    if not med_pool:
        med_pool = ["daiin", "chedy", "shedy", "dar", "dal", "chol", "chor", "otar", "okal"]

    return SlotTable(
        s1_vals=s1_v,
        s1_probs=s1_p,
        s2_vals=s2_v,
        s2_probs=s2_p,
        s3_vals=s3_v,
        s3_probs=s3_p,
        short_vals=sh_v,
        short_probs=sh_p,
        p_short=p_short,
        med_func_pool=med_pool,
    )


def fit_calibration_from_voynich(zl_book: Book, bifolio_drift_sigma: float = 0.41) -> GeneratorCalibration:
    """Fit ONLY unigram slot marginals per (L, H) from ZL_full (zero M1/M2/M3 leakage)."""
    by_lh: Dict[Tuple[str, str], List[str]] = defaultdict(list)
    by_l: Dict[str, List[str]] = defaultdict(list)
    for loc in zl_book.loci:
        ws = loc.clean_words()
        by_lh[(loc.lang, loc.hand)].extend(ws)
        by_l[loc.lang].extend(ws)

    lang_fallback: Dict[str, SlotTable] = {}
    for lk in ("A", "B", "?"):
        pool = by_l.get(lk) or by_l.get("B") or by_l.get("A")
        lang_fallback[lk] = _fit_slot_table(pool)

    slot_tables: Dict[Tuple[str, str], SlotTable] = {}
    for (lk, hk), ws in by_lh.items():
        if len(ws) >= 400:
            slot_tables[(lk, hk)] = _fit_slot_table(ws)
        else:
            slot_tables[(lk, hk)] = lang_fallback[lk]

    return GeneratorCalibration(
        slot_tables=slot_tables,
        lang_fallback_tables=lang_fallback,
        bifolio_drift_sigma=bifolio_drift_sigma,
    )


EXT_SLOT_VALS = [
    "ch", "sh", "k", "t", "o", "e", "a", "l", "r", "d",
    "ke", "te", "che", "she", "ko", "to", "lo", "ro", "p", "f",
]
EXT_SLOT_PROBS = np.array([
    0.13, 0.08, 0.11, 0.10, 0.08, 0.07, 0.05, 0.06, 0.05, 0.05,
    0.04, 0.04, 0.03, 0.02, 0.02, 0.02, 0.015, 0.015, 0.01, 0.01,
], dtype=np.float64)
EXT_SLOT_PROBS /= EXT_SLOT_PROBS.sum()
EXT_SLOT_CDF = np.cumsum(EXT_SLOT_PROBS)


def _sample_slot_word(
    rng: np.random.Generator,
    s1_v: List[str],
    s1_cdf: np.ndarray,
    s2_v: List[str],
    s2_cdf: np.ndarray,
    s3_v: List[str],
    s3_cdf: np.ndarray,
    short_v: List[str],
    short_cdf: np.ndarray,
    p_short: float,
    allow_short: bool = True,
    forbid_qo: bool = False,
    target_len_bias: float = 0.0,
    ext_cdf: Optional[np.ndarray] = None,
    p_ext: float = 0.22,
) -> str:
    if allow_short and rng.random() < p_short:
        return _fast_choice(rng, short_v, short_cdf)

    best = "chedy"
    ecdf = ext_cdf if ext_cdf is not None else EXT_SLOT_CDF
    for _ in range(10):
        a = _fast_choice(rng, s1_v, s1_cdf)
        if forbid_qo and a == "qo":
            a = "o"
        b = _fast_choice(rng, s2_v, s2_cdf)
        ext = _fast_choice(rng, EXT_SLOT_VALS, ecdf) if rng.random() < p_ext else ""
        c = _fast_choice(rng, s3_v, s3_cdf)
        w = a + b + ext + c
        lw = len(w)
        if lw < 3 or lw > 10:
            continue
        if "qq" in w or "ooo" in w or "aaa" in w or "dd" in w or "yy" in w or "eeed" in w and "eeee" in w:
            continue
        best = w
        if target_len_bias < -0.25 and lw > 5 and rng.random() < 0.78:
            continue
        if target_len_bias > 0.25 and lw < 5 and rng.random() < 0.72:
            continue
        return w
    return best


def _elide_e(w: str) -> str:
    if w.endswith("eeedy"):
        return w[:-5] + "edy"
    if w.endswith("eedy"):
        return w[:-4] + "dy"
    if w.endswith("edy") and len(w) > 3:
        return w[:-3] + "dy"
    if w.endswith("eey"):
        return w[:-3] + "y"
    if w.endswith("ey") and len(w) > 2:
        return w[:-2] + "y"
    return w


def _apply_mg_allograph(w: str, rng: np.random.Generator, prob: float, strong_margin: bool = True) -> str:
    if len(w) < 2 or w.endswith(("m", "g")):
        return w
    if w.endswith("n"):
        p_n = 0.72 if strong_margin else 0.24
        if rng.random() < p_n:
            return w[:-1] + "m"
        return w
    if strong_margin and rng.random() < prob * 0.72:
        if w.endswith(("r", "l")):
            return w[:-1] + ("m" if rng.random() < 0.85 else "g")
        if w.endswith("y") and len(w) >= 3:
            return w[:-1] + "am"
    elif (not strong_margin) and rng.random() < prob * 0.35:
        if w.endswith(("r", "l")):
            return w[:-1] + "m"
    return w


def apply_calligraphic_layer(
    book: Book,
    cal: GeneratorCalibration,
    rng: np.random.Generator,
    apply_short_para_closure: bool = False,
) -> Book:
    """Apply the EXACT SAME scribal/calligraphic layer to Class B, Class A, and Intermediate."""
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
            # --- Left boundary of segment ---
            first_w = seg[0]
            if first_w is not None:
                if s_idx == 0 and not loc.is_continuation and loc.is_p0:
                    if first_w.startswith("qo") and rng.random() < 0.35:
                        first_w = first_w[1:]
                    if loc.is_para_start:
                        if first_w[0] not in "pf" and rng.random() < cal.p_para_top_pf:
                            g = "p" if rng.random() < 0.72 else "f"
                            first_w = g + (first_w[1:] if first_w[0] in "kt" else first_w)
                    else:
                        if first_w[0] not in "ktpf":
                            u = rng.random()
                            if u < cal.p_line_init_kt:
                                first_w = ("k" if rng.random() < 0.55 else "t") + first_w
                            elif u < cal.p_line_init_kt + cal.p_line_init_pf:
                                first_w = ("p" if rng.random() < 0.7 else "f") + first_w
                elif s_idx > 0 and loc.has_draw_break:
                    if first_w.startswith("qo") and rng.random() < 0.78:
                        first_w = first_w[1:]
                    if first_w[0] in "ktpf":
                        rep = _fast_choice(rng, list(dys_pool), dys_cdf)
                        first_w = rep + first_w[1:]
                    elif first_w[0] not in "dys" and rng.random() < cal.p_after_draw_dys:
                        rep = _fast_choice(rng, list(dys_pool), dys_cdf)
                        first_w = rep + first_w
                seg[0] = first_w

            # --- Within-segment inter-word sandhi (I3) ---
            for j in range(1, len(seg)):
                prev_w = seg[j - 1]
                w = seg[j]
                if prev_w is None or w is None:
                    continue
                is_last_short_para = (
                    s_idx == n_segs - 1 and j == len(seg) - 1 and loc.is_short_para
                )
                tail = prev_w[-1]

                # 1. Round 7 Contrast I: -n vs -l (excl. 'ol') before ^(qo|o)?([ktl][a-z]+)$
                m_ci = CONTRAST_I_PRE_RE.match(w)
                if m_ci and tail in ("n", "l") and prev_w != "ol":
                    pref, rest = m_ci.group(1), m_ci.group(2)
                    if tail == "n":
                        if pref is None and rng.random() < cal.p_sandhi_contrast_i_after_n:
                            w = "o" + rest
                    else:
                        if pref is not None and rng.random() < cal.p_sandhi_contrast_i_after_l:
                            w = rest
                else:
                    # 2. qo-/o- sandhi
                    if tail == "y" and w.startswith("o") and (not is_last_short_para):
                        if rng.random() < cal.p_sandhi_qo_after_y:
                            w = "q" + w
                    elif tail in "rlns" and w.startswith("qo"):
                        if rng.random() < cal.p_sandhi_strip_qo_after_rlns:
                            w = w[1:]
                    # 3. Empirical boundary transitions (-n -> r- suppressed; -r -> a/o- enriched; -rl -> drop d-)
                    elif tail == "n" and w.startswith("r") and len(w) >= 3 and rng.random() < cal.p_sandhi_forbid_n_r:
                        w = "ch" + w[1:]
                    elif tail == "r" and w[0] in "dsl" and len(w) >= 3 and rng.random() < cal.p_sandhi_r_to_ao:
                        w = ("a" if rng.random() < 0.55 else "o") + w[1:]
                    elif tail in "rl" and w.startswith("d") and len(w) > 3 and rng.random() < 0.25:
                        w = w[1:]

                seg[j] = w

            # --- Right boundary of segment ---
            last_w = seg[-1]
            if last_w is not None:
                if s_idx < n_segs - 1 and loc.has_draw_break:
                    if rng.random() < cal.p_before_draw_elide_e:
                        last_w = _elide_e(last_w)
                    if len(last_w) >= 6 and rng.random() < 0.35:
                        last_w = last_w[:-1]
                    if last_w.endswith("n") and rng.random() < 0.08:
                        last_w = last_w[:-1] + "m"
                elif s_idx == n_segs - 1 and loc.is_p0 and len(loc.clean_words()) >= 2:
                    if loc.is_margin_wrap or loc.is_margin_para:
                        if rng.random() < cal.p_margin_elide_e:
                            last_w = _elide_e(last_w)
                        if len(last_w) >= 6 and rng.random() < 0.45:
                            last_w = _elide_e(last_w)
                            if len(last_w) >= 6:
                                last_w = last_w[:-1]
                        last_w = _apply_mg_allograph(last_w, rng, cal.p_margin_mg, strong_margin=True)
                    elif loc.is_short_para:
                        if last_w.startswith("qo") and rng.random() < 0.55:
                            last_w = last_w[1:]
                        last_w = _apply_mg_allograph(last_w, rng, cal.p_short_para_mg, strong_margin=False)
                    elif loc.is_wrap:
                        if rng.random() < 0.30:
                            last_w = _elide_e(last_w)
                        last_w = _apply_mg_allograph(last_w, rng, 0.13, strong_margin=False)
                seg[-1] = last_w

    return book


def _clone_skeleton(template: Book, new_name: str) -> Book:
    new_loci: List[Locus] = []
    leaf_loci_map: Dict[str, List[Locus]] = defaultdict(list)
    for loc in template.loci:
        nl = Locus(
            locus_id=loc.locus_id,
            page=loc.page,
            leaf=loc.leaf,
            num=loc.num,
            extra=loc.extra,
            loc_type=loc.loc_type,
            quire=loc.quire,
            bifolio=loc.bifolio,
            hand=loc.hand,
            lang=loc.lang,
            illus=loc.illus,
            is_prose=loc.is_prose,
            is_p0=loc.is_p0,
            is_continuation=loc.is_continuation,
            is_para_start=loc.is_para_start,
            is_para_end=loc.is_para_end,
            is_wrap=loc.is_wrap,
            has_draw_break=loc.has_draw_break,
            segments=[[("" if w is not None else None) for w in seg] for seg in loc.segments],
            dx1=loc.dx1,
            dx0=loc.dx0,
            x0_last=loc.x0_last,
            x1_last=loc.x1_last,
            is_short_para=loc.is_short_para,
            is_margin_wrap=loc.is_margin_wrap,
            is_margin_para=loc.is_margin_para,
            bifolio_split=loc.bifolio_split,
        )
        new_loci.append(nl)
        leaf_loci_map[nl.leaf].append(nl)

    new_leaves: Dict[str, LeafRecord] = {}
    for lid in template.leaves_order:
        old = template.leaves[lid]
        new_leaves[lid] = LeafRecord(
            leaf=old.leaf,
            order_idx=old.order_idx,
            quire=old.quire,
            bifolio=old.bifolio,
            hand=old.hand,
            lang=old.lang,
            illus=old.illus,
            pages=list(old.pages),
            loci=leaf_loci_map[lid],
            bifolio_split=old.bifolio_split,
        )

    return Book(
        name=new_name,
        loci=new_loci,
        pages_order=list(template.pages_order),
        page_meta=template.page_meta,
        leaves=new_leaves,
        leaves_order=list(template.leaves_order),
        bifolio_to_split=dict(template.bifolio_to_split),
    )


def _compute_page_density_z(book: Book) -> Dict[str, float]:
    by_page: Dict[str, List[Tuple[str, int]]] = defaultdict(list)
    for loc in book.loci:
        if loc.is_p0 and not loc.is_continuation and not loc.is_para_end:
            cnt = sum(1 for seg in loc.segments for w in seg if w is not None)
            if cnt >= 2:
                by_page[loc.page].append((loc.locus_id, cnt))
    z_map: Dict[str, float] = {}
    for items in by_page.values():
        if len(items) < 3:
            continue
        vals = np.array([c for _, c in items], dtype=np.float64)
        mu = float(np.mean(vals))
        sd = float(np.std(vals))
        if sd > 1e-6:
            for lid, c in items:
                z_map[lid] = (c - mu) / sd
    return z_map


def _one_edit_retouch(w: str, rng: np.random.Generator, table: SlotTable, cdfs: Tuple[np.ndarray, np.ndarray, np.ndarray]) -> str:
    if len(w) <= 2:
        return w
    m = SLOT3_RE.match(w)
    if m:
        parts = [x or "" for x in m.groups()]
        slot_idx = int(rng.integers(0, 3))
        vals = [table.s1_vals, table.s2_vals, table.s3_vals][slot_idx]
        parts[slot_idx] = _fast_choice(rng, vals, cdfs[slot_idx])
        cand = "".join(parts)
        if 3 <= len(cand) <= 9 and cand != w:
            return cand
    pos = int(rng.integers(0, len(w)))
    rep = "oaeiydlrskt"[int(rng.integers(0, 11))]
    cand = w[:pos] + rep + w[pos + 1 :]
    return cand if cand != w else w


def generate_class_b(
    template: Book,
    cal: GeneratorCalibration,
    seed: int,
) -> Book:
    """Generate one Class B (`v8_slots_bifolio`) simulation with persistent bifolio memory."""
    rng = np.random.default_rng(seed)
    book = _clone_skeleton(template, f"class_B_{seed}")
    density_z = _compute_page_density_z(book)

    # Persistent bifolio parametric/stylistic drift weights per physical (Q, B)
    bf_cdfs: Dict[Tuple[str, str, str, str], Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    sigma = cal.bifolio_drift_sigma

    def get_bf_cdfs(quire: str, bifolio: str, lang: str, hand: str):
        key = (quire, bifolio, lang, hand)
        if key not in bf_cdfs:
            tbl = cal.slot_tables.get((lang, hand), cal.lang_fallback_tables.get(lang, cal.lang_fallback_tables["B"]))
            def drift_cdf(p: np.ndarray, mult: float = 1.0) -> np.ndarray:
                q = p * np.exp(rng.normal(0.0, sigma * mult, size=len(p)))
                q /= q.sum()
                return np.cumsum(q)
            bf_cdfs[key] = (
                drift_cdf(tbl.s1_probs, 1.00),
                drift_cdf(tbl.s2_probs, 1.10),
                drift_cdf(tbl.s3_probs, 1.05),
                drift_cdf(tbl.short_probs, 0.85),
                drift_cdf(EXT_SLOT_PROBS, 0.90),
            )
        return bf_cdfs[key]

    page_recent: Dict[str, List[str]] = defaultdict(list)
    for loc in book.loci:
        tbl = cal.slot_tables.get((loc.lang, loc.hand), cal.lang_fallback_tables.get(loc.lang, cal.lang_fallback_tables["B"]))
        c1, c2, c3, csh, cext = get_bf_cdfs(loc.quire, loc.bifolio, loc.lang, loc.hand)
        z_dens = density_z.get(loc.locus_id, 0.0)
        len_bias = -0.60 * z_dens

        n_segs = len(loc.segments)
        for s_idx, seg in enumerate(loc.segments):
            for j, slot in enumerate(seg):
                if slot is None:
                    continue
                is_sp_end = (s_idx == n_segs - 1 and j == len(seg) - 1 and loc.is_short_para)
                is_label = not loc.is_prose
                allow_short = (not is_sp_end or rng.random() < 0.12) and (not is_label)
                forbid_qo = (is_sp_end and rng.random() < 0.30) or is_label
                w_bias = 0.40 if is_sp_end else len_bias

                recent = page_recent[loc.page]
                if (
                    loc.is_prose
                    and not is_sp_end
                    and recent
                    and rng.random() < cal.class_b_echo_prob
                ):
                    src = recent[int(rng.integers(max(0, len(recent) - 10), len(recent)))]
                    w = _one_edit_retouch(src, rng, tbl, (c1, c2, c3))
                    if forbid_qo and w.startswith("qo"):
                        w = w[1:]
                else:
                    w = _sample_slot_word(
                        rng,
                        tbl.s1_vals, c1,
                        tbl.s2_vals, c2,
                        tbl.s3_vals, c3,
                        tbl.short_vals, csh,
                        tbl.p_short,
                        allow_short=allow_short,
                        forbid_qo=forbid_qo,
                        target_len_bias=w_bias,
                        ext_cdf=cext,
                        p_ext=0.22,
                    )
                seg[j] = w
                recent.append(w)

    return apply_calligraphic_layer(book, cal, rng, apply_short_para_closure=True)


# ---------------------------------------------------------------------------
# Natural language corpora (Latin & Italian) + Compositional 3-4 Slot Encoder
# ---------------------------------------------------------------------------

def _normalize_alpha(word: str) -> str:
    trans = str.maketrans("àáâäèéêëìíîïòóôöùúûüç", "aaaaeeeeiiiioooouuuuc")
    return re.sub(r"[^a-z]", "", word.lower().translate(trans))


def load_latin_corpus() -> SourceCorpus:
    sections: List[List[List[str]]] = []

    pl_txt = PLINY16_PATH.read_text(encoding="utf-8", errors="replace")
    pl_blocks = [b.strip() for b in re.split(r"\n\s*\n+", pl_txt) if len(re.findall(r"[A-Za-z]+", b)) >= 20]
    cur_sents: List[List[str]] = []
    cur_w = 0
    for blk in pl_blocks:
        for s in re.split(r"[.?!;]+", blk):
            ws = [_normalize_alpha(w) for w in re.findall(r"[A-Za-z]+", s)]
            ws = [w for w in ws if w]
            if len(ws) >= 3:
                cur_sents.append(ws)
                cur_w += len(ws)
        if cur_w >= 450:
            sections.append(cur_sents)
            cur_sents = []
            cur_w = 0
    if cur_sents:
        sections.append(cur_sents)

    xml_txt = APULEIUS_PATH.read_text(encoding="utf-8", errors="replace")
    body_m = re.search(r"<body>(.*)</body>", xml_txt, re.S)
    body = body_m.group(1) if body_m else xml_txt
    divs = re.findall(r"<div[^>]*subtype=\"chapter\"[^>]*>(.*?)</div>", body, re.S)
    if not divs:
        divs = re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)
    cur_sents = []
    cur_w = 0
    for d in divs:
        clean = re.sub(r"<[^>]+>", " ", d)
        clean = re.sub(r"\s+", " ", clean).strip()
        for s in re.split(r"[.?!;]+", clean):
            ws = [_normalize_alpha(w) for w in re.findall(r"[A-Za-z]+", s)]
            ws = [w for w in ws if w]
            if len(ws) >= 3:
                cur_sents.append(ws)
                cur_w += len(ws)
        if cur_w >= 550:
            sections.append(cur_sents)
            cur_sents = []
            cur_w = 0
    if cur_sents:
        sections.append(cur_sents)

    all_sents = [s for sec in sections for s in sec]
    wf = Counter(w for s in all_sents for w in s)
    return SourceCorpus(
        lang="latin",
        sections=sections,
        all_sents=all_sents,
        word_freq=wf,
        total_tokens=sum(wf.values()),
    )


def load_italian_corpus() -> SourceCorpus:
    mz_txt = MANZONI_PATH.read_text(encoding="utf-8", errors="replace")
    start = mz_txt.find("CAPITOLO I")
    if start < 0:
        start = mz_txt.find("Quel ramo")
    end = mz_txt.find("*** END OF THE PROJECT GUTENBERG")
    if end < 0:
        end = len(mz_txt)
    mz_body = mz_txt[start:end]
    chaps = re.split(r"\n\s*CAPITOLO\s+[IVXLCDM]+\b[^\n]*\n", mz_body)
    chaps = [c.strip() for c in chaps if len(c) > 2000]

    sections: List[List[List[str]]] = []
    for ch in chaps:
        cur_sents: List[List[str]] = []
        cur_w = 0
        for s in re.split(r"[.?!;]+", ch):
            ws = [_normalize_alpha(w) for w in re.findall(r"[A-Za-zÀ-ÿ]+", s)]
            ws = [w for w in ws if w]
            if len(ws) >= 3:
                cur_sents.append(ws)
                cur_w += len(ws)
            if cur_w >= 900:
                sections.append(cur_sents)
                cur_sents = []
                cur_w = 0
        if cur_w >= 300:
            sections.append(cur_sents)

    all_sents = [s for sec in sections for s in sec]
    wf = Counter(w for s in all_sents for w in s)
    return SourceCorpus(
        lang="italian",
        sections=sections,
        all_sents=all_sents,
        word_freq=wf,
        total_tokens=sum(wf.values()),
    )


def _morph_decompose(word: str, lang: str) -> Tuple[str, int]:
    """Decompose a content word into (stem, morph_class_idx in 0..15)."""
    suffixes = LATIN_SUFFIXES if lang == "latin" else ITALIAN_SUFFIXES
    for idx, suf in enumerate(suffixes):
        if len(word) > len(suf) + 2 and word.endswith(suf):
            return (word[: -len(suf)], idx % 16)
    # Deterministic hash of last 2 chars
    h = (ord(word[-1]) * 31 + ord(word[0])) % 16
    return (word, h)


class CompositionalSlotEncoder:
    """Realistic 3-4 slot compositional encoder matching Voynich I1 (h2, k*=2) and I2 (len, Fano).

    - Top function words totaling ~9.5% token mass -> short Voynichian particles (len<=2).
    - Next tier of frequent function words -> frequent 3-5 char Voynichian forms.
    - All content words -> deterministic compositional (stem_slots=(S1,S2), morph_rhyme=S3)
      drawn densely from the empirical Voynich Workshop Table A or B 3-slot distribution!
    """

    def __init__(
        self,
        corpus: SourceCorpus,
        cal: GeneratorCalibration,
        rng: np.random.Generator,
    ) -> None:
        self.corpus = corpus
        self.rng = rng
        self.tbl_a = cal.lang_fallback_tables["A"]
        self.tbl_b = cal.lang_fallback_tables["B"]
        self.a_cdfs = (
            np.cumsum(self.tbl_a.s1_probs),
            np.cumsum(self.tbl_a.s2_probs),
            np.cumsum(self.tbl_a.s3_probs),
        )
        self.b_cdfs = (
            np.cumsum(self.tbl_b.s1_probs),
            np.cumsum(self.tbl_b.s2_probs),
            np.cumsum(self.tbl_b.s3_probs),
        )

        # Assign top function words so that len<=2 particles match Voynich's ~9.5% token mass!
        ranked_words = [w for w, _ in corpus.word_freq.most_common(120)]
        self.func_map_a: Dict[str, str] = {}
        self.func_map_b: Dict[str, str] = {}

        short_mass = 0.0
        target_short_mass = 0.095
        sh_idx = 0
        med_idx = 0
        sh_a = list(self.tbl_a.short_vals)
        sh_b = list(self.tbl_b.short_vals)
        med_a = list(self.tbl_a.med_func_pool)
        med_b = list(self.tbl_b.med_func_pool)
        rng.shuffle(med_a[:25])
        rng.shuffle(med_b[:25])

        for w in ranked_words:
            frac = corpus.word_freq[w] / max(1, corpus.total_tokens)
            # Only short proclitics/function words get len<=2 particles, capped at ~9.5% total token mass
            if len(w) <= 3 and short_mass + frac <= target_short_mass + 0.015 and sh_idx < min(8, len(sh_a), len(sh_b)):
                self.func_map_a[w] = sh_a[sh_idx]
                self.func_map_b[w] = sh_b[sh_idx]
                short_mass += frac
                sh_idx += 1
            elif len(w) <= 4 and med_idx < min(30, len(med_a), len(med_b)):
                self.func_map_a[w] = med_a[med_idx]
                self.func_map_b[w] = med_b[med_idx]
                med_idx += 1

        # Map 16 morphological suffix classes onto ranked S3 rhymes of Table A and Table B
        self.rhyme_map_a: Dict[int, List[str]] = {}
        self.rhyme_map_b: Dict[int, List[str]] = {}
        ra = list(self.tbl_a.s3_vals)
        rb = list(self.tbl_b.s3_vals)
        # Keep top rhymes mapped to frequent inflection classes (seeded shuffle within frequency bands)
        ra_top = ra[:8]; rng.shuffle(ra_top)
        ra_mid = ra[8:16] if len(ra) >= 16 else ra[:8]; rng.shuffle(ra_mid)
        rb_top = rb[:8]; rng.shuffle(rb_top)
        rb_mid = rb[8:16] if len(rb) >= 16 else rb[:8]; rng.shuffle(rb_mid)
        for ci in range(16):
            if ci < 8:
                self.rhyme_map_a[ci] = [ra_top[ci], ra_mid[ci % len(ra_mid)]]
                self.rhyme_map_b[ci] = [rb_top[ci], rb_mid[ci % len(rb_mid)]]
            else:
                self.rhyme_map_a[ci] = [ra_mid[(ci - 8) % len(ra_mid)], ra_top[ci % len(ra_top)]]
                self.rhyme_map_b[ci] = [rb_mid[(ci - 8) % len(rb_mid)], rb_top[ci % len(rb_top)]]

        self.stem_a: Dict[str, Tuple[str, str]] = {}
        self.stem_b: Dict[str, Tuple[str, str]] = {}
        self.cache_a: Dict[str, str] = dict(self.func_map_a)
        self.cache_b: Dict[str, str] = dict(self.func_map_b)
        self.used_a: set = set(self.func_map_a.values())
        self.used_b: set = set(self.func_map_b.values())

    def _draw_stem(
        self,
        tbl: SlotTable,
        cdfs: Tuple[np.ndarray, np.ndarray, np.ndarray],
        extended: bool = False,
    ) -> Tuple[str, str]:
        for _ in range(12):
            s1 = _fast_choice(self.rng, tbl.s1_vals, cdfs[0])
            s2 = _fast_choice(self.rng, tbl.s2_vals, cdfs[1])
            if extended:
                ext = _fast_choice(self.rng, EXT_SLOT_VALS, EXT_SLOT_CDF)
                s2 = s2 + ext
            st = s1 + s2
            max_st = 6 if extended else 4
            if 1 <= len(st) <= max_st and "qq" not in st and "dd" not in st and "yy" not in st and "ooo" not in st:
                return (s1, s2)
        return ("o", "kch" if extended else "k")

    def encode_word(self, word: str, lang_table: str) -> str:
        is_a = (lang_table == "A")
        cache = self.cache_a if is_a else self.cache_b
        if word in cache:
            return cache[word]

        stem, ci = _morph_decompose(word, self.corpus.lang)
        tbl = self.tbl_a if is_a else self.tbl_b
        cdfs = self.a_cdfs if is_a else self.b_cdfs
        stem_map = self.stem_a if is_a else self.stem_b
        rmap = self.rhyme_map_a if is_a else self.rhyme_map_b
        used = self.used_a if is_a else self.used_b

        # Zipf's law of abbreviation: frequent stems -> compact 3-slot, rare content stems -> 4-slot (~25% token mass)
        freq = self.corpus.word_freq.get(word, 1)
        rare_cut = max(4, int(0.00012 * self.corpus.total_tokens))
        use_ext = (freq <= rare_cut) and (len(word) >= 5 or freq <= 3)
        max_len = 9 if use_ext else 7

        if stem not in stem_map:
            stem_map[stem] = self._draw_stem(tbl, cdfs, extended=use_ext)
        s1, s2 = stem_map[stem]

        # Compose stem (S1, S2[+S2_ext]) + morphological rhyme S3 (preserving compositional inflection!)
        cw = ""
        for r_try in rmap[ci]:
            cand = s1 + s2 + r_try
            if 3 <= len(cand) <= max_len and cand not in used and "qq" not in cand and "ooo" not in cand:
                cw = cand
                break
        if not cw:
            # Disambiguate stem collision while keeping the morphological rhyme!
            r_pref = rmap[ci][0]
            for _ in range(16):
                t1, t2 = self._draw_stem(tbl, cdfs, extended=True)
                cand = t1 + t2 + r_pref
                if 4 <= len(cand) <= 10 and cand not in used and "qq" not in cand and "ooo" not in cand:
                    cw = cand
                    break
            if not cw:
                r_alt = _fast_choice(self.rng, tbl.s3_vals, cdfs[2])
                cw = s1 + s2 + r_alt
                if len(cw) < 3:
                    cw = "o" + cw + "y"
        used.add(cw)
        cache[word] = cw
        return cw


def _consume_bifolio_disjoint(
    all_sents: List[List[str]],
    start_cursor: int,
    n_needed_paras: List[Tuple[int, bool]],
) -> Tuple[List[List[str]], int]:
    """Consume strictly consecutive, non-repeating sentences from `all_sents` starting at `start_cursor`.

    - Prose paragraphs (`is_para=True`) end on genuine sentence boundaries.
    - Non-prose labels (`is_para=False`) draw sequentially from a shared residual word stream
      so tiny 1-3 word labels do not waste whole sentences.
    Returns `(para_word_lists, next_cursor)` with zero sentence reuse!
    """
    n_s = len(all_sents)
    cur = start_cursor
    label_buf: List[str] = []
    outputs: List[List[str]] = []

    for target_n, is_para in n_needed_paras:
        if target_n <= 0:
            outputs.append([])
            continue
        if not is_para:
            while len(label_buf) < target_n:
                label_buf.extend(all_sents[cur % n_s])
                cur += 1
            outputs.append(label_buf[:target_n])
            label_buf = label_buf[target_n:]
            continue

        buf: List[str] = []
        while len(buf) < target_n:
            buf.extend(all_sents[cur % n_s])
            cur += 1
        if len(buf) == target_n:
            outputs.append(buf)
        else:
            # Preserve the TRUE sentence-final word at paragraph closure (Short_PARA)!
            excess = len(buf) - target_n
            outputs.append(buf[excess:])

    return outputs, cur


def _generate_encoded_book(
    template: Book,
    cal: GeneratorCalibration,
    corpus: SourceCorpus,
    seed: int,
    shuffle_within_bifolio: bool,
    tag: str,
) -> Book:
    rng = np.random.default_rng(seed)
    book = _clone_skeleton(template, f"{tag}_{seed}")
    encoder = CompositionalSlotEncoder(corpus, cal, rng)
    density_z = _compute_page_density_z(book)

    bf_loci: Dict[Tuple[str, str], List[Locus]] = defaultdict(list)
    bf_order: List[Tuple[str, str]] = []
    for lid in book.leaves_order:
        lr = book.leaves[lid]
        qb = (lr.quire, lr.bifolio)
        if qb not in bf_loci:
            bf_order.append(qb)
        bf_loci[qb].extend(lr.loci)

    # Shuffle bifolio assignment order and start at a random offset in `all_sents`
    # Guarantees 100% DISJOINT, NON-OVERLAPPING, NON-REPEATING source text across all 52 bifolios!
    bf_order_shuf = list(bf_order)
    rng.shuffle(bf_order_shuf)
    n_sents = len(corpus.all_sents)
    start_cursor = int(rng.integers(0, n_sents))
    cursor = start_cursor
    # Conservative per-bifolio skip budget that never wraps past n_sents
    avg_words_per_sent = corpus.total_tokens / max(1, n_sents)
    total_book_words = sum(
        1 for loc in book.loci for seg in loc.segments for w in seg if w is not None
    )
    est_needed_sents = int(math.ceil((total_book_words + 7000) / max(1.0, avg_words_per_sent)))
    slack_sents = max(0, n_sents - est_needed_sents)
    max_gap = max(0, min(60, int(slack_sents / max(1, len(bf_order_shuf) * 2))))

    for qb in bf_order_shuf:
        loci_list = bf_loci[qb]
        para_groups: List[Tuple[List[Locus], int, bool]] = []
        cur_group: List[Locus] = []
        cur_cnt = 0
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

        para_word_lists, cursor = _consume_bifolio_disjoint(
            corpus.all_sents,
            cursor,
            [(cnt, is_p) for _, cnt, is_p in para_groups],
        )
        if max_gap > 0:
            cursor += int(rng.integers(0, max_gap + 1))

        if shuffle_within_bifolio:
            all_src = [w for wl in para_word_lists for w in wl]
            rng.shuffle(all_src)
            it_src = iter(all_src)
            for grp_loci, _, _ in para_groups:
                for loc in grp_loci:
                    z_dens = density_z.get(loc.locus_id, 0.0)
                    n_segs = len(loc.segments)
                    for s_idx, seg in enumerate(loc.segments):
                        for j, slot in enumerate(seg):
                            if slot is None:
                                continue
                            src_w = next(it_src)
                            cw = encoder.encode_word(src_w, loc.lang)
                            is_sp_end = (s_idx == n_segs - 1 and j == len(seg) - 1 and loc.is_short_para)
                            if is_sp_end and len(cw) <= 2:
                                cw = cw + ("edy" if loc.lang == "B" else "ol")
                            if loc.is_prose and z_dens > 0.6 and len(cw) >= 6 and rng.random() < 0.55:
                                cw = _elide_e(cw)
                            if (not loc.is_prose) and cw.startswith("qo"):
                                cw = cw[1:]
                            seg[j] = cw
        else:
            for (grp_loci, _, _), src_words in zip(para_groups, para_word_lists):
                it_src = iter(src_words)
                for loc in grp_loci:
                    z_dens = density_z.get(loc.locus_id, 0.0)
                    n_segs = len(loc.segments)
                    for s_idx, seg in enumerate(loc.segments):
                        for j, slot in enumerate(seg):
                            if slot is None:
                                continue
                            src_w = next(it_src)
                            cw = encoder.encode_word(src_w, loc.lang)
                            # Physical line-density justification (I2 r_within_folio)
                            if loc.is_prose and z_dens > 0.55 and len(cw) >= 6 and rng.random() < 0.55:
                                cw = _elide_e(cw)
                            if (not loc.is_prose) and cw.startswith("qo"):
                                cw = cw[1:]
                            seg[j] = cw

    assert (cursor - start_cursor) <= n_sents, (
        f"Source corpus wrapped around! consumed={cursor - start_cursor} > n_sents={n_sents}"
    )

    return apply_calligraphic_layer(
        book,
        cal,
        rng,
        apply_short_para_closure=shuffle_within_bifolio,
    )


def generate_class_a(
    template: Book,
    cal: GeneratorCalibration,
    corpus: SourceCorpus,
    seed: int,
) -> Book:
    return _generate_encoded_book(
        template=template,
        cal=cal,
        corpus=corpus,
        seed=seed,
        shuffle_within_bifolio=False,
        tag=f"class_A_{corpus.lang}",
    )


def generate_intermediate(
    template: Book,
    cal: GeneratorCalibration,
    corpus: SourceCorpus,
    seed: int,
) -> Book:
    return _generate_encoded_book(
        template=template,
        cal=cal,
        corpus=corpus,
        seed=seed,
        shuffle_within_bifolio=True,
        tag=f"interm_{corpus.lang}",
    )
