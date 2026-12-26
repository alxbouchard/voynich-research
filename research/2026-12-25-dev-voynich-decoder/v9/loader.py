#!/usr/bin/env python3
"""Local read-only loader wrapping step2-class-ab-test/parser_clean.py
pointed at the local Voynich repo copy (never modifies the repo or prior store).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")
LOCAL_REPO = Path("/workspace/vr30/alex_repo/voynich-research-718162ac949b85c81b750e18c725ccce730adf2b")

ZL_PATH = LOCAL_REPO / "voynich_20261028/data/ZL3b-n.txt"
IT_PATH = LOCAL_REPO / "voynich_20261028/data/IT2a-n.txt"
ALLEN_PATH = LOCAL_REPO / "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"

if str(STEP2_DIR) not in sys.path:
    sys.path.insert(0, str(STEP2_DIR))

import parser_clean as P  # noqa: E402
import invariants as INV  # noqa: E402
import metrics as M  # noqa: E402
import generators as G  # noqa: E402


def load_views(strict_dot: bool = False) -> Dict[str, P.Book]:
    allen = P.load_allen_boxes(ALLEN_PATH)
    zl_full = P.parse_ivtff(ZL_PATH, "ZL_full" + ("_strict_dot" if strict_dot else ""), allen_boxes=allen, strict_dot=strict_dot)
    it_book = P.parse_ivtff(IT_PATH, "IT" + ("_strict_dot" if strict_dot else ""), allen_boxes=allen, strict_dot=strict_dot)
    it_pages = set(it_book.pages_order)
    zl_aligned = P.parse_ivtff(
        ZL_PATH,
        "ZL_aligned" + ("_strict_dot" if strict_dot else ""),
        allen_boxes=allen,
        allowed_pages=it_pages,
        strict_dot=strict_dot,
    )
    return {"ZL_full": zl_full, "ZL_aligned": zl_aligned, "IT": it_book}


def measure_comma_rates(ivtff_path: Path) -> Dict[str, object]:
    """Measure exact '.' vs ',' adjacent clean-word separator rates in prose."""
    raw_lines = ivtff_path.read_text(encoding="utf-8", errors="replace").splitlines()
    cur_page = None
    cur_meta: Dict[str, str] = {}
    tot_pairs = 0
    comma_pairs = 0
    by_len_cat = {
        "short_left": [0, 0],   # [comma, total] len(a)<=2, len(b)>=3
        "short_right": [0, 0],  # len(a)>=3, len(b)<=2
        "both_short": [0, 0],   # len(a)<=2, len(b)<=2
        "both_long": [0, 0],    # len(a)>=3, len(b)>=3
    }
    by_lang = {"A": [0, 0], "B": [0, 0]}

    for raw in raw_lines:
        if not raw.strip() or raw.startswith("#"):
            continue
        pm = P.PAGE_HEADER_RE.match(raw)
        if pm:
            cur_page = pm.group(1)
            cur_meta = {}
            for tok in pm.group(2).split():
                if tok.startswith("$") and "=" in tok:
                    k, v = tok[1:].split("=", 1)
                    cur_meta[k] = v
            continue
        lm = P.LOCUS_RE.match(raw)
        if not lm or lm.group(1) != cur_page:
            continue
        loc_type = lm.group(4)
        if "P" not in loc_type:
            continue
        body = lm.group(5)
        b = re.sub(r"<![^>]*>", "", body)
        b = re.sub(r"<(?:%|\$|@[^>]*)>", "", b)
        lang = cur_meta.get("L", "?")
        for seg_str in re.split(r"<[-~]>", b):
            # Split preserving separators '.' and ','
            parts = re.split(r"([.,])", seg_str.strip())
            # Walk tokens and separators
            toks_and_seps: List[Tuple[Optional[str], Optional[str]]] = []
            prev_word: Optional[str] = None
            pending_sep: Optional[str] = None
            for part in parts:
                if part in (".", ","):
                    pending_sep = part
                else:
                    # Could contain whitespace
                    subtoks = part.strip().split()
                    for idx_s, st in enumerate(subtoks):
                        w = P._clean_token(st)
                        if prev_word is not None and w is not None and idx_s == 0 and pending_sep in (".", ","):
                            is_c = 1 if pending_sep == "," else 0
                            tot_pairs += 1
                            comma_pairs += is_c
                            if lang in by_lang:
                                by_lang[lang][0] += is_c
                                by_lang[lang][1] += 1
                            la, lb = len(prev_word) <= 2, len(w) <= 2
                            cat = "both_short" if (la and lb) else ("short_left" if la else ("short_right" if lb else "both_long"))
                            by_len_cat[cat][0] += is_c
                            by_len_cat[cat][1] += 1
                        prev_word = w
                        pending_sep = None
    return {
        "total_pairs": tot_pairs,
        "comma_pairs": comma_pairs,
        "comma_rate": round(comma_pairs / max(1, tot_pairs), 5),
        "by_lang": {k: {"comma": v[0], "total": v[1], "rate": round(v[0] / max(1, v[1]), 5)} for k, v in by_lang.items()},
        "by_len_cat": {k: {"comma": v[0], "total": v[1], "rate": round(v[0] / max(1, v[1]), 5)} for k, v in by_len_cat.items()},
    }
