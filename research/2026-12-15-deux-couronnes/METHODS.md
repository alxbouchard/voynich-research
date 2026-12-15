# Study 157 · Are labels copied across zodiac rings?

[French report](RAPPORT.md) · [Protocol](PROTOCOLE.md) · [Code](radial157.py) · [Interpretation and stopping criteria](DECISIONS.md) · [Output manifest](RESULTATS.csv)

**Target.** Test a frequent whole-label transfer rule between facing figures on adjacent rings. Feasibility and alignment are separate endpoints. Feasibility tests a necessary condition independent of a stochastic model. Alignment tests for more matches at the actual origin than under ring shifts. Neither endpoint measures whether a person could read a passage, or what the book was meant to do.

## Chronology

These pages and individual inscriptions were already known from earlier studies. The [definition](https://github.com/alxbouchard/voynich-research/commit/eaf5fe4423b281adf1fe46852564a1d5bc8c2466), [implementation](https://github.com/alxbouchard/voynich-research/commit/244a2128ed4bd8f961a6a519b8a941bd05f8e2b4) and [control results](https://github.com/alxbouchard/voynich-research/commit/48d801f76ce570579bda7855e677dea85518cfd7) were committed before computing the observed alignment. [Observed results](https://github.com/alxbouchard/voynich-research/commit/04d04ee1cb3e6e960fe9d9e8049cc5c6fe83eb11) were archived jointly with study 156. This local sequence documents the choices, without providing an independent blind sample. The historical essay and the three-question review were written afterwards.

## Material

The script reads and hashes two previously archived tables, [blocks](../2026-12-14-degres-et-astres/resultats/01-tables/blocks.csv) and [aligned readings](../2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv). There are 300 geometric positions and 299 label rows. f72r2.19+ lacks a label. Positions refer to figures on an approximate ZL clock. The other edition uses the same geometry. Ring membership and figure attribution were not inferred anew. The [inventory](../2026-12-12-unites-de-lecture/images/inventaire/lines.csv) assigns all 76 targets to hand 4. Three bifolios J1, K1 and L1 include the four numbered folios. The hand designation is an attribution, not an observed identity.

| Panel | Outer and inner block numbers | Outer slots | Inner targets |
|---|---|---:|---:|
| f70v2 | 1, 2 | 19 | 10 |
| f71r | 3, 4 | 10 | 5 |
| f71v | 1, 2 | 10 | 5 |
| f72r1 | 3, 4 | 10 | 5 |
| f72r3 | 2, 3 | 11 | 7 |
| f72v3 | 1, 2 | 18 | 12 |
| f72v2 | 1, 2 | 18 | 12 |
| f73r | 2, 3 | 16 | 10 |
| f73v | 2, 3 | 16 | 10 |

Exclude f70v1 for [uncertain attribution](../../voynich_20261028/data/ZL3b-n.txt#L3533-L3535), f72r2 for the [missing inscription](../2026-12-14-degres-et-astres/resultats/01-tables/blocks.csv#L110), f72v1 for [noncyclic hours](../../voynich_20261028/data/ZL3b-n.txt#L3851-L3853). All 75 positions of these panels are marked with their respective panel exclusion reason. Another 21 positions are outside the chosen pair of rings. [Coverage](resultats/coverage.csv) is a formal allocation of entries. It does not count newly inspected images.

## Mechanical ceiling

Take the complete Lz inscription in each reading, strip braces, full stops, commas and spaces. Mark anything other than a nonempty lower-case ASCII string unresolved. For the agreement filter, require identical nonempty strings after cleaning. The distance unit is a transcription character. Composite signs, split decisions and systematic errors remain possible.

On a 720-minute circle, find all outer slots at minimum distance from each inner slot. Retain ties even if one reading is missing. Repeat the ceiling with all slots within minimum distance plus 15 clock minutes (7.5 degrees). In this sample 17 targets have multiple equally close slots. Three gain options under the extra margin.

A target fits if any closest outer inscription has whole-string Levenshtein distance ≤1. If there is no fit, mark it unresolved if the target or any eligible outer source is missing. Otherwise mark it incompatible. The ceiling adds fits and unresolved targets, granting every doubt. The union allows either complete per-edition pair, never a splice across readings. If neither fits but either is unresolved, the position remains possible. In the stricter analysis, disagreement itself counts as missing. [Rows](resultats/bounds.csv) contain all candidate addresses and the per-edition strings for both margins.

A threshold of one third requires 26 distinct targets. The two readings combined give one observed fit and 15 unresolved positions, hence at most 16. The agreement-only version gives one fit and 43 unresolved positions, hence at most 44. The latter cannot rule out the threshold. Both results hold at both margins. No inference assumes that a matching pair resulted from copying.

## Rotation reference

For each target with a valid reading, determine the outer slots that would yield a match. Enumerate the distinct shifts that bring those labels to a closest slot. The shifted label at slot i comes from (i + shift) modulo ring size. Each target contributes at most once per shift. Unknown strings contribute zero. [Shift counts](resultats/shifts.csv) include shift zero. Condition on the slot geometry, circular order and missing labels. Independent uniform shifts of each outer list give a product of 17,335,296,000 assignments. This is a discrete shift of label ranks, not a rigid rotation by equal angles between irregularly spaced figures.

Convolve the exact frequency vectors with integer arithmetic. A signal requires the inclusive upper tail ≤.01 and positive excess over expectation after omitting each numbered folio as a whole, separately for both editions. The observed tails are 13,767,732,000 and 12,618,183,600 out of the common denominator for ZL and IT respectively. Neither passes. Shared origins reflecting page layout could break the exchangeability assumption. The test would not distinguish copying from a system of related names in aligned positions. See [full distributions and omission checks](resultats/summary.json).

## Calibration and verification

Before comparison we checked 900 pairs against a dynamic programming distance, a known two-in-six example, ambiguity, angular ties, wraparound and a two-ring-pair enumeration with tail 1/36. Simulations retain the real panel vocabularies and missingness for the initial within-ring shuffles. For each edition run 500 trials per condition, using Python Random with seed 157001 plus 100 times the zero-based edition index plus the zero-based mode index in the table below. Reassign only legible slots. The candidate sources in each trial are drawn before implanting changes. Stochastic rounding per ring assigns equal marginal probability of one third among eligible targets. Copy with one substitution, insertion or deletion, omitting deletion for length one.

| Condition | ZL detections | IT detections |
|---|---:|---:|
| Independently shuffled rings | 1 | 2 |
| From previous slot within inner ring | 1 | 1 |
| Separate shuffles within four clock quadrants | 5 | 2 |
| Across rings from a nearest source | 500 | 500 |
| Across rings using a randomly perturbed target clock, ±15 minutes | 500 | 500 |

The gate requires ≥400/500 for the fourth row and ≤25/500 in each of the first three, in each edition. The last row checks sensitivity. A one-third transfer is implanted only among eligible targets. This control is not a claim of power for arbitrary damaged glyphs, for subtler modifications, or for intent. Missingness stays fixed during initial simulation, then moves with the outer words in the null rotations. [Calibration](resultats/calibration.json) · [All 5,000 trials](resultats/simulations.csv)

After observing the one fit, we inspected a [Yale detail](https://collections.library.yale.edu/iiif/2/1006204/1080,1260,960,1130/full/90/default.jpg) from Yale Beinecke MS 408, image 1006204, rotated 90° by the image server. The response SHA-256 was `873af27d9ed93f47be8c3f8790cb04bd165951bc5a04b5f5f7eb0334b0a5248b`. Prior annotation gives only six known features for the [inner figure](../../voynich_phase25/results/verification.json#L350-L363). We did not revise a reading, position or threshold after this inspection.

## Reproduction

Use a disposable checkout with CPython 3.14.6 for identical seeded outputs. No packages or network access are needed. Run from this directory with assertions enabled. `compare` consumes the archived or freshly generated calibration. The verifier checks stored bytes only.

```sh
python3 -B radial157.py examples
python3 -B radial157.py calibrate
python3 -B radial157.py compare
python3 -B ../../tools/verify_156_157.py 157
```

A successful replay certifies that the stored inputs lead to the stored tables in this implementation. It cannot certify the transcription of the original ink. Stop at the specified test.
