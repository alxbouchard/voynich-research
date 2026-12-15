# Study 141 · Testing whether a recurring final form marks a paragraph

The trigger was a proposed Oxford comparison without a shelfmark, and a report of seven matching endings and zero repeated pairs on 261 paragraphs. The raw counts and the candidate `chedy` were already known before [the protocol](PROTOCOLE.md) at `927f3c1`. No Oxford text was used for calibration. The Durham and Cambridge references in the report only illustrate why marginal and text-final annotations must be distinguished.

### Run offline

Python 3.14.6 with assertions and the standard library suffices. Run from here in a scratch checkout. The first three commands rewrite the tables. The last one checks their hashes.

```sh
python3 -B recettes141.py
python3 -B lecture141.py fit
python3 -B lecture141.py test
python3 -B verify141.py
```

The [earlier inventory](../2026-11-18-paires-ingredients/notices/paragraphes.json) lists all 289 IT and 285 ZL paragraphs for the T/S selection. The first program independently rebuilds them from the [source files](../../voynich_20261028/data) using the explicit opening and closing markers, checks every list, then takes the 261 ordered matches. The full IVTFF location including its locator and subtype must agree. Keep the last position even if invalid. Parse character fields with the [pinned routines](../2026-12-12-initiales-masquees/src/corpus.py). Use either a missing reading for a field with a comma, a join, or a split, retaining uncertainties in all other signs. Both means exact group agreement at each specified position. Missing cells never count as readings. A final pair can cross a line break in the main count. The `within` variant excludes a wrap and an intervening illustration gap. The hand on f115r changes according to the inline markers in both editions. Full positional output uses 1-based source line numbers.

### Conditional diversity calculation

Keep each penultimate token and reassign the last tokens without replacement among readable pairs in the same face (secondary check across all faces). For two equal penultimate tokens in one block, the probability of equal last tokens is the number of unordered pairs of equal last tokens divided by all unordered pairs in that block. Between blocks it is the dot product of their empirical final-token distributions. Sum across the eligible position pairs. Verify these rational expectations by exhaustive permutations of 200 small cases with and without blocking. Report 20,000 draws per condition, seed 141041. The expected count is exact. The zero proportion is simulated. Exchangeability is a counterfactual about the two marginal lists. Real syntax, layout and correlations are not preserved.

### Marker diagnostics and stop

Require readable final tokens on the last and penultimate lines within a paragraph. For comparison with the immediately preceding contrast, require the third last line to be readable too. Observed endings are IT, ZL and a consensus view of a single book. Bifolia T2, T3, T4 and T6 form the discovery group, T1 and T5 form the diagnostic transfer group. This is an old split, with no untouched manuscript units claimed. The selected feature maximizes the net count on the final line over the preceding line. Prefer a whole token in ties, then a longer feature, then lexical order. Use the [fixed choice](resultats/choix.csv) committed at `936c46f` before producing [transfer contrasts](resultats/contrastes.csv).

The controls shuffle the two or three line endings within their own paragraph, then plant three-character strings sampled from a fixed EVA subset. For each bifolio they affect a quarter of eligible paragraphs rounded to nearest integer with halves up. No external word list. The unit and suffix arms share seeds and locations. The mixed arm places the same word randomly at either of the two compared positions, the shifting arm has different words on each bifolio, and the plain arm has no implant. Seeds 1415000 through 1415099. A trial needs a held-out excess of 10 percentage points, positive in both test bifolia, and at least 5 points difference from the earlier contrast in readable triples. Recovery requires exact identity and type. Results are at `b7b1837` before measurement. None of the three editions or readings meets the entire calibration rule, so the real marker comparisons are descriptive only. The selected short fragments explain the failures of exact recovery. Do not attribute Latin meaning to any ending.
