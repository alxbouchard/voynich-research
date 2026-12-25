# Methods · From one line to the next, does scribe 3 follow the same order as scribes 1 and 2?

**Published before the answer was computed.** [Report, in French](RAPPORT.md) · [Results](RESULTAT.json) · [Protocol, in French](PROTOCOLE.md) · [Program](ordre.py) · [Second program](recompte.py) · [Trials](ESSAIS.json) · [Later calculations](apres_coup.py) and [their output](APRES_COUP.json)

**Result.** *Yes*, but fragile: strength 0.73, 6 of 256 reversals (2.3 %) against a limit of 5 %. Apart from this line, the links above and [Results](#results), this page is the one published in commit `b2240184`.

## Idea

Only the first sign of each line is read. In hands 1 and 2, some openings follow one another more often in one direction than in the other: `o` then `q`, `d` then `q`, `q` then `y`, `y` then `o` or `d`. Two lines that merely avoid the same opening, or like the same company, have no direction: turned upside down, such a page would look the same. The test learns the directions from hands 1 and 2 and asks whether the lines of hand 3 run the same way.

## What was seen before publication

- **Hands 1 and 2, everything.** The order was noticed after looking, in [study 164](../2026-12-23-signe-du-dessus/METHODS.md) (`y` then `d` then `q` then `y`: 109 passages against 59 in hand 1, 112 against 60 in hand 2). The way of measuring was then chosen on these two hands.
- **Hand 3, one global score.** [Study 163](../2026-12-22-regles-des-scribes/RAPPORT.md) guessed which opening follows which in hand 3 from the habits of the other hands, 57 times in 100, and 54 times in 100 without equal signs (interval 51 to 57). That score mixes company and direction. It makes *yes* more likely, but does not say which way the lines run.
- **Hand 3, by subtraction.** A comment on [issue 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170) gives counts for the whole book, all hands together: `o` then `q` 119 times against 69, `q` then `ch` 48 against 20 (ZL). Hands 1 and 2 have 102 against 60, and 44 against 20, by our own count. The rest, about 17 against 9 and 4 against 0, belongs to hands 3, 4 and 5. We noticed this after choosing the measure, but before fixing the decision rule, which we then made stricter. If all of it were hand 3, it would bring about a quarter of what *yes* needs. One of the further readings leaves these two passages out.
- **Hand 3, other public remarks.** [Tavie's talk of August 2024](https://www.voynich.ninja/printthread.php?tid=4343), known to us through a search summary and issue 32, reports that hands 1 and 2 like `q` then `ch` or `sh`, and that hand 3 avoids `o`, and `q` in the last quire, as line openings. Casey Handmer reports `o` then `q` 1.9 times more often than by chance on held-out pages, all hands together. A [public repository](https://github.com/coforfe/voynich-decipherment-tests), known to us only through a search summary, also reports that a line opening depends on the one above it, with `o` then `q` and `d` then `q` among the favoured pairs. A [forum thread](https://www.voynich.ninja/printthread.php?tid=5644) on the first sign of every line could not be read.
- **Not computed**, here or in any study of this repository we found: the direction of the passages of hand 3. Until the trial proper, `ordre.py` replaces every readable line opening of hand 3 by the word `masqué` as soon as it is read. Only the number of passages on each sheet was seen.

## Lines and passages

- **Text.** ZL and IT, read with `regles.py` of [study 163](../2026-12-22-regles-des-scribes/METHODS.md#reading-rules): paragraph loci (`P0`), hands of Lisa Fagin Davis as given in the files, first reading of `[a:b]`, braces and apostrophes removed. A sign is one of `cth ckh cph cfh ch sh` or a single EVA letter.
- **Paragraph.** A line continues the line before it when both are `P0` loci with consecutive numbers on the same page, in the same hand, when its position mark is `+` or `*`, and when no paragraph end (`<$>`) or start (`<%>`) lies between them. A paragraph is a maximal run of such lines. Its first line is left out: it opens with its own signs (rule 7).
- **Opening.** The first sign of the line. It is missing if unreadable, or if the position mark is `=` (the line resumes after a gap).
- **Passage.** Two consecutive lines of a paragraph, first line excluded, whose openings are both known: 604 in hand 3 (ZL), 602 (IT).
- **Sheet.** The folded sheet, the unit of uncertainty here as in the earlier studies. Hand 3 has 8. One sheet (T2) carries hands 2 and 3. Its hand 2 lines are not used.

## Direction and score

1. **Direction of a passage.** Over the passages of the learning hands, `sens(u, v) = ln((n(u then v) + 2) / (n(v then u) + 2))`. It changes sign when the two lines are exchanged, and is 0 for equal signs. The 2 keeps rare passages quiet.
2. **Place.** Each line has a place: 1st, 2nd or later among the lines kept, and last, last but one or earlier. If signs of the paragraph's end differ from those of its beginning, a direction appears without any link between neighbours. For two places p and q, this part is `Σ a(x) b(y) sens(x, y)`, where a and b are the shares of each opening among the judged hand's lines at p and at q. It is 0 when p = q. Every line that belongs to a passage counts once.
3. **Score of a sheet.** The sum over its passages of `sens`, minus the part due to place.
4. **Expected strength.** Hand 2 judged with the directions of hand 1, and the reverse: mean score per passage over both. It is 0.0529 in ZL and 0.0633 in IT.

## Decision

For each sheet of hand 3, `x` is the mean of its scores in ZL and IT, with directions learned from hands 1 and 2 together, and `m` is what the expected strength would give for its number of passages, averaged in the same way.

- **Yes** if at most 5 % of the 256 ways of turning whole sheets upside down (changing the sign of `x − 0.2 m`) give a sum at least as large as the true one.
- **No** if this is not so, and at most 5 % of the ways of changing the sign of `0.75 m − x` give a sum at least as large as the true one.
- **Undecided** otherwise.

**Why a fifth.** Real texts have a small order of their own, once place is removed. Per 1,000 passages, hands 1 and 2 score 51 to 64. Six Nuremberg scribes score 5 to 16, the *Divine Comedy* 3, and Macer's Latin herbal 14. One fifth of the expected strength is 11.6. Six of these eight texts lie below it, and the two above it are measured on few lines. The first plan compared the score of hand 3 with 0. It was made stricter when these texts were counted, before publication.

## Trials

**Fabricated books** (1,000 for each line of the table). Each has eight sheets as large as those of hand 3, filled with paragraphs of hand 1 or hand 2 and judged with the directions of the other hand. A sheet takes the paragraphs of a real sheet drawn at random, then of another one if it needs more. Each paragraph is turned upside down with probability `(1 − strength) / 2`: at 1 its order is intact; at 0 none is left, while neighbours stay neighbours. Out of 100:

| Share of the order kept | *yes* | *no* | *undecided* |
|---|---:|---:|---:|
| 0 | 2 | 59 | 39 |
| 0.25 | 4 | 33 | 63 |
| 0.5 | 19 | 15 | 66 |
| 0.75 | 39 | 6 | 55 |
| 1 | 67 | 1 | 32 |

These trials are a little severe. Their directions are learned from one hand only. Learning from a whole hand instead of half of its sheets raises the score by 4 to 15 %, so learning from both should help a little.

**Hands 1 and 2.** Share of the passages that go the usual way, equal signs left aside:

| Judged, with the directions of the other | One line apart | Two lines apart | Three lines apart |
|---|---:|---:|---:|
| Hand 1, ZL | 56.7 % | 46.4 % | 47.3 % |
| Hand 1, IT | 56.7 % | 45.2 % | 46.8 % |
| Hand 2, ZL | 57.3 % | 47.8 % | 51.5 % |
| Hand 2, IT | 58.1 % | 46.8 % | 51.5 % |

A mere drift from the top of the paragraph to its bottom would show the same direction two and three lines apart. It does not. The order belongs to neighbouring lines.

**Real texts and the copying program.** Directions are learned on every other unit and judged on the rest, then the reverse. For Nuremberg, they are learned from five scribes and judged on the sixth.

| Text | Passages | Usual way | Score per 1,000 | Chance |
|---|---:|---:|---:|---:|
| *Divine Comedy*, real line ends | 14,033 | 50.5 % | 2.6 | 0.08 |
| the same, cut three words later | 14,033 | 49.8 % | −2.6 | 0.89 |
| Macer, *De viribus herbarum*, real line ends | 2,115 | 52.0 % | 13.5 | 0.05 |
| the same, cut three words later | 2,115 | 50.9 % | 14.3 | 0.05 |
| Nuremberg, N9 | 10,801 | 52.7 % | 4.6 | 0.08 |
| Nuremberg, N1 | 5,929 | 52.0 % | 6.1 | 0.04 |
| Nuremberg, N7 | 4,167 | 52.0 % | 10.6 | 0.01 |
| Nuremberg, N8 | 1,187 | 51.2 % | 7.2 | 0.18 |
| Nuremberg, N2 | 722 | 51.9 % | 9.4 | 0.19 |
| Nuremberg, N6 | 422 | 55.6 % | 16.1 | 0.07 |
| Copying program of [study 79](../2026-12-19-fabrication/RAPPORT.md), A pages | 1,089 | 48.2 % | −17.3 | 0.97 |
| Copying program, B pages | 1,519 | 47.8 % | −9.7 | 0.94 |

The poems and the Nuremberg letters are those of [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md), with their credits. In the letters most of the order comes from place (their opening and closing formulas), which the score removes. What is left is small, and real in at least one hand. The copying program, which was given rules 1 to 5 and 7, does not produce the order.

## Further readings, without any conclusion

Directions learned from hand 1 alone, or hand 2 alone; without the passages between `o` and `q` and between `q` and `ch`; two and three lines apart; each sheet left out in turn; ZL and IT apart; the ten passages with the clearest direction in hands 1 and 2, counted in hand 3.

## Limits

- Eight sheets, and one book. A *yes* would not say why the scribes did it.
- The five hands are Lisa Fagin Davis's attribution. We do not prove it.
- Hands 1 and 2 were seen first. Their strength may be overstated, as with anything noticed because it stood out.
- Hands 4 and 5 were not looked at. They keep too few paragraph lines for this test.
- Both programs and both texts were written by the same AI assistant. No other reader has checked them.

## Results

Computed after publication. *Yes*: 6 of the 256 ways of turning whole sheets give at least as much order above one fifth of the expected strength, the true pages included (0.0234). The strength of hand 3 is **0.73**. Strengths from 0.28 to 1.39 are not rejected at 5 % on either side. The second program finds the same 190 values and the same answer.

| Hand 3 | Passages | Usual way | The other way | Score per 1,000 | Strength | Chance, against 0 |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 604 | 258 | 225 | 41.9 | 0.79 | 0.008 |
| IT | 602 | 238 | 207 | 43.5 | 0.69 | 0.004 |

**Sheet by sheet** (ZL, usual way against the other): H2 36 and 24, Q2 18 and 14, T1 32 and 25, T2 29 and 27, T3 35 and 25, T4 27 and 24, T5 33 and 31, T6 48 and 55. The answer stays *yes* when any one sheet is left out (0.008 to 0.047). T6 (f108 and f111), the largest, shows no order.

**The ten clearest passages of hands 1 and 2, counted in hand 3** (ZL): `o`→`q` 18 against 6, `d`→`q` 19 and 5, `q`→`y` 8 and 6, `y`→`d` 36 and 29, `q`→`ch` 7 and 1, `y`→`o` 19 and 27, `q`→`sh` 8 and 4, `o`→`s` 17 and 8, `d`→`t` 10 and 9, `d`→`sh` 6 and 10.

**Further readings announced above**, chance against 0, ZL then IT: directions of hand 1 alone 0.047 and 0.004; of hand 2 alone 0.016 and 0.020; without the passages between `o` and `q` and between `q` and `ch` 0.027 and 0.043; two lines apart 0.30 and 0.25; three lines apart 0.91 and 0.96.

### Added after seeing the answer

These calculations test whether the answer is fragile. They cannot change it.

| Same decision, other settings | Chance | Strength | Answer |
|---|---:|---:|---|
| As published | 0.023 | 0.73 | *yes* |
| Without the passages between `o` and `q`, and `q` and `ch` | 0.094 | 0.75 | *undecided* |
| 1 added to each count instead of 2 | 0.027 | 0.73 | *yes* |
| 5 added to each count | 0.012 | 0.75 | *yes* |
| Every passage weighs the same | 0.059 | 0.62 | *undecided* |
| Place not removed | 0.012 | 0.74 | *yes* |

**Around `q`.** First number: this way. Second: the other way. ZL; IT differs by a few units. Words inside the lines leave out the first word of each line.

| | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| Line openings, `o` or `d` then `q` | 114 / 65 | 81 / 49 | 37 / 11 |
| Neighbouring words inside the lines, `o` or `d` then `q` | 177 / 223 | 310 / 522 | 428 / 523 |
| Line openings, `q` then `ch` or `sh` | 42 / 27 | 40 / 15 | 15 / 5 |
| Neighbouring words inside the lines, `q` then `ch` or `sh` | 190 / 267 | 455 / 656 | 496 / 649 |

Down the margin and along the line, the order is reversed.

**Word by word** (hands 1 and 2 only; hand 3 was not looked at). The directions learned on line openings, applied to the second words of two consecutive lines, then to the third and fourth. Score per 1,000, with its chance:

| Judged | Word 1 | Word 2 | Word 3 | Word 4 |
|---|---:|---:|---:|---:|
| Hand 1, ZL | 51 (0.003) | 18 (0.07) | 1 (0.46) | 14 (0.19) |
| Hand 1, IT | 63 (0.001) | 24 (0.03) | −2 (0.57) | −8 (0.70) |
| Hand 2, ZL | 55 (0.002) | 49 (0.002) | −10 (0.91) | 19 (0.13) |
| Hand 2, IT | 64 (0.001) | 45 (0.002) | 1 (0.44) | 17 (0.15) |

**An idea tried and dropped** (hands 1 and 2 only). The reversed order suggested that a line might repeat the one above, shifted by one word. Words do resemble those of the line above slightly more than those of other lines of the page: 0.3 to 1.8 points out of 100, with standard errors of 0.2 to 0.5. But they do so at every shift from −3 to +3, without a common peak. The same table was also read for the first word of the line above alone. The first words of two consecutive lines do not resemble one another more than others: −1.2 to 0.3 points, with standard errors of 0.6 to 0.9. This settles nothing, because rule 6 lowers that number. Whether the rest of the first word passes from one line to the next, as in `okeey` then `qokeey`, was not looked at.

## Reproduce

```sh
python3 -B ordre.py --essais
python3 -B ordre.py
python3 -B recompte.py
python3 -B apres_coup.py
```

Python 3.9 or later, standard library only, a few seconds each. The Nuremberg rows need `labels.zip` of study 169 (see [its methods](../2026-12-25-scribes-de-nuremberg/METHODS.md)): `python3 -B ordre.py --nuremberg labels.zip`. The second program reads the two transcriptions with its own reader and shares no code with the first.
