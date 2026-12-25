# Methods · Is the first word of a line made from the one above?

**Published before the answer was computed.** [Report, in French](RAPPORT.md) · [Results](RESULTAT.json) · [Protocol, in French](PROTOCOLE.md) · [Program](dessus.py) · [Second program](recompte.py) · [Trials](ESSAIS.json) · [Later calculations](apres_coup.py) and [their output](APRES_COUP.json)

**Result.** *No*: P = 0.030 (0.012 to 0.047), under the limit of 0.08 in all of the 20,000 draws. Apart from this line, the links above, [Results](#results) and the last command, this page is the one published in commit `31a42d91`.

## Idea

From one line to the next, the openings of hands 1, 2 and 3 follow an order ([rule 11](../../docs/REGLES_DES_SCRIBES.md#11-les-débuts-de-ligne-se-suivent-dans-un-ordre), [study 174](../2026-12-25-ordre-des-debuts/METHODS.md)): `o` then `q` more often than `q` then `o`. A simple gesture would create it: the scribe takes the first word of the line above and changes only its beginning, `okeey` then `qokeey`. The rest of the word, `keey`, would then pass from one line to the next. The test measures how often it does, and compares this with what the gesture would need to explain the order.

## What was seen before publication

- **All first signs** of these lines, hence rules 6 and 11.
- **Part of the question itself.** [Study 167](../2026-12-24-signe-ajoute/METHODS.md#not-copied-from-the-line-starts-just-above) took the lines opened by `d`, `y` or `s` before `ch` or `sh`, and asked whether the rest of the word was already the first word of one of the three lines above, with or without its first sign. In ZL: 4 of 185 in hand 1, 8 of 123 in hand 2, 4 of 168 in hand 3; with the 4th to 6th line above, 6, 7 and 9. These words are left out of the test. The rules page and the page of leads said that this rest had not been counted yet. That was wrong for these words.
- **The resemblance of the two whole first words**, hands 1 and 2 only ([study 174](../2026-12-25-ordre-des-debuts/METHODS.md#added-after-seeing-the-answer)), compared with the other first words of the page, in points out of 100: −1.07 (standard error 0.60) and +0.14 (0.87) in ZL, −1.17 (0.63) and +0.33 (0.86) in IT. Rule 6 lowers these numbers. The same measure on our fabricated books gives, for hands 1 and 2: −2.1 and −2.6 without the gesture, −0.7 and −1.0 when it makes a quarter of the order, +0.7 and +0.7 for half, +3.2 and +3.5 for all of it. What was seen therefore leaves room for a small or middling share, above all in hand 2. It was never computed for hand 3.
- **Words and the line above.** Words resemble those of the line above by 0.3 to 1.8 points more than those of other lines of the page (study 174, hands 1 and 2). On the B pages, a word returns under itself about 1.7 times more than by chance ([study 78](../2026-12-18-listes-et-nombres/RAPPORT.md)). Both would push the answer slightly towards *yes*.
- **Not computed**, here or in any study of this repository we found: whether the rest of the first word passes to the next line, in the passages of this test. Until the trial proper, `dessus.py` exchanges the first words between lines of the same sheet that open with the same sign, as soon as they are read. A word alone of its kind is replaced by one from another sheet.

## Lines and passages

- **Text, paragraph, opening, sheet, hands**: as in [study 174](../2026-12-25-ordre-des-debuts/METHODS.md#lines-and-passages). ZL and IT, first reading of `[a:b]`, one sign for `cth ckh cph cfh ch sh`. The first line of each paragraph is left out. The sheet that hand 2 shares with hand 3 is not used for hand 2.
- **First word.** Missing if one of its signs is unreadable, or if the line resumes after a gap (`=`).
- **Usual way.** `sens(u, v) = ln((n(u then v) + 2) / (n(v then u) + 2))`, counted over the passages of other hands: hand 2 for hand 1, hand 1 for hand 2, both for hand 3. A passage from a line opened by u to a line opened by v goes the usual way when `sens(u, v) > 0`.
- **Passages of the test.** Two consecutive lines of a paragraph, first line excluded, with both first words known, going the usual way. The lower word must not begin with `d`, `y` or `s` followed by `ch` or `sh`. This leaves 373, 328 and 224 passages in hands 1, 2 and 3 in ZL, and 395, 326 and 203 in IT.

## Measure

1. **Beginning of a word.** `qo` if the word begins so, else its first sign. The *rest* is what follows.
2. **Resemblance** of two sequences of signs: 1 minus the number of signs to change, add or remove, divided by the length of the longer one. It is 0 if one of them is empty.
3. **What the lower word b keeps of the upper word a.** The largest of three resemblances: rest of a with rest of b (beginning replaced), a with rest of b (beginning added), rest of a with b (beginning removed).
4. **Control.** The mean of the same number for a and the other first words of the page that open like b, and for b and the other first words of the page that open like a, in both cases two lines away or more. The openings are thus the same as in the true pair. This matters, because neighbouring lines avoid the same opening (rule 6). If fewer than two such words are found on the page, the sheet is used instead. If there is none at all, the passage is left out.
5. **Share.** `P = Σ (true − control) / Σ (1 − control)`. It is 0 if the rest passes no more than by chance, and 1 if it always passes intact. The sums of a sheet are averaged over ZL and IT.

**What is needed.** Of the passages with a direction, 1,063 go the usual way and 831 the other way in ZL (1,075 and 833 in IT). If the gesture creates the whole order, it made at least the difference: 21.8 % of the usual ones (22.5 % in IT). By hand: 23.4, 25.3 and 14.1 % in ZL; 23.1, 27.9 and 13.0 % in IT.

## Decision

Each sheet is kept or left out by the toss of a coin, 20,000 times, and P is computed again each time (all possible ways when there are 14 sheets or fewer). The limit is **0.08**.

- **Yes** if at most 5 % of the draws give P ≤ 0.08.
- **No** if at most 5 % of the draws give P ≥ 0.08.
- **Undecided** otherwise.

Why 0.08: when the gesture makes half of the order and the rest is changed once more every other time, the mean P of our fabricated books is 0.087. With an intact rest it is 0.103. We expect *no*, so the limit was set low, to make *no* harder to obtain. A *no* means that this gesture makes less than about half of the order. It does not mean that it never happened.

## Trials

**Fabricated books** (400 for each line and column of the table). The true lines of the three hands, first words exchanged within the sheet as above. Then, from top to bottom, the gesture is added to a share of the usual passages: the lower line keeps its beginning and takes the word above, whole or without its beginning (even odds). At "all", this share is the one needed in each hand (ZL). In the last three columns, half of these words get one more change at random: a sign removed, replaced or added. Out of 100, *yes* / *no* / *undecided*:

| Share of the order due to the gesture | Rest intact | Mean P | Identical rests | One more change, one time in two | Mean P | Identical rests |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0 / 100 / 0 | −0.003 | 17 | 0 / 100 / 0 | −0.004 | 17 |
| 0.25 | 0 / 78 / 22 | 0.050 | 70 | 0 / 92 / 8 | 0.042 | 45 |
| 0.5 | 48 / 0 / 52 | 0.103 | 123 | 11 / 1 / 88 | 0.087 | 73 |
| 0.75 | 100 / 0 / 0 | 0.156 | 176 | 97 / 0 / 3 | 0.131 | 101 |
| 1 | 100 / 0 / 0 | 0.211 | 231 | 100 / 0 / 0 | 0.178 | 128 |

One book out of 400 got a false *yes* at 0.25, and two got *no* at 0.5 with one more change. "Identical rests" counts the passages where the number of step 3 is 1.

**Real texts and the copying program.** All passages where the first sign changes. A verse is a line. A canto, a plant or a letter is a paragraph and a page; the unit is the canto, the plant or, for Nuremberg, the view.

| Text | Passages | P | 5 % to 95 % |
|---|---:|---:|---:|
| *Divine Comedy*, real line ends | 13,190 | 0.000 | −0.002 to 0.003 |
| the same, cut three words later | 13,003 | −0.001 | −0.004 to 0.002 |
| Macer, *De viribus herbarum*, real line ends | 1,856 | −0.003 | −0.010 to 0.003 |
| the same, cut three words later | 1,828 | −0.008 | −0.016 to −0.001 |
| Copying program of [study 79](../2026-12-19-fabrication/RAPPORT.md), A pages | 875 | 0.011 | −0.003 to 0.027 |
| the same, B pages | 1,298 | 0.004 | −0.006 to 0.014 |
| Nuremberg, scribe N1 | 4,425 | 0.006 | 0.002 to 0.010 |
| Nuremberg, scribe N2 | 527 | 0.000 | −0.012 to 0.012 |
| Nuremberg, scribe N6 | 305 | 0.010 | −0.005 to 0.026 |
| Nuremberg, scribe N7 | 3,317 | −0.001 | −0.006 to 0.004 |
| Nuremberg, scribe N8 | 937 | 0.004 | −0.006 to 0.014 |
| Nuremberg, scribe N9 | 9,280 | 0.003 | −0.001 to 0.005 |

**Rehearsal.** Both programs were run in full on two altered copies of the transcriptions, not kept here: first words exchanged within the sheet (*no*, P = −0.002), then the same with the gesture added to 44 % of eight common passages (*yes*, P = 0.133). They gave the same values.

## Further readings

They are printed with P and its 5 % to 95 % bounds, and nothing is concluded from them.

- Each hand alone, ZL alone, IT alone.
- With the passages already counted by study 167.
- The passages going the other way. If the gesture made the order, P should be lower there.
- All passages where the first sign changes.
- **Any word of the line above** instead of the first: the best of all its words, compared with the best word of each other line of the page. In the rehearsal, this reading gave 0.039 where 0 was expected. The last line of a paragraph is often short, so its best word is less good, and it is never above another line. Such lines were removed from the control, and the reading fell to 0.002.
- Four passages and their reverse: `o` then `q`, `d` then `q`, `q` then `y`, `y` then `d`.

## Limits

- **A *yes* would not prove the gesture.** A list whose head words resemble one another would give the same result.
- **A *no* excludes this gesture only.** The scribe may have started from another word, changed more than the beginning, or used a table.
- **The measure is a little low.** A derived word also enters the controls of its neighbours, and an empty rest counts as 0.
- **Hands and sheets.** The hands are those of Lisa Fagin Davis, not proven here. ZL and IT describe the same pages: they are not two proofs.
- **One author.** The same AI assistant wrote both programs. The second reads the files, computes the measure and draws the sheets with its own code. It was written from this page, but not by another person.

## Results

Counts are averaged over ZL and IT, except in the rows of one transcription. "Identical rests" are the passages where step 3 of the measure gives 1.

| Passages read | Number | P | 5 % to 95 % | Identical rests | Same, by chance |
|---|---:|---:|---:|---:|---:|
| **The test: usual way, three hands** | 924.5 | 0.030 | 0.012 to 0.047 | 20 | 15.8 |
| the same, hand 1 alone | 384 | 0.025 | 0.001 to 0.047 | 6.5 | 6.5 |
| the same, hand 2 alone | 327 | 0.044 | 0.003 to 0.084 | 9.5 | 5.9 |
| the same, hand 3 alone | 213.5 | 0.018 | −0.025 to 0.052 | 4 | 3.4 |
| the same, ZL alone | 925 | 0.030 | 0.012 to 0.047 | 20 | 15.4 |
| the same, IT alone | 924 | 0.030 | 0.010 to 0.048 | 20 | 16.3 |
| Usual way, with those already counted by study 167 | 1,069 | 0.039 | 0.025 to 0.052 | 21.5 | 18.3 |
| The other way, three hands | 832 | 0.050 | 0.029 to 0.070 | 31.5 | 18.2 |
| the same, hand 1 alone | 348.5 | 0.030 | −0.003 to 0.065 | 10 | 6.7 |
| the same, hand 2 alone | 270 | 0.069 | 0.032 to 0.110 | 10 | 5.8 |
| the same, hand 3 alone | 213.5 | 0.059 | 0.023 to 0.105 | 11.5 | 5.7 |
| All passages where the first sign changes | 2,140 | 0.041 | 0.029 to 0.052 | 60 | 42.1 |
| The same, any word of the line above | 2,141.5 | 0.067 | 0.046 to 0.087 | 392 | 346.7 |
| `o` then `q` | 118.5 | 0.053 | −0.004 to 0.107 | 3 | 2.9 |
| `q` then `o` | 66.5 | 0.113 | 0.016 to 0.218 | 7 | 2.1 |
| `d` then `q` | 112 | 0.034 | −0.035 to 0.095 | 0 | 0.3 |
| `q` then `d` | 59.5 | 0.037 | −0.063 to 0.116 | 0 | 0.3 |
| `q` then `y` | 67 | 0.109 | 0.049 to 0.179 | 3 | 1.6 |
| `y` then `q` | 31 | −0.053 | −0.138 to 0.035 | 0 | 0.5 |
| `y` then `d` | 103 | 0.032 | −0.019 to 0.085 | 2.5 | 1.3 |
| `d` then `y` | 67.5 | 0.086 | 0.020 to 0.163 | 2 | 2.3 |

- **The answer is no**, for the three hands together. The second program finds the same values: 532 compared, none different, with a tolerance of 0.006 for the bounds and 0.01 for the shares of draws, because the two programs do not draw the same sheets.
- **Hand 2 alone** would leave a small doubt: its upper bound is 0.084, just above the limit. It would need 0.25 to 0.28.
- **At most, about a quarter.** If all of P came from the gesture, its upper bound (0.047) would be what our fabricated books give for a quarter of the order (0.050, or 0.042 with one more change).
- **It does not follow the order.** P is not larger in the usual way than in the other one.
- **The wider reading** (any word of the line above) gives 0.067. It was not tested against anything, and nothing is concluded from it.

### Added after seeing the answer

Program: `apres_coup.py`. The second program does not recount these numbers.

**Is the small resemblance tied to the line just above?** All passages where the first sign changes, for two lines of the same paragraph one to five lines apart. The control words are six lines away or more, so that the distances can be compared with one another.

| Distance | Number | P | 5 % to 95 % | Identical rests | Same, by chance |
|---|---:|---:|---:|---:|---:|
| 1 line apart | 2,139 | 0.044 | 0.031 to 0.056 | 60 | 44.2 |
| 2 lines apart | 1,389 | 0.027 | 0.011 to 0.043 | 41 | 36.6 |
| 3 lines apart | 1,052.5 | 0.011 | −0.004 to 0.025 | 23 | 22.8 |
| 4 lines apart | 782.5 | 0.024 | 0.004 to 0.044 | 19 | 20.5 |
| 5 lines apart | 608.5 | −0.003 | −0.020 to 0.015 | 8 | 13.5 |

It fades within a few lines. This looks like the family likeness of neighbouring lines met in studies [171](../2026-12-25-ligne-par-ligne/METHODS.md) and [174](../2026-12-25-ordre-des-debuts/METHODS.md#added-after-seeing-the-answer), not like a copy of the word just above.

**Identical rests only.** Usual way, one line apart, same control: 21.5 seen, 21.1 expected, P = 0.000 (−0.009 to 0.009).

**Usual way minus the other way**, with the same sheets drawn on both sides: −0.011 (−0.037 to 0.013).

**One sheet left out**, each of the 46 in turn. P goes from 0.025 (without M5) to 0.033 (without M4), the highest upper bound is 0.050, and the answer stays *no* every time.

## Reproduce

From the root of the repository, with Python 3.9 or later and no other library:

```sh
python3 -B research/2026-12-25-mot-du-dessus/dessus.py --essais
python3 -B research/2026-12-25-mot-du-dessus/dessus.py
python3 -B research/2026-12-25-mot-du-dessus/recompte.py
python3 -B research/2026-12-25-mot-du-dessus/apres_coup.py
```

The first command takes about half a minute on four cores and rewrites `ESSAIS.json`. The second runs the test in a few seconds and writes `RESULTAT.json`. The third compares. The fourth, added after the answer, takes a few seconds. The Nuremberg lines need the archive described in the notes of [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md): `dessus.py --nuremberg labels.zip`.

The *Divine Comedy* and Macer's *De viribus herbarum* were already in this repository. The Nuremberg letterbooks are not copied here. Credits are in [NOTICE.md](../../NOTICE.md).

Written by Claude (Anthropic), an AI assistant, at the request of the owner of the repository. No independent reader has checked it.
