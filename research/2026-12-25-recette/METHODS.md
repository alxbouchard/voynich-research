# Methods · The recipe: are a few simple gestures enough to write like the scribes?

**Published before the closed sheets were opened.** [Report, in French](RAPPORT.md) · [Results](RESULTAT.json) · [Protocol, in French](PROTOCOLE.md) · [Program](recette.py) · [Second program](recompte.py) · [Trials](ESSAIS.json) · [Later calculations](apres_coup.py) and [their output](APRES_COUP.json)

**Result.** Test A: *undecided*. Test B: *yes* for hands 4 and 5, narrowly, and *yes* for hand 3. The recipe finds 9 of 11 rules in hand 1, 11 of 11 in hand 2 and 8 of 10 in hand 3, six of them dictated. Apart from this line, the links above, [Results](#results) and the last command, this page is the one published in commit `af34f20f`.

## Idea

The repository has [eleven rules](../../docs/REGLES_DES_SCRIBES.md) of writing. An imaginary scribe who knows only a few gestures fills the manuscript's own layout. We then count which rules appear, and which of them had not been dictated. Two regularities were noticed on the way. They are the only real tests here: A (the link between words comes from habits inside words) and B (`q` opens a line mostly under a short sign).

## What was seen before publication

- **The eleven rules**, in hands 1, 2 and 3, on all their sheets ([study 163](../2026-12-22-regles-des-scribes/METHODS.md) and later ones). The score of the recipe is therefore descriptive, not predictive.
- **First signs of all lines of hands 1 and 2**, study and closed sheets. The two groups of signs of test B were made from these counts. Share of lines opened by `q` under each sign, first line of paragraphs left out: hand 1, `o` 38 %, `s` 30, `ch` 26, `d` 23, `sh` 19, against `y` 7, `t` 2, `q` 1, `k` 0; hand 2, `o` 40, `d` 40, `ch` 36, `s` 34, `sh` 29, against `p` 23 (5 of 22), `y` 13, `t` 9, `q` 7. `l` (0 of 5, 4 of 30) and rarer signs are in neither group. The sign two lines above matters little: under a short sign, `q` opens 26 % of the lines when the sign above that one is short and 25 % when it is long; under a long sign, 2 and 4 % (hand 1). In hand 2: 30 and 39 %, 9 and 11 %.
- **Hand 3.** [Study 174](../2026-12-25-ordre-des-debuts/METHODS.md) published how often `o` or `d` is followed by `q` (37) and the reverse (11). Its `RESULTAT.json` also holds the counts between `q` and `y`; we saw the names of the pairs, not the numbers, while preparing this study. While preparing another test, since dropped, we also saw that the second line of a paragraph opened by `p t k f` begins with `q` in 9 of 180, 17 of 129 and 4 of 268 cases (hands 1, 2 and 3). These lines are not used in test B for hand 3.
- **Hands 4 and 5.** Only numbers of lines, pages and sheets. A part of the answer could be guessed by subtraction: a comment on [issue 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170) counts `o` then `q` over the whole book, and study 174 counts it in hands 1, 2 and 3. We did not do it.
- **Not computed**, here or in any study or issue of this repository we found: test A on any text; test B in hands 3, 4 and 5.

## Sheets

The sheets of hands 1 and 2 are sorted by number of lines after a random shuffle (seed 176); the 1st, 4th, 5th, 8th… are *study* sheets: 13 of 27 (712 of 1,445 lines) and 6 of 12 (547 of 1,106). The others, and all of hands 3 (1,213 lines, 8 sheets), 4 (29, 2) and 5 (92, 2), are *closed*. `recette.py --essais` reads the study sheets only. Text, paragraph, hand and sheet are those of [study 163](../2026-12-22-regles-des-scribes/METHODS.md); one sign for `cth ckh cph cfh ch sh`.

## The recipe

**Given**: for each line, its page, its number of words, the drawings that cut it, and whether it opens or closes a paragraph. **Stock**: the words of the same folded sheet that stand inside ordinary lines (not first, not last, not next to a drawing, not in a first line). A word in `qo` loses its `q`. Sheets with fewer than 40 such words use the stock of the whole hand.

- **E, the hand links.** Let g be the last sign written, if the word just to the left is not cut off by a drawing. The first sign a of the next word is drawn with weight n(a) · h(g, a), where n(a) counts the stock and h(g, a) = (c(g, a) + 1) / (expected + 1) counts neighbouring signs *inside* the words of the stock. No table of word-to-word links is given.
- **Q, the linking `q`.** A word in `o` has weight n(o), without h. It then receives `q` with probability 0.556 after `y`, 0.213 after another sign. Never when nothing stands to the left.
- **M, the margin.** The first word of an ordinary line receives, with probability 0.569, a small sign `q`, `d`, `y` or `s`, drawn as often as it stands before that same sign inside lines.
- **D, the sign above.** With probability 0.683 the scribe looks at the opening of the line above. If the new opening is the same, or is `q` under a long sign, another word is drawn.
- **B, the end.** The last word of a full line ends in `m` with probability 0.117 (`daiin` → `dam`). A line is full if the paragraph goes on, or if it reaches 85 % of the median width of the page.
- **P, the paragraph.** The first word receives `p`, `t`, `k` or `f` with probability 0.902 if it does not begin so. In the rest of the first line, `k t ckh cth` become `p` or `f` (`cph`, `cfh`) with probability 0.319.
- **A label** is one word of the stock, with nothing to the left and nothing above.

The seven numbers are the means of the values counted on the study sheets of hands 1 and 2. They are frozen in `ESSAIS.json` and used for all hands.

**Dictated**: rule 1 (stock), 4 (M), 5 (B), 6 (D), 7 and 8 (P), and, inside rules 2 and 11, the `q` after `y` and the place of `q` under short signs. **Not dictated**: the rest of rules 2 and 11, and rules 3, 9 and 10.

## Score

Each rule is measured as in study 163, rule 11 as in study 174. Tables of habits are learned on the study sheets of the *other* hand (both for hand 3). A strength is 0 when the rule does not exist: shares minus 0.5 for rules 1 and 2, differences of shares for 4, 5, 7, 8, 9 and 10, 1 − seen/expected for rule 6, mean score of a passage for rule 11. The recipe writes 100 books per hand; 40 more for each version without one gesture. Ratio = recipe / manuscript: *found* between 0.5 and 2, *too weak* above 0.1, *missed* below, *too strong* above 2. Rule 3 is found if rule 2 is, and if the link from line to line stays within 0.03 of chance. If the hand itself does not follow the rule (strength ≤ 0.02) and the recipe does (> 0.05), it is *contradicted*. ZL only. Rule 10 uses the 221 and 100 one-word labels of hands 1 and 2, all sheets: share of labels that begin with `o`, minus the same share in the paragraphs of the page. The share of `q` is given but not judged.

On the study sheets (manuscript, recipe, then without E, Q, M, D, B, P):

| | Hand 1 | Hand 2 |
|---|---|---|
| 1 order of signs | .287, **.266** | .367, **.395** |
| 2 link between words | .089, **.088**, E .014, Q .100 | .121, **.130**, E .026, Q .099 |
| 3 link to the next line | −.004, **.000** | −.004, **−.002** |
| 4 `d y s` open lines | .244, **.301**, M .015 | .309, **.323**, M .074 |
| 5 `m g` end lines | .095, **.119**, B .005 | .138, **.113**, B .001 |
| 6 same opening avoided | .629, **.521**, D −.024 | .465, **.545**, D −.016 |
| 7 `p t k f` open paragraphs | .777, **.868**, P .040 | .802, **.879**, P .019 |
| 8 `p f` in the first line | .173, **.142**, P −.001 | .162, **.178**, P −.001 |
| 9 no `m g` at paragraph ends | −.071, **.098**, B .005 | .113, **.092**, B .000 |
| 11 order of openings | .070, **.015**, D −.002 | .086, **.021**, D .003 |

Without E, the link falls to a sixth or a fifth of its strength. Two known facts outside the eleven rules: first words are longer in the manuscript (+0.53 and +0.43 sign) and in the recipe (+0.34 and +0.33), without being told. The last word is shorter in hand 2 (0.31 sign), not in the recipe.

**Tried and dropped, study sheets only.** A gesture that puts another small sign when the first does not fit under the line above: the order of openings comes out reversed. A single gesture for `q`, chosen by the nearest sign, left or above, instead of D: rule 6 falls to .08 and .25, rule 11 to .00 and .01. The idea that openings do the opposite of what neighbouring words do inside lines: no relation in hand 1, weak in hand 2.

## Test A

For each hand, pairs of joints of the same page are taken as in rule 2. Which end goes with which beginning is guessed twice: x, with neighbouring signs inside words; y, with true joints; both counted on other sheets of the same hand (study sheets for hands 1 and 2, the seven other sheets for hand 3). Share = (x − 0.5) / (y − 0.5), all hands together. 95 % interval: 1,000 draws of whole sheets.

- **Yes** if the share is at least 0.5 and the interval stays above 0.25. **No** if the interval stays under 0.5. **Undecided** otherwise, or if ZL and IT differ.

Study sheets (each judged with the others): 0.643 (0.542 to 0.794) in ZL, 0.641 (0.499 to 0.818) in IT; by hand 0.73 and 0.59, 0.67 and 0.62. Books written by the recipe on the study sheets, without Q: *yes* 100 of 100. The same books with the habits of another sign after each word (`y` acts like `n`, `n` like `l`, and so on), an equally strong link: *no* 100 of 100. Real texts, one page out of two against the other: Pliny's *Natural History*, book 16, 0.52; *Macer floridus* 0.46; the *Divine Comedy* 0.09 (same files as in [study 163](../2026-12-22-regles-des-scribes/METHODS.md) and [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md)). Ordinary texts can thus do the same: a *yes* tells nothing about language.

## Test B

Pairs of consecutive lines of a paragraph whose first signs are readable, the upper one *short* (`o d s ch sh`) or *long* (`y t k p f cth ckh cph cfh`). Lines under a `q` are left out. Statistic: number of lines in `q` under a long sign. Chance: the lower openings are redistributed within each page. The probabilities are exact (a product of hypergeometric laws, one per page).

- **Yes** if chance gives as few in at most 5 % of cases, and if the share of `q` under long signs is at most half the share under short ones.
- **No** if, supposing that each `q` falls half as readily under a long sign, chance gives as many in at most 5 % of cases.
- **Undecided** otherwise, or if ZL and IT differ.

**Hands 4 and 5 together**: 98 pairs, first line then second line included (23 of them), so that the tall letter counts as the sign above. **Hand 3**: 607 pairs, ordinary lines only. These numbers include the lines under a `q`. 200 small books of the same sizes, drawn page by page from the study sheets of hands 1 and 2, *yes* / *no* / *undecided*:

| | As in hands 1 and 2 | Openings redistributed | Redistributed, never `q` under `q` |
|---|---:|---:|---:|
| 98 pairs, first lines included | 133 / 2 / 65 | 2 / 39 / 159 | 6 / 69 / 125 |
| 607 pairs, ordinary lines | 193 / 0 / 7 | 3 / 161 / 36 | 6 / 169 / 25 |

## Also given, not decisive

Test A: each hand alone, and without the pairs that make a known word when joined (`or aiin`, `oraiin`). Test B: hands 4 and 5 apart; with and without the first lines; with the lines under a `q`; closed sheets of hands 1 and 2, already seen.

**Rehearsal.** Both programs were run in full on two fake manuscripts, where the closed lines are replaced by study lines, drawn at random or taken in sequence. Test A: *yes*, twice, as it should be. Test B: *no* (hands 4 and 5) and *undecided* (hand 3) at random, *yes* and *yes* in sequence. The rehearsal showed that the first version stopped on a Mac, and that random draws were too coarse near the 5 % limit. Both were corrected before publication.

## Limits known in advance

- One author for the recipe, the tests and both programs. The second program recounts tests A and B from the raw files, not the score of the recipe.
- The stock comes from the manuscript: the recipe does not explain the words.
- The groups *short* and *long* were made after seeing the counts. Their link with the shape of the signs is an interpretation.
- Hands 4 and 5 have two sheets each. A *yes* there would rest on a few pages.
- A recipe that works is not proof that the scribes worked this way.

## Results

Run once, after publication of commit `af34f20f`.

### Test A: *undecided*

| Share of the link found with habits inside words | ZL | IT |
|---|---:|---:|
| **The test: three hands** | 0.550 (0.450 to 0.669) | 0.497 (0.419 to 0.593) |
| the same, hand 1 | 0.593 (0.280 to 0.901) | 0.612 (0.405 to 0.884) |
| the same, hand 2 | 0.613 (0.433 to 0.771) | 0.621 (0.441 to 0.727) |
| the same, hand 3 | 0.508 (0.393 to 0.652) | 0.417 (0.340 to 0.505) |
| Without pairs that make a known word when joined | 0.524 (0.437 to 0.628) | 0.419 (0.340 to 0.527) |
| the same, hand 1 | 0.542 (0.288 to 0.866) | 0.604 (0.436 to 0.829) |
| the same, hand 2 | 0.540 (0.418 to 0.656) | 0.524 (0.357 to 0.746) |
| the same, hand 3 | 0.511 (0.409 to 0.655) | 0.325 (0.252 to 0.425) |

ZL gives *yes*. IT misses the bar of 0.5 by 0.003. The two transcriptions differ, so the answer is *undecided*. The protocol expected *yes*. Habits inside words make about half of the link between words, not clearly more than half.

### Test B: *yes* for hands 4 and 5, *yes* for hand 3

| Lines opened by `q` | Under a long sign, ZL | Under a short sign, ZL | The same in IT | Chance, ZL and IT | Answer |
|---|---:|---:|---:|---:|---|
| **The test: hands 4 and 5, first lines included** | 3 of 41 | 10 of 41 | 3 of 40, 10 of 40 | 0.031, 0.033 | yes |
| the same, ordinary lines only | 2 of 22 | 10 of 37 | 2 of 22, 10 of 36 | 0.098, 0.101 | undecided |
| the same, hand 4 alone | 0 of 9 | 1 of 12 | 0 of 9, 1 of 12 | 0.667, 0.667 | undecided |
| the same, hand 5 alone | 3 of 32 | 9 of 29 | 3 of 31, 9 of 28 | 0.043, 0.046 | yes |
| **The test: hand 3, ordinary lines** | 10 of 174 | 49 of 368 | 10 of 176, 47 of 362 | 0.024, 0.021 | yes |
| the same, first lines included | 14 of 448 | 53 of 386 | 14 of 449, 52 of 383 | 0.000, 0.000 | yes |
| Hand 1, closed sheets, already seen | 8 of 124 | 81 of 282 | 8 of 120, 82 of 285 | 0.000, 0.000 | yes |
| Hand 2, closed sheets, already seen | 10 of 97 | 66 of 198 | 10 of 92, 66 of 195 | 0.004, 0.004 | yes |

- **Earlier remarks.** Tavie reported in 2024 that `q` often comes under `o` (cited in [issue 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170)). A public repository, known to us through a search summary, adds `d` (see [study 174](../2026-12-25-ordre-des-debuts/METHODS.md)). The two groups, short and long, are ours as far as we know. The forum threads on line openings could not be read.
- **Hands 4 and 5** had never been counted apart, as far as we found. The *yes* rests on 13 lines in `q`, twelve of them by hand 5, and is lost without the first lines of paragraphs.
- **Hand 3**: a part of its numbers was already public (see above).
- The second program compares 146 values for tests A and B. None differs.

### Score of the recipe, closed sheets

| Manuscript, **recipe**, verdict | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| 1 order of signs | 0.289, **0.279**, found | 0.369, **0.396**, found | 0.383, **0.404**, found |
| 2 link between words | 0.101, **0.092**, found | 0.139, **0.116**, found | 0.134, **0.127**, found |
| 3 link to the next line | 0.026, **−0.001**, found | 0.009, **−0.003**, found | −0.010, **0.001**, found |
| 4 `d y s` open lines | 0.159, **0.281**, found | 0.361, **0.334**, found | 0.506, **0.349**, found |
| 5 `m g` end lines | 0.142, **0.117**, found | 0.164, **0.114**, found | 0.297, **0.117**, too weak |
| 6 same opening avoided | 0.556, **0.511**, found | 0.451, **0.538**, found | 0.222, **0.435**, found |
| 7 `p t k f` open paragraphs | 0.750, **0.868**, found | 0.727, **0.877**, found | 0.811, **0.883**, found |
| 8 `p f` in the first line | 0.176, **0.139**, found | 0.235, **0.157**, found | 0.156, **0.155**, found |
| 9 no `m g` at paragraph ends | 0.085, **0.104**, found | 0.067, **0.100**, found | 0.226, **0.106**, too weak |
| 10 labels in `o` | 0.297, **0.145**, too weak | 0.457, **0.291**, found | no labels |
| 11 order of openings | 0.081, **0.015**, too weak | 0.021, **0.032**, found | 0.028, **0.033**, found |

Found: 9 of 11 rules in hand 1, 11 of 11 in hand 2, 8 of 10 in hand 3. None is missed. But rules 1, 4, 5, 6, 7 and 8 were dictated. Of the five others, 2 and 3 are found in the three hands, 9 in two of three, 10 in one of two. Rule 11 is found in hands 2 and 3 only because its measured strength is small there (0.021 and 0.028, against 0.057 and 0.043 when all sheets are used, below). In hand 3 rule 6 is 1.96 times too strong, just under the limit of 2.

| Rule 2 without one gesture | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| all gestures | 0.092 | 0.116 | 0.127 |
| without E, the linking hand | 0.010 | 0.020 | 0.021 |
| without Q, the linking `q` | 0.097 | 0.086 | 0.096 |

Without the dictated `q`, rule 2 keeps 96, 62 and 72 % of the strength of the manuscript. Rule 3 follows from the same gesture: nothing stands to the left at the start of a line.

Outside the eleven rules: the first word is longer in the manuscript (+0.55, +0.65, +0.25 sign) and in the recipe (+0.38, +0.41, +0.40), without being told. The last word is shorter in hands 2 and 3 (0.22 and 0.28 sign), not in the recipe. In hand 1 it is longer on the closed sheets (0.25).

### Added after seeing the answer

Program: `apres_coup.py`. The second program does not recount these numbers. Nothing born here is confirmed here.

**Trying to break test B.**

| Test B, chance and answer | ZL | IT |
|---|---:|---:|
| **Hands 4 and 5, first lines included** | 0.031, yes | 0.033, yes |
| openings redistributed at the same rank in the paragraph, same page | 0.331, undecided | 0.275, undecided |
| the same, same sheet | 0.100, undecided | 0.079, undecided |
| one sheet left out, each in turn | 2 yes, 2 undecided; worst 0.152 | 2 yes, 2 undecided; worst 0.152 |
| **Hand 3, ordinary lines** | 0.024, yes | 0.021, yes |
| openings redistributed at the same rank in the paragraph, same page | 0.012, yes | 0.010, yes |
| the same, same sheet | 0.023, yes | 0.030, yes |
| one sheet left out, each in turn | 6 yes, 2 undecided; worst 0.121 | 6 yes, 2 undecided; worst 0.105 |
| **Hands 3, 4 and 5, ordinary lines** | 0.006, yes | 0.005, yes |
| openings redistributed at the same rank in the paragraph, same page | 0.005, yes | 0.004, yes |
| the same, same sheet | 0.005, yes | 0.006, yes |
| one sheet left out, each in turn | 12 yes; worst 0.036 | 11 yes, 1 undecided; worst 0.031 |

Hands 4 and 5 alone are fragile. The three hands together hold better, but this grouping was chosen after the answer. Their only *undecided*, in IT without sheet T1, comes from the second condition: chance is 0.031, but the share of `q` under long signs is 0.505 of the share under short ones.

**Is it the shape of the signs?** All sheets, ZL, ordinary lines. Lines under the same sign are left out.

| Lines opened by | Hand 1: under short, under long | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| `q` | 160 of 557 (29 %), 13 of 241 (5 %) | 140 of 371 (38 %), 26 of 195 (13 %) | 49 of 368 (13 %), 10 of 174 (6 %) |
| `y` | 82 of 557 (15 %), 56 of 234 (24 %) | 40 of 371 (11 %), 43 of 273 (16 %) | 84 of 368 (23 %), 19 of 104 (18 %) |
| `t` | 47 of 557 (8 %), 11 of 343 (3 %) | 42 of 371 (11 %), 15 of 312 (5 %) | 29 of 368 (8 %), 11 of 181 (6 %) |
| `o` | 67 of 360 (19 %), 114 of 398 (29 %) | 12 of 304 (4 %), 30 of 377 (8 %) | 28 of 267 (10 %), 34 of 223 (15 %) |
| `ch` | 17 of 511 (3 %), 38 of 398 (10 %) | 1 of 348 (0 %), 21 of 377 (6 %) | 7 of 352 (2 %), 16 of 223 (7 %) |
| `sh` | 48 of 479 (10 %), 30 of 398 (8 %) | 2 of 347 (1 %), 25 of 377 (7 %) | 13 of 333 (4 %), 21 of 223 (9 %) |

`y` has a tail, like `q`, and does not avoid the long signs. Shape alone is therefore not the reason. We do not know it.

**What is missing in test A.** Without words in `q`, the share is 0.441 (0.319 to 0.619) in ZL and 0.443 (0.349 to 0.554) in IT. Without them nor the words that follow `y`: 0.664 (0.542 to 0.842) and 0.613 (0.512 to 0.741). After `y`, `ch` and `sh` are frequent inside a word and rare at the start of the next word, where `q` takes their place:

| After `y`, seen / expected: inside words, between words | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| `q` | 0.86, 1.55 | 6.78, 1.61 | 4.52, 1.69 |
| `ch` | 2.71, 0.77 | 2.08, 0.64 | 4.68, 0.70 |
| `sh` | 2.74, 0.67 | 4.14, 0.52 | 8.39, 0.63 |

Books written by the recipe with all its gestures give shares of 0.91, 0.66 and 0.67.

**Dosages counted in each hand**, on its closed sheets, instead of the common ones:

| Dosage | Common | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|---:|
| `q` after `y` | 0.556 | 0.604 | 0.678 | 0.582 |
| `q` after another sign | 0.213 | 0.305 | 0.223 | 0.230 |
| small sign at the margin | 0.569 | 0.444 | 0.634 | 0.625 |
| tall letter | 0.902 | 0.846 | 0.858 | 0.887 |
| `m` at the end | 0.117 | 0.140 | 0.168 | 0.290 |
| `p f` in the first line | 0.319 | 0.403 | 0.455 | 0.252 |
| looks at the sign above | 0.683 | 0.702 | 0.591 | 0.426 |

With them, every measurable rule is *found* in the three hands, except: hand 1, rule 11: 0.003 for 0.081, missed; hand 2, rule 9: 0.146 for 0.067, too strong. Rule 10 was not computed again. For rules 4 to 8 this is by construction, since the dosages are counted on the same sheets.

**How much of rule 11 comes from the two avoidances?** All sheets. Openings are drawn with the frequencies of the hand, and refused as in gesture D, with the strength counted in that hand. Strength 0.015, 0.018 and 0.012, for 0.056, 0.057 and 0.043 in the manuscript: about 30 %. The rest of the order is not explained.

**Repeated words.** Identical neighbours, seen / expected in a shuffled page: manuscript 1.15, 1.10 and 1.74, recipe 1.12, 0.99 and 1.13. Close neighbours: 1.24, 1.10 and 1.45, against 1.08, 1.01 and 1.08. The recipe has no copying gesture.

## Commands

From the repository root, Python 3.9 or later, standard library, no download. About half a minute each for the first two.

```sh
python3 -B research/2026-12-25-recette/recette.py --essais
python3 -B research/2026-12-25-recette/recette.py
python3 -B research/2026-12-25-recette/recompte.py --essais
python3 -B research/2026-12-25-recette/recompte.py
python3 -B research/2026-12-25-recette/recette.py --page f76r
python3 -B research/2026-12-25-recette/apres_coup.py
```
