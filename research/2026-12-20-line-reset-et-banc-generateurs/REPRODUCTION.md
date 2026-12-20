# Reproduction

Python 3.12 and numpy (tested with Python 3.12.3, numpy 2.4.4). No network access and no downloads.

## Inputs

Put local copies of the transcriptions in one directory and point `VOYNICH_DATA_DIR` at it. Expected file names and SHA-256:

| File | SHA-256 |
|---|---|
| `ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `vnu_VT0e-n.txt` | `e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426` |
| `vnu_RF1b-er.txt` | `eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2` |

In `alxbouchard/voynich-research`, `voynich_20261028/data/ZL3b-n.txt` and `voynich_20261028/data/IT2a-n.txt` are byte-identical to the ZL3b and IT2a copies used. VT0e and RF1b-er are only needed for Experiment #3 and are available from https://www.voynich.nu/transcr.html.

## Commands

From `src/`:

```sh
export VOYNICH_DATA_DIR=/path/to/transcriptions
export VOYNICH_OUT_DIR="$PWD/results"
mkdir -p "$VOYNICH_OUT_DIR"
sha256sum "$VOYNICH_DATA_DIR"/*.txt

VOYNICH_CORPUS="$VOYNICH_DATA_DIR/ZL3b-n.txt" python3 -B r47_counter_line_break.py > "$VOYNICH_OUT_DIR/r47_counter_stdout.txt"
VOYNICH_CORPUS="$VOYNICH_DATA_DIR/ZL3b-n.txt" python3 -B r47_proposal_line_exchange.py > "$VOYNICH_OUT_DIR/r47_proposal_stdout.txt"
python3 -B exp1_conservation.py
python3 -B exp2_eviction.py
python3 -B exp3_ambiguous_descendants.py
python3 -B exp9_tournament.py
python3 -B exp9b_stress_test.py
```

## Expected outputs

`results_reference/` holds the outputs of the original runs:

- `r47_counter_stdout.txt`, `r47_proposal_stdout.txt`
- `exp1_results.json`, `exp2_results.json`, `exp3_results.json`, `exp9_results.json`, `exp9b_results.json`

Compare everything except timings (`runtime ...s`, `elapsed_sec`) and the `sources` paths recorded by Experiment #3.

## Changes made to the original scripts for portability

Only file locations changed, except one line:

- Hard-coded `<original-local>/...` input paths now come from `VOYNICH_DATA_DIR` (default `src/data`).
- Hard-coded output paths now come from `VOYNICH_OUT_DIR` (default `src/results`).
- `sys.path` entries now point to the script's own folder, where `ivtff.py` and `common.py` sit.
- `r47_proposal_line_exchange.py` originally called `ivtff.load()` with no argument, which read the default path beside `ivtff.py`. It now calls `ivtff.load(CORPUS)` so that `VOYNICH_CORPUS` selects the file. With `VOYNICH_CORPUS` set to the same ZL3b-n.txt, the output is identical.
- `r47_proposal_line_exchange.py` and `exp3_ambiguous_descendants.py` gained `import os`.

`PORT_DIFF.txt` lists every changed line.

## Verification status

Rerun on the author's Windows PC (WSL Ubuntu, Python 3.12.3, numpy 2.4.4), 20 December 2026 afternoon CT, from this packaged `src/` with `VOYNICH_DATA_DIR` pointing at the local transcription copies:

| Script | Result |
|---|---|
| `r47_counter_line_break.py` | identical to reference, except the `runtime` line |
| `r47_proposal_line_exchange.py` | identical to reference |
| `exp1_conservation.py` | identical to reference, except `elapsed_sec` |
| `exp2_eviction.py` | identical to reference, except `elapsed_sec` |
| `exp3_ambiguous_descendants.py` | identical to reference, except `elapsed_sec` and recorded `sources` paths |
| `exp9_tournament.py` | identical to reference, except `elapsed_sec` |
| `exp9b_stress_test.py` | identical to reference, except `elapsed_sec` |
