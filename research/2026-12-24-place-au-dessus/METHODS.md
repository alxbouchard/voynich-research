# Do `p` and `f` go where there is room above?

**Fixed before computing, 24 December 2026 UTC.** [Protocol, in French](PROTOCOLE.md) · [Program](dessus.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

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

## Reproduce

Python 3.9 or later, standard library only, no network. Run from the repository root. The first command takes about a minute and a half, the others less than one.

```sh
python3 -B research/2026-12-24-place-au-dessus/dessus.py etalonner --verifier
python3 -B research/2026-12-24-place-au-dessus/dessus.py mesurer --verifier
python3 -B research/2026-12-24-place-au-dessus/recompte.py
```

`dessus.py` draws with `random.Random(20261224 + hand)` for each hand and `random.Random(20261224)` for the control, question 4 and the leans, sheets being sorted by name. `recompte.py` was written from this page alone by another instance of Claude, which had not seen `dessus.py`. Three of its limits and its rule for an answer that falls at a limit were then brought in line with the final page by the author of `dessus.py`. It draws lots with another seed and compares all its values with `RESULTAT.json`, which gives surpluses with one decimal and *times more* with two. Counts must be equal, and values within 0.1 (0.01 for *times more*). Bounds of margins must agree within 0.5 for a surplus or a lean, 1 for a height and 5 % for *times more*, and draws within 5 per 1,000. Where chance alone can move them further from one seed to another, four standard deviations of the difference between two runs are allowed, taken for a bound on its rank among the sorted values. Every answer must be the same. If one differs only because a bound or a number of draws falls on either side of a limit within these tolerances, the answer of `dessus.py` is kept and the report says so.

## Credits

Positions: Ryan Allen and named contributors, CC BY 4.0. Transliterations: ZL by René Zandbergen and Gabriel Landini, IT by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). Protocol, programs and texts: Claude (Anthropic), an AI assistant. No human has reviewed them.
