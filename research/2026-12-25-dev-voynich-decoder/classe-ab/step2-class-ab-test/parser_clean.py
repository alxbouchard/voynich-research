#!/usr/bin/env python3
"""Clean IVTFF 2.0 + Allen register parser for Step 2 (Class A vs Class B).

Fixes all five known repository parser biases:
1. Strict even/odd bifolio split (zero conjugate-leaf or recto/verso leakage).
2. Inline hand switching <@H=2>/<@H=3> on f115r (zero line loss).
3. Zero bigram bridging across <->, <~>, unreadable tokens (None), or line ends.
4. Proper continuation handling for =P0/=Pt (never fake LINE_INIT).
5. Clean Timm reader stripping #Properties header lines; explicit ZL_full,
   ZL_aligned (without fRos/f116v), and IT views, plus strict '.'-only mode.
"""

from __future__ import annotations

import gzip
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

REPO_ROOT = Path("/agent/repos/voynich-research")
ZL_PATH = REPO_ROOT / "voynich_20261028/data/ZL3b-n.txt"
IT_PATH = REPO_ROOT / "voynich_20261028/data/IT2a-n.txt"
ALLEN_PATH = (
    REPO_ROOT
    / "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
)
TIMM_PATH = REPO_ROOT / "voynich_phase6/data/timm_generated_text.txt"

PAGE_HEADER_RE = re.compile(r"^<(f\w+)>\s*<!([^>]*)>")
LOCUS_RE = re.compile(r"^<(f\w+)\.(\d+)([a-z]?),([^;>]+)(?:;[^>]*)?>\s*(.*)$")
INLINE_HAND_RE = re.compile(r"<@H=([0-9A-Za-z])>")
OPT_RE = re.compile(r"\[([^:\]]*):[^\]]*\]")
LEAF_RE = re.compile(r"^(f\d+|fRos)")
CLEAN_WORD_RE = re.compile(r"^[a-z]+$")


@dataclass
class Locus:
    locus_id: str
    page: str
    leaf: str
    num: int
    extra: str
    loc_type: str
    quire: str
    bifolio: str
    hand: str
    lang: str
    illus: str
    is_prose: bool
    is_p0: bool
    is_continuation: bool
    is_para_start: bool
    is_para_end: bool
    is_wrap: bool
    has_draw_break: bool
    # List of contiguous word segments separated by <->, <~>, or (in strict_dot) ','
    # Each element in a segment is a clean [a-z]+ string or None (unreadable slot).
    segments: List[List[Optional[str]]]
    # Physical Allen geometry (attached if available)
    dx1: Optional[float] = None
    dx0: Optional[float] = None
    x0_last: Optional[float] = None
    x1_last: Optional[float] = None
    is_short_para: bool = False
    is_margin_wrap: bool = False
    is_margin_para: bool = False
    bifolio_split: int = -1  # 0 (even) or 1 (odd)

    def clean_words(self) -> List[str]:
        return [w for seg in self.segments for w in seg if w is not None]

    def contiguous_pairs(self) -> List[Tuple[str, str]]:
        """Return adjacent clean word pairs strictly within contiguous segments."""
        pairs: List[Tuple[str, str]] = []
        for seg in self.segments:
            for a, b in zip(seg, seg[1:]):
                if a is not None and b is not None:
                    pairs.append((a, b))
        return pairs

    def interior_pairs(self) -> List[Tuple[str, str]]:
        """Return MID_LINE adjacent pairs where a is not line-first and b is not line-last."""
        # Identify global position of first and last tokens on the locus
        flat_idx = 0
        total_slots = sum(len(seg) for seg in self.segments)
        if total_slots < 3:
            return []
        pairs: List[Tuple[str, str]] = []
        for seg in self.segments:
            for idx_in_seg in range(len(seg) - 1):
                g_i = flat_idx + idx_in_seg
                g_j = g_i + 1
                a = seg[idx_in_seg]
                b = seg[idx_in_seg + 1]
                # Strict interior: a not first slot of line (unless continuation), b not last slot of line
                if a is not None and b is not None:
                    if (g_i > 0 or self.is_continuation) and g_j < total_slots - 1:
                        pairs.append((a, b))
            flat_idx += len(seg)
        return pairs

    def first_word(self) -> Optional[str]:
        if self.segments and self.segments[0]:
            return self.segments[0][0]
        return None

    def last_word(self) -> Optional[str]:
        if self.segments and self.segments[-1]:
            return self.segments[-1][-1]
        return None


@dataclass
class LeafRecord:
    leaf: str
    order_idx: int
    quire: str
    bifolio: str
    hand: str
    lang: str
    illus: str
    pages: List[str] = field(default_factory=list)
    loci: List[Locus] = field(default_factory=list)
    bifolio_split: int = -1

    def all_words(self, prose_only: bool = False) -> List[str]:
        out: List[str] = []
        for loc in self.loci:
            if prose_only and not loc.is_prose:
                continue
            out.extend(loc.clean_words())
        return out


@dataclass
class Book:
    name: str
    loci: List[Locus]
    pages_order: List[str]
    page_meta: Dict[str, Dict[str, str]]
    leaves: Dict[str, LeafRecord]
    leaves_order: List[str]
    bifolio_to_split: Dict[Tuple[str, str], int]

    def prose_loci(self, lang: Optional[str] = None, hand: Optional[str] = None) -> List[Locus]:
        out = [l for l in self.loci if l.is_prose]
        if lang is not None:
            out = [l for l in out if l.lang == lang]
        if hand is not None:
            out = [l for l in out if l.hand == hand]
        return out


def load_allen_boxes(allen_path: Path = ALLEN_PATH) -> Dict[str, List[Tuple[int, str, List[int]]]]:
    """Load Allen word ink/bounding boxes indexed by locus_id (e.g., 'f100r.12')."""
    with gzip.open(allen_path, "rt", encoding="utf-8") as fh:
        reg = json.load(fh)
    word_map = reg[1]
    by_locus: Dict[str, List[Tuple[int, str, List[int]]]] = defaultdict(list)
    key_re = re.compile(r"^([^.]+\.\d+[a-z]?)\.w(\d+)$")
    for k, entry in word_map.items():
        m = key_re.match(k)
        if not m:
            continue
        box = entry.get("ink") or entry.get("box")
        if box and len(box) == 4:
            by_locus[m.group(1)].append((int(m.group(2)), entry.get("eva", ""), box))
    for k in by_locus:
        by_locus[k].sort(key=lambda item: item[0])
    return dict(by_locus)


def _clean_token(raw_tok: str) -> Optional[str]:
    t = raw_tok.replace("!", "").strip()
    if not t:
        return None
    # Resolve [a:b] to first reading a (nested safe via loop)
    prev = None
    while prev != t:
        prev = t
        t = OPT_RE.sub(r"\1", t)
    t = t.replace("{", "").replace("}", "")
    if CLEAN_WORD_RE.fullmatch(t):
        return t
    return None


def _compute_bifolio_splits(
    pages_order: Sequence[str], page_meta: Dict[str, Dict[str, str]]
) -> Dict[Tuple[str, str], int]:
    """Assign each physical bifolio (Q, B) to split 0 (even) or 1 (odd).

    Alternates within each (L, Q) group in canonical manuscript order so both
    halves are balanced across Currier A/B, hands, and quires, while keeping
    every physical bifolio (both conjugate leaves and both recto/verso faces)
    strictly inside a single split.
    """
    qb_first_pos: Dict[Tuple[str, str], int] = {}
    qb_lang_counts: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    for idx, pid in enumerate(pages_order):
        m = page_meta[pid]
        qb = (m.get("Q", "?"), m.get("B", "?"))
        if qb not in qb_first_pos:
            qb_first_pos[qb] = idx
        qb_lang_counts[qb][m.get("L", "?")] += 1

    # Group bifolios by dominant language L, ordered by canonical appearance
    by_lang: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    for qb, pos in sorted(qb_first_pos.items(), key=lambda kv: kv[1]):
        dom_lang = qb_lang_counts[qb].most_common(1)[0][0]
        by_lang[dom_lang].append(qb)

    qb_split: Dict[Tuple[str, str], int] = {}
    for lang_key in sorted(by_lang.keys()):
        for rank, qb in enumerate(by_lang[lang_key]):
            qb_split[qb] = rank % 2
    return qb_split


def parse_ivtff(
    path: Path,
    name: str,
    allen_boxes: Optional[Dict[str, List[Tuple[int, str, List[int]]]]] = None,
    allowed_pages: Optional[Set[str]] = None,
    strict_dot: bool = False,
) -> Book:
    """Parse an IVTFF file into a clean Book object with Allen layout and bifolio splits."""
    raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    pages_order: List[str] = []
    page_meta: Dict[str, Dict[str, str]] = {}
    page_loci_map: Dict[str, List[Locus]] = defaultdict(list)

    cur_page: Optional[str] = None
    cur_meta: Dict[str, str] = {}
    cur_hand: str = "?"

    for raw in raw_lines:
        if not raw.strip() or raw.startswith("#"):
            continue
        hm = PAGE_HEADER_RE.match(raw)
        if hm:
            cur_page = hm.group(1)
            cur_meta = dict(re.findall(r"\$([A-Z])=([^ >]+)", hm.group(2)))
            cur_hand = cur_meta.get("H", "?")
            if allowed_pages is not None and cur_page not in allowed_pages:
                cur_page = None
                continue
            pages_order.append(cur_page)
            page_meta[cur_page] = cur_meta
            continue

        lm = LOCUS_RE.match(raw)
        if not lm or cur_page is None:
            continue
        page, num_s, extra, loc_type, body = lm.groups()
        if page != cur_page:
            continue

        # Handle inline hand switch <@H=2> / <@H=3> (critical for f115r!)
        ih = INLINE_HAND_RE.search(body)
        if ih:
            cur_hand = ih.group(1)
        hand = cur_hand if cur_hand in ("1", "2", "3", "4", "5") else "?"
        lang = cur_meta.get("L", "?")
        if lang not in ("A", "B"):
            lang = "?"
        quire = cur_meta.get("Q", "?")
        bifolio = cur_meta.get("B", "?")
        illus = cur_meta.get("I", "?")

        is_para_start = "<%>" in body
        is_para_end = "<$>" in body
        has_draw_break = "<->" in body

        # Strip comments <!...> and structural tags <%> <$> <@...>
        b = re.sub(r"<![^>]*>", "", body)
        b = re.sub(r"<(?:%|\$|@[^>]*)>", "", b)

        # Split into contiguous segments by <-> or <~> (and ',' in strict_dot mode)
        if strict_dot:
            raw_segs = re.split(r"<[-~]>|,", b)
            tok_sep = r"[.\s]+"
        else:
            raw_segs = re.split(r"<[-~]>", b)
            tok_sep = r"[.,\s]+"

        segments: List[List[Optional[str]]] = []
        for seg_str in raw_segs:
            toks: List[Optional[str]] = []
            for raw_tok in re.split(tok_sep, seg_str.strip()):
                if not raw_tok:
                    continue
                toks.append(_clean_token(raw_tok))
            segments.append(toks)

        is_prose = "P" in loc_type
        is_p0 = loc_type.endswith("P0") and loc_type[0] in "+@*="
        is_continuation = loc_type.startswith("=")

        leaf_m = LEAF_RE.match(page)
        leaf = leaf_m.group(1) if leaf_m else page

        locus = Locus(
            locus_id=f"{page}.{num_s}{extra}",
            page=page,
            leaf=leaf,
            num=int(num_s),
            extra=extra,
            loc_type=loc_type,
            quire=quire,
            bifolio=bifolio,
            hand=hand,
            lang=lang,
            illus=illus,
            is_prose=is_prose,
            is_p0=is_p0,
            is_continuation=is_continuation,
            is_para_start=is_para_start,
            is_para_end=is_para_end,
            is_wrap=False,
            has_draw_break=has_draw_break,
            segments=segments,
        )
        page_loci_map[page].append(locus)

    # Compute is_wrap and attach Allen geometry per page
    all_loci: List[Locus] = []
    for pid in pages_order:
        ploci = page_loci_map[pid]
        p0_loci = [l for l in ploci if l.is_p0]
        # Determine wrap lines among P0 loci
        for idx, loc in enumerate(p0_loci):
            nxt = p0_loci[idx + 1] if idx + 1 < len(p0_loci) else None
            if (
                (not loc.is_para_end)
                and (nxt is not None)
                and (not nxt.is_para_start)
                and (nxt.loc_type[0] in "+=")
            ):
                loc.is_wrap = True

        # Attach Allen dx1 / dx0 using page p90(x1_wrap)
        if allen_boxes is not None:
            wrap_x1: List[int] = []
            for loc in p0_loci:
                if loc.is_wrap:
                    wboxes = allen_boxes.get(loc.locus_id)
                    if wboxes:
                        wrap_x1.append(wboxes[-1][2][2])
            if wrap_x1:
                wrap_x1.sort()
                p90 = float(wrap_x1[int(0.9 * (len(wrap_x1) - 1))])
                for loc in p0_loci:
                    wboxes = allen_boxes.get(loc.locus_id)
                    if not wboxes:
                        continue
                    last_box = wboxes[-1][2]
                    loc.x0_last = float(last_box[0])
                    loc.x1_last = float(last_box[2])
                    loc.dx1 = p90 - loc.x1_last
                    loc.dx0 = p90 - loc.x0_last
                    if loc.is_para_end and loc.dx1 > 350.0:
                        loc.is_short_para = True
                    if loc.is_wrap and loc.dx1 <= 150.0:
                        loc.is_margin_wrap = True
                    if loc.is_para_end and loc.dx1 <= 150.0:
                        loc.is_margin_para = True

        all_loci.extend(ploci)

    # Compute strict even/odd bifolio split
    qb_split = _compute_bifolio_splits(pages_order, page_meta)
    for loc in all_loci:
        loc.bifolio_split = qb_split.get((loc.quire, loc.bifolio), 0)

    # Build merged leaf records (fXr + fXv)
    leaves_order: List[str] = []
    leaf_pages: Dict[str, List[str]] = defaultdict(list)
    leaf_loci: Dict[str, List[Locus]] = defaultdict(list)
    for pid in pages_order:
        lm = LEAF_RE.match(pid)
        leaf = lm.group(1) if lm else pid
        if leaf not in leaf_pages:
            leaves_order.append(leaf)
        leaf_pages[leaf].append(pid)
    for loc in all_loci:
        leaf_loci[loc.leaf].append(loc)

    leaves: Dict[str, LeafRecord] = {}
    for order_idx, leaf in enumerate(leaves_order):
        lps = leaf_pages[leaf]
        lloci = leaf_loci[leaf]
        # Dominant (Q, B, H, L, I) weighted by clean word count on pages/loci
        # (For ties, first page wins; for f115, H=@ on r resolved via inline hands -> H3)
        q_c: Counter = Counter()
        b_c: Counter = Counter()
        h_c: Counter = Counter()
        l_c: Counter = Counter()
        i_c: Counter = Counter()
        for loc in lloci:
            wcnt = max(1, len(loc.clean_words()))
            q_c[loc.quire] += wcnt
            b_c[loc.bifolio] += wcnt
            if loc.hand in "12345":
                h_c[loc.hand] += wcnt
            if loc.lang in ("A", "B"):
                l_c[loc.lang] += wcnt
            i_c[loc.illus] += wcnt
        # Fallback to page metadata if a leaf has no loci
        if not q_c:
            for pid in lps:
                m = page_meta[pid]
                q_c[m.get("Q", "?")] += 1
                b_c[m.get("B", "?")] += 1
                if m.get("H", "?") in "12345":
                    h_c[m["H"]] += 1
                if m.get("L", "?") in ("A", "B"):
                    l_c[m["L"]] += 1
                i_c[m.get("I", "?")] += 1
        q_dom = q_c.most_common(1)[0][0]
        b_dom = b_c.most_common(1)[0][0]
        h_dom = h_c.most_common(1)[0][0] if h_c else "?"
        l_dom = l_c.most_common(1)[0][0] if l_c else "?"
        i_dom = i_c.most_common(1)[0][0] if i_c else "?"
        # Preserve f1/f76 first-page I=T convention matching 06-critical-synthesis (25 d>=2 conj pairs)
        # Note: word-count weighting already assigns f1->T (f1r > f1v), f76->T (f76r > f76v), f116->S (f116r >> f116v)!
        leaves[leaf] = LeafRecord(
            leaf=leaf,
            order_idx=order_idx,
            quire=q_dom,
            bifolio=b_dom,
            hand=h_dom,
            lang=l_dom,
            illus=i_dom,
            pages=lps,
            loci=lloci,
            bifolio_split=qb_split.get((q_dom, b_dom), 0),
        )

    return Book(
        name=name,
        loci=all_loci,
        pages_order=pages_order,
        page_meta=page_meta,
        leaves=leaves,
        leaves_order=leaves_order,
        bifolio_to_split=qb_split,
    )


def load_voynich_views(strict_dot: bool = False) -> Dict[str, Book]:
    """Load ZL_full, ZL_aligned (pages in IT2a-n), and IT views with Allen boxes."""
    allen = load_allen_boxes()
    it_book = parse_ivtff(IT_PATH, "IT", allen_boxes=allen, strict_dot=False)
    it_pages = set(it_book.pages_order)
    zl_full = parse_ivtff(ZL_PATH, "ZL_full", allen_boxes=allen, strict_dot=strict_dot)
    zl_aligned = parse_ivtff(
        ZL_PATH,
        "ZL_aligned",
        allen_boxes=allen,
        allowed_pages=it_pages,
        strict_dot=strict_dot,
    )
    return {"ZL_full": zl_full, "ZL_aligned": zl_aligned, "IT": it_book}


def load_timm_clean(path: Path = TIMM_PATH) -> List[List[str]]:
    """Load Timm & Schinner generated text cleanly, stripping all #Properties lines."""
    lines: List[List[str]] = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        toks = [w for w in s.split() if CLEAN_WORD_RE.fullmatch(w)]
        if toks:
            lines.append(toks)
    return lines


def get_homogeneous_leaf_strata(book: Book) -> Dict[Tuple[str, str, str, str], List[LeafRecord]]:
    """Return homogeneous (Q, H, L, I) leaf strata with both conj and non-conj pairs at d>=2."""
    by_stratum: Dict[Tuple[str, str, str, str], List[LeafRecord]] = defaultdict(list)
    for leaf_id in book.leaves_order:
        lr = book.leaves[leaf_id]
        if lr.quire == "?" or lr.bifolio == "?" or lr.hand == "?" or lr.lang == "?":
            continue
        by_stratum[(lr.quire, lr.hand, lr.lang, lr.illus)].append(lr)

    valid: Dict[Tuple[str, str, str, str], List[LeafRecord]] = {}
    for st, items in sorted(by_stratum.items()):
        has_conj_d2 = False
        has_nonconj_d2 = False
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                d = abs(items[j].order_idx - items[i].order_idx)
                if d < 2:
                    continue
                if items[i].bifolio == items[j].bifolio:
                    has_conj_d2 = True
                else:
                    has_nonconj_d2 = True
        if has_conj_d2 and has_nonconj_d2:
            valid[st] = items
    return valid


def run_self_tests() -> Dict[str, object]:
    """Verify all 5 parser fixes and basic structural assertions."""
    views = load_voynich_views(strict_dot=False)
    zl = views["ZL_full"]
    zla = views["ZL_aligned"]
    it = views["IT"]

    # 1. f115r inline hand switch
    f115_zl = Counter(l.hand for l in zl.loci if l.page == "f115r")
    f115_it = Counter(l.hand for l in it.loci if l.page == "f115r")
    assert f115_zl == {"2": 12, "3": 33}, f"Unexpected ZL f115r hands: {f115_zl}"
    assert f115_it == {"2": 12, "3": 33}, f"Unexpected IT f115r hands: {f115_it}"

    # 2. fRos / f116v presence in ZL_full vs absence in ZL_aligned and IT
    assert "fRos" in zl.page_meta and "f116v" in zl.page_meta
    assert "fRos" not in zla.page_meta and "f116v" not in zla.page_meta
    assert set(zla.pages_order) == set(it.pages_order) and len(it.pages_order) == 225

    # 3. Strict bifolio split: zero overlap of (Q, B) between split 0 and split 1
    for bname, bk in views.items():
        qbs0 = {(l.quire, l.bifolio) for l in bk.loci if l.bifolio_split == 0}
        qbs1 = {(l.quire, l.bifolio) for l in bk.loci if l.bifolio_split == 1}
        assert qbs0.isdisjoint(qbs1), f"Bifolio leakage in {bname}!"

    # 4. Zero bridging across <-> and <~> (check f34r.4)
    f34r4 = [l for l in zl.loci if l.locus_id == "f34r.4"][0]
    assert len(f34r4.segments) >= 2, "f34r.4 <~> was bridged!"
    assert all("chckhyoltchedy" not in (w or "") for seg in f34r4.segments for w in seg)

    # 5. Clean Timm stripping #Properties
    timm_lines = load_timm_clean()
    timm_tokens = sum(len(l) for l in timm_lines)
    assert timm_tokens == 10832, f"Expected 10832 clean Timm tokens, got {timm_tokens}"

    # 6. Homogeneous leaf strata (should match 11 strata, 25 conj pairs at d>=2)
    strata_zl = get_homogeneous_leaf_strata(zl)
    strata_it = get_homogeneous_leaf_strata(it)
    conj_d2_zl = sum(
        1
        for items in strata_zl.values()
        for i in range(len(items))
        for j in range(i + 1, len(items))
        if abs(items[j].order_idx - items[i].order_idx) >= 2
        and items[i].bifolio == items[j].bifolio
    )
    conj_d2_it = sum(
        1
        for items in strata_it.values()
        for i in range(len(items))
        for j in range(i + 1, len(items))
        if abs(items[j].order_idx - items[i].order_idx) >= 2
        and items[i].bifolio == items[j].bifolio
    )
    assert len(strata_zl) == 11 and conj_d2_zl == 25, (len(strata_zl), conj_d2_zl)
    assert len(strata_it) == 11 and conj_d2_it == 25, (len(strata_it), conj_d2_it)

    summary = {
        "ZL_full_pages": len(zl.pages_order),
        "ZL_aligned_pages": len(zla.pages_order),
        "IT_pages": len(it.pages_order),
        "ZL_f115r_hands": dict(f115_zl),
        "IT_f115r_hands": dict(f115_it),
        "ZL_prose_B_tokens": sum(len(l.clean_words()) for l in zl.prose_loci(lang="B")),
        "ZL_prose_A_tokens": sum(len(l.clean_words()) for l in zl.prose_loci(lang="A")),
        "IT_prose_B_tokens": sum(len(l.clean_words()) for l in it.prose_loci(lang="B")),
        "IT_prose_A_tokens": sum(len(l.clean_words()) for l in it.prose_loci(lang="A")),
        "ZL_short_para_B": sum(1 for l in zl.prose_loci(lang="B") if l.is_short_para),
        "ZL_margin_wrap_B": sum(1 for l in zl.prose_loci(lang="B") if l.is_margin_wrap),
        "ZL_strata_count": len(strata_zl),
        "ZL_conj_d2_pairs": conj_d2_zl,
        "IT_conj_d2_pairs": conj_d2_it,
        "timm_clean_tokens": timm_tokens,
        "split_tokens_ZL_B": dict(
            Counter(l.bifolio_split for l in zl.prose_loci(lang="B") for _ in l.clean_words())
        ),
        "split_tokens_ZL_A": dict(
            Counter(l.bifolio_split for l in zl.prose_loci(lang="A") for _ in l.clean_words())
        ),
    }
    return summary


if __name__ == "__main__":
    res = run_self_tests()
    print(json.dumps(res, indent=2, sort_keys=True))
