# Study 134 · A terminal stroke and a possible contraction

## Scope

[Design](PROTOCOLE.md) at `334df18` after viewing the f38v example and counting available positions. [Context controls](resultats/text_checks.csv) at `3866d98`. Context failure and [the image definition](ENCRE.md) with synthetic controls were committed at `22f1a90` before evaluating actual photograph measurements. The data have been studied before. This is an internal transfer and measurement audit, with no inference from the joint distribution of ink and text.

The tail variation question predates this experiment, see [Maximizing the Minims](https://voynichportal.com/2019/04/19/maximizing-the-minims/). Our proposal was to ask whether contextual affinity to an explicit longer alternative survives within a single shorter form. An earlier [neighbor experiment](../2026-12-12-unites-de-lecture/protocoles/20-voisins.md) studied a different visual distinction and nearby initials. Neither experiment assigns phonetic values.

## Requirements and reproduction

Use Python 3.14.6, NumPy 2.4.6, OpenCV 4.13.0, one numerical thread, assertions enabled. Run in this directory in the repository. `HUM` points to an external directory with [meaningful.zip](https://raw.githubusercontent.com/danielgaskell/voynich/d076a7d081f35098fa405928239595afd2e75927/data/meaningful.zip) verified by SHA-256. Source details in [study 133](../2026-12-15-sens-de-copie/METHODS.md), [Gaskell and Bowern](https://ceur-ws.org/Vol-3313/paper4.pdf). The three comparison texts overlap in content. No text is redistributed. `YALE` contains the 32 original JPEGs identified in [photographs.csv](resultats/photographs.csv), named by oid plus `.jpg`. Use [the source URLs and hashes](../2026-12-15-encre-seule/inventory.csv), not the smaller online detail views used in the report. The original 1006203, once missing in the cache, was fetched from Yale and checked against the frozen hash. It can be in `HUM` instead. It is a label outside the P0 study.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B context134.py control
python3 -B context134.py target
python3 -B ink134.py control
python3 -B ink134.py target
python3 -B lecture134.py
python3 -B verify134.py
```

The [existing archive conversion](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) supplies the registered ink rectangles and volunteer masks. Credit Ryan Allen, *Voynich glyph map*, ryanallen.com/voynich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), including the named volunteer contributors, the Voynichese Project word boxes, ZL 3b and Yale University Beinecke Rare Book and Manuscript Library, MS 408. Adaptations in this study are the coordinate selections, mask summaries and geometric measurements. The statement about a one-pixel `i` at f38v.3.w3 comes from letter 3 in `glyph-map/letters.tsv` of that source archive, SHA-256 `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`. The marker `auto-checked` records a machine check. It is not a volunteer trace.

## Paired recovery

Use the existing [strict P0 parser](../2026-12-12-initiales-masquees/src/corpus.py) on IT and ZL characters. Keep a Centre where the two records have equal field count and identical readings of the center at that ordinal, aligned to the corresponding Allen record. The same ordinal does not prove a coordinate match. ZL must have two immediate valid neighbors without a gap. Pair long and short alternatives within the same page, hand and stem in occurrence order, dropping unmatched items. This does not require both neighbors to agree across editions. The published evaluation uses text only.

Use one-hot features for each neighbor, its first two characters and its last two, with separate coordinates per side and feature. The dot product gives weight 2 to the complete form and 1 to each of its edges. Set each feature difference to the second variant minus the first. The vote is the inner product with the sum of all differences outside that physical Q+B block. A positive vote is correct, ties count one half. No phonetic alignment or model fitting is involved. Pair reversal or reversal of all contrasts in a block changes signs of both training and evaluation examples. Compute both one-sided ranks including the observed statistic with ties against the prediction. [Margins](resultats/paired.csv) include an unscaled complete-neighbor-only contrast. A separate literal counter verifies the predictions and 256 orientations of eight toy cases.

For each known-language control, iterate through lowercase Unicode words ignoring nonletters. Take the first eight of each member accumulated in a contiguous block and restart, ignoring excess. Stop at 20 blocks. The positive simulation replaces the left neighbors by two class-specific cues on independently selected pairs with probability one half. The baseline draws two independent pairs of neighbors from the same 90 strings. These are intentionally strong controls. Similarity to small grammatical words is neither necessary nor sufficient for reading the manuscript.

## Image comparison

Every available human trace ending in `ain` or `aiin` is included, even if its beginning is uncertain. For each, decode the hash-checked original in grayscale. Given only the annotated whole-group ink bounding box, inspect a rightmost window, threshold at three fractions of contrast, close small gaps and pick an eligible connected component at the right edge. Each estimate uses the difference between median x among bottom pixels and the fifth percentile x among top pixels, using the bottom 33% and top 35% of the robust 1–99% vertical range. Require two or more votes spanning at most 12 pixels. The metric is signed, so a component reversed in direction may yield a negative number. The reference uses the last human mask in its annotated order, with the same coordinate convention. [Explicit definitions](ink134.py) and [scores](resultats/ink.json). The comparator does not see the glyph count. It sees a whole-group box derived from the reference and is evaluated conditionally on that localization.

The algorithm works well on 500 fixed synthetic hook geometries. Their strokes rarely touch or fade as in the manuscript. On real traces we also compared the annotated rightmost x of each final glyph to that of the group. This check followed visual inspection of the upside-down zodiac label. [One mismatch](resultats/alignment.csv) exceeds 10 pixels. The ten-pixel cutoff and the leave-one-out result are post hoc. A close numerical match may be a correspondence error. This audit makes no claim that all other matches were visually validated. Considering both gates, the design stops before combining ink and neighboring context.
