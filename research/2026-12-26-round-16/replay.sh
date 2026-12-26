#!/bin/sh
# From this study directory, on a clean checkout with pinned files. No network.
# Rewrites this copy's generated result tables. See SOURCES.md and METHODS_EN.md.
set -eu
: "${R16_IMAGES:?Missing image directory}"
: "${R16_LIBRARIES:?Missing library directory}"
: "${R16_CARDS:?Missing card directory}"
: "${TMP_R16:?Set a fresh, not yet existing output directory}"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir "$TMP_R16"
python3 -B verify.py
python3 -B check_inputs.py --all
python3 -B inputs.py
python3 -B controls.py
python3 -B latin.py cards "$TMP_R16/latin"
python3 -B latin.py
python3 -B measure.py prep "$TMP_R16/edges"
python3 -B measure.py report
python3 -B illustrations.py prepare "$TMP_R16/above"
python3 -B feasibility.py
python3 -B series.py check
python3 -B registration.py development
python3 -B registration.py check
python3 -B pilot_layout.py
python3 -B ring_sim.py
python3 -B ring_view.py overview "$TMP_R16/rings"
python3 -B ring_view.py sheets "$TMP_R16/rings"
python3 -B ring_check.py
python3 -B ring_test.py
python3 -B other_measure.py
python3 -B pitch.py
python3 -B pitch_test.py
python3 -B card_sheets.py demo "$TMP_R16/demo.png"
python3 -B card_sheets.py check
python3 -B card_sheets.py cards "$R16_CARDS/blind-kit.zip" "$TMP_R16"
python3 -B card_score.py R16-releve-51.csv card_groups.json
python3 -B card_audit.py "$R16_CARDS/points.txt" > "$TMP_R16/agreement.json"
diff -u results/cards_agreement.json "$TMP_R16/agreement.json"
python3 -B exact_space.py > "$TMP_R16/counts.json"
diff -u results/space_exact.json "$TMP_R16/counts.json"
python3 -B build_explorer.py "$R16_LIBRARIES" "$TMP_R16/explorer.html"
python3 -B verify.py
