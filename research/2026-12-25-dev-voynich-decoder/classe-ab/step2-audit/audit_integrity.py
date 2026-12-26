#!/usr/bin/env python3
"""Independent Audit Script 1: Integrity, Non-Leakage, and Phase A/B Controls Realism.

Read-only on /agent/repos/voynich-research and step2-class-ab-test/.
Outputs structured diagnostics to step2-audit/integrity_results.json.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")
REPO_ROOT = Path("/agent/repos/voynich-research")
EXPECTED_HEAD = "718162ac949b85c81b750e18c725ccce730adf2b"

sys.path.insert(0, str(STEP2_DIR))
import generators as G  # noqa: E402
import invariants as INV  # noqa: E402
import parser_clean as P  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def verify_git_and_locks() -> Dict[str, object]:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), text=True).strip()
    status = subprocess.check_output(["git", "status", "--short"], cwd=str(REPO_ROOT), text=True).strip()

    locked = json.loads((STEP2_DIR / "protocol_locked.json").read_text(encoding="utf-8"))
    phase_a = json.loads((STEP2_DIR / "phase_a_invariants.json").read_text(encoding="utf-8"))
    phase_b = json.loads((STEP2_DIR / "phase_b_simulations.json").read_text(encoding="utf-8"))
    phase_c = json.loads((STEP2_DIR / "phase_c_voynich_results.json").read_text(encoding="utf-8"))

    sha_checks = {}
    all_sha_ok = True
    for fname, expected in locked["code_sha256"].items():
        actual = sha256_file(STEP2_DIR / fname)
        ok = actual == expected
        sha_checks[fname] = {"expected": expected, "actual": actual, "match": ok}
        if not ok:
            all_sha_ok = False

    # Check chronological ordering of timestamps
    ts = {
        "phase_a_utc": phase_a["timestamp_utc"],
        "protocol_locked_utc": locked["locked_utc"],
        "phase_b_locked_utc": phase_b["locked_utc"],
        "phase_c_scored_utc": phase_c["scored_utc"],
    }
    chronological_ok = (
        ts["phase_a_utc"] < ts["protocol_locked_utc"]
        and ts["protocol_locked_utc"] == ts["phase_b_locked_utc"]
        and ts["protocol_locked_utc"] < ts["phase_c_scored_utc"]
    )

    # Independently recompute Phase B gate numbers from phase_b_simulations.json
    rows = phase_b["rows"]
    arm_counts = Counter((r["arm"], r["split_role"]) for r in rows)
    seed_sets = defaultdict(list)
    for r in rows:
        seed_sets[(r["arm"], r["split_role"])].append(r["seed"])

    recomputed_gates = {}
    gate_discrepancies = []
    for key in ["M1_G_lex", "M1_G_lex_B", "M2_R_conj", "M2_R_conj_unadj", "M3_S_clause", "M3_S_pi_reset", "M3_S_reset_3bin"]:
        cal_b = np.array([r[key] for r in rows if r["arm"] == "class_B" and r["split_role"] == "cal"])
        val_b = np.array([r[key] for r in rows if r["arm"] == "class_B" and r["split_role"] == "val"])
        cal_a = np.array([r[key] for r in rows if r["arm"].startswith("class_A_") and r["split_role"] == "cal"])
        val_a = np.array([r[key] for r in rows if r["arm"].startswith("class_A_") and r["split_role"] == "val"])
        all_b = np.concatenate([cal_b, val_b])
        all_a = np.concatenate([cal_a, val_a])

        if float(np.max(cal_b)) < float(np.min(cal_a)):
            tau = 0.5 * (float(np.max(cal_b)) + float(np.min(cal_a)))
        else:
            tau = float(np.percentile(cal_b, 96.0))
        tau_r = round(tau, 6)
        locked_tau = locked["gates"][key]["threshold_tau"]
        if abs(tau_r - locked_tau) > 1e-6:
            gate_discrepancies.append(f"{key} tau mismatch: {tau_r} vs {locked_tau}")

        val_tpr = int(np.sum(val_a >= tau))
        val_fpr = int(np.sum(val_b >= tau))
        full_tpr = int(np.sum(all_a >= tau))
        full_fpr = int(np.sum(all_b >= tau))
        recomputed_gates[key] = {
            "tau": tau_r,
            "val_tpr": val_tpr,
            "val_fpr": val_fpr,
            "full_tpr": full_tpr,
            "full_fpr": full_fpr,
            "matches_locked": (
                val_tpr == locked["gates"][key]["rates"]["val_100_class_A"]["hits"]
                and val_fpr == locked["gates"][key]["rates"]["val_100_class_B_fp"]["hits"]
                and full_tpr == locked["gates"][key]["rates"]["full_200_class_A"]["hits"]
                and full_fpr == locked["gates"][key]["rates"]["full_200_class_B_fp"]["hits"]
            ),
        }
        if not recomputed_gates[key]["matches_locked"]:
            gate_discrepancies.append(f"{key} rate mismatch")

    return {
        "git_head": head,
        "git_head_matches_expected": head == EXPECTED_HEAD,
        "git_status_clean": status == "",
        "git_status_raw": status,
        "locked_repo_head_match": locked["repo_head"] == EXPECTED_HEAD,
        "voynich_scored_yet_in_lock": locked["voynich_scored_yet"],
        "all_code_sha256_match": all_sha_ok,
        "code_sha256_checks": sha_checks,
        "timestamps": ts,
        "chronological_order_ok": chronological_ok,
        "phase_b_n_rows": len(rows),
        "phase_b_arm_counts": {f"{a}:{s}": c for (a, s), c in sorted(arm_counts.items())},
        "recomputed_gates": recomputed_gates,
        "gate_discrepancies": gate_discrepancies,
    }


def audit_bifolio_split_non_leakage() -> Dict[str, object]:
    views = P.load_voynich_views(strict_dot=False)
    out = {}
    for vname, bk in views.items():
        qbs_by_sp = {0: set(), 1: set()}
        leaves_by_sp = {0: set(), 1: set()}
        pages_by_sp = {0: set(), 1: set()}
        unknown_qb_pages = []
        lh_sp_tokens = defaultdict(lambda: Counter())
        lh_sp_bifolios = defaultdict(lambda: {0: set(), 1: set()})
        for pid, meta in bk.page_meta.items():
            q, b = meta.get("Q", "?"), meta.get("B", "?")
            if q == "?" or b == "?":
                unknown_qb_pages.append({"page": pid, "Q": q, "B": b, "L": meta.get("L"), "H": meta.get("H")})
        for loc in bk.loci:
            sp = loc.bifolio_split
            qb = (loc.quire, loc.bifolio)
            qbs_by_sp[sp].add(qb)
            leaves_by_sp[sp].add(loc.leaf)
            pages_by_sp[sp].add(loc.page)
            if loc.is_prose:
                lh = f"{loc.lang}_H{loc.hand}"
                lh_sp_tokens[lh][sp] += len(loc.clean_words())
                lh_sp_bifolios[lh][sp].add(qb)

        # Check if any single physical leaf or bifolio spans multiple splits or multiple languages
        mixed_lang_bifolios = []
        bf_langs = defaultdict(set)
        bf_hands = defaultdict(set)
        bf_pages = defaultdict(list)
        for pid, meta in bk.page_meta.items():
            qb = (meta.get("Q", "?"), meta.get("B", "?"))
            bf_langs[qb].add(meta.get("L", "?"))
            bf_hands[qb].add(meta.get("H", "?"))
            bf_pages[qb].append(pid)
        for qb, ls in sorted(bf_langs.items()):
            if len(ls) > 1 or len(bf_hands[qb]) > 1:
                mixed_lang_bifolios.append({
                    "qb": f"Q{qb[0]}_B{qb[1]}",
                    "langs": sorted(ls),
                    "hands": sorted(bf_hands[qb]),
                    "n_pages": len(bf_pages[qb]),
                    "split": bk.bifolio_to_split.get(qb, -1),
                })

        out[vname] = {
            "n_pages": len(bk.pages_order),
            "n_leaves": len(bk.leaves_order),
            "n_bifolios_split0": len(qbs_by_sp[0]),
            "n_bifolios_split1": len(qbs_by_sp[1]),
            "overlap_bifolios": sorted(list(qbs_by_sp[0] & qbs_by_sp[1])),
            "overlap_leaves": sorted(list(leaves_by_sp[0] & leaves_by_sp[1])),
            "overlap_pages": sorted(list(pages_by_sp[0] & pages_by_sp[1])),
            "unknown_qb_pages": unknown_qb_pages,
            "mixed_lang_or_hand_bifolios": mixed_lang_bifolios,
            "prose_tokens_by_lh_split": {k: dict(v) for k, v in sorted(lh_sp_tokens.items())},
            "prose_bifolios_by_lh_split": {
                k: {"sp0": len(v[0]), "sp1": len(v[1])} for k, v in sorted(lh_sp_bifolios.items())
            },
        }
    return out


def audit_controls_realism() -> Dict[str, object]:
    """Audit I1-I8 of Class B and Class A, plus raw natural Latin & Italian baselines."""
    views = P.load_voynich_views(strict_dot=False)
    zl = views["ZL_full"]
    it = views["IT"]
    cal = G.fit_calibration_from_voynich(zl)
    lat = G.load_latin_corpus()
    ita = G.load_italian_corpus()

    # Raw natural language I1 baselines (N=8500 words matching invariants.py!)
    lat_words = [w for s in lat.all_sents for w in s][:8500]
    ita_words = [w for s in ita.all_sents for w in s][:8500]
    raw_lat_i1 = INV._eval_markov_entropies(lat_words, mode="S0", max_order=4)
    raw_ita_i1 = INV._eval_markov_entropies(ita_words, mode="S0", max_order=4)
    raw_lat_fano = float(np.var([len(w) for w in lat_words]) / np.mean([len(w) for w in lat_words]))
    raw_ita_fano = float(np.var([len(w) for w in ita_words]) / np.mean([len(w) for w in ita_words]))

    # Audit Class A sentence consumption, lexical coverage, type/token ratio, and boundary MI
    zl_b_words = [w for l in zl.prose_loci(lang="B") for w in l.clean_words()]
    zl_a_words = [w for l in zl.prose_loci(lang="A") for w in l.clean_words()]

    def book_vocab_stats(bk: P.Book) -> Dict[str, object]:
        wb = [w for l in bk.prose_loci(lang="B") for w in l.clean_words()]
        wa = [w for l in bk.prose_loci(lang="A") for w in l.clean_words()]
        cb = Counter(wb)
        ca = Counter(wa)
        # Check 2-char boundary MI(a[-2:]; b[:2]) as well as 1-char MI(a[-1]; b[0])
        pairs_b = [p for l in bk.prose_loci(lang="B") for p in l.contiguous_pairs()]
        mi1 = INV._mi_boundary(pairs_b)
        # 2-char MI with Miller-Madow
        n = len(pairs_b)
        c_xy = Counter((a[-2:], b[:2]) for a, b in pairs_b)
        c_x = Counter(a[-2:] for a, _ in pairs_b)
        c_y = Counter(b[:2] for _, b in pairs_b)
        mi2 = sum((cnt / n) * np.log2((cnt / n) / ((c_x[x] / n) * (c_y[y] / n))) for (x, y), cnt in c_xy.items())
        corr2 = max(0, len(c_xy) - len(c_x) - len(c_y) + 1) / (2.0 * n * np.log(2.0))
        return {
            "B_tokens": len(wb),
            "B_types": len(cb),
            "B_hapax_frac_types": round(sum(1 for v in cb.values() if v == 1) / max(1, len(cb)), 4),
            "B_top10_mass": round(sum(v for _, v in cb.most_common(10)) / max(1, len(wb)), 4),
            "B_top50_mass": round(sum(v for _, v in cb.most_common(50)) / max(1, len(wb)), 4),
            "A_tokens": len(wa),
            "A_types": len(ca),
            "MI_1char_B": round(float(mi1), 4),
            "MI_2char_B_mm": round(float(mi2 - corr2), 4),
            "MI_2char_B_raw": round(float(mi2), 4),
        }

    sim_b_stats = [book_vocab_stats(G.generate_class_b(zl, cal, 10000 + i)) for i in range(5)]
    sim_al_stats = [book_vocab_stats(G.generate_class_a(zl, cal, lat, 20000 + i)) for i in range(5)]
    sim_ai_stats = [book_vocab_stats(G.generate_class_a(zl, cal, ita, 20100 + i)) for i in range(5)]

    def mean_dict(ds: List[Dict]) -> Dict[str, float]:
        return {k: round(float(np.mean([d[k] for d in ds])), 4) for k in ds[0]}

    # Also inspect Phase A JSON directly to flag exact I1-I8 deviations
    phase_a = json.loads((STEP2_DIR / "phase_a_invariants.json").read_text(encoding="utf-8"))
    zl_inv = phase_a["voynich_structural_invariants"]["ZL_full"]
    it_inv = phase_a["voynich_structural_invariants"]["IT"]
    cb_inv = phase_a["controls_invariants"]["Class_B"]
    cal_inv = phase_a["controls_invariants"]["Class_A_Latin"]
    cai_inv = phase_a["controls_invariants"]["Class_A_Italian"]

    i1_audit = {
        "ZL_full": {k: zl_inv[k] for k in zl_inv if k.startswith("I1_")},
        "IT": {k: it_inv[k] for k in it_inv if k.startswith("I1_")},
        "Class_B_mean": {k: cb_inv[k]["mean"] for k in cb_inv if k.startswith("I1_")},
        "Class_A_Latin_mean": {k: cal_inv[k]["mean"] for k in cal_inv if k.startswith("I1_")},
        "Class_A_Italian_mean": {k: cai_inv[k]["mean"] for k in cai_inv if k.startswith("I1_")},
        "Raw_Latin_S0": raw_lat_i1,
        "Raw_Italian_S0": raw_ita_i1,
        "Raw_Latin_Fano": round(raw_lat_fano, 4),
        "Raw_Italian_Fano": round(raw_ita_fano, 4),
    }

    # Check source corpus utilization for Class A Latin (how close to 100% of 2849 sentences?)
    lat_word_cnt = lat.total_tokens
    ita_word_cnt = ita.total_tokens
    zl_total_words = sum(1 for loc in zl.loci for seg in loc.segments for w in seg if w is not None)

    return {
        "i1_markov_wall_audit": i1_audit,
        "vocab_and_mi_audit": {
            "ZL_full": book_vocab_stats(zl),
            "IT": book_vocab_stats(it),
            "Class_B_mean5": mean_dict(sim_b_stats),
            "Class_A_Latin_mean5": mean_dict(sim_al_stats),
            "Class_A_Italian_mean5": mean_dict(sim_ai_stats),
        },
        "corpus_capacity_check": {
            "voynich_ZL_total_tokens": zl_total_words,
            "latin_total_tokens": lat_word_cnt,
            "latin_n_sents": len(lat.all_sents),
            "latin_utilization_ratio": round(zl_total_words / lat_word_cnt, 3),
            "italian_total_tokens": ita_word_cnt,
            "italian_n_sents": len(ita.all_sents),
            "italian_utilization_ratio": round(zl_total_words / ita_word_cnt, 3),
        },
    }


def main() -> None:
    res = {
        "integrity_and_locks": verify_git_and_locks(),
        "bifolio_split_audit": audit_bifolio_split_non_leakage(),
        "controls_realism_audit": audit_controls_realism(),
    }
    out_path = AUDIT_DIR / "integrity_results.json"
    out_path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
