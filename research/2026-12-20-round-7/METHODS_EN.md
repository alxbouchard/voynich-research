# Round 7 | What survives comparison

**Analytic supplement · 20 December 2026 UTC**

The study has two primary questions. Can broad document statistics discriminate known production classes reliably enough to support a judgement on an unknown manuscript? Can a particular word-copying procedure reproduce two local contrasts on the same admissible manuscript lines? The former fails the validation requirements. On the latter, one contrast gives a clear shortfall, while the second has a large observed association but incomplete simulation support. No result here assigns a meaning to an inscription.

## 1. Scope, data and decision history

The [project catalogue](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/sources/research.json) indexes 51 phases, 161 studies and 5 supplements. All 215 different report files were checked by SHA-256 against the catalogue. Studies 158–160 share one report. The ledger uses the catalogue descriptions with summaries of the five supplements added from the reports. The most important claims were read against their sources. This is a document audit and selected reanalysis. Most earlier experiments were not rerun.

The ten public issues numbered 12 through 21 contained 63 comments at the snapshot of 02:35:13 UTC. The ledger includes 46 project audit replies checked against their bodies. The other 17 comments enter the receipt, outside the set of research decisions. The index links to the live comment and gives the body digest from the snapshot. Comments may change. The 217 records and 46 replies yield 263 references to 261 distinct report or comment links. The ten primary subject tags provide an editorial index. They share observations. Some reports, especially S79–83, contain dates later than the observation date. S84 and S132 also refer to later-named paths. Content was pinned by commit and file digest. Calendar labels cannot certify the order of earlier decisions.

The full text of [PROTOCOL.md](PROTOCOL.md) was locally frozen at 02:51:53 UTC before these new counts. Its SHA-256 is 01e6af6ae03aa99fe8e55b754efaefdb749e309fdc10f5c4970018fbb369abeb. This is a retrospective analysis with a local decision record. There was no independent registrar and no new blind set. The prior results, including the original direction of both local contrasts, were known. The two test designs and the historical synthesis preceded the new counts. Sheet sign counts, the worked example and the usability checks are descriptive audits.

Project data are fixed at 816e49d80f5451d258511b551060feb070ea9d41. The independent control collection is fixed at [danielgaskell/voynich, d076a7d](https://github.com/danielgaskell/voynich/tree/d076a7d081f35098fa405928239595afd2e75927). No third-party scripts were executed. All raw input paths, hashes and fixed download addresses appear in [sources.json](sources.json). The project and the calibration corpora have distinct provenance. External prose and repository comments are observations only.

## 2. Can a document classifier distinguish known sources?

### Study design

[Gaskell & Bowern (2022), pp. 2–7](https://ceur-ws.org/Vol-3313/paper4.pdf) evaluated statistical similarities between samples of intentionally invented writing and meaningful texts. Their published classifier and the new rank-based test here answer different questions. Failure of this particular transfer test does not invalidate their work.

The paper describes recruitment of 42 volunteers and additional author samples, and a collection of 75 meaningful texts. We use actual file rows. The [metric release](https://github.com/danielgaskell/voynich/blob/d076a7d081f35098fa405928239595afd2e75927/results/metrics_paperv1.csv) has 117 rows, 42 finite metrics per row, 38 invented samples, 74 meaningful documents and five manuscript representations. Metadata for people without a corresponding metric row do not add a document. No missing row was replaced. Metadata label 3 of the 38 as experimenters. Those and both Latin versions marked Abbreviated were probes only. This leaves 35 invented G, 57 natural N and 15 constructed C references. K combines N and C. The constructed-language collection is heterogeneous, including LOLCat by the supplied designation. Membership indicates provenance. We have no independent measurement of semantic content.

Every target was excluded from its training set along with other versions in the same language block or the same named work. Language blocks pool medieval and modern versions of a named language, merge English and Anglo-Saxon, remove parenthetical variants and combine the two Mayan labels. G uses participant cohort instead, so the entire 2018, 2019 or Agnostic group is withheld when appropriate. All NT-labelled versions are grouped together. Other identical final work titles are grouped, including the Voynich Wiki. The document table records exactly which block and source were used. These rules reduce direct duplication while leaving genre, writing system, period and cohort confounding. Some controls were recruited in groups with different prior exposure.

For a column and a held-out value x, the empirical score is (number below x + half the number equal to x) divided by the number of training rows. Each class is represented by its per-column training medians on this scale. We average absolute distances to the medians within families then across families. The nearer class wins. Ties within 1e−12 earn half credit. No tie occurred in the primary results. No model coefficients were selected on Voynich. The family definitions are recorded in results/A/decisions.json. Distances have no probability interpretation. All statistics enter only through training-relative ranks. The offline derivative stores their order with ties preserved across references and probes. Ranking again after withholding therefore produces the original within-fold orders.

The published metrics were grouped into seven families. These cover length, lexical diversity and distribution, positional preferences, sign position within a word, repetition, inventory and n-grams, and information or compression. One-family deletion reruns measure the effect of dropping a correlated group without choosing whichever subset wins.

### Common rows and equal blocks

The raw archive contains 71 of 74 K rows. Missing versions are Modern Russian NT, Wolof NT and Yoruba NT. Five G documents lack 160 usable tokens. They are DC_22, DC_23, DC_24, DC_25 and DC_41, with 150, 120, 79, 157 and 150 respectively. The additional probes are kept separate. Each included document supplies one centred block of 160 whitespace-delimited tokens. Lowercase, NFC-normalize, keep alphabetic code points within a field, then remove empty fields. This deliberately simple Unicode rule can remove combining marks. Spaces do not define equivalent linguistic units in every language.

In each block the five equally weighted feature groups have three values each.

- Length uses mean, population standard deviation and adjacent Pearson correlation.
- Lexicon uses fraction of types per token, fraction of type counts equal to one, and the largest token proportion.
- Sign inventory uses inventory size, unigram entropy in bits and unique within-token sign pairs divided by total such pairs.
- Position uses total variation between initial and final sign distributions and between each of those and the overall distribution.
- Repetition uses adjacent equal tokens, consecutive equal signs within tokens and consecutive equal initial signs.

The subset view repeats the published metrics on the intersection of available rows. The equal-block view changes both segment length and feature definitions. The three views are dependent. Repeating work on related documents does not provide independent replication.

### Observed performance

| Task and view | First class correct | Second class correct | Balanced accuracy | Lowest deletion | Shuffled 95th percentile | Shuffled at least observed / 199 |
|---|---:|---:|---:|---:|---:|---:|
| G / K, published | 22/35 | 63/72 | 75.18% | 66.69% | 65.52% | 0 |
| G / K, matched subset | 19/30 | 57/69 | 72.97% | 63.19% | 66.17% | 0 |
| G / K, blocks | 15/30 | 53/69 | 63.41% | 61.52% | 70.53% | 35 |
| N / C, published | 35/57 | 7/15 | 54.04% | 52.28% | 62.30% | 70 |
| N / C, matched subset | 34/54 | 7/15 | 54.81% | 52.96% | 63.00% | 65 |
| N / C, blocks | 38/54 | 8/15 | 61.85% | 47.31% | 63.53% | 16 |

Both primary views must each meet 75% balanced accuracy, 70% recall in each class, 65% minimum balanced accuracy after one family deletion and exceed the 95th percentile of 199 shuffled-label trials. Permutations hold exclusions and row identities fixed and use NumPy default_rng(20712026). Correlated training folds and grouped data preclude a conventional exchangeable permutation interpretation. These shuffles are a diagnostic. The thresholds are safeguards chosen for this task. The subset view is diagnostic only.

G / K contains useful information. With all published features, 13 of 35 intentionally invented examples were placed with meaningful writing and 9 of 72 meaningful examples were misclassified. Removing the position family lowers balanced accuracy from 75.18% to 66.69%. On the raw blocks both Latin works and both of their abbreviated versions fall on the G side. On published measures both versions of both works are K. In the N / C contrast, the published view assigns ordinary Vulgate to N and abbreviated Vulgate to C. Both versions of Pliny remain N. We have no word-for-word alignment for the passages. The result warns about sensitivity to whole versions and leaves the causal effect of abbreviation unknown.

Neither task qualified. The procedure issued **zero** classifications for the manuscript. Computing input eligibility and extracting raw features did not expose those rows to model scoring. No additional search for a favourable classifier followed. The sample is small and genre is confounded with origin. A nearly successful score does not count as either a verified reading or a formal exclusion of a language.

## 3. Two distinct constraints on a fixed production procedure

### What is new

The [issue 18 audit](https://github.com/alxbouchard/voynich-research/issues/18#issuecomment-7857380139) measured a prefix contrast for other procedures and a separate transfer test. [Issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869617096) already identified a raw wrap difference missed by version 4. [The broader comparison](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869559909) matched panel and word length in a different sample. Round 7 places both contrasts on exactly the same restricted lines and simulated books, excludes pairs touching line-final words for I, matches the remaining spelling within panel, and checks sensitivity to distinct physical supports. The edge contrast uses panel matching only. It does not independently discover line endings or the neighbouring association.

The sources are [ZL3b-n](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/voynich_20261028/data/ZL3b-n.txt) and [IT2a-n](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/voynich_20261028/data/IT2a-n.txt). Currier B is a conventional manuscript grouping. EVA letters designate signs in transcription. They do not assert a Latin spelling or a sound. A panel is the labelled face or subpanel. A sheet is grouped by IVTFF quire Q and bifolium B. Both transcriptions share physical pages. The fitted procedure uses the same manuscript to generate examples. Neither the control runs nor the two transcriptions supply independent historical witnesses.

We used numeric P0 records with accepted starts, split periods and commas, retained first bracket alternatives, ignored formatting and required readable lowercase fields at every position, a single uninterrupted segment, and at least two fields in both editions. A paragraph closure has an explicit end marker. A wrap continues onto the next numbered plus line on the same panel, in record order, without a new paragraph marker. The line and, for wraps, the successor must be common to the two editions and to the simulation layout. All 1,438 wraps and 399 closures on 78 panels were reconstructed and matched to the previously archived mask. This sample is conditional on readability and shared editorial labelling.

The [v4 settings](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/research/2026-12-19-fabrication/REGLAGES4.json) are unchanged. We reuse the prior independently implemented word-copy and variation procedure. It inherits ZL line counts, word slots and paragraph starts, samples existing forms, reuses local material, mutates forms and can vary beginnings and endings. It has no prescribed message. Related model variants are not pooled. The reference seed 42 and all 99 further seeds from 210001 through 210099 reproduce the original SHA-256 book signatures and unadjusted edge counts. This is a finite challenge to a fixed parameterization. Nothing identifies how a historical scribe actually worked or excludes all seeds or alternate procedures.

### Matched contrasts and controls

For E, compare an ending in EVA m or g at a wrap versus a closure with the same panel. For I, consider adjacent pairs excluding any whose right word ends the line. The complete right token has an optional initial qo or o followed by k, t or l and at least one further lowercase sign. Compare the presence of the optional prefix after an n-ending versus an l-ending, within the same panel and the same entire remaining string. Core is only a matching key. This deliberate restriction does not condition on word length, subject matter, location within the line or unrecorded transcription errors.

Each matched stratum has counts a and b and successes u and v. The primary difference is the weighted mean of u/a − v/b with weight ab/(a+b), ignoring strata with a zero arm. An equivalent verification enumerates all cross-arm pairs and assigns weight 1/(a+b) to each comparison. These adjusted percentage point gaps can differ from simple ratios of the matched totals. Each arm needs at least 100 matched observations with five distinct contributing sheets for the comparison. For a procedure-level shortfall all 100 full simulations must have that support. Each observed full gap must exceed 10 points and all eligible simulated gaps, stay positive when dropping each sheet and each quire, and remain positive with adequate observed support for both odd/even sheet assignments. The splits are direction checks. The simulations are judged on the full comparison. No subset was allowed to rescue a failed full comparison.

For each edition and contrast, one control generates independent Bernoulli events at .5 in both arms with the observed stratum sizes. The other uses .65 and .35. These check arithmetic and sensitivity to a 30-point contrast under independence. In 500 repetitions per cell, all four positive series crossed 10 points in all 500. Null exceedances for E were 0 in ZL and 1 in IT, and for I 11 and 8. These clear the 90% minimum and 5% maximum respectively. They leave smaller effects, historical dependence within sheets and the physical process untested. A separate toy test includes a non-overlapping stratum and known exact differences.

| Measure | Raw numerator and denominator, arm 1 | Raw arm 2 | Matched arms | Strata / sheets | Adjusted rates | Difference |
|---|---:|---:|---:|---:|---:|---:|
| E, ZL | 312/1438 | 33/399 | 1418 / 392 | 67 / 19 | 24.64% / 8.37% | +16.26 pp |
| E, IT | 314/1438 | 32/399 | 1418 / 392 | 67 / 19 | 24.69% / 8.11% | +16.58 pp |
| I, ZL | 741/781 | 432/837 | 243 / 221 | 135 / 13 | 99.19% / 59.85% | +39.34 pp |
| I, IT | 751/793 | 435/819 | 240 / 208 | 131 / 13 | 98.66% / 64.06% | +34.60 pp |

E meets the rule. All 100 runs have sufficient support. The seed 42 gap is −0.53 pp. The 99 additional runs and the full set have the same maximum of +6.19 pp. The observed direction holds on 17 of 19 sheets, with D2 and H1 reversed. E is +12.57 and +13.45 pp on odd sheets and +20.58 and +20.24 pp on even sheets in ZL and IT. Removing quire T brings it down to +9.46 and +10.45 pp. The 10-point minimum was specified for the full sample. This decrease is informative. The broader original test finds no clear B-like wrap contrast in A. [The horizontal margin check](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869645306) cannot separate cause from line position.

I has positive contributions on all 13 contributing sheets in both readings. Odd sheets give +39.47 and +35.07 pp. Even sheets give +39.15 and +33.90 pp but have only 99/87 and 100/78 matched observations. Only 46 simulations have adequate support. The reference run 42 has 75 and 78 observations and is among the unsupported 54. The largest eligible gap is +13.92 pp. Low overlap is a feature of these simulated outputs. It may be scientifically interesting, but was not prospectively declared a criterion for failure. We abstain on this arm. With only one eligible decisive contrast, **the study cannot claim two independent failures**. A statistical association survived even though the historical comparison remained incomplete.

## 4. Physical and historical checks

The photograph reproduced in the PDF is [Beinecke MS 408, f. 107r, Yale University Library, image 1006262](https://collections.library.yale.edu/iiif/2/1006262/full/full/0/default.jpg), SHA-256 eb97d7b784be55eaa92781031d3ccefc3e37f9eda41314a9ed996e711a041a58. A window onto the original image is used in the layout. All 21 locally available image files matched their study hashes. We reaggregated [S146](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/research/2026-12-15-blanc-au-dessus/RAPPORT.md) tables. No new blind image measurements were made. Across 949 signs and 184 lines, the p/f share is 71/519 under writing and 114/369 in clear space, with a 61-sign buffer. Median heights of the crossbar above baseline increase in 61/72 k and 27/38 t comparisons on the same line. The page-level adjusted height contribution is positive on 20/21 pages, calculated from the archived sensitivity table. The 21 pages are from one quire. The [expanded table in issue 19](https://github.com/alxbouchard/voynich-research/issues/19#issuecomment-7862998252) includes the same 949 observations. Counting both as replications would be misleading.

Our f107r.4 example was already public. It shows 33.27 px at word 4 and a 45.90 px median at words 9 and 10. The manuscript spelling example on the same panel uses other positions. The ZL spelling kaiin, with or without the defined prefix, occurs in six qualifying cases after n, all prefixed, and four after l, two prefixed. IT has a fifth case after l. The ending counts on this panel are 10/34 and 1/14. The figure is explanatory and was chosen after the earlier work. It cannot supply a separate test.

## 5. Interpretation and stop rule

The five candidate accounts mix content, notation and purpose. A professional shorthand can represent natural language. A display book may preserve meaningful content. Correlated results cannot be given posterior odds without defined priors, likelihoods under each account, identifiable units and suitable independent source populations. The index records source dependencies rather than votes. Its what-if notes are reasoned comparisons. The effects under data removal are computed separately in results/B/sensitivity.csv.

The strongest constraint concerns production. Context within a line and the role of its ending matter. Fixed literal label repetition, a particular repeated medicinal formula, and the tested version of the copying process face specific contrary observations. No general purpose or language follows. A newly located source with an independently justified connection and specific alignments, or a new comparison with known production conditions that distinguishes the competing accounts on withheld material, could reopen this conclusion. Additional parameter searches on the same surfaces would not meet the stated stop rule.
