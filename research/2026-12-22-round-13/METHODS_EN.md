# Round 13 · Methods and reproduction

[Decision](README.md) · [English brief](SUMMARY_EN.md) · [Protocol](PROTOCOL.md) · [Implementation choices](DESIGN.md) · [Freeze](FREEZE.md) · [Sources and sequence](ORIGINS.md)

## Questions and separation

**R.** Can an opaque token sequence reveal which of two organs has the blue attribute when the two pages contain the same colour terms? **P.** Can it identify which of two pages contains blue? For printed books, P specifically targets a threshold on a whole illustration. It does not locate an organ. These questions have different positive controls. Neither a success nor a failure on P settles R.

This experiment stops at a failed calibration. The standalone replay accepts printed control archives only. The earlier feasibility inventory uses no manuscript words as predictor input. The protocol and generator were committed before scoring, the cutoff after the development set, and the manuscript application was withheld. [Chronology](ORIGINS.md)

## Fixed reader

A lot has 21 comparisons in 18 units in seven blocks. Within each lot, units 2, 7 and 12 each contribute two half-weight decisions. A group held out for prediction provides no training answers. Neither reader fits across lots or series. Each synthetic page has 64 token IDs on eight lines. The sentence order is independent of the random display orientation. The allocation of repeated units mimics a weighting pattern. It does not reproduce physical dependence between two sides of a real sheet.

For the two pages of comparison i, form the difference between relative frequencies of individual IDs (U) or consecutive ordered pairs of IDs (B). Consecutive pairs can cross working lines but never cross pages. Scale the difference to Euclidean norm one if nonzero. In the test fold, take the dot product of that vector with the sum of other blocks’ differences oriented by the answer (+1 for the first page, −1 otherwise) and weighted by unit. The sign of the sum of the U and B margins determines the choice C. All margins within 1e−10 of zero have half credit. B alone is descriptive. The layout reference L takes the same approach using fractional page position, word count / 64, mean width / 8 and working-line count / 8. All methods are evaluated on the same paired choices.

For each of 16 replicates, permute only equal-width interior words within each eight-word working line, retaining both edges, including a final short line. Refit the model. S is the mean of the 16 choice scores. U and L are invariant. The movement fraction reports changed IDs at the same positions. The lost-adjacency fraction counts original ordered pairs missing from the shuffled multiset, with multiplicity. These fractions pool tokens across both pages and all replicates. The choice scores use the unit weights. A high movement fraction does not guarantee destruction of the target relation.

The lot gain is G = C − max(0.5, U, L, S), taking the maximum **within each lot**. Differences of the published family means need not equal mean G. A detection requires C ≥ 0.70, G ≥ 0.10, G strictly above the largest 195th ordered negative-family development gain out of 200 (0.046875), and strictly positive G after removing each block of already computed credits. [Refitting after removal](results/printed_refits.csv) is a separate descriptive outcome for printed data. It discards a block, then learns afresh in each remaining held-out fold.

## Calibration and uncertainty

[Generator and reader](engine.cpp) · [Second reader](reader.py) · [Families](DESIGN.md) · [Original examples](controls/examples.csv) · [Bank driver](validate.py)

Development uses 200 lots per family with seed root 130100000. Reserved runs use 1,000 with root 130900000. Within a bank, content seed = root + 10,000 × family index + book index. M_twin shares R_direct’s seed and widths. Display and shuffle start at offsets 401000000 and 801000000 from the content seed. There are 13,200 distinct book seeds in 14,400 family rows over the two runs. The generator uses a fixed 64-bit pseudorandom sequence and rejection sampling. The index sets are disjoint between development and evaluation. The family designs are shared. This is an internal test of known generators.

Each required positive must have detection ≥ 80% and an exact one-sided 95% lower bound ≥ 80%. Each of the five negative families must have detection ≤ 5% and an upper bound ≤ 5%. No averaging or family selection is allowed. These are separate binomial bounds for the generated lots, conditional on the simulation design. They are not joint coverage statements or uncertainty intervals for the manuscript. Two-sided 95% limits are also published. With perfect results it would still take at least 14 independent positive books for a one-sided lower bound of 80% (0.05 raised to the power 1/14). The three printed series do not meet that requirement.

| Reserved family | Passed / 1,000 | One-sided decision bound | Treatment |
|---|---:|---:|---|
| R_direct | 999 | lower 99.53% | required, passed |
| R_varied | 766 | lower 74.29% | required, failed |
| P_explicit | 9 | lower 0.47% | required, failed |
| N_copy, N_formulas, N_position, N_palette, N_uses | 0 each | upper 0.30% each | all passed |
| R_distant, P_lexical | 0 each | — | expected limitations |
| M_palette | 1,000 | — | image-dependent ordered marks |
| M_twin | 999 | — | paired renaming, no new draw |

The individual record R_direct 495 has C = 1 and L = 11/12. Its gain is only 1/12. For P_explicit 0, C = 91.67% and S = 90.97%. R_varied 3 has B = 100% while C = 69.44%. These examples were selected after inspection. B alone performs perfectly on the restricted adjacent-relation generator, which gives colour words an unusually clean neighbourhood. Selecting B now would require a new evaluation and would leave the equal-pair counterexample intact.

The [retention audit](retention.cpp) was conceived after seeing the scores and did not affect them. It replays exactly the same shuffles. A conditional compilation guard was added around the original command-line entry point to reuse the generator, with no scoring changes. In P_explicit templates 1 and 2 the colour and flower slots are fixed by their widths. Template 3 permits a swap of the colour with another four-letter word. All counts in [retention.csv](results/retention.csv) are page-by-replicate measurements. For R_direct and R_varied they follow the blue token and the originally following organ. For P they follow the blue or pink token and the following flower. They are correlated repeated measurements. M_palette deliberately contains a picture-dependent bit. It tests an interpretation, not the statistical false-positive rate.

## Printed controls

Use [the pinned bundles](controls/archives.json), [extraction rules](DESIGN.md), [extractor](botanical.py), [assignment](allocation.py) and [scorer](printed.py). Text is Unicode-normalized and case-folded before splitting into alphabetic runs. Each book has its own arbitrary identifiers, assigned when encountered. Only equality is used. No dictionary, semantic label or spelling enters the reader. Literal terms are used separately in the diagnostic supplement. The [coding note](controls/TEXT_FIRST.md) documents prior visibility of some material, contextual coding and the two corrected Step filenames. No third-party adjudication is claimed.

The colour eligibility screen requires chroma ≥ 25 on at least one pixel in a thousand in the entire RGB image. Within the central 84% × 90% crop, count pixels of HSV value above 0.35. In this denominator the blue fraction uses 185° < hue < 265° and saturation > 0.22. The red fraction uses hue below 16° or above 340° and saturation > 0.50. Blue eligibility requires ≥ 0.03% and red ≥ 0.10%. RGB-to-HSV uses Pillow with eight-bit channels. This label can miss pale petals and include incidental colours. It is a property of a digital image at the supplied resolution.

Out of 822 image records, 154 belong to eligibility-only series. Of 668 in the three main series, 2 have a shared entry, 33 lack a unique single-species link, 1 has fewer than 32 words, and 17 others lack sufficient chroma. This leaves 615. Exclusions are assigned in that order, so a file is never lost twice. The 76 above-threshold figures each have one matching below-threshold partner. [All matches](results/matching.csv) include those beyond the first 21. [Details](results/eligibility.csv) include categorical labels, counts and exclusions in separate columns and registers.

The printed-series positions are 1–192 for Reed, 1–324 for Curtis, and plate numbers through 155 for Step. Two separate Step images have position 100. This pair lies beyond the retained cutoff. Sort candidate pairs by position gap, word-count gap, then position and identifier. Match greedily without replacement in the same volume and red class. Retain the first 21 by midpoint, all 15 in Reed. One Python Random stream per series, seeded 131500000 plus the eBook ID (17198 for Curtis), supplies presentation coins, followed by shuffle draws in replicate, pair, side, line and first-seen width order. Printed lines of eight tokens are artificial. Curtis uses five indivisible volumes in the selected pairs, one weight per comparison. Reed uses consecutive blocks of sizes 3, 2, 2, 2, 2, 2, 2. Step uses the 18-unit weights and seven artificial groups. Selected prose lengths range from 50 to 634 words, unlike the short simulations.

The literal supplement keeps an existing pair if its above-threshold page has a literal mention and its partner has none. It reuses the same shuffles, blocks and weights. It learns only within that subset. The six comparisons in each series are selected with knowledge of the answer. None is new evidence of transfer. The two examples involving uses are illustrative only. There is no sufficiently labelled independent series of usage-only notices. The matching process itself knows the outcomes, so these are conditional paired tasks, never prospective predictions on arbitrary new pages.

## Reproduction

From the study directory, use Python 3.10 or newer with assertions enabled. The quick check uses only the standard library. Use a clean copy, since the manifest also checks for unexpected files. It verifies table arithmetic, bounds using independent decimal binomial sums, exact counterexamples, hashes, weights, displayed labels and the recorded decision. This step does not regenerate books.

```sh
python3 -B audit.py --manifest
```

With a C++17 compiler named `c++`, replay both simulated banks and the retrospective shuffle census offline in a temporary directory. No input manuscript or imagery is needed. The program compares the eight regenerated files byte for byte with the archive.

```sh
python3 -B replay.py
```

For full reproduction, obtain the [13 original ZIPs](controls/archives.json) under their numeric names such as `45676.zip`. The 66,120,658 bytes of original source bundles stay outside the study. The optional download command below is the only network step. It verifies existing archives, refuses redirects, checks lengths and hashes, and stops on changed editions. It never executes downloaded materials. If files are already available you can go straight to the second command.

```sh
python3 -B fetch_controls.py --download ../r13-originals
python3 -B replay.py --archives ../r13-originals
```

The full run requires NumPy, Pillow and lxml. On macOS arm64, Python 3.14.6, Apple clang 21.0.0, NumPy 2.4.6, Pillow 12.2.0 (libjpeg-turbo 3.1.4.1) and lxml 6.1.1, all 16 files reproduced byte for byte. One local three-worker run took 30.17 s elapsed and 31.39 s of user CPU time, excluding acquisition. Other JPEG libraries or compiler choices may produce differences. Record any mismatch without changing the reference. [Figure generation](figure.py) is optional, requires Matplotlib (3.11.0 here), and writes the two PNG files. The PNGs are excluded from the count of 16 numerical outputs.

The C++ scorer was compared with a Python pairwise implementation on the last lot of every family in both banks, nine metrics per lot, [development](results/development_audit.csv) and [reserved](results/reserved_audit.csv). The fixture tests check answer flips in a withheld block, orientation, weighting, shuffle invariants, ties and the paired renaming. [Printed cross-check](check_printed.py) independently forms frequency differences by integer cross-multiplication on the same assignments and shuffles. It verifies all 57 main choices, 18 overlapping supplementary choices and 31 refits. These are same-author software checks. Neither the generator, the image labels, nor the scientific conclusions have received independent validation.

The separate [feasibility instructions](docs/PROPOSITION.md) require the original project checkout and reproduce only the pre-existing inventory. The compact archive contains the two inventory scripts and their outputs without the four external project inputs. The December 9 relative link in the frozen protocol resolves in the repository and has a [permanent online counterpart](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-09-mots-et-couleurs/RAPPORT.md).
