# S162 · Testing an upside-down Hebrew reading

16 December 2026 UTC · [French report](RAPPORT.md) · [Sources, coordinates and rights](SOURCES.md) · [Output hashes](RESULTATS.csv)

The proposal concerns a half turn relative to the drawing without mirroring. A subsequent right-to-left reading preserves the within-group order in the conventional EVA line. This order maps `s,h,y` to he, bet, tet. It reverses the progression of lines in a block. Pixel orientation, characters, word boundaries and the direction of the scribe's hand are different variables.

## Timing and status

The screenshot, the general appearance and repetitions, the two transcriptions, earlier Hebrew studies and prominent word endings were known. This is a test of consequences of a supplied hypothesis. There is no claim to an unexposed Voynich corpus, external preregistration or an external validation of a translation.

The [initial plan](methods/PLAN.md), [decisions](methods/DECISIONS.md), [implementation notes](methods/DETAILS.md) and [lexical rule](methods/WORD.md) were local notes before their relevant evaluations. The training run was already under way when the decision sheet was written. L and E were motivated by the preceding results. Their local protocol snapshots were taken before the corresponding contrasts, at 20:36 and 20:48 UTC respectively. The [layout rule](methods/LAYOUT.md), [bound](methods/BOUND.md) and [selection](inputs/selection.json) have the same content as those local snapshots. Public commits were assembled later and do not provide prospective external registration. The author's public handle and private machine metadata are omitted.

The rule for each branch was to stop the corresponding inference if the necessary control failed. V's same-book discrimination worked, but its external word control failed. The same-book application is reported for that limited task only. K and T have separate text-based controls. No OCR predictions were used to fit a substitution or populate the vocabulary.

## T · Implication of one letter

[terminal.py](methods/terminal.py) verifies IVTFF hashes, limits the material to P0, omits ff. 80 and 81, strips only the start and end paragraph tags in the strict sample, requires identical lowercase dot-separated fields in both readings of the same locus and removes any strict line with the token `shy`. This leaves 858 lines on 91 numbered physical leaves. Count 3–8 character groups pooled and by each length. The two broader secondary counts use the project's comma-joined convention. The narrower sample is selected for agreement and is not an unbiased sample of the original manuscript. Neither edition is independent of the other.

Sefaria titles are chosen by metadata, not at random. The main body is taken from `text`, selecting the empty key if present. Strip tags, decode HTML entities, decompose compatibility forms, remove combining marks, remove quotes between Hebrew letters, and extract runs of letters. The text implementation uses NFKD followed by mark removal. The earlier shorthand NFKC applies to the HTR references, where letters and whitespace are kept. T retains all 27 printed forms. K and E collapse the five special final shapes into their base letters. Each T work must have 2,000 eligible words. The ten qualifying texts yield 237 full non-overlapping blocks of 1,000 words and extra tails used only for whole-work counts. The remaining work stays in [T_controls.csv](results/T_controls.csv) and the dictionary.

A fixed 5% ceiling rejects the specified terminal mapping in the main sample and at every eligible length. The empirical limit is deliberately loose. The negative control substitutes the final *he*, chosen on the Or. 10037 training pages, for *tet*. T uses a seeded random one-to-one substitution for the 27 forms. The untouched baseline, ten planted spellings per 1,000 and thirty per 1,000 are paired conditions on each block. Correct assignments retained are 236, 235 and 230. The wrong frequent ending was rejected every time. The last condition is secondary. One draft of the code allowed up to 10% wrong admissions despite the written 5%. The correction to 5% left the output files byte-identical. The 5% rule is an operational comparison, not a theorem about all Hebrew texts.

## K · Lexical consistency

[words.py](methods/words.py) folds the 1,294,081 nonempty S127 reference tokens and all 289,117 new T tokens into a set of 115,612 types, without language-model scoring. Blank separators in the older file were removed. Counting a blank as an extra type in an initial check had no effect on any nonempty match. The exact spelling occurs 13 times in the S127 reference, zero times in the T sample, zero times in the normalized HTR material. These are standalone tokens. This diagnostic is sensitive to prefixes, orthography and genre.

The seven groups from f88r.11 impose the following partial consonant patterns, where the bracketed letter names are forced. Unknowns with the same EVA character must agree, and different unknowns must be different only under the injective rule.

| Group | Partially constrained positions |
|---|---|
| `yokeody` | tet, o, k, e, o, d, tet |
| `cheom` | c, bet, e, o, m |
| `qoor` | q, o, o, r |
| `cheeb` or `chees` | c, bet, e, e, b or he |
| `ykeor` | tet, k, e, o, r |
| `shy` | he, bet, tet |
| `sam` | he, a, m |

In the injection case, 63 candidates for the left neighbour and 192 for the right survive individual constraints. Filtering jointly for eight distinct symbols plus the unused bet yields 7,037 pairs. The many-to-one case gives 141 × 260 = 36,660. These are exact counts of local assignments, without scoring or a grammaticality claim. For a full line, the search is capped after two completions or 500,000 attempts and distinguishes budget exhaustion. Here the root has no legal match for the first group even under the weaker map. No branch cap is needed to reject this finite dictionary.

For each of 11 T texts take 20 disjoint seven-word windows, under new seeded permutations. Also insert the anchor at position six of each window, retaining the original as a paired comparison. Add one authentic three-word neighbourhood. Checks require admission of every gold solution, discovery of at least one completion and rejection of a deliberately contradictory double reading. These controls are **in vocabulary** and do not measure translation accuracy.

## V · Pixel evidence

[prepare.py](methods/prepare.py) reads PAGE or ALTO polygons, suppresses background variation, masks and normalizes line patches to 32 pixels high. Hebrew column ground truth must have 6–85 normalized characters and fit the CTC frame budget, with extra frames for repeated characters. The 34 training pages contribute 2,562 lines, the next 8 give 606 development lines and the last 20 give 1,531 test lines. Latin data come from 24 pages of five manuscripts. Fixed masks in [apply.py](methods/apply.py) use the Allen boxes with half-open endpoints. In native pixels, the context extends 4 left/up and 5 right/down, with the union mask extending 3 and 4 respectively. These asymmetric margins are properties of the implementation. The same masked pixels are rotated.

[reader.py](methods/reader.py) fits a 325,053-parameter convolutional CTC recognizer from scratch, seed 881227, on CPU. The network reverses the time axis for right-to-left reading. There is no lexical correction. Select the best development character error over 36 epochs, here epoch 28. [validate.py](methods/validate.py) measures unit edit distance including spaces and uses the mean probability at nonblank, nonspace run peaks, assigning zero below six emitted letters. The 10th percentile of the 599 development lines of normalized width at least 125 is 0.968366. This internal confidence score is not a probability of Hebrew.

The 1,531 test lines have 1,440 edits in the correct orientation and 45,346 edits after rotation, over 55,686 reference characters. All 1,519 long lines prefer the correct orientation, 1,337 are accepted. No incorrect orientation and no long Latin line in either orientation passes. Each target letter clears 80% precision and recall on its own. The word itself is absent from these test pages. On a genuine instance in the Leningrad Codex, the greedy prediction is `מבפ`. Neither the row nor the three-word crop rescues the literal spelling. One genuine failure outside the training style prevents a general exclusion. [Control record](results/V_checks.json)

Use only aligned lines with all ZL boxes on one image and increasing horizontal centres. Limit ordinary rows to the first twelve per numbered folio by scan and line order before the confidence-width cut. Of 858 rows, 259 lack boxes, 4 disagree with the register and 122 exceed the cap. Of the remaining 473, 466 have adequate width. The film line and individual group probes are separate. The best whole-line confidence on those 466 is 0.855845 unturned and 0.824929 turned. At f88r.11 it is 0.659095 and 0.696049, respectively. A larger value below threshold is not a decision. The 63 probes include 62 automatic annotations and one owner-traced annotation. A short word has no independent confidence test. See [alignment coverage](results/V_inclusion.csv), [the five missing regions](SOURCES.md) and [forced outputs](results/V_target.csv). None of the strings prefixed `unverified_output` should enter a translation.

## L · Vertical progression

The additional [rule](methods/LAYOUT.md) and [implementation](methods/layout.py) compare adjacent spans around physical breaks. A vote requires a difference of at least 15% of the longer row. On the 28 non-training pages of the Hebrew book, ten of fifteen heading windows vote, all correctly. Ordinary windows give 78 versus 80 with 1,893 abstentions. Heading widths and intervals across an illustration are not interchangeable processes.

Of 159 H, B and P faces, 156 can be examined geometrically. Thirteen gaps survive the criteria including three pilot gaps. Of ten remaining gaps on nine leaves, five leaves vote down, one up, three abstain. Six informative leaves fall short of twelve. The apparent 5/6 ratio does not license a direction. The [inspection strips](results/L_crops.csv) were checked after counting. Examples f4v and f89r1 are consistent with ordinary downward progression. On f32r.5–6 the plant limits horizontal space. At f16r.4 and f42r.6 the P0-only filter skips intervening centred Pc rows. Labels and plants also intervene on f88v and f99r. No post hoc votes were changed. A genuine rotated label on [f72r1.9](../2026-12-15-retour-de-plume/RAPPORT.md#L36) is local evidence. [S89](../2026-12-14-gestes-du-scribe/RAPPORT.md#L45-L48) also gives examples where stroke order can differ under identical simulated pixels. Neither result establishes how the scribe held f88r.

## E · A necessary condition for any fixed terminal map

This exploratory extension follows T. [Protocol](methods/BOUND.md) · [Implementation](methods/bound.py) · [Decision data](results/E_decision.json).

For each nonempty encoded group suppose that its last character determines the final plaintext letter in one corresponding word. The interior, word lengths and multiple source characters for one letter are unrestricted. Let C(k) be the number of occurrences in the k largest source classes. All these occurrences must produce at most k distinct final letters, so they cannot outnumber the k most frequent final letters of the plain text. The four limits p(k) are 0.35, 0.55, 0.70 and 0.82. These are assumptions about the broad comparison class. The counting argument conditional on them is exact.

At fixed size N the necessary exception count is at least the largest positive excess of C(k) over floor(N × p(k)). If all known endings remain and only new groups may be added, the lower bound is instead the largest positive value of ceil(C(k) / p(k)) − N. Do not add correlated excesses. [verify.py](methods/verify.py) also enumerates all 256 functions on a four-symbol toy alphabet including collisions.

The broader edition totals over P0 allow a new word at every uncertain comma and count only one known outer edge per fully readable dot field. The strict series uses all lengths on T's mutually agreed rows. This is conservative over recorded ambiguities only. The rule fails on the last character in all three series. The first character in the opposite convention passes. Some strata pass on their own, including ZL hand 1 and sections H and P. This is a pooled constraint on one global rule. It cannot exclude a different system in a section, context-dependent endings, composite graphemes, false spaces, atypical plaintext or an uninformative marker.

Every additional title is capped at its first 100,000 words. Sefer Yetzirah (1,700 words) is shown outside the main comparison. The 29 eligible works and every one of the 661 complete blocks meet the four limits. Splitting each plaintext letter across three exclusive signs with probabilities 70/20/10 and scrambling the word interior passes on every block. Replacing every other final with the same marker violates the limit on all 661. Shuffling final symbols among words also preserves the histogram perfectly, despite damaging the true assignments. A surviving histogram cannot recover a key.

## Reproduction

For an offline check in a clean checkout, run from this study folder with ordinary Python 3.12 or newer, without optimization.

```sh
python3 -B methods/verify.py
view="$(mktemp -d)"
python3 -B methods/concordance.py ../.. html > "$view/concordance.html"
```

The checker authenticates the 34 output files and both original transcription files, re-parses all 7,479 P0 rows across editions, reconstructs the strict subset, recalculates the concentration bounds and checks tables. No access to the network, raw images, trained weights or numerical packages is required. The concordance also accepts `tsv` or `json`. It uses seven selected labels and 157 sequence–prose-locus pairs covering 156 distinct prose loci. A shared locus does not imply matching word counts.

For a complete run use a fresh scratch copy. Set `N1_REPO` to the full checkout and `N1_S127` to the directory prepared by the [S127 recipe](../2026-12-15-ordre-des-mots/METHODS.md). Only `books127.py` and its input preparation are required from that earlier pipeline. Use a scratch checkout for it because it also writes tables. Nine per-book .words files and `reference.words` are needed. The reference SHA-256 is `7842958058002eedd5fa44bf8f7cc4fd5857258eaba16efed6b0f1dbdb16e4c0`.

The measured environment was Python 3.12.13, NumPy 2.2.6, OpenCV 4.12, PyTorch 2.9.1 on Apple silicon CPU, Poppler pdftoppm 26.07.0 and FFmpeg 8.1.2. See [inputs and rights](SOURCES.md) before retrieving anything. If already provisioned, omit `--fetch` to check existing files only. Use `N1_YALE` for a flat directory of JPEGs named by OID or archive basename. The optional Yale acquisition checks the full set of 213 images. Only the relevant views are scored.

```sh
# Start in the checkout's study folder with N1_S127 set to an absolute directory.
export N1_REPO="$(cd ../.. && pwd)"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=4
study="$(pwd)"
run="$(mktemp -d)"
cp -R methods inputs RESULTATS.csv "$run/"
cd "$run"
mkdir work results
export N1_YALE="${N1_YALE:-$run/yale}"
python3 -B methods/fetch.py texts --fetch
python3 -B methods/fetch.py controls --fetch
python3 -B methods/fetch.py yale --fetch
python3 -B methods/prepare.py train dev latin
python3 -B methods/reader.py 36 reader
python3 -B methods/terminal.py control
python3 -B methods/terminal.py evaluate
python3 -B methods/validate.py
python3 -B methods/apply.py
python3 -B methods/words.py
python3 -B methods/layout.py control
python3 -B methods/layout.py evaluate
python3 -B methods/panels.py
python3 -B methods/bound.py control
python3 -B methods/bound.py evaluate
python3 -B methods/verify.py --sources
diff -qr "$study/results" results
```

The optional source audit independently tokenizes the 41 exports and recounts T, the K neighbourhood and all E blocks. The image and historical source downloads are not needed for that step. A clean second run on this machine, reusing the frozen model, matched all 34 files byte for byte. A separate rerun of all 36 training epochs, with the same seed and freshly prepared arrays, selected epoch 28 again and reproduced the checkpoint (SHA-256 e0258e1305aedba801b95bb062dbcdb40fb8171926f6b88d500d6f6557248f71) and all V outputs exactly. This is numerical reproducibility on one machine, with the same observations. Floating point values and checkpoint hashes can differ across systems. Keep any differences, check the frozen model and compare outcomes rather than changing thresholds or replacing the reference manifest. Model weights and full source images are excluded from this repository. This audit is by the same author.
