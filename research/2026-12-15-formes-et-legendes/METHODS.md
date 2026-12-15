# Study 156 · One-off forms in labels and paragraphs

[Report in French](RAPPORT.md) · [Fixed plan](PROTOCOLE.md) · [Program](check156.py) · [Result manifest](RESULTATS.csv)

**Scope.** This is an independent implementation of one comparison from Appendix E.3 of Paul Stark and Claude Opus 5.5, [*A copying procedure, unlikely a cipher*](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/paper/src/paper.md#L125-L137), followed by a new conditional comparison. The [README](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/README.md) identifies version 1.2. The [credit statement](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/LICENSE-TEXT.md) names version 1.1. The snapshot used throughout is `43e5e04d2db3498185b21b2667a50c82856d7b90`. Their text is CC BY 4.0. Transcriptions are credited to their original contributors at [voynich.nu](https://www.voynich.nu/) and in the [source files](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/data/transliterations/README.md). No external repository program was run or imported.

## Evidence sequence

1. The paper, the headline result and examples from the catalogue were known at the [plan](https://github.com/alxbouchard/voynich-research/commit/653e20cf23cdf9314407c764197fd05acf18b412). Both editions represent a manuscript previously studied throughout this project. There is no fresh blind sample.
2. The [first implementation](https://github.com/alxbouchard/voynich-research/commit/50c57738b1dc1a0270686148ac8db8a1f4f0444f) matched the catalogue and both marginal permutation results before failing on a non-numeric page name. The [fix](https://github.com/alxbouchard/voynich-research/commit/3864d9f5005be3fc2e94d68f716836f09138e453) and [note](LECTURE.md) cover the common omission block for the foldout. No local matched contrast had completed at that point. The missing IT panel was not imputed.
3. [Tables](https://github.com/alxbouchard/voynich-research/commit/04d04ee1cb3e6e960fe9d9e8049cc5c6fe83eb11) retain counts, classifications, controls and the full conditional law. Commit order records the workflow. It does not constitute an independent preregistration.

## Scope of the external audit

The [generator description](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/tools/generator/s6z/REFERENCE.md) reports 20.83 of 24 diagnostics in range on average for six split directions with five seeds each, passing five directions. The score was a development target. Splits reuse the same book. The [S6-Z evaluator](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/tools/generator/s6z/scorez.py#L9-L33) reads empirical 95th percentiles of random half differences. The [standalone profile scorer](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/tools/score_profile.py#L8-L20) uses two standard deviations. Substituting the latter would change the test. I could not recover the full recipe at the specified paths, including `work/s6t/s6ta.json` and the referenced per-direction S6Z parameter files such as `out/S6Z_reference/orig/best_B.json`. No claim is made that equivalent inputs could not be reconstructed.

The [paper](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/paper/src/paper.md#L125-L137) reports a 13.8% singleton rate, versus 7–9% generated, and 8.3% of those singletons one edit away from a recent token, versus 20–31% generated. Those figures were read, not reproduced. This catalogue pipeline gives 5,526/38,616 or 14.31% for ZL. Keep the two sets of figures separate until the denominator and filtering of the profile have been reconstructed. The [reported plant test](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/results/CONSOLIDATED_FINDINGS.md#L1171-L1186) and the comparison between pages in [Appendix E.3](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/paper/src/appendix.md#L757-L767) were not rerun either. The 249 tests, fitted model and claims about historical ciphers are outside this replication.

## Reconstructing C1

Use the [ZL](../../voynich_20261028/data/ZL3b-n.txt) and [IT](../../voynich_20261028/data/IT2a-n.txt) Latin-1 normalized IVTFF files. The local Git blobs match the external snapshot, `2a4533ab9bdfa85db9bad602d590978953055df1` and `4d6d3f2537b1f507a257529b49c94af7d6e03446`. SHA-256 is checked before parsing. Follow [oo.py](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/tools/tests/oneoffs/oo.py#L10-L70) for this corpus. Take the first reading of alternatives. Treat a drawing gap, periods, commas and white space as separators, remove comments and grouping braces, and retain full matches of `[a-z]+` with their ranks before filtering. The station is the locus class L, P, C or R. All four contribute to frequencies and local history.

A singleton appears exactly once in its edition. The common stock comprises forms with at least ten occurrences. For a singleton, the forward flag requires unit-cost Levenshtein distance ≥3 both to that stock and to the preceding 40 retained tokens on that panel, or all earlier tokens if fewer. Ties for nearest common type use decreasing frequency then order of first occurrence. We checked the ordered list of all 1,328 qualifying rows against eight catalogue fields including the closest common type. See the `catalogue` function for the schema.

[cluster.py](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/tools/tests/oneoffs/cluster.py#L10-L30) permutes the binary flag over all singletons within section × Currier class, optionally crossed with length clamped to [4,11]. Compare the L minus P fractions. Use NumPy default_rng seeds 0 and 1 respectively and 2,000 permutations per reference. Compare absolute deviations from the sampled null mean with ties included. The [raw tails](resultats/permutations.json) are 3/2,001 and 1/2,001. The paper labels the table Holm-corrected. The displayed values agree to rounding with the raw values here. We have not demonstrated how the adjusted family was formed. The reconstruction does not certify an adjusted p-value.

## Removing editorial order

For a panel of size N with K other tokens within two edits, average over a uniform target rank i starting at zero. Given i, the probability of finding no such token in the previous m = min(i,40) slots is C(N−1−K,m) / C(N−1,m). Assign zero if the common-stock filter fails. This gives the expected count under a uniform permutation without treating the manuscript as random. The backward flag instead uses up to 40 following tokens. The primary `panel` flag uses every other token on the panel in addition to the fixed common stock.

Make strata of exact retained length and panel with both L and P singletons. Given L label slots, P paragraph slots and K isolated items, there are C(L,j) C(P,K−j) assignments with j isolated labels. Convolve the integer counts across strata and divide by the product of C(L+P,K). The upper tail includes the observation. The law is exact under conditional exchangeability and factorization across strata. The drawing environment, word boundaries and line position need not satisfy this model in real text. This is a descriptive contrast under assumptions, not a probability of a language or a historical motive.

The pair score gives one point if only L is isolated, half for a tie and zero if only P is isolated, summed over all within-stratum L × P pairs and divided by their number. Pairs share tokens. Omit each numbered folio group in turn for this score only, keeping full-corpus classifications fixed. Omission is an influence check, not retraining. The pre-specified conditions are p ≤ .025, score ≥ .55 and every omission > .50, separately in both editions. Pool neither the p-values nor the observations.

For fixed-margin calibration, multiply each mass for j total isolated labels by θ raised to j and renormalize for θ in {1/4,1,2,4}. Power refers only to the count tail at .025. It is an upper bound on power for the compound rule. At θ=1 the rejection probabilities are .02293 and .02150, at θ=2 they are .78364 and .68951, at θ=4 they are .99977 and .99838. See [ZL law](resultats/ZL-law.csv) and [IT law](resultats/IT-law.csv). The control represents differential isolation, not named entities. Both observational comparisons pass, with 626/877 and 573/779 pairwise ties. Neither tells us what a label means.

## Reproduce

From this directory in a disposable checkout, use standard Python for the core analysis. The script overwrites the calculated files here. The optional permutation reconstruction additionally uses NumPy. Tested with CPython 3.14.6 and NumPy 2.4.6. Checks cover 3,844 binary-string pairs against dynamic programming, 135 window cases and a 120-allocation joint example.

```sh
python3 -B check156.py --checks-only
python3 -B check156.py
python3 -B ../../tools/verify_156_157.py 156
```

The standard run regenerates eight files. It leaves the ninth file, `permutations.json`, untouched. To regenerate all nine and compare against the external list, save the [raw CSV](https://raw.githubusercontent.com/MisterQokedy/project-voynich/43e5e04d2db3498185b21b2667a50c82856d7b90/data/oneoff_catalogue/free_oneoffs_catalogue.csv) as `catalogue.csv` with its original line endings in this disposable directory. SHA-256 must equal `f0daf239a877e169f5587c605d8703f3c7d1bf87ebe213f2f0c5313f5e3b956b`. No copy of that CSV is bundled.

```sh
python3 -B check156.py --catalogue catalogue.csv --permutations
python3 -B ../../tools/verify_156_157.py 156
```

The verifier checks archived bytes. Comparison to the external catalogue requires the explicit option. ZL and IT form a sensitivity check on the same material. No classifier of semantic content was trained or evaluated.
