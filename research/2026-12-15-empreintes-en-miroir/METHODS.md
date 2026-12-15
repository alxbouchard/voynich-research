# Study 151 · A mirror registration test

[Report](RAPPORT.md) · [Plan](PROTOCOLE.md) · [Development gate](REGLE.md) · [Manual reference choices](REPERES.md)

## Sources and sequence

The [111 photographic inputs](resultats/sources.csv) are the first 56 available rectos and 55 versos through f57r in the [image index](../2026-12-15-encre-seule/inventory.csv), Beinecke Rare Book and Manuscript Library, Yale University, [MS 408](https://collections.library.yale.edu/catalog/2002046). There is no leaf 12 in the set. The f57v composite image was not used. The hypothesis comes from [Jorge Stolfi, September 2025, post 26](https://www.voynich.ninja/showthread.php?mode=threaded&pid=71368&tid=4955) describing possible offsets between quires. The reported dates, sequence and chemistry of the underlying processes are hypotheses. No wetting, conservation analysis, ink sampling or manuscript handling was involved.

All four openings were familiar in reduced views. The two development openings were examined first, including the separate remote-spot projection on 40v/41r. Commit `615dbd6` fixes the manual points. The [pilot](resultats/pilot.csv) used two local sources and 46 rectos through f47r. The matching code and threshold were fixed at `20f0d0b`. The [three additional crop locations](held.csv) were then selected visually and marked in `f1ef41d` before running the extended search. Known page labels informed the identification of the approximate marks, with no scoring feedback on the additional examples. There are two further openings, one examined in both directions. There is no independent human authentication of these marks.

## Calculation

Native pixel coordinates start at the top left. The [projection](drops151.py) estimates a horizontal reflection constant and a vertical shift by componentwise medians using the six lower marks only. Distances are Euclidean pixels. The upper marks do not enter the fit. They had already been seen and approximate centres were set by eye.

The [matcher](match151.py) receives the selected patch and tests a surface at a time. RGB thresholds select connected regions of dark desaturated blue paint of at least 80 pixels without using the colour of the proposed imprint. The stencil is reflected left to right, padded by 32 pixels, smoothed and thresholded. An edge ridge with a weaker interior is sampled every two pixels, then mean-centred. Images are compared in the same orientation and scale. The trial centre has predicted abscissa equal to the width of the verso plus 60 minus the source centre abscissa. The predicted y shift is −22 px for a verso source and +22 px for a recto. The search spans roughly ±180 px horizontally and ±154 vertically, clipped at frame boundaries with a gutter exclusion of 95 pixels plus half the patch width. [An audit](locations151.py) verifies the manually located centres against the coordinate envelopes. Endpoints in the table bound the two-pixel search lattice.

For the target we subtract a narrow Gaussian-smoothed image from a broadly smoothed one and clip grey differences to [−15, 24]. This emphasizes partial dark contours. At each location the score is the inner product divided by the template norm and by the square root of the local target sum of squares plus 1.6² times the number of samples. Keep the maximum. Within a query, the rank uses six-decimal scores, counting ties against the true face. To compare scores across different template sizes, multiply by the square root of the unpadded source crop area in native pixels. The threshold of 52 sits in the gap between the pilot competitors and hits. It is empirical and has no probabilistic interpretation. A hit requires the unique highest score, a distance of at most 50 pixels to a premarked reference centre and a scaled score at least 52. A blank reference gives infinite distance by rule. The strongest competitor is the answer that would be returned if the expected surface were removed. The two development cases are re-ranked against the complete set. See all [278 query/surface pairs](resultats/full_scores.csv) and the [decision](resultats/gate.csv).

## Replay

Use Python 3.14.6, Pillow 12.2.0, NumPy 2.4.6, OpenCV 4.13.0 as on the reference system. Set `YALE` to the directory of original JPEGs named `OID.jpg`. Each is verified before decoding. In this directory within the full repository, run with assertions enabled.

```sh
set -e
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B drops151.py
python3 -B match151.py
python3 -B gate151.py
python3 -B locations151.py
python3 -B verify151.py
```

CPU-specific floating point arithmetic and JPEG libraries can change low-order digits. The verifier checks published tables byte for byte. No source images are embedded in the computation outputs. This test only checks a detector under known candidate selection. It provides no rate of survival of physical transfers and no mirror comparison on quire 13.
