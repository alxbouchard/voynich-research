# Round 12 / Reproduction and scope

21 December 2026 UTC | [Results](SUMMARY_EN.md) | [French report](README.md) | [Input hashes](ORIGINS.md) | [Initial design](DESIGN.txt)

## Quick start

Use Python 3.10 or later with its standard library, tested on CPython 3.14.6. Run from this study directory. Neither a remote service nor any additional package is required. Inspect programs before running them. For a no-code check, open [the text table](review/CAS.txt) or download [the reader](review/LECTEUR.html) and open it locally. The reader uses embedded ASCII records and local JavaScript. The full files, including HTML source, contain ASCII bytes. The ZIP is a transport container.

```sh
python3 -I -B verify.py
python3 -I -B test_controls.py -q
```

The first command checks the manifest, frozen tables, all 17,500 control records, pair counts, capacity certificates and regenerated reader. It uses no manuscript files. The second runs eight internal tests. A matching checksum alone cannot validate a scientific inference.

### Full replay

From the study directory in a clean project checkout, run

```sh
python3 -I -B replay.py ../../voynich_20261028/data --workers 4
```

For an extracted kit, point the positional argument to the directory containing the two exact [ASCII input files](ORIGINS.md). Do not change line endings. No scans or other project files are needed. The program creates a temporary directory, reconstructs the original proposal's file layout, compares bytes and removes its own temporary output. Reduce the worker count to one if necessary. The default is one. Worker scheduling does not determine seeds or output order.

- The full run regenerates **24 files**. Three inventory outputs, two design outputs, five control files, four fit files, six evaluation files and four retrospective audit files.
- The optional `--reuse-simulations` switch regenerates **19 files** and rechecks the arithmetic in the archived logs. The five simulation files are reused.
- To repeat just the independent implementation of the historical counts, run `python3 -I -B recount.py ../../voynich_20261028/data results`. This does not import the original analysis modules. It uses the two input texts and recorded pair lists. It rebuilds the candidate inventory and training membership, reads the letters again, fits exact fractions, verifies four rankings and their deletion variants, checks 362 log rows (181 per edition), enumerates 2,048 block configurations four times, recomputes 282 sensitivity rows and checks all eight ceiling certificates. This is an internal cross-check written after observing the results.
- Use `python3 -I -B viewer.py new_reader` to recreate the two reader files in an unused folder. The direct source for the reader is [the pair table](results/observed/pairs.csv) and [the ranks](results/fit/table.csv). The human exercise is illustrative only. The answer is stored in the file. The reader displays letter excerpts and exact addresses, with omitted context marked by dots.

The study was replayed in full and with cached simulations. Both runs reproduced the intended files exactly. In separate temporary copies, an altered training table was rejected by the frozen fit check and an altered verdict failed the second implementation. Offline browser checks covered the filters, all 362 displayed answers and navigation at 1280, 390 and 320 CSS pixels. This is functional checking, with no manuscript images.

## Analysis in execution order

| Step | Evidence and program | Purpose |
|---|---|---|
| Inventory | [Original options](plan/METHODE.txt), [proposal](plan/PLAN.txt), [inventory](plan/inventaire.py), [second inventory reader](plan/validation.py) | Establish feasible samples using odd X fields, mask readable even Y fields and confirm the same selection. |
| Frame | [prepare.py](prepare.py), [layout.py](layout.py), [counts](shape/support.json), [sites](shape/slots.csv) | Use 3,634 sites on 1,271 lines. Require matching line delimiters, locus, X, eligibility and metadata across readings. |
| Protocol | [Specification](PROTOCOL.md), [simulations](CONTROLS.md), [generator](books.py), [pair classifier](compare.py) | Fix models, order of arms, holdouts, sensitivity checks and stopping rules. |
| Work split | [calibration.py](calibration.py), [grid](results/cut.json), [decision](FREEZE.txt) | 250 books per arm select 675 per mille. Do not use historical predictions to set a cutoff. |
| Fresh split | [Control report](CALIBRATION.md), [audit](audit_banks.py), [summary](results/fresh.json) | 1,000 books per arm on disjoint seeds. Verify the required positive and ten competitors. |
| Training | [learn.py](learn.py), [receipt](results/fit/fit.json), [votes](results/fit/table.csv) | Seal four rankings and all refits without reading held-out fields into the model. |
| Evaluation | [score.py](score.py), [log](results/observed/pairs.csv), [decision](results/observed/decision.json) | Score once with the sealed models. |
| Retrospective audit | [bounds.py](bounds.py), [oriented counts](results/audit/orientations.csv), [upper bounds](results/audit/maximum.csv), [collision check](results/audit/collision_check.csv) | Explain the observed capacity of this test, without changing its outcome. |
| Verification | [recount.py](recount.py), [verification](verify.py), [replay](replay.py) | Cross-check arithmetic, repeat the entire experiment, preserve failures. |

All pair and membership choices were fixed for this question. The larger project had access to these texts in earlier rounds. Internal git commits document the sequence. Their later publication cannot establish independent blinding.

[Original lists](https://github.com/alxbouchard/voynich-research/commit/febb6f1d27625a6700e2cc0e4cb54c503216e34e) / [protocol](https://github.com/alxbouchard/voynich-research/commit/913b7fa7f3e9dba3a2965b89ddfed28e063a2bc0) / [threshold](https://github.com/alxbouchard/voynich-research/commit/f5265853ff1d813ef21ee6b47fd5fe7a7e2db6d8) / [validation](https://github.com/alxbouchard/voynich-research/commit/029289d78ff7eb42c1ecfef2a4591c26e59cd2cb) / [frozen fit](https://github.com/alxbouchard/voynich-research/commit/5d98b9abb66621fe7a243431378d58f7def562ad) / [scorer](https://github.com/alxbouchard/voynich-research/commit/d83315ca8489a0394292ce9a67d83dd19c7c430b) / [outcome](https://github.com/alxbouchard/voynich-research/commit/bdf8552472982e0b63b303f01930cc8753205b98) / [capacity check](https://github.com/alxbouchard/voynich-research/commit/6ac966e83b167b2fab77e92aec761c0dcea98ec9)

## Statistical unit and exclusions

Both lists keep whole X identical within each pair. X occupies position 1 in one line and an odd position of at least 3 in the other. The following Y cannot be terminal. X, Y and any required immediately preceding field must be readable under both transcriptions. The original selection also requires definite local separators. Only P0 continuation lines with agreed boundaries and metadata are used. Here, position is an ordinal count of written groups. There is no physical measurement. Line equality means equal numbers of groups. Pair allocation starts with the most constrained choices and never reuses a line within a list. It is deterministic and does not guarantee maximum cardinality.

For L the counts are 56 M, 39 T and 16 other. For right they are 39 M, 21 T and 10 other. There are 60 shared lines and 40 shared Y sites. Exclude all 302 lines and 58 X types in the union from fitting, even for the other quires. This excludes those forms as X at training sites. An occurrence elsewhere in the texts may still exist. There are 259 M and 577 T fit sites on 121 and 236 lines respectively. The other target quires get a choice only when both source rankings agree strictly.

Within each training line, a site gets weight 1/k if k sites of the same class remain. Classes are line-start X and interior X. Let A and B be a letter's weighted counts in those classes. Rank the 26 unmerged initials by (A + 1/2)/(B + 1/2). Normalizing class totals only adds a common factor. A higher rank favors the first class. The integer columns start and interior in table.csv must be divided by denominator before adding the half-vote. Rows in pairs.csv give the two shuffled letters and the actual start_side. A positive net is correct, zero is a tie, and negative is incorrect. A choice receives (1 + net) / 2. All ties remain in the denominator.

The decision requires every direction above half, stability after every specified removal, at most 5 percent equal or stronger block assignments in each list and reading, and a minimum of 0.675 across four equal-quire means. [windows.csv](results/observed/windows.csv) gives exact fractions. Sign assignments operate on the sheet of the start line. Interior sheets can occur in multiple blocks. Thus the fractions describe sensitivity to this operation, without proving exchangeability. The two editions transcribe the same text. No inference should treat them as two manuscripts.

## Why a fixed ranking could never pass the primary score threshold

For each edition, list and target quire, let C(a,b) count pairs in which the initial after a line-opening X is a and the initial after an interior X is b. An equal-letter case earns half. For distinct letters an order-invariant classifier that consistently picks one of them loses at least min(C(a,b), C(b,a)). This relaxation even allows cycles. Sum these losses over unordered pairs for a first ceiling.

For the tighter maximum over rankings, enumerate every possible subset S of observed letters. In half-point units, set F(empty) = 0 and maximize the following over a in S.

```text
F(S - {a}) + C(a,a) + 2 * sum of C(a,b) over all b in S except a
```

The chosen a outranks all remaining letters. Tied ranks cannot improve the maximum because uniformly ordering tied groups gives their half-point expectation. This calculation allows separate, answer-informed rankings by list, quire and reading. It provides a deliberately generous upper bound on the fixed classifier.

| Target and list | Identical | Minority losses | Required extra loss | Best points / n |
|---|---:|---:|---:|---:|
| M, L | 19 | 10 | 1 | 35.5 / 56 |
| T, L | 12 | 6 | 0 | 27 / 39 |
| M, right | 6 | 6 | 1 | 29 / 39 |
| T, right | 5 | 2 | 0 | 16.5 / 21 |

A separate direct certificate in [cells.csv](results/audit/cells.csv) gives a witness ordering for each cell. Wherever the relaxed ceiling exceeds the witness, three strict majority preferences form a cycle. At least one point must be lost, which exactly closes each gap. Counting the witness and checking that cycle requires no search. The ordered primary mean is 1931/2912. The control mean is 835/1092. Neither is a performance estimate.

For context, the collision comparison includes all 11 fresh scenarios on the unchanged 95-pair frame. The three other scenarios change eligibility. The observed count of 31 matches exceeds all 1,000 strong positives in each reading. Some rivals overlap or exceed that count. This exploratory comparison nominates no winning rival, supplies no new cutoff and has no role in the fixed test.
