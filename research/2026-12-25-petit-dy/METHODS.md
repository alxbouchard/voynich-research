# Methods · A lone `dy` at the line end: was it part of the word before?

**Published before the deciding words are opened.** [Protocol, in French](PROTOCOLE.md) · [Program](dy.py) · [Second program](recompte.py) · [Trials with a known answer](ESSAIS.json)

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

## Commands

Python 3.9 or later, standard library only, no network, about one minute on four cores. From this folder:

```sh
python3 -B dy.py --essais        # known answers
python3 -B recompte.py --essais  # second program, references only
```

Once this page is published, and only then:

```sh
python3 -B dy.py                 # RESULTAT.json
python3 -B recompte.py
```
