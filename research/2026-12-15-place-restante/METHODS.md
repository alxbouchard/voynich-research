# Study 135 · Could a final shortening account for the association?

This is a post hoc sensitivity analysis of the [sixteen forms in study 132](../2026-12-15-racines-et-table/MILIEU.md). The directional association, the forms and their frequencies were known before [the present design](PROTOCOLE.md), fixed at commit `28dd6d4`. The bounds were computed afterwards.

## Reproduction

Run in this directory in a copy of the repository, with Python 3.14.6 as tested. Only the standard library and the repository’s [IVTFF helper](../2026-12-12-initiales-masquees/src/corpus.py) are needed. Keep assertions enabled. The first two scripts replace this study’s own generated files in `resultats`. The last script is read-only.

```sh
python3 -B controls135.py
python3 -B run135.py
python3 -B verify135.py
```

[Controls](controls135.py) run without manuscript inputs. [The analysis](run135.py) checks the recorded calibration before opening the text. It uses the two archived transcriptions `voynich_phase14/data/IT2a-n.txt` and `ZL3b-n.txt` with the SHA-256 pins in the helper. It verifies the hash and every cell in every row of [the complete study 132 inventory](../2026-12-15-racines-et-table/resultats/middle_strata.csv). No upstream generator, OCR, page image or network access is needed.

## Positions and scope

Use all P0 fields on pages classified as Currier A or B in ZL. Read each edition under the strict field policy, preserving unresolvable positions and drawing breaks. Only literal matches of `(o|qo)(k|t)(ee?)(d?y)` enter the analysis. A comma, uncertain reading or other invalid token gives no target. Take the intersection by page, line, field index, field count on that line and exact word. The two transcriptions and their intersection are dependent.

For each target, mark the nearest of a line end, a drawing break (`<->` or `<~>`) and an unresolved next field. A final target has rank 1, an immediately preceding target rank 2. Larger ranks are pooled as 3. At equal sites across editions take the smaller rank and prefer an explicit boundary to an uncertain one in a tie. The resulting [position counts](resultats/positions.csv) include possible boundaries far more generously than a requirement for a visible physical obstacle. [Coverage](resultats/coverage.json) reports missing fields and exclusions. An unidentified target cannot be recovered by this analysis. The estimate is conditional on the retained occurrences.

No observed word length or final blank is used to infer the writer’s remaining space. A long planned word might be moved elsewhere, or the writer might compress the gap. A concentration of short words at the edge alone would not distinguish those actions from a substitution. This test asks how far any permitted substitution could move the association. It assumes a fixed set of positions, pages, word boundaries, prefixes, gallows and endings, with only `ee` reduced to `e`. It does not cover other edits, selection into or out of the sixteen forms, or displacement between pages. Prior work on [width](../2026-12-12-unites-de-lecture/protocoles/16-mesures.md), [fitting](../2026-12-14-place-du-mot/RAPPORT.md) and [spacing](../2026-12-14-reperes-du-copiste/RAPPORT.md) addresses other questions.

## Sharp bound on the deficit

Work separately in each stratum of page, prefix and gallows. Let N be its size, D the count ending in `dy`, K the count with `ee` and X their intersection. Define

```text
S = sum(X - D K / N)
W = sum(D (N - D) / N)
```

S/W is the difference in the proportions containing `ee` between the two endings, weighted by D(N−D)/N. A pure-ending stratum contributes zero. Retain all strata, including those with no initial variation in the middle.

Restoring a short `dy` adds (N−D)/N to S. Restoring a short `y` subtracts D/N. Thus all permitted short `dy` forms and no short `y` forms give the exact largest S, even if the writer’s selection rule is arbitrary. Choices with zero gain are immaterial. The largest fraction of an observed deficit erased is min(1, (Smax−S)/(−S)) when S is negative. This is a fraction of the observed **weighted difference**, not of an odds ratio, a number of words or a causal effect. When every position is allowed, sorting the nonnegative gains in descending order gives the minimum number needed to reach zero. Each change costs one and no other set of the same size gains more. The lower bound of 47 changes on the common sample allows edits anywhere.

## Exact directional calculation

For a proposed original table, assume the K double variants are exchangeable over the N positions in each stratum, independently across strata, conditional on these original margins and endings. The number of allocations giving intersection j is

```text
choose(D, j) × choose(N - D, K - j).
```

[Integer convolution](bound135.py) yields the inclusive lower tail of the total intersection at its proposed value. To increase K by one, use a common uniform permutation of the positions and mark one additional position. The random total increases by zero or one. A restoration before `dy` raises the observed threshold by one, so the tail cannot decrease. A restoration before `y` leaves the threshold fixed, so the tail cannot increase. This proves that the same corrections maximize the tail even though the margins change. Under the model, the unknown original table is among those considered. Its valid tail is bounded above by this maximum. Taking the maximum protects against arbitrary selection of the permitted edits. It cannot cure dependence among intended choices, transcription selection or the earlier choice of this question.

Require a negative upper score, negative scores after removal of each whole (Q,B) sheet, and a maximum left-tail probability at most 0.01 in each reading. The only extension allows the last two ranks and is conditional on success at rank 1. Removing one sheet deletes complete strata, so it subtracts that sheet’s maximized contribution. [Exact fractions](resultats/exact.json) determine the [decisions](resultats/decisions.json). The [summary](resultats/summary.csv) and [sheet contributions](resultats/sheets.csv) display rounded numbers. The original association was evaluated two-sided in 132. These are directional bounds chosen after seeing that association.

## Checks

The [exhaustive tests](resultats/controls.json) enumerate all nonempty observed two-by-two tables to size six and all pairs of tables to size three per stratum, including every feasible count of editable short words in each cell. For every proposed edit count, enumerate individual allocations directly and compare the extreme tail and score, unrestricted minimum number and sheet deletion with the analytic procedure. Identical assignments within one cell give identical statistics.

The [synthetic experiments](resultats/simulations.csv) use 32 strata of size 20 with ten `dy` and ten double variants each. Under independence, sample the ten double positions uniformly. Without shortening, mark two random positions per stratum. For a strong edge-only effect, let the writer put up to two double `dy` groups at the edge, fill any remaining eligible positions with `y` groups, and shorten the selected double `dy` groups. For persistent dependence, draw the intersection with weights proportional to choose(10, X)² × (1/4)^X before the same shortening. Within each ending draw a uniform subset. In the two shortening scenarios the extremal repair must exactly recover the original tables. This is a deliberately severe challenge with known answers. Its power is specific to the artificial setup. Seeds and rejection totals are stored in the controls file.

[Independent verification](verify135.py) shares the pinned field reader but traverses lines backwards, looks up the sixteen literal forms, checks [aggregated cells](resultats/strata.csv) and positions, computes differences of proportions directly, and draws D suffix labels among K double and N−K single positions. Its dynamic program keeps only totals at or below the threshold and checks the rational probabilities, sheet deletions and final decisions. For every reported minimum m it also verifies that the m largest gains suffice and the m−1 largest fall short.
