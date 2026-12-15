# Audit of the proposed lossy generator · Study 132

[Showerhead, source and paper, revision b07cd8d](https://github.com/dapmeupfam/voynich-lossy-generator/tree/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b). The author describes AI-assisted botanical annotations and an academic-use release. This study imports the pinned parser and other specified functions locally. It does not redistribute the upstream code, full annotations, synthetic corpus or full diplomatic transcription. The attached measurements and independent image readings document the audit. No endorsement by the author is implied.

## Reproduction

Use a clean copy of the upstream checkout at the revision above. Put its absolute directory in the environment variable `LG`, not a scripts subdirectory. Python 3.14.6 and NumPy 2.4.6 were used. All numerical work can be replayed from the study directory. The script reads its own deposited AI votes. Optional reading-sheet construction is separate. The [pinned blob ids](pinned132.json) include the exact IT and ZL bytes also present under `voynich_phase14/data` in our repository. The E-series test script is separately pinned in [series132.py](series132.py). Use the input files with their original bytes. Check source before running any third-party scripts.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B power132.py
python3 -B roots132.py
python3 -B masked132.py control
python3 -B masked132.py test
python3 -B reparse132.py
python3 -B series132.py control
python3 -B series132.py test
python3 -B middle132.py control
python3 -B middle132.py test
python3 -B verify132.py
```

For the direct upstream replication, we used a separate writable copy of the relevant source files and data with the published `analysis/slot4_decomposition.json` and `analysis/slot_fragments.json`. The following scripts write there. Keep the original comparisons separately. The working set included the five annotation files. The independent analyses above require neither a working copy of the large row JSON file nor the reports regenerated here.

```sh
python3 -B scripts/phase2_replication.py
python3 -B scripts/phase4_2_ablation.py
python3 -B scripts/row_clustering.py
python3 -B scripts/synthetic_generator.py
python3 -B scripts/eseries_test.py
```

| Result compared to the pinned release | Reproduction |
|---|---|
| [Phase 2 extended](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase2_replication_findings.md) | SHA-256 `c15017a61c220dcb6ce0e6b4f2260daf2e0e5d6b25cc74900c38d481a6f0ed11` |
| [Phase 4.2](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase4_2_findings.md) | SHA-256 `fa50b79878653bf2adc9742d1867003f4ff7d104bd191474b7aed71ab7dd885d` |
| [E-series v2](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/eseries_findings_v2.md) | SHA-256 `f60ddb159c0dc2b536517eb73d7c5f8200181270a64b6fbd62caf53cc6c644cb`. Output filename lacks `_v2`. |
| Generated row clusters | Git blob `90125db4716eb3675a867621718c73a5413b570e` |
| [Phase 4.1 v2](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase4_1_findings_v2.md) | First 72 lines including numerical tables SHA-256 `d705aa5091bcd9f9aed8ed209adf5365d90d4315dc01ace41d47fd55581998aa`. The final interpretation is different. Neither simulator contains the observed value in its seven reported central 95% simulated intervals. These are model checks at fitted parameters. Vocabulary and type/token ratio duplicate information at fixed length. |

## What was known

The pilot, combined sample, family frequencies, scripts, example images, corpus metadata and third-party test statistics were available before the [extension protocol](PROTOCOLE.md). The two image readers did not see the scores. We recorded [the masked-ending test](PREDICTION.md) separately, then [surface checks](RELECTURE.md) **after** the ending scores. [Family correction](SERIES.md) followed direct replication including the published count. [The middle test](MILIEU.md) followed the other results, in knowledge of earlier publications about dependencies. These local commits precede the corresponding measurements as documented. They were published as one batch. The source manuscript, pages and language classes are familiar to the project.

## Botanical classification and controls

The third-party [annotations](https://github.com/dapmeupfam/voynich-lossy-generator/tree/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis) comprise 40 distinct pilot pages and 80 disjoint additions. [The earlier study](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase2_findings_revised.md) already discusses lobed leaves and bulbous roots. Its reported 0.0064 exceeds 0.05/12. The combined result on 120 is not an independent replication, even if its best unadjusted p falls below 0.05/15. All 120 are labeled H. Nine additional H panels in ZL are outside the annotated sample (f90r1, f90r2, f90v1, f90v2, f94v, f95r1, f95r2, f95v1 and f95v2). Multiple panels can share one scan. We checked all 120 chosen identifiers against the [Yale inventory](../2026-12-15-encre-seule/inventory.csv) and verified the image hashes. This does not certify what the original annotator saw.

The bottom 54% of the page is sampled in [review132.cpp](review132.cpp) with all registered word boxes obscured. Some writing is outside those automatic boxes. Each reader saw ten arrays of twelve crops in an independent hashed order, with no folio identifiers. The supplied [votes and criterion](lecteurs.json) are observations, not deterministic outputs. B indicates at least one discernible bulb-like swelling wider than its attachment. N indicates a base without such a swelling, A an absent base, ? uncertainty. A stricter botanical definition could yield different results. The two readers share a model family and are not independent expert validators. We use consensus B/N and retain missingness. The [case table](resultats/pages.csv) gives order and coordinates for each reader. The term `blind` in the result files applies to the readers' access to prior codes and text measures only.

To inspect the sheets locally, put the 120 full JPEGs from the [inventory](../2026-12-15-encre-seule/inventory.csv) into `YALE` under their numeric names. Set `PAN` to an empty directory for plans and sheets. This example uses a Homebrew prefix and zsh or bash.

```sh
python3 -B sheets132.py
J=/opt/homebrew/opt/jpeg-turbo
c++ -O2 -std=c++17 -I"$J/include" -L"$J/lib" review132.cpp -ljpeg -o "$PAN/review"
for i in i j; do
 "$PAN/review" "$PAN/$i" < "$PAN/$i.txt"
 for n in {1..10};do cjpeg -quality 93 -outfile "$PAN/$i/$n.jpg" "$PAN/$i/$n.ppm";done
done
```

The Beinecke Rare Book and Manuscript Library, Yale University, MS 408 supplied the source scans. The word masks are bounding boxes from Ryan Allen, *Voynich glyph map*, ryanallen.com/voynich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The snapshot credits nablator, christopear, Shlomo1, EMZS and powder9. [Provenance and local adaptation](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). Grey boxes can occlude details or signal text density.

In [roots132.py](roots132.py) the unit is the original page panel and its fraction of words parsed with empty S1 and `ch` in S2. The other counting rule checks leading `ch` among strings matching `[a-z]+` **after** the upstream parser, which strips some bracketing including braces. This is not a strictly uncertainty-free diplomatic edition. The population for the masked-ending test below is more conservative. ZL is a sensitivity check on the same underlying text. Unadjusted means in the CSV include all eligible pages. Adjusted coefficients use only strata with both labels.

For a binary feature x and page rate y, within each stratum subtract its mean from x. The adjusted effect is the sum of products of centered x and y divided by the sum of squared centered x, weighting each stratum by n1 n0/n. Block uses page hand and Currier, quire additionally conditions on quire. Each test uses the observed arrangement plus 49,999 permutations of x within strata. Monte Carlo differences between redundant checks arise from different seeds. For the sign sensitivity, center y within each stratum, sum the score contributions over Q and B together and use one independent random sign per such sheet, in the predicted negative direction. Leave-one-sheet-out estimates re-fit centering. This is not a randomized experiment. Shared writing, related drawings, and pages within sheets can violate exchangeability. Unknown hands and varieties retain their own codes.

The positive controls in [power132.py](power132.py) keep real denominators, use beta distributions with precision 80 around baseline .18 for 1A and .10 elsewhere, shifting centers by half the inserted contrast each way. A binomial count is then drawn per page. The same 9,999 randomizations plus identity are reused across 1,000 data sets per scenario. These are sensitivities under chosen artificial conditions. Later checks on the subset originally marked as root visible, the exact same 97 pages, the 42 additional faces without pilot folio overlap, matched counts of at least 20, and A1 alone are exploratory. The 0.003 in the original combined page test and the zero exceedances in the generator experiment answer different questions. See [Phipson and Smyth](https://doi.org/10.2202/1544-6115.1585) for Monte Carlo tail resolution.

## Structural predictions

[masked132.py](masked132.py) uses the repository's strict P0 [parser](../2026-12-12-initiales-masquees/src/corpus.py) with uncertain fields kept in place and excluded. A and B are treated separately. Presence of the complete five-slot analysis is a selection criterion. The endpoint is a **parsed slot**, possibly empty. The procedure cannot be used to decode free strings without already knowing their segmentation. Compute out-of-sheet conditional probabilities for S5. The prior uses ten uniform pseudo-observations over the experiment-wide support. The hierarchy uses weight ten at every additional context, S3 above the prior, S2 and S3 or S1 through S3 above S3. Compare the log base 2 probability of the observed outcome. On quadruplets absent in training the row-to-pair probability ratio is exactly 10/(n+10), where n counts training triples with that context. A nonpositive log gain there is forced. The 99,999 random signs plus identity are a stability diagnostic since training sets overlap. The use of three induction criteria and the threshold are documented in [the plan](PREDICTION.md).

The literal output enumeration in [reparse132.py](reparse132.py) includes the replacement of an empty string by `d`, all positive-mass rows and the Cartesian product of the actual middle inventories. Distinguish unique output support from latent paths. The unsupported list is a conservative subset of out-of-support entries which fail even the initial regex in both strict P0 editions at equal position and field count. In 40 new paired trials of size 37,886, S4 is sampled once for all three alternatives, using the same three empirical marginals. We use the author's conditional Jensen–Shannon function after concatenation and parsing. The separate local controls use whole S4 within each sheet, replacing the full quadruple or separately sampling its two parts with replacement. Reported positive counts in `surface_synthesis.csv` refer to the three magnitude and consistency checks, not the sign-test threshold.

The [middle contrast](middle132.py) enumerates actual paths before deduplication. Condition on both margins within (page, o/qo, k/t). If k of n items are doubled and d end in dy, the null weights of j doubled forms ending in dy are proportional to C(k,j) C(n−k,d−j). Multiply by t to the power j for odds ratio t. Convolve all integer-support laws, invert the mean and the two tails at .005. Calibration draws from that joint distribution conditional on the margins. The central two-sided tail is twice the smaller tail, capped at one. Intervals presume conditional exchangeability, unlikely to be exact. A change in spelling, width, length or positional choice could also affect the contrast. No phonetic value follows.

## Page selection in the e-family test

[series132.py](series132.py) imports the original decomposition. It replays exactly the 1,000 weighted draws without replacement per family with seed 42, preserving the number of occupied pages for each member. Let U be the union of observed pages for that family. Observed overlaps outside U are zero by construction. Compare the same simulated overlaps on U and on all 225 pages. Every individual simulated restricted count is bounded by its unrestricted counterpart. We verify the original 72 nominal positives. Sampling for the higher-resolution comparison uses independent exponential clocks with rate proportional to page size, retaining the first k without replacement. This is the same successive weighted choice law. The matched version preserves the count for each word within section, hand and Currier class. Zero-overlap strata still count as zero. For `e_ee` only those two members count, with a separate family of hypotheses.

The `above_*` columns include ties. Selected/all use 1,000 draws, restricted/whole 19,999, matched/e_ee 9,999. The added observed rank prevents a zero p. Holm correction on 97 hypotheses cannot reject even one at 1,000 draws, so use the longer run for that purpose. Calibration keeps the page sizes but supplies anonymous known independent or overlapping sets, not a universal test of all word generators. For the order diagnostic the sign test reverses every within-page comparison together on a sheet. The reported rank difference is (ascending−descending)/(ascending+descending), excluding ties as in the original. The order can still reflect physical layout, and a failure of the weighted independent-page model alone would not show a coded quantity.

[French report](RAPPORT.md) · [Outputs and digests](RESULTATS.csv)
