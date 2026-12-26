# Methods · A lone `dy` at the line end: was it part of the word before?

**Published before the deciding words were opened.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Program](dy.py) · [Second program](recompte.py) · [Added afterwards](apres_coup.py) · [Trials with a known answer](ESSAIS.json) · [Results](RESULTAT.json) · [Counts added afterwards](APRES_COUP.json)

**Result.** *Mostly whole* (*surtout entier*), for scribes 1 and 2 together and for each of them. In general, this `dy` was not the end of a split word: it came after a complete word. Nothing is said about scribe 3. Details are in [Results](#results). Apart from these lines, that section and the end of *Commands*, this page is the one published in commit `d495e52c`.

## What was seen before publication

- The places of the lone `dy`: scribe, sheet, line end or inside, kind of space.
- Everything else in the text, for the two references below.
- At least four of the deciding words, all by scribe 1. Earlier reports of this repository already quote them: f15r line 5, f18v line 7, f56r line 17 and f100v line 16. The answer is also given without these four.
- A first version of `dy.py`, never published, used some of the deciding words in the references: those that themselves end in `dy`, and those that begin with `d`. The second program found it. They were taken out and the trials were run again.
- While testing the second program, its author compared counts made on a fake text with `ESSAIS.json`. Only the number of differences was printed, not the words.

The excess of lone `dy` at line ends comes from [issue 56](https://github.com/alxbouchard/voynich-research/issues/56). We found no earlier test of its cause in this repository, in its GitHub issues or in web searches. Bowern and Lindemann (2021, *The Linguistics of the Voynich Manuscript*) may already raise the question. A search extract suggests it, but we could not open the article.

## Text

Transcriptions ZL and IT, read with `regles.py`, the reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): paragraph text (`P0`), hands of Lisa Fagin Davis, folded sheets. Where a transcriber gives two readings, `[a:b]`, the first is used. A sign is one of `cth ckh cph cfh ch sh` or a single EVA letter. In ZL a comma marks a doubtful space; IT has none.

A word is *at the end* if it is the last of a line and the next line continues the same paragraph. It is *inside* if it is not the last of its line. Other last words are left out. So are words with an unreadable sign (`?`, `*`) or with a code such as `@192;`. This holds for both words of a pair. Braces and apostrophes are ignored.

## Three families of words, for each scribe

- **Cases.** The word just before a word that is exactly `dy`, when no drawing stands between them. The decision uses those whose `dy` ends a line and follows a sure space. If that word is itself a lone `dy`, it counts like any other, by its last sign.
- **Split.** Words of more than two signs that end in `dy`, inside the lines, with their last two signs removed.
- **Whole.** Words just before another word that begins with `d`, at the same place as the cases (at the end, the last word begins with `d`). The space between them is sure or doubtful. No drawing stands between them.

The word just before a lone `dy` is never used in the last two families: neither as a word in `dy`, nor as the word in `d`.

## Share of split words

Each word is reduced to a class. With counts `c` (cases), `a` (split) and `b` (whole), the frequencies are smoothed over the classes seen in any of the three: `p = (a + 0.5) / (sum of a + S/2)`, `q = (b + 0.5) / (sum of b + S/2)`, where `S` is the number of classes seen. The share is the `x` between 0 and 1 that maximises the sum of `c · log(x·p + (1 − x)·q)`. For several scribes together, `x` is common; `p` and `q` stay those of each scribe.

This is done twice, with two readings of the word:

- **Last sign.** The class is the last sign.
- **`n`, `y` or `m`.** Only two classes: the word ends in one of these three signs, or it does not.

The second reading guards against a trap. `ol` is a whole word, and also what remains of `oldy`. If scribes split mostly after `l` or `r`, the first reading alone would say *whole* by mistake. In ZL, 2.0 % (scribe 1) and 0.3 % (scribe 2) of the split words end in `n`, `y` or `m`, against 55 and 76 % of the whole words.

**Margin.** 10,000 times, the sheets of each scribe are drawn at random with replacement, with their cases and their two references. In each draw, `S` counts the classes present in that draw. A draw without any case is left out. The margin runs from the 2.5th to the 97.5th percentile.

## Decision

- *Mostly split* (*surtout coupé*): the whole margin is above one half. *Mostly whole* (*surtout entier*): below. Otherwise *undecided* (*indécis*).
- Below 10 cases, or 4 sheets with a case: *too few cases* (*trop peu de cas*).
- Four calculations: two readings, in ZL and in IT. An answer is given only when all four give it. Otherwise *undecided*, or *too few cases* if one of them says so.
- The answer of this study is that of scribes 1 and 2 together. It holds for these lines as a whole, not for each scribe. The answer of each scribe is also given. If one is *mostly split* and the other *mostly whole*, there is no common answer, and `décision` says so. This last rule applies to the main answer only, not to the answers without some words or sheets (below).

`dy.py` writes these answers itself, under `décision`.

## Trials

For each row, 100 sets of cases, as many as there are lone `dy` (ZL 23 and 19, IT 43 and 30). The words are drawn from half of the sheets of IT. The cases of ZL are the first of them: in the manuscript too, the 42 cases of ZL are all cases of IT. The references of each edition come from the other half of the sheets. Each margin uses 200 draws.

Scribes 1 and 2 together. Each cell gives *whole* / *undecided* / *split*, out of 100:

| Fabricated truth | Right answer | Last sign only | Both readings |
|---|---|---:|---:|
| No split word | whole | 100 / 0 / 0 | **96 / 4 / 0** |
| No split word, real last words of lines | whole | 100 / 0 / 0 | **96 / 4 / 0** |
| No split word, ten times more words in `l` | whole | 96 / 4 / 0 | **0 / 100 / 0** |
| A quarter split | whole | 73 / 27 / 0 | **41 / 59 / 0** |
| Half split | undecided | 1 / 98 / 1 | **0 / 99 / 1** |
| Half split, ten times more often after `l r s n y m` | undecided | 97 / 3 / 0 | **11 / 89 / 0** |
| Three quarters split | split | 0 / 30 / 70 | **0 / 43 / 57** |
| All split | split | 0 / 0 / 100 | **0 / 0 / 100** |
| All split, words taken at line ends | split | 0 / 26 / 74 | **0 / 26 / 74** |
| All split, ten times more often after `l r s n y m` | split | 40 / 60 / 0 | **0 / 100 / 0** |

One scribe alone has fewer cases. With no split word, the answer is *whole* 41 times out of 100 for scribe 1 and 87 for scribe 2. With all words split, it is *split* 82 and 96 times.

With both readings, no set where every word was split was called *whole*, and no set without a split word was called *split*. A mark added after the end of the line would also be read as *whole* (second row).

## Published without a decision

- The same shares inside the lines, after doubtful spaces, for scribe 3, for the three scribes together, and with split words taken at the line ends.
- A third clue. In the same scribe's paragraph text, outside the sheet, is the form read more often alone, or joined to `dy`? A tie, or a form never seen, is a third class. Every readable word counts, including the last word of a paragraph. Words just before a lone `dy` do not. This clue separates the two families well for scribe 2 and poorly for scribe 1.
- The decision without the four words already quoted.
- The decision with one sheet removed, for each sheet that has a case in ZL or in IT. Its cases and its references are taken out of both editions. 10,000 draws each time.
- The list of all the words.

## Seen while preparing

Words that end in `dy` without a space are not the same at line ends. There, 38 % (scribe 1), 23 % (2) and 26 % (3) have `y`, `l`, `n`, `r` or `s` before `dy`, like whole words (ZL). Inside the lines: 16, 3 and 1 %. So `dy` may also be joined to a whole word at a line end. This was not planned and has no test yet.

## Limits

- The space is the transcriber's decision. A familiar word such as `chedy` may have been written without it, which would push the answer towards *whole*. The two editions can share this habit.
- If half of the words were split, ten times more often after `l r s n y m` than elsewhere, the answer would wrongly be *whole* about once in ten.
- *Whole* covers two cases that this test cannot separate: a small group of its own, or a small piece added to a complete word. It does not say what this `dy` was for, nor that the scribe added it to finish the line. A lone `dy` is also written inside the lines.
- The question bears on 2 lines out of 100, and on two scribes.
- Claude (Anthropic) wrote and checked this study. No human has reviewed it.

## Results

*Added after the computation.*

**Order of events, 25 December 2026, UTC.** The protocol was committed as [`d495e52c`](https://github.com/alxbouchard/voynich-research/commit/d495e52c19773afb48411157e281620aea2ca80b) at 05:12:30, pushed, and compared with the online files. Then `dy.py` ran from a clone of that commit, from 05:12:50 to 05:13:09. The second program ended at 05:13:19.

**Answer: *mostly whole* (*surtout entier*)** for scribes 1 and 2 together, for scribe 1 and for scribe 2. This is what we expected. Share of split words, in %, with its margin:

| Calculation | Scribes 1 and 2 | Scribe 1 | Scribe 2 |
|---|---:|---:|---:|
| ZL, last sign | 0.0 [0.0, 5.2] | 1.1 [0.0, 12.2] | 0.0 [0.0, 0.0] |
| ZL, `n`, `y` or `m` | 0.0 [0.0, 14.2] | 0.0 [0.0, 9.6] | 3.3 [0.0, 31.3] |
| IT, last sign | 0.0 [0.0, 6.0] | 1.1 [0.0, 9.9] | 0.0 [0.0, 7.9] |
| IT, `n`, `y` or `m` | 1.5 [0.0, 20.9] | 0.0 [0.0, 10.5] | 10.4 [0.0, 37.4] |
| ZL, cases (sheets) | 42 (25) | 23 (17) | 19 (8) |
| IT, cases (sheets) | 73 (32) | 43 (22) | 30 (10) |

The answer stays the same without the four words already quoted, and without any one of the sheets (32 for the two scribes together, 22 and 10 for each). The second program finds the same words, cases, shares and answers. Its margins come from other random draws and agree within the tolerance set in `recompte.py`.

A margin of [0.0, 0.0] does not mean certainty. All 19 words of scribe 2 in ZL end like whole words, so no draw can give anything else. With so few words, a share of 10 % (likelihood) to 18 % (exact binomial bound) is still possible.

A simpler view of the same words, by their last sign:

| Words that end in `e`, `o`, `ch` or `sh` | Before this `dy` | Split by us, inside, % | Split by us, line ends, % | Whole, % |
|---|---:|---:|---:|---:|
| ZL, scribe 1 | 1 of 23 | 81.3 | 57.8 | 2.7 |
| ZL, scribe 2 | 0 of 19 | 95.7 | 73.3 | 0.0 |
| IT, scribe 1 | 2 of 43 | 81.6 | 58.2 | 3.2 |
| IT, scribe 2 | 1 of 30 | 95.3 | 74.1 | 0.0 |

**Announced, without a decision.** Scribes 1 and 2 together. A star marks an *undecided* result.

| Scribes 1 and 2, share of split words, in % | Cases | Last sign | `n`, `y` or `m` | Seen elsewhere |
|---|---:|---:|---:|---:|
| ZL, line end, sure space (the decision) | 42 | 0.0 [0.0, 5.2] | 0.0 [0.0, 14.2] | 0.0 [0.0, 0.0] |
| IT, line end (the decision) | 73 | 0.0 [0.0, 6.0] | 1.5 [0.0, 20.9] | 0.0 [0.0, 0.0] |
| ZL, the same, split words taken at line ends | 42 | 0.0 [0.0, 5.9] | 0.0 [0.0, 15.5] | 0.0 [0.0, 3.2] |
| IT, the same, split words taken at line ends | 73 | 0.0 [0.0, 7.4] | 2.0 [0.0, 22.7] | 0.0 [0.0, 0.0] |
| ZL, line end, doubtful space | 23 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| ZL, inside, sure space | 96 | 1.1 [0.0, 4.9] | 0.0 [0.0, 15.7] | 1.6 [0.0, 10.1] |
| IT, inside | 118 | 0.5 [0.0, 3.3] | 0.3 [0.0, 16.2] | 0.1 [0.0, 4.8] |
| ZL, inside, doubtful space | 34 | 0.0 [0.0, 10.8] | 22.0 [0.0, 55.4] * | 4.1 [0.0, 20.6] |

So the word before a lone `dy` is mostly whole inside the lines too, after a sure space. The line end has more of these `dy`. Whether they are of the same kind was not tested. Scribe 3 has too few cases, 3 in ZL (`qokar`, `qofain`, `chcphy`) and 9 in IT (`qokar`, `okey`, `qofain`, `dal`, `alo`, `oty`, `oteey`, `okal`, `chcfhy`).

### Added after the result

`apres_coup.py` writes `APRES_COUP.json`. These counts explain; they decide nothing. They were chosen after the words had been read.

**The word before this `dy` begins rather like a next-to-last word.** Lines of three words or more, in a paragraph that continues. Lines that end in `dy` are left out of the two references. Margins: 2,000 draws of sheets.

| Scribes 1 and 2, out of 100 | Text | Before this `dy` | Last words | Next-to-last words |
|---|---|---:|---:|---:|
| end in `m` or `g` | ZL | 2.4 [0.0, 8.6] | 14.9 [11.7, 18.7] | 2.1 [0.9, 3.7] |
| end in `m` or `g` | IT | 2.7 [0.0, 9.1] | 15.1 [11.9, 19.0] | 2.0 [0.9, 3.5] |
| begin with `q`, `ch` or `sh` | ZL | 42.9 [27.8, 58.5] | 24.2 [21.4, 26.8] | 39.2 [34.4, 44.3] |
| begin with `q`, `ch` or `sh` | IT | 42.5 [29.7, 54.5] | 24.4 [21.7, 27.0] | 39.2 [34.3, 44.2] |
| end in `dy` | ZL | 14.3 [3.1, 23.4] | 12.3 [9.4, 15.0] | 18.0 [11.4, 24.2] |
| end in `dy` | IT | 16.4 [9.1, 23.8] | 12.0 [9.2, 14.6] | 17.9 [11.4, 24.0] |
| begin with `a`, `d`, `l` or `r` | ZL | 33.3 [18.4, 48.9] | 32.6 [29.7, 35.6] | 22.7 [20.1, 25.5] |
| begin with `a`, `d`, `l` or `r` | IT | 24.7 [13.8, 36.2] | 32.8 [29.6, 36.2] | 22.2 [19.7, 25.0] |
| *number of words* | ZL | 42 | 2046 | 1973 |
| *number of words* | IT | 73 | 2050 | 1974 |

If this `dy` were a piece added to the last word of the line, the word before it would be that last word. Last words begin with `q`, `ch` or `sh` less often than next-to-last words. On this count the word before this `dy` looks like a next-to-last word, which points to a small word of its own.

The clue is weak. The method of this study, applied to all first signs, gives the share of these words that begin like last words: 0 [0, 76] % in ZL, undecided, and 0 [0, 28] % in IT. The rarity of `m` and `g` proves nothing: before a `dy` joined to a word at a line end, they stand 0 times in 252 (ZL) and once in 245 (IT). The other two traits do not decide. The cases of ZL are also cases of IT, so the two editions are not two proofs.

**Not just any small word comes to the line end.** Words of one or two signs, scribes 1 to 3 together. In brackets, the number expected if the words of each line were shuffled. A dash: fewer than five expected.

| Word | `am` | `dy` | `d` | `al` | `cthy` | `y` | `s` | `ol` | `ar` | `shy` | `or` | `r` | `chy` | `l` | `o` | `cho` | `sho` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL, seen (expected) | 45 (5.5) | 72 (22.6) | 10 (5.0) | 27 (15.3) | 23 (12.4) | 31 (19.7) | 30 (28.3) | 37 (43.5) | 21 (24.4) | 7 (10.0) | 15 (28.9) | 6 (11.5) | 6 (13.9) | 1 (12.2) | 1 (10.6) | 1 (6.9) | 0 (12.6) |
| IT, seen (expected) | 46 (5.5) | 82 (22.5) | – | 32 (15.0) | 24 (13.4) | 16 (10.7) | 32 (21.8) | 42 (43.3) | 19 (21.7) | 7 (10.5) | 13 (26.8) | 5 (6.5) | 6 (13.5) | – | – | 1 (6.0) | 0 (13.0) |

**What stays open.** What this `dy` was for. Whether the space is really there: the photographs were not used. Whether `dy` was also joined to complete words at line ends (see *Seen while preparing*).

## Commands

Python 3.9 or later, standard library only, no network, about one minute on four cores. From this folder:

```sh
python3 -B dy.py --essais        # known answers
python3 -B recompte.py --essais  # second program, references only
```

Once this page was published, and only then:

```sh
python3 -B dy.py                 # RESULTAT.json
python3 -B recompte.py
python3 -B apres_coup.py --verifier   # added afterwards: recounts and compares with APRES_COUP.json
```
