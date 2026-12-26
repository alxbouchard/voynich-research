#!/usr/bin/env python3
"""Consolidate all independent adversarial audit outputs into `audit_results.json`."""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/agent/repos/voynich-research")
STEP2_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test")
AUDIT_DIR = Path("/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    status = subprocess.check_output(["git", "-C", str(REPO), "status", "--short"], text=True).strip()

    integrity = json.loads((AUDIT_DIR / "integrity_results.json").read_text(encoding="utf-8"))
    m2 = json.loads((AUDIT_DIR / "m2_ablation_results.json").read_text(encoding="utf-8"))
    m1_stress = json.loads((AUDIT_DIR / "m1_stress_results.json").read_text(encoding="utf-8"))
    m1_deep = json.loads((AUDIT_DIR / "m1_deep_dive_results.json").read_text(encoding="utf-8"))
    m3 = json.loads((AUDIT_DIR / "m3_clause_results.json").read_text(encoding="utf-8"))
    supp = json.loads((AUDIT_DIR / "supplementary_results.json").read_text(encoding="utf-8"))

    # Final verification that step2-class-ab-test/ scripts remain byte-for-byte identical to lock
    lock = json.loads((STEP2_DIR / "protocol_locked.json").read_text(encoding="utf-8"))
    step2_hashes_now = {
        fname: {
            "locked": h,
            "current": sha256(STEP2_DIR / fname),
            "untouched": sha256(STEP2_DIR / fname) == h,
        }
        for fname, h in lock["code_sha256"].items()
    }

    consolidated = {
        "audit_metadata": {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "subagent_id": "bc-1b3705d5-e406-59b0-9591-888ffe26ec2b",
            "repo_path": str(REPO),
            "repo_head": head,
            "repo_head_expected": "718162ac949b85c81b750e18c725ccce730adf2b",
            "repo_clean": status == "",
            "step2_dir_untouched": all(v["untouched"] for v in step2_hashes_now.values()),
            "step2_hashes_final_check": step2_hashes_now,
        },
        "final_arbitration": {
            "verdict": "ABSTENTION_ORIENTEE_CLASSE_B",
            "class_a_bijective_or_quasi_bijective": "REFUTEE",
            "intermediate_thematic_catalogue": "REFUTEE_SUR_M2_CORRIGE",
            "class_b_pure_v8": "NON_PROUVEE_INTEGRALEMENT",
            "class_a_heavily_homophonic_or_lossy": "INDISCERNABLE_DE_CLASSE_B_SUR_M1_M2_M3_MAIS_ECHOUE_I1_S0",
            "step3_1404_1438_dialects_decision": "BLOQUER_NON_GO",
            "key_corrections_to_step2_report": [
                "M2 star_lev1 in Step 2 swallowed 58.1% (885/1523) of rare words into hubs and crashed Phase B TPR to 31%; repairing M2 with slot_ortho_norm restores 82.5% Class A TPR (AUC 0.915 Latin, 1.000 Italian, 0.997 Intermediate) and STILL places Voynich (+0.0052 ZL / +0.0023 IT) below Class B mean (+0.00816).",
                "M2 metrics.py:438 vs 489 has a permutation-statistic mismatch for p_perm_unadj (stratum-centered obs vs variance-weighted FE-OLS permuted slope); primary p_perm is consistent.",
                "M1 exploratory_m1_forensics.py compared raw Voynich ALL3 (-0.00104) to Class B (-0.00226) without Voynich's own permutation null (-0.00429); due to stronger Zipf concentration (top50 37.6% vs 22.9%), Voynich retains a small Jensen-corrected ALL3 excess (+0.0030 to +0.0034, z=+3.4 to +4.6) even under within-line-position permutation.",
                "Stratum decomposition under ZL_strict_dot + ALL3_bnd3 + within-line-position null shows ALL 4 Currier B strata and Pharma A are NULL (p=0.12-0.80), while ONLY Herbal A (A_1_H) retains a small reproducible lexical/formulaic residual (+0.0046 to +0.0063 bits/pair, z=+3.4 to +4.0, p=0.012-0.025 across ZL/ZL_strict_dot/IT).",
                "M3 parser_clean.py / Allen register.json.gz truncates 76/558 Short_PARA lines (49/118 = 41.5% in B_H2) 1-3 words early, and metrics.py pooled s_SP across hands within Currier B despite 1.81x H3/H2 rate ratio; fixing BOTH makes S_clause even MORE negative (-0.00227 ZL / -0.00191 IT; B_H2 -0.00780, t=-2.95) and all 4 direct follower tests are null under a[-3:] FE.",
                "Phase A controls have bidirectional realism gaps: Class A violates I1 (S0 wb_k*=3.0-3.17, kn_gain 4.8x-6.4x Voynich, S4 kn_gain +0.037/+0.071 vs -0.009) and inflates B_types 2.34x; Class B v8_slots_bifolio under-reproduces Voynich MI_1char (44%), MI_2char (58%), Zipf top50 (22.9% vs 37.6%) and over-reproduces H2 (+0.27 bit/char) and morph_L1 (+70%).",
                "Minor prose typo in 08-class-ab-test-results.md: cites locked_utc 16:26:59Z instead of actual protocol_locked.json timestamp 16:26:31Z.",
            ],
        },
        "1_m2_ablation_and_power": m2,
        "2_m1_verification_and_stress": {
            "stress_and_perm_nulls": m1_stress,
            "all3_residual_decomposition_and_joint_homophonic": m1_deep,
        },
        "3_m3_clause_and_allen_audit": {
            "primary_m3_audit": m3,
            "allen_truncation_and_tail3": supp["m3_allen_truncation_and_tail3"],
        },
        "4_integrity_and_controls_realism": {
            "integrity_and_lock": integrity,
            "phase_a_full_I1_I8_table": supp["phase_a_full_I1_I8_table"],
        },
        "5_supplementary_study1_and_fros": {
            "study1_df_scope_reproduction": supp["study1_df_scope_reproduction"],
            "IT_fRos_note": "fRos (f85v2) is not transcribed in IT2a-n; IT2a-n only contains f85r1/f85r2 and f86v3-v6.",
        },
    }

    out_path = AUDIT_DIR / "audit_results.json"
    out_path.write_text(json.dumps(consolidated, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Consolidated audit_results.json written ({out_path.stat().st_size // 1024} KB)")
    print(f"HEAD={head}, clean={status == ''}, step2_untouched={consolidated['audit_metadata']['step2_dir_untouched']}")


if __name__ == "__main__":
    main()
