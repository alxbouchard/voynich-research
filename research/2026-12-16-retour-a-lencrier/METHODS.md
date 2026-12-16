# Study 161 · What an ink trace can tell us

**Material controls, 16 December 2026 UTC.** [French report](RAPPORT.md) · [Source review](SOURCES.md) · [Decision rules](PROTOCOLE.md) · [Numerical specification](MESURE.md) · [Figure](resultats/control.png)

The dip-pen procedure stopped at its positive control. The brush experiment ranked nine artist-indicated restarts on three works by a single artist. **No Voynich page was scored.** There is no estimate of sensitivity to genuine pen dips, no page-level false positive rate and no inference of writing intent.

## Decision trail

The following local Git commits were made in order. The full series was prepared locally before publication. This records a workflow. External preregistration and independently certified blindness are absent. Different AI readers can share a model. None supplied independent human palaeography.

| Stage | Recorded state |
|---|---|
| [Question and source separation](https://github.com/alxbouchard/voynich-research/commit/57fdf0aa412e58981b35b6e070c50c31aea22816) | The scoring analyst knew the source descriptions. Readers recorded the two sets of locations separately. The protocol gives both SHA-256 digests. |
| [Measurement choices](https://github.com/alxbouchard/voynich-research/commit/28fe28e39147f0044662919190ada57dc73c96c9) | Band geometry, clean brush boxes, image manifest, comparator, thresholds and stop rules. |
| [Control outcomes](https://github.com/alxbouchard/voynich-research/commit/1dee589b4b0cc1ca57812b260bd90b0a183906f4) | Stop the pen arm. Retain the brush test. |
| [Blind brush scores](https://github.com/alxbouchard/voynich-research/commit/d490f7c9774ee32392e9bfa32cb74b9619430490) | Pixel summaries, changes and ranks saved before the reference locations were read. |
| [Comparison code](https://github.com/alxbouchard/voynich-research/commit/311ede47fe69ba072951eeba3ce0b18d4c267b2d) | Mapping and exact comparison fixed before the brush locations were read. |
| [Brush reference and result](https://github.com/alxbouchard/voynich-research/commit/5ec51745e8f17bb3ca32d0b71ec4a45eeb5cacf8) | Only the brush source was unsealed for comparison. |
| [Checks and figure](https://github.com/alxbouchard/voynich-research/commit/b1215b64806551309d1153441fb3cd9beaa40c9f) | Recount from saved tables, post hoc paper-grid audit, figure. Public command-line modes limited to completed work. |

### 1. Pen calibration

The one calibration photo (`pa8`) shows two pieces of graph paper in the Kakimori Steel demonstration in [Kimberly Lau's comparison](https://www.penaddict.com/blog/2022/12/2/dippity-doo-dah-dippity-yay). The two segments are measured separately. The writing order is assumed. A numerical injection gives a known boundary without assuming any particular hand movement in the source. No artificial ink was rendered onto an image.

[Band coordinates](entrees/bandes.tsv) use native pixel coordinates from the top left. For each integer x in [left, right), interpolate the centre and sample a vertical radius of 0.4 line pitches. At each quarter-pitch bin, take the 85th percentile of the red channel in the band extended half a pitch on each side along the line. For every x the local depth is 1 minus the minimum red value divided by that background. Keep the median depth of columns reaching 0.12 where at least two columns and a quarter of the bin qualify. The threshold does not distinguish ink from every rule in the paper. **1,873 of 1,899 bins** were retained, 1,158 and 715 by segment. The saved [profile](resultats/calibrage.tsv) includes rejected bins and their coordinates. It is a digital contrast statistic. No physical optical density has been calibrated.

Within each 32-bin window at stride four, place the onset at indices 8 through 24 (zero-based). Taper the eight previous values by multiplying them by 1 − a × j/8 for j = 1…8. The next value is the original. Evaluate a = 0, 0.25, 0.50, 0.75. Each candidate boundary takes three consecutive triplet medians A, B, C, with C starting at that boundary. Score = C − B − max(0, 0.04 − A + B). The first maximum wins. A hit is within two retained bins of onset. The 453 windows overlap and yield 7,701 placements at each strength. They are dependent. A zero-amplitude "hit" counts accidental proximity of a forced prediction to a nominal location.

[Results](resultats/controles.tsv) give 20.58%, 47.66%, 60.69% and 75.77%. The strongest injection did not meet the required 80%. The minimum required count is 6,161. The no-change rate was below 40%. This cutoff governs whether to run a real-image test. It is specific to this pilot.

**Audit after stopping.** Review of [the calibration photo](https://images.squarespace-cdn.com/content/v1/5005c8fc84ae929b37214ebd/c4120d60-a9c9-44bd-9af2-31412ac7d2a2/kakimori+steel+writing+2.jpg) at x = 603…798, y approximately 974…1005, shows a grid beyond the end of the final line. All 25 sampled bins there pass the filter (depth 0.203125 to 0.302083). Six windows touch these bins. Even adding 102 hits would not fill the 326-hit shortfall. This bound concerns only those fixed windows. It does not estimate the effect of the paper elsewhere or that of new segmentation.

The marked metal-point paragraph, dry-out example, one-charge negatives and bird-feather pair were never scored. The separate pen key was not opened by the scoring analyst. No reverse, red-channel exclusion, peak matching, false-alarm count, cross-instrument comparison or Voynich inference is reported for this arm. The [candidate manifest](entrees/sources.tsv) and [line bands](entrees/rows_gs.tsv) include unused preparations. Earlier code contains planned, unused calculations.

### 2. Brush comparison

[Three clean photographs and three annotated counterparts](entrees/brushmeta.tsv) by [Suzuki Gyousyou](https://gyousyou.com/) supply two distinct kinds of evidence. The marks indicate intended or reported placements, with an expressly artistic use of contrast. There is no synchronized film of execution. Source selection was targeted. Brush behaviour does not validate a quill model.

[Boxes](entrees/jcells.tsv) were drawn from clean images alone. They follow visually delimited units, top down and right to left. Some overlap in height. They do not guarantee lexical or character boundaries. The printed 2013 poem contains 28 characters against 29 boxes. There are 26 uncertain boxes among 85. A separate reader identified centres of marks on the [overlays](entrees/controle_visuel.tsv). Each mark falls inside exactly one vertical interval in the indicated column. Three initial starts are excluded. All nine others are counted once. The later visual check found no missing marked position in the indicated sections.

For each box (half-open pixel bounds), compute luma from RGB with coefficients 0.299, 0.587 and 0.114. Define B as its 90th percentile. D = 1 − mean of the darkest 5% of pixels, rounded up in count, divided by B. Apparent thickness is twice foreground area divided by its four-connected pixel-edge perimeter at luma < 0.65 B, counting the border. Both values are rounded to six decimals. They are related optical features. Different resolutions, spatial illumination and digitisation may matter.

Exclude each column's first unit. Rank the change in D from the preceding unit. Compare every marked candidate to each unmarked candidate in the same column, one point for a win and half for a tie. A column with m marked candidates out of n contributes m(n−m) pairs. The pooled fraction weights columns by available pairs. It is a ranking statistic given marked locations. It cannot estimate classifier accuracy or the number of events.

The exact reference distribution rotates the binary mask in each column by every offset modulo n. This preserves the count and cyclic distances. Independent rotations of eight columns yield 9 × 8 × 8 × 10 × 9 × 7 × 13 × 13 = 61,326,720 combinations. Twice the win numerator equals the sum of doubled zero-based midranks at marked positions minus m(m−1). Convolve the integer histograms, including repeated rotations, and count outcomes at least as large as observed. Circular shifts assume exchangeability under rotation, which the ends or layout of a designed column could violate. A secondary check applies a common fractional offset to each work, using floor(kn/100) for k = 0…99. It counts all 100³ combinations with multiplicity.

The control used one random target per column on 4,096 simulated works of matched column lengths, seed 161. Independent uniform values from 0.40 to 0.80 yielded 83 passes (2.03%) at the one-sided 0.025 cutoff. Setting each predecessor to 0.15 and each target to 0.90 on the same draws yielded 4,096 passes. This is an intentionally easy rank and tail check. It does not simulate a hand, the optics of ink, dependence between columns, or the full conjunctive selection rule.

| Recorded comparison | Pairs won | Extreme / total rotations | Common offsets per work |
|---|---:|---:|---:|
| Primary, from above | 73 / 74 | 8 / 61,326,720 | 960 / 1,000,000 |
| Interior positions, from above | 64 / 65 | 8 / 24,385,536 | 1,404 / 1,000,000 |
| Same positions, from below | 32 / 65 | 13,445,718 / 24,385,536 | 591,705 / 1,000,000 |
| Change in apparent thickness | 72 / 74 | 44 / 61,326,720 | 960 / 1,000,000 |
| Both adjacent boxes considered certain | 19 / 19 | 144 / 311,040 | 28,900 / 1,000,000 |

[Counts by work and column](resultats/comparaisons.tsv) · [Mark-to-box assignments](resultats/reperes.tsv) · [Ranked features](resultats/classements.tsv) · [Box measurements](resultats/pinceau.tsv)

Each work exceeds 50% in the primary comparison. The exact tail and matched directional condition pass. Apparent thickness trails by just one pair. Nothing here isolates darkness as the cause. The certain-box restriction leaves 40 candidates, five marks and no marked position in 2014. Even the larger sample involves a single artist. The estimates cannot establish sensitivity to undramatic refills, copying, dictation, language or meaning.

## Reproduction

From this directory, Python 3.10+ with the standard library suffices to replay the published numerical evidence.

```sh
python3 -B verify.py
```

The script regenerates the controls, ranks, joins and exact counts in memory and checks the archived TSV bytes. It also recomputes the localization count with integer triplet scores, compares each marked and unmarked pair directly and enumerates shift combinations per work independently of the rank-sum code. Both checks use the same source measurements. They are software cross-checks by the same analyst.

Optional image verification uses NumPy and Pillow. The run used Python 3.14.6, NumPy 2.4.6 and Pillow 12.2.0. Use the exact files `pa8.jpg`, `11407000869.jpg`, `11476928604.jpg` and `11802647390.jpg` from the URL column of [sources.tsv](entrees/sources.tsv). The filename is always the source ID plus `.jpg` even when the bytes are WebP. The recipe below downloads those four unmarked images only to a new local folder. A changed response is rejected. No image is redistributed here.

```sh
folder=$(mktemp -d)
python3 - "$folder" <<'PY'
from pathlib import Path
import csv, hashlib, sys, urllib.request
wanted = {"pa8", "11407000869", "11476928604", "11802647390"}
with open("entrees/sources.tsv", encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        if row["source"] not in wanted:
            continue
        with urllib.request.urlopen(row["url"], timeout=30) as src:
            b = src.read(2_000_000)
        if hashlib.sha256(b).hexdigest() != row["sha256"]:
            raise ValueError("File differs from the one measured: " + row["source"])
        (Path(sys.argv[1]) / (row["source"] + ".jpg")).write_bytes(b)
PY
python3 -B verify.py --materials "$folder"
```

Image verification compares hashes, dimensions, formats and measured profiles. Different JPEG libraries may yield small pixel differences. The offline version remains available when a source is unavailable. To render the English figure separately, use `python3 -B figure.py /tmp/voynich-161.png` with Matplotlib (3.11.0 used). The figure uses measured data only. No images of a manuscript or of these artists are embedded.
