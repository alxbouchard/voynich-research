# Methods · Does the likeness of nearby words stop with the paragraph?

**Published before any weighing of the manuscript**, except this line, the two sections of results and the last command. [Protocol, in French](PROTOCOLE.md) · [Program](paragraphe.py) · [Second program](recompte.py) · [Trials](ESSAIS.json) · [Results](RESULTAT.json) · [Report, in French](RAPPORT.md)

## Idea

Nearby words resemble each other ([study 177](../2026-12-25-mots-inventes/METHODS.md), test D). This may come from a hand whose habits drift down the page, or from a subject that changes with the paragraph. A drift does not know where paragraphs end. A subject does.

**The balance.** Take a line and two other lines of the same page at the same distance d (1 to 8 lines), one above and one below, exactly one of which is in the same paragraph. Compare how much each resembles the first line. Distance is the same on both sides, so any steady drift gives the same likeness on both.

## Material

Transcriptions ZL3b-n and IT2a-n, hands 1, 2 and 3 (Lisa Fagin Davis's attribution, not proven here), folded sheets as units. Reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md).

- **Words**: readable, neither first nor last in the line, not next to a drawing, at least three signs after dropping `q` before `o` (as in study 177). First lines of paragraphs are included here.
- **Paragraphs**: a new one begins at each paragraph mark of the transcription. When the chain of lines is broken without a mark, the lines before and after have an unknown relation. Such pairs are not used.
- **Place** of a line in its paragraph: first, last (followed by a paragraph mark or by the end of the page), or middle.
- About 5,900 comparisons in ZL, on 46 sheets.

## Measure

Each word, with its two edges added as signs, is cut into overlapping pieces of n signs. For lines i and j,

L(i, j) = Σ over pieces m of c_i(m) · c_j(m) · w(m),

where c is the number of occurrences of m in the line. Two dials:

- **words**: n = 3, w = 1 / total count of m in the hand, so that rare pieces weigh more;
- **habits**: n = 2, w = 1, so that everyday pairs of signs dominate.

**Far reference.** The likeness expected between line i and any line of place k is computed from all lines of place k on the *other* sheets of the same hand. It corrects for the special look of first and last lines (rules 7, 8, 9).

For each comparison, both likenesses, and both expected ones, are brought to the same number of pieces (weights n_b / (n_a + n_b) and n_a / (n_a + n_b)). They are summed by folded sheet: S and S₀ for the line of the same paragraph, O and O₀ for the other. Hands are pooled in proportion to their number of comparisons. Then

- same = S / S₀, other = O / O₀, ratio R = same / other;
- P = (other − 1) − ½ (same − 1), positive when more than half of the likeness crosses the boundary;
- K = log R(habits) − 0.3 · log R(words).

Margins: jackknife, one folded sheet removed at a time, Student's law, 95 %. Weights and far reference are not recomputed when a sheet is removed.

## Decision

- **The paragraph counts** if log R > its margin. **More than half crosses** if P > its margin. Each must hold in both transcriptions.
- Yes / no: *it stops*. Yes / yes: *it stops in part*. No / yes: *it crosses*. No / no: *undecided*.
- If the paragraph counts, **what changes**: *habits* if K > its margin, *words* if K < −margin, in both transcriptions; otherwise *undecided*. The 0.3 lies between known books (log R(habits) / log R(words) at most 0.20) and simulated hands (0.44 to 0.49).
- Main answer: hands 1, 2 and 3 pooled. Each hand is also given.
- **False boundaries**, a control on the manuscript itself: each paragraph of six lines or more is split in the middle, and only lines of that paragraph are used. If this balance surely leans the same way in both transcriptions, the main answer becomes *undecided*.

## Trials

Known texts are poured into the same lines, 40 times each, starting at a random chapter. *By paragraph*: each paragraph starts a new chapter, cut short or followed by the next one if needed. *Flowing*: the text ignores paragraphs. Simulated books use the hand of study 177, whose taste for each sign is multiplied by a random factor (log-normal, σ = 0.50, 0.42 and 0.36 in hands 1, 2 and 3, set so that the echo of study 177 comes back approximately) that changes at each paragraph, or line by line with a correlation of 0.9, or half and half. In two other kinds, tastes are fixed but 15 % of the words are exact copies of words written above, in the same paragraph or in the eight lines above. *Shuffled*: the scribes' own words are moved at random between paragraphs, keeping their place (first line, second, third, later; last, last but one).

Numbers of books, of 40, with each answer (stops, stops in part, crosses, undecided), and mean values.

| Text | Pooled: answers | same, other | R | R (habits) | What changes: words, habits, undecided | Hand 3: answers | R |
|---|---|---|---:|---:|---|---|---:|
| *Macer*, by paragraph | 40, 0, 0, 0 | 1.34, 1.05 | 1.271 | 1.011 | 40, 0, 0 | 36, 0, 0, 4 | 1.292 |
| Pliny, by paragraph | 34, 5, 1, 0 | 1.57, 1.32 | 1.191 | 1.023 | 30, 0, 9 | 29, 0, 0, 11 | 1.232 |
| Pliny, two signs per letter, by paragraph | 37, 0, 2, 1 | 1.05, 1.02 | 1.025 | 1.005 | 8, 0, 29 | 21, 0, 1, 18 | 1.025 |
| Pliny enciphered with the Naibbe, by paragraph | 0, 0, 5, 35 | 0.97, 1.01 | 0.960 | 1.000 |  | 0, 0, 6, 34 | 0.956 |
| Dresden cookbook, by paragraph | 1, 1, 36, 2 | 1.53, 1.50 | 1.021 | 0.987 | 2, 0, 0 | 1, 0, 24, 15 | 1.026 |
| Munich cookbook, by paragraph | 19, 12, 9, 0 | 1.83, 1.56 | 1.172 | 1.006 | 27, 0, 4 | 7, 3, 7, 23 | 1.146 |
| *Macer*, flowing | 0, 0, 37, 3 | 1.31, 1.33 | 0.987 | 0.997 |  | 0, 0, 19, 21 | 0.989 |
| Pliny, flowing | 0, 0, 40, 0 | 1.50, 1.51 | 0.997 | 1.000 |  | 0, 1, 25, 14 | 1.002 |
| Pliny, two signs per letter, flowing | 0, 0, 36, 4 | 1.04, 1.04 | 0.997 | 1.000 |  | 0, 0, 24, 16 | 0.997 |
| Pliny enciphered with the Naibbe, flowing | 1, 0, 0, 39 | 0.99, 0.99 | 0.999 | 1.000 | 1, 0, 0 | 0, 0, 0, 40 | 0.999 |
| Dresden cookbook, flowing | 1, 0, 21, 18 | 1.28, 1.25 | 1.019 | 1.001 | 1, 0, 0 | 2, 0, 9, 29 | 1.024 |
| Munich cookbook, flowing | 0, 1, 39, 0 | 2.02, 2.05 | 0.989 | 0.997 | 1, 0, 0 | 0, 0, 28, 12 | 0.991 |
| Shuffled words of the scribes | 2, 0, 2, 36 | 1.00, 1.00 | 1.000 | 1.000 | 1, 0, 1 | 1, 0, 1, 38 | 1.000 |
| Habits change at each paragraph | 40, 0, 0, 0 | 1.30, 1.00 | 1.302 | 1.125 | 0, 37, 3 | 39, 0, 0, 1 | 1.204 |
| The same, σ × 0.7 | 40, 0, 0, 0 | 1.14, 1.00 | 1.135 | 1.058 | 0, 17, 23 | 22, 0, 0, 18 | 1.100 |
| Half and half | 38, 0, 1, 1 | 1.25, 1.10 | 1.136 | 1.057 | 0, 14, 24 | 24, 0, 0, 16 | 1.093 |
| Habits drift line by line | 1, 1, 37, 1 | 1.21, 1.21 | 1.001 | 0.999 | 1, 0, 1 | 2, 0, 17, 21 | 1.009 |
| 15 % copied, same paragraph | 40, 0, 0, 0 | 1.98, 1.00 | 1.979 | 1.033 | 40, 0, 0 | 40, 0, 0, 0 | 2.054 |
| 15 % copied, eight lines above | 1, 0, 37, 2 | 1.45, 1.44 | 1.013 | 1.000 | 0, 0, 1 | 0, 1, 18, 21 | 1.006 |

In all texts where the likeness truly stops, the second dial never pointed the wrong way.

**The two cookbooks in their own pages** (one value each): Dresden, 160 leaves, R = 1.35 (1.09 to 1.69), *it stops*. Munich, 50 leaves, R = 1.10 (0.92 to 1.31), *undecided*.

**What these trials show.** The test can give both answers. But *it crosses* does not exclude a subject: the Dresden recipes, a real cookbook, answer so 36 times of 40 in the manuscript's layout, because neighbouring recipes share their words. A cipher that breaks words up, such as the Naibbe, leaves no likeness at all and is *undecided*. Copying within a paragraph looks like a subject. In hand 3 alone the test is weaker.

Other settings were tried on these texts before fixing the measure: whole words, pieces of 2 and 4 signs, other weights, distances up to 3, 4 or 40 lines, first lines left out. They gave the same picture, with less power or without clear gain.

## Results

One run, after publication (commit `43c85aa3`). Values ZL / IT. One sheet holds two hands and counts once for each.

| | Pooled | Hand 1 | Hand 2 | Hand 3 | False boundaries |
|---|---:|---:|---:|---:|---:|
| Comparisons | 5,922 / 5,959 | 1,491 / 1,507 | 2,335 / 2,363 | 2,096 / 2,089 | 2,683 / 2,633 |
| Sheets | 46 / 47 | 26 / 27 | 12 / 12 | 8 / 8 | 46 / 46 |
| Same paragraph | 1.63 / 1.64 | 1.73 / 1.71 | 1.50 / 1.51 | 1.71 / 1.73 | 1.79 / 1.84 |
| Other paragraph | 1.53 / 1.56 | 1.59 / 1.61 | 1.46 / 1.45 | 1.56 / 1.64 | 1.86 / 1.82 |
| R (words) | 1.070 / 1.052 | 1.090 / 1.062 | 1.032 / 1.044 | 1.095 / 1.054 | 0.962 / 1.013 |
| 95 % | 1.01–1.13 / 0.98–1.13 | 0.89–1.33 / 0.86–1.31 | 0.97–1.10 / 0.93–1.17 | 0.99–1.21 / 0.91–1.22 | 0.85–1.08 / 0.90–1.15 |
| P, more than half crosses | 0.21 ± 0.10 / 0.24 ± 0.12 | 0.22 ± 0.33 / 0.26 ± 0.38 | 0.20 ± 0.09 / 0.19 ± 0.09 | 0.21 ± 0.19 / 0.27 ± 0.25 | 0.47 ± 0.22 / 0.40 ± 0.22 |
| R (habits) | 1.008 / 1.004 | 1.025 / 1.020 | 0.997 / 0.996 | 1.006 / 1.002 | 0.985 / 0.991 |
| 95 % | 0.99–1.02 / 0.99–1.02 | 0.98–1.07 / 0.97–1.07 | 0.97–1.02 / 0.97–1.02 | 0.98–1.03 / 0.98–1.02 | 0.96–1.01 / 0.97–1.01 |
| **Answer** | **it crosses** | *undecided* | **it crosses** | **it crosses** | straight |

**It crosses**, for the three hands pooled, for hand 2 and for hand 3. Hand 1 is *undecided*, its margins being too wide. In ZL alone the paragraph counts, slightly (R = 1.070, from 1.010 to 1.134); in IT it does not (1.052, from 0.980 to 1.131), and both were required. The false boundaries are straight. The habits dial does not move.

We expected *it crosses* for the three hands together. We also expected hand 3 alone to be often *undecided*. It was hand 1.

## After the fact

[Program](apres_coup.py) · [Values](APRES_COUP.json). Chosen after seeing the answer. They prove nothing by themselves. "Stops" is 1 − (other − 1) / (same − 1), in %.

| Setting | R, ZL | Stops, % (95 %) | R, IT | Stops, % (95 %) |
|---|---:|---:|---:|---:|
| As announced | 1.070 | 17 (3 to 31) | 1.052 | 13 (−5 to 30) |
| Pairs of signs, equal weights (the habits dial) | 1.008 | 5 (−5 to 16) | 1.004 | 3 (−8 to 14) |
| Whole words | 1.104 | 17 (−16 to 50) | 1.168 | 25 (−4 to 54) |
| Pieces of 2 signs, rare ones weigh more | 1.017 | 7 (−3 to 17) | 1.029 | 11 (−2 to 24) |
| Pieces of 4 signs | 1.111 | 20 (4 to 37) | 1.071 | 14 (−6 to 33) |
| Pieces of 3 signs, equal weights | 1.013 | 6 (−7 to 19) | 1.002 | 1 (−13 to 14) |
| Up to 3 lines | 1.139 | 30 (12 to 48) | 1.093 | 21 (−2 to 45) |
| Up to 40 lines | 1.049 | 12 (−2 to 27) | 1.041 | 10 (−7 to 28) |
| Without first lines of paragraphs | 1.057 | 14 (−4 to 31) | 1.071 | 16 (−4 to 36) |
| Line in a paragraph of 5 lines or fewer | 1.135 | 29 (5 to 54) | 1.076 | 18 (−18 to 55) |
| Line in a paragraph of 6 lines or more | 1.044 | 11 (−4 to 26) | 1.042 | 10 (−8 to 28) |
| Line of the same paragraph above | 1.033 | 8 (−7 to 24) | 1.030 | 7 (−13 to 28) |
| Line of the same paragraph below | 1.102 | 24 (9 to 38) | 1.072 | 17 (0 to 34) |
| Distance 1 | 1.105 | 24 (−19 to 66) | 1.112 | 26 (−9 to 61) |
| Distance 2 | 1.177 | 36 (15 to 57) | 1.092 | 21 (−12 to 55) |
| Distance 3 to 4 | 1.020 | 5 (−20 to 30) | 1.032 | 8 (−16 to 32) |
| Distance 5 to 8 | 1.017 | 5 (−23 to 32) | 1.015 | 4 (−24 to 31) |
| Distance 9 to 16 | 0.960 | −13 (−42 to 16) | 1.003 | 1 (−27 to 29) |

What stops, if anything does, seems to come from lines one or two lines away. The margins are wide.

| Books, 40 of each | Stops, %, median | Share as low as the manuscript | R (words) as low | R (habits) as low |
|---|---:|---:|---:|---:|
| *Macer*, by paragraph | 85 | 0 / 0 | 0 / 0 | 14 / 9 |
| Pliny, by paragraph | 45 | 0 / 0 | 0 / 0 | 2 / 0 |
| Pliny, two signs per letter, by paragraph | 54 | 1 / 1 | 40 / 40 | 34 / 17 |
| Munich cookbook, by paragraph | 33 | 2 / 2 | 2 / 1 | 25 / 20 |
| Dresden cookbook, by paragraph | 3 | 31 / 27 | 32 / 28 | 39 / 39 |
| Habits change at each paragraph | 102 | 0 / 0 | 0 / 0 | 0 / 0 |
| The same, σ × 0.7 | 101 | 0 / 0 | 0 / 0 | 0 / 0 |
| Half and half | 62 | 1 / 0 | 1 / 1 | 0 / 0 |
| Habits drift line by line | 1 | 32 / 31 | 39 / 37 | 36 / 31 |
| 15 % copied, same paragraph | 100 | 0 / 0 | 0 / 0 | 0 / 0 |
| 15 % copied, eight lines above | 6 | 31 / 29 | 33 / 31 | 37 / 32 |

- The share that stops is well below that of Pliny, *Macer* and most books made from the Munich recipes. It fits the Dresden recipes, a slow drift, or copying over the page.
- In none of the 120 books whose hand changes with the paragraph is the habits dial as still as in the manuscript.
- **One sheet removed, everything recomputed**: R from 1.058 to 1.093 (ZL) and from 1.037 to 1.077 (IT). More than half crosses each time. Without sheet S1, the paragraph counts in both transcriptions and the answer becomes *it stops in part*. In the 46 other cases it does not change.

## Texts used

- Pliny, *Natural History*, book 16, and the same text enciphered with the Naibbe: `voynich_20261028/controls/`. *Macer floridus*: [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md#text-and-credits).
- Two 16th-century German cookbooks, transcribed line by line by Ralf René Vitasek (fyndling.de), CC BY 4.0, version 1.0. They are not copied here. *Dresdner Kochbuch*, Dresden, SLUB, Mscr.Dresd.B.204, [doi:10.5281/zenodo.25392783](https://doi.org/10.5281/zenodo.25392783), file `dresden_b204_transkription.txt`, MD5 `384eee733c37ea3b0f35c1d6e970b09d`. *Meißnisches Küchenbuch*, Munich, BSB, Cgm 4128, 1571, [doi:10.5281/zenodo.25394364](https://doi.org/10.5281/zenodo.25394364), file `muenchner_cgm4128_transkription.txt`, MD5 `1762167f66ee5bc661960a909a193f7c`. Titles and the final index are left out.

These books are later than the manuscript and in German. They only show how a real book of recipes behaves.

## What was already seen

All these pages served other questions. Study 177 measured the echo without looking at paragraphs. [Study 171](../2026-12-25-ligne-par-ligne/METHODS.md) compared a few signs from line to line, inside a paragraph or not. The simulated hand and the shuffled words use the words of the manuscript, but no line was compared with another.

Looking for a subject in what changes between blocks of text is not new: [Layfield and Davis](https://dhq-proofing.digitalhumanities.org/000857/000857.html), [Sterneck, Polish and Bowern](https://arxiv.org/abs/2107.02858), [Kummervold](https://arxiv.org/pdf/2612.17262). Seen in search extracts only. We did not find this balance elsewhere, which does not prove that it is new.

## Limits

- *It stops, words change* would fit a subject, but also copying within the paragraph.
- *It crosses* would fit a drifting hand, but also a book whose neighbouring paragraphs share a subject.
- Paragraphs are those of the transcriptions. Hands are an attribution.
- No answer says whether the text has a meaning.

## Checks

The second program reads the transcriptions with its own reader, compares lines word by word, builds the far reference from an index, and computes Student's law itself. It redoes every value and every answer of `RESULTAT.json`. It does not redo the trials.

**Rehearsal.** Both programs were run in full on two fake texts in which every readable word had been replaced: with random words, then with 30 % of the words taken from a small stock proper to each paragraph. 180 values each time, 0 different. Answers: *undecided*, then *it stops, words change*.

## Commands

Python 3.9 or later, standard library only. The trials need the two cookbook files in a folder; without `--recueils` they are skipped.

```sh
python3 -B research/2026-12-25-paragraphe/paragraphe.py --essais --recueils ../recettes
python3 -B research/2026-12-25-paragraphe/paragraphe.py
python3 -B research/2026-12-25-paragraphe/recompte.py
python3 -B research/2026-12-25-paragraphe/apres_coup.py --recueils ../recettes
```
