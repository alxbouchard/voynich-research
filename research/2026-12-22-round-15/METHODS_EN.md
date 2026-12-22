# R15 · Technical record and reproduction

**Decision on 22 December 2026.** Stop after external historical controls. The relation of interest is an autonomous preparation for the same purpose as the previous preparation. No R15 textual measurement on MS 408 exists. The output [verdict.json](results/verdict.json) describes this particular internal study.

[Decision in French](README.md) · [English summary](SUMMARY_EN.md) · [Credits and input sources](SOURCES.md)

## Reproduce the result offline

Run from this directory or the extracted kit root, with assertions enabled. The statistical code uses only the Python standard library. The internal replay was checked under CPython 3.14.6 and 3.12.16 on macOS.

```sh
python3 -B verify.py
```

[verify.py](verify.py) implements the essential decisions again without importing the scorer. It checks all 272 blocks including development, the IDs, labels and coverage of the 468 cards for both readers, the copy tests, strict inclusion and the 18 exact pooled family probabilities for strict and wide samples. It enumerates sets of four other families as a check on the probability calculation. It then runs [analysis.py](analysis.py) in a temporary directory and compares the entire output byte for byte with [results](results). This is an internal arithmetic and software check. It cannot adjudicate readings or undo selection bias. A fresh output directory can also be specified directly.

```sh
work=$(mktemp -d)
python3 -B analysis.py "$work/results"
diff -ru results "$work/results"
```

### Optional reconstruction from the historical transcriptions

Review the [input record and terms](SOURCES.md) first. Supply a local directory with the pinned XML and DOCX files. The first command below is offline. If needed, `python3 -B inputs.py "$work/sources" --fetch` explicitly requests the missing public files from the three listed hosts. Download availability and versions can change. The acquisition step checks the size and SHA-256 before saving. It never substitutes different content or opens Word. HTTP failures for two records are kept outside the replay set.

```sh
python3 -B inputs.py "$work/sources"
python3 -B prepare.py "$work/sources" "$work/derived"
for file in "$work"/derived/*; do
    cmp "$file" "data/$(basename "$file")" || exit 1
done
```

The six rebuilt files are `inventory.csv`, `screening.csv`, `links12.csv`, `card_hashes.csv`, `sample.jsonl` and `add2994_all.jsonl`. We checked all six against the archive from a local copy of all 106 inputs. The [manifest](data/manifest.csv), the two Folger range tables and the two readers’ judgments are curated inputs. They are not regenerated. To reconstruct the original-language material privately for inspection, pass `--private-cards "$work/cards"` to `prepare.py`. Keep the resulting full-text files separate from any public release. A new set of readers would constitute a different assessment.

### Optional figures

[figures.py](figures.py) checks the headline results and produces two editorial layouts. These commands require ReportLab 4.4.10, Arial and Georgia with their specified styles, and Poppler for the English PNG. Fonts are read from a local installation. The report is a designed summary. The CSV files provide the full precision.

```sh
python3 -B figures.py /System/Library/Fonts/Supplemental "$work/figures"
pdftoppm -r 144 -singlefile -png "$work/figures/en.pdf" "$work/figures/results_en"
```

## Record of decisions

The records below were saved in local Git before the historical scores were produced. Publication followed analysis. There was no independent timestamp authority or external preregistration.

| Record | What was fixed |
|---|---|
| [1404265](https://github.com/alxbouchard/voynich-research/commit/1404265e8856982b5a124ff5688b9d7bab4e0c8c) | [Proposal](planning/PROPOSITION.md), [geometry](planning/positions.csv), [estimand, sampling and thresholds](PROTOCOL.md) |
| [8220749](https://github.com/alxbouchard/voynich-research/commit/8220749f8534c8e0154c9b14d12e948e4094ad52) | [Additional medical sources and admission](ADMISSION.md), including Folger and four further Cambridge shelfmarks |
| [aca0a35](https://github.com/alxbouchard/voynich-research/commit/aca0a35cc92b517fa0708cdd403ef55415e59709) | Parsers, proposed blocks, cut positions, masked counts, card hashes, extraction choices |
| [ab984e2](https://github.com/alxbouchard/voynich-research/commit/ab984e2da0c27bf170f05adbcf992e1777007b3a) | Two [sets](data/R1.csv) of [readings](data/R2.csv), [scoring code](rule.py) and [final implementation decisions](BEFORE_SCORES.md) |
| [ede4561](https://github.com/alxbouchard/voynich-research/commit/ede45616b12ff41143d2e4c6f02e0cee43d2c3dc) | First reported results and second arithmetic implementation |

Exposure included catalogue pages, the Oxford example, prior geometry, file layouts, some openings and headings, candidate counts, and finally the number of accepted comparisons. B2 and Wo8 were set aside for implementation work. No supervised fitting was done. Each tested book nevertheless supplies its own opening profile using unscored entries. The test is conditional on this within-book information.

## Construction and losses

1. [Graz](sample.py) uses neighbouring top-level entries in the same parent, keyed titles and direct instruction elements. Identical normalized title keys propose A. Different keys with no shared word of at least four letters propose N. Original headings, where available, are visible to the readers. The editorial English keys are withheld from them.
2. [Cambridge and Folger](english.py) use English headings and cross-references to propose A. For Add. 9308 the parser joins line-break hyphens and scans explicit heading cues from the first head remedy through 89r. “Also” is only a candidate cue. For Add. 2994 the 15 entries are drawn from catalogue item 24.2. Folger paragraph offsets are one-based. [Manual headings](data/english_boundaries.csv) record every hit of the chosen heading pattern, including three exclusions. [Comparators](data/english_foils.csv) are curated neighbouring entries with different headings, ending just before the recorded exclusive limit. Manual English choices can miss or merge entries, especially when a heading spans lines. English action starts are suggested with a fixed lexical list. Some background boundaries are heuristic.
3. [Text preparation](sample.py) keeps letter groups, folds case and suppresses a fixed set of overt references. The source languages require Unicode. Only local integer identities and numerical counts reach the scoring rule. Neither a perfect mask of every editorial cue nor an end-to-end ASCII segmentation task is claimed. No scans were processed.
4. A block is two contiguous preparations. A second candidate cut is the nearest qualifying internal step in either preparation. Each cut needs 12 preceding and six following retained groups, with a minimum distance of six between cuts. A digest breaks equal-distance ties. Greedy selection takes A in source order and matches each to a disjoint N in that book, minimizing the sum of the two absolute log length ratios and normalized position difference. There is no guarantee of exact balance. A step in each block gives a matched set of four judgments.
5. [prepare.py](prepare.py) excludes all selected preparations and overlapping 12-group sequences from each local background. Background items need at least 12 retained groups. The comparison requires at least five background entries. The full sample is also checked for 12-group reuse across selected blocks and against development. A separate graph of within-entry 12-group overlaps links sources into components. [Only two edges](data/links12.csv) link three books. Different components can still share exemplars, scribes or editorial practice.
6. Two AI readers in separate contexts on the same platform judged the same 468 cards in different orders, split into German and English packets. They saw the text, the cut and context including headings, with long contexts shortened. They did not receive the proposals, scores or each other’s answers. Shared source text could make related cards recognizable. A single internal step often lacks a second heading. This procedure does not guarantee isolation from all clues. U means uncertain.

| Stage | Counts |
|---|---|
| Retrieved | 29 Graz, 28 Cambridge, 49 Folger. Full and partial records included |
| Development | 38 blocks from Wo8. B2 produced none |
| Wide | 117 A and 117 N in 21 books, 19 linked components. Each block also has one step |
| Initial A contributions | 30 from 10 Graz books, 37 from two Cambridge books, 50 from nine Folger books |
| Both readers agree | 446 of 468, including 32 shared U. Both support the proposed A in 79 of 117, N in 108 of 117 and S in 218 of 234 |
| First applicable exclusion | Four possible repeated blocks, 46 unconfirmed primary roles and 13 unconfirmed steps |
| Confirmed blocks separately | 72 A and 99 N, each with a confirmed S |
| Strict | 58 complete matched sets, 116 blocks, 14 books, 14 detected components |

[Inventory](data/inventory.csv) · [Screening](data/screening.csv) · [Reader cross-tabulation](results/readers.csv) · [Decision rows](results/decisions.csv). The number of books in the strict analysis is a subset of those supplying candidates. Neither 106 nor 468 is the number of independent historical trials.

## Frozen rule and interpretation of the columns

[The local data](data/sample.jsonl) encode at most 30 positions per block, with integer identifiers that restart in each block. For each proposed cut let H be the first six retained groups of the block, L the six immediately before the cut, and D the first six after it. For each symbol the five counts are occurrences in the first and second opening positions, the two analogous middle positions, and the number of background recipes containing the symbol. The middle starts at the zero-based floor of half the background entry length.

- O is the mean of two base-two log ratios for the first and second positions of D. Each ratio is (opening count + 1) / (middle count + 1) for that symbol and position.
- H′ counts distinct D groups also in H that occur in strictly fewer than one fifth of the background entries. L′ does the same for L. In the output these are `H` and `L`.
- With fewer than five background items predict U. Otherwise predict S for O ≤ 0. For O > 0 predict A when H′ ≥ 1 and H′ ≥ L′. In other cases predict N. The eight artificial checks in [rule.py](rule.py) exercise the mechanics including abstention and the rarity cutoff.
- Rank the two cuts by O + H′ − L′. For exact comparisons the code uses the product of the two count ratios times 4 raised to H′ − L′. Rounded log scores are for display. The `full` column is 1, ½ or 0 for a win, tie or loss. `joint_A` requires A at the boundary **and** a strict win. An A label at a losing step cannot produce a joint alarm.
- [Comparators](results/localization.csv) use only O, H′, raw overlap between L and D, L′, earlier position, later position, proximity to the centre, or proximity to the background median length. Each sees the same two options. This estimates conditional discrimination. It does not estimate free segmentation or the location of a physical symbol.

### Outcomes

| Accepted role | Called A | Called N | Called S | Joint A at the indicated site |
|---|---:|---:|---:|---:|
| Alternative | 7 | 40 | 11 | 7 |
| New subject | 4 | 53 | 1 | 4 |
| Internal step | 2 | 27 | 87 | 0 |

The full rule wins 52 of 58 A and 56 of 58 N boundaries outright. It ties twice on A and once on N. Its 108/116 outright rate is 93.10%. Awarding half credit for ties gives 94.40%, against 91.81% from O alone. The gain ranges from 1.42 to 3.49 percentage points when removing one family at a time. Only two outright opening errors become outright hits, in two families. A descriptive 5,000-draw family bootstrap gives a 0 to 6.12 point interval for the pooled gain. [Intervals](results/intervals.csv) also show equal-family averages. These displays do not confer independent sampling or establish statistical generality.

Of the strict A blocks, 50 have H′ = 0. The remaining eight include seven joint successes and one S call. Role recognition is constrained by this required overlap even if all boundaries were supplied correctly. Among the 58 matched contrasts, only the true A was called in seven, only the N in four and neither in 47. A rejection of this method does not settle whether weaker associations exist.

## Decision on batches

The [earlier geometry](planning/PROPOSITION.md) leaves eight positions in seven paragraphs over five bifolia outside the group that inspired the hypothesis. We approximate this with four distinct blocks from one family and one block from each of four others. Select the first family uniformly among those with at least four blocks. Select four other families uniformly without replacement, then draw uniformly within families without replacement in a batch. The four-block contribution is the mean over those four blocks. The other four contributions are binary. The five contributions have equal weight.

For the weighted mean to reach 0.80 all four singleton families must succeed, or exactly three must succeed along with all four cases of the large family. [analysis.py](analysis.py) combines the exact probabilities by counting those outcomes over the eligible choices. It uses seed 151522 for 5,000 draws per condition as a diagnostic. The exact fractions in [lots.csv](results/lots.csv) are conditional on these books, cut positions, labels and sampling choices. Reported Monte Carlo counts naturally differ, particularly in the tail.

| Condition, strict family analysis | Joint calls on blocks | Exact probability of a positive batch | Direction required |
|---|---:|---:|---:|
| Known alternatives | 7/58 | 589/1,876,875 ≈ 0.03138% | ≥ 80% |
| Other subjects | 4/58 | 1/1,287,000 ≈ 0.000078% | ≤ 5% |
| Mark at the step | 0/58 in each stratum | 0 | ≤ 5% |
| Mark at the more central position | 3/58 on A and 2/58 on N | 0 in each stratum | ≤ 5% |
| Copy first two retained groups on N | 36/58 | 15,249,237/178,928,750 ≈ 8.52% | ≤ 5% |
| Copy first six retained groups on N | 55/58 | 636/715 ≈ 88.95% | ≤ 5% |
| Informed marker | 7/58 | Same as known alternatives | Identifiability check |

The regular control picks the earlier cut on a centrality tie. Copy controls replace only the first two or six groups in the second opening with the corresponding first groups of the block. Both cuts are rescored. These synthetic disruptions can change the coherence of the original. They test vulnerability to form reuse. The informed marker places exactly the same marks with prior knowledge of the relation and has no independent negative interpretation.

**A decision cutoff alone cannot rescue this statistic on these data.** At the frozen cutoff sensitivity is too low and the copy false-alarm rates are too high. Any higher cutoff yields no more sensitivity. Any lower cutoff admits at least the observed false alarms. This is a monotonicity argument with fixed input scores and fixed performance requirements. No alternative cutoff was fitted.

[Leaving out one family](results/omit_family.csv) gives 0.00329% to 0.04533% for detection, 3.92% to 11.04% for the two-group copy, and 86.67% to 97.58% for the six-group copy. In the wide analysis the respective exact rates are 0.178%, 7.62% and 81.69%. The two-group alarm alone is sensitive to composition. The main failure persists.

At most two disjoint batches are possible in the strict set. Even assuming two independent perfect outcomes the best one-sided exact 95% lower bound for detection is sqrt(0.05) ≈ 22.36%. The upper bound for zero false alarms is 1 − sqrt(0.05) ≈ 77.64%. Even with no errors the separate targets would need at least 14 independent successes and 59 independent negative trials per control condition. The batches repeatedly drawn here cannot supply those denominators. Empty cells for a collection with too few books mean insufficient support.

## Scope and departures

The intended question concerns stars. The historical labels come from textual structure and headings, without physical marker ground truth. No matched historical unit reproduces two marks within the same paragraph. A supposition that opening counts from a readable language transfer to an unknown writing system remains untested. The Oxford case was used for inspiration only. The other sources vary in genre, scripts, centuries and transcription conventions. A systematic comparison to a separate genre of lists was not achieved. Lists and ambiguous material were logged or excluded where found. The attempted series in Add. 2994 has a disputed N label and overlapping cases. See the [correction](README.md#ce-que-nous-avons-corrigé). No external human adjudication took place.

This is a reproducible failed pilot. Even perfect expert agreement tomorrow would leave the measured lack of discrimination and the small sample. We stopped before testing any Voynich text. A change to the method would require new evidence, a new protocol and fresh controls.
