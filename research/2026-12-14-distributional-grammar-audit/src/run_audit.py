#!/usr/bin/env python3
"""
Independent Distributional Grammar, Line-Boundary & Generator Audit (Offline)
-----------------------------------------------------------------------------
Runs 100% offline using only files already present in alxbouchard/voynich-research:
  - voynich_20261028/data/ZL3b-n.txt (Currier B, Currier A, Hand 1, Hand 2)
  - voynich_20261028/data/IT2a-n.txt (Currier B cross-transcription check)
  - research/2026-11-18-opcheor-paralleles/latin/corpus.json (Macer Floridus Latin +
    Syllabified Macer + Naibbe-style Verbose Slot Macer)
  - research/2026-12-19-fabrication/fabriquer4.py + REGLAGES4.json (v4 generator control)

Usage (from repository root):
  python3 -B research/2026-12-14-distributional-grammar-audit/src/run_audit.py
  python3 -B research/2026-12-14-distributional-grammar-audit/src/run_audit.py --verify
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import sys
import time
from pathlib import Path
from typing import Dict, List

import numpy as np

SRC_DIR = Path(__file__).resolve().parent
STUDY_DIR = SRC_DIR.parent
RESULTS_PATH = STUDY_DIR / "resultats" / "summary.json"
sys.path.insert(0, str(SRC_DIR))

import corpora_and_transforms as CT
import grammar_models as GM


# =============================================================================
# LINE-LEVEL SLOT GRAMMAR & FORBIDDEN TRANSITIONS HUNTER (Section B & S vs v4)
# =============================================================================

PREFIX_PATTERNS = [
    ("qo-", lambda w: w.startswith("qo")),
    ("lk-", lambda w: w.startswith("lk")),
    ("ch-", lambda w: w.startswith(("ch", "ck", "ct", "cp", "cf"))),
    ("sh-", lambda w: w.startswith("sh")),
    ("ol-", lambda w: w.startswith("ol") and len(w) >= 3),
    ("ok-", lambda w: w.startswith("ok")),
    ("ot-", lambda w: w.startswith("ot")),
    ("da-", lambda w: w.startswith("d")),
    ("s/y-", lambda w: w.startswith(("s", "y"))),
    ("p/t/f/k-", lambda w: w[0] in "ptfk"),
    ("o-", lambda w: w.startswith("o")),
]

SUFFIX_PATTERNS = [
    ("-edy", lambda w: w.endswith("edy")),
    ("-dy", lambda w: w.endswith("dy") and not w.endswith("edy")),
    ("-ey", lambda w: w.endswith("ey")),
    ("-aiin", lambda w: w.endswith(("aiin", "aiiin"))),
    ("-ain", lambda w: w.endswith(("ain", "in"))),
    ("-ol", lambda w: w.endswith("ol")),
    ("-al", lambda w: w.endswith(("al", "l"))),
    ("-ar", lambda w: w.endswith("ar")),
    ("-or", lambda w: w.endswith(("or", "r"))),
    ("-am/m", lambda w: w.endswith(("am", "m"))),
    ("-y", lambda w: w.endswith("y")),
]

FALSE_SPACE_MERGES = {
    ("s", "aiin"): "saiin",
    ("s", "ain"): "sain",
    ("r", "aiin"): "raiin",
    ("r", "ain"): "rain",
    ("or", "aiin"): "oraiin",
    ("o", "l"): "ol",
}


def get_prefix(w: str) -> str:
    for lbl, fn in PREFIX_PATTERNS:
        if fn(w):
            return lbl
    return "other"


def get_suffix(w: str) -> str:
    for lbl, fn in SUFFIX_PATTERNS:
        if fn(w):
            return lbl
    return "other"


def word_family(w: str) -> str:
    if len(w) <= 2 or w in {"aiin", "ain", "or", "ar", "al", "ol", "dar", "dal", "dy", "y", "s", "r", "l", "o", "am"}:
        return "PART"
    if w.startswith("qo"):
        return "QO"
    if w.startswith("lk"):
        return "LK"
    if w.startswith(("ch", "sh", "ck", "ct", "cp", "cf")):
        return "CH"
    if w.startswith(("ok", "ot", "ol", "o")):
        return "O"
    if w.startswith(("p", "f", "t", "k")):
        return "GAL"
    return "DSY"


def extract_lines(corpus: CT.CorpusData, section_filter: str = "ALL", merge_false_spaces: bool = True) -> List[dict]:
    by_line: Dict[int, List[CT.TokenRec]] = collections.defaultdict(list)
    for t in corpus.tokens:
        if section_filter != "ALL" and t.section != section_filter:
            continue
        by_line[t.line_idx].append(t)

    lines_out = []
    for lidx in sorted(by_line.keys()):
        toks = sorted(by_line[lidx], key=lambda x: x.pos_in_line)
        ws = [t.word for t in toks]
        if merge_false_spaces:
            merged, i = [], 0
            while i < len(ws):
                if i + 1 < len(ws) and (ws[i], ws[i + 1]) in FALSE_SPACE_MERGES:
                    merged.append(FALSE_SPACE_MERGES[(ws[i], ws[i + 1])])
                    i += 2
                else:
                    merged.append(ws[i])
                    i += 1
            ws = merged
        lines_out.append({"folio": toks[0].page_id, "section": toks[0].section, "words": ws})
    return lines_out


def transition_laws(lines: List[dict], fn_a, fn_b, labels_a: List[str], labels_b: List[str], min_exp: float = 12.0) -> dict:
    ia = {l: i for i, l in enumerate(labels_a)}
    ib = {l: i for i, l in enumerate(labels_b)}
    obs = np.zeros((len(labels_a), len(labels_b)), dtype=float)
    for ln in lines:
        ws = ln["words"]
        for i in range(len(ws) - 1):
            if ws[i] == ws[i + 1]:
                continue
            a, b = fn_a(ws[i]), fn_b(ws[i + 1])
            if a in ia and b in ib:
                obs[ia[a], ib[b]] += 1
    tot = obs.sum()
    exp = (obs.sum(axis=1, keepdims=True) @ obs.sum(axis=0, keepdims=True)) / max(1.0, tot)
    mask = exp >= 5
    chi2 = float(np.sum(((obs[mask] - exp[mask]) ** 2) / exp[mask])) if mask.any() else 0.0
    cramers_v = math.sqrt(chi2 / max(1.0, tot * max(1, min(len(labels_a), len(labels_b)) - 1)))

    forbidden, triggers = [], []
    n_hard_forbidden = 0
    for i, la in enumerate(labels_a):
        for j, lb in enumerate(labels_b):
            e = float(exp[i, j])
            if e < min_exp:
                continue
            o = int(obs[i, j])
            r = o / e
            z = (o - e) / math.sqrt(max(1e-6, e))
            if r <= 0.50 and z <= -2.8:
                if r <= 0.25 or o <= 2:
                    n_hard_forbidden += 1
                forbidden.append({"from": la, "to": lb, "obs": o, "exp": round(e, 1), "lift": round(r, 2), "z": round(z, 1)})
            elif r >= 1.45 and z >= 3.0 and o >= 15:
                triggers.append({"from": la, "to": lb, "obs": o, "exp": round(e, 1), "lift": round(r, 2), "z": round(z, 1)})
    forbidden.sort(key=lambda x: (x["lift"], x["z"]))
    triggers.sort(key=lambda x: (-x["lift"], -x["z"]))
    return {
        "cramers_v": round(cramers_v, 4),
        "n_hard_forbidden": n_hard_forbidden,
        "top_forbidden": forbidden[:8],
        "top_triggers": triggers[:8],
    }


def line_slot_summary(lines: List[dict]) -> dict:
    # Check -am/-m line-end enrichment, W1..Wlast mean length, and CH<->QO 4-word skeletons
    len_buckets = [[] for _ in range(5)]
    am_counts = [0] * 5
    tot_counts = [0] * 5
    fam_counts = collections.Counter()
    sk4 = collections.Counter()
    sk4_folios = collections.defaultdict(set)

    for ln in lines:
        ws = ln["words"]
        L = len(ws)
        fams = [word_family(w) for w in ws]
        for fm in fams:
            fam_counts[fm] += 1
        if L >= 4:
            for i in range(L - 3):
                key = tuple(fams[i : i + 4])
                sk4[key] += 1
                sk4_folios[key].add(ln["folio"])
            for pos, w in enumerate(ws):
                b = 0 if pos == 0 else (4 if pos == L - 1 else (1 if pos == 1 else (3 if pos == L - 2 else 2)))
                len_buckets[b].append(len(w))
                tot_counts[b] += 1
                if w.endswith(("am", "m")):
                    am_counts[b] += 1

    base_am = sum(am_counts) / max(1, sum(tot_counts))
    am_lifts = [round((am_counts[i] / max(1, tot_counts[i])) / max(1e-6, base_am), 2) for i in range(5)]

    tot_f = max(1, sum(fam_counts.values()))
    p_f = {k: v / tot_f for k, v in fam_counts.items()}
    tot_sk4 = max(1, sum(sk4.values()))
    top_sk = []
    for k, c in sk4.most_common(60):
        if c < 15 or len(sk4_folios[k]) < 8:
            continue
        exp = p_f[k[0]] * p_f[k[1]] * p_f[k[2]] * p_f[k[3]] * tot_sk4
        top_sk.append({"skeleton": " -> ".join(k), "count": c, "folios": len(sk4_folios[k]), "lift": round(c / max(1e-6, exp), 2)})
    top_sk.sort(key=lambda x: (-x["lift"], -x["count"]))

    return {
        "mean_len_slots": [round(float(np.mean(x)), 3) if x else 0.0 for x in len_buckets],
        "am_m_lift_by_slot": am_lifts,
        "top_4word_skeletons": top_sk[:6],
    }


def run_all() -> dict:
    vb = CT.load_voynich_ivtff(CT.ZL3B_PATH, lang_filter="B", hand_filter="ALL", name="Voynich Currier B (ZL3b)", short_label="Voynich B (ZL)")
    vb_it = CT.load_voynich_ivtff(CT.IT2A_PATH, lang_filter="B", hand_filter="ALL", name="Voynich Currier B (IT2a)", short_label="Voynich B (IT)")
    va = CT.load_voynich_ivtff(CT.ZL3B_PATH, lang_filter="A", hand_filter="ALL", name="Voynich Currier A (ZL3b)", short_label="Voynich A (ZL)")
    vh1 = CT.load_voynich_ivtff(CT.ZL3B_PATH, lang_filter="ALL", hand_filter="1", name="Voynich Hand 1 (ZL3b)", short_label="Voynich H1")
    vh2 = CT.load_voynich_ivtff(CT.ZL3B_PATH, lang_filter="ALL", hand_filter="2", name="Voynich Hand 2 (ZL3b)", short_label="Voynich H2")
    lat = CT.load_macer_latin_only()
    lat_syll = CT.transform_syllabify(lat, lang="la", name="Macer Latin (Syllabified)", short_label="Latin [Syll]", max_tokens=22000)
    lat_naibbe = CT.transform_naibbe_verbose_slots(lat, name="Macer Latin (Naibbe-style Verbose Slots)", short_label="Latin [Naibbe]", seed=42, max_tokens=22000)
    alex_v4 = CT.generate_alex_fabriquer4_control(vb, seed=42)

    corpora = [
        ("voynich_b_zl", vb),
        ("voynich_b_it", vb_it),
        ("voynich_a_zl", va),
        ("voynich_h1", vh1),
        ("voynich_h2", vh2),
        ("latin_macer", lat),
        ("latin_syll", lat_syll),
        ("latin_naibbe", lat_naibbe),
        ("alex_v4", alex_v4),
    ]

    corpus_metrics = {}
    for key, c in corpora:
        t0 = time.perf_counter()
        med = CT.analyze_medial_entropy_collapse(c)
        bnd = CT.analyze_intraline_vs_crossline(c, n_perm=40, seed=42)
        br = GM.run_brown_clustering(c, top_v=200, n_classes=12)
        hmm = GM.run_hmm_grammar(c, n_states=10, top_v=250, n_iter=30, seed=42)
        sp = GM.detect_split_words(c, min_pair_count=12, top_k=10)
        mz = GM.run_montemurro_zanette(c, min_freq=15, word_to_class=br.get("word_to_class"))
        dt = time.perf_counter() - t0
        print(f"  [{key:13s}] {len(c.tokens):6d} toks | {dt:4.1f}s | Brown In={br['brown_mi_intra_line']:.4f} Cr={br['brown_mi_cross_line']:.4f} | HMM={hmm['hmm_syntactic_gain_bits']:+.4f}b | MZ={mz['mean_mz_info_bits']:.3f}b | Suf2={bnd['suf2_agreement_intra']:.2f}->{bnd['suf2_agreement_cross']:.2f}")

        corpus_metrics[key] = {
            "label": c.short_label,
            "n_tokens": len(c.tokens),
            "n_vocab": len(set(t.word for t in c.tokens)),
            "n_pages": len(c.pages),
            "brown_mi_intra": br["brown_mi_intra_line"],
            "brown_mi_cross": br["brown_mi_cross_line"],
            "brown_asym_jsd": br["brown_asymmetry_jsd"],
            "hmm_gain_bits": hmm["hmm_syntactic_gain_bits"],
            "hmm_gain_pct": hmm["hmm_gain_pct"],
            "mz_mean_bits": mz["mean_mz_info_bits"],
            "mz_p90_bits": mz["p90_mz_info_bits"],
            "suf2_intra": bnd["suf2_agreement_intra"],
            "suf2_intra_z": bnd["suf2_agreement_intra_z"],
            "suf2_cross": bnd["suf2_agreement_cross"],
            "suf2_cross_z": bnd["suf2_agreement_cross_z"],
            "sandhi_intra": bnd["sandhi_mi_intra"],
            "sandhi_cross": bnd["sandhi_mi_cross"],
            "medial_ratio": med["medial_min_over_edge"],
            "prefix2_suffix2_mi": med["prefix2_suffix2_mi"],
            "split_top20_pmi": sp["mean_top20_pmi"],
            "top_split_pairs": sp["top_pairs"][:5],
            "top_mz_content": mz["top_content_words"][:8],
            "top_mz_function": mz["top_function_words"][:8],
        }

    # Line-grammar & forbidden-law comparison (Voynich B / Sec B / Sec S vs Alex v4)
    p_lbls = [p[0] for p in PREFIX_PATTERNS]
    s_lbls = [s[0] for s in SUFFIX_PATTERNS]
    lines_vb = extract_lines(vb, "ALL", merge_false_spaces=True)
    lines_secB = extract_lines(vb, "B", merge_false_spaces=True)
    lines_secS = extract_lines(vb, "S", merge_false_spaces=True)
    lines_alex = extract_lines(alex_v4, "ALL", merge_false_spaces=False)

    line_laws = {
        "voynich_b_clean": {
            "suf_to_pref": transition_laws(lines_vb, get_suffix, get_prefix, s_lbls, p_lbls, min_exp=12.0),
            "pref_to_pref": transition_laws(lines_vb, get_prefix, get_prefix, p_lbls, p_lbls, min_exp=12.0),
            "suf_to_suf": transition_laws(lines_vb, get_suffix, get_suffix, s_lbls, s_lbls, min_exp=12.0),
            "slots": line_slot_summary(lines_vb),
        },
        "section_B_baths": {
            "suf_to_pref": transition_laws(lines_secB, get_suffix, get_prefix, s_lbls, p_lbls, min_exp=8.0),
            "pref_to_pref": transition_laws(lines_secB, get_prefix, get_prefix, p_lbls, p_lbls, min_exp=8.0),
            "suf_to_suf": transition_laws(lines_secB, get_suffix, get_suffix, s_lbls, s_lbls, min_exp=8.0),
        },
        "section_S_recipes": {
            "suf_to_pref": transition_laws(lines_secS, get_suffix, get_prefix, s_lbls, p_lbls, min_exp=8.0),
            "pref_to_pref": transition_laws(lines_secS, get_prefix, get_prefix, p_lbls, p_lbls, min_exp=8.0),
            "suf_to_suf": transition_laws(lines_secS, get_suffix, get_suffix, s_lbls, s_lbls, min_exp=8.0),
        },
        "alex_v4": {
            "suf_to_pref": transition_laws(lines_alex, get_suffix, get_prefix, s_lbls, p_lbls, min_exp=8.0),
            "pref_to_pref": transition_laws(lines_alex, get_prefix, get_prefix, p_lbls, p_lbls, min_exp=8.0),
            "suf_to_suf": transition_laws(lines_alex, get_suffix, get_suffix, s_lbls, s_lbls, min_exp=8.0),
        },
    }

    return {"seed": 42, "corpora": corpus_metrics, "line_laws": line_laws}


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline Distributional Grammar & Generator Audit for Voynich MS")
    parser.add_argument("--verify", action="store_true", help="Compare fresh run against archived resultats/summary.json")
    args = parser.parse_args()

    print("=== Running Independent Distributional Grammar Audit (Offline, seed=42) ===")
    result = run_all()

    # Core sanity assertions (reproducible on both ZL3b and IT2a)
    vb = result["corpora"]["voynich_b_zl"]
    vbi = result["corpora"]["voynich_b_it"]
    av4 = result["corpora"]["alex_v4"]
    assert vb["brown_mi_intra"] > 4.0 * av4["brown_mi_intra"], "Expected Voynich B Brown MI >> Alex v4"
    assert vbi["brown_mi_intra"] > 4.0 * av4["brown_mi_intra"], "Expected Voynich B (IT2a) Brown MI >> Alex v4"
    assert vb["hmm_gain_bits"] > 4.0 * av4["hmm_gain_bits"], "Expected Voynich B HMM gain >> Alex v4"
    assert vb["mz_mean_bits"] > 2.5 * av4["mz_mean_bits"], "Expected Voynich B Montemurro-Zanette >> Alex v4"
    assert vb["suf2_intra"] > 1.15 and av4["suf2_intra"] < 1.0, "Expected Suf2 agreement > 1.15 in Voynich B and < 1.0 in Alex v4"

    serialized = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    if args.verify:
        archived = RESULTS_PATH.read_text(encoding="utf-8")
        if archived != serialized:
            raise SystemExit("MISMATCH: Fresh calculation differs from archived resultats/summary.json")
        print("VERIFY OK: Fresh run matches archived resultats/summary.json byte-for-byte!")
    else:
        RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        RESULTS_PATH.write_text(serialized, encoding="utf-8")
        print(f"SAVED & ASSERTIONS PASSED: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
