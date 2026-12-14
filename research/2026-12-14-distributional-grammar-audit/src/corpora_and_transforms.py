#!/usr/bin/env python3
"""
Voynich Grammatical Reverse-Engineering Lab v2 — Corpora, Controlled Transforms & Diagnostics
===========================================================================================
Self-contained data, transformation, and diagnostic layer (Python 3.13 + NumPy only).

Provides:
  1. Core dataclasses: `TokenRec` (with IVTFF `$H` scribal hand) & `CorpusData`
  2. Clean, uncontaminated corpus loaders:
       - `load_voynich_ivtff` (supports ZL3b, IT2a, Currier A/B, scribal Hands 1..5)
       - `load_macer_latin_only` (pure Macer Floridus — no author/metadata mixing)
       - `load_celsus_latin_only` (guarded loader for Celsus — returns None if <5000 genuine prose tokens)
       - `load_wiki5sec_corpus` (5-section Portuguese, Italian, Finnish)
       - `generate_alex_fabriquer4_control` (alxbouchard's meaningless copying generator v4)
  3. Controlled encoding/morphological transformations (kind="transformed", ~9 tokens/line):
       - `transform_syllabify` (phonological CV/CVC/V syllabifier for PT & LA — Ruckman 2026 test)
       - `transform_medieval_tachygraphy` (proclitic fusion + internal syncope + abbreviation endings)
       - `transform_naibbe_verbose_slots` (deterministic 4-table homophonic 3-slot cipher — Greshko 2025 / Kinnison 2026 test)
       - `transform_consonantal_abjad` (internal vowel elision / consonantal shorthand control)
  4. High-precision structural diagnostics:
       - `analyze_medial_entropy_collapse` (Kinnison 2026 positional entropy H(c_1..c_6), medial/edge ratio, Pref2xSuf2 MI)
       - `analyze_intraline_vs_crossline` (Tessio22 2026 intra-line vs cross-line suf2 agreement, sandhi MI, top-150 word MI with matched-N permutation debiasing)
"""

from __future__ import annotations

import collections
import gzip
import json
import math
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, Union

import numpy as np


# =============================================================================
# 0. STANDARD DATA PATHS
# =============================================================================

REPO_ROOT = Path(__file__).resolve().parents[3]
CORPORA_DIR = Path(__file__).resolve().parent.parent / "external_corpora"
ZL3B_PATH = REPO_ROOT / "voynich_20261028/data/ZL3b-n.txt"
IT2A_PATH = REPO_ROOT / "voynich_20261028/data/IT2a-n.txt"
MACER_PATH = REPO_ROOT / "research/2026-11-18-opcheor-paralleles/latin/corpus.json"
CELSE_PATH = REPO_ROOT / "research/2026-11-18-renvois-entre-plantes/composant/paralleles/CELSE.json.gz"


# =============================================================================
# 1. CORE DATACLASSES
# =============================================================================

@dataclass
class TokenRec:
    word: str
    section: str
    page_id: str
    para_idx: int
    line_idx: int
    pos_in_line: int
    line_len: int
    is_para_start: bool
    is_para_end: bool
    hand: str = "?"

    @property
    def slot(self) -> str:
        if self.is_para_start and self.pos_in_line == 0:
            return "P_START"
        if self.is_para_end and self.pos_in_line == self.line_len - 1:
            return "P_END"
        if self.pos_in_line == 0:
            return "L_START"
        if self.pos_in_line == self.line_len - 1:
            return "L_END"
        return "MID"


@dataclass
class CorpusData:
    name: str
    short_label: str
    kind: str  # "voynich", "natural", "generator", "transformed"
    lines: List[List[str]]
    tokens: List[TokenRec]
    pages: List[str]  # ordered unique page/chapter IDs


# =============================================================================
# 2. TEXT HELPERS & CORPUS BUILDER
# =============================================================================

FOLIO_HDR_RE = re.compile(r"^<(f\d+[rv]\d*)>\s+<!([^>]*)>")
LINE_RE = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([^>]+)>\s+(.*)$")
META_KV_RE = re.compile(r"\$([A-Z])=([A-Za-z0-9]+)")


def strip_accents_ascii(word: str) -> str:
    """Fold Unicode Latin diacritics to lowercase ASCII a-z."""
    nfkd = unicodedata.normalize("NFKD", word.lower())
    out = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"[^a-z]", "", out)


def clean_eva_line(raw: str) -> List[str]:
    """Clean an IVTFF EVA transliteration line into lowercase alpha tokens."""
    s = re.sub(r"<![^>]*>", "", raw)
    s = re.sub(r"<[^>]*>", "", s)
    s = re.sub(r"\[([^:\]]+):[^\]]*\]", r"\1", s)
    s = re.sub(r"@\d+;", "", s)
    s = s.replace("{", "").replace("}", "")
    parts = re.split(r"[.,\s]+", s.strip())
    words: List[str] = []
    for p in parts:
        w = re.sub(r"[^a-z]", "", p.lower())
        if w and "?" not in p:
            words.append(w)
    return words


def build_structured_corpus(
    name: str,
    short_label: str,
    kind: str,
    sections_words: Sequence[Tuple[str, str, Sequence[str]]],  # (section_id, page_id, words)
    line_width: int = 9,
    para_lines: int = 6,
    max_tokens: int = 24000,
    hand: str = "?",
) -> CorpusData:
    """Pack page/section token lists into matched Voynich-like lines & paragraphs."""
    tokens: List[TokenRec] = []
    lines: List[List[str]] = []
    pages_seen: List[str] = []
    pages_set = set()
    para_idx = 0
    line_idx = 0
    total = 0

    for sec_id, page_id, words in sections_words:
        if not words:
            continue
        if page_id not in pages_set:
            pages_set.add(page_id)
            pages_seen.append(page_id)

        wlist = list(words)
        chunk_lines = [wlist[i : i + line_width] for i in range(0, len(wlist), line_width)]
        for li, lw in enumerate(chunk_lines):
            if total >= max_tokens:
                break
            is_p_start = (li % para_lines == 0)
            if is_p_start:
                para_idx += 1
            is_p_end = (li % para_lines == para_lines - 1) or (li == len(chunk_lines) - 1)
            lines.append(lw)
            L = len(lw)
            for pos, w in enumerate(lw):
                tokens.append(
                    TokenRec(
                        word=w,
                        section=sec_id,
                        page_id=page_id,
                        para_idx=para_idx,
                        line_idx=line_idx,
                        pos_in_line=pos,
                        line_len=L,
                        is_para_start=is_p_start,
                        is_para_end=is_p_end,
                        hand=hand,
                    )
                )
            line_idx += 1
            total += L
        if total >= max_tokens:
            break

    return CorpusData(
        name=name,
        short_label=short_label,
        kind=kind,
        lines=lines,
        tokens=tokens,
        pages=pages_seen,
    )


def _extract_page_blocks(corpus: CorpusData) -> List[Tuple[str, str, List[str]]]:
    """Extract ordered (section, page_id, words) blocks from an existing CorpusData."""
    page_sec: Dict[str, str] = {}
    page_words: Dict[str, List[str]] = collections.defaultdict(list)
    for t in corpus.tokens:
        if t.page_id not in page_sec:
            page_sec[t.page_id] = t.section
        page_words[t.page_id].append(t.word)
    return [(page_sec[p], p, page_words[p]) for p in corpus.pages if page_words[p]]


# =============================================================================
# 3. CORPUS LOADERS (VOYNICH, MACER, CELSUS, WIKI 5-SEC, ALEX v4)
# =============================================================================

def load_voynich_ivtff(
    path: Union[Path, str],
    lang_filter: str = "B",
    hand_filter: str = "ALL",
    name: str = "",
    short_label: str = "",
) -> CorpusData:
    """
    Load Voynich running-prose paragraphs from an IVTFF file (ZL3b, IT2a, etc.).

    Parameters
    ----------
    path : Path | str
        Path to IVTFF transliteration file.
    lang_filter : str
        Currier language filter from `$L=...` ("A", "B", or "ALL").
    hand_filter : str
        Currier scribal hand filter from `$H=...` ("1", "2", "3", "4", "5", or "ALL").
    name : str
        Human-readable corpus name.
    short_label : str
        Short display label for tables/charts.
    """
    p = Path(path)
    lang_want = str(lang_filter).upper()
    hand_want = str(hand_filter).upper()

    if not name:
        name = f"Voynich ({p.stem}, L={lang_want}, H={hand_want})"
    if not short_label:
        if hand_want != "ALL":
            short_label = f"Voynich H{hand_want}"
        elif lang_want != "ALL":
            short_label = f"Voynich {lang_want}"
        else:
            short_label = "Voynich ALL"

    current_folio: Optional[str] = None
    folio_meta: Dict[str, str] = {}
    # (folio, section, hand, loc_code, words)
    raw_lines: List[Tuple[str, str, str, str, List[str]]] = []

    with p.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            m_hdr = FOLIO_HDR_RE.match(line)
            if m_hdr:
                current_folio = m_hdr.group(1)
                folio_meta = dict(META_KV_RE.findall(m_hdr.group(2)))
                continue
            m_ln = LINE_RE.match(line)
            if m_ln and current_folio:
                folio, _lnum, loc_code, text = m_ln.groups()
                currier_lang = folio_meta.get("L", "?").upper()
                hand = folio_meta.get("H", "?").upper()
                if lang_want != "ALL" and currier_lang != lang_want:
                    continue
                if hand_want != "ALL" and hand != hand_want:
                    continue
                # Keep running prose paragraphs (@P0, *P0, +P0, =Pt, etc.), skip standalone labels
                if "P" not in loc_code:
                    continue
                section = folio_meta.get("I", "?")
                words = clean_eva_line(text)
                if words:
                    raw_lines.append((folio, section, hand, loc_code, words))

    tokens: List[TokenRec] = []
    lines: List[List[str]] = []
    pages_seen: List[str] = []
    pages_set = set()
    para_idx = 0

    for idx, (folio, section, hand, loc_code, words) in enumerate(raw_lines):
        if folio not in pages_set:
            pages_set.add(folio)
            pages_seen.append(folio)

        is_para_start = loc_code.startswith("@") or loc_code.startswith("*")
        if is_para_start or idx == 0 or raw_lines[idx - 1][0] != folio:
            para_idx += 1
            if not is_para_start and (idx == 0 or raw_lines[idx - 1][0] != folio):
                is_para_start = True

        is_para_end = loc_code.startswith("=")
        if not is_para_end and idx + 1 < len(raw_lines):
            next_folio, _, _, next_loc, _ = raw_lines[idx + 1]
            if next_folio != folio or next_loc.startswith("@") or next_loc.startswith("*"):
                is_para_end = True
        elif idx + 1 == len(raw_lines):
            is_para_end = True

        lines.append(words)
        L = len(words)
        for pos, w in enumerate(words):
            tokens.append(
                TokenRec(
                    word=w,
                    section=section,
                    page_id=folio,
                    para_idx=para_idx,
                    line_idx=idx,
                    pos_in_line=pos,
                    line_len=L,
                    is_para_start=is_para_start,
                    is_para_end=is_para_end,
                    hand=hand,
                )
            )

    return CorpusData(
        name=name,
        short_label=short_label,
        kind="voynich",
        lines=lines,
        tokens=tokens,
        pages=pages_seen,
    )


def load_macer_latin_only(
    path: Union[Path, str] = MACER_PATH,
    max_tokens: int = 24000,
) -> CorpusData:
    """
    Load ONLY Macer Floridus (`De Viribus Herbarum`) medieval botanical Latin.
    Strictly single-author — never mixed with Celsus or metadata files.
    """
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    entries = list(data.items())
    n = max(1, len(entries))
    blocks: List[Tuple[str, str, List[str]]] = []
    for i, (plant, words) in enumerate(entries):
        clean = [strip_accents_ascii(w) for w in words]
        clean = [w for w in clean if w]
        if not clean:
            continue
        sec_id = f"S{min(4, int(i * 5 / n))}"
        blocks.append((sec_id, f"macer_{i:03d}_{plant[:12]}", clean))

    return build_structured_corpus(
        name="Latim Medieval — Macer Floridus (Puro)",
        short_label="Latim Macer",
        kind="natural",
        sections_words=blocks,
        line_width=9,
        para_lines=6,
        max_tokens=max_tokens,
        hand="LA",
    )


def load_celsus_latin_only(
    path: Union[Path, str] = CELSE_PATH,
    min_tokens: int = 5000,
    max_tokens: int = 24000,
) -> Optional[CorpusData]:
    """
    Load ONLY Celsus (`De Medicina`) if `CELSE.json.gz` contains >= `min_tokens`
    of genuine running Latin prose (rejects cryptanalysis experiment metadata JSONs).
    Returns `None` when no genuine running prose corpus of sufficient size is present.
    """
    p = Path(path)
    if not p.exists():
        return None
    try:
        with gzip.open(p, "rt", encoding="utf-8", errors="ignore") as gz:
            cdata = json.load(gz)
    except Exception:
        return None

    # Guard against Alex's cryptanalysis result JSON (keys: ajustement, annonces, tests, ...)
    if isinstance(cdata, dict) and {"ajustement", "annonces", "tests"}.issubset(cdata.keys()):
        return None

    words: List[str] = []
    if isinstance(cdata, list) and all(isinstance(x, str) for x in cdata):
        words = [strip_accents_ascii(x) for x in cdata]
    elif isinstance(cdata, dict):
        for v in cdata.values():
            if isinstance(v, list) and all(isinstance(x, str) for x in v):
                words.extend(strip_accents_ascii(x) for x in v)
            elif isinstance(v, str):
                words.extend(strip_accents_ascii(w) for w in re.findall(r"[a-zA-Z]+", v))
    words = [w for w in words if w]

    if len(words) < min_tokens:
        return None

    words = words[:max_tokens]
    page_size = 240
    n_pages = max(1, (len(words) + page_size - 1) // page_size)
    blocks: List[Tuple[str, str, List[str]]] = []
    for pi in range(n_pages):
        chunk = words[pi * page_size : (pi + 1) * page_size]
        sec_id = f"S{min(4, int(pi * 5 / n_pages))}"
        blocks.append((sec_id, f"celsus_{pi:03d}", chunk))

    return build_structured_corpus(
        name="Latim Clássico — Celsus De Medicina (Puro)",
        short_label="Latim Celsus",
        kind="natural",
        sections_words=blocks,
        line_width=9,
        para_lines=6,
        max_tokens=max_tokens,
        hand="LA",
    )


def load_wiki5sec_corpus(
    path: Union[Path, str],
    name: str,
    short_label: str,
    max_tokens: int = 22000,
) -> CorpusData:
    """
    Load a 5-section thematic Wikipedia corpus (`wiki5sec_pt.json`, `_it.json`, `_fi.json`).
    Interleaves 240-token pages across all 5 sections (H, A, B, P, S) so alternating
    50/50 train/test page splits see every thematic section evenly.
    """
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    sec_ids = [s for s in ["H", "A", "B", "P", "S"] if s in data and data[s]]
    per_sec = max_tokens // max(1, len(sec_ids))

    sec_chunks: Dict[str, List[Tuple[str, str, List[str]]]] = {}
    for sec_id in sec_ids:
        all_w: List[str] = []
        for art in data[sec_id]:
            for w in art.get("words", []):
                wl = w.strip().lower()
                if wl:
                    all_w.append(wl)
        all_w = all_w[:per_sec]
        chunks: List[Tuple[str, str, List[str]]] = []
        for pi in range(0, len(all_w), 240):
            chunks.append((sec_id, f"{sec_id}_{pi // 240:03d}", all_w[pi : pi + 240]))
        sec_chunks[sec_id] = chunks

    blocks: List[Tuple[str, str, List[str]]] = []
    max_len = max((len(v) for v in sec_chunks.values()), default=0)
    for idx in range(max_len):
        for sec_id in sec_ids:
            if idx < len(sec_chunks[sec_id]):
                blocks.append(sec_chunks[sec_id][idx])

    return build_structured_corpus(
        name=name,
        short_label=short_label,
        kind="natural",
        sections_words=blocks,
        line_width=9,
        para_lines=6,
        max_tokens=max_tokens,
        hand="NAT",
    )


def generate_alex_fabriquer4_control(
    voynich_b: CorpusData,
    seed: int = 42,
) -> CorpusData:
    """
    Run alxbouchard's `fabriquer4.py` + `REGLAGES4.json` (meaningless copying generator v4)
    preserving Voynich B's section & paragraph layout as a rigorous negative control.
    """
    fab_dir = REPO_ROOT / "research/2026-12-19-fabrication"
    deb_dir = REPO_ROOT / "research/2026-12-26-debuts-de-ligne"
    if str(fab_dir) not in sys.path:
        sys.path.insert(0, str(fab_dir))
    if str(deb_dir) not in sys.path:
        sys.path.insert(0, str(deb_dir))

    saved_argv = sys.argv
    sys.argv = ["fabriquer4.py"]
    try:
        import fabriquer3 as F3  # type: ignore
        import fabriquer4 as F4  # type: ignore

        reglages = json.loads((fab_dir / "REGLAGES4.json").read_text(encoding="utf-8"))
        mep, reserve, _vocab, marques = F4.section("B", reglages.get("reserve", 200))
        # Crucial: train F3's character Markov chain on the reserve (as F4.mesurer does)
        F3.CHAINE.clear()
        F3.CHAINE.update(F3.apprendre(reserve))
        gen_pages = F4.fabriquer(mep, reserve, reglages, marques, graine=seed)
    finally:
        sys.argv = saved_argv

    vb_page_sec: Dict[str, str] = {}
    for t in voynich_b.tokens:
        if t.page_id not in vb_page_sec:
            vb_page_sec[t.page_id] = t.section
    vb_secs = [vb_page_sec[p] for p in voynich_b.pages]

    tokens: List[TokenRec] = []
    lines: List[List[str]] = []
    pages_seen: List[str] = []
    para_idx = 0
    line_idx = 0

    for pi, page_lines in enumerate(gen_pages):
        pid = f"gen_{pi:03d}"
        pages_seen.append(pid)
        sec = vb_secs[pi % len(vb_secs)] if vb_secs else f"S{pi % 5}"
        mep_page = mep[pi] if pi < len(mep) else []
        for li, lw in enumerate(page_lines):
            clean = [re.sub(r"[^a-z]", "", w.lower()) for w in lw]
            clean = [w for w in clean if w]
            if not clean:
                continue
            is_p_start = bool(mep_page[li][1]) if li < len(mep_page) else (li == 0)
            if is_p_start or li == 0:
                para_idx += 1
                is_p_start = True
            is_p_end = (li + 1 == len(page_lines)) or (
                li + 1 < len(mep_page) and bool(mep_page[li + 1][1])
            )
            lines.append(clean)
            L = len(clean)
            for pos, w in enumerate(clean):
                tokens.append(
                    TokenRec(
                        word=w,
                        section=sec,
                        page_id=pid,
                        para_idx=para_idx,
                        line_idx=line_idx,
                        pos_in_line=pos,
                        line_len=L,
                        is_para_start=is_p_start,
                        is_para_end=is_p_end,
                        hand="GEN",
                    )
                )
            line_idx += 1

    return CorpusData(
        name=f"Gerador Sem Mensagem (Alex v4, seed={seed})",
        short_label="Gerador v4",
        kind="generator",
        lines=lines,
        tokens=tokens,
        pages=pages_seen,
    )


# =============================================================================
# 4. FOUR CONTROLLED TRANSFORMATIONS (SYLLABIFY, TACHYGRAPHY, NAIBBE, ABJAD)
# =============================================================================

_VOWELS_PT = set("aeiouáéíóúâêôãõàü")
_VOWELS_LA = set("aeiouy")

_DIPHTHONGS_PT = {
    "ai", "ei", "oi", "ui", "au", "eu", "iu", "ou",
    "ãe", "ão", "õe", "ái", "éi", "ói", "áu", "éu",
    "ua", "ue", "uo", "ia", "ie", "io",
}
_DIPHTHONGS_LA = {"ae", "oe", "au", "eu", "ei", "ui"}

_ONSETS_PT = {
    "bl", "br", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "pl", "pr", "tr", "vr",
    "ch", "lh", "nh", "qu", "gu",
}
_ONSETS_LA = {
    "bl", "br", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "pl", "pr", "tr",
    "ch", "ph", "th", "rh", "qu", "gu",
}


def syllabify_word(word: str, lang: str = "pt") -> List[str]:
    """
    Phonological CV/CVC/V syllabifier using Maximal Onset Principle + true diphthongs
    and Romance/Latin muta-cum-liquida / digraph onsets.
    Returns ASCII-folded lowercase syllables so character metrics are directly comparable.
    """
    w = word.strip().lower()
    if not w:
        return []

    is_pt = lang.lower().startswith("pt")
    vowels = _VOWELS_PT if is_pt else _VOWELS_LA
    diphthongs = _DIPHTHONGS_PT if is_pt else _DIPHTHONGS_LA
    valid_onsets = _ONSETS_PT if is_pt else _ONSETS_LA

    # Protect labiovelar 'qu'/'gu' before vowel by treating 'u' as glide (consonantal)
    n = len(w)
    is_v = [ch in vowels for ch in w]
    for i in range(n - 2):
        if w[i] in ("q", "g") and w[i + 1] == "u" and is_v[i + 2]:
            is_v[i + 1] = False

    # Identify vowel nuclei (merging true diphthongs, not triphthongs > 2 except qu+diphthong)
    nuclei: List[Tuple[int, int]] = []  # (start_idx, end_idx_exclusive)
    i = 0
    while i < n:
        if is_v[i]:
            start = i
            if i + 1 < n and is_v[i + 1] and (w[i : i + 2] in diphthongs):
                i += 2
            else:
                i += 1
            nuclei.append((start, i))
        else:
            i += 1

    if len(nuclei) <= 1:
        cleaned = strip_accents_ascii(w)
        return [cleaned] if cleaned else []

    # Compute split points between consecutive nuclei via Maximal Onset Principle
    splits: List[int] = [0]
    for k in range(len(nuclei) - 1):
        c_start = nuclei[k][1]
        c_end = nuclei[k + 1][0]
        c_len = c_end - c_start
        if c_len == 0:
            split_at = c_start
        elif c_len == 1:
            split_at = c_start  # V | CV
        elif c_len == 2:
            pair = w[c_start:c_end]
            if pair in valid_onsets:
                split_at = c_start  # V | CCV (indivisible onset)
            else:
                split_at = c_start + 1  # VC | CV
        else:
            last2 = w[c_end - 2 : c_end]
            if last2 in valid_onsets:
                split_at = c_end - 2
            else:
                split_at = c_end - 1
        splits.append(split_at)
    splits.append(n)

    syls: List[str] = []
    for a, b in zip(splits[:-1], splits[1:]):
        s = strip_accents_ascii(w[a:b])
        if s:
            syls.append(s)
    return syls


def transform_syllabify(
    corpus: CorpusData,
    lang: str = "pt",
    name: str = "",
    short_label: str = "",
    line_width: int = 9,
    para_lines: int = 6,
    max_tokens: int = 24000,
) -> CorpusData:
    """
    Transform #1: Syllabic Tachygraphy (Ruckman 2026 hypothesis).
    Splits each word into real phonological CV/CVC/V syllables so each syllable
    becomes an independent token, re-wrapped at ~9 tokens/line.
    """
    if not name:
        name = f"{corpus.short_label} → Silabificado ({lang.upper()})"
    if not short_label:
        short_label = f"{corpus.short_label} [Sil]"

    out_blocks: List[Tuple[str, str, List[str]]] = []
    for sec_id, page_id, words in _extract_page_blocks(corpus):
        syl_tokens: List[str] = []
        for w in words:
            syl_tokens.extend(syllabify_word(w, lang=lang))
        if syl_tokens:
            out_blocks.append((sec_id, f"syl_{page_id}", syl_tokens))

    return build_structured_corpus(
        name=name,
        short_label=short_label,
        kind="transformed",
        sections_words=out_blocks,
        line_width=line_width,
        para_lines=para_lines,
        max_tokens=max_tokens,
        hand="XFORM",
    )


_PROCLITIC_PREFIX_MAP: Dict[str, str] = {
    # Portuguese & Romance proclitics
    "de": "d", "do": "do", "da": "da", "dos": "ds", "das": "ds",
    "em": "n", "no": "no", "na": "na", "nos": "ns", "nas": "ns",
    "a": "a", "o": "o", "e": "e", "os": "os", "as": "as", "ao": "ao",
    "com": "c", "por": "p", "para": "pr", "que": "q", "se": "s",
    "um": "u", "uma": "u", "seu": "su", "sua": "su",
    # Latin proclitics & conjunctions/prepositions
    "et": "t", "in": "in", "ad": "ad", "cum": "c", "ex": "x", "ab": "ab",
    "per": "p", "pro": "pr", "sub": "sb", "ut": "ut", "non": "n", "ne": "n",
    "si": "s", "qui": "q", "quod": "qd", "quam": "qm", "sed": "sd",
    "aut": "at", "vel": "vl", "ac": "ac", "atque": "aq", "hoc": "h",
    "est": "st", "sunt": "sn",
    # Italian proclitics
    "di": "d", "il": "l", "la": "l", "lo": "l", "le": "l", "un": "u", "una": "u",
}

_TACHY_ENDING_RULES: List[Tuple[str, str]] = [
    ("orum", "or"), ("arum", "ar"), ("erum", "er"),
    ("ibus", "ib"), ("ebus", "eb"),
    ("mente", "mt"), ("mento", "mt"), ("menta", "mt"),
    ("tionis", "tn"), ("tionem", "tn"), ("tione", "tn"), ("tion", "tn"),
    ("coes", "tn"), ("cao", "tn"), ("sao", "sn"),
    ("ntur", "tr"), ("tur", "tr"), ("mur", "mr"),
    ("ando", "nd"), ("endo", "nd"), ("indo", "nd"),
    ("ante", "nt"), ("ente", "nt"), ("inte", "nt"),
    ("atus", "at"), ("atum", "at"), ("atis", "at"),
    ("amus", "am"), ("emus", "em"), ("imus", "im"),
    ("que", "q"),
    ("um", "n"), ("am", "n"), ("em", "n"), ("im", "n"),
    ("us", "y"), ("os", "y"), ("is", "y"), ("es", "y"), ("as", "y"),
    ("ae", "e"),
]

_ASCII_VOWELS = set("aeiou")


def _tachygraphy_abbreviate_word(word: str) -> str:
    """Apply medieval suspension endings + unstressed internal vowel syncope."""
    w = strip_accents_ascii(word)
    if len(w) <= 3:
        return w

    # 1. Normalize common medieval morphological endings (only if stem >= 2 chars remains)
    ending = ""
    stem = w
    for suf, repl in _TACHY_ENDING_RULES:
        if len(w) >= len(suf) + 2 and w.endswith(suf):
            stem = w[: -len(suf)]
            ending = repl
            break

    # 2. Drop unstressed internal vowels in words >= 5 chars (preserve char 0 and ending)
    if len(w) >= 5 and len(stem) >= 3:
        chars = [stem[0]]
        consec_cons = 0 if stem[0] in _ASCII_VOWELS else 1
        for idx in range(1, len(stem)):
            ch = stem[idx]
            is_last_of_stem = (idx == len(stem) - 1) and not ending
            if ch in _ASCII_VOWELS and not is_last_of_stem:
                # Keep vowel only if dropping would create a 4-consonant cluster
                if consec_cons >= 3:
                    chars.append(ch)
                    consec_cons = 0
                else:
                    continue
            else:
                chars.append(ch)
                consec_cons = 0 if ch in _ASCII_VOWELS else consec_cons + 1
        stem = "".join(chars)

    out = stem + ending
    return out if out else w


def transform_medieval_tachygraphy(
    corpus: CorpusData,
    name: str = "",
    short_label: str = "",
    line_width: int = 9,
    para_lines: int = 6,
    max_tokens: int = 24000,
) -> CorpusData:
    """
    Transform #2: Medieval Romance/Latin Tachygraphy (Shorthand & Clitic Fusion).
    1. Merges short proclitic function words (de/em/a/o/e/et/in/ad/cum/...) onto the next word's prefix.
    2. Normalizes common morphological endings (medieval suspension/contraction marks).
    3. Drops unstressed internal vowels in words of length >= 5.
    """
    if not name:
        name = f"{corpus.short_label} → Taquigrafia Medieval"
    if not short_label:
        short_label = f"{corpus.short_label} [Taq]"

    out_blocks: List[Tuple[str, str, List[str]]] = []
    for sec_id, page_id, words in _extract_page_blocks(corpus):
        clean_words = [strip_accents_ascii(w) for w in words]
        clean_words = [w for w in clean_words if w]
        tachy: List[str] = []
        i = 0
        n = len(clean_words)
        while i < n:
            w = clean_words[i]
            if w in _PROCLITIC_PREFIX_MAP and i + 1 < n:
                pref = _PROCLITIC_PREFIX_MAP[w]
                nxt = clean_words[i + 1]
                # Fuse up to 2 chained proclitics onto the following content word
                if nxt in _PROCLITIC_PREFIX_MAP and i + 2 < n:
                    pref2 = _PROCLITIC_PREFIX_MAP[nxt]
                    host = _tachygraphy_abbreviate_word(clean_words[i + 2])
                    tachy.append(pref + pref2 + host)
                    i += 3
                else:
                    host = _tachygraphy_abbreviate_word(nxt)
                    tachy.append(pref + host)
                    i += 2
            else:
                tachy.append(_tachygraphy_abbreviate_word(w))
                i += 1
        if tachy:
            out_blocks.append((sec_id, f"taq_{page_id}", tachy))

    return build_structured_corpus(
        name=name,
        short_label=short_label,
        kind="transformed",
        sections_words=out_blocks,
        line_width=line_width,
        para_lines=para_lines,
        max_tokens=max_tokens,
        hand="XFORM",
    )


# Voynich-like 3-slot inventories for the Naibbe verbose slot cipher
_NAIBBE_PREFIXES = [
    "qo", "ch", "sh", "ok", "ot", "ol", "da", "yk",
    "yt", "ct", "cp", "so", "do", "to", "ko", "lo",
]
# Tightly constrained medial cores mimicking Voynich's low-entropy interior (Kinnison 2026)
_NAIBBE_CORES = [
    "ee", "eo", "ek", "et", "he", "ke", "te", "ea", "oe", "ei",
]
_NAIBBE_CORE_PROBS = np.array(
    [0.24, 0.16, 0.12, 0.11, 0.10, 0.09, 0.08, 0.04, 0.03, 0.03], dtype=np.float64
)
_NAIBBE_SUFFIXES = [
    "dy", "ey", "in", "ol", "or", "ar", "al", "hy",
    "ky", "ty", "ly", "ry", "sy", "am", "an", "on",
]
_NAIBBE_TABLE_PROBS = np.array([0.40, 0.28, 0.20, 0.12], dtype=np.float64)


def _build_naibbe_tables(seed: int) -> List[Dict[str, str]]:
    """
    Deterministically construct 4 homophonic Voynich-like 3-slot (`prefix + core + suffix`)
    cipher tables covering all 26 unigrams and 676 bigrams (`a..z`).
    High-entropy prefix & suffix slots flank a low-entropy medial core slot, reproducing
    the characteristic medial entropy collapse of Greshko (2025) / Kinnison (2026).
    """
    rng = np.random.default_rng(seed)
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    units = list(alphabet) + [a + b for a in alphabet for b in alphabet]

    # Build a shuffled pool of 3-slot tokens with strongly concentrated medial cores
    # (pos 1-2: 16 prefixes, pos 3-4: Zipf-weighted medial core, pos 5-6: 16 suffixes)
    tables: List[Dict[str, str]] = []
    for t_idx in range(4):
        tbl: Dict[str, str] = {}
        # Assign each table a shifted preference over prefixes & suffixes while sharing
        # the constrained medial core distribution so homophones vary at edges more than core.
        pref_perm = list(rng.permutation(_NAIBBE_PREFIXES))
        suf_perm = list(rng.permutation(_NAIBBE_SUFFIXES))
        for u_idx, unit in enumerate(units):
            # Deterministic table-specific slot selection with strong medial core concentration
            p_idx = int((u_idx * 7 + t_idx * 3 + rng.integers(0, 16)) % len(pref_perm))
            s_idx = int((u_idx * 11 + t_idx * 5 + rng.integers(0, 16)) % len(suf_perm))
            core = str(rng.choice(_NAIBBE_CORES, p=_NAIBBE_CORE_PROBS))
            # Unigrams occasionally get 1-char medial 'e'/'o' (5-char token); bigrams get 6-char token
            if len(unit) == 1 and rng.random() < 0.55:
                core_use = core[0]
            else:
                core_use = core
            tbl[unit] = pref_perm[p_idx] + core_use + suf_perm[s_idx]
        tables.append(tbl)
    return tables


def transform_naibbe_verbose_slots(
    corpus: CorpusData,
    name: str = "",
    short_label: str = "",
    seed: int = 42,
    line_width: int = 9,
    para_lines: int = 6,
    max_tokens: int = 24000,
) -> CorpusData:
    """
    Transform #3: Deterministic Naibbe-style Verbose Slot Cipher (Greshko 2025 / Kinnison 2026).
    Strips spaces inside each page, segments plaintext probabilistically into unigrams (35%)
    and bigrams (65%), and encrypts each unit using 4 homophonic tables into Voynich-like
    3-slot tokens (`prefix + constrained_core + suffix`).
    """
    if not name:
        name = f"{corpus.short_label} → Cifra Naibbe 3-Slots (seed={seed})"
    if not short_label:
        short_label = f"{corpus.short_label} [Naibbe]"

    tables = _build_naibbe_tables(seed=seed)
    rng = np.random.default_rng(seed + 1009)

    out_blocks: List[Tuple[str, str, List[str]]] = []
    for sec_id, page_id, words in _extract_page_blocks(corpus):
        stream = "".join(strip_accents_ascii(w) for w in words)
        if not stream:
            continue
        cipher_tokens: List[str] = []
        i = 0
        n = len(stream)
        while i < n:
            if i + 1 < n and rng.random() < 0.65:
                unit = stream[i : i + 2]
                i += 2
            else:
                unit = stream[i : i + 1]
                i += 1
            t_choice = int(rng.choice(4, p=_NAIBBE_TABLE_PROBS))
            cipher_tokens.append(tables[t_choice][unit])
        if cipher_tokens:
            out_blocks.append((sec_id, f"nai_{page_id}", cipher_tokens))

    return build_structured_corpus(
        name=name,
        short_label=short_label,
        kind="transformed",
        sections_words=out_blocks,
        line_width=line_width,
        para_lines=para_lines,
        max_tokens=max_tokens,
        hand="XFORM",
    )


def transform_consonantal_abjad(
    corpus: CorpusData,
    name: str = "",
    short_label: str = "",
    line_width: int = 9,
    para_lines: int = 6,
    max_tokens: int = 24000,
) -> CorpusData:
    """
    Transform #4: Consonantal Abjad / Vowel-Drop Shorthand Control.
    Strips internal vowels (keeping initial char and final vowel/matres lectionis on words
    that would otherwise collapse to <2 chars), preserving original word boundaries.
    """
    if not name:
        name = f"{corpus.short_label} → Abjad Consonantal"
    if not short_label:
        short_label = f"{corpus.short_label} [Abjad]"

    out_blocks: List[Tuple[str, str, List[str]]] = []
    for sec_id, page_id, words in _extract_page_blocks(corpus):
        abj_tokens: List[str] = []
        for raw_w in words:
            w = strip_accents_ascii(raw_w)
            if not w:
                continue
            if len(w) <= 2:
                abj_tokens.append(w)
                continue
            cons = [w[0]] + [ch for ch in w[1:-1] if ch not in _ASCII_VOWELS]
            # Preserve final character (consonant or matres lectionis ending vowel)
            cons.append(w[-1])
            abj_tokens.append("".join(cons))
        if abj_tokens:
            out_blocks.append((sec_id, f"abj_{page_id}", abj_tokens))

    return build_structured_corpus(
        name=name,
        short_label=short_label,
        kind="transformed",
        sections_words=out_blocks,
        line_width=line_width,
        para_lines=para_lines,
        max_tokens=max_tokens,
        hand="XFORM",
    )


# =============================================================================
# 5. INFORMATION-THEORETIC HELPERS & HIGH-PRECISION DIAGNOSTICS
# =============================================================================

def entropy_bits(counts: Sequence[int]) -> float:
    total = sum(counts)
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counts:
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return h


def mutual_information_arrays(x: np.ndarray, y: np.ndarray, nx: int, ny: int) -> float:
    """Fast vectorized plug-in mutual information I(X; Y) in bits for integer arrays."""
    n = len(x)
    if n == 0 or nx <= 1 or ny <= 1:
        return 0.0
    joint_idx = x.astype(np.int64) * ny + y.astype(np.int64)
    cxy = np.bincount(joint_idx, minlength=nx * ny).reshape(nx, ny).astype(np.float64)
    pxy = cxy / n
    px = pxy.sum(axis=1, keepdims=True)
    py = pxy.sum(axis=0, keepdims=True)
    mask = pxy > 0
    denom = px * py
    return float(np.sum(pxy[mask] * np.log2(pxy[mask] / denom[mask])))


def _encode_pairs(pairs: Sequence[Tuple[str, str]]) -> Tuple[np.ndarray, np.ndarray, int, int]:
    if not pairs:
        return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.int32), 0, 0
    xm: Dict[str, int] = {}
    ym: Dict[str, int] = {}
    xs = np.empty(len(pairs), dtype=np.int32)
    ys = np.empty(len(pairs), dtype=np.int32)
    for i, (a, b) in enumerate(pairs):
        ai = xm.get(a)
        if ai is None:
            ai = len(xm)
            xm[a] = ai
        bi = ym.get(b)
        if bi is None:
            bi = len(ym)
            ym[b] = bi
        xs[i] = ai
        ys[i] = bi
    return xs, ys, len(xm), len(ym)


def _debiased_mi_stats(
    pairs: Sequence[Tuple[str, str]],
    n_perm: int,
    rng: np.random.Generator,
) -> Dict[str, float]:
    """Compute raw MI, permutation null mean/std, bias-corrected excess MI, and z-score."""
    n = len(pairs)
    if n < 20:
        return {"n": n, "mi_raw": 0.0, "mi_null": 0.0, "mi_excess": 0.0, "z_score": 0.0}
    xs, ys, nx, ny = _encode_pairs(pairs)
    mi_raw = mutual_information_arrays(xs, ys, nx, ny)
    nulls = np.empty(n_perm, dtype=np.float64)
    for p in range(n_perm):
        perm_y = ys[rng.permutation(n)]
        nulls[p] = mutual_information_arrays(xs, perm_y, nx, ny)
    null_mean = float(np.mean(nulls))
    null_std = float(np.std(nulls, ddof=1)) if n_perm > 1 else 0.0
    mi_excess = mi_raw - null_mean
    z = mi_excess / max(1e-9, null_std)
    return {
        "n": n,
        "mi_raw": mi_raw,
        "mi_null": null_mean,
        "mi_excess": mi_excess,
        "z_score": z,
    }


def _matched_n_debiased_mi(
    pairs: Sequence[Tuple[str, str]],
    target_n: int,
    n_perm: int,
    rng: np.random.Generator,
) -> Dict[str, float]:
    """
    Subsample `pairs` to `target_n` without replacement across `n_perm` draws and
    compute exact matched-sample raw MI and excess MI (eliminates finite-sample bias
    when comparing large intra-line sets against smaller cross-line sets).
    """
    n = len(pairs)
    if target_n < 20 or n < 20:
        return {"n": min(n, target_n), "mi_raw": 0.0, "mi_null": 0.0, "mi_excess": 0.0}
    if n <= target_n:
        st = _debiased_mi_stats(pairs, n_perm=n_perm, rng=rng)
        return {"n": n, "mi_raw": st["mi_raw"], "mi_null": st["mi_null"], "mi_excess": st["mi_excess"]}

    xs, ys, nx, ny = _encode_pairs(pairs)
    raws = np.empty(n_perm, dtype=np.float64)
    nulls = np.empty(n_perm, dtype=np.float64)
    for p in range(n_perm):
        idx = rng.choice(n, size=target_n, replace=False)
        sx = xs[idx]
        sy = ys[idx]
        raws[p] = mutual_information_arrays(sx, sy, nx, ny)
        nulls[p] = mutual_information_arrays(sx, sy[rng.permutation(target_n)], nx, ny)
    raw_mean = float(np.mean(raws))
    null_mean = float(np.mean(nulls))
    return {
        "n": target_n,
        "mi_raw": raw_mean,
        "mi_null": null_mean,
        "mi_excess": raw_mean - null_mean,
    }


def analyze_medial_entropy_collapse(corpus: CorpusData) -> dict:
    """
    Diagnostic 1 — Kinnison (2026) Medial Entropy Collapse & Prefix-Suffix Coupling.

    Computes positional character Shannon entropy H(c_k) for 1-based positions k=1..6
    inside tokens of length >= 4, plus:
      - `h_last`: H(c_last) across all tokens of length >= 4
      - `medial_min_over_edge`: min(H_3, H_4) / mean(H_1, H_last)
      - `prefix2_suffix2_mi`: I(w[:2]; w[-2:]) in bits across tokens of length >= 4
      - `h_pos_len6plus`: strictly-medial check on tokens of length >= 6
    """
    words4 = [t.word for t in corpus.tokens if len(t.word) >= 4]
    n4 = len(words4)
    mean_len = float(np.mean([len(t.word) for t in corpus.tokens])) if corpus.tokens else 0.0

    h_pos: Dict[int, float] = {}
    n_pos: Dict[int, int] = {}
    for k in range(1, 7):
        chars = [w[k - 1] for w in words4 if len(w) >= k]
        n_pos[k] = len(chars)
        h_pos[k] = round(entropy_bits(list(collections.Counter(chars).values())), 4)

    last_chars = [w[-1] for w in words4]
    h_last = round(entropy_bits(list(collections.Counter(last_chars).values())), 4)
    h_edge_mean = 0.5 * (h_pos[1] + h_last)
    medial_min = min(h_pos[3], h_pos[4])
    medial_min_over_edge = medial_min / max(1e-9, h_edge_mean)

    # Strictly-medial cross-check on tokens of length >= 6 (pos 3 & 4 are never edges)
    words6 = [w for w in words4 if len(w) >= 6]
    h_pos_len6: Dict[int, float] = {}
    for k in range(1, 7):
        chars6 = [w[k - 1] for w in words6]
        h_pos_len6[k] = round(entropy_bits(list(collections.Counter(chars6).values())), 4)
    if words6:
        h_last6 = entropy_bits(list(collections.Counter(w[-1] for w in words6).values()))
        medial_ratio_len6 = min(h_pos_len6[3], h_pos_len6[4]) / max(1e-9, 0.5 * (h_pos_len6[1] + h_last6))
    else:
        medial_ratio_len6 = 0.0

    # Prefix(2) x Suffix(2) internal coupling MI (bits)
    ps_pairs = [(w[:2], w[-2:]) for w in words4]
    xs, ys, nx, ny = _encode_pairs(ps_pairs)
    prefix2_suffix2_mi = mutual_information_arrays(xs, ys, nx, ny)

    return {
        "n_tokens_total": len(corpus.tokens),
        "n_tokens_len4plus": n4,
        "n_tokens_len6plus": len(words6),
        "mean_word_len": round(mean_len, 3),
        "h_pos": h_pos,
        "n_pos": n_pos,
        "h_last": h_last,
        "h_edge_mean": round(h_edge_mean, 4),
        "medial_min": round(medial_min, 4),
        "medial_min_over_edge": round(medial_min_over_edge, 4),
        "h_pos_len6plus": h_pos_len6,
        "medial_min_over_edge_len6plus": round(medial_ratio_len6, 4),
        "prefix2_suffix2_mi": round(prefix2_suffix2_mi, 4),
    }


def _suf2_agreement_stats(
    pairs: Sequence[Tuple[str, str]],
    n_perm: int,
    rng: np.random.Generator,
) -> Dict[str, float]:
    """Obs/Exp ratio and permutation z-score for identical 2-char suffix agreement."""
    valid = [(a[-2:], b[-2:]) for a, b in pairs if len(a) >= 3 and len(b) >= 3]
    n = len(valid)
    if n < 20:
        return {"n": n, "ratio": 1.0, "z_score": 0.0, "obs_rate": 0.0, "exp_rate": 0.0}

    # Map suffixes to shared integer IDs so a == b is a fast vector compare
    smap: Dict[str, int] = {}
    a_arr = np.empty(n, dtype=np.int32)
    b_arr = np.empty(n, dtype=np.int32)
    for i, (sa, sb) in enumerate(valid):
        ai = smap.get(sa)
        if ai is None:
            ai = len(smap)
            smap[sa] = ai
        bi = smap.get(sb)
        if bi is None:
            bi = len(smap)
            smap[sb] = bi
        a_arr[i] = ai
        b_arr[i] = bi

    obs = int(np.sum(a_arr == b_arr))
    perm_obs = np.empty(n_perm, dtype=np.float64)
    for p in range(n_perm):
        perm_obs[p] = float(np.sum(a_arr == b_arr[rng.permutation(n)]))

    exp_mean = float(np.mean(perm_obs))
    exp_std = float(np.std(perm_obs, ddof=1)) if n_perm > 1 else 0.0
    ratio = obs / max(1e-9, exp_mean)
    z_score = (obs - exp_mean) / max(1e-9, exp_std)
    return {
        "n": n,
        "ratio": ratio,
        "z_score": z_score,
        "obs_rate": obs / n,
        "exp_rate": exp_mean / n,
    }


def analyze_intraline_vs_crossline(
    corpus: CorpusData,
    n_perm: int = 40,
    seed: int = 42,
) -> dict:
    """
    Diagnostic 2 — Intra-Line vs Cross-Line Structural Continuity (Tessio22 2026 test).

    Compares adjacent non-identical token pairs `(w_i, w_{i+1})` strictly inside the
    SAME paragraph:
      - Intra-line: same line (`line_idx` equal)
      - Cross-line: last word of line L -> first word of line L+1 (same paragraph)

    Evaluates:
      1. `suf2_agreement_intra` vs `suf2_agreement_cross` (Obs/Exp ratio + permutation z-score)
      2. `sandhi_mi_intra` vs `sandhi_mi_cross` (permutation-debiased I(last char w_i; first char w_{i+1})
         in bits, plus matched-N drop ratio `cross / intra_matched_n`)
      3. `word_mi_intra` vs `word_mi_cross` (top-150 word bigram debiased MI intra vs cross,
         plus matched-N drop ratio `cross / intra_matched_n`)
    """
    rng = np.random.default_rng(seed)

    intra_pairs: List[Tuple[str, str]] = []
    cross_pairs: List[Tuple[str, str]] = []
    toks = corpus.tokens
    for i in range(len(toks) - 1):
        t1, t2 = toks[i], toks[i + 1]
        if t1.page_id != t2.page_id or t1.para_idx != t2.para_idx:
            continue
        if t1.word == t2.word:
            continue
        if t1.line_idx == t2.line_idx:
            intra_pairs.append((t1.word, t2.word))
        elif (
            t2.line_idx == t1.line_idx + 1
            and t1.pos_in_line == t1.line_len - 1
            and t2.pos_in_line == 0
        ):
            cross_pairs.append((t1.word, t2.word))

    # 1. Suffix-2 agreement (Obs/Exp + z-score)
    suf_intra = _suf2_agreement_stats(intra_pairs, n_perm=n_perm, rng=rng)
    suf_cross = _suf2_agreement_stats(cross_pairs, n_perm=n_perm, rng=rng)

    # 2. Boundary Sandhi MI: I(last char of w_i; first char of w_{i+1})
    sandhi_intra_pairs = [(a[-1], b[0]) for a, b in intra_pairs if a and b]
    sandhi_cross_pairs = [(a[-1], b[0]) for a, b in cross_pairs if a and b]
    s_intra = _debiased_mi_stats(sandhi_intra_pairs, n_perm=n_perm, rng=rng)
    s_cross = _debiased_mi_stats(sandhi_cross_pairs, n_perm=n_perm, rng=rng)
    s_intra_matched = _matched_n_debiased_mi(
        sandhi_intra_pairs, target_n=len(sandhi_cross_pairs), n_perm=n_perm, rng=rng
    )
    sandhi_drop_ratio = (
        s_cross["mi_excess"] / s_intra_matched["mi_excess"]
        if s_intra_matched["mi_excess"] > 1e-4
        else float("nan")
    )

    # 3. Top-150 Word Bigram MI: intra-line vs cross-line (with matched-N debiasing)
    wc = collections.Counter(t.word for t in toks)
    top150 = {w for w, _ in wc.most_common(150)}
    w_intra_pairs = [(a, b) for a, b in intra_pairs if a in top150 and b in top150]
    w_cross_pairs = [(a, b) for a, b in cross_pairs if a in top150 and b in top150]
    w_intra = _debiased_mi_stats(w_intra_pairs, n_perm=n_perm, rng=rng)
    w_cross = _debiased_mi_stats(w_cross_pairs, n_perm=n_perm, rng=rng)
    w_intra_matched = _matched_n_debiased_mi(
        w_intra_pairs, target_n=len(w_cross_pairs), n_perm=n_perm, rng=rng
    )
    word_drop_ratio = (
        w_cross["mi_excess"] / w_intra_matched["mi_excess"]
        if w_intra_matched["mi_excess"] > 1e-4
        else float("nan")
    )

    return {
        "n_intra_pairs": len(intra_pairs),
        "n_cross_pairs": len(cross_pairs),
        # Suffix-2 agreement
        "suf2_agreement_intra": round(suf_intra["ratio"], 4),
        "suf2_agreement_intra_z": round(suf_intra["z_score"], 2),
        "suf2_agreement_cross": round(suf_cross["ratio"], 4),
        "suf2_agreement_cross_z": round(suf_cross["z_score"], 2),
        "suf2_agreement_n_intra": int(suf_intra["n"]),
        "suf2_agreement_n_cross": int(suf_cross["n"]),
        # Boundary Sandhi MI (debiased bits, plus raw & z-scores)
        "sandhi_mi_intra": round(s_intra["mi_excess"], 4),
        "sandhi_mi_intra_matched_n": round(s_intra_matched["mi_excess"], 4),
        "sandhi_mi_cross": round(s_cross["mi_excess"], 4),
        "sandhi_mi_intra_raw": round(s_intra["mi_raw"], 4),
        "sandhi_mi_cross_raw": round(s_cross["mi_raw"], 4),
        "sandhi_mi_intra_z": round(s_intra["z_score"], 2),
        "sandhi_mi_cross_z": round(s_cross["z_score"], 2),
        "sandhi_drop_ratio": round(sandhi_drop_ratio, 3) if math.isfinite(sandhi_drop_ratio) else None,
        # Top-150 Word Bigram MI (debiased bits, plus matched-N & z-scores)
        "word_mi_intra": round(w_intra["mi_excess"], 4),
        "word_mi_intra_matched_n": round(w_intra_matched["mi_excess"], 4),
        "word_mi_cross": round(w_cross["mi_excess"], 4),
        "word_mi_intra_raw": round(w_intra["mi_raw"], 4),
        "word_mi_cross_raw": round(w_cross["mi_raw"], 4),
        "word_mi_intra_z": round(w_intra["z_score"], 2),
        "word_mi_cross_z": round(w_cross["z_score"], 2),
        "word_mi_n_intra": int(w_intra["n"]),
        "word_mi_n_cross": int(w_cross["n"]),
        "word_mi_drop_ratio": round(word_drop_ratio, 3) if math.isfinite(word_drop_ratio) else None,
    }


# =============================================================================
# 6. SELF-TEST VERIFICATION HARNESS
# =============================================================================

if __name__ == "__main__":
    print("=== Voynich Lab v2 — Corpora, Transforms & Diagnostics Self-Test ===\n")

    # 1. Load core corpora
    vb = load_voynich_ivtff(ZL3B_PATH, lang_filter="B", hand_filter="ALL", name="Voynich Currier B (ZL3b)", short_label="Voynich B")
    va = load_voynich_ivtff(ZL3B_PATH, lang_filter="A", hand_filter="ALL", name="Voynich Currier A (ZL3b)", short_label="Voynich A")
    vh1 = load_voynich_ivtff(ZL3B_PATH, lang_filter="ALL", hand_filter="1", name="Voynich Hand 1 (ZL3b)", short_label="Voynich H1")
    vh2 = load_voynich_ivtff(ZL3B_PATH, lang_filter="ALL", hand_filter="2", name="Voynich Hand 2 (ZL3b)", short_label="Voynich H2")
    vb_it = load_voynich_ivtff(IT2A_PATH, lang_filter="B", hand_filter="ALL", name="Voynich B (IT2a)", short_label="Voynich B (IT)")

    macer = load_macer_latin_only()
    celsus = load_celsus_latin_only()
    pt = load_wiki5sec_corpus(CORPORA_DIR / "wiki5sec_pt.json", "Português (5 Seções)", "Português PT", max_tokens=22000)
    alex = generate_alex_fabriquer4_control(vb, seed=42)

    print(f"Hands detected in Voynich B: {collections.Counter(t.hand for t in vb.tokens).most_common()}")
    print(f"Celsus loader result: {'None (guarded: CELSE.json.gz is cryptanalysis metadata, not running prose)' if celsus is None else len(celsus.tokens)}")
    print(f"Sample syllabify PT: plantas->{syllabify_word('plantas', 'pt')}, estrela->{syllabify_word('estrela', 'pt')}, coração->{syllabify_word('coração', 'pt')}")
    print(f"Sample syllabify LA: herbarum->{syllabify_word('herbarum', 'la')}, artemisia->{syllabify_word('artemisia', 'la')}, quasdam->{syllabify_word('quasdam', 'la')}\n")

    # 2. Controlled transformations on Macer Latin & Portuguese
    macer_syl = transform_syllabify(macer, lang="la", name="Macer → Silabificado", short_label="Macer [Sil]")
    pt_syl = transform_syllabify(pt, lang="pt", name="PT → Silabificado", short_label="PT [Sil]")
    macer_taq = transform_medieval_tachygraphy(macer, name="Macer → Taquigrafia", short_label="Macer [Taq]")
    pt_taq = transform_medieval_tachygraphy(pt, name="PT → Taquigrafia", short_label="PT [Taq]")
    macer_nai = transform_naibbe_verbose_slots(macer, name="Macer → Naibbe 3-Slots", short_label="Macer [Naibbe]", seed=42)
    pt_nai = transform_naibbe_verbose_slots(pt, name="PT → Naibbe 3-Slots", short_label="PT [Naibbe]", seed=42)
    macer_abj = transform_consonantal_abjad(macer, name="Macer → Abjad", short_label="Macer [Abjad]")

    suite = [
        vb, va, vh1, vh2, vb_it,
        macer, pt,
        macer_syl, pt_syl,
        macer_taq, pt_taq,
        macer_nai, pt_nai,
        macer_abj,
        alex,
    ]

    print(f"{'Corpus':<16} | {'Toks':>6} | {'Vocab':>5} | {'Len':>4} | {'H1':>5} {'H2':>5} {'H3':>5} {'H4':>5} {'H5':>5} {'H6':>5} {'Hlst':>5} | {'Med/Edg':>7} | {'P2xS2':>6}")
    print("-" * 110)
    med_results = {}
    for c in suite:
        m = analyze_medial_entropy_collapse(c)
        med_results[c.short_label] = m
        hp = m["h_pos"]
        print(
            f"{c.short_label:<16} | {len(c.tokens):>6} | {len({t.word for t in c.tokens}):>5} | "
            f"{m['mean_word_len']:>4.2f} | {hp[1]:>5.2f} {hp[2]:>5.2f} {hp[3]:>5.2f} {hp[4]:>5.2f} "
            f"{hp[5]:>5.2f} {hp[6]:>5.2f} {m['h_last']:>5.2f} | "
            f"{m['medial_min_over_edge']:>7.3f} | {m['prefix2_suffix2_mi']:>6.3f}"
        )

    print("\n" + f"{'Corpus':<16} | {'Suf2 In(z)':>13} | {'Suf2 Cr(z)':>13} | {'Sandhi In':>9} {'Cr':>7} {'Cr/In':>6} | {'W150 InM':>8} {'Cr':>7} {'Cr/In':>6}")
    print("-" * 105)
    for c in suite:
        ic = analyze_intraline_vs_crossline(c, n_perm=40)
        sd = f"{ic['sandhi_drop_ratio']:.2f}" if ic["sandhi_drop_ratio"] is not None else "  n/a"
        wd = f"{ic['word_mi_drop_ratio']:.2f}" if ic["word_mi_drop_ratio"] is not None else "  n/a"
        print(
            f"{c.short_label:<16} | "
            f"{ic['suf2_agreement_intra']:>5.2f} ({ic['suf2_agreement_intra_z']:>+5.1f}) | "
            f"{ic['suf2_agreement_cross']:>5.2f} ({ic['suf2_agreement_cross_z']:>+5.1f}) | "
            f"{ic['sandhi_mi_intra_matched_n']:>9.4f} {ic['sandhi_mi_cross']:>7.4f} {sd:>6} | "
            f"{ic['word_mi_intra_matched_n']:>8.4f} {ic['word_mi_cross']:>7.4f} {wd:>6}"
        )

    print("\nSelf-test completed cleanly.")
