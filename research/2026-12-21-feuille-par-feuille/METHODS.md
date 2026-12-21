# Methods · Was the text written one folded sheet at a time?

[French report](RAPPORT.md) · [Results](resultats/) · [Parser](ivtff.py) · [Replay](rejouer.py)

**Within a quire and hand, two leaves of the same folded sheet share more vocabulary than neighbouring leaves on different sheets.** None of 4,999 random leaf assignments reaches the observed value in ZL or IT. This is evidence about production order. It establishes no reading, language or meaning.

## Status

- **Exploratory. No protocol was filed before the results.** Tests were chosen and refined on pages already opened by earlier studies. There is no held-out sample.
- ZL and IT transcribe the same pages. Agreement between them checks transcription choices and is not a second confirmation.
- p-values are unadjusted. About a dozen questions were tried. Section 5 of the report lists the unsuccessful ones.
- A first pass used separate NumPy scripts. The published code is a second implementation in the standard library, written afterwards by the same AI assistant. Observed statistics agree for the sheet, scribe and word-ending tests. It is not an independent replication.
- **Corrected during rewriting.** The first pass gave [1.0, 9.9] for the Currier B gap interval in ZL, from 1,500 draws and one seed. Other seeds and 20,000 draws put the lower bound near 0.7–0.8. The published run uses 9,999 draws. The interval includes 1.

## Data

| File | SHA-256 |
|---|---|
| [ZL3b-n.txt](../../voynich_20261028/data/ZL3b-n.txt) | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| [IT2a-n.txt](../../voynich_20261028/data/IT2a-n.txt) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

[ivtff.py](ivtff.py) checks both digests. It reads paragraph loci `P0`, `P1` and `Pt`, keeps the first alternative of `[a:b]`, unfolds ligatures, splits segments at `<->` and `<~>`, and treats a comma as a space unless stated. Words with anything other than a–z are dropped, without joining their neighbours. Quire, sheet, section, Currier language and hand come from the page header (`$Q`, `$B`, `$I`, `$L`, `$H`). `$H` is [reserved for the hands identified by Lisa Fagin Davis](../../voynich_20261028/data/IVTFF_format.txt#L690-L691).

## 1. Sheets · [feuilles.py](feuilles.py)

- **Pages.** Hands 1, 2, 3 and 5 in quires A–G, M and T, with at least 30 usable words. Panels of one side are merged. The first and last word of each line are removed because their forms depend on layout. This leaves 152 pages and 992 pairs in ZL, 151 and 985 in IT.
- **Similarity.** Cosine of square-rooted word counts, for words seen at least twice in the sample. A variant uses character trigrams.
- **Adjustment.** Pairs are compared only inside a quire × hand stratum. The stratum mean and a linear fit on the sum and product of log page lengths are removed. Values are divided by the standard deviation of all adjusted pairs.
- **Classes.** Same leaf; same sheet, two non-adjacent leaves; quire centre; facing pages on different sheets; other adjacent leaves on different sheets; all others.
- **Null.** Whole leaves, recto and verso together, are shuffled among the places of their stratum. One-sided p = (1 + count at or above observed)/(1 + 4,999). The same-leaf class is unaffected by this shuffle and has no p.
- **Controls.** Apuleius ([source and credit](../../NOTICE.md)) is poured into the same page lengths, once in book order and once sheet by sheet. The expected class stands out each time: facing pages +0.43 (p = 0.001), same sheet +0.19 (p = 0.007). Only one Latin text was used. Its effect sizes should not be compared with the manuscript's.
- **Checks.** Each quire left out in turn, herbal only, hand 1 herbal only, quires M and T both removed. Pages on the same face of the opened sheet and on opposite faces give +0.40 and +0.41 in ZL, +0.50 and +0.39 in IT.
- **Hands.** In quires D–G all 16 sheets have one hand. The exact probability under random leaf pairing with the same number of leaves per hand is 4.998 × 10⁻⁵. Davis may have used the sheet structure when assigning hands.

**Alternatives not excluded.** Thematic sheets, drift between writing sessions, and several people within one attributed hand. The result does not test any proposed sequence of sheets, nor the scores of [Layfield and Davis](https://doi.org/10.4000/16k0a), whose full text was not reread here.

## 2. Hand and subject · [scribes.py](scribes.py)

The unit is the sheet × section × hand, with at least 150 interior words. Similarity is the mean Bhattacharyya coefficient over 120 draws of 150 words. Separation is the mean within-group similarity minus the mean between-group similarity. The p-value enumerates every split of the sheets. With 21 or 8 splits, the smallest possible p is 0.048 or 0.125. Section and hand are entangled in the manuscript, so only these four contrasts are available.

## 3. Drawings · [dessins.py](dessins.py)

Lines containing at least one drawing gap. The control is adjacent words on the same lines. The statistic is the ratio of two odds ratios, with 0.5 added to each cell. The interval resamples whole sheets 9,999 times. No permutation test was run. Only 16 `q` words follow a gap in ZL Currier B.

**Prior and parallel work.** [Pull request 35](https://github.com/alxbouchard/voynich-research/pull/35) reports a gap coefficient of 0.17 [0.01, 0.27] in Currier B relative to word pairs inside a line, using all word endings and held-out leaves. It was filed on 20 December and read after our first pass. The present count is narrower and weaker. The loss at line breaks was already described by Tessio22 and in [issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869617096).

## 4. Final m and g · [finales.py](finales.py)

Width is the number of EVA characters plus spaces, divided by the median of wrapped single-segment lines on the page. Pages need four such lines. The wrap-minus-closure difference is matched by page with Mantel–Haenszel weights and its interval resamples sheets 1,999 times. Among paragraph endings, full lines have more `m` or `g` than short ones on the same page: +9.2 points in ZL (p = 0.11), +10.0 in IT (p = 0.05), labels shuffled within pages. The selection differs from [Round 7](../2026-12-20-round-7/METHODS_EN.md), so the figures are not meant to match it exactly.

## 5. Abandoned tests · [ecartes.py](ecartes.py)

Near-copies, word division, the ending replaced by `m`, and split leakage. All outputs are in [ecartes.json](resultats/ecartes.json). Two Latin files from phases 2 and 10 were dropped from the near-copy comparison because they contain no spaces.

## Replay

Python 3.10 or later, no dependency, about 20 seconds.

```sh
python3 -B rejouer.py
```

The command recomputes everything and compares it with [resultats/](resultats/) without writing. Values are rounded to four decimals and compared within 0.0002. Exact digests of floating-point output were avoided on purpose, since the last digit can change between machines.

Analysis, code and text by the AI assistant Claude Code at the repository owner's request. No code was copied from the repository.
