# Round 9 · Blind paragraph matching on readable and constructed controls

**Decision on 20 December 2026 UTC** · Stop at calibration. [Full decision](results/decision.json) · [French report](README.md) · [English summary](SUMMARY_EN.md)

## Question and registered stopping rule

Can recurrence between different word types at opposite ends of a paragraph identify the original pairing on unseen sheets from the same book? Such dependence could reflect topic, a convention or a programmed link. We required the statistic to distinguish real paragraph material from four specific rivals on other books first. We used exactly one attempt on the reserved books. Both the positive and specificity requirements failed. No association between historical word types was scored, even provisionally.

The [initial proposal](planning/PROPOSITION.md) records feasibility and the original questions in French. The [protocol](PROTOCOL.md) fixes what counted as success. The [second freeze](FREEZE.md) records the exact candidate choice and implementation before evaluation. The original documents retain their prospective wording. The [development results](development/choice.json) already showed that the formula control was problematic. Validation tests the fixed decision in unseen titles. It cannot be reused to tune and certify the same rule.

### Evidence in order

| UTC, 20 Dec 2026 | Commit | Contents |
|---|---|---|
| 10:13 | [f04a364](https://github.com/alxbouchard/voynich-research/commit/f04a3642d1a1065c69d893d47b9a891a1bc5752f) | Protocol, sample, layout, seed commitment |
| 10:20 | [917040a](https://github.com/alxbouchard/voynich-research/commit/917040a6a7fbe969d4c6cec1973661f99dc07d94) | 20 frozen files including primary and second implementations |
| 10:22 | [7c2763a](https://github.com/alxbouchard/voynich-research/commit/7c2763a69927dd21a9644b047313c42037cd552e) | 960 predictions with answer digest, before the custodian disclosed assignments |
| 10:26 | [14e36be](https://github.com/alxbouchard/voynich-research/commit/14e36be519e76eb06e8255052baab2ce5743495f) | Opened assignments and seed, decision and reconciliation |

The [predictions](public/predictions.jsonl) have SHA-256 `3e949a0a62a004d8f84a591e943f7a1d5fd9cbb178e0ede25de0f2234093c861`. The [public manifest](public/manifest.json) identifies the scorer, generator, custodian program, Python version and SHA-256 of the [assignment file](opened/truth.jsonl). The [commitment](commitment.sha256) is the SHA-256 of the bytes represented by [the revealed experimental seed](opened/seed.hex). These records support an internal chronology. No independent registry or external custodian participated.

## Material and dependence

The historical inventory uses only structural eligibility and overlap with an existing list. It takes the intersection of contiguous P0 paragraphs in the two pinned readings, requires at least three lines, known grouping fields, Currier B, an assigned hand, and at least five fields with clean second through fourth tokens on both end lines. Within one panel, sheet, hand, illustration class and line count, pair the first and second eligible paragraphs in order, then the third and fourth and so on. See [exact filtering](planning/inventaire.py) and [layout](layout.json). There are 175 slots on 18 bifolia. Of these, 84 slots produce 42 paired trials on 25 panels and 12 scored bifolia. The other 91 slots can train the model when their sheet is available. Thirty-four trials come from six bifolia of quire T. Only one of the 33 Round 8 triplet types has a pair fully covered anywhere in those 84 paragraphs. No direct test of triplet meanings follows. These historical sources had already been inspected.

The [base checkout](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b) contains [ZL3b-n](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt), [IT2a-n](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt) and the [Round 8 inventory](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-8/inventory.csv). Retain the credits to René Zandbergen, Gabriel Landini, Takeshi Takahashi and contributors listed in the original headers. [Source notices](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/NOTICE.md).

We screened [107 English titles](candidate.json) selected for genre, availability and sufficient text from Project Gutenberg. The [roster](sources.csv) contains identifiers, abridged catalogue metadata, canonical notices, mirror links, sizes, hashes, screening counts and exclusions. Sources were retrieved on 20 December 2026. Examples include [The Complete Herbal](https://www.gutenberg.org/ebooks/49513), [Mother’s Remedies](https://www.gutenberg.org/ebooks/17439), [Domestic Medicine](https://www.gutenberg.org/ebooks/74359) and [Practical Vegetarian Cookery](https://www.gutenberg.org/ebooks/69812). Consult each edition's record and full credits, the [machine-access guidance](https://www.gutenberg.org/policy/robot_access.html) and [mirror list](https://www.gutenberg.org/MIRRORS.ALL). The public package contains derived numeric observations and bibliographic records. It omits the full texts and the dynamic catalogue.

* The [screen](source_index.py) uses the marked body, blank-line paragraphs with terminal punctuation, editorial exclusions, 24–240 alphabetic tokens and a minimum proportion of alphabetic characters. It applies case folding, NFKD normalization, ASCII filtering and alphabetic tokenization. Within a title it keeps the first instance of a normalized paragraph only.
* Eleven titles supplied fewer than 175 eligible paragraphs. Eight other titles shared at least one complete normalized paragraph with a previously admitted title and were excluded. The overlap exclusion was selected after looking at overlaps, before any scoring. It cannot exclude paraphrases, unrecognized variants, shared recipes or other dependencies. No evidence of independent authorship is assumed.
* Eight books served only for development. The 80 held-out titles comprise 65 cookery and 15 health or plant-related works. Broad genre includes exposition. This convenience sample is not historically representative. All variants and readings of one book stay together. The inferential count is at most 80 titles, never 960 independent works.

### Layout and generators

The [generator](generate.py) fills the longest slots first. For a length of L lines requiring m paragraphs, sample m distinct remaining paragraphs uniformly from up to ceil(1.5m) nearest to 11L words with at least 5L words. Assign them in source order within that length stratum. Distribute any excess words one per line from the start. Extract positions 2–4 of the first and last virtual lines. Source sequence within strata approximates topical proximity. Paired lengths in words need not agree.

The [profile](results/profile.csv) describes the actual held-out choices. The median across titles of median paragraph length is 45 words, ranging from 42 to 75 across title medians. Median pair length ratio by title has a median of 1.0625. Median separation in the filtered sequence has a median of 7.75 paragraphs and a maximum title median of 60.5. The 1,050 endpoint tokens per title contain a median of 425.5 distinct types and 275.5 types occurring just once. We did not equate this rarity distribution to that of historical readings. A virtual sheet is a blocking device. It does not reproduce a scribe's line wrapping, language or production history.

| Label | Mechanism | What can survive |
|---|---|---|
| `source` | Windows from actual paragraphs, order intact | Lexical and topical dependence |
| `exchange` | Independently swap each pair's whole endings with probability 1/2, leave singles intact | Marginal windows, many original pairings by chance |
| `blocks` | Draw triples with replacement separately on both sides. For paired slots use the panel with probability 3/4 and the sheet otherwise. Use the sheet for singles. Splice with another draw at one of two cuts with probability 1/2. | Local vocabulary and copied fragments |
| `pool` | Shuffle the original paragraph's words, then extract the same disjoint windows | Original topic vocabulary, repetitions and some semantic cues |
| `formula` | Start from the exact blocks draw. Pair eight common opening words with eight disjoint frequent ending words in random order per book. With probability 1/2 per paragraph, insert one uniformly chosen pair into the centers of the two windows. | Real predictive dependence from a procedure alone |
| `planted` | Generate eight completely paired families of triples with disjoint side alphabets, different families within a trial | Strong software positive, separate from real texts |

The formula table uses full-book marginal word frequencies, with no fit to held-out pairings. This is a deliberately designed alternative. Rival conditions generate observations at the resolution of the visible windows. They do not simulate complete medieval books. One noisy version independently marks each visible occurrence with probability 0.1, using a second spelling of the same type. The noise schedule, slot draw and trial orders are shared where applicable. This is a stress test, without an estimate of actual transcription disagreement.

## Blinding and score

An internal custodian generated the seed and committed its digest. [keeper.py](keeper.py) generated anonymous datasets, shuffled their order, withheld the answer file, invoked the scorer in a fresh isolated local process, and released answers after the predictions had been committed to GitHub. Each fold holds out an entire sheet, independently permutes its opening and ending order in each trial, and remaps the vocabulary to arbitrary integer labels. The original positions, spelling, family, reading, book ID, seed, assignment key and sheet names are absent from scoring input. Training and query shapes remain visible. The frozen [scorer](score.py) has no cross-fold or cross-book state. The pieces share a machine, account and generator. This is procedural blinding.

For opening windows A and B and candidate endings X and Y, treat each as a set. Remove the intersection of the union of both starts and the union of both endings from **all four** sets. For each remaining pair u, v count the training paragraphs with u in the opening and v in the ending, once per paragraph. Define C(A,X) as the sum of those counts across A and X. The difference C(A,X) + C(B,Y) − C(A,Y) − C(B,X) determines direct versus crossed pairing. Zero means abstention. Unseen word types add zero. The baseline uses the same comparison with sizes of literal intersections before removing shared words.

On the eight development books the signed gap from the strongest rival was −0.23007 for joint counts and −0.24454 for adjusted weights. The declared rule picked the first. A two-letter prefix baseline was confined to development. All evaluation outputs use the frozen count and the literal comparator.

A correct choice scores 1, a mistake 0 and a tie 1/2. Average within each held sheet, then equally over sheets, then over titles. For each title and reading, [metrics.py](metrics.py) uses an integer convolution to enumerate the weighted fair-sign distribution conditional on abstention counts and sheet denominators. An upper tail of at most 0.05 in **both** readings gives one title alert. This is a fixed performance criterion. Overlapping training folds limit a formal significance interpretation. The two readings share source and assignments. Their probabilities cannot simply be multiplied.

The nominal limits were ≥64 real, ≤4 for each rival, ≥76 planted alerts. In addition, the lower one-sided 95% Clopper–Pearson limit for real alerts had to reach 0.80 and each rival upper limit had to stay at or below 0.05. With 80 titles these require ≥71 real and zero alerts for each rival. The real-book gain over literal matching had to be positive. All conditions were necessary. These limits apply to this fixed sample under a working independence assumption for titles. No comparisons were substituted after opening.

## Outcomes and interpretation

| Family | Base score | Altered spelling | Base alerts | Altered alerts | Both | Two-sided 95% interval for both |
|---|---:|---:|---:|---:|---:|---:|
| Source | 52.10% | 51.03% | 8 | 6 | 2 | 0.30–8.74% |
| Exchange | 52.09% | 51.97% | 5 | 9 | 4 | 1.38–12.31% |
| Blocks | 49.10% | 50.64% | 6 | 6 | 2 | 0.30–8.74% |
| Pool | 49.91% | 50.77% | 7 | 5 | 3 | 0.78–10.57% |
| Formula | 76.24% | 74.07% | 72 | 68 | 66 | 72.38–90.09% |
| Planted | 100% | 100% | 80 | 80 | 80 | 95.49–100.00% |

[Scores and counts](results/totals.csv) · [Intervals and one-sided limits](results/joint.csv) · [All readings](results/per_reading.csv) · [Descriptive subgroups](results/genres.csv)

The original condition has 1,190 correct, 1,076 wrong and 1,094 abstentions before noise. Raw counts ignore sheet weights. Literal overlap averages 52.60% and 52.31% across the two respective versions. Averaging each book's two differences, the count method loses 0.889 percentage points with a standard error of 1.181 points calculated across titles. It wins 39 times and loses 41 times. Excluding all T slots and refitting leaves only eight choices on six scored sheets, with mean real scores of 50.00% and 49.86%. This sensitivity check offers little precision.

A second point follows by set inclusion alone. If we relaxed the common per-reading alert cutoff, all 66 formula alerts would remain. Tightening it could retain at most two real positives. No single adjustment of that cutoff in the registered direction can satisfy even the nominal limits of 64 and four on these observations. This is a logical consequence of the two counts. We did not fit or test another cutoff.

The [paired breakdown](results/paired.csv) is descriptive and was added after opening. Two titles clear the cutoff both with original windows and with their artificial formulas, 64 only with formulas, 14 in neither condition, zero only with original windows. The two titles are [Mrs. Wilson’s Cook Book](https://www.gutenberg.org/ebooks/17438) and [Practical Vegetarian Cookery](https://www.gutenberg.org/ebooks/69812). The French report gives all four scores for each one. The formula arm passes on 55 of 65 cookery and 11 of 15 health or botanical books. The original arm passes on 2 and 0 respectively. A detection in an artificial arm is a false alert for attributing the effect to an authentic passage. The imposed association itself is genuine.

Reversing the sequence of all words strictly between the first and last virtual lines changed all 14,000 source paragraphs. All 320 input comparisons across 80 titles, two readings and two layouts remained identical. This invariance follows directly from the window design. It shows why no detector using only these inputs can establish the coherence of the hidden text. The result does not estimate the prevalence of formulas, imitation or semantic content in the Voynich manuscript.

## Replay

Run from the folder containing this file. The core calculation uses the Python standard library. The original evaluation used CPython 3.13.12. A later replay under CPython 3.14.6 reproduced the prediction digest. A replay checks the published work on already opened observations.

```sh
python3 -I -B replay.py
python3 -I -B replay.py --folds
```

The first command checks the [archived file hashes](MANIFEST.sha256), verifies the [20 frozen files](FREEZE.sha256), runs nine unit tests, verifies the published hashes, reopens the answers and recomputes the decision, intervals, paired table and aggregate scores. The second also reconstructs all 17,280 folds and every original anonymous input hash, and checks the two scorers. It needs no download or original transcription. [audit.py](audit.py) was written separately from the protocol before the release of the answers. [The audit](results/audit.json) reconciles 40,320 full choices and 7,680 reduced choices, and as many literal comparisons. Numerical agreement is internal. Both implementations rely on the same data preparation.

[Numeric windows](opened/windows.u16.gz) were added **after** opening for offline checking. They are pre-mask type ranks within each condition and reading. The gzip stream expands to 960 frames of 175 slots × 6 big-endian unsigned 16-bit integers. Order is validation roster, generator family order, clean then stressed, sorted slot, opening then closing. The decompressed SHA-256 is `d346187d72597a12debd3eeb6cd8195f7ad60c1ba7d7022a80544c29173a9f46`. [masks.py](masks.py) recomputes the fold-specific permutations and checks each record against the anonymous digest committed before opening. The ranks cannot verify the choice of source paragraphs by themselves. The [final manifest](MANIFEST.sha256) lists all study files except itself.

### Optional replay from the original books

Use an external local directory with regular files named by Project Gutenberg number, for example `17438.txt`. The following commands check local sources. Only the explicit `--fetch` option enables HTTPS retrieval. The downloader uses the pinned mirror, refuses redirects and checks size and SHA-256 before saving. Follow local reuse terms and mirror access rules. Later editions may differ. A mismatch requires the original version, never a silent replacement.

```sh
python3 -I -B get_texts.py /path/to/books --set retained
python3 -I -B replay.py --originals /path/to/books --folds
```

To acquire missing permitted texts first, use `python3 -I -B get_texts.py /path/to/books --set retained --fetch`. With the 80 validation titles alone, use `python3 -I -B replay.py --validation /path/to/books`. With all 88 retained titles, `--originals` also reproduces development. Both source modes regenerate the original evaluation stream and [check the profiles, assignments, interior reversal and both implementations](verify_folds.py). They require temporary space and a writable copy of the study folder for the custodian's isolated working directory.

Rebuilding the initial source screen requires all 107 exact texts and the original `pg_catalog.csv` whose digest is fixed in [source_index.py](source_index.py). The live catalogue changes. The eight development and 80 validation inputs are already indexed in [sources.csv](sources.csv). For the separate historical layout check, use the full base checkout in place of `../..` when working from a standalone copy.

```sh
python3 -I -B source_index.py /path/to/all-candidates | cmp sources.csv -
python3 -I -B planning/inventaire.py ../.. | cmp planning/paires.csv -
python3 -I -B layout.py ../.. | cmp layout.json -
```

The original 107 files and catalogue reproduced the roster locally. Both layout commands reproduced the committed files. The retained originals reproduced development, masked predictions, choices, profiles and decision. A second local Python version reproduced the evaluation digest. No historical solver or older study was rerun. [report_fr.py](report_fr.py) is an optional renderer using ReportLab, Poppler and local fonts. Run it in a copy. Font differences may change the layout and binary hashes.

Alex Bouchard proposed the question and the stop rule. OpenAI Codex prepared the study, code, reports and internal checks with separate AI roles for custody and a second implementation. No outside reader validated the analysis. No third-party research code was executed as part of the statistical test.
