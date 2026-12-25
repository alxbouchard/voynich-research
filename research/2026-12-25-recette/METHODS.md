# Methods · The recipe: are a few simple gestures enough to write like the scribes?

**Published before the closed sheets were opened.** [Protocol, in French](PROTOCOLE.md) · [Program](recette.py) · [Second program](recompte.py) · [Trials](ESSAIS.json)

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

## Commands

From the repository root, Python 3.9 or later, standard library, no download. About half a minute each for the first two.

```sh
python3 -B research/2026-12-25-recette/recette.py --essais
python3 -B research/2026-12-25-recette/recette.py
python3 -B research/2026-12-25-recette/recompte.py --essais
python3 -B research/2026-12-25-recette/recompte.py
python3 -B research/2026-12-25-recette/recette.py --page f76r
```
