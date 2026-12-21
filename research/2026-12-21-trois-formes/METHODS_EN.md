# Methods and reproduction

**R7-oqo | 21 December 2026 UTC** | [Findings](SUMMARY_EN.md) | [Sources and credit](ORIGINS.md) | [French report](README.md)

## Offline commands

Tested on CPython 3.14.6 with the standard library. No external module, network, image or OCR input is used by these commands. In a clean copy of the study folder, run the first command for the package checks. The second requires a repository checkout with the five exact [local inputs](ORIGINS.md). The path `../..` is correct when running from `research/2026-12-21-trois-formes` in that checkout. From an extracted kit, replace it with the path to the repository root.

```sh
python3 -I -B verify.py
python3 -I -B replay.py ../..
```

[verify.py](verify.py) checks every packaged digest, the control decision arithmetic, the 20 estimates by pair expansion, the strata and the classifications, selected reference values, small enumerations and the reader. It does not regenerate the books. [replay.py](replay.py) reruns the computations in a new temporary folder, verifies identical output files per stage, then discards the temporary copies. It leaves the checkout unchanged. The replay has nine stages and 27 outputs, including the 20,000 control rows and all model summaries. The same 36 simulated B profiles are regenerated for separate diagnostics. Their reuse creates no extra observations. Reproduction uses Python's ordered dictionaries and random draws. If another runtime changes any reference value, report the version and difference. Do not substitute another seed.

Open [review/LECTEUR.html](review/LECTEUR.html) from disk or use [review/CAS.txt](review/CAS.txt). The static HTML embeds ASCII data. The chart refers to the entire matched comparison for the selected reading. Search and filters act on the unweighted register. Reading `strict` in the register rematches the strict intersection. The 3,230 rows are 1,618 ZL and 1,612 IT joins, with many common physical locations.

## 1. Frame and the question from issue 25

[PLAN.txt](PLAN.txt) gives the internal sequence. The public rounded targets were visible before computation. The data are an already examined selection. The only inferential extension concerns o versus qo conditional on one of those two being present.

[frame.py](frame.py) checks five file hashes, reads only shared Round 7 loci marked `used=1` and checks counts, panel, closure, wrap, sheet and line lengths. There are 1,438 wraps and 399 closures within Currier B, taken from P0 loci with roles +, * or @. A wrap must directly precede a continuation on the same panel. Page metadata use Q and B together as sheet ID. H is a supplied hand assignment. No outside attribution or chronology enters the calculation.

Keep letters a to z in the specified transliterations. Drop comments and formatting, select the first bracketed alternative and remove braces. Reject interrupted or incompletely parsed lines. Split on dots and commas as in Round 7. A comma is an uncertain space. Keep adjacent groups inside a line, with a nonfinal right group matching `(qo|o)?([ktl][a-z]+)` in full, after an n or l final. R is the second capture, never an asserted morpheme. In [sites.csv](observed/sites.csv), index is the one-based right position, row is the physical text file line, and prefix `-` is the bare form. Separators in examples are normalized to dots. The same line can provide overlapping pairs.

A cell fixes edition, panel and R. Each panel belongs to one sheet. A cell with a n-final observations and b l-final observations contributes when both counts are positive. For a category with counts u and v, let w = ab/(a+b). The two adjusted rates use sums of wu/a and wv/b over the same denominator sum(w). Their difference in points is

```text
100 * sum[(b*u - a*v)/(a+b)] / sum[a*b/(a+b)].
```

[measure.py](measure.py) uses rational arithmetic, and verifies the old pooled counts in all 2,267 original I cells, including unmatched ones, and the archived rates to 1e-9 in proportion units. Bare, o and qo differences sum exactly to zero. The four o and qo gaps are checked at one decimal place against the values recorded from the issue. [recount.py](recount.py) reads the pinned lines with a different parser, then expands all cross-arm pairs with mass 1/(a+b). This internal cross-check is not an external replication.

The retrospective strict flag requires equal vectors of separators over the entire line, the same two groups at the same index with no normalized variant in those two groups, and dots in the local preceding, internal and following gaps where present. Reapply matching on that intersection. Both readings then describe exactly the same 124 matched joins in 50 cells. The strict subset changes the vocabulary and the sample size. It cannot be interpreted as a pure estimate of transcription error. The [within-line list](audit/same_line.csv), [family counts](audit/all_counts.csv) and [exceptions](audit/bare_after_n.csv) are descriptive only. The examples were selected after measurement.

## 2. Conditional test and gate

Remove bare forms, recalculate a and b, then retain only cells still represented in both contexts. Within a cell c is the total number of o forms and x counts o after n. Conditional on a, b and c, the contribution to the numerator is `x - a*c/(a+b)`. The masked [margins](design/margins.csv) omit x. This separates the calibration program from the allocation while preserving support. The original reader necessarily sees the group forms. The sample was previously public.

The [support calculation](design/support.json) requires at least 40 sites per arm, 15 informative cells and six informative sheets per edition. Informative means `0 < c < a+b` with a,b positive. The feasible weighted ranges are -39.72 to +44.10 pp for ZL and -41.40 to +45.56 for IT. There are 12 potentially informative sheets per reading. The remaining tied sheet is retained. Exact zero contributions do not vote in the sign test.

[control.py](control.py) uses conditional probabilities proportional to

```text
choose(a,x) * choose(b,c-x) * odds^x,  max(0,c-b) <= x <= min(a,c).
```

Integer cumulative masses and exact votes avoid floating-point ties. Controls keep cell sizes, the number of each form, the n and l contexts, and the grouping into sheets. They simulate allocations inside cells, not continuous text. Odds are 1, 2, 4 or 8, or a fair choice of 8 or 1/8 shared by all cells on a sheet. There are 2,000 trials per arm and edition. The seed is `21210600 + 10000*j + 100000*i + trial` for j = 0,1 (ZL,IT), i = 0 to 4 in the order above, trial = 0 to 1999. Use random.Random in lexical sheet and cell order.

The call requires a positive total, at least six nonzero sheet contributions, a one-sided binomial upper tail at most .05 on their positive sign count under p=.5, and a positive total after dropping each sheet separately. The control gate requires at least 1,600 successes for odds 8 and at most 100 calls in each of the odds 1 and random-direction arms, in each reading. Only after the gate passes are we to compute the conditional decision. Both readings must pass. [Frozen counts](controls/gate.json) and [trial-level logs](controls/controls.csv) are included.

| Arm | ZL calls / 2,000 | IT calls / 2,000 |
|---|---:|---:|
| Odds 1 | 28 | 45 |
| Odds 2 | 816 | 806 |
| Odds 4 | 1,813 | 1,813 |
| Odds 8 | 1,981 | 1,988 |
| Local random direction | 45 | 45 |

The observed conditional sign counts, 9 and 8 out of 12, give tails 299/4096 and 397/2048. Ten of twelve would be needed to meet this sign condition. [Every recorded deletion](observed/leave_out.csv) preserves the positive mean for the conditional comparison. [Parts](observed/parts.csv) report within-sheet, panel, core, family and quire results. The deletion table omits a block for a given contrast if that block had no contributing cell. These checks cannot remove dependence among sheets, between repeated words, or between the two editions. The sign tail assumes independent fair directions for nonzero contributions under its working null. It is not a probability of historical truth. See [decision.json](observed/decision.json) for the unchanged non-passing verdict. No further inferential test uses these lines.

## 3. The published simulation as a diagnostic

[MODEL.txt](MODEL.txt) records the procedures and abstention conditions. [bench.py](bench.py) reads the same two ASCII files using a separate 501 convention. It accepts P lines including final positions, keeps the page language metadata, turns explicit gaps and unreadable words into masked slots, strips other inline tags and splits at dots and commas. Its raw n-l gap is unadjusted. Triples are unbroken three-group windows within B lines. A type with frequency m >= 2 contributes m occurrences, allowing overlap. All selected counts and numeric profiles are compared to the [derived reference](references.csv) before writing any split table. Integers must agree exactly. Rate tolerance is 1e-12.

[workshop.py](workshop.py) implements three methods. The seed-501 shuffle of sorted ZL sheet identifiers uses both A and B for five folds. Only B is generated. Each selected mode has separate B training data, draws and memory, so no A output is required. Each B fold learns on the other four. It uses the prescribed V6 A settings and the most frequent 786 group types. A two-unit conditional generator learned from these types supplies edits and new forms. V6 includes its original word choices, local variations, edge adjustments and cuts. The end version resamples eligible openings from the previous final. It smooths each three-way distribution with 15 observations at the global rates, themselves smoothed by one per category. The group version also draws four-group blocks from previously completed generated lines within that fold with probability .010 when possible. Only the first group is edited. The field mask is applied after generation. The three random streams begin at `seed + 10000 + 1000*fold`, then at offsets 50001 and 80000. Each book concatenates the five B test folds for counting. The proposed model already learns the target frequencies on related data.

[All 38 profiles](benchmark/checked.csv) match the recorded references. The procedure verifies metrics, not the identity of every simulated character. [Raw 501](benchmark/raw.csv) and [projected R7](benchmark/projected.csv) answer different questions. For the projection, retain identical ZL locations and word counts in all books, including the real one, then rematch by panel and full R in each. No line was lost. The 501 parser masks 318 positions on these 1,837 lines. The ZL pooled raw 501 difference is +41.68 pp, while the mean with blocks is +39.01 pp. This is not exact equality. No simulation in this comparison has enough matched sites on both sides to clear the original Round 7 minimum. Means of book-level gaps are descriptive, with no seed selection, tolerance-based model acceptance or new historical inference.

## 4. Accounting for the low overlap

The following three analyses were chosen **after** seeing the projected coverage. No new test, fitted parameter, decision threshold or confirmation claim was added.

- [support.py](support.py) counts eligible n and l sites, distinct cells, cells with at least two occurrences, then cells used on both sides. Mean support among the twelve group runs is 47.25 cells, from 95.67 repeated cells. Real ZL has 132 from 254. Their respective site counts are 1,272.75 and 1,583.
- [balance.py](balance.py) follows [BALANCE.txt](BALANCE.txt). In each panel and for each preceding final, take the smaller of the real and simulated counts as the common number of draws without replacement. Repeat separately with initial family included. For a core present K times in N, the probabilities of zero and one occurrences in d draws are `C(N-K,d)/C(N,d)` and `K*C(N-K,d-1)/C(N,d)`. The latter is zero when d=0. With independent draws for the two finals, the repeated probability is `1-P0n*P0l-P1n*P0l-P0n*P1l` and the paired probability is `(1-P0n)*(1-P0l)`. Sum these exact probabilities over cells. ZL is reduced separately for each simulated book. There are no new independent ZL observations.
- [frequency.py](frequency.py) follows [FREQUENCY.txt](FREQUENCY.txt). Return to the full projected lists. Preserve each book's panel slots and exact R inventory within each preceding final and first-letter family. Compute the expectation when reallocating those inventories across all B panels or separately within each quire. The same marginal formulas apply with d the slot count in a panel. Linearity of expectation requires no independence between different panels. Subtract expected differences from observed differences. The residuals for repeated cells are +7.46 and +3.06, for paired cells -3.14 and -4.60. These are neither tests of randomness nor estimates of copying. The calculation conditions on real distributions, without explaining where they came from. The two expectation programs include 400 and 150 exhaustive small checks.

[Balance table](balance/balanced.csv) | [Allocation by book](frequency/allocation.csv) | [Decomposition](frequency/decomposition.csv) | [Original study and issue](ORIGINS.md)

There is no new independent reader, unseen historical source or calibration on human scribes. The work makes no claim about a translation, the intended units or a unique mechanism.
