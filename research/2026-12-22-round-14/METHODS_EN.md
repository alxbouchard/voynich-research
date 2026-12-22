# R14 · Technical record and replication guide

22 December 2026 UTC · [Decision](decision.json) · [Summary](SUMMARY_EN.md) · [Source provenance](ORIGINS.md) · [Reader specification](DESIGN.md)

## Chronology and scope

The study addresses communication of a registered fact in controlled botanical statements. The [earlier proposal](planning/PROPOSITION.md) used Reed to check feasibility. Those counts describe an earlier corpus. The study itself uses [64 other English publications](controls/sources.csv). No manuscript files, predictions or scores are inputs or outputs. The software has no route that scores a historical manuscript.

| Recorded before the corresponding observations | Revision |
|---|---|
| [Protocol and book roster](PROTOCOL.md) | [4db5b99](https://github.com/alxbouchard/voynich-research/commit/4db5b99d49ac6baf02b7a448cf03cd04fc5ca41c) |
| [Source decisions](ORIGINS.md) and original offsets | [486cb7e](https://github.com/alxbouchard/voynich-research/commit/486cb7e7553181d2f72ea51dce43cf4eb7be51fc) |
| [Operational definitions](DESIGN.md) | [90cbc66](https://github.com/alxbouchard/voynich-research/commit/90cbc666f211fcefcedfa8db4ea02547a9084da7) |
| Reader, generators, frozen primaries, [input checks](controls/input_checks.json) | [12101c7](https://github.com/alxbouchard/voynich-research/commit/12101c7a784f0031bc5a163bc8ec0171d10d1ff4) |
| [Development results](results/development_summary.csv) and [decision to proceed unchanged](FREEZE.md) | [3462acd](https://github.com/alxbouchard/voynich-research/commit/3462acd4455452089af855317d080877ab9f1430) |

The sources were chosen and inspected before scoring. Some fragments were used when refining the screen. The 15 cross-references are a discovery series from one book. Simulated reserve seeds were fixed in advance. This is a public code history, with no outside custodian or independent human annotation. The audits of diversity, sparse positions and individual disagreements came after scoring and did not revise any decision.

## Question, training and limits

One question has two subjects, two date options and one binary target. In [constructed trials](stimuli.py) each question starts with an independent draw for the target. A positive producer sees it. The blind controls use another independent choice, a binary visual feature, a stored fragment orientation or a reference text evaluated against an independent target. The reference and twin share their two original texts, primary version, recoding and shuffle. Their counterfactual interventions differ by design. The picture control is one bit and the copy control draws from a fixed library. Neither is a model of every possible imitation.

The [reader](reader.py) sees opaque token identities and four marked candidates. It does not see lengths of original words, images, titles, draw registers, tags, dates as calendar values or other presentations. Its nine nonzero cue weights come from 112 artificial training examples, 56 per answer. When two subjects come before both months, or the months precede the subjects, it compares the cues between the second and third distinct markers with those between the third and fourth. In units of 16 the weights are +4 for *first*, +1 for *former* and *markrho*, and −1 for *latter*, *second*, *last*, *other*, *rest* and *marktau*. Negative evidence reverses rank. A tie with cues abstains. Missing cues or alternating types fall back to mention order. Missing candidates abstain. This is a supervised rule for a small set of known relations. Familiar words can have other functions.

Comparators are token counts, adjacent pairs, first mentions, minimum total subject-to-month distance over their closest occurrences, binned marker geometry and a shuffle of all unmarked tokens. Counts and adjacent pairs cancel exactly across the training labels. Both controls therefore abstain on all inputs. An abstention counts as a miss. Missing geometry backs off to rank, while a tied fitted pattern abstains. The shuffle can leave cues intact. The best comparator is picked at lot level, including the chance expectation of 20. A high score for the reader by itself cannot rule out a simpler explanation.

For each constructed positive, there are two renderings of the fact and two of its inverse. The reference construction changes its cue assignments while preserving the vocabulary, adjacent pairs and marker positions. Direct clauses can convey their attribution by order alone. The main score uses only one original version per question. All versions are linked. Independent permutation of the answer slots must change only the option index. Positive, negative and stress samples were never used to update the weights.

## Statistical decision

Each row in [development](results/development.csv) or [reserve](results/reserve.csv) is a lot of 40. Training and development are disjoint from reserve. There are 200 development and 1,000 reserve lots per family, hence 9,000 reserve rows and 8,000 distinct reserve seed sets because of the twin design. Counts refer to repeated draws within fixed constructions. They do not estimate variation across all writing systems, works or authors.

- P requires at least 28 correct primary choices. An independent fair guesser reaches this threshold with probability 0.00829450168749.
- R requires P and at least 24 questions correct on **all four** versions. The invariant check is mandatory. A blind producer passes no reversal if its text never changes when an independent fact changes. P alone measures the false alerts which this logical restriction could hide.
- G additionally requires four more correct primaries than the best comparator. Only the reference and distant positives must pass G. All four positives must pass R. All three false-alert gates apply to all four negatives. The unfamiliar family was specified separately before scoring.
- For each required positive the one-sided exact 95% lower bound on the passing fraction must be at least 0.80. For each required negative the one-sided exact 95% upper bound must be at most 0.05. These give at least 822/1,000 or at most 38/1,000 respectively. All required gates must pass. Each bound is marginal. No simultaneous confidence coverage or posterior probability is claimed.

### Held-out simulation

| Family | Primary correct / 40,000 | All four correct / 40,000 | P / 1,000 | R / 1,000 | G / 1,000 | Relevant one-sided 95% bound |
|---|---:|---:|---:|---:|---:|---|
| Direct clauses | 40,000 | 40,000 | 1,000 | 1,000 | 0 | R lower 99.701% |
| References | 40,000 | 40,000 | 1,000 | 1,000 | 1,000 | R and G lower 99.701% |
| Distant references | 37,973 | 31,965 | 1,000 | 999 | 999 | R and G lower 99.527% |
| Mechanical with fact | 40,000 | 40,000 | 1,000 | 1,000 | 1,000 | R lower 99.701% |
| Blind template | 20,038 | 0 | 7 | 0 | 0 | P upper 1.311% |
| Independent picture | 20,109 | 0 | 11 | 0 | 0 | P upper 1.814% |
| Unrelated fragments | 19,976 | 0 | 9 | 0 | 0 | P upper 1.565% |
| Paired reference, different register | 19,926 | 0 | 4 | 0 | 0 | P upper 0.913% |
| Unfamiliar cues | 20,010 | 0 | 3 | 0 | 0 | Stress only |

For each negative the R and G upper bounds are 0.299%. The [full table](results/reserve_summary.csv) records both one-sided limits for every count, plus abstention, reversal, fallback and comparator totals. The distant family missed R on lot 119, seed 14920119. It passed P with 35/40 and gained nine answers over the comparator, but only 20/40 survived all four renderings. Its construction sometimes substitutes unfamiliar terms for one rendering. The fully unfamiliar family writes the right assignment with two referring terms outside the fitted vocabulary. Rank cannot follow the reversed assignment. These empirical detection rates are conditional on the generators. The null controls only test access to the prescribed fact.

The [post-score diversity audit](results/variety.csv) hashes complete token tuples including option recoding. It counts repeated inputs, including all four versions when checking overlap. No complete reserve sequence was found in training or development. There were only 200, 1,200, 25,249 and 16 distinct primary forms for the four required positives and 11,319 for unfamiliar references. Overlap within the same bank is expected. In every negative family every distinct primary string occurred with both answers at least once in the reserve. Those strings alone cannot uniquely identify the target. One simulated lot is not a distinct literary work.

## Printed transfer and audit trail

[Inventory](inventory.py) reads a fixed edition for each ID. [Coverage](controls/coverage.csv) includes zero-hit titles. [Screening](controls/screening.csv) reports paragraph hashes, first and last line and exclusion reasons, with no source prose. Of 295 candidates, 260 were excluded. Of those, 157 lacked a second dated flowering, 37 involved care or another event, 19 were unnamed or ambiguous, 17 gave multiple dates for one subject, 10 gave different conditions for one plant, 10 shared a month, six concerned fruit or seed, three had a calendar name and one needed other context. A different reader could contest these decisions.

[Anchors](controls/anchors.csv), [joined entries](controls/joins.csv) and [cross-references](controls/cross.csv) record the selections and months. The Parkinson table links into [192 timing passages](controls/times.csv), of which 70 matched the added search. Positions in the original annotation files are Unicode character offsets in whitespace-normalized extracts. Line numbers are one-based and include Project Gutenberg front matter. See [selection details](ORIGINS.md). The field tier asks for the first month in an explicit field even when the preceding prose lists other months, e.g. wild and cultivated flowering in case 72. The complete attribution table is a single-agent record. No independent assignment or biological fact was verified.

[Printed scores](results/printed.csv) use shuffled subject and month slots. Zero assigns subject slot 0 the first candidate slot. One assigns the second. NA is an abstention. The truth column is computed only in scoring. XOR a binary answer with subject_flip and option_flip to return to the source convention, 0 for the earlier calendar month assigned to the first designated subject. Order ignores calendar values. The [sparse table](results/positions.csv) gives zero-based token positions before swaps, separated by vertical bars, for subjects, calendar-sorted candidate months and three nonzero cue classes. The [projection](sparse_cases.py) collapses all remaining ordinary tokens to one value. It uses no truth labels to pick positions, but the original markers were selected by an informed annotator. Projected and original predictions, including the shuffle and all controls, match exactly. The projection is specific to this reader. It cannot recover paper wording or adjudicate labels.

[Named discrepancies](results/discordances.csv) include each full-reader error, every reader/rank disagreement, and every proximity disagreement in original paragraphs. Case numbers are tier-specific. The two original cases using a cue are 33 and 182. In both cases rank also succeeds. In the latter the passage even uses a reference to heat. Proximity abstains on both and recovers 44, 201 and 223, leaving 195 wrong. All three field misses are in edition 18913. In 66, 72 and 78 the earlier competing month is tied to general discussion, wild conditions and plant division, respectively. On the 107 joined pairs, full, rank and proximity return the same answer in every case. The 15 cross-references reduce heading selection to two marked slots. This guarantees that the distance totals tie. The one reader gain at Parkinson line 10012 is the discovery example. The [invented reformulations](results/standardized.csv) recycle only the binary labels within standardized scenarios. They score 157/157 with familiar and 71/157 with unfamiliar cues, with 157 and zero complete successes respectively. They supply no new printed evidence.

No original group provides 40 questions. The largest has six. Even 13 perfect hypothetical groups would give an exact one-sided lower limit of 0.7942. Fourteen would give 0.8074. The best original-passage shortcut got 32/35, leaving at most 3/35 possible gain. These constraints preclude confirmation irrespective of nominal accuracy. The printed sample cannot provide the prescribed counterfactual observations. There is also no such target registry or established set of role markers in the historical manuscript. The go/no-go decision is **stop before manuscript**.

## Reproduction

Use a trusted copy of the study directory or its extracted ZIP. All scoring and verification use the Python standard library. Tested on macOS arm64, CPython 3.14.6. Use Python 3.10+ and record the interpreter version, as future randomization or Unicode changes could affect exact replay. No installation, network or original editions are required for the short checks.

```sh
python3 -B replay.py --tables-only
python3 -B -m unittest -v test_round14
python3 -B replay.py --workers 4
```

The first command checks the local [manifest](MANIFEST.sha256), the register, the decision, printed summaries, discrepancies and all predictions from sparse data. The second runs eight software tests. The third additionally regenerates the two simulated tables and their two summaries with [measure.py](measure.py) and the post-score [diversity audit](variety.py). Output is computed in temporary directories and compared byte for byte. A manifest protects integrity only if its reference digest came from a trusted source. Inspect code before running it.

For original-text verification, supply each UTF-8 edition as its numeric ID with a .txt extension. [Acquisition](fetch_controls.py) is optional. It uses only fixed PGLAF mirror URLs in the registry, rejects redirects, verifies byte lengths and SHA-256 and refuses to overwrite a changed file. It does not execute material. Check [terms and credits](ORIGINS.md) first. A newer ebook version requires a new comparison. Keep the prior hashes intact.

```sh
python3 -B fetch_controls.py --download ../r14-originals
python3 -B replay.py --workers 4 --source ../r14-originals --audit
```

The second command additionally reruns [source checks](check_inputs.py), [full scoring](printed.py), positions from original books and the three printed tables. The same-author [alternative implementation](audit.py) uses the same stimulus generator and annotated input loader. It independently checks the nine coefficients, layout patterns, answers and controls, all 10,800 lot rows and the integer binomial boundaries. It compares the 48,000 matched pairs from both banks and verifies 384,000 inventory-preserving contrasts. See the [audit record](results/audit.json). This software check cannot establish that the generator, annotations or interpretation are independently correct.

[Figure generation](figure.py) alone needs Matplotlib. To render into a separate directory use the following command.

```sh
python3 -B figure.py ../r14-figures
```

The historical [proposal](planning/PROPOSITION.md) and its Reed inventory are included for transparency. They are outside the R14 replay and use the R13 material and lxml. All current cases, controls and seeds are exposed. They can now support regression checks but cannot become a fresh reserve by changing which answers count.
