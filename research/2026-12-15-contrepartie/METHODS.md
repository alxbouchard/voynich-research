# Study 147 · Can conservation identify the alternative spelling?

[Report in French](RAPPORT.md) · [Pre-measurement plan](PROTOCOLE.md) · [Photographic notes](PHOTOS.md)

## Sources

The [input record of study 146](../2026-12-15-blanc-au-dessus/METHODS.md) applies. This study uses the same [21 photographs with digests](../2026-12-15-blanc-au-dessus/resultats/pages.csv) from [Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046), the same [186 line pairs](../2026-12-15-blanc-au-dessus/resultats/lines.csv), Zandbergen–Landini [ZL3b](../../voynich_20261028/data/ZL3b-n.txt) and Takahashi [IT2a](../../voynich_20261028/data/IT2a-n.txt) with the [pinned P0 parser](../2026-12-12-initiales-masquees/src/corpus.py).

**Ryan Allen, Voynich glyph map, [ryanallen.com/voynich](https://ryanallen.com/voynich/glyph-map.html)**, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [credits and version](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). SHA-256 of the [map archive](https://ryanallen.com/voynich/glyph-map/glyph-map.zip) must be `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`. The link can change. Derived fields filter and combine map locations, readings and image regions. Of 1,494 starts, 1,466 are marked auto-placed, 19 owner-traced and 9 owner-answered.

Context includes [Davis, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7) and [Pelling’s note](https://ciphermysteries.com/2026/12/02/the-voynich-manuscript-and-avoiding-eva-ech). The narrow prediction of conservation at a fixed start conditional on local space is an added assumption. All these pages have been studied before.

## Sequence and gates

1. [Plan 0367894](https://github.com/alxbouchard/voynich-research/commit/0367894). [sites147.py](sites147.py) uses starts of all strict nonfirst tokens at least 80 pixels from the line start whose readings agree with a measurable entry in the map. Each photograph shows the first word in the upper and lower lines with green and blue pointers, the target x at top and bottom, and a short tick immediately before the target. The selection balances 12 per side on 24 distinct lines. A single informed reader inspected them. [Locked observations](https://github.com/alxbouchard/voynich-research/commit/e0d5da4) were compared with sides by [gate147.py](gate147.py). Columns `agree` and `discount_two` show both the location criterion and a stricter check dropping two less precise starts. This check concerns the side, not subpixel accuracy, reading validity or independent review.
2. [Control code b41744c](https://github.com/alxbouchard/voynich-research/commit/b41744c) precedes [calibration output 9f2391d](https://github.com/alxbouchard/voynich-research/commit/9f2391d). [calibrate147.py](calibrate147.py) calls the [study 146 implementation](../2026-12-15-blanc-au-dessus/calibrate146.py). S is −1, 0, or +1 for a start at least 60 pixels left of the upper endpoint, inside the intervening band or at least 60 pixels to its right. Subtract its expectation across endpoints on the page at that site. Sum products with line-centered binary responses. All sites on a line share one permuted endpoint. A toy case checks all 12 assignments including ties. Use 1,999 shared pagewise permutations without replacement (seed 147001), a one-sided inclusive add-one tail with 1e−9 tolerance, threshold .01 for five planned comparisons, at least five of six positive bifolio contributions and a positive remainder after removal of any bifolio. The default .005 decision of study 146 is explicitly discarded.
3. The shared random stream (seed 1472026) provides paired comparisons across synthetic worlds. There are 1,000 realizations per world, not 9,000 independent replications of one test. Let U be the sum of independent page and line Gaussian effects with standard deviations .30 and .35 plus .45 times the deviation of x from its page mean in 800-pixel units. In the two-form calibration, the family has log odds logit(.10) + U + b S log(4)/2. The conditional log odds of A over B equal a S log(9)/2. For fixed, switch, growing and reverse, (a,b) is (0,0), (1,0), (1,1), (−1,−1). Raw percentages can differ across sides even when a=b=0 because space and horizontal position covary. Require at least 800 hits for A under switch and AB under growing, at most 20 each for AB under switch and A and AB under fixed and reverse. Joint counts are also recorded.
4. In a separate identification check, give B,C,D,E baseline rates .007,.067,.023,.130. They represent a rare, two intermediate and a common alternative on the scale of the manuscript. These are design parameters. For the chosen partner j, reserve all rivals at their constant rates, then sample a family in remaining mass R with log odds logit((.10 + rate_j)/R) + U. Within that family the log odds for A are log(.10/rate_j) + S log(9)/2. With no partner, reserve all four, give A log odds logit(.10/R) + U + S log(9)/2. All outcomes are mutually exclusive. Choose the one missing union only when A and exactly three unions pass. Require ≥800 correct selections per known answer and ≤20 incorrect choices per condition including no answer. [All 33,000 individual statistics](resultats/simulation.csv) and [selections](resultats/choice.csv) are kept. Neither gate passed. The planned 19,999 shuffles on manuscript responses were never run. No observed comparisons of spatial union scores were made.
5. [Descriptive plan 0e18dd2](https://github.com/alxbouchard/voynich-research/commit/0e18dd2) after the stop. [copies147.py](copies147.py) enumerates rare cases and one deterministic counterpart per complete form if present. [The two local readings](resultats/photographs.csv) are normalized by the strict parser. In this file a dot joins fields and a question mark replaces any rejected field. The column `at_rank` is only a literal slot check. The hand-inspected patches and [notes](PHOTOS.md) concern visual plausibility, not a test of equivalence. No scans are redistributed.

## Reproduction

Python 3.14.6, NumPy 2.4.6 and Pillow 12.2.0 on the reference host. In a full checkout use the archived inputs above in `YALE` as `OID.jpg` and `allen-glyph-map.zip`. Supply an external temporary directory as `PICTURES`. Run in this directory with assertions enabled.

```sh
set -e
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B sites147.py "$PICTURES"
python3 -B gate147.py
python3 -B calibrate147.py
python3 -B copies147.py "$PICTURES"
python3 -B verify147.py
```

All [12 outputs](RESULTATS.csv) matched byte for byte in a separate replay of the computational steps. [controls.csv](controls.csv) is a fixed input and inspection cannot be reproduced automatically. Random and numerical library versions matter. [verify147.py](verify147.py) checks output integrity offline with the standard library alone.
