# Where does rule 6 apply?

**Fixed before computing, 23 December 2026 UTC.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Program](dessus.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Results](RESULTAT.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

**Result.** Mid-line, no avoidance of the sign above shows in hand 1: 246 repeats for 232.9 expected in ZL, 217 for 210.6 in IT. After a drawing the test is undecided: 31 for 37.2 and 33 for 39.7. By the rules fixed in advance, "everywhere" is ruled out. Two answers remain, "at every start" and "mostly at the start of the line". Rule 6 stays as it is.

This note was first published in commit `b6409cf2`, before the computation. The result above, the sections *Results* and *Added after the result*, the links to later files and the commands that check them were added afterwards. The credit line now also names the computation, the command that ran `mesurer` now checks its output instead, and the last line gives both durations. Nothing else changed.

## Question

Two consecutive lines of a paragraph open with the same sign less often than expected by chance (rule 6). Where did the scribe avoid the sign above? Two places never counted before separate the answers.

| After a drawing | Mid-line, under another word | Answer |
|---|---|---|
| avoids | avoids | everywhere |
| avoids | does not avoid | at every start, including after a drawing |
| does not avoid | does not avoid | mostly at the start of the line |
| does not avoid | avoids | everywhere but weakly, or everywhere except after a drawing |

"Undecided" rules nothing out, so it leaves several answers standing. Rule 6 then stays as it is.

The outcome locates the avoidance. It does not name its cause.

- "At every start" is compatible with an opening habit, with a scribe who looks up only when starting, with a right-hand block written separately, and with rule 3: at both starts the previous word does not govern the first sign, so the scribe was freer to avoid.
- "Mostly at the start of the line" is compatible with an order of openings, with content, and with a scribe who looks up mostly there. It does not exclude a weaker avoidance after a drawing.

## Known beforehand

- The pages are open and have been studied here before. ZL and IT transcribe the same manuscript, so their agreement is not a replication.
- Rule 6 at the start of the line, for all three hands.
- Which signs occur at the two new places, hence the repeats expected by chance. After a drawing, `d`, `y` or `s` open 45 % of words in ZL and 44 % in IT, against 42 % at the start of the line and 24 % and 25 % mid-line. (Study 163 gave 47 % after a drawing because it also counted lines cut several times.)
- One repeat after a drawing is already published. On f53r, lines 6 and 7 both resume with `y` ([study 92](../2026-12-14-autour-des-tiges/RAPPORT.md)). A few other lines were seen when the files were opened, without any count.
- [Study 93](../2026-12-14-reperes-du-copiste/RAPPORT.md) found that a word slightly resembles the word above it, all hands together. It did not report first signs. [Study 57](../2026-11-18-du-dessin-au-paragraphe/lignes/RAPPORT.md) counted 17 whole words identical to the word above among 1,238, against 12 to 15 by chance. [Study 78](../2026-12-18-listes-et-nombres/RAPPORT.md) compared words of the same rank in consecutive lines: 1.00 times chance in ZL and 1.34 in IT on the A pages, 1.68 and 1.70 on the B pages. Together these make "everywhere" unlikely in advance.
- [Study 163](../2026-12-22-regles-des-scribes/METHODS.md) published another chance value after a drawing, 38.7 in ZL and 39.4 in IT, with signs kept inside their run of consecutive lines. It depends on the order of the signs, so it carries a weak hint about the result. The limits were set without regard to it.
- Neither the author nor the reviewers counted the actual repeats at the two new places. The reviewers worked on copies in which these signs had been redistributed within each page. While testing a correction, one reviewer saw the effect of about a dozen real lines on the totals of the two reading-order measures.
- No earlier count of this kind was found in this repository or by a web search. The voynich.ninja forum and a related paper ([Steckley and Steckley, 2024](https://arxiv.org/abs/2404.13069)) could not be reopened, so it may already have been published.

## Reading rules

The reading rules are those of [study 163](../2026-12-22-regles-des-scribes/METHODS.md), with the same reader, `regles.py`: paragraph loci `P0`, hands of Lisa Fagin Davis, first reading of `[a:b]`, and `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` as one sign each. A word whose first sign is unreadable has no sign. Lines that open a paragraph are left out.

## Places and pairs

**After a drawing.** A line cut by exactly one drawing (`<->` or `<~>`) has one place, the first sign after it. Two lines make a pair when their locus numbers follow each other in the same paragraph and both have a place. A numbered stray sign in the margin breaks the sequence, as in study 163. This leaves out eight pairs, one on f11v and seven on f49v.

**Mid-line.** A place is the first sign of a word that follows a space marked as certain (`.`). Words that open the line or follow a drawing are excluded. Doubtful spaces (`,`) do not split words, because the map does not split them.

- The position of a word is the left edge of its ink on the photograph, in the [map by Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) (CC BY 4.0). The map follows ZL and numbers its words in the same order. A word is dropped when the map does not place it, or when its letters there differ from ZL. Only the letters `a` to `z` are compared: unreadable signs, and rare signs written as a number (such as `@204;`), are ignored on both sides.
- An IT word takes the position of the ZL word it corresponds to, by aligning the two lines word by word (`difflib`, ZL first, equal words or replaced runs of equal length). The separator before it is the one IT gives.
- Each word is paired with the mid-line word of the previous line that starts nearest, on the same photograph, if the two starts are at most 38 pixels apart. This is close to the median width of one sign in hand 1 (37 pixels). Signs are narrower in hands 2 and 3 (31 pixels), where the same limit is used.
- Study 93 placed words with the same map. It checked 40 windows on the photographs and accepted 39.

## Measure and decision

For a page with `n` places, paired or not, `m` pairs and `k` occurrences of a sign, the expected number of repeats is `m·Σk(k−1)/(n(n−1))`. It is the exact mean over all redistributions of the page's signs on the same places. The score is observed over expected, summed over pages.

The margin is the central 95 % of 20,000 resamples of the folded sheets that hold at least one pair, rounded to three decimals. At each place, in ZL and in IT:

- **avoids** if the upper bound is below 1,
- **does not avoid** if the upper bound is at least 1 and the lower bound is above 0.65,
- **undecided** otherwise, or when ZL and IT disagree.

As in study 163, a measure that rests on fewer than four folded sheets gets no margin and no verdict. No measure here is in that case.

One of two notes goes with the verdict whenever it holds in both texts.

- "Repeats exceed chance": the whole margin is above 1.
- "Weaker than at the start of the line": the verdict is "avoids" and the whole margin is above the mean score, at the same place, of the simulated scribe who avoids as strongly as at the start of the line. These scores are 0.54 in ZL and 0.51 in IT after a drawing, 0.19 and 0.21 mid-line. Because they differ, the scores of the two places must not be compared with each other.

Neither the limits nor the selection of lines will change afterwards, and neither transliteration will be preferred to the other.

**Control.** At the start of the same cut lines, the program must first find the known avoidance, or it stops. It finds it: 5 repeats for 21.6 expected in ZL (margin 0.05 to 0.46) and 5 for 22.2 in IT (0.05 to 0.43).

**Recount.** `recompte.py` repeats the main counts. Another instance wrote its first version from this note before opening `dessus.py`. The rule on unreadable and rare signs in the map was then added, with the ratio to shifted words, and the author of `dessus.py` tidied the code. The two programs share only the reader of study 163 and the map. On a copy with redistributed signs, both programs gave the same counts. If the counts are the same and no bound differs by more than 0.03, which random draws can explain, the margin of `dessus.py` stands. Otherwise the error will be sought and both counts published. The protocol, and this note for the details, prevail over the programs.

## Secondary measures

They cannot change the answer. The first two have a role fixed in advance. The others are descriptive.

- **Well-aligned pairs.** Pairs after a drawing whose two words have a position on the same photograph and start at most 38 pixels apart. In ZL, 120 pairs are aligned, 28 are not and 39 have no known position (107, 20 and 62 in IT). The expected number still uses all the places of the page. If their verdict is the opposite of the main one, this will be reported with the answer.
- **Shifted words.** Every pair of mid-line words of consecutive lines whose starts are more than 76 and at most 152 pixels apart, not only the nearest. Used only if the answer is "everywhere", the first row of the table. The score of the aligned words is divided by that of the shifted words, on the same resampled sheets. If the whole margin of this ratio is below 1 in both texts, the scribe mainly avoided the sign just above. Otherwise the report will only say that signs of the previous line were avoided.
- **Reading order.** On every line cut by exactly one drawing: the sign that opens the line against the sign after the drawing, then the sign after the drawing against the sign that opens the next line of the paragraph. For a page with `n` such lines, the expected number is `Σa·b/n`, where `a` and `b` count each sign on the two sides. Pages with a single such line are left out.
- **Hands 2 and 3.** After a drawing, hand 2 has only 60 pairs in ZL and 57 in IT. The eight pairs of hand 3 are not counted.
- **Chance of rule 6.** Signs stay within their run of consecutive lines: `Σk(k−1)/L` for a run of `L` lines, as in study 163.
- **Share of shuffles.** `(r+1)/1000`, where `r` counts the shuffles, out of 999, with no more repeats than the manuscript.
- **By sign.** The eight families of the calibration.

## Calibration

Simulated scribes rewrite each page with the same signs on the same places. Each repeated pair of sign `g` multiplies the probability of a page by `exp(force[g])`. The forces are fitted on the starts of lines in ZL, so that each family of signs repeats there as often as in the manuscript. Families are the seven signs expected at least five times at the start of the line, and all others together. A scribe who avoids "once in two" multiplies by `(1 + exp(force[g]))/2` instead, and "once in four" by `(3 + exp(force[g]))/4`.

ZL and IT read the same simulated page, each at its own places. The percentages are those of the joint verdict, over 1,000 trials after a drawing and 200 mid-line, with 500 resamples for each margin.

| Simulated scribe | Mean score, ZL and IT | Avoids | Does not avoid | Undecided |
|---|---:|---:|---:|---:|
| After a drawing, avoids nothing | 1.00 and 1.00 | 2.5 % | 84.6 % | 12.9 % |
| After a drawing, once in four | 0.93 and 0.92 | 10.3 % | 67.0 % | 22.7 % |
| After a drawing, once in two | 0.83 and 0.82 | 33.4 % | 28.1 % | 38.5 % |
| After a drawing, as at the start of the line | 0.54 and 0.51 | 99.7 % | 0 % | 0.3 % |
| Mid-line, avoids nothing | 1.00 and 1.00 | 1.0 % | 95.5 % | 3.5 % |
| Mid-line, once in four | 0.83 and 0.83 | 80.5 % | 11.5 % | 8.0 % |
| Mid-line, once in two | 0.64 and 0.65 | 100 % | 0 % | 0 % |
| Mid-line, as at the start of the line | 0.19 and 0.21 | 100 % | 0 % | 0 % |

The answers combine the two places as if they were independent.

| Simulated scribe avoids | Right | Several | Wrong |
|---|---:|---:|---:|
| everywhere | 99.7 % | 0.3 % | 0 % |
| at every start | 95.2 % | 3.8 % | 1.0 % |
| at the start of the line only | 80.8 % | 15.9 % | 3.3 % |
| everywhere, once in two | 61.5 % | 38.5 % | 0 % |
| at every start, but once in two after a drawing | 31.9 % | 40.7 % | 27.5 % |

For the scribe who avoids everywhere once in two, "everywhere" and "everywhere but weakly" both count as right. Mid-line, the whole margin of the ratio to shifted words falls below 1 in 2.5 % of trials when nothing is avoided, 60 % once in four and 100 % once in two.

In the manuscript, the start of the line scores 0.36 in ZL and 0.35 in IT. The simulated scribe with the same forces scores higher after a drawing, mainly because signs must repeat there. Few lines per page are cut (a median of 4, against 10 lines at the start), and on 10 of the 52 pages in ZL one sign opens more than half of the cut lines. The composition of the pages forces at least 8 repeats after a drawing and none at the start of the line. The limit of 0.65 is deliberately higher than both simulated means. Study 163 published 0.41 at the start of the line in ZL, 54 repeats for 132, because its chance keeps signs inside their run of lines. Here the chance of the whole page gives 54 for 148.5.

`ETALONNAGE.json` also holds a dry run of the whole chain on a copy with redistributed signs. Its numbers say nothing about the manuscript.

## Limits known in advance

- An avoidance half as strong after a drawing would be missed or misread more often than not.
- A general resemblance between neighbouring lines, such as copied words, would raise the mid-line score. It could hide a weak avoidance.
- The force for `ch` rests on 0 repeats where 5.8 are expected at the start of the line, while `ch` makes 26 % of the repeats expected after a drawing.
- A drawing may sometimes cut a word. Study 92 finds no sign of it but cannot exclude up to 38 %. The sign after the drawing would then not open a word, which would hide avoidance.
- The positions come from a map, not from a new measurement of the photographs.
- One manuscript, one scribe for the main answer, 23 folded sheets after a drawing in ZL and 24 in IT.

## Results

The protocol was committed at 00:12:38 UTC on 23 December 2026, pushed, and compared with the online files. The first computation started at 00:12:51 UTC.

| Hand 1 | Text | Pairs | Seen | Expected | Score | Margin | Verdict |
|---|---|---:|---:|---:|---:|---|---|
| Start of the same lines (control) | ZL | 186 | 5 | 21.6 | 0.23 | 0.05 to 0.46 | avoids |
| | IT | 189 | 5 | 22.2 | 0.23 | 0.05 to 0.43 | |
| After a drawing | ZL | 187 | 31 | 37.2 | 0.83 | 0.61 to 1.06 | undecided |
| | IT | 189 | 33 | 39.7 | 0.83 | 0.64 to 1.01 | |
| Mid-line, under another word | ZL | 1,452 | 246 | 232.9 | 1.06 | 0.96 to 1.19 | does not avoid |
| | IT | 1,307 | 217 | 210.6 | 1.03 | 0.93 to 1.16 | |

No note goes with either verdict.

**Recounts.** The second program found the same counts for the seven measures it repeats: the two places in hand 1, the well-aligned pairs, the shifted words, and hands 2 and 3. No bound differed by more than 0.006. It does not repeat the control, the reading order, the chance of rule 6, the shuffles or the table by sign. After the computation another instance rewrote both the reader and all these counts without importing anything from the repository, and found the same numbers. That third program is not archived here.

| Secondary measure | ZL: seen / expected, score | IT: seen / expected, score |
|---|---|---|
| After a drawing, well-aligned pairs (undecided) | 21 / 24.3, 0.86 [0.55, 1.15] | 20 / 22.5, 0.89 [0.59, 1.16] |
| After a drawing, chance of rule 6 | 31 / 38.7, 0.80 [0.64, 0.93] | 33 / 39.4, 0.84 [0.69, 0.97] |
| Mid-line, shifted words | 443 / 386.7, 1.15 [1.03, 1.27] | 407 / 348.0, 1.17 [1.04, 1.31] |
| Start of the line, then after the drawing | 51 / 42.5, 1.20 [0.91, 1.49] | 51 / 43.9, 1.16 [0.91, 1.41] |
| After the drawing, then start of the next line | 28 / 37.8, 0.74 [0.48, 1.04] | 30 / 39.2, 0.77 [0.50, 1.06] |
| Hand 2, after a drawing | 11 / 8.3, 1.33 [0.94, 1.86] | 9 / 6.9, 1.31 [0.83, 2.22] |
| Hand 2, mid-line | 315 / 276.8, 1.14 [0.93, 1.33] | 285 / 255.7, 1.11 [0.91, 1.30] |
| Hand 3, mid-line | 351 / 340.1, 1.03 [0.95, 1.15] | 318 / 300.0, 1.06 [0.97, 1.17] |

- The well-aligned pairs are undecided too, so they do not contradict the main verdict.
- With the chance of rule 6, the whole margin after a drawing is below 1 in both texts. Taken as the main measure, it would have read "avoids". The protocol had made it descriptive, so the verdict stays undecided.
- Share of shuffles with no more repeats than the manuscript: 0.085 in ZL and 0.065 in IT after a drawing, 0.849 and 0.699 mid-line.
- Shifted words repeat more than chance in both texts. Neighbouring lines share signs, which can hide a weak avoidance, as stated in advance. The ratio of aligned to shifted words, kept for the answer "everywhere", is 0.92 in ZL (0.80 to 1.07) and 0.88 in IT (0.76 to 1.03).
- Reading order: neither margin excludes 1. Ten lines written to the right of a numbered stray sign (one on f11v, nine on f49v) have no line start under the rules of study 163. They are left out of the first of the two measures, which this note did not say before the computation.

Hand 1 by sign, repeats seen / expected by the chance of the page. The start of the line covers all lines, not only the cut ones. It comes from the calibration.

| Sign | Start of the line, ZL | IT | After a drawing, ZL | IT | Mid-line, ZL | IT |
|---|---:|---:|---:|---:|---:|---:|
| `o` | 1 / 39.2 | 1 / 39.5 | 3 / 5.7 | 5 / 7.8 | 41 / 45.0 | 34 / 38.8 |
| `y` | 20 / 31.6 | 18 / 29.9 | 7 / 7.2 | 6 / 6.8 | 3 / 4.0 | 3 / 4.0 |
| `d` | 15 / 29.2 | 15 / 29.6 | 9 / 10.6 | 9 / 10.9 | 55 / 44.6 | 51 / 42.3 |
| `q` | 1 / 23.6 | 1 / 23.5 | 0 / 0.2 | 0 / 0 | 19 / 19.3 | 17 / 17.7 |
| `sh` | 5 / 7.8 | 5 / 7.8 | 2 / 1.1 | 2 / 1.0 | 11 / 11.0 | 10 / 9.8 |
| `s` | 11 / 6.2 | 9 / 5.6 | 2 / 2.2 | 2 / 2.5 | 5 / 3.2 | 4 / 2.8 |
| `ch` | 0 / 5.8 | 0 / 5.8 | 8 / 9.8 | 9 / 10.4 | 90 / 92.6 | 78 / 83.0 |
| others | 1 / 5.1 | 2 / 4.7 | 0 / 0.3 | 0 / 0.3 | 22 / 13.0 | 20 / 12.2 |

## Added after the result

These trials are exploratory. They change no verdict. [Program](apres_coup.py) · [Output](APRES_COUP.json)

### After a drawing

- **The published pair of f53r.** Without it there are 30 repeats for 36.7 in ZL (0.59 to 1.05) and 32 for 39.2 in IT (0.62 to 0.999). Still undecided.
- **The eight pairs left out in advance.** They are f11v 4–6 and f49v 30–32, 38–40, 40–42, 42–44, 44–46, 46–48 and 48–50. They hold 6 repeats where the page gives about 3. With them ZL has 37 for 40.4 (0.68 to 1.14) and IT 39 for 43.0 (0.70 to 1.11). This would read "does not avoid", and leave one answer, "mostly at the start of the line". With them the chance of rule 6 no longer reads "avoids" in both texts (0.69 to 0.98 and 0.73 to 1.02). The exclusion was published before the computation, so the verdict stands.
- **One sheet fewer.** The verdict stays undecided for 22 of the 24 sheets. Without sheet O1 (f87 and f90) it becomes "avoids". Without G3 (f51 and f54) it becomes "does not avoid".
- **How strong an avoidance is excluded?** A simulated scribe who avoids as at the start of the line makes 20.1 repeats on average in each text. None of 1,000 trials reaches both 31 in ZL and 33 in IT. The force of `ch` is poorly known. If this scribe spares `ch`, the average is 27.6 and 28.2, and 105 trials do as well as the manuscript. But `o`, repeated once for 39.2 expected at the start of the line, repeats 3 times for 5.7 here (5 for 7.8 in IT). No trial of either scribe repeats `o` that often. An avoidance as strong as at the start of the line is therefore excluded. Only a weaker one remains possible.
- **What is left to count.** For hand 1, 57 pairs in ZL and 63 in IT: the eight above, and 49 and 55 where both lines hold a drawing and at least one holds several. The signs of the latter were not compared. Adding them would not give a safe answer: the eight pairs alone change the verdict, and the calibration above splits a scribe who avoids once in two between the three verdicts.

### Mid-line

- **One sheet fewer.** The verdict never changes.
- **Which avoidance would be missed?** The calibration above ignores the resemblance between neighbouring lines. Here every repeat is made more likely by one constant factor, set so that a scribe who avoids nothing scores 1.16, as the shifted words do. Over 200 trials each, the verdict is then "does not avoid" 90.5 % of the time for a scribe who avoids once in four, 57.5 % once in three and 1 % once in two ("avoids" in 97 %). So the result rules out an avoidance once in two, not once in four. This share depends on the resemblance assumed, and the margin of the shifted words runs from 1.03 to 1.27 in ZL. The published calibration had given 11.5 % for once in four.

### A direction between line openings

While preparing the test we saw that some openings follow one another more often in one direction than in the other: `y` then `d`, `d` then `q`, `q` then `y`. This was before the protocol was committed, and the protocol does not mention it. In ZL, hand 1 goes this way 109 times and the other way 59 times, hand 2 112 and 60 (108 and 58, 112 and 60 in IT). In ZL, 19 of the 27 sheets of hand 1 lean this way and 5 the other way, 10 and 1 of the 12 sheets of hand 2.

- **Only the direction is unequal.** `d` is not the most frequent opening after `y` in hand 1, nor `y` after `q` in either hand. A symmetric avoidance has no preferred direction.
- **It was picked after looking.** Seven frequent signs give 70 such cycles of three. In hand 1 the clearest is `q`, `y`, `o` (a difference of 72 in ZL and 70 in IT), and this one comes second with 50. In hand 2 it comes first with 52. If no direction were preferred, the order of the lines of a whole sheet could be reversed. Over 4,999 such random reversals, one of the 70 cycles is as clear in 4.9 % and 4.6 % of draws for hand 1 (ZL and IT), in 0.5 % and 1.0 % for hand 2.
- **Rank explains little of it.** Openings change with the rank of the line in its paragraph. Exchanging them between lines of the same rank gives a mean difference of 8.2 in hand 1 (both texts), 1.5 and 2.4 in hand 2 (exact values).
- **It explains almost nothing of rule 6 in hand 1.** There, `y`, `d` and `q` follow one another 168 times for 161 by chance, while 54 repeats are seen for 148.5. In hand 2 it is 172 for 134.
- **Hand 3.** These passages were neither counted nor displayed. Only the signs present on each page were read: chance would give about 90 passages between the three signs, both directions together. The line order of hand 3 is not new, though. [Study 163](../2026-12-22-regles-des-scribes/METHODS.md) published an aggregate score for it, with and without equal signs ("From one line to the next", `lignes_de_suite` in its `DETAIL.json`). A later test on hand 3 would not be fully blind.

Protocol, programs, computation and reviews: Claude (Anthropic), an AI assistant. No human has reviewed them.

## Reproduction

```sh
python3 -B research/2026-12-23-signe-du-dessus/dessus.py etalonner --verifier
python3 -B research/2026-12-23-signe-du-dessus/dessus.py mesurer --verifier
python3 -B research/2026-12-23-signe-du-dessus/recompte.py
python3 -B research/2026-12-23-signe-du-dessus/apres_coup.py --verifier
```

Standard library only, Python 3.9 or later, no network. The first and last commands take about a minute each.
