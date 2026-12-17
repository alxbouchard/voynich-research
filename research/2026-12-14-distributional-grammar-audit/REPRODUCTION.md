# Reproduction — Independent Distributional Grammar & Generator Audit

This study runs **100% offline** from the root of `alxbouchard/voynich-research`, using only data and generator scripts already archived in this repository:

- `voynich_20261028/data/ZL3b-n.txt` (Currier B, Currier A, Hand 1, Hand 2)
- `voynich_20261028/data/IT2a-n.txt` (Currier B cross-transcription check)
- `research/2026-11-18-opcheor-paralleles/latin/corpus.json` (single-author Macer Floridus Latin baseline + syllabified & Naibbe-style verbose slot controls)
- `research/2026-12-19-fabrication/fabriquer4.py` + `REGLAGES4.json` (meaningless copying generator v4, properly initialized via `F3.CHAINE.update(F3.apprendre(reserve))`)

## Requirements

- Python 3.10+
- `numpy`, `scipy` (no network access, no external downloads, no matplotlib required for verification)

## Commands (from repository root)

```bash
# 1. Run the full audit and regenerate resultats/summary.json
python3 -B research/2026-12-14-distributional-grammar-audit/src/run_audit.py

# 2. Verify byte-for-byte deterministic reproduction against archived summary.json
python3 -B research/2026-12-14-distributional-grammar-audit/src/run_audit.py --verify
```

All random seeds are fixed (`seed = 42`), all JSON outputs enforce `allow_nan=False`, and the out-of-sample evaluations strictly separate even-indexed folios (train) from odd-indexed folios (held-out test).
