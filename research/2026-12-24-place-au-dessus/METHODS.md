# Do `p` and `f` go where there is room above?

**Fixed before computing, 24 December 2026 UTC.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Program](dessus.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Results](RESULTAT.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

**Result.** Yes in hands 1 and 2, but on little. In first lines, `p` and `f` have more room above them than `k` and `t` of the same line: the own surplus is 18.4 [5.6, 32.1] hundredths of an interline in hand 1 and 8.9 [2.8, 18.7] in hand 2 in ZL, 18.3 [5.4, 31.9] and 9.2 [3.3, 18.9] in IT. Under text only, hand 2 is undecided: it is room, or having nothing written just above, and this test does not tell which. Hand 1 rests on 15 lines, and two of them can each turn its answer into "undecided". In hand 2 one page of 29 can. In ordinary lines, hand 3 also says yes, 10.4 [4.1, 17.2], but a control added afterwards finds about as much surplus below the line, where room is of no use: this "yes" is not enough to show that they seek room above. Hand 2 is undecided there. In hand 3 the room of the letter could be enough to explain why `p` and `f` are so rare in ordinary lines: they are 2.6 [1.4, 4.6] times more frequent in first lines at equal room, up to 1.5 interline. Words with a tall letter before `ch` or `sh` go where there is room, 5.3 [2.1, 9.7], which is weak evidence. Questions 4 (b) and 5 are undecided. Rule 8 keeps three proofs out of four.

This note was first published in commit `4c1f828e`, before the computation. The result above, the sections *Results* and *Added after the result*, the links to later files and the last command were added afterwards. The credit line now also names the computation, and the running times cover the new command. Nothing else changed.

## Question

`p` and `f` are tall letters that fill the first line of paragraphs and are rare elsewhere (rule 8). In the last quire, written by hand 3, they are more common in that line where nothing is written just above ([study 146](../2026-12-15-blanc-au-dessus/RAPPORT.md)). Is it a habit of the first line, or does room above bring them?

1. **First lines.** Inside one line, do `p` and `f` stand where there is more room above than over `k` and `t`? Hands 1 and 2. This is the main question.
   - **1 bis.** The same under text only. Is it the amount of room, or having nothing written just above? Hand 2.
2. **Ordinary lines.** The same as question 1, in the lines that continue a paragraph and under text only. Hands 2 and 3.
3. **At equal room.** Would the room above each letter alone explain that `p` and `f` are so rare in ordinary lines? Hand 3.
4. **Words.** (a) Does room draw the words with `k`, `t`, `p` or `f` before `ch` or `sh`, whichever letter was written? (b) Where there is room, are words with `kch` and `tch` missing, as if `p` were only a taller `k`? Hands 1 and 2 together.
5. **Height.** Does the same letter rise higher where there is room? Hands 1 and 2.

Hand 3 is open for the first lines. There it serves as the control. The calibration shows that hand 1 in question 2, and hands 1 and 2 in question 3, could not be decided: their figures are given without an answer.

## Reading rules and positions

The text is read with `regles.py`, the reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): paragraph loci `P0`, hands of Lisa Fagin Davis, first reading of `[a:b]`, and `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` as one sign each. An unreadable sign counts as one sign. Pieces of a word separated by a doubtful space (`,`) are put end to end, without reading their signs again, so *word* means a whole word below. Lines always follow the order of the `P0` loci of the page, whatever their numbers.

A line *opens* a paragraph when both ZL and IT mark it so (`<%>`, `debut`), and *continues* one when neither does. Some lines are neither and are left out as lines to study: those on which ZL and IT disagree, or that IT lacks, and those that ZL separates from the previous `P0` line, or from the top of the page, by a title, a centred line or any other text locus of type `P`. In the first case, a first line taken for an ordinary one would bring its `p` and `f` into question 2. In the second, the text just above is not among our lines.

Positions come from the [map by Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) (CC BY 4.0), in pixels of the Yale photographs, `y` growing downwards. The key of word number `N` of a line, counted from 1 over whole words, is `page.line.wN`. A word is *placed* when the map has it and its letters `a` to `z` are the same as in ZL (two words without any readable letter are the same). `ink` is its box, `[x0, y0, x1, y1]`. The photograph of a line is the one that holds its placed words. A line without any placed word, or with placed words on two photographs (9 lines, all on f101v), has no photograph and is never used.

**Words not placed** get an estimated position. In each line, the width of a sign is the median of `(x1 − x0)/n` over the placed words of `n ≥ 3` signs, if there are at least three of them, otherwise 37, 32, 31, 33 and 33 pixels in hands 1 to 5. The gap is the median of `x0` of a word minus `x1` of the previous one, over neighbours both placed whose gap is at least 0 and less than four signs, if there are at least three, otherwise 0.9 sign. Between two placed words, the missing ones are laid out with these widths and gaps, one gap at each end included, then all is stretched or squeezed by one factor to fit. Before the first placed word and after the last one, they are laid out without stretching. The *left* and *right* of a line are the left of its first word and the right of its last word, placed or not. Sign number `j` (from 0) of a word of `n` signs stands at `left + (j + 0.5)/n × (right − left)`.

## The writing line

The bottom of a box is the writing line only if nothing in the word goes below it. Each word gets a *tail class*: `q` if it contains `q`, then `m` if its last sign is `m`, `g` or `j`, or `M` if it has one of them elsewhere only, then `y` if its last sign is `y`, or `Y` if it has `y` elsewhere only. These pieces are put one after the other: `qy`, `My`. A word without any of these is in class `-`.

1. *Points.* Each placed word gives a point: `x` in the middle of its box, `y = y1` minus the usual tail of its class in this hand (0 if unknown), with a weight of `1/max(3, spread)`, where the spread of the class is 8 if unknown. In the first pass, only words of class `-` give points. If a line has none, all its placed words are used, with `y1 − 15` and a weight of 0.1.
2. *Straight line.* Slopes between all pairs of points more than 100 pixels apart in `x`, each weighted by this distance times the smaller weight. With at least three slopes, take their weighted median, kept within ±0.05 if the points span more than 400 pixels, within ±0.03 otherwise. With fewer, the slope is 0. The height is the weighted median of `y − slope × x`. A weighted median is the first sorted value at which the running weight reaches half the total, within one part in a billion, so that ties fall the same way everywhere.
3. *Tails.* For each hand and class with at least 15 placed words, the usual tail is the median of `y1` minus the straight line, and the spread is 1.4826 times the median absolute deviation. The value of class `-` is then subtracted from all classes of the hand.

Do this three times. The straight line of the third pass is kept, and the points are computed once more with the tails obtained at its end. The **writing line** at `x` is the straight line plus a local correction: the sum of `k × e` over the points, divided by (the sum of `k`, plus 0.1). Here `e` is the distance of the point to the straight line, `u` is its distance to `x` divided by 200, and `k = weight × exp(−u²/2)`, multiplied by `14/|e|` when `|e|` exceeds 14. Points with `|u| ≥ 3` are left out. So are chosen words, in the cases given below.

**Ordinary interline of a page.** Take two `P0` lines that follow each other on the page and lie on one photograph, the second of which *continues* a paragraph, as defined above. Take the difference of their writing lines in the middle of the stretch that both cover, if this stretch exceeds 100 pixels and the difference is more than 25 and less than 200 pixels. The interline is the median of these differences, if the page has at least four. Otherwise it is the median of all such differences put together, over the pages, this one included, whose first line is by the hand of this page's first line.

## Room above

**Room at `x` over a line.** Take the writing line at `x`, computed without the word that stands there. Among the previous lines of the page on the same photograph, start from the nearest one and keep the first that covers `x` (from 8 pixels before its left to 8 pixels after its right) and lies at least 15 pixels higher. Its own writing line at `x` is computed without its words that stand within 40 pixels of `x`, counted from the edges of the word; the 15 pixels are judged with it. Every `q`, `y`, `m`, `g` or `j` of that line, placed or not, hangs down by the usual tail of the classes `q`, `y` and `m` (`m` for the last three). The longest tail within 35 pixels of `x` is subtracted from the difference between the two lines. The result, divided by the interline of the page, is the **room**, capped at 2. It has no floor. If no line fits, the room is 2. The limits of 8, 15, 35 and 40 pixels are inclusive.

*Why a cap?* In hand 3, more room no longer brings more `p` and `f` beyond about 1.8 interline. The cap of 2 was chosen there.

**Three kinds of lines.** The line before is the previous `P0` line of the page. A *first* line opens a paragraph and the line before lies on the same photograph. An *ordinary* line continues a paragraph, and the line before lies on the same photograph. A *top* line opens a paragraph and has no line before it, or has one on another photograph. If the line before has no photograph, the line is left out. Top lines have nothing above them and cannot answer question 1.

**Letters.** `p`, `f`, `k` and `t` alone, not `cph`, `cfh`, `ckh` or `cth`. The first word of every line is left out, because paragraphs open with a tall letter anyway.

**IT has no map.** The kind of a line, the line above it, its tails and the room come from ZL in both readings: only letters and words differ. The signs of IT are aligned with those of ZL, line by line, with the fewest changes (substitution, deletion or insertion of one sign). Tracing back from the end, a substitution or match is preferred, then a sign that only ZL has. A sign is *aligned* if it is matched with a sign of ZL or substituted for one. A word of IT runs from the left of its first aligned sign to the right of its last one, and its letters are placed inside it by the general rule. "The word that stands there" is then every ZL word that these signs touch. The first word of IT is left out too, and so are words without any aligned sign.

## Own surplus

**True surplus.** In a line with `a` letters of the first kind (`p`, `f`) and `b` of the second (`k`, `t`), take the mean room of the first minus the mean room of the second. Weigh each line by `ab/(a + b)`. The true surplus is the weighted mean over all lines, in hundredths of an interline. Lines without both kinds do not count. Since both kinds come from one line, a paragraph that starts lower, a page written wider or a line rich in `p` does not make a surplus.

**Borrowed surplus.** `p` and `f` could simply prefer one side of the line, where the last line of the previous paragraph has often stopped. So the same line is put under the lines above *another* line, and the calculation is done again at the same places. A first line borrows from every other first line of its hand. The place is then scaled to the text block of the other page: `x' = g' + (x − g)(d' − g')/(d − g)`, where `g` is value number `n//4` of the sorted lefts of the `n` lines of the page that lie on the same photograph, and `d` value number `3n//4` of their sorted rights, both counted from 0. On its own page and photograph a line keeps the same `x`. An ordinary line borrows only from the other ordinary lines of its page, photograph and hand. The room is taken over the lending line, with the interline of its page and its own writing line, no word being left out of it; the line above it still loses its words within 40 pixels. The borrowed surplus of a line is the mean over all lines that can lend.

**Lines that can answer.** Where the room is the same over all the letters compared, a line cannot tell anything. So a line counts only if the room differs by more than 0.05 interline between two of them. It then borrows only from the lines above that also make the room differ by more than 0.05 at the same places. Lines that nobody can lend to do not count.

**Under text only** (questions 1 bis and 2). A letter counts only if there is *text right above* it: its place lies between 8 pixels before the left and 8 pixels after the right of the line before. A lending line must have text right above at each of the places compared. Two neighbouring lines often stop at the same point, before a plant for example, and the lines borrowed further down the page do not. Without this rule, a hand that leans to one side in ordinary lines would seem to seek room or to flee it.

**Own surplus** = true − borrowed. It is what the real line above adds to a habit of position that is the same everywhere.

**Margin.** Draw folded sheets with replacement among those that hold a comparison, as many as there are, 10,000 times. The margin runs from sorted value number `int(0.025 n)` to number `int(0.975 n)`, counted from 0. Decisions use bounds rounded to one decimal (two in question 3), and strict inequalities. With fewer than four sheets, only the counts are given and the answer is an abstention ("undecided" if only one of the two readings abstains). Here `n` counts the draws that give a value.

**Draws.** 10,000 times, each line gets one lending line at random. How many of these sums reach the true one, ties included? The count plus one, over 10,001, is given per 1,000, with one decimal, and compared with the limit in this form.

**Same sheet** (question 1 only). The whole calculation is done again with only the first lines of the same hand and folded sheet as lenders. Its margin is given but does not count for the answer. A habit proper to a few sheets would then no longer pass for an effect of room.

## The other questions

**Question 3.** Letters are sorted by room: up to 0.85, 1, 1.2, 1.5, less than 2, and 2. In the first four classes, take the share of `p` and `f` among the tall letters of ordinary lines, and apply it to the tall letters of the first lines in the same class. This gives the number of `p` and `f` expected if only the room above each letter mattered. The answer is the number found in these four classes divided by this number (*times more*). A class without any tall letter in ordinary lines is left out on both sides. Beyond 1.5 the ordinary lines have almost no letter. All the `p`, `f`, `k` and `t` of both kinds of lines are used, first word left out as always, with or without text above. Sheets are drawn among all those that hold a tall letter in either kind of line.

**Question 4.** A word is taken in its middle, first word left out, and compared with the other words of its first line as in question 1. The lines of hands 1 and 2 are put together, each hand borrowing from its own lines.

- (a) Words where `k`, `t`, `p` or `f` comes just before `ch` or `sh`, against all other words. Writing `p` as `k` and `f` as `t` changes nothing to this list. If room only changed the shape of the letter, the list would ignore room.
- (b) Without the words that have `p`, `f`, `cph` or `cfh`: the other words against those where `k` or `t` comes just before `ch` or `sh`. If room only changed the shape of the letter, these `k` and `t` would have become `p` and `f` where there is room. Words with `kch` and `tch` would be missing there, and the other words would have more room than they do.

**Question 5.** Take the placed words of first lines, first word left out, that hold a single tall letter, and hold it alone. `cth`, `ckh`, `cph` and `cfh` are tall letters too: a word with `k` and `cth` is left out. Height = writing line at the letter, without this word, minus `y0`. It is kept if it is more than 20 and less than 200 pixels. In each line, keep the letters that then occur at least twice (`k` with `k`, `p` with `p`) and express their heights as a percentage of their mean. The slope is the sum of the products of height and room, both measured from their means in the group, divided by the sum of the squares of room. The borrowed slope uses the borrowed room, and its numerators and denominators are averaged over the lending lines before the division. Here every other first line of the hand lends, and lines where the room does not change are kept: they add nothing to the true slope. *Own slope* = true − borrowed, in percent of height per interline. The draws compare slopes. ZL only: IT has no boxes.

## Decision

| Question | Yes | No | Otherwise |
|---|---|---|---|
| 1, 1 bis, 2, 4, 5 | the margin is above 0 **and** fewer than 25 draws in 1,000 do as well. In question 1, fewer than 25 in 1,000 **also** when only the same sheet lends | the margin is below *half of what is expected* | undecided |
| 3 | "the room of the letter is not enough": the margin is above 4 | "the room of the letter could be enough": the margin is below 5 | undecided |

The conditions are read in this order, and the first one met wins: a margin above 0 but below the limit for "no" is a "yes" if the draws agree, because a weak link is still a link. If only the condition on the same sheet fails, the answer is "undecided", even when the margin is also below the limit for "no". ZL and IT must give the same answer, otherwise it is "undecided"; question 5 has ZL only. *Half of what is expected* is half the mean own surplus of simulated scribes who follow room as hand 3 does, rounded to the nearest half. In question 4 (b), it is half of what is expected if only the shape of the letter follows room.

| Half of what is expected | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| 1. First lines | 6.5 | 7 |  |
| 1 bis. Under text only |  | 3.5 |  |
| 2. Ordinary lines |  | 2.5 | 2.5 |
| 5. Height, % per interline | 7 | 6.5 |  |

Hands 1 and 2 together: 3.5 in question 4 (a) and 3 in 4 (b).

So "no" does not mean that room plays no part. From one letter to another inside a line, the link is less than half as strong as in the first lines of hand 3. The scribe may be content with less room, or judge the room of the whole line instead of the letter. We simulated scribes of this last kind, for whom room explains the whole of rule 8. In hand 2, question 1 then says "no" 44 times in 100 and "yes" twice. In hand 3, question 3 says "not enough" 81 times in 100 (400 and 200 trials, run apart). In question 4 (b), "no" only means what is said below.

**Why 4 and 5 in question 3?** Because our measure is a little coarse. If room alone mattered, *times more* would already be 1.4 to 1.5 in hand 3 with a perfect measure, since the letters of one class do not all have the same room. Our measure also errs: at equal *measured* room, the letters of first lines have more true room than those of ordinary lines, because first lines have more of it on the whole. With this error, simulated scribes who follow room alone give 2.2 to 3.2 in hand 3, 3.2 to 4.9 in hand 2 and 4.9 to 6.8 in hand 1. Both limits were chosen on the simulated scribes of hand 3. In hands 1 and 2 they would too often leave the question undecided, or give a wrong answer.

**How to read questions 1 and 1 bis together.**

| Question 1 | 1 bis | Sentence |
|---|---|---|
| yes | yes | room counts, even under text |
| yes | no | `p` and `f` go where nothing is written just above; nothing shows that the amount of room counts |
| yes | undecided | room, or having nothing written just above: this test does not tell which |
| no, or undecided | any | question 1 alone gives the answer |

Hand 1 has too few lines for question 1 bis. A "yes" there is read as in the third row.

**How to read question 4.** "Yes" to (a): changing the shape of the letter is not enough. The scribe chose other words, or only added `p` or `f` before `ch`: this test does not tell which. This does not show either that `p` is something else than a taller `k`. "Yes" to (b): everything looks as if only the shape followed room. "No" to (b): shape alone is not enough.

**Main answer.** Question 1 decides for each hand, and question 1 bis says how far. The other questions are added. With ten answers and about 2 % of false "yes" for most of them, one false "yes" would not be surprising: a single "yes" in questions 2, 4 or 5 is weak evidence. IT takes its lines and positions from ZL, so the agreement of both readings protects against a misread letter, not against a wrong line or a wrong place.

**Control.** On the 21 pages of hand 3 that study 146 used, question 1 must give "yes" in ZL and in IT, by the same rule. These lines still borrow from every other first line of the hand, or of their sheet. If the control fails, nothing else is computed.

No limit and no selection will change afterwards, and neither transliteration will be preferred to the other.

**Rule 8 keeps three proofs out of four whatever the answer.** The fourth asks that every other explanation be excluded.

## Calibration

Simulated scribes stand at the real places of the tall letters of each line, and choose `p` or `f` at random. Nothing in this calibration tells which letter is really there, except on the 21 open pages of hand 3.

- *Letters.* The chance of `p` or `f` follows a logistic curve. Its score adds a constant, a normal deviation for the line (0.9) and for the sheet (0.3), `3 × min(room, 1.75)` and, in first lines, `−4 (q − 0.5)²`, where `q` is the place in the line from 0 to 1. The constant gives, on average, the totals counted on a shuffled copy: 37, 34 and 24 % of the tall letters of first lines, and 36, 86 and 75 letters in ordinary lines (hands 1, 2 and 3).
- *True and measured room.* The scribe chooses on the true room, and the letters are then judged by the measured one. Even and odd words of a line, taken apart, give two values of the room, and half their difference shows the error of the measure: its standard deviation is 0.10, 0.13 and 0.12 in first lines and 0.12, 0.16 and 0.11 in ordinary lines (hands 1, 2 and 3), where text is above and the room below 2. This error touches the gap between the two lines, so the tails, taken as known, are set apart. Subtracting its variance from that of the measured gap gives the share of the variation that is real. From one line to another it is 90, 81 and 77 % in first lines and 38, 31 and 45 % in ordinary lines; inside a line, 60, 64 and 53 % and 44, 19 and 42 %. The true gap over a letter is drawn around its most likely value, given its measure and that of its line, with the spread that remains unknown; the tail is then subtracted. Beyond the ends of the line right above, the measure is kept as it is, with the same spread. Where nothing is above, the room is 2 for certain.
- *Words.* Slope of 1.4 up to a room of 2, deviation of 0.5 for the line, slight lean to the right (0.6 from one end to the other), 18 % of the words concerned. For question 4 (b), "only the shape" means that these words are laid down without regard to room, and that 60 % of them then get `p` or `f`, with the slope and the habits of letters. "As in hand 3" gives words with `kch` and `tch` a slope of 0.75. There the rule of 0.05 interline is applied before the words with `p` or `f` are removed, which changes the chances by one point at most.
- *Heights.* Slope of 19 % per interline, plus the spread of the same letter within a line (12 and 17.5 % in hands 1 and 2), measured without looking at the room. Here the simulated height follows the measured room.
- *Fit.* On the 21 open pages, scribes made in this way give on average 15.9, 5.1, 10.4, −6.2 and 11.3 (letters, letters under text only, words, words without `p` and `f`, heights). What is measured there is 16.1, 5.5, 10.2, −5.6 and 11.0.
- *Habits.* Some hands ignore the amount of room. Three have a strong habit of position: 3 is added to the score from the left end to the right end of the line, or from the right end to the left end, or to the right only on the sheets whose lines above stop earliest, the shorter half. `p` and `f` then stand about 16 % of the line further to the right than `k` and `t`, or 20 % further to the left. One more only distinguishes text above from nothing above, as much as hand 3 does (odds multiplied by 3.8).

Each case is run 600 times, with 400 draws of sheets for the margin. The draws of lending lines are replaced by a normal law of same mean and variance. Each cell gives the mean own surplus (or slope), then how many times in 100 the answer is yes, no and undecided.

| Question | Hand | Room does not matter | Leaning to the right | Leaning to the left | Leaning to the right under short lines | Text above or not | Half as strong as in hand 3 | As in hand 3 |
|---|---|---|---|---|---|---|---|---|
| 1. First lines | 1 | −1.1: 2, 26, 72 | 1.4: 2, 16, 82 | −2.7: 0, 25, 75 | 3.8: 5, 9, 86 | 8.9: 19, 2, 79 | 7.3: 15, 4, 82 | 13.0: 32, 0, 68 |
|  | 2 | −0.3: 2, 58, 40 | 0.4: 2, 37, 60 | −0.7: 0, 62, 38 | 0.1: 2, 52, 46 | 7.6: 52, 2, 46 | 7.3: 49, 4, 47 | 13.7: 97, 0, 3 |
| 1 bis. Under text only | 1 | 0.0: 2, 6, 92 | 0.0: 1, 5, 94 | −0.6: 0, 7, 92 | −0.7: 1, 10, 89 | 0.0: 2, 5, 93 | 0.8: 4, 5, 91 | 1.1: 3, 4, 91 |
|  | 2 | 0.0: 4, 27, 69 | −1.2: 1, 29, 70 | 1.2: 5, 13, 82 | −0.5: 2, 31, 67 | −0.1: 2, 26, 72 | 3.8: 19, 3, 78 | 7.1: 46, 1, 53 |
| 2. Ordinary lines | 1 | 0.0: 4, 8, 88 | −0.1: 2, 8, 90 | 0.2: 3, 4, 92 | −0.1: 3, 8, 89 |  | 1.6: 9, 3, 88 | 2.4: 11, 2, 88 |
|  | 2 | 0.2: 2, 18, 80 | −0.3: 1, 26, 72 | 0.4: 3, 18, 78 | −0.4: 2, 29, 70 |  | 2.4: 14, 5, 80 | 4.6: 42, 0, 57 |
|  | 3 | 0.0: 2, 25, 74 | −0.3: 1, 32, 67 | 0.4: 2, 20, 78 | −0.2: 0, 28, 72 |  | 2.8: 18, 4, 78 | 4.9: 52, 0, 48 |
| 4 (a). Words | 1 and 2 | 0.0: 3, 32, 65 | −0.8: 0, 35, 64 | 0.4: 3, 26, 71 | 0.6: 3, 22, 75 |  | 3.7: 30, 3, 68 | 6.9: 78, 0, 22 |
| 5. Height | 1 | 0.0: 1, 22, 77 |  |  |  |  | 7.6: 18, 4, 78 | 14.4: 51, 0, 49 |
|  | 2 | −0.2: 2, 38, 60 |  |  |  |  | 6.4: 22, 6, 72 | 12.7: 74, 0, 26 |

*Question 4 (b).* If room does not matter: mean 0.3, yes 2, no 17, undecided 81. If only the shape of the letter follows room: mean 6.3, yes 37, no 0, undecided 62. If words with `kch` and `tch` follow room as in hand 3: mean −3.8, yes 0, no 49, undecided 51.

*Question 3.* Three scribes are compared, 300 times each. With *room alone*, one curve for both kinds of lines gives the two totals. Here room means the room of each letter. It needs a slope about twice that of hand 3 (5.5 to 6.5 instead of 3). With *a threshold*, room alone counts too, but `p` and `f` come almost at once when it passes a limit (slope of 20), and never exceed a fixed share. With *room and the first line*, the slope is 3 and each kind of line has its own constant.

| Hand | Room alone: slope | times more, mean | "not enough" | "could be enough" | Threshold: times more, mean | "not enough" | "could be enough" | Room and the first line: times more, mean | "not enough" | "could be enough" |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6.5 | 4.90 | 1 | 14 | 6.82 | 16 | 2 | 11.90 | 31 | 1 |
| 2 | 5.5 | 3.23 | 1 | 36 | 4.87 | 14 | 8 | 6.69 | 40 | 1 |
| 3 | 5.7 | 2.20 | 0 | 84 | 3.16 | 1 | 64 | 5.70 | 34 | 2 |

- **Question 3 rests on the size of the error.** In hand 3, if the error were a tenth larger than we think, "not enough" would come wrongly 5 times in 100 for a scribe with a threshold. If it were a quarter larger, it would come 42 times, against 47 for a scribe of the first line: the answer would then prove nothing (300 trials each, run apart). The two halves do not see an error that they share, such as the place of a letter inside its word (about 0.05 interline).
- **Hand 2 decides, hand 1 hardly can.** There is so much blank above the first lines of hand 1 that the room changes from one tall letter to another in 29 of 102 only (in 77 of 95 in hand 2). A scribe like hand 3 would get a "yes" 32 times in 100 there, and a "no" would come 26 times in 100 if room did not matter.
- **A "yes" is less sure in hand 1.** A reviewer found a worse habit than those of the table: `p` and `f` to the right on the sheets with short lines above, and to the left on the others. It gives a false "yes" 9 times in 100 in hand 1 and 4 in hand 2, and 15 and 4 if the lean is half again as strong.
- **"Undecided" is therefore no evidence against room.**
- **Question 1 alone does not separate room from "nothing above".** Question 1 bis does, when it answers: about once in two for a scribe like hand 3. In hand 1 it would answer "yes" 3 times in 100, so it is only described there (the limit for "no" would be 0.5). For the same reason hand 1 is only described in question 2.
- **Margins are slightly too narrow.** They hold the mean of the trials 86 to 96 times in 100, not 95. The condition on draws brings false "yes" back to about 2 in 100.
- **Trial on copies.** In two copies whose words had been shuffled, question 1 gave one "no" and three "undecided". In two others where words with `p` or `f` had been moved towards room, it gave three "yes" and, in hand 1, one "undecided". The control passed on all four.

## Known beforehand

**Open.** Hand 3, first lines of the 21 pages of [study 146](../2026-12-15-blanc-au-dessus/RAPPORT.md) (quire 20). They served to choose the cap, the reach of the tails, the weights and the simulated scribes. Own surplus there: 16.1 [12.4, 21.1] in ZL and 16.3 [12.7, 21.5] in IT; with the same sheet as lender 15.4 [12.1, 20.2]; under text only 5.5 [3.6, 8.0]. Before `ch` it is 11.8 [7.7, 23.2], elsewhere 12.5 [4.4, 19.3]. Question 4: (a) 10.2 [5.7, 15.9], (b) −5.6 [−11.1, −0.8]. Heights: 11.0 [10.1, 12.5] % per interline, 8.2 [7.1, 10.0] from the foot of the word. Since the measure was built on them, these figures are a control and no new proof. They already show that in hand 3 changing the shape of the letter is not enough. At equal room, `p` and `f` rise 11 % higher than `k` and `t` of the same line.

**The boxes measure height fairly.** Study 146 measured the crossbars of the letters on the photographs of these pages: beyond the end of the line above, `k` is 22.3 % taller and `t` 19.3 %. With the boxes, letters of the same line give 18.3 % for `k` (88 lines of 103) and 16.0 % for `t` (55 of 67), in the median line.

**Two leaks**, both found while trying the programs on shuffled copies of the manuscript.

- *Heights.* The first copies had shuffled words but real boxes. The own slope of the tall letters, with their names shuffled, was then 19.0 [1.2, 29.9] in hand 1 and 13.5 [2.7, 26.0] in hand 2. The rule of question 5 had been fixed before, and has not changed since; its limits for "no" were 7.5 and 6.5 and are now 7 and 6.5. Its answer is no longer a prediction.
- *Rare words left in place.* Words were shuffled among places of the same kind (length, tails, number of tall letters), and small groups kept words where they were. In 120 such copies the mean own surplus was 1.7 ± 0.25 in hand 1, and in 60 copies 0.3 ± 0.3 in hand 2. With larger groups it was 0.5 ± 0.3 in hand 1. This hints at a surplus above 0 in hand 1. The rule of question 1 changed twice afterwards, each time after a reviewer's remark, and each time it became harder to get a "yes" (see *What criticism changed*). The copies given to the reviewers are free from both faults.

**Not computed and not looked at**: `p` and `f` against room in hands 1 and 2, in the ordinary lines of any hand, and in top lines. Two photographs of hand 1 (f4r and f49v) were opened to check the boxes and the writing line, on ordinary lines only.

**Published totals** ([study 163](../2026-12-22-regles-des-scribes/METHODS.md)). Words with `p`, `f`, `cph` or `cfh`, first word left out: 303 of 1,621, 270 of 1,274 and 483 of 2,885 in first lines, 91 of 7,342, 104 of 7,882 and 87 of 7,920 in the others. So `p` and `f` alone are at most 40, 124 and 84 of the tall letters of ordinary lines.

**What question 3 may answer.** The open pages of hand 3 give a hint. If each class of room drew as many `p` and `f` as in their first lines, the ordinary lines of this hand would hold 191 of them [93, 332], where about 75 are known: 2.6 [1.2, 4.4] times as many. For this, all the tall letters of ordinary lines were sorted by room together, without looking at which are `p` or `f`. The same figure is 1.6 [0.9, 2.3] for simulated scribes who follow room alone, 2.8 [2.1, 3.6] with a threshold, and 5.0 [3.4, 6.7] for room and the first line (400 trials each, run apart). "Could be enough" or "undecided" is therefore the likely answer.

**Space between paragraphs.** Measured while counting the cases: the median distance between a first line and the line above is 2.20 [1.64, 3.40], 1.55 [1.49, 1.68] and 1.20 [1.15, 1.28] ordinary interlines in hands 1, 2 and 3.

**The feet of the letters.** Without looking at the room, the bottom of the boxes was compared for words with `p`, `f`, `k` or `t`: their medians differ by less than 3 pixels, at most 0.05 interline, so the writing line does not depend on the letter.

**Earlier work in this repository.**

- Study 146 was recounted with separate code in [issue 19](https://github.com/alxbouchard/voynich-research/issues/19#issuecomment-7859324607). A wider count, by The Voynich Times, holds the same letters and is not independent ([count](https://github.com/alxbouchard/voynich-research/issues/19#issuecomment-7860615442), [check](https://github.com/alxbouchard/voynich-research/issues/19#issuecomment-7862998252)). All concern hand 3 and the last quire.
- [Study 152](../2026-12-15-entre-les-lignes/RAPPORT.md) asked whether tall letters avoid narrow gaps in continuing lines. It stopped before computing, for lack of power.
- [Round 10](https://github.com/alxbouchard/voynich-research/blob/9cb067af948cb8835283cc3afd39c28e16595219/research/2026-12-20-round-10/README.md) looked at the room for a tall initial after a drawing, in hands 1, 2 and 5, and left most cases undecided.

**Outside this repository.** These pages were seen only as extracts from a search engine, and none was opened. In a summary of 1951, printed in 1967, John Tiltman wrote that these letters "occur frequently in words in the top lines of paragraphs where there is some extra space" (quoted by [Nick Pelling](http://ciphermysteries.com/2011/03/12/john-tiltmans-1968-voynich-paper) and [René Zandbergen](https://www.voynich.nu/a2_char.html)). Prescott Currier gave their frequency in first lines in [1976](https://www.voynich.nu/extra/curr_main.html). Ger Hungerink wrote in 2020, [on Nick Pelling's site](https://ciphermysteries.com/2020/08/29/the-mystery-of-the-single-leg-gallows), that the space above top lines leaves room for decoration. geoffreycaveney thought in [2019](https://www.voynich.ninja/thread-2676.html) that `p` and `f` were awkward to draw in tight lines. Koen G noted in [2026](https://www.voynich.ninja/thread-5386.html), by eye, taller letters on top lines. About ten searches found no measure by room for hands 1 and 2. A page cited by study 146, at voynich-text-examination.netlify.app, could not be opened and may hold a related measure.

**In other manuscripts.** Scribes often lengthened the tall strokes of the *first line of a page* into the margin: these are cadels ([HMML lexicon](https://hmmlschool.org/lexicon/15131/)). The habit was optional and varied from scribe to scribe. No source was found for the first line of every paragraph.

## What criticism changed

Other instances of Claude attacked the plan and the program, on copies of the manuscript where the words had been shuffled. Their findings led to these changes, all made on simulated scribes, before any computation on the real letters:

- **Lines that can answer.** In hand 1 the room is the same over all the tall letters of most first lines. These lines add nothing to the true surplus, yet a borrowed one was still subtracted for them. A hand that ignores room, but leans to the right on the sheets whose paragraphs end early, would then have got a false "yes" 14 times in 100, and 30 times in 100 in the worst case tried.
- **Same sheet.** With the first change alone, these figures were still 9 and 17. With the condition on the same sheet they were 5 and 7. The price was a rarer true "yes" in hand 1: 34 times in 100 instead of 42 for a scribe like hand 3, with the simulated scribes of that time.
- **Question 1 bis.** A scribe who only distinguishes "text above" from "nothing above" often gets a "yes" in question 1. The program already had the measure under text. It now enters the answer.
- **Question 4 (b)** replaces a list built on the idea of Lisa Fagin Davis that `p` abbreviates `ke` and `f` abbreviates `te`. This idea cannot be tested here: in the first lines of hands 1 and 2, before `ch` or `sh`, ZL has 135 words with `p` or `f` and 4 with `ke` or `te`. The list repeated question 1.
- **Question 3, limits.** A reviewer of the program found the error of measurement on the wrong side. The simulated scribes saw the measured room plus an error, and their letters were then sorted by the measured room as if it were exact. The limits then planned, 1.25 and 2, would have given a wrong "not enough" 50 times in 100 in hand 3 and 60 in hand 2 for a gradual scribe. The simulated scribes now see the true room, and the limits became 3 and 5. Hand 3 alone is judged since then, and hand 1 no longer is in question 2: the same correction lowered what is expected in ordinary lines, from 4.6, 8.2 and 6.6 to 2.4, 4.6 and 4.9 (hands 1, 2 and 3).
- **Question 3, limits again.** Another reviewer wrote a simulator of question 3 of their own. Our program still spread the error over all that changes inside a line, tails included, although it only touches the gap between the lines. With the tails set apart, and with 3 as a limit, a scribe who follows room from a threshold would have got a wrong "not enough" 7 to 12 times in 100, and 4 to 31 times in the reviewer's own simulator. Hence the limit of 4. The price: a scribe of the first line is recognised about once in three, instead of three times in four.
- **Question 3, names.** Its answer was first "the first line counts too", then "room is not enough". Both are wrong for a scribe who looks at the room of the whole line. The answer now speaks of the room of the letter only.
- **Question 4 (a)** first read "the words too follow room". A reviewer simulated a scribe who chooses the words without regard to room, then adds `p` or `f` before `ch` where there is some. On shuffled copies this scribe gets "yes" to (a) 55 to 61 times in 100 and "no" to (b) 34 to 41 times.
- **A weaker simulated scribe.** The first one followed room more than hand 3 does. The chance of a "yes" in hand 1 had been put at 64 in 100.
- **Ordinary lines, under text only.** Before this rule, a hand leaning to the left got a false "yes" 12 times in 100 in hand 1, and a hand leaning to the right a false "no" half of the time.
- **Doubtful starts, titles, and lines on two photographs** are left out.
- **Ties in weighted medians.** Python 3.12 sums decimals in another way. On a shuffled copy, 2,351 writing lines out of 3,860 moved, by up to 9 pixels.

## Secondary measures

They are descriptive and change no answer. Nothing will be concluded from a margin alone. For first and ordinary lines, hand by hand, in ZL, and under text only in ordinary lines, as in question 2:

- letters before `ch` or `sh` only, then all others. The same surplus is expected in both, as in hand 3.
- `p` alone against `k` and `t`; `t` against `k`; `cph` and `cfh` against `ckh` and `cth`; words placed on the map only; without the word that comes right after a drawing.
- without tails; with a cap of 1.5 and of 3, given also where nothing is above; with all lines, those where the room does not change included, which then lend too; for first lines, under text only and with the same sheet as lender; for ordinary lines, with all letters, those that have no text right above included. The rule of 0.05 interline always applies to the room as modified.
- for ordinary lines, without those that stand more than 1.25 interlines under the line before, in the middle of the stretch that both cover, if there is one. These lines do not lend either. Some could open a paragraph that nobody marked.
- under text only, the tails as the only difference: room = one interline minus the longest tail within 35 pixels, in the line found by the rule of room. If no line fits, there is no tail and the room is 1. Then the longest of the tails that fall more than 35 and up to 100 pixels away. If scribes avoid the tails above them, only the nearer ones should matter.

Then, in both transliterations unless said otherwise:

- in first lines, `p` and `f` among the tall letters that have text right above, and among those more than 8 pixels beyond the right end of the line before. Study 146 left out 60 pixels on each side and used only words with one tall letter, so the counts differ.
- how much further right `p` and `f` stand than `k` and `t`: same weights `ab/(a + b)` and same margin by sheets, in hundredths of the length of the line, over all lines of the kind that hold both sorts of letters. In top lines, where room is the same everywhere, this shows the habit of position alone.
- the share of `p` and `f` among the tall letters of top lines.
- question 4 for each hand; all first lines of hand 3.
- question 5 with the height taken from the foot of the word itself (the bottom of its box minus the usual tail of its class), in ZL. The limits of 20 and 200 pixels then apply to this height. An error in the writing line then no longer raises both height and room.

For the own surplus of the control and of questions 1, 1 bis, 2 and 4, the smallest and largest values obtained by leaving out one sheet are given. Its lines leave the sum but can still lend.

## Limits known in advance

- One manuscript, with 26, 12 and 8 folded sheets for the first lines of the three hands.
- **What stands above is not always seen.** The map shows neither drawings nor blank vellum, and labels and titles are not among our lines. Where no line covers a letter, the program sees a room of 2, but a plant may stand there. 37 of 102, 8 of 95 and 0 of 259 first lines of hands 1, 2 and 3 start more than 4 interlines under the line before. This should weaken the link rather than create it.
- **Estimated positions.** In lines that have a photograph, 87, 72 and 98 % of the words of hands 1, 2 and 3 are on the map. 26, 35 and 2 % of the tall letters of first lines stand in words that are not. So the control, on hand 3, says little about estimated positions. Tried on placed words that were hidden, the error is 6 pixels (median) for one word between two neighbours, but 62 and 41 pixels for three words at the end of a line in hands 1 and 2. The measure on placed words only is given for this reason.
- **Paragraphs are cut by the transcribers.** Jorge Stolfi says that he guessed some limits from line spacing and from the presence of `p` and `f` (extract from a search engine), and the [IVTFF guide](../../voynich_20261028/data/IVTFF_format.txt) leaves the decision to the transcriber. This can inflate rule 8 and question 3, but hardly a difference inside one line. A reviewer simulated the exception: if half of the starts had been chosen because a `p` or `f` rises into the blank, a hand that ignores room would get a false "yes" 4 to 7 times in 100, and 10 to 27 times if all of them had been.
- **Nothing to imitate.** A scribe who took words from the line above, where `p` and `f` are rare, would be freer where nothing stands above. He would look like a scribe who uses the room, except under text alone.
- **The room of the whole line.** Question 3 only knows the room above each letter. A scribe who looks at the room of the whole line, without any habit proper to first lines, would also give "not enough", and often "no" to question 1.
- **A bigger gap left on purpose.** If a scribe left more space because `p` and `f` were coming, the order of cause and effect would be reversed. The measure cannot tell.
- **Heights.** One writing line serves for the height and for the room, so an error in it raises both: by 0.9 to 1.7 % per interline in simulations of hands 1 and 2, and by 3 in hand 3. The height taken from the foot of the word itself avoids it.
- Three hands and three subjects go together, so a difference between hands may come from the subject. The surplus of one hand should not be compared with that of another: the same behaviour gives different values when the lines differ.

## Results

The protocol was committed at 05:34:27 UTC on 24 December 2026, pushed, and compared with the online files. The first computation started at 05:34:41 UTC. The control passed, so the rest was computed.

Surpluses are in hundredths of an interline, slopes in percent of height per interline. *One sheet less*: smallest and largest own surplus when one sheet is left out.

| Question | Hand | Text | Lines | Sheets | True | Borrowed | Own | Margin | Draws per 1,000 | One sheet less | Answer |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---|---|
| Control, open pages | 3 | ZL | 154 | 6 | 30.9 | 14.8 | 16.1 | [12.4, 21.1] | 0.1 | 14.5 to 17.8 | passed |
|  |  | IT | 155 | 6 | 31.2 | 14.9 | 16.3 | [12.7, 21.5] | 0.1 | 14.7 to 18.0 |  |
| 1. First lines | 1 | ZL | 15 | 10 | 23.0 | 4.6 | 18.4 | [5.6, 32.1] | 2.5 | 13.7 to 20.6 | yes |
|  |  | IT | 15 | 10 | 22.9 | 4.6 | 18.3 | [5.4, 31.9] | 2.6 | 13.5 to 20.4 |  |
|  |  | ZL, same sheet | 13 | 8 | 20.3 | 6.8 | 13.5 | [−1.7, 28.0] | 4.4 | 7.7 to 17.0 |  |
|  |  | IT, same sheet | 13 | 8 | 20.1 | 6.8 | 13.3 | [−2.0, 28.0] | 5.0 | 7.4 to 16.8 |  |
|  | 2 | ZL | 49 | 11 | 13.5 | 4.6 | 8.9 | [2.8, 18.7] | 8.5 | 5.7 to 11.2 | yes |
|  |  | IT | 50 | 11 | 13.6 | 4.4 | 9.2 | [3.3, 18.9] | 6.6 | 6.0 to 11.4 |  |
|  |  | ZL, same sheet | 49 | 11 | 13.5 | 4.0 | 9.6 | [1.1, 21.7] | 2.1 | 5.8 to 11.5 |  |
|  |  | IT, same sheet | 50 | 11 | 13.6 | 3.7 | 9.9 | [1.7, 21.8] | 1.1 | 6.2 to 11.9 |  |
| 1 bis. Under text only | 2 | ZL | 30 | 8 | 3.7 | −0.9 | 4.7 | [−0.5, 8.7] | 96.4 | 2.2 to 5.8 | undecided |
|  |  | IT | 31 | 8 | 4.0 | −0.9 | 4.9 | [−0.3, 9.0] | 82.1 | 2.6 to 6.6 |  |
| 2. Ordinary lines | 1 | ZL | 18 | 11 | 2.7 | 0.5 | 2.1 | [−7.3, 10.0] | 252.0 | −2.0 to 4.0 | not judged |
|  |  | IT | 23 | 14 | 2.4 | 1.2 | 1.3 | [−4.8, 6.8] | 340.0 | −0.3 to 2.2 |  |
|  | 2 | ZL | 62 | 9 | 0.8 | −0.4 | 1.2 | [−1.7, 3.3] | 316.5 | 0.0 to 1.8 | undecided |
|  |  | IT | 63 | 9 | 1.2 | −0.4 | 1.5 | [−1.1, 3.5] | 268.1 | 0.5 to 2.2 |  |
|  | 3 | ZL | 56 | 8 | 11.4 | 1.0 | 10.4 | [4.1, 17.2] | 0.1 | 8.8 to 14.1 | yes |
|  |  | IT | 57 | 8 | 10.9 | 0.8 | 10.1 | [4.1, 16.3] | 0.1 | 8.7 to 13.6 |  |
| 4 (a). Words | 1 and 2 | ZL | 93 | 28 | 3.2 | −2.0 | 5.3 | [2.1, 9.7] | 8.4 | 4.1 to 5.9 | yes |
|  |  | IT | 94 | 28 | 3.5 | −2.4 | 5.9 | [2.6, 10.6] | 3.6 | 4.7 to 6.8 |  |
| 4 (b). Shape alone | 1 and 2 | ZL | 56 | 27 | −0.6 | 1.2 | −1.8 | [−8.8, 4.7] | 700.1 | −3.6 to −0.1 | undecided |
|  |  | IT | 57 | 27 | 0.2 | 1.8 | −1.7 | [−8.3, 4.6] | 693.1 | −3.2 to 0.1 |  |
| 5. Height, % per interline | 1 | ZL | 39 | 18 | 5.6 | −4.6 | 10.2 | [−0.1, 19.8] | 67.6 |  | undecided |
|  | 2 | ZL | 58 | 10 | 8.4 | −1.3 | 9.7 | [−0.6, 24.8] | 12.2 |  | undecided |

| Question 3 | Text | Times more | Margin | Answer |
|---|---|---:|---|---|
| Hand 1 | ZL | 6.17 | [1.52, 17.14] | not judged |
|  | IT | 4.64 | [1.17, 14.36] |  |
| Hand 2 | ZL | 4.46 | [2.45, 7.50] | not judged |
|  | IT | 4.20 | [2.38, 6.91] |  |
| Hand 3 | ZL | 2.56 | [1.36, 4.63] | the room of the letter could be enough |
|  | IT | 2.51 | [1.30, 4.49] |  |

`p` and `f` among the tall letters, by room, in ZL (first word of the line left out):

| Room | Hand 1, first | ordinary | Hand 2, first | ordinary | Hand 3, first | ordinary |
|---|---:|---:|---:|---:|---:|---:|
| up to 0.85 | 0 of 5 | 2 of 478 | 0 of 16 | 17 of 1,006 | 1 of 107 | 7 of 1,002 |
| to 1 | 0 of 5 | 10 of 895 | 1 of 23 | 17 of 960 | 4 of 137 | 13 of 1,143 |
| to 1.2 | 0 of 9 | 16 of 885 | 5 of 42 | 32 of 1,072 | 19 of 267 | 25 of 1,280 |
| to 1.5 | 5 of 20 | 4 of 140 | 18 of 76 | 13 of 286 | 65 of 334 | 25 of 307 |
| less than 2 | 19 of 56 | 0 of 8 | 44 of 124 | 2 of 30 | 121 of 386 | 4 of 11 |
| 2 | 56 of 178 | 1 of 24 | 72 of 179 | 1 of 19 | 159 of 353 | 0 of 1 |

- **Questions 1 and 1 bis.** Hands 1 and 2 say "yes", and hand 2 is undecided under text only. The sentence fixed in advance applies to both: *room, or having nothing written just above: this test does not tell which*.
- **Question 2.** Hand 3 says "yes": in lines that continue a paragraph, `p` and `f` also stand where there is more room. The control *room below the line*, added afterwards, weakens it. Hand 2 is undecided. The figures of hand 1 are given without an answer, as announced.
- **Question 3.** In hand 3 the room of the letter *could be enough*, by a narrow margin: 4.63 for a limit of 5. Over all places `p` and `f` are 11.8 times more frequent in first lines. In the four classes compared, up to 1.5 interline, it is 5.6 times: 89 of 845 against 70 of 3,732. At equal room it is 2.56 times: 89 found, 35 expected from room alone. The figures of hands 1 and 2 are given without an answer, as announced.
- **Question 4.** "Yes" to (a), weakly: changing the shape of the letter is not enough. The scribe chose other words, or only added `p` or `f` before `ch`. Undecided for (b).
- **Question 5.** Undecided twice. Both margins just include 0, and in hand 1 too many draws do as well.
- **Expected and found.** As announced: "yes" for hand 2, a surplus above 0 for hand 1, "could be enough" for hand 3, "yes" to 4 (a). Otherwise than announced: hand 1 was "probably undecided" and says "yes"; "no" was expected for 4 (b) and "yes" for 5, and all three are undecided. The same surplus before `ch` and elsewhere was expected in hand 2: with 20 lines on each side, this cannot be checked.

**Recount.** The second program gives the same counts, the same surpluses and the same answers: 1,261 values compared, none different beyond what chance allows from one seed to another. 24 of them, bounds or numbers of draws, exceed the fixed tolerance. Its margin for the height in hand 1 is [0.1, 19.8] instead of [−0.1, 19.8]: too many draws do as well, and the answer does not change. Both programs give the same output with Python 3.9 and 3.13, and with processes started as on macOS.

### Planned secondary measures

They change no answer. Own surplus [margin], draws per 1,000, then lines, in ZL. IT is in [RESULTAT.json](RESULTAT.json).

| First lines | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| before `ch` | 11.8 [−15.9, 42.7], 141.9, 6 | −0.1 [−10.0, 18.3], 511.1, 20 | 11.9 [7.8, 21.3], 1.8, 74 |
| elsewhere | 25.7 [−0.7, 42.6], 5.1, 7 | 9.1 [3.1, 15.7], 72.0, 20 | 12.2 [4.6, 18.1], 0.5, 78 |
| `p` alone against `k`, `t` | 15.4 [4.0, 28.3], 20.6, 12 | 6.9 [0.9, 17.6], 43.9, 42 | 16.3 [12.1, 21.4], 0.1, 161 |
| `t` against `k` | 13.0 [−7.3, 26.8], 34.1, 16 | 5.7 [−2.0, 17.1], 68.1, 44 | 4.0 [−0.4, 7.9], 26.2, 193 |
| `cph`, `cfh` against `ckh`, `cth` | 1 line, too few | 0 lines, too few | 3 lines, too few |
| words on the map only | 13.8 [−4.1, 32.9], 45.3, 10 | 9.1 [2.2, 20.9], 31.0, 33 | 15.5 [11.7, 20.3], 0.1, 173 |
| without words after a drawing | 22.8 [10.6, 36.3], 0.3, 14 | 8.7 [2.4, 18.6], 10.0, 49 | 15.4 [11.9, 19.7], 0.1, 174 |
| tails left out | 17.0 [4.5, 30.6], 2.4, 16 | 8.9 [3.0, 18.7], 4.5, 48 | 14.5 [11.0, 18.7], 0.1, 172 |
| cap of 1.5 | 18.9 [4.8, 32.8], 0.8, 8 | 7.7 [1.0, 15.3], 5.1, 36 | 8.5 [5.9, 12.9], 0.1, 158 |
| cap of 3 | 13.0 [2.4, 25.0], 46.5, 20 | 6.7 [−0.5, 20.5], 76.2, 57 | 18.2 [14.9, 23.3], 0.1, 177 |
| also lines where the room does not change | 10.7 [5.0, 21.3], 0.2, 40 | 7.7 [2.2, 15.9], 8.8, 62 | 15.4 [11.7, 19.7], 0.1, 177 |
| under text, tails alone | −3.9 [−10.4, 3.9], 892.8, 6 | 0.0 [−6.5, 5.5], 504.1, 21 | 5.4 [1.6, 9.4], 27.0, 37 |
| under text, tails from beside | 1.4 [−0.4, 5.3], 295.7, 13 | −1.0 [−5.5, 4.9], 633.4, 31 | 1.2 [−2.0, 4.0], 317.7, 51 |
| under text only | 7.3 [0.9, 14.2], 36.2, 9 | 4.7 [−0.5, 8.7], 96.4, 30 | 5.2 [3.3, 8.3], 12.0, 64 |
| same sheet as lender | 13.5 [−1.7, 28.0], 4.4, 13 | 9.6 [1.1, 21.7], 2.1, 49 | 14.7 [11.6, 18.7], 0.1, 174 |

| Ordinary lines | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| before `ch` | 3 lines, too few | 6 lines, too few | 1.8 [−4.5, 6.4], 423.1, 8 |
| elsewhere | −1.9 [−16.6, 8.5], 655.4, 8 | 5.5 [−0.5, 13.2], 101.8, 19 | 12.1 [6.1, 17.3], 0.4, 31 |
| `p` alone against `k`, `t` | 6.7 [−3.6, 17.3], 41.5, 12 | 1.4 [−3.5, 4.2], 322.2, 44 | 14.0 [6.6, 22.4], 0.1, 43 |
| `t` against `k` | 1.8 [0.5, 3.1], 12.7, 312 | 3.3 [2.0, 5.1], 0.3, 460 | 3.2 [1.7, 4.6], 0.1, 520 |
| `cph`, `cfh` against `ckh`, `cth` | 4.5 [0.8, 8.5], 76.8, 20 | 2 lines, too few | 4 lines, too few |
| words on the map only | 2.8 [−8.9, 11.4], 184.8, 15 | 3.1 [−1.5, 5.7], 149.3, 40 | 11.7 [5.9, 18.0], 0.1, 49 |
| without words after a drawing | 3.2 [−6.2, 11.1], 160.0, 17 | 1.4 [−1.8, 3.8], 284.7, 61 | 10.4 [4.0, 17.3], 0.1, 55 |
| tails left out | 5.3 [−4.0, 12.5], 34.0, 16 | 2.2 [−2.5, 5.8], 102.3, 60 | 6.8 [3.5, 11.3], 0.3, 55 |
| cap of 1.5 | 2.1 [−7.3, 10.0], 252.0, 18 | 0.6 [−1.8, 2.6], 405.7, 62 | 10.0 [4.0, 16.2], 0.2, 56 |
| cap of 3 | 2.1 [−7.3, 10.0], 252.0, 18 | 1.2 [−1.7, 3.3], 319.4, 62 | 10.3 [4.0, 17.0], 0.1, 56 |
| also lines where the room does not change | 1.5 [−5.3, 8.3], 279.0, 25 | 1.2 [−1.6, 3.3], 313.9, 65 | 10.4 [4.1, 17.2], 0.1, 56 |
| under text, tails alone | −5.8 [−11.1, 0.5], 948.4, 7 | −1.3 [−4.0, 3.2], 724.0, 44 | 5.7 [−0.4, 10.7], 6.2, 39 |
| under text, tails from beside | 0.7 [−5.9, 5.1], 360.9, 16 | −1.5 [−7.2, 2.0], 756.5, 55 | −1.3 [−5.1, 2.9], 728.1, 49 |
| also without text above | −7.9 [−22.0, 1.5], 901.9, 19 | 1.5 [−3.2, 4.7], 298.8, 63 | 10.4 [3.9, 18.2], 0.4, 56 |
| without lines written lower | 1.4 [−9.0, 9.9], 341.3, 17 | −0.4 [−3.4, 2.4], 559.7, 49 | 8.0 [3.5, 14.1], 2.1, 46 |

| Leans and counts | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| Lean, first lines | ZL | −3.9 [−10.5, 5.2], 40 lines | 4.4 [−1.0, 11.2], 62 lines | 15.4 [11.4, 18.9], 177 lines |
|  | IT | −5.2 [−11.9, 3.2], 41 lines | 3.6 [−1.5, 9.5], 63 lines | 15.6 [11.5, 19.2], 178 lines |
| Lean, ordinary lines | ZL | 6.6 [−5.8, 18.3], 26 lines | −5.7 [−12.5, 3.6], 66 lines | 12.0 [7.7, 18.0], 56 lines |
|  | IT | 8.3 [−2.3, 18.7], 30 lines | −5.3 [−12.0, 3.6], 67 lines | 10.5 [6.1, 16.6], 57 lines |
| Lean, top line of pages | ZL | −6.1 [−13.4, 1.2], 60 lines | −1.5 [−9.7, 5.7], 32 lines | −14.5 [−22.3, −6.4], 26 lines |
|  | IT | −6.1 [−13.8, 1.9], 60 lines | −1.7 [−10.0, 5.5], 32 lines | −15.7 [−23.0, −7.8], 26 lines |
| `p`, `f` among tall letters, top line of pages | ZL | 136 of 314 | 101 of 214 | 60 of 172 |
|  | IT | 134 of 312 | 102 of 215 | 64 of 178 |
| the same, first lines, under text | ZL | 49 of 156 | 74 of 292 | 112 of 861 |
|  | IT | 52 of 158 | 76 of 293 | 111 of 874 |
| the same, first lines, beyond the end | ZL | 31 of 117 | 66 of 168 | 257 of 723 |
|  | IT | 30 of 117 | 66 of 169 | 259 of 723 |

*Lean*: how much further right `p` and `f` stand than `k` and `t` of the same line, in hundredths of its length, weighted like the true surplus.

| Words, hand by hand | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| 4 (a) | ZL | 6.2 [−3.8, 15.4], 46.3, 32 | 4.9 [2.7, 8.9], 37.5, 61 | 9.3 [4.3, 15.5], 0.1, 190 |
|  | IT | 7.8 [−2.0, 16.9], 15.5, 32 | 5.1 [2.5, 9.5], 29.1, 62 | 10.0 [5.3, 17.3], 0.1, 191 |
| 4 (b) | ZL | −3.4 [−13.5, 9.9], 767.9, 24 | −0.7 [−9.3, 5.5], 556.3, 32 | −5.2 [−12.6, −0.1], 982.0, 124 |
|  | IT | −2.8 [−12.7, 10.0], 732.6, 24 | −0.9 [−9.3, 5.3], 575.8, 33 | −5.9 [−13.3, −1.3], 991.2, 124 |
| Height from the foot of the word | ZL | 7.2 [−7.4, 19.0], 187.7, 39 | 8.1 [−0.6, 21.3], 25.1, 58 | 8.6 [7.1, 10.6], 0.1, 250 |

- **The "yes" of question 1 depends on the settings.** By the margin and the draws alone, hand 1 keeps it in five of the seven other ways of measuring (`p` alone, words on the map, without words after a drawing, without tails, caps of 1.5 and 3, all lines) and hand 2 in four. Both lose it with the words of the map only and with a cap of 3, hand 2 also with `p` alone. The own surplus stays above 0 in all of them.
- **No habit of standing on the right shows.** Such a habit could have misled question 1. In the top lines of pages, where the room is the same everywhere, `p` and `f` stand no further right than `k` and `t`, and further left in hand 3.
- **`t` against `k`.** In ordinary lines, `t` has a little more room than `k`, and the whole margin is above 0 in the three hands. Nothing was to be concluded from a margin alone. *Tails*, below, looks further.

## Added after the result

These counts are exploratory. They change no answer. Margins use 10,000 draws for surpluses and *times more*, 2,000 for the rest (1,000 for the stop, 500 for the pairs of words). [Program](apres_coup.py) · [Output](APRES_COUP.json)

Before publication, eight other instances of Claude looked for errors in the results and in the drafts, five first, then three on the corrected texts. The planned results did not change. Five things did. A sentence said that room is *probably not enough* in hands 1 and 2: it was withdrawn, see *Roomy places*. The control *room below the line* was measured in another way than the room above: it was done again, and a count with tails was added. An argument drawn from the correlation of the two rooms was wrong: it was withdrawn. The heights by letter were too large, because they averaged ratios. And a sentence of the report was false: a first line close to the text above does have `p` and `f`, but hardly any under that text.

### Distance to the line above

First lines are sorted by the gap between them and the line above, in the middle of the stretch that both cover: at most 1.25 ordinary interlines (*close*), or more. The limit of 1.25 was already in the program, for the ordinary lines written lower. "Beyond the end" means more than 8 pixels to the right of the end of the line just above. One letter to the left of its start, in an ordinary line of hand 1, is left out.

| ZL: `k`, `t`, then `p` or `f`, % (tall letters) | Hand 1 | Hand 2 | Hands 1 and 2 | Hand 3 |
|---|---|---|---|---|
| First lines, under text at most 1.25 interlines away | 76, 24, 0 (17) | 82, 15, 3 (71) | 81, 17, 2 (88) | 67, 28, 5 (475) |
| First lines, under text further away | 33, 32, 35 (139) | 42, 26, 33 (221) | 38, 28, 34 (360) | 46, 31, 23 (386) |
| First lines, beyond the end of the line above | 30, 44, 26 (117) | 36, 24, 39 (168) | 34, 32, 34 (285) | 33, 31, 36 (723) |
| Ordinary lines | 62, 36, 1 (2,429) | 68, 29, 2 (3,373) | 66, 32, 2 (5,802) | 67, 31, 2 (3,744) |

IT differs by two points at most.

- **Close to the text above, `p` and `f` are nearly absent under it and return beyond its end.** Hands 1 and 2, close lines: 2 of 88 tall letters under the text and 31 of 83 beyond, a difference of 35.1 points [24.9, 46.2]. Within single lines, 2 stand under the text where 12.2 are expected if the letters of each line were shuffled among its places (17 lines, one chance in two million). Hand 3: 24 of 475 and 130 of 421, 25.8 points [20.0, 33.0].
- **Further away the hands differ.** From 1.25 to 2 interlines the difference is 19.5 points [10.9, 29.5] in hand 3 and 9.8 [1.3, 22.5] in hand 2, where it is 7.9 [−7.8, 27.3] beyond 2. In hand 1 it is reversed: −10.4 [−29.2, 8.9], then −19.6 [−34.0, −9.3] beyond 2. Within single lines of hands 1 and 2, from 1.25 to 2, 49 stand under the text and 48.8 are expected: a scribe who only saw whether something is written above would have avoided this text too.
- **So the plain count under text and beyond, planned as a secondary measure, misleads in hand 1**: 49 of 156 and 31 of 117. There 54 of the 102 first lines stand more than 2 interlines lower than the line above, and 117 of the 156 letters under text have more than 1.5 interline of room.
- **Beyond the end of the line above, the place is not empty.** There is almost always another line higher up. Of the 285 letters counted there in hands 1 and 2, the next text stands between 1.25 and 2 interlines away for 50, between 2 and 3 for 142 and further for 89. 4 have none. In hand 3: at most 1.25 for 16, then 309, 382, 15 and 1.
- **Other limits** from 1 to 1.5, by 0.1, give the same picture: `p` and `f` are 0 to 11 % of the tall letters under the text and 37 to 47 % beyond its end in hand 1, 0 to 12 % and 30 to 37 % in hand 2, 2 to 10 % and 28 to 34 % in hand 3.
- **`t` avoids close text too, but less.** Among `k` and `t`, close lines of hands 1 and 2: 15 of 86 under the text, 30 of 52 beyond. In all, a third are `t`, as in ordinary lines: within the line, `t` stands more to the free side.
- **The higher the letter, the rarer it is there.** In ordinary lines, for words chosen as in question 5, the box of the word rises 3.4 % [1.5, 5.5], 2.3 % [0.1, 4.9] and 2.9 % [0.9, 4.8] higher with `t` than with `k` in the same line (hands 1, 2 and 3, lines weighing `ab/(a + b)`), and with `p` or `f` 9.2 % [0.1, 15.4], 17.4 % [5.3, 29.0] and 17.8 % [12.9, 26.5].
- **What this does not show.** The rows compare different lines, which may differ in other ways. And a scribe who left a larger gap when a `p` or `f` was going to fall under text would give the same table.

### Room below the line, a control

The next line was not yet written, and a tall letter gains nothing from room there. A surplus below comes from something else, for instance places where the writing is loose on both sides. Both rooms are measured in the same way, for the same letters of the same lines: those that also stand above an ordinary next line, on the same photograph. As in the protocol, each room counts only the lines where it changes. Only lines that are themselves followed by an ordinary line lend, and for the room below, the lending line and the next one must both reach every place compared. The line of the letter loses its word, the neighbouring line its words within 40 pixels, and tails are left out. The last two columns count the tails that come down from above, as in the protocol. Own surplus [margin], draws, lines.

| Letters | Text | Room above | Room below | Above minus below | Room above, tails counted | The same, minus below |
|---|---|---|---|---|---|---|
| `p` and `f`, first lines, hand 1 | ZL | 17.2 [4.6, 32.0], 2.6, 16 | 2.2 [−1.3, 4.3], 91.8, 37 | 15.0 [1.8, 30.1] | 18.7 [5.8, 33.6], 3.1, 15 | 16.5 [2.9, 31.8] |
|  | IT | 17.0 [4.5, 31.9], 2.8, 16 | 2.4 [−1.6, 4.6], 66.3, 37 | 14.6 [2.2, 29.4] | 18.6 [5.7, 33.3], 3.4, 15 | 16.2 [3.2, 31.6] |
| `p` and `f`, first lines, hand 2 | ZL | 9.3 [2.7, 19.2], 3.0, 47 | 1.6 [−1.5, 4.6], 143.3, 57 | 7.7 [−1.5, 19.5] | 9.5 [2.9, 19.2], 5.3, 48 | 7.8 [−1.7, 20.1] |
|  | IT | 9.5 [3.2, 19.3], 2.8, 48 | 1.3 [−1.6, 3.7], 189.1, 58 | 8.2 [−0.3, 19.8] | 9.6 [3.4, 19.2], 4.6, 49 | 8.4 [−0.2, 19.8] |
| `p` and `f`, first lines, hand 3 | ZL | 15.2 [11.1, 19.4], 0.1, 159 | −0.1 [−2.4, 2.0], 561.6, 161 | 15.3 [12.2, 19.1] | 16.0 [12.0, 20.4], 0.1, 161 | 16.1 [12.8, 20.3] |
|  | IT | 15.4 [11.4, 19.6], 0.1, 160 | −0.2 [−2.4, 2.0], 586.0, 162 | 15.6 [12.5, 19.5] | 16.2 [12.3, 20.8], 0.1, 162 | 16.4 [13.0, 20.7] |
| `p` and `f`, ordinary lines, hand 3 | ZL | 4.3 [1.7, 6.6], 7.8, 37 | 7.3 [3.4, 11.4], 0.1, 37 | −3.0 [−7.1, 1.0] | 9.6 [4.1, 13.7], 0.4, 38 | 2.2 [−3.3, 6.8] |
|  | IT | 4.2 [1.8, 6.1], 7.0, 38 | 6.9 [3.1, 10.7], 0.1, 38 | −2.7 [−6.9, 1.7] | 9.1 [4.0, 13.0], 0.2, 39 | 2.2 [−3.5, 7.5] |
| `p` alone, ordinary lines, hand 3 | ZL | 6.4 [2.5, 9.9], 0.8, 28 | 5.8 [3.4, 7.8], 1.9, 29 | 0.6 [−3.8, 4.9] | 11.8 [4.8, 17.6], 0.1, 29 | 5.9 [−0.8, 11.7] |
|  | IT | 6.6 [2.7, 10.1], 0.6, 28 | 5.3 [2.8, 7.5], 3.0, 30 | 1.3 [−3.6, 6.3] | 11.9 [4.9, 17.7], 0.1, 29 | 6.6 [−0.6, 13.0] |

- **First lines.** Below the line, the surplus is close to 0 in the three hands, and none would pass the rule of question 1. The difference is clear in hands 1 and 3. In hand 2 its margin still includes 0.
- **Ordinary lines of hand 3.** There is about as much surplus below as above, and by the rule of question 2 the room below says "yes" too. With tails counted, as in question 2, the surplus above is 9.6 [4.1, 13.7] on these lines, 2.2 [−3.3, 6.8] more than below. The "yes" of question 2 is therefore not enough to show that `p` and `f` seek room above. This control does not refute it either: the surplus below could partly be an echo of the one above. The correlation of the two rooms from one tall letter of a line to another (−0.18) does not tell, because both are measured from that line: an error in its height raises one room and lowers the other.

### One line, one page or one sheet fewer

They leave the sum but can still lend.

- **Hand 1.** 10 of the 15 lines are above 0 and 5 below. The answer becomes "undecided" without f20r line 5 (15.9 [0.4, 31.5], 43.5 draws with the same sheet) or without f23r line 4 (13.7 [1.8, 25.2], 72.9 draws). Each is the only line of its page. The other 13 leave the answer as it is.
- **Hand 2.** 30 of the 49 lines are above 0 and 19 below. None of them changes the answer alone. One page of 29 does, f82v with three lines: 5.7 [1.8, 10.0], 64.9 draws. So does its sheet, f77 and f82.

### Other ways of counting

**Question 2, hand 3** (own surplus [margin], draws, lines).

| | ZL | IT |
|---|---|---|
| `p` alone (53 letters compared) | 14.0 [6.6, 22.4], 0.1, 43 | 13.9 [6.6, 22.3], 0.1, 43 |
| `f` alone (17 and 18 letters) | −1.3 [−9.6, 7.3], 612.3, 17 | −1.3 [−8.9, 6.9], 605.9, 18 |
| `p` and `f`, tails left out | 6.8 [3.5, 11.3], 0.3, 55 | 6.8 [3.7, 10.8], 0.8, 56 |
| `p` alone, tails left out | 10.2 [6.1, 15.6], 0.1, 43 | 10.3 [6.2, 15.6], 0.1, 43 |

**Question 3, hand 3, other classes of room** (upper bounds; places beyond the last one are not compared).

| Classes | ZL | IT | Answer |
|---|---|---|---|
| 0.85, 1, 1.2, 1.5 (protocol) | 2.56 [1.36, 4.63] | 2.51 [1.30, 4.49] | could be enough |
| 0.8 to 1.5, by 0.1 | 1.92 [0.89, 5.85] | 1.84 [0.86, 5.22] | undecided |
| 0.75 to 1.5, by 0.15 | 2.34 [1.08, 5.98] | 2.26 [1.05, 5.77] | undecided |
| 0.75 to 1.5, by 0.25 | 2.70 [1.44, 5.18] | 2.65 [1.40, 5.00] | undecided |
| 0.9, 1.2, 1.5 | 2.60 [1.37, 4.70] | 2.53 [1.31, 4.55] | could be enough |
| 1, 1.5 | 4.20 [2.33, 7.20] | 4.08 [2.28, 6.93] | undecided |
| 0.85, 1, 1.2, 1.4 | 2.73 [1.43, 4.31] | 2.65 [1.38, 4.15] | could be enough |
| 0.85, 1, 1.2, 1.5, 1.7 | 1.46 [0.86, 5.20] | 1.44 [0.85, 5.11] | undecided |

"Not enough" never comes out.

**Question 4 (a), hands 1 and 2** (own surplus [margin], draws, lines, ZL).

| | Hands 1 and 2 |
|---|---|
| As in the protocol | 5.3 [2.1, 9.7], 8.4, 93 |
| `p`, `f` before `ch` or `sh` against all other words | 8.0 [3.5, 15.0], 2.5, 66 |
| `k`, `t` before `ch` or `sh` against all other words | 0.2 [−6.3, 6.4], 476.6, 57 |
| All words with `ch` or `sh` against the others | −1.4 [−5.4, 2.8], 811.3, 125 |
| Words on the map only | 1.8 [−2.7, 7.3], 255.3, 69 |
| Same sheet as lender | 3.4 [0.0, 7.4], 35.3, 88 |
| Under text only | −1.8 [−5.1, 1.2], 838.1, 66 |

The surplus comes from the words where `p` or `f` stands before `ch` or `sh`. Those with `k` or `t` there show none. This "yes" is weak evidence.

**Roomy places in ordinary lines.** Tall letters under the text of the line just above, with more than 1.5 interline of room. *Expected*: as many `p` and `f` as in the first lines of the same hand at equal measured room, by steps of 0.1. *Simulated*: how many the scribes of the calibration would write there, on average and in the middle 95 trials of 100, if they followed room alone, or room from a threshold.

| Under text, more than 1.5 interline of room | Text | `p` or `f` | Expected | Room alone, simulated | Threshold, simulated |
|---|---|---:|---:|---|---|
| Hand 1 | ZL | 0 of 5 | 2.3 | 0.6 [0, 2] | 1.1 [0, 3] |
|  | IT | 0 of 6 | 2.4 |  |  |
| Hand 2 | ZL | 2 of 33 | 12.5 | 3.1 [1, 6] | 5.5 [2, 10] |
|  | IT | 2 of 34 | 13.2 |  |  |
| Hand 3 | ZL | 4 of 11 | 2.9 | 1.0 [0, 4] | 2.6 [0, 6] |
|  | IT | 4 of 11 | 2.8 |  |  |

- **These counts do not show that room is not enough in hands 1 and 2.** In ordinary lines, a large measured room is often an error. A scribe who follows room alone would leave almost as few `p` and `f` there. For the same reason the table of rooms above must not be read by itself: beyond 1.5, `p` and `f` are 4 of 81 tall letters in the ordinary lines of these hands, and 191 of 537 in their first lines. That table also counts places without text just above, 27 more letters in hand 1 and 16 in hand 2, with one `p` or `f` each.
- **Seven of these 81 letters can be seen on photographs already in this repository, and none has the room that the map gives.** A painted leaf hangs just above f49v line 24. Painted roots reach f102v2 lines 19 and 20. Words that the map lacks stand above f23r line 10. Text is close above f49v lines 26 and 32 and f75v line 10. The look was not blind. The other 74 were not checked.

### The sharp stop

Paragraphs whose first two lines follow each other: 217, 141 and 291 (hands 1, 2 and 3). The first word of each line is left out. *Equal rank*: words of the same number, counted from the start of the paragraph, that are still on the first line in one paragraph and already on the second in another. A rank counts if each sort has at least 5 words there. Its weight is the smaller of the two numbers. *Top of pages*: the paragraph opens with the first `P0` line of its page (112, 44 and 31). Margins come from sheets.

| Words with `p`, `f`, `cph` or `cfh`, % | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| last two words of the first line | ZL | 19.3 [14.9, 23.7] | 20.2 [13.2, 28.1] | 22.3 [16.5, 28.5] |
|  | IT | 16.6 [12.3, 20.7] | 21.6 [14.6, 29.2] | 20.3 [14.4, 27.3] |
| words 2 and 3 of the next line | ZL | 1.2 [0.2, 2.1] | 1.4 [0.0, 2.8] | 0.5 [0.0, 1.0] |
|  | IT | 1.4 [0.5, 2.5] | 1.1 [0.0, 2.6] | 0.7 [0.0, 1.4] |
| equal rank, first line | ZL | 15.1 [11.7, 19.5] | 18.5 [12.3, 24.4] | 17.6 [10.3, 24.2] |
|  | IT | 14.5 [11.2, 18.4] | 17.2 [10.7, 23.1] | 15.6 [9.1, 23.1] |
| equal rank, next line | ZL | 0.8 [0.1, 1.5] | 0.6 [0.0, 1.8] | 0.9 [0.1, 1.5] |
|  | IT | 1.3 [0.4, 2.4] | 0.8 [0.0, 2.9] | 0.8 [0.3, 1.2] |
| last two words of the first line, top of pages | ZL | 22.0 [15.3, 28.6] | 25.0 [16.7, 33.3] | 14.5 [4.8, 28.3] |
|  | IT | 19.2 [13.4, 25.4] | 27.3 [18.2, 35.9] | 16.1 [5.9, 30.4] |
| words 2 and 3 of the next line, top of pages | ZL | 1.3 [0.0, 3.0] | 0.0 [0.0, 0.0] | 1.6 [0.0, 5.2] |
|  | IT | 1.8 [0.4, 3.6] | 0.0 [0.0, 0.0] | 1.6 [0.0, 5.2] |
| equal rank, first line, top of pages | ZL | 14.9 [9.8, 22.5] | 21.7 [11.1, 31.4] | 0.0 [0.0, 1.9] |
|  | IT | 16.1 [10.3, 22.1] | 21.6 [11.1, 30.6] | 0.0 [0.0, 5.2] |
| equal rank, next line, top of pages | ZL | 1.2 [0.0, 2.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
|  | IT | 2.6 [0.5, 4.8] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

- **With `p` and `f` alone**, the last two words of the first line have them in 12.3, 18.1 and 20.8 % of the cases, and words 2 and 3 of the next line in 0.0, 1.4 and 0.3 %.
- **Not the progress of the paragraph.** At equal rank, `p` and `f` depend on the line where the word stands.
- **Not the choice of the transcribers**, who decide where a paragraph starts, sometimes from these very letters. At the top of a page there is nothing to decide, and the stop is there too. In hand 3 the 31 top paragraphs have too few ranks in common to be compared at equal rank.
- **The first line is cut by the margin, not by the text.** It ends where the second one does. This is measured where a third line continues the paragraph and the first two stand on one photograph (209, 131 and 234 cases), in signs of 37, 32 and 31 pixels. The median difference is 0.0, 0.3 and 0.1 sign, and 59, 49 and 68 % of the differences are at most one sign.
- **What follows.** A text fixed beforehand and copied letter for letter with other line ends would not show this. These letters were chosen by someone who knew on which line they fell: the scribe, or the author of a model copied line for line. Whether the words have a meaning is another matter.

### Tails

`t` and `cth` have a loop on the left. `k` and `ckh` have a plain leg there. In ordinary lines, under text, first word left out: how often does the tail of a `q`, `y`, `m`, `g` or `j` of the line above come down on the left half of the letter, from 35 pixels left of its middle to 5 right of it? The index compares with all other letters of the same line: 100 means as often as they. A line with `a` letters studied and `b` others weighs `ab/(a + b)`, and margins come from sheets. Signs stand at even steps inside their word, whether the map places it or not. The control zone lies 40 to 80 pixels to the right.

| Tail over the left half, 100 = other letters of the line | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| `t` | ZL | 56 [39, 71], 869 letters | 50 [38, 63], 980 letters | 59 [47, 79], 1,163 letters |
|  | IT | 55 [38, 70], 872 letters | 48 [35, 60], 979 letters | 58 [44, 78], 1,170 letters |
| `cth` | ZL | 48 [31, 66], 441 letters | 38 [18, 68], 141 letters | 52 [27, 94], 98 letters |
|  | IT | 50 [33, 69], 449 letters | 37 [17, 68], 146 letters | 60 [28, 113], 98 letters |
| `k` | ZL | 95 [79, 112], 1,502 letters | 84 [74, 93], 2,296 letters | 98 [89, 113], 2,506 letters |
|  | IT | 96 [79, 113], 1,509 letters | 85 [74, 94], 2,314 letters | 99 [90, 114], 2,512 letters |
| `ckh` | ZL | 81 [52, 108], 245 letters | 94 [79, 118], 251 letters | 75 [54, 114], 186 letters |
|  | IT | 73 [45, 99], 255 letters | 97 [80, 121], 250 letters | 73 [52, 109], 191 letters |
| `t`, control zone further right | ZL | 92 [72, 114] | 95 [87, 104] | 104 [89, 119] |
| `k`, control zone further right | ZL | 112 [96, 127] | 95 [85, 103] | 90 [84, 94] |

- **`t` and `cth` are about half as often under a tail as the other letters, `k` and `ckh` nearly as often.** With the words on the map only, `t` gives 55, 48 and 59.
- **`k` and `t` together** give 80 [68, 91], 73 [65, 81] and 85 [79, 100]. If `k` were simply written, or read, in place of `t`, this would stay at 100.
- **Same word with `k` or with `t`**, such as `okaiin` and `otaiin`: 479 pairs, each within one hand and weighing `ab/(a + b)`, 2,199 words with `t`, 4,204 with `k`. A tail comes down on the left half of 7.6 % of the `t` and of 13.5 % of the `k` (difference −5.9 [−7.6, −4.2]). From 35 to 75 pixels to the left, then from 75 to 115, tails are more frequent with `t` (+3.6 [2.1, 5.5] and +3.0 [1.0, 5.1]). Perhaps the word was moved, rather than changed.
- **On photographs already in this repository**, eight `k` of hand 1 that computed positions put under a tail all have a plain left leg: f1v.4 `chokeo`, f2r.12 `okol` (first word, not in the count), f4r.4 `okaiin`, f7r.4 `kchos`, f7r.8 `keey`, f7r.9 `kchod`, f9v.10 `kyty`, f49v.50 `chokeeoky`. In f1v.4, f2r.12 and f49v.50 the tail really falls over the letter before, in f7r.8 over the right loop. The look was not blind.
- **Hands 4 and 5 are kept for a test.** Only their lines and tall letters were counted, without looking at tails: 22 and 76 ordinary lines, on two sheets each. This may be too little to decide.
- **Earlier work.** Three web searches found no such measure. Related pages were seen only as extracts from a search engine: [posts by Jorge Stolfi](https://www.ic.unicamp.br/~stolfi/voynich/Notes/075/report/posts.txt), two threads on voynich.ninja ([3178](https://www.voynich.ninja/printthread.php?tid=3178), [5943](https://www.voynich.ninja/printthread.php?tid=5943)) and a [paper of 2022](https://ceur-ws.org/Vol-3313/paper13.pdf).

## Reproduce

Python 3.9 or later, standard library only, no network. Run from the repository root. The first command takes about a minute and a half, the others about one or less.

```sh
python3 -B research/2026-12-24-place-au-dessus/dessus.py etalonner --verifier
python3 -B research/2026-12-24-place-au-dessus/dessus.py mesurer --verifier
python3 -B research/2026-12-24-place-au-dessus/recompte.py
python3 -B research/2026-12-24-place-au-dessus/apres_coup.py --verifier
```

`dessus.py` draws with `random.Random(20261224 + hand)` for each hand and `random.Random(20261224)` for the control, question 4 and the leans, sheets being sorted by name. `recompte.py` was written from this page alone by another instance of Claude, which had not seen `dessus.py`. Three of its limits and its rule for an answer that falls at a limit were then brought in line with the final page by the author of `dessus.py`. It draws lots with another seed and compares all its values with `RESULTAT.json`, which gives surpluses with one decimal and *times more* with two. Counts must be equal, and values within 0.1 (0.01 for *times more*). Bounds of margins must agree within 0.5 for a surplus or a lean, 1 for a height and 5 % for *times more*, and draws within 5 per 1,000. Where chance alone can move them further from one seed to another, four standard deviations of the difference between two runs are allowed, taken for a bound on its rank among the sorted values. Every answer must be the same. If one differs only because a bound or a number of draws falls on either side of a limit within these tolerances, the answer of `dessus.py` is kept and the report says so.

## Credits

Positions: Ryan Allen and named contributors, CC BY 4.0. Transliterations: ZL by René Zandbergen and Gabriel Landini, IT by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). Protocol, programs, computation and texts: Claude (Anthropic), an AI assistant. No human has reviewed them.
