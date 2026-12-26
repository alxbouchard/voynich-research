# Methods · When the leaf is turned, does the likeness of nearby words cross to the other side?

**Published before any line of a recto was compared with its verso.** Results will be added below without changing this text. [Protocol, in French](PROTOCOLE.md) · [Program](page_tournee.py) · [Second program](recompte.py) · [Trials](ESSAIS.json)

## Idea

Nearby lines resemble each other, and [study 178](../2026-12-25-paragraphe/METHODS.md) found that this likeness crosses paragraph boundaries. Turning the leaf separates three possible sources. The scribe no longer sees the recto, so words taken by eye from the open page stop there. In the herbal the plant changes, so words about the plant stop there too. The hand stays the same, so habits of the moment cross.

**The balance** is that of study 178 with the side of the leaf in place of the paragraph. The recto is read to its end, then the verso. Take a line and two other lines at the same distance d, one before and one after, exactly one of which is on the same side. Compare how much each resembles the first line. Every possible d is used.

## Material

Transcriptions ZL3b-n and IT2a-n, reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md). Hands are those of Lisa Fagin Davis (not proven here). The kind of page is the `$I` field of the page header.

- **Leaves**: ordinary leaves whose two sides are written by one hand and are of one kind. Plants (`H`): 45 leaves of hand 1 on 24 sheets, 10 leaves of hand 2 on 5 sheets. Without plants: 11 leaves of stars (`S`), hand 3, on 7 sheets, and 9 leaves of baths (`B`), hand 2, on 5 sheets. Smaller groups (pharma, hand 3 and hand 5 plants) are left out. f115r holds two hands and is left out.
- **Other pages** of the same hand and kind, such as fold-outs, only serve in the reference.
- **Words**: as in study 178. Readable, neither first nor last in the line, not next to a drawing, at least three signs after dropping `q` before `o`.
- About 3,800 comparisons with plants and 16,600 without, as counted on false leaves and simulated books.

## Measure

Each word, with its two edges added as signs, is cut into overlapping pieces of n signs. For lines i and j, L(i, j) = Σ c_i(m) · c_j(m) · w(m), where c counts piece m in the line and w depends on its total count N(m) in that hand and kind of page.

| Dial | n | w(m) | Role |
|---|---:|---|---|
| main | 2 | 1 / √N(m) | main answer |
| words | 3 | 1 / N(m) | study 178's main dial: rare pieces dominate |
| habits | 2 | 1 | study 178's second dial: everyday pairs dominate |

**Reference.** The likeness expected between line i and a line of a given class is computed from all lines of that class on *other* folded sheets, same hand, same kind of page. The class is the place in the paragraph (first, last, middle) crossed with the height in the page (eight equal parts). A comparison is dropped when either class has fewer than five lines on other sheets.

For each comparison, both likenesses and both expected ones are brought to the same number of pieces, then summed by sheet, as in study 178. Hands are pooled in proportion to their number of comparisons. Then

- same = observed / expected with the line on the same side, other = observed / expected with the line on the other side, R = same / other;
- P = (other − 1) − ½ (same − 1), positive when more than half of the likeness crosses;
- share that stops = 1 − (other − 1) / (same − 1), given only when same is surely above 1.

Margins: jackknife, one folded sheet removed at a time, Student's law, 95 %. Weights and reference are not recomputed when a sheet is removed.

**Why the height matters.** In the last quire, the share of `dy` falls down the page and rises again on the next ([issue 14](https://github.com/alxbouchard/voynich-research/issues/14)). A drift repeated on every page makes the bottom of a recto unlike the top of a verso without any new start. With one or three heights such a drift made our simulated books lean (R up to 1.46 and 1.06). With eight it does not.

## Decision

Each statement must hold in both transcriptions.

- **The side counts**: R surely above 1. **More than half crosses**: P > its margin. **More than half stops**: P < −margin.
- *It stops*: the side counts and more than half stops. *It drops*: the side counts, otherwise. *It crosses*: the side does not surely count and more than half crosses. Otherwise *undecided*.
- **Words change**, **habits change**: R surely above 1 on that dial.
- **With or without plants**: difference between the two shares that stop, margins added in quadrature. *Larger with plants* or *smaller with plants* if sure in both transcriptions, otherwise *no sure difference*. If a share is missing, nothing is compared.
- Main answer: plant pages, hands 1 and 2 pooled. Then pages without plants, then each hand and kind.

## Trials

### On the manuscript, without its true leaves

- **Cut pages**: every page of six lines or more is cut in two, in the middle or at the paragraph start nearest to the middle, and its halves play recto and verso. They should cross.
- **False leaves**: each recto is followed by the verso of a leaf on another sheet, 40 draws. They should stop.

Values ZL / IT.

| | Cut in the middle: same, other, R | Answer | Cut at a paragraph: R | Answer | False leaves: same, other, R | Answers (stops, drops, crosses, undecided) |
|---|---|---|---|---|---|---|
| Plants, pooled | 1.23, 1.21, 1.024 / 1.24, 1.21, 1.026 | crosses | 1.024 / 1.030 | crosses | 1.19, 1.00, 1.187 / 1.19, 1.01, 1.181 | 40, 0, 0, 0 / 39, 1, 0, 0 |
| Without plants, pooled | 1.13, 1.13, 1.001 / 1.13, 1.13, 1.001 | crosses | 1.012 / 1.014 | crosses | 1.12, 1.00, 1.119 / 1.12, 1.00, 1.119 | 25, 15, 0, 0 / 31, 9, 0, 0 |
| Hand 1, plants | 1.26, 1.22, 1.027 / 1.26, 1.22, 1.029 | crosses | 1.029 / 1.033 | crosses | 1.20, 1.01, 1.195 / 1.20, 1.01, 1.188 | 39, 1, 0, 0 / 37, 3, 0, 0 |
| Hand 2, plants | 1.11, 1.11, 1.001 / 1.12, 1.10, 1.011 | undecided | 0.997 / 1.015 | crosses | 1.12, 0.99, 1.133 / 1.13, 0.99, 1.141 | 9, 12, 0, 19 / 14, 9, 0, 17 |
| Hand 3, stars | 1.16, 1.15, 1.006 / 1.16, 1.16, 1.005 | crosses | 1.009 / 1.009 | crosses | 1.14, 1.00, 1.145 / 1.14, 1.00, 1.144 | 18, 22, 0, 0 / 25, 15, 0, 0 |
| Hand 2, baths | 1.06, 1.07, 0.989 / 1.06, 1.07, 0.992 | crosses | 1.020 / 1.026 | undecided | 1.05, 1.00, 1.055 / 1.06, 1.00, 1.057 | 0, 10, 0, 30 / 2, 18, 0, 20 |

### Known books and simulated hands

Known texts are poured into the same lines, 40 times each, starting at a random chapter. One text is made each time, so a sure answer needs one reading here and two in the manuscript. *By side*: each side starts a new chapter, cut short or followed by the next one. *Flowing*: the text ignores sides. Simulated books use the hand of [study 177](../2026-12-25-mots-inventes/METHODS.md), whose taste for each sign is multiplied by a random factor (log-normal, σ = 0.50, 0.42 and 0.36 in hands 1, 2 and 3) that changes at each side, at each leaf, half and half, or line by line with a correlation of 0.9 across the turn. *Down the page*: tastes slide from top to bottom in the same way on every page. *Copied*: tastes are fixed but 15 % of the words are exact copies of words above, on the same side or in the eight lines before, recto included. *Shuffled*: the scribes' own words are moved at random between pages, keeping their class and their place in the line (second, last but one, other).

Numbers of books, of 40, with each answer (stops, drops, crosses, undecided), numbers where words and habits surely change, and mean values.

| Text | Plants: answers | words, habits change | same, other | R | R (words) | R (habits) | Without plants: answers | words, habits change | R |
|---|---|---|---|---:|---:|---:|---|---|---:|
| *Macer*, by side | 2, 3, 0, 35 | 16, 1 | 1.02, 1.00 | 1.014 | 1.16 | 1.008 | 0, 1, 0, 39 | 18, 3 | 1.004 |
| Pliny, by side | 1, 9, 2, 28 | 18, 10 | 1.05, 1.03 | 1.024 | 1.16 | 1.021 | 0, 2, 5, 33 | 8, 1 | 1.004 |
| Pliny, two signs per letter, by side | 1, 4, 0, 35 | 11, 2 | 1.01, 1.00 | 1.003 | 1.02 | 1.003 | 1, 0, 2, 37 | 4, 1 | 1.001 |
| Pliny enciphered with the Naibbe, by side | 0, 0, 0, 40 | 0, 0 | 1.00, 1.00 | 0.997 | 0.98 | 0.998 | 0, 1, 0, 39 | 0, 2 | 0.999 |
| Dresden cookbook, by side | 0, 0, 17, 23 | 0, 0 | 1.03, 1.04 | 0.992 | 1.00 | 0.995 | 0, 3, 17, 20 | 3, 1 | 1.003 |
| Munich cookbook, by side | 0, 7, 17, 16 | 8, 1 | 1.11, 1.09 | 1.018 | 1.15 | 1.008 | 0, 1, 34, 5 | 6, 3 | 1.005 |
| *Macer*, flowing | 0, 0, 4, 36 | 2, 0 | 1.02, 1.02 | 1.001 | 1.01 | 1.002 | 0, 1, 2, 37 | 1, 1 | 1.002 |
| Pliny, flowing | 0, 0, 13, 27 | 1, 0 | 1.05, 1.05 | 1.000 | 1.00 | 1.000 | 0, 1, 18, 21 | 1, 0 | 0.999 |
| Pliny, two signs per letter, flowing | 0, 1, 2, 37 | 0, 0 | 1.00, 1.01 | 0.999 | 1.00 | 1.000 | 2, 0, 2, 36 | 3, 2 | 1.000 |
| Pliny enciphered with the Naibbe, flowing | 0, 0, 0, 40 | 0, 0 | 1.00, 1.00 | 1.000 | 0.99 | 1.000 | 0, 1, 2, 37 | 3, 1 | 1.000 |
| Dresden cookbook, flowing | 0, 0, 2, 38 | 2, 0 | 1.02, 1.02 | 0.999 | 1.01 | 0.998 | 0, 3, 20, 17 | 1, 2 | 1.001 |
| Munich cookbook, flowing | 0, 2, 29, 9 | 1, 2 | 1.10, 1.10 | 0.999 | 1.00 | 0.999 | 0, 1, 35, 4 | 0, 2 | 1.000 |
| Shuffled words of the scribes | 0, 0, 0, 40 | 2, 1 | 1.00, 1.00 | 1.000 | 1.00 | 1.000 | 2, 0, 0, 38 | 2, 3 | 1.000 |
| Habits change at each side | 40, 0, 0, 0 | 40, 40 | 1.21, 1.00 | 1.211 | 1.42 | 1.183 | 39, 1, 0, 0 | 40, 40 | 1.111 |
| The same, σ × 0.7 | 33, 7, 0, 0 | 32, 40 | 1.11, 1.00 | 1.104 | 1.18 | 1.093 | 40, 0, 0, 0 | 40, 40 | 1.056 |
| Half at each side, half at each leaf | 1, 39, 0, 0 | 35, 40 | 1.22, 1.10 | 1.103 | 1.21 | 1.090 | 1, 39, 0, 0 | 40, 40 | 1.052 |
| Habits change at each leaf | 0, 1, 39, 0 | 3, 2 | 1.23, 1.22 | 1.004 | 1.02 | 1.003 | 0, 1, 39, 0 | 0, 1 | 1.001 |
| Habits drift line by line | 0, 0, 35, 5 | 2, 0 | 1.11, 1.11 | 1.000 | 1.00 | 0.998 | 0, 0, 7, 33 | 0, 0 | 1.000 |
| Down the page, same slide everywhere | 1, 0, 6, 33 | 0, 1 | 1.00, 1.00 | 0.998 | 0.99 | 0.999 | 1, 0, 0, 39 | 2, 1 | 1.000 |
| 15 % copied, same side | 20, 14, 0, 6 | 40, 19 | 1.06, 1.00 | 1.055 | 1.62 | 1.030 | 11, 10, 0, 19 | 40, 8 | 1.010 |
| 15 % copied, eight lines before | 0, 2, 8, 30 | 3, 2 | 1.04, 1.03 | 1.005 | 1.03 | 1.003 | 1, 1, 2, 36 | 1, 2 | 1.000 |

Comparison with and without plants, 40 pairs of simulated books (plants / without).

| Plants / without | Larger with plants | Smaller | No sure difference | Nothing to compare |
|---|---:|---:|---:|---:|
| change at each side / change at each side | 1 | 4 | 35 | 0 |
| half and half / half and half | 0 | 0 | 40 | 0 |
| change at each leaf / change at each leaf | 1 | 1 | 38 | 0 |
| change at each side / change at each leaf | 40 | 0 | 0 | 0 |
| change at each side / half and half | 37 | 0 | 3 | 0 |
| half and half / change at each leaf | 40 | 0 | 0 | 0 |

**What these trials show.** The test can give both answers for a likeness as strong as the manuscript's. It is weaker for real books, whose likeness is weaker. *Macer*, a real herbal with one plant per side, is seen by the words dial 16 times of 40 and hardly ever by the main dial. So *it crosses* does not exclude words about the plant. It only excludes them as the main source of the likeness. Habits that change at each side move both dials. A subject, or copying on the page, moves the words dial more than the habits dial.

Other settings were tried on these texts and landmarks before fixing the measure: pieces of 1, 2, 3 and 4 signs, whole words, weights with exponents 0, 0.5 and 1, distances up to 4, 8, 12, 20 and 40 lines, and 1, 3, 5, 8 and 10 heights. No true leaf was used.

## Texts used

The same as in [study 178](../2026-12-25-paragraphe/METHODS.md#texts-used): Pliny, book 16, and its version enciphered with the Naibbe; *Macer floridus*; two cookbooks transcribed by Ralf René Vitasek, the *Dresdner Kochbuch* (doi:10.5281/zenodo.25392783) and the *Meißnisches Küchenbuch* (doi:10.5281/zenodo.25394364), CC BY 4.0. Their texts are not copied here. See [NOTICE](../../NOTICE.md).

## What was already seen

- All these pages served in earlier studies. Study 178 compared lines of the same page with each other.
- [Proposal 41](https://github.com/alxbouchard/voynich-research/pull/41) counted words shared by whole pages: the two sides of a leaf share more than two pages of the same quire and hand taken at random (+0.57 and +0.47 standard deviations). So *other* was expected to be above 1. It did not compare this with the likeness inside a side.
- [Reddy and Knight, 2011](https://aclanthology.org/W11-1511/), asked whether the page most like a given page is a neighbour. Recounted in [study 124](../2026-12-15-lettres-repetees/DOSSIER.md): 35 of 225. [A 2026 report](https://www.academia.edu/180128705) appears to find words shared by neighbouring leaves. Only extracts were read.
- A false leaf can bring two facing pages together by chance. Only means of 40 draws were looked at.

## Limits

- One manuscript, two transcriptions of it. Two transcriptions are not two proofs. A reader who works page by page could give each page a slight style of its own. This would look like a stop.
- Turning the leaf also changes the paragraph, the shape of the free space around the drawing, and the time. The cut at a paragraph gives the first effect alone.
- Hand 1 has only plants here and hand 3 only stars. A difference between plants and no plants could also be a difference between hands.
- The order in which the two sides were written is not known. The balance does not depend on it.
- Both programs were written by one AI assistant. This is not an independent replication.

## Checks

- [recompte.py](recompte.py) reads the transcriptions with its own reader (that of study 176), compares lines piece by piece, finds reference lines in an index and computes Student's law itself.
- Before publication both programs ran on three false texts in which every word had been replaced: 271, 287 and 286 values, 0 different. In the text where each side had its own words, both said *it stops* and *words change*.

## Commands

Standard library only, Python 3.9 or later. The trials take about 7 minutes on four cores.

```sh
python3 -B research/2026-12-26-page-tournee/page_tournee.py --essais --recueils FOLDER
python3 -B research/2026-12-26-page-tournee/page_tournee.py
python3 -B research/2026-12-26-page-tournee/recompte.py
```

`FOLDER` holds the two cookbooks, under the file names of their Zenodo records.
