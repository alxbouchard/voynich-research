# Methods · Does filling lines of prose produce the scribal rules of the Voynich?

**Published before books 3, 4 and 5 were opened.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Test](epreuve.py) · [Reading the letterbooks](nuremberg.py) · [Second program](recompte.py) · [Texts with a known answer](etalonnage.py) · [Announced counts](complements.py) · [Added afterwards](apres_coup.py) · [Numbers before the test](ETALONNAGE.json) · [Results](RESULTAT.json) · [Counts added afterwards](APRES_COUP.json)

**Result.** N9, the scribe never read before, and the six scribes together answer as expected: rules 1, 2 and 7 *found*, rules 3 to 6 *not found*. With these scribes, filling lines of prose was not enough to produce rules 3, 4 and 6 of the Voynich. For rule 5 no conclusion is drawn: the only sentence that *Decision* allowed turned out to be wrong. Details and corrections are in [Results](#results). Apart from these lines, the section *Results* and the end of *Commands*, this page is the one published in commit `3b3b8ee0`.

Book 2 was read to write the programs and to choose the measures. It already gives the answers we expect. The closed books are therefore a confirmation on new lines, not a discovery. Their most useful part is scribe N9, never read before, who wrote 42 % of the lines.

**Also seen before.** Other instances of Claude ran drafts of this program on texts already open in this archive: 262 prose and register manuscripts and 24 verse manuscripts of the PEN corpus, six prose texts cut into lines, a verse copy of 1478, the text of Timm and Schinner and 40 texts of [study 79](../2026-12-19-fabrication/RAPPORT.md). In real prose, rules 4 and 5 were not found. In verse manuscripts, rule 4 was found, through capitals. In the text of Timm and Schinner it was found as long as its unmarked paragraphs were not separated. These runs are exploratory and decide nothing here.

## Text and credits

*Nuremberg Letterbooks*, version 1 (2 October 2024), [doi:10.5281/zenodo.13881575](https://doi.org/10.5281/zenodo.13881575), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Martin Mayr, Julian Krenz, Katharina Neumeier, Anna Bub, Simon Bürcky, Nina Brolich, Klaus Herbers, Mechthild Habermann, Peter Fleischmann, Andreas Maier and Vincent Christlein. Data descriptor: [Scientific Data 12, 811 (2025)](https://doi.org/10.1038/s41597-025-05144-z). File `labels.zip`, 262,212,368 bytes, SHA-256 `59e5264acb4546477567e78c8b3d444c472f1a0a5256ee0ee7d0407a70904652`. For books 3 to 5, `epreuve.py` and `complements.py` refuse any other file. Nothing is copied here.

There is one XML file per entry: `nuremberg_letterbooks/diplomatic-regularised/Band{2,3,4,5}/N.xml`. The diplomatic part gives, for each `TextLine`, the scribe (`writerID`), the baseline and the text. The normalised part gives the same text in blocks: `addressee`, `content` and others.

| Lines in the files | N9 | N1 | N7 | N8 | N2 | N6 | others |
|---|---:|---:|---:|---:|---:|---:|---:|
| Book 2 (open) | – | 4,596 | 1,893 | 16 | 698 | 626 | 179 |
| Books 3–5 (closed) | 16,841 | 12,028 | 7,199 | 1,827 | 1,285 | 777 | 373 |

**What was seen of the closed books:** the number of lines, letters and pages of each scribe, counted from the tags. No text was extracted, read or counted. Two other deposits hold, or may hold, the same letters, Zenodo 17193301 and 17193587. A third, 17193069, holds later volumes. Their files were not opened.

These are drafts. In book 2, 386 of 465 files (83 %) and 25 % of the lines have a crossing-out. An [archive notice](https://www.deutsche-digitale-bibliothek.de/item/EJFIZ3J4SATFCNBL7EYKIZPK2WYA3X3U) says the same for the first decades; we know it only from a search extract. The dates of the four books, 1408 to 1423 with gaps, also come from a search extract; book 2 itself carries 1408 and 1409. The parchment of the Voynich dates from 1404–1438 (95 %) by [radiocarbon](../2026-12-15-astres-et-humeurs/HISTOIRE.md), which does not date the writing directly. We have not studied the editors’ transcription rules. Every file of book 2 carries one `writerID` value, which may name several scribes (`1,2,6`). Dates or additions may be by someone else.

## Earlier comparisons with real scribes

The line effects of the Voynich are not our discovery (Prescott Currier, 1976). Several people have already set them against manuscripts transcribed line by line. The first three are preprints.

| Read at the source | What it compares |
|---|---|
| Andreas Jäger, [doi:10.5281/zenodo.24963905](https://doi.org/10.5281/zenodo.24963905) | 41 verse and 76 prose manuscripts. The link between words stops at the end of a verse and goes on in French and Latin prose |
| Dion Jeffares, [doi:10.5281/zenodo.25258491](https://doi.org/10.5281/zenodo.25258491) | 96,796 prose lines. Line-start effects are 7 to 21 times larger in the Voynich, line-end effects 2.5 to 9 times |
| Joe Kugelmass, [doi:10.5281/zenodo.24974488](https://doi.org/10.5281/zenodo.24974488) | 21 Latin manuscripts. Their line-edge habits stay far below those of the Voynich |
| Caroline Vandyck and Mike Kestemont, [doi:10.5281/zenodo.13912699](https://doi.org/10.5281/zenodo.13912699) | In one manuscript, a scribe of Herne writes a short form of *dat* only at line ends, five times, presumably for lack of space. In other manuscripts by this scribe the form is common |
| This project, [issue 21](https://github.com/alxbouchard/voynich-research/issues/21) | 27 Latin manuscripts, 7,335 line changes. The link crosses the line break |

Known to us only through search extracts: Per E. Kummervold (arXiv:2612.17262, 83 Latin manuscripts for the link), the site [artwaste.land](https://artwaste.land/strata/is-the-voynich-manuscript-a-language/), the GitHub repositories [nmoinvaz/voynich-log](https://github.com/nmoinvaz/voynich-log), [coforfe/voynich-decipherment-tests](https://github.com/coforfe/voynich-decipherment-tests) and [glenviddich/voynich-analyse](https://github.com/glenviddich/voynich-analyse), and Émilie Cottereau (2005) as cited by Alpo Honkapohja (2021) on abbreviations at line ends. A repository by elenuvarova announces tests on German scribes of 1400–1450. We did not open it and do not know its results. Credits for each rule are in [study 163](../2026-12-22-regles-des-scribes/METHODS.md).

What this study adds: seven rules judged together, by one program that learns on the other scribes, in one office with identified hands, with the decision published first.

## From the XML to words

1. **Characters.** Text inside `<del>` is struck out, inside `<add>` or `<note>` added, inside `<ex>` supplied by the editors for an abbreviation. `<gap/>` gives one unreadable sign `…`; the word that holds it is left out of every count. Other tags are ignored and listed. White space, line feeds included, separates words. Struck letters are removed. A word entirely struck out disappears.
2. **Signs.** A letter and its combining marks (after NFC) make one sign.
   - **S** (decides): each uninterrupted stretch of supplied letters counts as one sign `*`. Signs whose first character is one of `/ . = - ~ $ : ; , | + Ɉ` are dropped. A word left empty is dropped.
   - **V**: the same, but punctuation is kept. A word made only of punctuation is attached to the word before it, or to the next one if it opens the line.
   - **L**: supplied letters are written out. Decompose (NFD), drop combining marks, lower case, `ſ`→`s`, `ı`→`i`, `ȷ`→`j`, `ꝛ`→`r`, `ʒ` and `Ʒ`→`z`. Keep alphabetic characters and `…` only.
3. **Block of a line.** Reduce each word with version L, then `w`→`uu`, `v`→`u`, `j`→`i`, `y`→`i`, `cz`→`z`, in this order. Do the same for the normalised part; there, struck text is kept as ordinary text. Align both word lists with Python’s `difflib.SequenceMatcher(None, a, b, autojunk=False)`. Words left empty by this reduction are removed first; `a` is the diplomatic list, `b` the normalised one. A line takes the block with most matched words (tie: alphabetical order), or none.

## Ordinary body lines

**A letter** is a file whose `addressee` block, in the normalised part, holds at least one word. Every file has this block. In 53 of the 465 files of book 2 it is empty. These are dropped: titles, charters and lists, and at least two real letters (205 and 272).

Lines without a baseline or without a word are dropped first. A line without a block takes that of the previous line. The body starts at the first line whose own block is `content`.

On each page of a file, wide lines are at least 0.6 times as long as the longest one. Among wide lines with block `content` (all wide lines if there are none), `g` is the median left end and `d` the median right end of the baselines. Position = (x − g) / (d − g). The height of a line is the mean y of its baseline points. A line is at the margin if its left end is within 0.10 of `g`. The margin lines of a page are taken from top to bottom. Line spacing is the median distance between consecutive ones whose right ends both exceed 0.7. A margin line is an *inserted word* if it has a margin neighbour above and below, ends before 0.40, and lies closer than 0.65 spacing to the next one and 0.91 to the previous one.

A **body line** is at the margin, not inserted, at or after the start of the body, with block `content`. In file order, the first body line of a letter *opens* it. Two body lines *continue* when they are neighbours in the list of body lines, on the same page and by the same scribe. Other lines between them are passed over. A line whose `writerID` is missing or names several scribes is ignored and breaks the continuation. So does a line with no word left in a version. The first (last) word is *clean* if no character of the first (last) written word is struck, added or missing. The written word is the one in the file, even if it disappears from the version.

**Checked before any effect is seen.** `epreuve.py --entree` prints counts and stops there: for each book, files, addressees, lines, lines read and body lines; then lines per scribe, block types, unknown tags and unusual image names. The reading is refused if, in any book, fewer than 95 % of the lines are read, fewer than 80 % of the files have an addressee, or 55 % or less of the lines of the letters are body lines; if a scribe has fewer than 99 % of the lines in the table above; or if a file is not well-formed XML. We then correct the reading and say so. If the reading is right and a book simply holds more lists, we say so and go on. In book 2: 8,007 of 8,008 lines, 412 of 465 files, 5,214 body lines out of 7,300, no unknown tag.

## The same measures for both texts

For the Voynich, lines, hands and doubtful signs are those of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): transcriptions ZL and IT, paragraph text only, uncertain spaces excluded from junctions. Two differences. A word that holds a doubtful sign is left out of every count. A paragraph also ends where the next line does not directly follow: 739 pieces in ZL and 749 in IT, for 701 and 710 opening lines. A paragraph plays the part of a letter. A folded sheet plays the part of a view. A view is two facing pages: the image name without `_left` or `_right`.

**Learning.** For a tested scribe, only body lines by other scribes, outside every view (sheet) where the tested scribe has a body line. If more than 2,500 lines are available, whole letters are drawn at random until 2,500 is reached, ten times. The counts of the ten runs are averaged, view by view.

**Places.** *Inner words* are all the words of a line but the first and the last. An unreadable word still counts towards the three words.

- *Opens the line*: lines of at least three words that do not open a letter, first word clean. The first sign of the first word, against the first signs of the inner words of these same lines.
- *Closes the line*: lines of at least three words that continue, last word clean. The last sign of the last word, against the last signs of the inner words of these same lines. The last line of a page, a letter or a paragraph is therefore never counted, in either text. A habit limited to those lines would not be seen.
- *Opens the letter*: first sign of the first word, if clean, in opening lines against other lines.
- *First line*: words that contain a sign, first word of each line excluded, in the opening line against other lines.

**Favourite signs** of a place are learned on the other scribes: at least 5 cases, at least 0.5 % of the cases there, and a share there ≥ 2 × (count elsewhere + 0.5) / total elsewhere. At the line start in the Voynich these are `d`, `p`, `s`, `t` and `y`; `d` is not learned when scribe 3 is tested. The effects of rule 4 are therefore not those of study 163, which counted `d`, `y` and `s`.

| Rule | Effect (0 = no rule, except rule 3: there, 0 = no link crosses the line break, so the rule holds) |
|---|---|
| 1 `ordre` | Over all pairs of different signs `a … b` inside words: percentage in the order that is more frequent in the learning lines (tie or unseen: one half), minus 50 |
| 2 `voisins` | Two junctions `(a,b)` and `(c,d)` of the same page, each the last sign of a word and the first sign of the next: is `ab` + `cd` scored above `ad` + `cb`? Score `log2((n(xy)+1)/(n(x)n(y)/N+1))`, where n(xy), n(x), n(y) and N count junctions inside the learning lines (x on the left, y on the right, N in all). Percentage right, minus 50 |
| 3 `retour` | The same for the last word of a line and the first of the next one, both clean, with the table of rule 2 |
| 4 `favori ouvre` | Share of lines opened by a favourite sign, minus the share of inner words that begin with one, in points |
| 5 `favori ferme` | The same at the end of the line |
| 6 `meme` | 100 × (1 − observed / expected) pairs of consecutive lines opened by the same sign. Expected: the sum of k(k−1)/n over unbroken runs, with n lines in the run and k of them opened by the same sign |
| 7 `favori paragraphe` | The same as rule 4, opening lines against other lines |
| 8 `favori premiere` | Share of words with a favourite sign in the first line, minus the share in other lines. `fois premiere` is the ratio of the two |

Details. *Rules 2 and 3*: the junctions of a page are taken in order. Each is paired with the next one that shares no word with it. Those passed over are dropped, and the search goes on after the pair. Two line-end junctions always pair, even when they touch the only word of the same line. When a = c or b = d nothing can be told and the pair counts one half. *Rule 6*: a run is an unbroken series of continuing lines; an opening line, an unclean first word or a new page ends it. A run of two lines always gives zero. *`reste`* is 100 × `retour` / `voisins`: the share of the link that crosses the line break.

**Second measures, without favourite signs** (`ouvre`, `ferme`, `paragraphe`, `premiere`): how often the learned scores tell the right place, minus 50. Score of a sign: log2 of its smoothed share there over its share elsewhere, `(n + 4m)/(N + 4)`, with `m` its overall share. A line is compared with each of its inner words, an opening line with each other line of its letter. For rule 8 a line is scored by the mean, over its words but the first, of the summed scores of their distinct signs. Ties count one half. Each line (rules 4 and 5) or letter (7 and 8) has weight one. They are published. Only `ouvre` can block a conclusion, for rule 4 (see Decision).

**Intervals.** 2.5th and 97.5th percentiles over 10,000 resamples of whole views (sheets). Below four views, or when fewer than 95 % of the resamples give a value, the answer is *not measurable* (*non mesurable*). The intervals do not cover the chance of the ten learning draws. With ten other draws on book 2, effects move by 0.1 point (median), at most by 3 points, for the scribes with fewest lines.

**Number of answers, seeds, cost.** Version S gives 49 answers (seven rules, six scribes and the six together), the three versions 147. No correction is made for this number. In the hundred simulated offices with no rule, none of the 4,200 answers was a false *found*. The seeds are fixed in the programs: 20261225, and 169 in the second one. On five copies of book 2, about the size of the closed books, each program ran for two to three minutes on four cores.

## Decision

The **limit** of a rule is half of the smallest effect among scribes 1, 2 and 3 of the Voynich, each the mean of ZL and IT.

| Rule | 1 | 2 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| Smallest Voynich effect | 33.2 | 10.2 | 23.1 | 11.7 | 22.3 | 77.9 |
| Limit | 16.6 | 5.1 | 11.5 | 5.8 | 11.2 | 38.9 |

- *Found* (*retrouvée*): the whole interval is above the limit. *Not found* (*non retrouvée*): it is below. Otherwise *undecided* (*indécise*).
- **Rule 3** says that the link stops at the line end. It is *found* if the whole interval of `retour` is below the limit of rule 2, *not found* if above. Unless rule 2 is *found*, rule 3 gets no answer (*sans objet*), so also when rule 2 is *undecided*. This criterion was chosen after book 2. An earlier one, `retour` − `voisins`/2, gave the same answer in version S and *undecided* in version V.
- **Rule 8 gets no one-word answer**: on book 2 the answer depends on the measure. Three numbers are published: `favori premiere`, `fois premiere` and `premiere`.
- **Office answer**: the six scribes together, their counts added view by view. It becomes *depends on the scribe* (*selon le scribe*) as soon as one of these answers is *found* and another *not found*. For rules 4 and 5, the favourite signs of the scribes who answer *found* (learned in at least half of the draws) are then counted for all six. If all of them pass the limit, we write that the answer depends on the signs learned, not on the scribe.
- **What may be concluded.** N9 is reported first. For each of rules 3 to 6 we write that, with these scribes, filling lines of prose was not enough to produce the rule only if all of this holds:
  1. N9 and the six together answer *not found*, and none of the six answers *found*.
  2. Rules 4 and 5: no scribe answers *found* on private habits (`chez_soi`): the program learns on every other view of this scribe, in the order of their names, and is tested on the rest, then the reverse. Same limits.
  3. Rule 4: the second measure `ouvre` is compared with 9.4, half of its smallest Voynich effect (18.8): the interval for the six together lies wholly under it, and no interval of a single scribe on private habits lies wholly above it. Book 2 gives 1.9 [1.0, 2.9], and 3.9 to 5.0 on private habits.
  4. Versions V and L do not answer *found* for N9 or for the six together.
  5. Rules 1, 2 and 7 are *found* for the six together.

  Otherwise we say which condition fails and do not write it. For rule 5 the sentence is narrower: no sign noted by the editors is reserved for line ends.
- If no favourite sign is learned, the answer stays *not found*, and this is stated.

## Where the answer was already known

**Voynich.** Rules 1 to 7 are found for scribes 1, 2 and 3 in both transcriptions, except rule 6 for scribe 3 (*undecided*).

**Book 2**, four scribes together:

| Rule | S | V | L | Answer (S, V, L) |
|---|---:|---:|---:|---|
| 1 | 24.0 [23.8, 24.2] | 25.5 | 20.7 | found |
| 2 | 10.4 [9.7, 11.0] | 15.2 | 10.0 | found |
| 3 | 7.8 [5.8, 9.7] | 8.8 | 8.1 | not found |
| 4 | 0.4 [0.0, 0.8] | 0.4 | 0.0 | not found |
| 5 | 0.8 [0.5, 1.2] | 1.0 | 0.7 | not found |
| 6 | −4.3 [−14.0, 5.8] | −4.0 | −1.6 | not found |
| 7 | 87.7 [84.5, 90.8] | 87.7 | 75.6 | found |
| 8, points | 16.6 [15.0, 18.2] | 16.6 | 1.2 | no verdict |
| 8, ratio | 2.3 [2.2, 2.4] | 2.3 | 1.7 | no verdict |
| 8, without favourites | 42.0 [40.1, 43.7] | 42.0 | 37.8 | no verdict |

**Two poems** already in this archive ([sources](../../NOTICE.md)), each line of verse counted as a line. The program learns on every other part of the poem and is tested on the rest, then the reverse. Macer, *De viribus herbarum*, 2,269 lines: rules 3 and 4 found, 6 undecided. Dante, *Divina Commedia*, 14,233 lines: rules 3 and 6 found. With the same words cut three words after the end of each line of verse, these rules are *not found*. Rule 6 stays undecided in Macer. So a line of verse can produce some line rules; the test sees them, and sees them go.

**One hundred simulated offices** of six scribes with roughly the expected numbers of body lines (28,250 in all). Their letters are drawn with replacement from book 2. N1’s letters are tested with the habits of N7, N2 and N6, and theirs with those of N1. Rules 1 and 6 are each planted alone in a text without rules, rules 2, 4, 5 and 7 together, and rule 3 in the real text, by exchanging the signs that open the lines of a letter. Intervals use 1,000 resamples. Times out of 100 that the right answer is given:

| Text | Rule | N9 | N1 | N7 | N8 | N2 | N6 | all six |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| rules planted | 1, 2, 4, 5, 7 | 100 | 100 | 100 | 100 | 100 | 99–100 | 100 |
| rules planted | 6 | 100 | 96 | 79 | 32 | 19 | 7 | 100 |
| link cut at line ends | 3 | 100 | 100 | 100 | 90 | 54 | 47 | 100 |
| no rule | 6 | 96 | 92 | 70 | 18 | 18 | 13 | 100 |
| book 2 as it is | 3 | 100 | 100 | 95 | 53 | 33 | 30 | 100 |
| same words, other line breaks | 3 | 100 | 100 | 100 | 84 | 65 | 57 | 100 |

When the right answer was not given, the answer was *undecided*. No text without a rule was ever said to have it. For the six together, the planted effects are within about one point of those of the weakest Voynich scribe.

**Five hidden habits**, added to book 2 one at a time (`habitudes_cachees` in ETALONNAGE.json). In the first four cases the final answer would still be *not found*:

| Added habit | Stopped by condition |
|---|---|
| Rule 4: N1 alone opens 60 % of the lines with `J` | 2 and 3 |
| Rule 4: all break the line just before a common short word in *v* or *d*, 35 % of the time | 2 and 3 |
| Rule 5: N7 alone closes 30 % of the lines with `g` | 2 |
| Rule 5: all close 12 % of the lines with a dash `=` | 4 |
| Rule 6: N2 alone avoids the same opening sign | 1 |

**Second program.** `recompte.py` was first written by another Claude instance from an earlier version of this page, before it opened `epreuve.py`. At first 209 of 385 effects differed, all because of eleven unclear sentences. A last reader, who wrote a third version from this page alone, found six more. All are now corrected above. The second program was then adapted to the final decision with full knowledge of the first program. Without random draws, both programs give the same effects on the Voynich (72) and on book 2 (144), to within 10⁻⁹. With their own random draws they give the same answers (42 and 105). The second program also repeats the five conditions, but not the count of the same signs for all scribes. On the closed books the two programs agree if the effects without random draws are equal to within 10⁻⁹. Close to a limit an answer may still differ, because the second program has its own draws and only 1,000 resamples: the first program then decides, and both answers are published.

## What weakens the comparison

Numbers of this section that are not in `ETALONNAGE.json` were counted apart; that code is not published here.

- **Rule 5 depends on what editors distinguish.** In the Voynich it rests on `m` and `g`, which transcribers note as separate signs. If they were noted as `r` and `y`, the Voynich effect would fall to 1 point or less. At Nuremberg, final *n* with a long tail is not noted. On six page photographs of book 2 the long tail ends 29 of 32 words in -n at line ends and 158 of 303 elsewhere. It would close 19.6 % of these lines and 11.4 % of the inner words: 8.2 points more, above the limit, but 1.7 times as often, below the factor of 2 asked of a favourite sign. One reading, partly not blind.
- **Abbreviations stay below the factor of 2 too.** In book 2, `*` ends 17.8 % of these lines and 13.1 % of the inner words: 4.7 points more [3.5, 5.9], 1.4 times as often. For N6 alone, 6.7 [2.6, 11.5]. It is never learned as a favourite sign from the other scribes, so rule 5 does not count it. The same number will be given for the closed books.
- **Rule 5, second measure.** The limit made the same way is 2.6, and book 2 gives 5.0 [4.1, 6.0]. Few small words stand at line ends: 30 % have three signs or fewer, against 44 % inside. Without them 1.5 [0.4, 2.6] remains. Simulated offices with other line breaks also exceed the limit 86 times out of 100.
- **Rule 2 is partly repeated wording.** With junctions of word pairs never seen in the learning lines, book 2 falls from 10.4 to 7.0 [6.3, 7.7], and Voynich scribes 1, 2 and 3 to 9.0, 11.6 and 12.6 (ZL). Raw values are not comparable either: 36 to 46 % of the Voynich pairs cannot be decided, against 17 to 19 % in book 2.
- **Rule 3 and `vv`.** Read as the `w` that book 2 also has, `vv` lowers `retour` from 7.8 to 6.9 [4.8, 8.8]. The answer for book 2 would then be *undecided*. Kept as a separate sign, it gives 7.4 [5.4, 9.4], still *not found*. The closed books have five times as many lines.
- **Rule 7 is a formula.** 343 of 409 letters of book 2 open with a form of *lieber* or *gnediger*. The five commonest opening words open 8 to 13 % of the paragraphs of a Voynich scribe.
- **Rule 8 is capitals and formula.** Book 2 gives 16.6 points; 13.5 without capitals; 8.3 without *als*, *vns* and *rats*; 2.6 without both. The Voynich scribes give 15 to 20 points, a ratio of 12 to 16, and 35 to 38 without favourites.
- **`*` hides 203 different contents**, mostly *er* (30 %), *n* (18 %), *e* (16 %) and *r* (7 %). It stands in one word out of four.
- **The answers only see shared habits**, since the program learns on the other scribes. That is why condition 2 looks for private ones.
- **The page reading is simple.** A finer reading of book 2 by another instance found 0.7 % of inserted words taken as lines, 0.5 % of lines lost, 2.1 % of false continuations and 1.7 % of false opening lines. No office answer changed.
- **The six together are mostly three**: N9 42 %, N1 30 % and N7 18 % of the lines.
- **All critics are instances of the same model.** No human has reviewed this.

## Announced counts, without a decision

`complements.py` counts, for the letters whose body has a single scribe: lines ending at the same right edge as their neighbours, against the same words run on with no adjustment; length of the first and of the last word, against inner words; words divided at the line end; abbreviated words and punctuation at the line end and inside; letters opened by a word that opens another one of the same scribe. The exact definitions are in `complements.py`. For comparison it also judges each Voynich scribe on private habits. This is a weaker test: for rule 4, scribe 1 is then *undecided* (13.1 [8.8, 17.1] in ZL) although the rule is there. Condition 3 sees it: `ouvre` gives 22.2 [20.4, 23.8].

## Results

*Added after the computation. Above this line, only the first lines of the page and their links were changed. Tables give the two decimals of `RESULTAT.json`.*

**Order of events, 25 December 2026, UTC.** The protocol was committed as [`3b3b8ee0`](https://github.com/alxbouchard/voynich-research/commit/3b3b8ee09e5452eac31332281810b3aea3dd28d5) at 04:40:57, pushed, and compared with the online files. Books 3 to 5 were opened at 04:41:27. The reading check ended at 04:41:48, the test at 04:44:07, the second program at 04:47:56 and the announced counts at 04:50:17.

**Reading.** Every threshold was met, so nothing was corrected. 2,711 files, 2,437 with an addressee. 40,324 of 40,330 lines read. 30,342 body lines out of 37,969 lines in letters. Scribes N9, N1, N7, N8, N2 and N6: 16,839, 12,025, 7,199, 1,827, 1,285 and 777 lines. No unknown tag, no malformed file.

| Rule | N9, S | Six together, S | Six, V | Six, L | Answer (N9 and six; S, V, L) |
|---|---:|---:|---:|---:|---|
| 1 `ordre` | 23.70 [23.55, 23.84] | 23.86 [23.77, 23.96] | 25.10 [25.00, 25.20] | 20.39 [20.30, 20.49] | found |
| 2 `voisins` | 10.95 [10.59, 11.30] | 10.33 [10.07, 10.58] | 13.68 [13.42, 13.94] | 9.63 [9.36, 9.89] | found |
| 3 `retour` | 9.28 [8.35, 10.19] | 8.57 [7.90, 9.23] | 8.85 [8.19, 9.53] | 7.96 [7.31, 8.62] | not found |
| 4 `favori ouvre` | 0.83 [0.69, 0.97] | 0.80 [0.67, 0.93] | 0.79 [0.66, 0.92] | 0.00 [−0.01, 0.01] | not found |
| 5 `favori ferme` | 2.64 [2.32, 2.96] | 1.70 [1.51, 1.89] | 2.34 [2.14, 2.55] | 1.67 [1.48, 1.88] | not found |
| 6 `meme` | −4.85 [−10.93, 0.99] | −4.63 [−8.25, −1.08] | −4.43 [−8.04, −0.87] | −2.70 [−6.04, 0.63] | not found |
| 7 `favori paragraphe` | 91.50 [90.00, 92.90] | 93.13 [92.22, 94.00] | 92.72 [91.76, 93.63] | 74.21 [72.64, 75.74] | found |
| 8 `favori premiere` | 13.28 [12.50, 14.07] | 13.63 [13.12, 14.16] | 13.63 [13.12, 14.15] | 0.00 [0.00, 0.00] | no verdict |
| 8 `fois premiere` | 2.28 [2.20, 2.36] | 2.33 [2.28, 2.39] | 2.33 [2.27, 2.38] | – | no verdict |
| 8 `premiere` | 30.86 [29.35, 32.36] | 36.66 [35.73, 37.61] | 36.29 [35.33, 37.25] | 37.48 [36.58, 38.36] | no verdict |

N9 is given first, as announced: *found* for rules 1, 2 and 7, *not found* for rules 3 to 6. The six together answer the same, in all three versions. This is what was expected.

- `reste`, the share of the link that crosses the line break, is 83 % [76, 90] for the six in versions S and L, 65 % [60, 70] in V. For N9: 85, 84 and 67 %. For the Voynich scribes: −15 to 14 %.
- In version L no favourite sign is learned for rule 8, and none for rule 4 except `y` for N9, in 2 of 10 draws. The zeros come from this. Without favourite signs, `ouvre` gives 1.8 [1.5, 2.1] in this version, far below 9.4.

The other five scribes, version S. A star marks an *undecided* answer. Every other answer is that of the six together.

| Rule, version S | N1 | N7 | N8 | N2 | N6 |
|---|---:|---:|---:|---:|---:|
| 1 `ordre` | 23.91 [23.73, 24.09] | 24.31 [24.12, 24.49] | 24.22 [23.74, 24.70] | 23.07 [22.54, 23.62] | 23.54 [22.85, 24.25] |
| 2 `voisins` | 9.35 [8.82, 9.89] | 10.14 [9.59, 10.68] | 9.61 [8.47, 10.88] | 10.16 [8.97, 11.49] | 10.38 [8.19, 12.67] |
| 3 `retour` | 6.77 [5.48, 8.02] | 8.86 [7.25, 10.44] | 9.61 [6.56, 12.49] | 11.94 [8.61, 15.38] | 3.93 [−0.35, 7.84] * |
| 4 `favori ouvre` | 0.39 [0.17, 0.61] | 1.53 [1.04, 2.03] | 0.45 [0.01, 0.98] | 0.02 [−0.22, 0.32] | 0.46 [0.06, 0.96] |
| 5 `favori ferme` | 1.20 [0.87, 1.54] | 0.61 [0.34, 0.88] | 0.40 [−0.06, 0.93] | 0.77 [0.14, 1.41] | 1.13 [0.06, 2.45] |
| 6 `meme` | −2.19 [−8.48, 4.03] | −9.96 [−19.16, −0.92] | 1.59 [−11.79, 15.70] * | −2.09 [−21.96, 15.44] * | −12.74 [−38.24, 12.83] * |
| 7 `favori paragraphe` | 95.98 [94.79, 97.11] | 94.07 [92.11, 95.84] | 89.11 [81.68, 95.39] | 86.97 [78.49, 94.12] | 92.91 [85.05, 99.24] |

In the other versions two single answers change, both for N6: rule 3 becomes *not found* in V, rule 6 *not found* in L.

**The five conditions hold for rules 3, 4, 5 and 6.** (1) See the tables. (2) and (3) In version S, which decides, private habits stay far from the limits: 11.5 for rule 4, 9.4 for `ouvre`, 5.8 for rule 5. In version V one of them does not, see rule 5 below. For the six together `ouvre` is 2.5 [2.2, 2.8]. (4) and (5) See the first table.

| Private habits, S | N9 | N1 | N7 | N8 | N2 | N6 |
|---|---:|---:|---:|---:|---:|---:|
| `favori ouvre` | 2.45 [2.06, 2.86] | 0.07 [0.02, 0.12] | 0.96 [0.57, 1.37] | 0.36 [−0.43, 1.28] | 0.28 [−0.09, 0.77] | −0.07 [−0.88, 0.88] |
| `ouvre` | 3.31 [2.87, 3.77] | 5.42 [4.72, 6.13] | 3.96 [3.12, 4.80] | 2.96 [1.06, 4.86] | 0.72 [−1.37, 3.07] | 2.73 [0.84, 4.84] |
| `favori ferme` | 2.67 [2.35, 2.99] | 1.19 [0.87, 1.54] | 0.61 [0.34, 0.88] | −0.03 [−0.62, 0.57] | 0.06 [−0.25, 0.43] | 0.17 [−0.72, 1.10] |
| `ferme` | 2.72 [2.28, 3.18] | 7.25 [6.60, 7.94] | 4.76 [4.00, 5.53] | 4.10 [2.60, 5.68] | 5.71 [3.80, 7.58] | 3.78 [1.70, 6.24] |

**So we write: with these scribes, filling lines of prose was not enough to produce rules 3, 4 and 6.** For rule 5, *Decision* allowed only a narrower sentence, and that sentence is wrong. The answer stays *not found*, but we draw no conclusion from it. The next three paragraphs explain why.

**Rule 5, the planned sentence.** The protocol said we would write that no sign noted by the editors is reserved for line ends. One is: the dash of a divided word, `=` or `-`. On the lines used for rule 5 it closes 493 of 26,377 lines (1.9 %) and one inner word out of 234,108. Version S drops punctuation, so it cannot see the dash. Version V sees it and still answers *not found*.

- For the six together the dash is too rare to matter. With the `c` of *etc.* it closes 4.1 % of the lines and 0.4 % of the inner words.
- N9 wrote 408 of the 493 dashes. With *etc.*, 6.7 % of the lines of N9 and 0.5 % of the inner words. The program learns on the other scribes, so for N9 it learns `=` in only 2 of 10 draws. On private habits version V gives N9 6.0 [5.6, 6.5] against a limit of 5.8: *undecided*. In book 5 alone 6.6 [6.1, 7.2], *found*; in book 4 alone 4.6 [3.9, 5.2], *not found*. These three numbers were computed after the result.
- The dash could have been noticed in book 2: 26 lines of 4,338.
- In the Voynich, `m` and `g` close 13 to 30 % of these lines, but only 57 to 81 % of the words in `m` or `g` stand there.

**Rule 5, second measure.** `ferme` reads every word ending. It does not decide. The limit made the same way is 2.6. Voynich scribes 1, 2 and 3 give 5.2, 7.9 and 14.8. On this measure rule 5 would be *found*, as announced:

| `ferme` | S | V | L |
|---|---:|---:|---:|
| Six together | 3.98 [3.67, 4.29] | 9.97 [9.63, 10.30] | 3.88 [3.56, 4.19] |
| N9 | 3.14 [2.64, 3.65] | 10.05 [9.55, 10.54] | 3.24 [2.73, 3.75] |

With punctuation kept, Nuremberg stands above two of the three Voynich scribes. What marks these line ends is mostly what is missing there (counted after the result):

- *Small words.* 35.6 % of the last words have three signs or fewer, against 45.2 % inside. Without such words 0.7 [0.2, 1.2] is left in version S.
- *Punctuation.* `/`, `.` or `:` follows 1.8 % of the last words and 9.4 % of the inner ones. For N9, 0.4 and 8.4 %. Only N6 punctuates line ends almost as much, 16.0 and 17.6 %. The line end may have stood for a pause. Photographs were not checked.

**Rule 5, abbreviations.** `*` ends 18.6 % of these lines and 16.1 % of the inner words: 2.5 points more [2.0, 3.0]. For N9, 20.8 and 19.9 %: 0.9 [0.1, 1.6]. The largest gap is that of N1, 18.7 and 12.2 %: 6.4 [5.4, 7.4].

**Rule 8, another inexact sentence.** The protocol said of book 2 that without capitals and abbreviations the difference falls to 1. That number is the one of version L, which also writes long and round *s* alike. This last change is what matters, because the round *s* ends *als* and *vns*, common in opening lines. `favori premiere`, six scribes together, learned once on all the other scribes (counted after the result):

| Text | Points |
|---|---:|
| Version S | 13.5 [13.0, 14.1] |
| without abbreviations | 13.5 [13.0, 14.1] |
| without capitals | 11.5 [11.1, 12.0] |
| without either | 11.5 [11.1, 12.0] |
| without *als*, *vns* and *rats* | 4.6 [4.2, 5.0] |
| without these words or capitals | 0.0 |
| Version L | 0.0 |
| Version L, both forms of *s* kept | 11.4 [10.9, 11.9] |

**The two programs.** We asked for equal effects without random draws. They are not equal: 90 of 216 differ, by 0.26 point at most (N2, `retour`, version V). The 147 answers and the conditions are the same. The cause is the reading of nine letters out of 2,428.

- Six words in book 4 (1592, 1609, 1617, 1622, 1662, 1796) have a diaeresis right after an abbreviation, as in `ew<ex>r</ex>̈n`. The first program counts it as a sign of its own, the second as part of the abbreviation.
- In 4/1880 and 4/2055, a closing note (*similiter*) is nested inside the text block. The first program takes it for the letter, the second does not.
- 5/2810 is crossed out from end to end and its normalised text stands outside any `<ab>` element. The first program does not see the letter. The second keeps its 19 body lines.

This page did not settle these cases, and none occurs in book 2. When the second program is given the lines read by the first one, the 216 effects are equal to within 10⁻⁹. As announced, the answers of the first program stand. It was not corrected. Its 216 numbers are in `RESULTAT.json` (`sans_tirage`), those of the second program in `APRES_COUP.json`.

**Announced counts.** Letters whose body has a single scribe. No decision.

| Announced count | N9 | N1 | N7 | N8 | N2 | N6 | six |
|---|---:|---:|---:|---:|---:|---:|---:|
| same right edge, % of lines | 87.27 | 59.50 | 56.37 | 64.89 | 56.07 | 71.22 | 72.98 |
| same words run on, % | 42.69 | 40.69 | 42.60 | 40.84 | 42.10 | 41.18 | 42.02 |
| first word, % longer | 6.4 | 7.4 | 6.7 | 4.2 | 3.5 | 4.2 | 6.7 |
| last word, % longer | 6.2 | 13.5 | 15.3 | 11.2 | 13.4 | 15.0 | 10.8 |
| line ends inside a word, % | 4.32 | 1.23 | 0.50 | 1.39 | 1.33 | 3.36 | 2.54 |
| abbreviated words at the end, % | 30.68 | 28.62 | 33.45 | 25.64 | 18.69 | 27.79 | 29.98 |
| inside, % | 30.00 | 21.60 | 26.16 | 19.44 | 12.49 | 21.52 | 26.14 |
| punctuation or dash at the end, % | 3.91 | 2.93 | 5.54 | 3.25 | 5.34 | 21.05 | 4.26 |
| inside, % | 8.76 | 10.19 | 11.96 | 5.72 | 13.25 | 17.83 | 9.85 |
| letters opened by a repeated word, % | 96.33 | 94.96 | 95.19 | 82.35 | 75.00 | 85.42 | 94.43 |

*Same right edge*: a line ends within 1.4 signs of the mean of its two nearest neighbours, when these agree within 3 signs. *Run on*: the same words written one after the other, without any adjustment. [Study 165](../2026-12-23-place-a-droite/RAPPORT.md) found 75 to 82 % for Voynich scribes 1 to 3 with a similar count, against 40 to 45 % for the same words run on. N9 therefore keeps an edge as straight as theirs with no reserved sign but the dash. In the Voynich the first word is longer than the inner ones (4 to 13 %). The last word is shorter for scribes 2 and 3 (−6 to −11 %), not for scribe 1 (0 to 4 %). *Punctuation* includes the dash here. Without it the gap is wider, see rule 5.

### Added after the result

`apres_coup.py` writes `APRES_COUP.json`. These counts explain; they decide nothing. For the six together no answer changes, except for rule 3 on unseen word pairs.

- **Book by book.** In books 3, 4 and 5 taken alone, the six together give the same answers as in all three. Single scribes have fewer lines there. N9, absent from book 3, becomes *undecided* for rule 6 in book 4 (6.1 [−4.1, 16.0]). So do N8 for rule 3 in book 3, and N1 for rule 3 in books 4 and 5 and for rule 6 in book 5. N2 is *not measurable* in books 4 and 5. No single scribe answers *found* for rules 3 to 6 in any book.
- **`vv` read as `w`.** The weak point seen in book 2 does not matter here: `retour` is 8.7 [8.0, 9.4], still *not found*. Rule 6 becomes *not found* for N6.
- **Rules 2 and 3 with word pairs never seen in the learning lines.** Inside lines the link falls from 10.3 to 7.0 [6.8, 7.2] for the six together, still *found*, and to 8.0 [7.7, 8.4] for N9. N8, N2 and N6 become *undecided*. Voynich scribes 1, 2 and 3: 9.0, 11.6 and 12.6 in ZL, 9.1, 13.4 and 13.9 in IT. Across lines, `retour` falls from 8.6 to 5.4 [4.8, 6.1] for the six together, on the limit of 5.1: *undecided*. For N9 it is 6.3 [5.4, 7.2], still *not found*. In the Voynich it stays between −1.3 and 0.3. With a limit made from unseen pairs too (half of 9.0), the six would still be *not found*.
- **Pairs that cannot be decided**, because both words end alike or both begin alike, count one half. They are 18 % here and 36 to 46 % in the Voynich. Without them the right order wins 63 times out of 100 for the six together, 66 to 78 for the Voynich scribes.
- **Signs that prefer an edge.** The final `c` learned as a favourite is that of *etc.*: 2.3 % of the lines, 0.6 % of the inner words. The capital `D` opens 2.8 % of the lines and 1.3 % of the inner words; 425 of these 746 lines begin with *Datum*. In the Voynich, `d`, `y` or `s` opens 42 to 57 % of the lines and 7 to 23 % of the inner words.
- **What was left out.** As planned, only the bodies of the letters were counted, three lines out of four. In the rest (addresses, notes, lists and other texts without an addressee) *Item* opens its line 98 times out of 99. A list could therefore show rule 4.
- **Rule 7.** 1,981 of 2,402 letters (82.5 %) open with a form of *lieber* or *gnediger*. The five commonest opening words open 88.5 %. The first word of a letter has a capital in 98.7 % of the cases, that of another line in 12.2 %.
- **The straight edge of N9 is not drawn by the layout tool.** The ends of two neighbouring lines differ by 1.0 and 1.1 % of the line width (median) in books 4 and 5, against 2.5 and 2.7 % for N1 in the same books. They are exactly equal in 2 % of the cases.

**What stays open.** No rule gets its fourth proof. For rules 3, 4 and 6 one explanation loses ground: that they come by themselves when a scribe fills lines of prose. For rule 5 the question is open. For rules 1, 2 and 7 ordinary scribes do the same, for reasons that may differ.

## Commands

Python 3.9 or later, standard library only, no network. From this folder:

```sh
python3 -B epreuve.py --reperes                      # Voynich, limits
python3 -B epreuve.py --essai labels.zip             # book 2
python3 -B recompte.py --voynich
python3 -B recompte.py --livres 2 labels.zip
python3 -B etalonnage.py --poemes
python3 -B etalonnage.py --cachees labels.zip        # five hidden habits
python3 -B etalonnage.py --fabriques labels.zip      # about 6 minutes of processor time
python3 -B complements.py --essai labels.zip
```

Once this page was published, and only then:

```sh
python3 -B epreuve.py --entree labels.zip            # counts only, no effect shown
python3 -B epreuve.py --livres-fermes labels.zip     # RESULTAT.json
python3 -B recompte.py --livres 3,4,5 labels.zip
python3 -B complements.py --livres-fermes labels.zip
python3 -B apres_coup.py --verifier labels.zip       # added afterwards: recounts and compares with APRES_COUP.json
```
