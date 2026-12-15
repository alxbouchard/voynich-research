# Study 145 · Two competing expansions and a held-spelling check

## Question and status

[Davis, 2022, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7) suggests expanding simple EVA p and f as ke and te. The [locked study plan](PROTOCOLE.md) describes a predictive test of two pairs of rules. The medieval calibration failed both pairs. **No mapping was scored or selected on Voynich queries.** The labels and the frequency exceptions are a descriptive concordance. No inference was made from their presence or absence.

## Controls and interpretation

The reference contains a set of complete letter-only source spellings. Each query with exactly one target mark is split into left and right contexts, retaining even an empty half. A unique reference completion votes for the mark it predicts. Two matches and zero matches both mean abstention. A match in the source is not evidence that a historical scribe actually used an expanded spelling of that query. Documents, hands and contexts can overlap.

Define the prediction y as +1 for A, −1 for B and 0 for abstention. The statistic is half the difference of mean y between the true A and B spellings. Conditional on the overall predictions and group sizes it increases strictly with the sum of y in A. The exact one-sided tail sums over allocations of positive, negative and blank predictions to A, weighting them by products of binomial coefficients, divided by the number of subsets of size A. This calculation assumes label exchangeability. It is a diagnostic for the controls. Variant spellings and shared texts can violate it. The separately planned adjustments for two families, direction selection and stratification in the application were never reached.

[Algorithm check](decisions145.py) compares exact tails with 6,750 small exhaustive cases. Four synthetic vocabularies include a distractor expansion across 300 additional strings each. Per pair there are 100 unambiguous ordinary queries, 20 dual matches, 40 non-matches and 20 queries sharing ten masked shells across opposing labels. Those ten pairs have the same unique A reference, so the fixed rule necessarily misses ten B cases. Each test recovers 110 of 120 calls out of 180 spellings. The 1,000 shuffled controls keep the prediction vector fixed. Five reach the probability threshold alone and zero reach all surface thresholds. These tests check the algorithm under manufactured conditions.

## Historical sample and rights

Michael Schonhardt (data curator), [bdd-abbreviations-augmented v1, 4 August 2025](https://doi.org/10.5281/zenodo.16735498), Burchards Dekret Digital. The data provider describes five manuscripts of the eleventh-century Latin canon-law work. See also [the preparation code documentation](https://github.com/michaelscho/Abbreviationes) for overlapping windows and augmentation. That code was consulted, not run. Download [train.tsv](https://zenodo.org/records/16735498/files/train.tsv?download=1) separately. This file has 79,075,481 bytes and SHA-256 `a613542e57c07825d0a8e5579fdfe0b12908590d995d31e079294dd1b29f85a1`. The original and these transformed Latin data (normalization, short examples, indices, hashes and statistics in `latin_*.csv` and `overlap.csv`) are credited and shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No original corpus is bundled.

[Queries](marks145.py) use the abbreviated column only. The code separates TSV bytes and leaves the editorial target undecoded on this path. Lowercase, split on whitespace and trim the punctuation list specified in the script from the two ends. Only words in `a-zęæ` enter the reference. A short spelling has one of U+A751, U+A753, U+1DD2 or U+F1C2 and at least one other character, all others from that alphabet. The labels `prefix` and `ending` refer to expansion pairs only. No location in the word is imposed. All spellings seen in data rows 1–16,000 are ineligible as queries. This exploratory prefix helped select the markers, and the source-side counts were known. The later set is new in spellings only, with no claim of held-out pages. The same reference is used for both labels.

The [calls](resultats/latin_calls.csv) are pinned by SHA-256 in [the check against editorial answers](answers145.py). Rows are counted from one after the header. A spelling is confirmed if every distinct target seen in equal-token-count alignments gives exactly the predicted mechanical expansion and at least one such alignment exists. Equal counts can still conceal bad alignment. An undecidable case remains in the mark denominator. Targets were never used to fill the vocabulary. No editing of the Latin expansions or repeated sampling followed the failure.

## Separate concordance

[Two IVTFF transcriptions](../../voynich_20261028/data/) stored in the project, Zandbergen–Landini 3b and Takahashi IT 2a, are checked by digest. [The script](audit145.py) strips inline editorial comments, scans P0 line strings for the adjacent literal characters and retains other punctuation and delimiters. It does not infer word boundaries, collapse benches, count separate forms under expanded readings or resolve ambiguous letters. A supplementary pass enumerates alternatives in square brackets, reporting additional affected loci by pair without counting possible paths as observations. It adds two previously unseen locations. Examples outside this search are listed separately in [the photo register](PHOTOS.md). A test covers adjacent signs, commas, comments, gaps, alternatives and crossed forms.

[Regions](regions.csv) give upper-left x, y, width and height in original pixels at [Yale, Beinecke, MS 408](https://collections.library.yale.edu/catalog/2002046). See [page inventory](../2026-12-15-encre-seule/inventory.csv) for full downloads. All sixteen regions were examined with both readings known. Ryan Allen, [Voynich glyph map, ryanallen.com/voynich](https://ryanallen.com/voynich/glyph-map.html), snapshot of 22 November 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), aided location for some words. Regions were recentered and enlarged for context. [Full tracing credits](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). No scans are redistributed.

## Reproduction

Python 3.14.6 standard library here. From a clean copy of this directory within the project, with assertions enabled, use the following commands. For the external picture checks set `YALE` to a directory of the 12 full JPEGs named `<oid>.jpg`. The wide scan 1006203 may alternatively reside under `CAL105`. With `YALE` unset the table uses the pinned inventory only.

```sh
export BDD145=/path/to/train.tsv
python3 -B decisions145.py
python3 -B marks145.py
python3 -B answers145.py
python3 -B audit145.py
python3 -B verify145.py
```

The last command alone works offline on the published files. It verifies integrity. It does not reproduce the human act of looking at an image.
