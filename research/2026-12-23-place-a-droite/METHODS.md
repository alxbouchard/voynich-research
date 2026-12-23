# Do `m` and `g` close the lines because room runs out?

**Fixed before computing, 23 December 2026 UTC.** [Protocol, in French](PROTOCOLE.md) · [Program](place.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

## Question

`m` and `g` close 14 to 30 % of the lines, last lines of paragraphs left out, and less than 2 % of the words inside the line (rule 5). The simplest explanation is a **shortage of room**: the word did not fit, so the scribe shortened it. If it is the main cause, for hands 1, 2 and 3 together:

1. **Far from the edge**, in lines that stop 50 to 150 pixels before their two neighbours, the full word would usually have fitted. `m` and `g` should be rare there.
2. **At the edge**, words in `m` or `g` should have had less room than the others.
3. **Where the line ends**: a word shortened by a full sign makes its line stop earlier than the others.

If none of this shows, and if room at the edge is the same for all words, shortage is set aside as the main cause. The ending may still depend on room in another way: a simulated scribe who lengthens words of four signs or fewer to fill the line, and writes half of the final `m` and `g` for that reason, gets the same answer in 43 % of cases.

## Known beforehand

No page is untouched, and ZL and IT transcribe the same manuscript, so their agreement is not a replication.

- **Before a drawing, room is short too.** Hands 1 and 2 narrowed the gap before a word that touches a drawing by 5.1 and 7.6 pixels, against 10.0 and 8.6 at the end of the line (controls below). Yet `m` or `g` closes only 10 of 426 and 5 of 140 words there, against 138 of 966 and 128 of 792 at the end of the same kind of lines, and 101 of 5,745 and 36 of 6,806 inside (ZL, ordinary lines, [study 163](../2026-12-22-regles-des-scribes/DETAIL.json), `autour_des_dessins`). In these two hands, shortage is therefore not enough. In hand 2 they are still seven times more common there than inside the line, but these are five words on two sheets. Hand 3 has 18 such words, none in `m` or `g`. [Study 93](../2026-12-14-reperes-du-copiste/RAPPORT.md), all hands together, also found the gap narrower before a drawing (7.3 pixels), but much less so with words of similar width, within 25 pixels (1.7). [Study 49](../2026-11-18-finale-au-dessin/RAPPORT.md) looked for other short forms beside drawings, and found 5 in 13 places where 8.1 were expected.
- **Last lines of paragraphs.** `m` or `g` closes 27 of 204, 9 of 139 and 23 of 294 of them (ZL, [study 163](../2026-12-22-regles-des-scribes/REGLES.json), `suite_ou_cloture_mg`), against 13.6, 15.5 and 30.4 % of the other lines. More than nine in ten stop far from the edge. In hand 1 this is as much as elsewhere, in hands 2 and 3 much less (rule 9), as a shortage would predict. But the edge and the end of the paragraph both change there, so these lines do not decide.
- **Length of the last word.** Last words in `m` or `g` are as long as the other last words: −0.02, +0.08 and −0.03 sign in ZL, +0.01, +0.05 and −0.08 in IT ([study 163](../2026-12-22-regles-des-scribes/DETAIL.json), `lignes_pleines`). Every margin lies between −0.4 and 0.4. Lines mostly end at the edge, so that room is close to the width of the last word. Outside this repository, [isaoooo](https://github.com/isaoooo/voynich-cryptanalysis-and-structure/releases/tag/v4.0.0) reports the same blank to the right of lines with and without `m`, measured after the last word. At the edge no clear difference in room is therefore expected. The lines may reach slightly further, because `m` and `g` are a few pixels wider than the other last signs (see Calibration). "The same" and "further" lead to the same conclusion, so the answer rests mostly on question 1.
- **Which endings recede.** At the end of the line, words in `n` gain 7.3 points in hand 1, and lose 3.9 in hand 2 and 11.2 in hand 3, while `m` and `g` gain 11.8, 15.0 and 29.6 (ZL, counted as in `bords` of `detail.py`, study 163). So `m` does not seem to replace mainly `iin`.
- **Number of words.** Within a page, lines above the median number of words end in `m` or `g` more often than lines below it: +5.5, +2.1 and +9.8 points. Counted in signs and spaces, this holds in hand 1 only: +5.0, −0.1 and −2.2 points (ZL, study 163).
- **A direct trial, all hands together.** At a room of 90 pixels or less, 24 of 114 last words end in `m` or `g`. Above 160 pixels, 78 of 465 do. Only 30 and 36 words could be matched, and the author abstained ([issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869645306)). [Issue 17](https://github.com/alxbouchard/voynich-research/issues/17#issuecomment-7855102212) withheld a comparison at equal ink width for lack of power. In [proposal 41](https://github.com/alxbouchard/voynich-research/pull/41), the gap between returning lines and last lines of paragraphs shrinks and becomes uncertain when only nearly full lines are compared.
- **Outside this repository.** Jorge Stolfi (about 2000) suggested that `m` abbreviates `iin` where space is tight. Prescott Currier (1976) thought that some groups of letters at the end of lines fill the line out to the margin. Claire Bowern and Luke Lindemann (2021) discuss `m` and `g` at line ends, and Nick Pelling (2012) a possible hyphen. [Per Kummervold](https://arxiv.org/abs/2612.17262) describes the rise of `m` and `g` at the margin. [RN-Top](https://github.com/RN-Top/Voynich/pull/5) reads the scarcity of `m` at paragraph ends as support for space, but finds lines in `m` no fuller. [Bripdog](https://github.com/Bripdog/voynich-line-engine-benchmark) describes a compression that follows the width of the line. elenuvarova has a [test of this very question](https://github.com/elenuvarova/voynich-analysis) (number 51), left unopened until this protocol is public. All these pages, that of isaoooo included, were seen only as extracts from a search engine: they could not be opened, or were left closed on purpose. None of the extracts gives the room before the last word hand by hand.

**What was seen.** Apart from the published trial of issue 21, the link between room, short lines, line ends or the last gap and the real `m` and `g` was neither computed nor looked at. The programs were tried on copies in which these endings had been shuffled within each page. The calibration takes one thing from the real endings: how many returning lines of each page and hand end in `m` or `g`, in ZL and in IT. An earlier draft had counted 102, 82 and 254 lines in `m` or `g` with known room (ZL), under a wider selection of lines that included doubtful last spaces.

## Reading rules and positions

The text is read with `regles.py`, the reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): paragraph loci `P0`, hands of Lisa Fagin Davis, first reading of `[a:b]`, and `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` as one sign each. A line *returns* when another line of the same paragraph follows it (`retour`). The *last line* of a paragraph carries the end mark `<$>` in ZL and is not continued after a blank (`fin` and `fin_nette`). Lines that neither return nor carry the mark (46, 24 and 6) belong to neither group. First lines and lines cut by a drawing are kept.

Positions come from the [map by Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) (CC BY 4.0), in pixels of the Yale photographs. A sign is 37, 32 and 31 pixels wide on average in hands 1, 2 and 3.

- The map numbers the words of ZL and does not split them at doubtful spaces (`,`), so the pieces are joined first. The key is `page.line.wN`. A word is *placed* when the map has it and its letters `a` to `z` are the same as in ZL.
- `ink` gives the left, top, right and bottom of the ink, `[x0, y0, x1, y1]`.
- If the words of a line lie on several photographs, only those on the photograph of the last placed word are used. A page is a page of the transliteration on one photograph.
- IT has no map of its own. It lends only the end of its last word (doubtful pieces joined) to the line with the same page and number. A line that IT lacks counts as unreadable there. A line whose last sign is unreadable in one text is left out for that text.

**Landmarks.** The height of a line is the mean of `(y0 + y1)/2` over its last three placed words, or over those it has. The landmarks of a page are its returning lines, in any hand, whose last word is placed. For each line, take the two landmarks nearest in height, other than itself, at most 300 pixels away. At equal distance the smaller right end comes first, so distances must be computed exactly.

**Edge.** If the right ends of the two landmarks differ by at most 100 pixels, the *edge* is their mean. Otherwise it is unknown. It is where the neighbouring lines stop, not the edge of the parchment.

## The three measures

**1. Rate, far from the edge.** The *setback* of a line is the smaller right end of its two landmarks minus the right end of its own last word, which must be placed. The landmarks need not agree. A returning line is *short* when its setback is at least 50 and less than 150 pixels. Lines that stop even earlier (11, 4 and 0) are left out: another word would often have fitted there, so something probably stopped them. With the gap before it, one inner word in four takes less than 150 pixels, and two in three less than 200.

On each page, take the returning lines of one hand with a known setback. Let `s` be the share of `m` or `g` among those with a setback below 50. The page then *expects* `s` times its number of short lines. Pages without both kinds of lines contribute nothing. The **rate** is 100 times the number of short lines that end in `m` or `g`, added over the pages and the three hands, divided by the number expected. At 100, short lines are like the others. At 0, none ends in `m` or `g`.

*Why 50 pixels?* Inside the line, `am` is narrower than `aiin` by 40, 30 and 36 pixels and than `ain` by 29, 13 and 20 (each word in `am` against the mean of the words with the same beginning and the other ending, if there are at least two). A full word would therefore still have ended before both neighbours. A larger limit leaves too few lines.

**2. Score of the room, at the edge.** *Room* is the edge minus the right end of the last word but one. That word must be placed, and the last space of the line must be a sure one in ZL (`.`). Room can be negative. It does not use the box of the last word, because that box contains the last sign. Take the returning lines of one hand whose room is known and whose last sign is readable. For each line in `m` or `g`, compute the share of the lines of the same page and hand not in `m` or `g` that had more room. Equal room counts for one half. The score of the hand is 100 times the mean of these shares over all its lines in `m` or `g`. Pages without both kinds of lines contribute nothing. The **common score** is the mean of the three scores, one hand counting as much as another. At 50, room makes no difference.

**3. Score of the end.** A word that loses 30 pixels or more makes its line stop earlier than the others. A loss of 20 only brings the line back to where they stop. The *remainder* of a line is the edge minus the right end of its last word, when both are known. The score is computed like the previous one, on all returning lines with a known remainder, and counts the lines not in `m` or `g` with a **smaller** remainder. Above 50, lines in `m` or `g` stop earlier than the others.

| | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| Returning lines | 1,195 | 943 | 910 |
| **1.** With a known setback | 914 | 606 | 856 |
| Short ones, on how many folded sheets | 42 on 23 | 29 on 9 | 24 on 7 |
| Expected in `m` or `g`, ZL and IT | 5.5 and 5.6 | 4.7 and 5.0 | 6.9 and 7.0 |
| Last lines of paragraphs with a known setback, of 50 pixels or more | 159, 146 | 70, 65 | 284, 274 |
| **2.** With a known room | 623 | 491 | 735 |
| Expected in `m` or `g`, ZL and IT | 85 and 84 | 72 and 74 | 222 and 224 |
| Pages and folded sheets | 108 and 27 | 42 and 12 | 31 and 8 |
| Room, 10th, 50th and 90th percentiles | 79, 169, 272 | 78, 152, 259 | 75, 162, 255 |
| **3.** With a known remainder | 722 | 527 | 832 |
| Expected in `m` or `g`, ZL and IT | 100 and 99 | 78 and 80 | 250 and 251 |
| Pages and folded sheets | 104 and 27 | 41 and 12 | 31 and 8 |
| Remainder, same percentiles | −38, 0, 41 | −37, −2, 46 | −34, 0, 36 |

*Expected* in this table: on each page, the share of `m` or `g` among all returning lines of the hand, unreadable endings included, times the number of lines concerned. The rate uses another share, that of the lines with a setback below 50. A percentile is value number `int(p n)` of the sorted values, counted from 0, then rounded. The remainder shows that the edge is known to about one sign. The real number of these lines that end in `m` or `g` will come with the result. Sheets without a comparison do not count, so the numbers of sheets are upper bounds.

Lines are left out of measure 2 for these reasons, which can add up (hands 1, 2 and 3): the last space is doubtful (147, 119, 127), it is sure but the word before it is not on the map (114, 216, 15), a drawing stands before the last word (79, 1, 0), fewer than two landmarks (106, 90, 11), landmarks more than 100 pixels apart (237, 106, 25), no placed word at all (6, 6, 1, counted under this reason only). In all, 572, 452 and 175.

## Margins

Draw folded sheets with replacement, as many as there are, among those that hold at least one comparison, separately in each hand. Compute the measure again: for the rate, add the lines found and expected over the three hands, then divide. For a common score, take the mean of the three scores. The margin runs from sorted value number `int(0.025 n)` to number `int(0.975 n)`, counted from 0, of 20,000 such draws. Both bounds are rounded to one decimal, and decisions are taken on the rounded bounds. For a difference between two kinds of lines, the sheets that hold either kind are drawn together, and both means are computed again at each draw. For the third control, the sheets of the three hands are drawn from a single pool, where a sheet written by two hands counts as two. For the share of cramped lines, the sheets that hold any of the three kinds of lines are drawn from that same pool, and the three means are computed again at each draw. A hand with fewer than four sheets gets no margin.

## Decision

The same condition must hold in ZL **and** in IT. Otherwise the answer is "undecided".

| Question | Answer | Condition on the margin |
|---|---|---|
| 1. Far from the edge, are `m` and `g` rare? (rate) | no | lower bound above 50 |
| | yes | lower bound at most 50 and upper bound below 100 |
| 2. At the edge, how much room did they have? (common score of the room) | as much | lower bound above 42 and upper bound below 58 |
| | less | lower bound above 50 and upper bound at least 58 |
| | more | upper bound below 50 and lower bound at most 42 |
| 3. Where do their lines end? (common score of the end) | earlier | lower bound above 50 |
| | further | upper bound below 50 |
| | the same | neither of these |

For question 3, "undecided" only means that one text says "earlier" and the other does not. If one says "further" and the other "the same", the answer is "the same".

- Shortage is **set aside as the main cause** when answer 1 is "no", answer 2 "as much" and answer 3 "the same" or "further".
- It is **supported** when answer 2 is "less" and answer 3 is "earlier". Supported does not mean "main cause": room would have played a part.
- It **remains possible** in all other cases.
- **"More room" does not set it aside.** A scribe who shortens only long words gives "more room", because long words need room. **"Less room" does not support it alone.** A scribe who lengthens only short words to fill the line gives "less room" too, and can empty the short lines. With a full sign added, these lines do not stop earlier. With less, they can (see *Filling*, below). **"Yes" to question 1 does not support it either.** A drawing may have stopped the short lines, and `m` and `g` are rare before drawings although room is short there.
- **Each hand** gets its rate, its scores and their margins. Its answer to question 2 is "less" or "more" when its margins meet the conditions above with 64 and 36 instead of 58 and 42. Otherwise nothing is concluded from it. If one hand says "less" or "more", a common "as much" becomes "undecided". Its rate and its score of the end change no answer.
- If a control fails, no answer is given at all. If a hand has fewer than four folded sheets with a comparison in one of the three measures, in ZL or in IT, that question gets no common answer, and there is no conclusion.
- If the whole margin of the rate is above 100 in both texts, this is reported: `m` and `g` would be more common in short lines than elsewhere. It changes no answer.
- Neither the limits nor the selection of lines will change afterwards, and neither transliteration will be preferred to the other.

**Why these limits?** 58, with 42 in a mirror, is the smallest whole limit that contains the common margin about 8 times in 10 when room makes no difference: 81 %, against 63 with 57 and 39 with 56 (1,800 trials). The exception for a single hand then lowers "as much" to 74 %. A single hand has too few sheets for such a narrow limit, hence 64 and 36. The limit of the rate and the rules of the decision were chosen on simulations, before looking at any ending.

**Rule 5** keeps three proofs out of four whatever the answer, the third still to be confirmed. The fourth asks that every other explanation be excluded.

## Controls

They had to succeed before the answer could be computed. None sorts lines by `m` or `g`.

**Last gap.** A gap is `x0` of a word minus `x1` of the previous word, when both are placed and a sure space separates them. It is an *inner* gap when the second word is itself followed by a sure space. The expected gap between two signs is `M + A(last sign of the previous word) + B(first sign of the word)`. `M` is the mean inner gap of the hand, over all its paragraph lines. `A` and `B` are the mean inner gap for that sign minus `M`, or 0 when the sign has fewer than 40 inner gaps. The last gap of a line is the gap before its last word, when the last space is a sure one, minus the expected gap.

- **A short last word goes where room is short.** The score of the room for last words of three signs or fewer, against the other lines of the page with a known room, must have its lower bound above 64 in each hand. It is 84.1 [80.4, 87.7], 87.8 [84.9, 89.7] and 92.7 [91.3, 94.7].
- **The last gap shrinks when room is short.** Its mean over all returning lines (743, 469 and 728 with a known last gap), minus its mean over last lines of paragraphs with a remainder of at least 200 pixels (96, 35 and 223), must have its upper bound below 0 in each hand. It is −8.0 [−10.2, −5.6], −7.5 [−12.0, −2.5] and −6.9 [−9.8, −4.2] pixels.
- **Scribes were less cramped in short lines.** Three hands together, the mean last gap of the returning lines with a setback below 50, minus that of the short ones, must have its upper bound below 0. A narrow gap makes a line shorter by itself, so the short lines are chosen in two ways, and both must succeed.
  - *As they end.* The difference is −4.2 [−7.2, −1.3] pixels (1,793 and 78 lines). Narrow gaps are then more common in short lines, even for a scribe who had room.
  - *As if their last gap had been normal*: setback plus last gap, instead of the setback. It is −9.1 [−13.9, −4.9] pixels (1,805 and 65 lines). Wide gaps are then more common, if the scribe chose the last word to fit the room left.

**How many short lines were cramped all the same?** The truth lies between these two ways. The last gap is −4.7 pixels, then 0.0, in short lines, against −8.9 and −9.1 in the others and −1.2 at the end of paragraphs. If each short line was either as cramped as the others or as free as the end of a paragraph, the share of cramped ones is the last gap of the short lines minus that of the ends of paragraphs, divided by the same difference for the others: 45 in 100 with the first way (margin 8 to 82), and less than none with the second (its margin reaches 41). The calibration therefore uses none and one in two, then two in three and all as a warning.

Hand by hand the difference is less clear: −2.3 [−6.1, 1.2] pixels, then −4.8 [−9.6, 0.0] in hand 1, −5.4 [−12.7, −0.8], then −6.8 [−12.0, −2.1] in hand 2, −6.2 [−11.4, 0.3], then −16.6 [−31.0, −8.3] in hand 3. Drawings are a likely reason: of the six short lines that can be seen on photographs kept in this repository, the four of hand 1 and one of the two of hand 2 have a drawing to their right.

The first control is easy, since a short word needs little room: it would still succeed in the three hands with an edge wrong by 50 pixels. The remainder is the better proof that the edge is well placed. In the second, a narrow gap may be chosen by the scribe, or simply be what allows the word to fit. It signals a shortage in both cases.

Before a drawing, the same gauge gives −5.1, −7.6 and −1.0 pixels, against −0.5, −0.2 and −0.1 for inner gaps. The difference is clear in hands 1 ([−7.0, −2.4]) and 2 ([−9.2, −3.9]), not in hand 3 (20 words).

## Calibration

The whole decision is simulated on the returning lines with a known setback, at their real positions. The word on the page is taken as the full word. On each page, as many endings as there are lines are drawn at random among all the returning lines of that page and hand. An ending is the pair of readings of ZL and IT.

If shortage explains an ending, `m` or `g` goes to a line whose full word passed the edge, which the scribe saw with an error of 28 pixels (the interquartile range of the remainders divided by 1.35). When the edge is unknown, the setback replaces the remainder. That line then ends 20 to 66 pixels earlier, which also changes the setback, the room and the remainder of its neighbours. Otherwise, or if the page has no such line left, the ending goes to any line. So room really decides 98, 97, 91 and 78 % of the endings in the rows "every ending" (any length, then three, four and five signs or more), and 49, 49, 48 and 45 % in the rows "one ending in two". A short line is *cramped* when an obstacle that the map does not show had stopped it: its full word then passed the obstacle as often as the word of an ordinary line passes the edge. The 15 lines that stop at least 150 pixels early are treated in the same way.

Each case is run 500 times, with 400 draws of sheets for each margin. The percentages are rounded, and known to about 4 points. The means are those of ZL and, in the first table, those without any cramped line. The last columns give the share of runs in which shortage is set aside, remains possible, and is supported.

| Shortage explains | Words shortened, pixels saved | Mean rate, room, end | No short line cramped | One in two cramped |
|---|---|---:|---:|---:|
| every ending | any length, 20 | 12, 60, 50 | 0, 99, 1 | 0, 92, 8 |
|  | any length, 30 | 35, 60, 61 | 0, 3, 97 | 0, 10, 90 |
|  | any length, 40 | 96, 59, 70 | 0, 5, 95 | 0, 17, 83 |
|  | three signs or more, 20 | 14, 53, 50 | 0, 100, 0 | 7, 93, 0 |
|  | three signs or more, 30 | 36, 53, 61 | 0, 85, 15 | 0, 93, 7 |
|  | three signs or more, 40 | 89, 52, 70 | 0, 91, 9 | 0, 95, 5 |
|  | four signs or more, 20 | 17, 45, 49 | 0, 100, 0 | 0, 100, 0 |
|  | four signs or more, 30 | 39, 44, 60 | 0, 100, 0 | 0, 100, 0 |
|  | four signs or more, 40 | 89, 44, 67 | 0, 100, 0 | 0, 100, 0 |
|  | five signs or more, 20 | 37, 38, 50 | 0, 100, 0 | 0, 100, 0 |
|  | five signs or more, 66 | 319, 37, 77 | 0, 100, 0 | 0, 100, 0 |
| one ending in two | any length, 20 | 58, 55, 51 | 1, 97, 1 | 8, 90, 1 |
|  | any length, 30 | 71, 54, 56 | 0, 68, 32 | 1, 73, 25 |
|  | any length, 40 | 102, 54, 60 | 0, 62, 38 | 0, 72, 28 |
|  | three signs or more, 20 | 59, 52, 50 | 3, 97, 0 | 19, 81, 0 |
|  | three signs or more, 30 | 71, 52, 56 | 1, 96, 3 | 3, 93, 4 |
|  | three signs or more, 40 | 99, 51, 60 | 0, 94, 6 | 0, 95, 5 |
|  | four signs or more, 20 | 59, 47, 50 | 3, 97, 0 | 14, 86, 0 |
|  | four signs or more, 30 | 71, 47, 55 | 2, 98, 0 | 4, 96, 0 |
|  | four signs or more, 40 | 99, 47, 59 | 0, 100, 0 | 0, 100, 0 |
|  | five signs or more, 20 | 64, 44, 50 | 1, 99, 0 | 3, 97, 0 |
|  | five signs or more, 66 | 241, 43, 64 | 0, 100, 0 | 0, 100, 0 |

| Three signs or more, 20 pixels saved | None cramped | One in two | Two in three | All |
|---|---:|---:|---:|---:|
| every ending | 0, 100, 0 | 7, 93, 0 | 18, 81, 0 | 44, 55, 0 |
| one ending in two | 3, 97, 0 | 19, 81, 0 | 27, 72, 0 | 44, 55, 0 |

| One hand alone lacked room, every ending explained, 20 pixels saved | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| any length, no short line cramped | 11, 89, 1 | 10, 89, 0 | 2, 98, 0 |
| three signs or more, one short line in two cramped | 28, 72, 0 | 39, 61, 0 | 37, 63, 0 |

| Without any shortage | Mean rate, room, end | Set aside, possible, supported |
|---|---:|---:|
| Room makes no difference | 101, 50, 50 | 51, 49, 0 |
| 1. words in `m` or `g` 5 pixels wider | 89, 50, 44 | 38, 62, 0 |
| 2. the same, and more common in lines with many words | 83, 52, 44 | 29, 71, 0 |
| 3. the same, and rare in lines stopped by a drawing | 49, 53, 42 | 1, 99, 0 |
| words in `m` or `g` 5 pixels narrower | 117, 50, 56 | 12, 87, 1 |
| 4. habit: these words are 33 pixels narrower, whatever the room | 269, 49, 79 | 0, 99, 1 |
| 5. the same, and more common in lines with many words | 259, 50, 79 | 0, 97, 3 |
| 6. the same, and rare in lines stopped by a drawing | 228, 51, 78 | 0, 92, 8 |
| filling: 33 pixels added where more than 20 were left | 165, 37, 46 | 0, 100, 0 |
| the same, words of four signs or fewer only | 107, 53, 46 | 43, 57, 0 |
| 7. the same, words of three signs or fewer only | 91, 57, 47 | 4, 96, 0 |
| 8. the same, 20 pixels added | 124, 56, 52 | 6, 81, 13 |
| 9. the same, 15 pixels added | 140, 56, 54 | 1, 57, 42 |
| 10. the same, 10 pixels added | 157, 56, 56 | 0, 33, 67 |

- **Room makes no difference.** Shortage is set aside in 51 % of cases at best. Known facts lower this figure. (1) Final `m` and `g` are wider than the other last signs by a few pixels inside the line (2 to 11, depending on the hand and on the method), so that their lines reach a little further: 38 %. (2) They are more common in lines with many words (by about 4, 2 and 8 points in the simulation, slightly less than the differences given above), and short lines have fewer words (5.1, 8.3 and 9.4 on average, against 6.9, 9.0 and 10.1): 29 %. (3) They are rare before drawings. If five short lines in six were stopped by a drawing, and if `m` and `g` were as rare there as before a drawing inside the line (0.16 and 0.22 times the share at the line end in hands 1 and 2, no change in hand 3), only 1 %. "Remains possible" is therefore no evidence for a shortage.
- **Habit.** With a scribe who always closed the line with a form narrower by about one sign, whatever the room, shortage is never set aside, and it is wrongly supported in 1 to 8 % of cases (rows 4 to 6). In the other cases without a shortage it is supported in 1 % at most, light filling left out.
- **Shortage explains every ending.** If at most one short line in two was cramped, it is wrongly set aside in at most 7 % of cases. It is supported in 83 to 97 % if words of any length lost 30 or 40 pixels, in 1 to 8 % if they lost 20. But last words in `m` or `g`, counted as in study 163, would then be shorter than the others by about 0.9 sign, and they are not (see above). If words of one or two signs were left whole (88, 91 and 94 % of the words that follow an inner gap have three signs or more), it is supported in 0 to 15 % of cases, and the words would be 0.4 to 0.6 sign too short, which also lies outside the known margins. If only words of four signs or more were shortened (62, 75 and 83 %), it is never supported, and the words would be 0.1 to 0.2 sign longer, which the known lengths allow. A long word that loses one sign is a word like the others. Support is therefore unlikely from the start.
- **Shortage explains one ending in two.** It can be set aside in up to 19 % of cases, if at most one short line in two was cramped. *Set aside as the main cause* therefore leaves room for a shortage behind some of the endings.
- **If more short lines were cramped**, the risk grows: with two in three, 18 % when shortage explains every ending and 27 % when it explains one in two. With all of them, 44 %.
- **If one hand alone lacked room**, shortage is set aside in 2 to 39 % of cases. The answer is about the three hands together.
- **Filling** is not a shortage of room. With 33 pixels added, about one sign, it is never mistaken for one. With less it can be: if words of three signs or fewer gained 20, 15 or 10 pixels, shortage would be wrongly supported in 13, 42 and 67 % of cases (rows 8 to 10). Two facts would betray such a scribe. Last words in `m` or `g`, counted as in study 163, would be 0.5 to 0.8 sign shorter than the others, and they are not. And `m` and `g` would be more common in short lines than elsewhere (mean rate 124 to 157): if shortage were supported with a rate above 100, this filling would remain a possible reading. Room decides 84, 49 and 31 % of the endings when words of any length, of four signs or fewer, and of three or fewer are lengthened. In a reviewer's simulation, not archived, where the words with the most room were lengthened first, shortage was set aside in up to 74 % of cases.
- **Three measures are needed.** A line whose word was shortened ends earlier and can itself become a short line. If one ending in two came from words of four signs or more shortened by 40 pixels, shortage would be set aside in more than one case in four without measure 3 (26 % of 400 trials, run apart), against 0 with it.

**What the test cannot see.**

- "Less room" is not a reason. `m` written out of habit for a wider ending would give it too. A habit born from a shortage could persist where room is ample, and would look like no shortage at all.
- Lines mostly end at the edge: in paragraphs of four lines or more without a drawing, 75, 76 and 82 returning lines in 100 end within 40 pixels of the edge given by their two neighbours in the paragraph (where these agree). When the same words are written one after the other in the same order, only 40, 45 and 41 do. (Gaps are 30 pixels. A word starts a new line if, even with a gap of 15, it would pass the width that nine returning lines in ten of the paragraph do not exceed.) The scribes therefore did adjust their lines somehow. This test only asks whether `m` and `g` were the means.
- On the pages checked against photographs, 65 of 149 line ends of hand 1 have a drawing within 230 pixels to the right, some lines of hand 2 as well, and none in hand 3. The known counts before drawings concern words inside a line, not line ends, so they do not settle whether such an obstacle brings `m` or `g`.

**How many lines can a shortage explain?** If words drawn at random were written one after the other, with the same gaps, on lines of median width, at most 3.3, 2.4 and 3.3 lines in 100 could end with a word in `iin` or `in` that fits only when shortened by `m`. If any word of three signs or more could lose one sign, the maximum is 17.6, 16.1 and 15.0. In the manuscript, `m` or `g` closes 13.6, 15.5 and 30.4 lines in 100.

## Secondary measures

They are descriptive and cannot change the answers. A common value is given only if each hand has four folded sheets with a comparison.

- The rate of each hand, the rate of hands 2 and 3 together, and the score of the end of each hand.
- The common rate for setbacks of 40 to 150, 60 to 150, and 50 pixels or more. The lines of reference are then those with a setback below 40, 60 and 50. Then the common rate with only the lines, short or not, whose landmarks differ by at most 100 pixels (80 of the 95 short lines, 79 of them on a page with a line of reference). From 75 to 150, hand 3 has lines on three sheets only, so that no margin can be given.
- **Rule 9.** For each hand, the rate for last lines of paragraphs with a setback of 50 pixels or more, however large, computed as above against the returning lines of the page with a setback below 50. Also the share of `m` or `g` in last lines with a setback below 50: only 13, 5 and 10 lines.
- For each hand, the rate for words followed by a drawing, in all its paragraph lines, against the ends of all its returning lines on the page. Each text uses its own drawing marks and its own line ends. Already known: these endings were not shuffled in the trial copies.
- The common score of the room and the score of each hand, for `am` against `ar` and `al` (last two signs of the last word), then for `m` alone (lines in `g` left out). `am` is about as wide as `ar` (+4, +9, −1 pixels) and a little wider than `al` (+14, +12, +6).
- The same scores for `m` or `g` with another edge: rank the right ends of the `n` other landmarks of the page, and take number `int(0.9 n)` counted from 0. At least five are needed. Lines whose usual edge is unknown are used too.
- For each hand, the share of `m` or `g` in the tight third, the middle and the loose third of each page. With `n` lines of known room whose last sign is readable, sorted by room and then by line number, the outer thirds have `int((n + 1)/3)` lines each, and none when `n` is 1.
- For each hand, the last gap of lines in `m` or `g` with a known room, minus the mean last gap of the other such lines of the page.
- The range of the scores of each hand when one folded sheet is removed.
- The share of `m` or `g` in returning lines whose last space is sure, then doubtful (ZL). In these lines ZL doubts the last space more often than the others (13.3, 12.6 and 14.0 % against 7.5, 7.0 and 7.4 %), so leaving these lines out may not be neutral.
- Whether the map lacks the last word of a returning line more often when it ends in `m` or `g` (ZL). Lines with no placed word at all are left out.

## Limits known in advance

- The answer rests on few lines: 95 short ones, with about 17 expected endings, on seven to 23 folded sheets per hand. One manuscript.
- The map is not a new measurement. An AI reader compared 332 line ends on 14 pages with photographs kept in this repository: the box cuts more than 5 pixels of ink in 3 % of them, never more than 32. That program is not archived here.
- The map lacks the last word of 17, 33 and 5 % of all paragraph lines in the three hands. These lines have no setback and are no landmarks.
- Where IT splits the end of the line differently, its last sign is still attached to the room of the ZL word.
- If the last word has a single sign, the expected gap depends on that sign, which may be `m` or `g`. On the controls the effect is 0.3 pixel at most.
- With so few sheets the margins are slightly too narrow: when nothing depends on room, those of the rate miss the true value in about 8 % of cases and those of the common score in about 6 %, instead of 5.

## What criticism changed

Five rounds, on shuffled copies, each by other instances of Claude.

- **First round.** The decision became common to the three hands, and lines with a doubtful last space were left out. No fourth proof is promised any more for rule 5.
- **Second round.** The simulated scribes were too favourable, and room at the edge could not exclude a shortage by itself. The rate far from the edge was added. A hand alone can no longer answer "as much".
- **Third round.** Narrow gaps biased the control of the short lines: it is now done in two ways, and lines that stop more than 150 pixels early were left out. A shortened word can turn its own line into a short line: the third measure was added, and simulated line ends now move. "As much room" needs a score close to 50 on both sides. No conclusion is drawn any more about filling.
- **Fourth round.** "Yes" to question 1 and "less" to question 2 used to be enough to support a shortage. A scribe who avoids the lines stopped by a drawing would have passed for one in up to 18 % of cases: the support now needs "less" and "earlier". The calibration was extended to the cases where the test does worst.
- **Fifth round.** The rule did not change. The texts now say what "supported" means, what answer is expected, and how well the lengths of the words are known. A scribe who fills the line with less than a full sign can also give "less" and "earlier": three such cases joined the calibration.

## Reproduce

Python 3.9 or later, standard library only, no network. Run from the repository root. The first command takes about eight minutes.

```sh
python3 -B research/2026-12-23-place-a-droite/place.py etalonner --verifier
python3 -B research/2026-12-23-place-a-droite/place.py mesurer
python3 -B research/2026-12-23-place-a-droite/recompte.py
```

`recompte.py` was written by other instances from this note and the protocol, without opening `place.py`. They were also shown the names of the keys of `RESULTAT.json`, with every number and answer masked. The two programs share only the reader of study 163 and the map. If counts, rates and scores agree to 0.1 and no bound of the margins that decide differs by more than 0.5 for a score or 3 for a rate, which random draws can explain, the margins and answers of `place.py` stand. If an answer still differs because a bound falls next to a limit, both answers will be given. Otherwise the error will be sought and both results published. The second program applies the same limits to the secondary margins, or 10 % of the bound if that is larger than 3, for the rate of a single hand or of fewer lines than question 1. For the share of cramped lines it allows 1 for the value and, for each bound, 5 or 10 % of the bound if that is larger. A difference there is printed, but does not call the answers into question.

In both outputs, `lignes` counts for a rate the short lines (or the words before a drawing) with a readable end, on pages that also have lines of reference. For a score, it counts the lines of the two kinds compared with a known value, on any page, and `comparées` counts those of the kind studied (in `m` or `g`, for example) on pages that hold both kinds. `feuilles` counts the folded sheets with a comparison. `RESULTAT.json` also gives the SHA-256 of the three files read. The protocol, and this note for the details, prevail over the programs.

These figures were checked apart and are not printed by the programs: the reasons for leaving lines out, the share of doubtful spaces, the trial with an edge wrong by 50 pixels, the limits of 56 and 57 for the score of the room, the share of last words missing from the map, the share of inner words of three and of four signs or more, the sheets of hand 3 from 75 to 150 pixels, the six short lines seen on photographs, the effect of single-sign last words, how often a margin misses the true value, the lines that neither return nor carry the end mark, the spread of the remainders, the widths of the inner words and of their last signs, the 80 short lines whose landmarks agree, the length of the words shortened in the simulations, and the simulations without measure 3. The count of line ends next to a drawing (65 of 149) comes from a reading of photographs that is not archived here.

## Credits

Positions: Ryan Allen and named contributors, CC BY 4.0. Transliterations: ZL by René Zandbergen and Gabriel Landini, IT by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). Protocol, programs and texts: Claude (Anthropic), an AI assistant. No human has reviewed them.
