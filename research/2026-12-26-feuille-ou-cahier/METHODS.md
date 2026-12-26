# Methods · Loose sheets, or a quire already assembled?

**Published before any leaf was weighed against its true companions.** [Protocol, in French](PROTOCOLE.md) · [Program](feuille_ou_cahier.py) · [Second program](recompte.py) · [Trials](ESSAIS.json)

## Idea

A quire is a set of folded sheets nested in each other, so each sheet carries two leaves that are usually far apart in the book. A scribe who worked sheet by sheet wrote these two leaves one after the other. A scribe who wrote in an assembled quire went from each leaf to its neighbour. [Study 178](../2026-12-25-paragraphe/METHODS.md) and [study 179](../2026-12-26-page-tournee/METHODS.md) found that nearby lines resemble each other and that much of this likeness crosses from recto to verso. It can therefore serve as a clue to what was written in one go.

**The balance.** Take a leaf. On one side, the other half of its sheet. On the other, its neighbours in the book, which are on other sheets. Compare how much each resembles it.

In a nested quire the two halves of a sheet are on average farther apart, in leaves, than any other pair of leaves. Shuffling the sheets of a quire afterwards does not change this. So writing in assembled quires cannot by itself make halves more alike than neighbours, unless habits last for whole quires and the sheets were later scattered over the book.

## Material

Transcriptions ZL3b-n and IT2a-n, reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md), pages and words of study 179: readable words, neither first nor last in the line, not next to a drawing, at least three signs after dropping `q` before `o`. Hands are those of Lisa Fagin Davis (not proven here). The kind of page is the `$I` field of the header.

- **Weighed leaves**: ordinary leaves for which both companions exist in the same hand and kind of page. Neighbours are the leaves numbered one less and one more, in the same quire and on another sheet. Leaves whose other half is also their neighbour (the middle of a quire) are not weighed, but they can be neighbours.

| Group | Leaves | Sheets | Leaves weighed |
|---|---:|---:|---|
| Hand 1, plants (`H`) | 24 | 12 | 1–3, 6–11, 14–19, 22–24, 27, 30, 35, 38, 51, 54 |
| Hand 2, plants (`H`) | 4 | 2 | 33, 34, 39, 40 |
| Hand 3, stars (`S`) | 12 | 6 | 103–108, 111–116 |
| Hand 2, baths (`B`) | 8 | 4 | 75–78, 81–84 |

- **Other pages** of the same hand and kind, fold-outs included, only serve in the reference.

## Measure

Each word, with its two edges added as signs, is cut into overlapping pieces of n signs. For two pages a and b, L(a, b) = Σ c_a(m) · c_b(m) · w(m), where c counts piece m on the page and w depends on its total count N(m) in that hand and kind of page.

| Dial | n | w(m) | Role |
|---|---:|---|---|
| main | 2 | 1 / √N(m) | all answers |
| words | 3 | 1 / N(m) | rare pieces dominate |
| habits | 2 | 1 | everyday pairs dominate |

**Reference.** For pages a and b, the expected likeness is that of a with all pages of *other* folded sheets, same hand, same kind of page. The sheets of a and of b are both left out. The class is the place in the paragraph (first line, last line, middle). Expected = Σ over places o of k_b(o) · Σ_m c_a(m) · w(m) · T(o, m) / T(o), where k_b(o) counts the pieces of b at place o, T(o, m) those equal to m at place o on the other sheets, and T(o) their total. Every page of the group counts in N(m), weighed or not.

**One weighing** is a leaf with its pages A, the pages M of the other half, the pages V of its neighbours, and its own pages. For each of the three comparisons, observed and expected likeness are summed over all pairs (a, b), a in A and b in the companion set, and divided by the total number of pieces of b over these pairs. Recto against verso uses both orders of the pair and never a page with itself. With m and v the numbers of pieces for M and V, all six numbers are then multiplied by h = m · v / (m + v). They are summed by sheet of the weighed leaf.

Groups are pooled as in study 178: each is scaled so that its expected values (M plus V) add up to its number of weighings. Then

- half = observed / expected with the other half, neighbours = the same with the neighbours, other side = the same between recto and verso, R = half / neighbours;
- P = (half − 1) − ½ (other side − 1), positive when more than half of the recto/verso likeness crosses the fold;
- share that crosses = (half − 1) / (other side − 1), given only when the other side is surely above 1.

Margins: jackknife, one folded sheet removed at a time, Student's law, 95 %, on the logarithm for R and the three ratios. Weights and reference are not recomputed when a sheet is removed. A neighbour also serves in the weighing of other sheets, so these margins could be too narrow. In the trials below, they missed the mean R of their own series 70 times of 1,200, all hands pooled (5.8 %, where 5 % is expected). They missed it 62 to 73 times for hand 1, hand 2 and the strict reading, and 90 times for hand 3, whose margin is therefore slightly too narrow.

**Strict reading.** The weighing is a single page. M is the page on the same side of the opened sheet, V the page that faces it in the book: a recto faces the verso of the leaf before, a verso the recto of the leaf after. In both cases the companion is on the opposite face (recto against verso). A page without both companions is not weighed. There are 67 weighings.

## Decision

Each statement must hold in both transcriptions.

- *Sheet by sheet* (`feuille par feuille`): R surely above 1 and P > its margin.
- *The sheet wins* (`la feuille l'emporte`): R surely above 1, otherwise.
- *Assembled quire* (`cahier assemblé`): R surely below 1.
- Otherwise *undecided* (`indécis`).
- Main answer: all hands pooled. Then each hand, then the strict reading. The two other dials are reported without an answer.

## Trials

One text is made each time, so a sure answer needs one reading here and two in the manuscript.

**Simulated hands** use the hand of [study 177](../2026-12-25-mots-inventes/METHODS.md). Its taste for each sign is multiplied by a log-normal factor with a part of its own for each page and a part that follows the way of working. The variance of the second part was set so that recto and verso resemble each other as in the manuscript, on average: `COMMUN` in the program. The first part comes from study 179: `PROPRE`. Orders of writing:

- *Whole sheet*: one draw per sheet. *Leaf by leaf*: one per leaf. *One style per quire*: one per quire. *Fixed habits*: none.
- Otherwise tastes drift from each page written to the next, with correlation 0.8 on plant pages and 0.95 elsewhere (*medium*), 0.95 and 0.98 (*slow*), 0.65 and 0.9 (*fast*). Taste is thus nearly the same on two pages written one after the other, and unrelated after many pages.
- *Booklet*: sheets in random order, each folded and written 1r, 1v, 2r, 2v. *Booklet, book order*: the same, sheets in the order of the book. *Flat*: sheets in random order, outer side then inner side.
- *Quire*: leaves in the order of the book. *Quire, then shuffled*: the sheets of each quire were nested in another order when written. *Quires, then scattered*: quires of four sheets taken at random over the whole book.

**Known books**, Pliny, *Macer*, two cookbooks, and Pliny under two substitution methods, are poured into the same pages, sheet by sheet (booklet) or in the order of the book, starting at a random chapter.

**Two controls.** *Shuffled*: the scribes' own words are moved at random between pages but keep their place in the page, the paragraph and the line. *False companions*: the true leaves, each with companions drawn at random, neither its other half nor a neighbour.

Numbers of books, of 40, with each answer (sheet by sheet, the sheet wins, assembled quire, undecided), and mean values, all hands pooled. Then answers only for each hand and for the strict reading.

| Book | All hands: answers | half, neighbours, other side | R | R (words) | R (habits) | Hand 1 | Hand 2 | Hand 3 | Strict reading |
|---|---|---|---:|---:|---:|---|---|---|---|
| Whole sheet, then another | 40, 0, 0, 0 | 1.10, 1.00, 1.10 | 1.100 | 1.19 | 1.086 | 33, 6, 0, 1 | 8, 8, 0, 24 | 36, 1, 0, 3 | 37, 3, 0, 0 |
| Booklet, medium drift | 31, 9, 0, 0 | 1.08, 1.00, 1.10 | 1.083 | 1.15 | 1.073 | 16, 21, 0, 3 | 2, 6, 0, 32 | 13, 6, 0, 21 | 26, 14, 0, 0 |
| Booklet, slow | 38, 2, 0, 0 | 1.09, 1.00, 1.10 | 1.089 | 1.17 | 1.076 | 27, 6, 0, 7 | 1, 4, 0, 35 | 9, 5, 0, 26 | 30, 4, 0, 6 |
| Booklet, fast | 22, 17, 0, 1 | 1.08, 1.00, 1.11 | 1.081 | 1.15 | 1.070 | 9, 23, 0, 8 | 1, 4, 0, 35 | 12, 8, 0, 20 | 17, 22, 0, 1 |
| Booklet, book order, medium | 15, 5, 0, 20 | 1.08, 1.05, 1.10 | 1.026 | 1.05 | 1.022 | 3, 5, 0, 32 | 0, 2, 0, 38 | 2, 0, 0, 38 | 7, 6, 0, 27 |
| Flat, medium | 40, 0, 0, 0 | 1.11, 1.00, 1.10 | 1.111 | 1.21 | 1.097 | 35, 4, 0, 1 | 7, 6, 0, 27 | 24, 0, 0, 16 | 40, 0, 0, 0 |
| Quire, medium drift | 0, 0, 39, 1 | 1.01, 1.08, 1.10 | 0.934 | 0.88 | 0.943 | 0, 0, 27, 13 | 0, 0, 20, 20 | 0, 0, 24, 16 | 0, 0, 40, 0 |
| Quire, slow | 0, 0, 36, 4 | 1.03, 1.08, 1.09 | 0.950 | 0.91 | 0.957 | 0, 0, 24, 16 | 0, 0, 14, 26 | 0, 0, 29, 11 | 0, 0, 34, 6 |
| Quire, fast | 0, 0, 39, 1 | 1.00, 1.07, 1.10 | 0.930 | 0.87 | 0.939 | 0, 0, 31, 9 | 0, 0, 14, 26 | 0, 0, 27, 13 | 0, 0, 40, 0 |
| Quire, then shuffled, medium | 0, 0, 32, 8 | 1.01, 1.07, 1.11 | 0.948 | 0.91 | 0.954 | 0, 0, 15, 25 | 0, 0, 8, 32 | 0, 0, 12, 28 | 0, 0, 24, 16 |
| Quires, then scattered, medium | 0, 11, 0, 29 | 1.03, 1.00, 1.10 | 1.025 | 1.04 | 1.023 | 0, 8, 0, 32 | 0, 0, 0, 40 | 0, 4, 0, 36 | 0, 8, 0, 32 |
| Quires, then scattered, slow | 0, 13, 0, 27 | 1.05, 1.01, 1.10 | 1.035 | 1.06 | 1.032 | 2, 17, 0, 21 | 0, 0, 2, 38 | 0, 2, 0, 38 | 0, 12, 0, 28 |
| Leaf by leaf | 0, 2, 0, 38 | 1.00, 1.00, 1.11 | 1.002 | 1.00 | 1.002 | 0, 0, 2, 38 | 0, 1, 1, 38 | 0, 3, 0, 37 | 0, 2, 2, 36 |
| One style per quire | 0, 0, 5, 35 | 1.06, 1.07, 1.06 | 0.994 | 0.99 | 0.994 | 0, 0, 2, 38 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 0, 3, 37 |
| Fixed habits | 0, 0, 0, 40 | 1.00, 1.00, 1.00 | 1.000 | 1.00 | 1.000 | 0, 0, 1, 39 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 1, 0, 39 |
| Pliny, sheet by sheet | 2, 17, 0, 21 | 1.01, 1.00, 1.02 | 1.012 | 1.10 | 1.007 | 1, 7, 0, 32 | 0, 2, 0, 38 | 0, 4, 2, 34 | 2, 10, 0, 28 |
| Pliny, book order | 0, 0, 10, 30 | 1.00, 1.01, 1.02 | 0.992 | 0.92 | 0.995 | 0, 0, 8, 32 | 0, 0, 3, 37 | 0, 0, 2, 38 | 0, 0, 23, 17 |
| *Macer*, sheet by sheet | 3, 5, 0, 32 | 1.01, 1.00, 1.01 | 1.006 | 1.05 | 1.005 | 3, 4, 0, 33 | 1, 4, 0, 35 | 0, 2, 0, 38 | 2, 5, 1, 32 |
| *Macer*, book order | 0, 0, 6, 34 | 1.00, 1.01, 1.01 | 0.996 | 0.96 | 0.997 | 0, 0, 4, 36 | 0, 0, 0, 40 | 0, 0, 1, 39 | 0, 0, 8, 32 |
| Dresden cookbook, sheet by sheet | 10, 25, 0, 5 | 1.02, 1.00, 1.02 | 1.020 | 1.14 | 1.012 | 6, 12, 0, 22 | 0, 4, 0, 36 | 3, 9, 0, 28 | 3, 12, 0, 25 |
| Dresden cookbook, book order | 0, 0, 26, 14 | 1.00, 1.02, 1.02 | 0.982 | 0.89 | 0.989 | 0, 0, 13, 27 | 0, 0, 5, 35 | 0, 0, 19, 21 | 0, 0, 23, 17 |
| Munich cookbook, sheet by sheet | 22, 18, 0, 0 | 1.06, 1.00, 1.07 | 1.058 | 1.31 | 1.040 | 18, 12, 0, 10 | 3, 9, 0, 28 | 10, 12, 0, 18 | 20, 19, 0, 1 |
| Munich cookbook, book order | 0, 0, 39, 1 | 1.01, 1.06, 1.07 | 0.958 | 0.82 | 0.970 | 0, 0, 23, 17 | 0, 0, 19, 21 | 0, 0, 25, 15 | 0, 0, 39, 1 |
| Pliny, two signs per letter, sheet by sheet | 0, 2, 0, 38 | 1.00, 1.00, 1.00 | 1.001 | 1.01 | 1.001 | 0, 1, 1, 38 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 1, 1, 38 |
| Pliny, two signs per letter, book order | 0, 0, 2, 38 | 1.00, 1.00, 1.00 | 0.999 | 0.99 | 0.999 | 0, 0, 3, 37 | 0, 0, 1, 39 | 0, 0, 0, 40 | 0, 0, 3, 37 |
| Pliny enciphered with the Naibbe, sheet by sheet | 0, 0, 0, 40 | 1.00, 1.00, 1.00 | 1.000 | 1.00 | 1.000 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 0, 0, 40 |
| Pliny enciphered with the Naibbe, book order | 0, 0, 0, 40 | 1.00, 1.00, 1.00 | 1.000 | 1.00 | 0.999 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 0, 0, 40 |
| Shuffled words | 1, 1, 0, 38 | 1.00, 1.00, 1.00 | 1.001 | 1.00 | 1.000 | 1, 1, 0, 38 | 0, 0, 0, 40 | 0, 0, 0, 40 | 0, 0, 1, 39 |
| False companions, ZL | 0, 0, 1, 39 | 1.00, 1.00, 1.10 | 0.998 | 1.00 | 0.997 | 0, 0, 0, 40 | 0, 1, 3, 36 | 0, 0, 1, 39 | 0, 3, 1, 36 |
| False companions, IT | 0, 0, 0, 40 | 1.00, 1.00, 1.10 | 0.999 | 1.00 | 1.000 | 0, 0, 1, 39 | 0, 4, 1, 35 | 0, 0, 0, 40 | 0, 0, 0, 40 |

**What the test can and cannot see.** It never took one way of working for the other. It leaves half of the books written sheet by sheet *in the order of the book* undecided. *One style per quire* gives a few false *assembled quire*. It cannot tell whether the sheet was flat or folded while it was written: in a preliminary trial, not kept here, inner against outer sides recognised booklets 15 and 23 times of 40 (medium and fast drift), and same side against back to back recognised flat sheets 13 and 23 times. The question is therefore not asked.

## Texts used

The same as in [study 178](../2026-12-25-paragraphe/METHODS.md#texts-used): Pliny, book 16, and its version enciphered with the Naibbe; *Macer floridus*; two cookbooks transcribed by Ralf René Vitasek, the *Dresdner Kochbuch* (doi:10.5281/zenodo.25392783) and the *Meißnisches Küchenbuch* (doi:10.5281/zenodo.25394364), CC BY 4.0. Their texts are not copied here. See [NOTICE](../../NOTICE.md).

## What was already seen

- [Proposal 41](https://github.com/alxbouchard/voynich-research/pull/41), an exploratory study of the same pages in this project, counted shared words. In standard deviations of page pairs (ZL / IT): two sides of a leaf +0.57 / +0.47, two leaves of a sheet +0.40 / +0.44, facing pages on different sheets +0.11 / +0.06, neighbouring leaves on different sheets that do not face each other −0.11 / −0.06. It did not compare the sheet with the neighbours directly, nor with quires written first and shuffled later. The present test is not independent of it.
- [Layfield and Davis](https://doi.org/10.4000/16k0a) argue that the book was made of single sheets bound later in the wrong order. Only extracts were read.
- [Reddy and Knight, 2011](https://aclanthology.org/W11-1511/), asked whether the page most like a given page is a neighbour. Recounted in [study 124](../2026-12-15-lettres-repetees/DOSSIER.md): 35 of 225.
- Looked at in the manuscript while preparing this test: likeness between recto and verso (opened by study 179), between leaves of one quire that are neither halves nor neighbours, and between leaves of different quires. The measure was taken from study 179. Dropping the height in the page was decided on recto and verso.

## Limits

- One manuscript, two transcriptions of it. Two transcriptions are not two proofs. A reader who works in the order of the book could drift and make neighbours alike. This would favour *assembled quire*, not *sheet by sheet*.
- A sheet can be a unit of work for several reasons: writing before assembly, sheets shared out between people, one subject per sheet. The test does not separate them.
- The present order of the leaves is that of the binding. Neighbours in the book may not have been neighbours when it was written.
- Both programs were written by one AI assistant. This is not an independent replication.

## Checks

- [recompte.py](recompte.py) reads the transcriptions with the second reader of [study 176](../2026-12-25-recette/METHODS.md), compares sorted lists of pieces instead of counts, adds up the reference page by page instead of subtracting from totals, and computes Student's law itself.
- Before publication both programs ran on three false texts in which every word had been replaced: 278, 285 and 285 values, 0 different. In the text where each sheet had its own words, both said *sheet by sheet*.

## Commands

Standard library only, Python 3.9 or later. On four cores the trials take about 4 minutes.

```sh
python3 -B research/2026-12-26-feuille-ou-cahier/feuille_ou_cahier.py --essais --recueils FOLDER
python3 -B research/2026-12-26-feuille-ou-cahier/feuille_ou_cahier.py
python3 -B research/2026-12-26-feuille-ou-cahier/recompte.py
```

`FOLDER` holds the two cookbooks, under the file names of their Zenodo records.

Protocol, programs and texts by Claude (Anthropic), an AI assistant. Nobody else has reviewed them.
