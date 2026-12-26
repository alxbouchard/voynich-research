#!/usr/bin/env python3
"""Reusable, clean I/O and alignment layer for Voynich MS 408 (Step 1 Audit).

Pure Python standard library (Python 3.9+). Strictly read-only with respect
to `/agent/repos/voynich-research`.

Fixes the parser and I/O defects documented in the Step 1 audit:
  1. Tracks inline IVTFF tags (`<@H=2>`, `<@H=3>`, `<@H=@>`, etc.) at line
     granularity instead of dropping them or leaving `f115r` as `H=@`/`H=?`.
  2. Never bridges adjacent word pairs across drawing gaps (`<->`), tilde
     tags (`<~>`), or unreadable/uncertain tokens (`None`).
  3. Strips `#` comment headers (`#Properties`, `#Statistics`, etc.) from
     `timm_generated_text.txt` by default (with an opt-in legacy mode for
     before/after comparison).
  4. Preserves full folio/quire/bifolio/leaf/hand/language/illustration
     metadata, including `fRos` and `f116v`.
  5. Provides exact edition alignment (`ZL3b-n` full, `ZL3b-n` aligned to
     `IT2a-n` folios, and `IT2a-n` full) and strict odd/even bifolio splits.
"""

from __future__ import annotations

import collections
import dataclasses
import hashlib
import pathlib
import re
import unicodedata
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

REPO_ROOT = pathlib.Path("/agent/repos/voynich-research")

PINS: Dict[str, str] = {
    "voynich_20261028/data/ZL3b-n.txt": (
        "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
    ),
    "voynich_20261028/data/IT2a-n.txt": (
        "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"
    ),
    "voynich_phase6/data/timm_generated_text.txt": (
        "75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2"
    ),
    "research/2026-12-19-fabrication/REGLAGES4.json": (
        "d9666f09586a3e652ca7fa4f2975fcc71e52dee68778889ed2002568fbf73937"
    ),
}

NORMALISE_LETTERS = "abcdefghilmnopqrstuxyz"
EVA_SIGNS_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")
FOLIO_HEADER_RE = re.compile(r"^<(f[A-Za-z0-9]+)>\s+<!([^>]*)>")
LOCUS_RE = re.compile(r"^<(f[A-Za-z0-9]+)\.(\d+)([a-zA-Z]*),([^\s>;]+)(?:;([^>]+))?>\s*(.*)$")
META_TAG_RE = re.compile(r"\$([A-Z])=([^ >]+)")
INLINE_TAG_RE = re.compile(r"<@([A-Z])=([^>]+)>")
ALT_READING_RE = re.compile(r"\[([^:\]]*):[^\]]*\]")
COMMENT_RE = re.compile(r"<![^>]*>")
HIGH_ASCII_RE = re.compile(r"@\d+;?")
WORD_CLEAN_RE = re.compile(r"^[a-z]+$")
LEAF_RE = re.compile(r"^(f(?:\d+|Ros))")


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_pin(rel_path: str, repo_root: pathlib.Path = REPO_ROOT) -> str:
    full = repo_root / rel_path
    if not full.is_file():
        raise FileNotFoundError(f"Missing repository file: {full}")
    digest = sha256_file(full)
    expected = PINS.get(rel_path)
    if expected is not None and digest != expected:
        raise ValueError(f"SHA-256 mismatch for {rel_path}: got {digest}, expected {expected}")
    return digest


def normaliser(text: str) -> str:
    """Exact 22-letter Latin/Italian normalizer matching `commun.py:12-19`."""
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("æ", "ae").replace("œ", "oe").replace("ß", "ss")
    t = t.replace("w", "uu").replace("j", "i").replace("k", "c").replace("v", "u")
    return "".join(c for c in t if c in NORMALISE_LETTERS)


def leaf_from_folio(folio: str) -> str:
    m = LEAF_RE.match(folio)
    return m.group(1) if m else folio


@dataclasses.dataclass(frozen=True)
class LocusLine:
    folio: str
    locus_num_raw: str
    locus_num_int: int
    locus_extra: str
    locus_id: str
    locus_type: str
    loc_prefix: str
    is_prose: bool
    is_p0: bool
    quire: str
    bifolio: str
    sheet: str
    leaf: str
    page_in_quire: str
    language: str
    illustration: str
    header_hand: str
    hand: str
    inline_tags: Tuple[Tuple[str, str], ...]
    is_para_start: bool
    is_para_end: bool
    segments: Tuple[Tuple[Optional[str], ...], ...]
    raw_body: str
    file_line_no: int
    order: int
    n_drawing_gaps: int
    n_tilde_gaps: int

    @property
    def tokens_flat(self) -> List[Optional[str]]:
        return [w for seg in self.segments for w in seg]

    @property
    def clean_tokens(self) -> List[str]:
        return [w for seg in self.segments for w in seg if w is not None]

    @property
    def n_segments(self) -> int:
        return len(self.segments)

    @property
    def n_clean(self) -> int:
        return sum(1 for seg in self.segments for w in seg if w is not None)

    @property
    def n_unreadable(self) -> int:
        return sum(1 for seg in self.segments for w in seg if w is None)

    @property
    def has_gap(self) -> bool:
        return self.n_segments > 1 or self.n_unreadable > 0


@dataclasses.dataclass
class FolioPage:
    folio: str
    header_line_no: int
    meta: Dict[str, str]
    quire: str
    bifolio: str
    sheet: str
    leaf: str
    page_in_quire: str
    language: str
    header_hand: str
    illustration: str
    lines: List[LocusLine]

    @property
    def prose_lines(self) -> List[LocusLine]:
        return [ln for ln in self.lines if ln.is_prose]

    @property
    def p0_lines(self) -> List[LocusLine]:
        return [ln for ln in self.lines if ln.is_p0]

    @property
    def clean_tokens(self) -> List[str]:
        return [w for ln in self.lines for w in ln.clean_tokens]

    @property
    def prose_clean_tokens(self) -> List[str]:
        return [w for ln in self.lines if ln.is_prose for w in ln.clean_tokens]


def _clean_token(raw_tok: str) -> Optional[str]:
    w = raw_tok.replace("!", "").replace("%", "")
    if not w:
        return None
    return w if WORD_CLEAN_RE.fullmatch(w) else None


def parse_ivtff_lines(
    raw_lines: Iterable[str],
    *,
    prose_only: bool = False,
    p0_only: bool = False,
    comma_as_space: bool = True,
    split_tilde: bool = True,
    track_inline_hand: bool = True,
    drop_empty_lines: bool = False,
) -> List[FolioPage]:
    """Parse IVTFF text into structured `FolioPage` / `LocusLine` objects."""
    pages: List[FolioPage] = []
    cur_page: Optional[FolioPage] = None
    cur_meta: Dict[str, str] = {}
    order = 0

    seg_split_re = re.compile(r"<[-~]>") if split_tilde else re.compile(r"<->")
    tok_split_re = re.compile(r"[.,\s]+") if comma_as_space else re.compile(r"[.\s]+")

    for line_no, raw in enumerate(raw_lines, 1):
        line = raw.rstrip("\r\n")
        if not line or line.startswith("#") or not line.startswith("<"):
            continue

        hm = FOLIO_HEADER_RE.match(line)
        if hm:
            folio = hm.group(1)
            meta = dict(META_TAG_RE.findall(hm.group(2)))
            cur_meta = dict(meta)
            quire = meta.get("Q", "?")
            bifolio = meta.get("B", "?")
            sheet = f"{quire}{bifolio}" if quire != "?" and bifolio != "?" else "?"
            cur_page = FolioPage(
                folio=folio,
                header_line_no=line_no,
                meta=dict(meta),
                quire=quire,
                bifolio=bifolio,
                sheet=sheet,
                leaf=leaf_from_folio(folio),
                page_in_quire=meta.get("P", "?"),
                language=meta.get("L", "?"),
                header_hand=meta.get("H", "?"),
                illustration=meta.get("I", "?"),
                lines=[],
            )
            pages.append(cur_page)
            continue

        lm = LOCUS_RE.match(line)
        if not lm or cur_page is None:
            continue

        folio, num_str, extra, loc_type, _transcriber, body = lm.groups()
        if folio != cur_page.folio:
            continue

        # Update inline metadata tags BEFORE filtering so state persists across lines
        inline_matches = INLINE_TAG_RE.findall(body)
        if track_inline_hand and inline_matches:
            for tag_k, tag_v in inline_matches:
                cur_meta[tag_k] = tag_v

        is_prose = len(loc_type) >= 2 and loc_type[1] == "P"
        is_p0 = loc_type.endswith("P0")
        if prose_only and not is_prose:
            continue
        if p0_only and not is_p0:
            continue

        order += 1
        # Strip inline comments first
        cleaned = COMMENT_RE.sub("", body).strip()
        is_para_start = "<%>" in cleaned
        is_para_end = "<$>" in cleaned
        n_drawing_gaps = cleaned.count("<->")
        n_tilde_gaps = cleaned.count("<~>")

        # Remove structural/metadata tags that do not break word adjacency
        cleaned = re.sub(r"<(?:%|\$|@[^>]*)>", "", cleaned)
        # Preserve <-> and (if split_tilde) <~> as segment boundaries; remove other <...>
        if split_tilde:
            cleaned = re.sub(r"<(?!->|~>)[^>]*>", " ", cleaned)
        else:
            cleaned = re.sub(r"<(?!->)[^>]*>", " ", cleaned)

        raw_segments = seg_split_re.split(cleaned)
        segments: List[Tuple[Optional[str], ...]] = []
        for raw_seg in raw_segments:
            s = ALT_READING_RE.sub(r"\1", raw_seg)
            s = s.replace("{", "").replace("}", "")
            s = HIGH_ASCII_RE.sub("?", s)
            if not comma_as_space:
                s = s.replace(",", "")
            s = s.strip("., \t")
            if not s:
                # Preserve empty boundary segment only if there were explicit gap markers
                if len(raw_segments) > 1:
                    segments.append(())
                continue
            raw_toks = [tok for tok in tok_split_re.split(s) if tok]
            parsed_toks: List[Optional[str]] = []
            for tok in raw_toks:
                stripped = tok.replace("!", "").replace("%", "")
                if not stripped:
                    continue
                parsed_toks.append(_clean_token(stripped))
            if parsed_toks or len(raw_segments) > 1:
                segments.append(tuple(parsed_toks))

        if not segments:
            segments = [()]

        eff_hand = cur_meta.get("H", "?") if track_inline_hand else cur_page.header_hand
        eff_lang = cur_meta.get("L", "?") if track_inline_hand else cur_page.language

        locus = LocusLine(
            folio=folio,
            locus_num_raw=num_str + extra,
            locus_num_int=int(num_str),
            locus_extra=extra,
            locus_id=f"{folio}.{num_str}{extra}",
            locus_type=loc_type,
            loc_prefix=loc_type[0] if loc_type else "",
            is_prose=is_prose,
            is_p0=is_p0,
            quire=cur_page.quire,
            bifolio=cur_page.bifolio,
            sheet=cur_page.sheet,
            leaf=cur_page.leaf,
            page_in_quire=cur_page.page_in_quire,
            language=eff_lang,
            illustration=cur_page.illustration,
            header_hand=cur_page.header_hand,
            hand=eff_hand,
            inline_tags=tuple(inline_matches),
            is_para_start=is_para_start,
            is_para_end=is_para_end,
            segments=tuple(segments),
            raw_body=body,
            file_line_no=line_no,
            order=order,
            n_drawing_gaps=n_drawing_gaps,
            n_tilde_gaps=n_tilde_gaps,
        )
        if drop_empty_lines and locus.n_clean == 0:
            continue
        cur_page.lines.append(locus)

    return pages


def parse_ivtff(
    path: pathlib.Path,
    *,
    prose_only: bool = False,
    p0_only: bool = False,
    comma_as_space: bool = True,
    split_tilde: bool = True,
    track_inline_hand: bool = True,
    drop_empty_lines: bool = False,
    verify_hash: bool = True,
) -> List[FolioPage]:
    path = pathlib.Path(path)
    if verify_hash:
        try:
            rel = str(path.resolve().relative_to(REPO_ROOT.resolve()))
            if rel in PINS:
                verify_pin(rel, REPO_ROOT)
        except ValueError:
            pass
    text = path.read_text(encoding="latin-1")
    return parse_ivtff_lines(
        text.splitlines(),
        prose_only=prose_only,
        p0_only=p0_only,
        comma_as_space=comma_as_space,
        split_tilde=split_tilde,
        track_inline_hand=track_inline_hand,
        drop_empty_lines=drop_empty_lines,
    )


def line_word_pairs(line: LocusLine, *, bridge_gaps: bool = False) -> List[Tuple[str, str]]:
    """Return adjacent word pairs on a single line.

    With `bridge_gaps=False` (default), pairs NEVER cross `<->`, `<~>`, or `None`.
    With `bridge_gaps=True`, reproduces the legacy `commun.py`/`batterie.py:71` bug.
    """
    if bridge_gaps:
        words = line.clean_tokens
        return list(zip(words, words[1:]))
    pairs: List[Tuple[str, str]] = []
    for seg in line.segments:
        for a, b in zip(seg, seg[1:]):
            if a is not None and b is not None:
                pairs.append((a, b))
    return pairs


def count_bridging_artifacts(pages: Sequence[FolioPage], *, prose_only: bool = True) -> Dict[str, int]:
    """Count exact spurious pairs created by bridging `<->`, `<~>`, and `None`."""
    clean_pairs = 0
    bridge_none_only = 0
    bridge_all = 0
    n_drawing_gaps = 0
    n_tilde_gaps = 0
    n_unreadable = 0
    lines_with_gap = 0
    total_lines = 0

    for p in pages:
        for ln in p.lines:
            if prose_only and not ln.is_prose:
                continue
            if ln.n_clean == 0:
                continue
            total_lines += 1
            n_drawing_gaps += ln.n_drawing_gaps
            n_tilde_gaps += ln.n_tilde_gaps
            n_unreadable += ln.n_unreadable
            if ln.has_gap:
                lines_with_gap += 1
            cp = len(line_word_pairs(ln, bridge_gaps=False))
            bp = len(line_word_pairs(ln, bridge_gaps=True))
            # Bridging None within segments only (not across <-> / <~>)
            bn = 0
            for seg in ln.segments:
                w = [x for x in seg if x is not None]
                bn += max(0, len(w) - 1)
            clean_pairs += cp
            bridge_none_only += bn
            bridge_all += bp

    return {
        "total_lines": total_lines,
        "lines_with_gap": lines_with_gap,
        "n_drawing_gaps": n_drawing_gaps,
        "n_tilde_gaps": n_tilde_gaps,
        "n_unreadable_tokens": n_unreadable,
        "clean_pairs": clean_pairs,
        "bridged_pairs_total": bridge_all,
        "spurious_pairs_from_none": bridge_none_only - clean_pairs,
        "spurious_pairs_from_draw_or_tilde": bridge_all - bridge_none_only,
        "spurious_pairs_total": bridge_all - clean_pairs,
    }


def split_by_pages_parity(pages: Sequence[FolioPage]) -> Tuple[List[FolioPage], List[FolioPage]]:
    return list(pages[0::2]), list(pages[1::2])


def split_by_bifolio_parity(
    pages: Sequence[FolioPage],
) -> Tuple[List[FolioPage], List[FolioPage]]:
    """Split pages strictly by bifolio parity (`int(B) % 2 == 1` vs `== 0`)."""
    odd_pages: List[FolioPage] = []
    even_pages: List[FolioPage] = []
    for p in pages:
        if not p.bifolio.isdigit():
            continue
        if int(p.bifolio) % 2 == 1:
            odd_pages.append(p)
        else:
            even_pages.append(p)
    odd_sheets = {p.sheet for p in odd_pages}
    even_sheets = {p.sheet for p in even_pages}
    assert not (odd_sheets & even_sheets), f"Sheet overlap: {odd_sheets & even_sheets}"
    return odd_pages, even_pages


def inspect_timm_header(
    path: pathlib.Path = REPO_ROOT / "voynich_phase6/data/timm_generated_text.txt",
) -> Dict[str, object]:
    raw_lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    non_empty = [l for l in raw_lines if l.strip()]
    comment_lines = [l for l in non_empty if l.startswith("#")]
    data_lines = [l for l in non_empty if not l.startswith("#")]
    comment_tokens = [tok for l in comment_lines for tok in l.split()]
    alpha_comment_tokens = [tok for tok in comment_tokens if WORD_CLEAN_RE.fullmatch(tok)]
    data_tokens = [tok for l in data_lines for tok in l.split()]
    return {
        "total_raw_lines": len(raw_lines),
        "non_empty_lines": len(non_empty),
        "comment_lines": len(comment_lines),
        "data_lines": len(data_lines),
        "comment_tokens": len(comment_tokens),
        "comment_alpha_tokens_count": len(alpha_comment_tokens),
        "comment_alpha_tokens": alpha_comment_tokens,
        "comment_max_token_len": max((len(t) for t in comment_tokens), default=0),
        "comment_longest_token": max(comment_tokens, key=len, default=""),
        "data_tokens": len(data_tokens),
        "data_max_token_len": max((len(t) for t in data_tokens), default=0),
    }


def load_timm(
    path: pathlib.Path = REPO_ROOT / "voynich_phase6/data/timm_generated_text.txt",
    *,
    strip_comments: bool = True,
    verify_hash: bool = True,
) -> List[List[str]]:
    path = pathlib.Path(path)
    if verify_hash:
        try:
            rel = str(path.resolve().relative_to(REPO_ROOT.resolve()))
            if rel in PINS:
                verify_pin(rel, REPO_ROOT)
        except ValueError:
            pass
    lines: List[List[str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s:
            continue
        if strip_comments and s.startswith("#"):
            continue
        lines.append(s.split())
    return lines


def paginate_word_lines(lines: Sequence[Sequence[str]], lines_per_page: int = 30) -> List[List[List[str]]]:
    return [
        [list(l) for l in lines[i : i + lines_per_page]]
        for i in range(0, len(lines), lines_per_page)
    ]


def load_control_corpus(
    name: str,
    *,
    repo_root: pathlib.Path = REPO_ROOT,
    max_words: Optional[int] = None,
    words_per_line: int = 10,
    lines_per_page: int = 30,
) -> List[List[List[str]]]:
    """Load local natural-language control corpora as paginated lines of normalized words."""
    if name == "latin_pline16":
        fp = repo_root / "voynich_20261028/controls/input/nathist_book16.txt"
        raw_lines = fp.read_text(encoding="utf-8").splitlines()
        lines = [[w for w in map(normaliser, l.split()) if w] for l in raw_lines]
        lines = [l for l in lines if l]
        if max_words is not None:
            flat = [w for l in lines for w in l][:max_words]
            lines = [flat[i : i + words_per_line] for i in range(0, len(flat), words_per_line)]
        return paginate_word_lines(lines, lines_per_page=lines_per_page)

    if name == "latin_apuleius":
        fp = repo_root / "voynich_phase28/data/source_texts/latin.txt"
        words = [w for w in map(normaliser, fp.read_text(encoding="utf-8").split()) if w]
    elif name == "italian_manzoni":
        fp = repo_root / "voynich_phase28/data/source_texts/italian.txt"
        words = [w for w in map(normaliser, fp.read_text(encoding="utf-8").split()) if w]
    elif name == "italian_manzoni_slice2":
        fp = repo_root / "voynich_phase28/data/source_texts/italian.txt"
        words = [w for w in map(normaliser, fp.read_text(encoding="utf-8").split()[50000:]) if w]
    else:
        raise ValueError(f"Unknown control corpus: {name}")

    if max_words is not None:
        words = words[:max_words]
    lines = [words[i : i + words_per_line] for i in range(0, len(words), words_per_line)]
    return paginate_word_lines(lines, lines_per_page=lines_per_page)


def align_editions(
    zl_pages: Sequence[FolioPage],
    it_pages: Sequence[FolioPage],
) -> Dict[str, object]:
    """Compare and align `ZL3b-n` and `IT2a-n` at folio, locus, and token levels."""
    zl_map = {p.folio: p for p in zl_pages}
    it_map = {p.folio: p for p in it_pages}
    zl_only_folios = [p.folio for p in zl_pages if p.folio not in it_map]
    it_only_folios = [p.folio for p in it_pages if p.folio not in zl_map]
    shared_folios = [p.folio for p in zl_pages if p.folio in it_map]

    meta_diffs: List[Dict[str, object]] = []
    zl_only_loci_shared: List[Dict[str, str]] = []
    it_only_loci_shared: List[Dict[str, str]] = []
    shared_loci_token_diffs = 0
    shared_loci_count = 0

    for f in shared_folios:
        zp, ip = zl_map[f], it_map[f]
        if zp.meta != ip.meta:
            meta_diffs.append({"folio": f, "zl_meta": zp.meta, "it_meta": ip.meta})
        zl_loc = {ln.locus_id: ln for ln in zp.lines}
        it_loc = {ln.locus_id: ln for ln in ip.lines}
        for lid in sorted(set(zl_loc) - set(it_loc)):
            ln = zl_loc[lid]
            zl_only_loci_shared.append(
                {
                    "folio": f,
                    "locus_id": lid,
                    "locus_type": ln.locus_type,
                    "is_prose": str(ln.is_prose),
                    "n_clean": str(ln.n_clean),
                }
            )
        for lid in sorted(set(it_loc) - set(zl_loc)):
            ln = it_loc[lid]
            it_only_loci_shared.append(
                {
                    "folio": f,
                    "locus_id": lid,
                    "locus_type": ln.locus_type,
                    "is_prose": str(ln.is_prose),
                    "n_clean": str(ln.n_clean),
                }
            )
        for lid in set(zl_loc) & set(it_loc):
            shared_loci_count += 1
            if zl_loc[lid].clean_tokens != it_loc[lid].clean_tokens:
                shared_loci_token_diffs += 1

    zl_aligned_folios = [p for p in zl_pages if p.folio in it_map]

    missing_folio_details = {}
    for f in zl_only_folios:
        p = zl_map[f]
        missing_folio_details[f] = {
            "meta": dict(p.meta),
            "header_line_no": p.header_line_no,
            "n_loci_total": len(p.lines),
            "n_loci_prose": len(p.prose_lines),
            "n_loci_p0": len(p.p0_lines),
            "locus_types": dict(collections.Counter(ln.locus_type for ln in p.lines)),
            "n_clean_tokens_total": len(p.clean_tokens),
            "n_clean_tokens_prose": len(p.prose_clean_tokens),
            "n_unreadable_total": sum(ln.n_unreadable for ln in p.lines),
        }

    return {
        "zl_folios_count": len(zl_pages),
        "it_folios_count": len(it_pages),
        "shared_folios_count": len(shared_folios),
        "zl_only_folios": zl_only_folios,
        "it_only_folios": it_only_folios,
        "missing_folio_details": missing_folio_details,
        "shared_folio_meta_diffs": meta_diffs,
        "shared_folios_zl_only_loci": zl_only_loci_shared,
        "shared_folios_it_only_loci": it_only_loci_shared,
        "shared_loci_count": shared_loci_count,
        "shared_loci_with_token_diff": shared_loci_token_diffs,
        "zl_full_pages": list(zl_pages),
        "zl_aligned_pages": zl_aligned_folios,
        "it_full_pages": list(it_pages),
    }


def run_self_tests(repo_root: pathlib.Path = REPO_ROOT) -> None:
    """Comprehensive assertions validating parser, non-bridging, Timm stripping, and alignment."""
    # 1. Synthetic IVTFF test: inline <@H=2>/<@H=3>, <->, <~>, None, [a:b], fRos
    synth = [
        "<f999r>    <! $Q=T $P=A $B=2 $I=S $L=B $H=@>",
        "<f999r.1,@P0>   <%><@H=2>daiin.chedy<->qokeey.?.ol<~>ar.[o:a]l<$>",
        "<f999r.2,+P0>   <%><@H=3>tchedy.shedy.okam<$>",
        "<fRos>     <! $Q=N $P=D $B=1 $I=C $L=B $H=4>",
        "<fRos.1,@Pb>    <%>kechy.qol<$>",
    ]
    sp = parse_ivtff_lines(synth, track_inline_hand=True)
    assert len(sp) == 2 and sp[0].folio == "f999r" and sp[1].folio == "fRos"
    l1, l2 = sp[0].lines
    assert l1.header_hand == "@" and l1.hand == "2"
    assert l2.header_hand == "@" and l2.hand == "3"
    assert l1.n_segments == 3
    assert l1.segments == (("daiin", "chedy"), ("qokeey", None, "ol"), ("ar", "ol"))
    assert line_word_pairs(l1, bridge_gaps=False) == [("daiin", "chedy"), ("ar", "ol")]
    assert line_word_pairs(l1, bridge_gaps=True) == [
        ("daiin", "chedy"),
        ("chedy", "qokeey"),
        ("qokeey", "ol"),
        ("ol", "ar"),
        ("ar", "ol"),
    ]
    assert sp[1].lines[0].is_prose and not sp[1].lines[0].is_p0 and sp[1].lines[0].hand == "4"

    # Legacy track_inline_hand=False check
    sp_legacy = parse_ivtff_lines(synth, track_inline_hand=False)
    assert sp_legacy[0].lines[0].hand == "@" and sp_legacy[0].lines[1].hand == "@"

    # 2. Pinned real repository files: ZL3b-n and IT2a-n
    for rel in PINS:
        verify_pin(rel, repo_root)

    zl = parse_ivtff(repo_root / "voynich_20261028/data/ZL3b-n.txt", track_inline_hand=True)
    it = parse_ivtff(repo_root / "voynich_20261028/data/IT2a-n.txt", track_inline_hand=True)
    assert len(zl) == 227, f"Expected 227 folios in ZL, got {len(zl)}"
    assert len(it) == 225, f"Expected 225 folios in IT, got {len(it)}"

    al = align_editions(zl, it)
    assert al["zl_only_folios"] == ["fRos", "f116v"]
    assert al["it_only_folios"] == []
    assert al["shared_folio_meta_diffs"] == []

    # 3. Verify f115r exact inline hand split on BOTH ZL and IT
    for ed_name, pages in (("ZL", zl), ("IT", it)):
        f115 = next(p for p in pages if p.folio == "f115r")
        assert f115.header_hand == "@"
        assert len(f115.lines) == 45, f"{ed_name} f115r expected 45 lines, got {len(f115.lines)}"
        h2_lines = [ln for ln in f115.lines if ln.hand == "2"]
        h3_lines = [ln for ln in f115.lines if ln.hand == "3"]
        other_lines = [ln for ln in f115.lines if ln.hand not in ("2", "3")]
        assert len(h2_lines) == 12, f"{ed_name} f115r H2 expected 12, got {len(h2_lines)}"
        assert len(h3_lines) == 33, f"{ed_name} f115r H3 expected 33, got {len(h3_lines)}"
        assert len(other_lines) == 0, f"{ed_name} f115r unexpected hands: {other_lines}"
        assert [ln.locus_num_int for ln in h2_lines] == list(range(1, 13))
        assert [ln.locus_num_int for ln in h3_lines] == list(range(13, 46))
        # Verify NO other folio has header_hand == '@' or any line with hand == '@'
        assert all(
            ln.hand != "@" for p in pages for ln in p.lines
        ), f"{ed_name} still has line with hand='@'"

    # 4. Verify f34r <~> splits (6 lines in ZL, 0 in IT)
    f34_zl = next(p for p in zl if p.folio == "f34r")
    assert sum(ln.n_tilde_gaps for ln in f34_zl.lines) == 6
    f34_it = next(p for p in it if p.folio == "f34r")
    assert sum(ln.n_tilde_gaps for ln in f34_it.lines) == 0

    # 5. Verify Timm header stripping
    th = inspect_timm_header(repo_root / "voynich_phase6/data/timm_generated_text.txt")
    assert th["comment_lines"] == 35
    assert th["data_lines"] == 1200
    assert th["comment_tokens"] == 70
    assert th["comment_alpha_tokens_count"] == 15
    assert th["data_tokens"] == 10832
    timm_clean = load_timm(repo_root / "voynich_phase6/data/timm_generated_text.txt", strip_comments=True)
    timm_raw = load_timm(repo_root / "voynich_phase6/data/timm_generated_text.txt", strip_comments=False)
    assert len(timm_clean) == 1200 and sum(len(l) for l in timm_clean) == 10832
    assert len(timm_raw) == 1235 and sum(len(l) for l in timm_raw) == 10902

    # 6. Verify strict bifolio parity split on ZL B
    zl_b = [p for p in zl if p.language == "B" and p.prose_lines]
    odd_b, even_b = split_by_bifolio_parity(zl_b)
    assert odd_b and even_b
    assert not ({p.sheet for p in odd_b} & {p.sheet for p in even_b})


if __name__ == "__main__":
    run_self_tests()
    print("voynich_clean_io.py: ALL SELF-TESTS PASSED.")
