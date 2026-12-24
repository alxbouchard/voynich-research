# `m` or `g` at the end of the line: did the place change the ending, or the word?

**Fixed before computing, 24 December 2026 UTC.** [Protocol, in French](PROTOCOLE.md) · [Program](fin.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

## Question

`m` or `g` ends 14, 16 and 30 % of the lines of hands 1, 2 and 3 that are followed by another line of the same paragraph, but only 1.7, 0.5 and 0.8 % of the words inside lines (rule 5, counted in ZL by [study 163](../2026-12-22-regles-des-scribes/METHODS.md), with its own definitions; among the inner words defined below: 1.9, 0.5 and 1.0 %). Did the end of the line act on the ending of the word only, or on the choice of the word?

1. **Is the word in its place?** In this manuscript, the first sign of a word follows the ending of the word before it (rule 2) and the habits of the page. If the place only touched the ending of the word, its beginning should still follow both, as it does inside the lines. If the scribe took a ready-made word to finish the line, without regard to its place, it should not.
2. **What stands before `am`?** The beginning of a word in `ar`, `al` or `ain` (`okar`, `okam`), a word in `y` without its `y` (`chedy`, `chedam`), a whole word (`chol`, `cholam`), or something else?

The first question is new. The second one is a recount with a fixed rule: an earlier trial has looked at it, without a clear answer (see *What was known*).

These two questions replace the test that the rules page had announced: take the ending off, and see whether what is left looks more like the inner words in `m` or `g`, or like all the others. It cannot answer. The inner words in `am`, without `am`, look like words in `ar`, `al` or `ain` without their ending (see *Witness*). Both explanations predict the same thing.

## Reading

`fin.py` reads the text with `regles.py`, the reader of study 163. In full, so that it can be written again:

- **Files.** ZL is `voynich_20261028/data/ZL3b-n.txt` and IT is `voynich_20261028/data/IT2a-n.txt`. The [calibration file](ETALONNAGE.json) gives their SHA-256.
- **Pages.** A line such as `<f1r>  <! $Q=A $P=A $F=a $B=1 … $H=1 …>` opens a page. The *folded sheet* is the value of `$Q` followed by the value of `$B`, or by the page name if there is no `$B`. The hand is the value of `$H` (numbering of Lisa Fagin Davis). A tag `<@H=x>` inside a text line sets the hand from that line on, until the next page.
- **Lines.** A text line is `<page.number,PTT>  text`, where `P` is one character and `TT` two. Only `TT` equal to `P0` is kept. `<%>` marks the first line of a paragraph, `<$>` the last one.
- **Cleaning,** in this order. `<->` and `<~>` become `|`, a drawing. Every other `<…>` is removed. `[a:b]` becomes `a`, what stands before the first colon. `@123;` becomes `*`. Braces, apostrophes and white space are removed.
- **Words.** The text is cut at `.`, at `,` (a doubtful space) and at `|`. Empty pieces are dropped, and so are those without any sign (see below). Between two pieces that are kept, the strongest separator met is kept, in the order `.` < `,` < `|`. Separators before the first piece or after the last one are ignored.
- **Signs.** `cth`, `ckh`, `cph`, `cfh`, `ch` and `sh` are one sign each, read from left to right, longest first. So is any other letter from `a` to `z`, `*` and `?`. Anything else is ignored.

A word is *usable* if it has at least two signs and neither `*` nor `?`.

An **ordinary line** is by hand 1, 2 or 3, has at least three words, does not carry `<%>`, and has a place marker `P` other than `=`. It is **followed** if it does not carry `<$>` and if the next text line of the file, whatever its type `TT`, is on the same page, has the type `P0`, the next number, the same hand, the marker `+` or `*`, and no `<%>`. (A text line with no word left after cleaning counts as a next line that does not fit.)

Everything below is done separately for each hand and each transcription, on its ordinary lines only: "the words of a page" are those of this hand on this page. Words are always counted with their repeats.

- **Inner words** are the usable words that are neither the first nor the last of their line and have no drawing on either side. They stand for ordinary words.
- **Last words** are those of the lines that are followed, when they are usable, when no drawing stands right before them, and when the last sign of the word before them is neither `*` nor `?`. (The word before may have a single sign.)

The last words are cut in two groups: those that end with `m` or `g`, and the others.

## Question 1: is the word in its place?

**How much more a first sign is expected here.** Take a place on the folded sheet `f` and a first sign `b`. Among the inner words of the hand on its *other* sheets, let `N` be their number, `N_b` the number that begin with `b`, and `q_b = (N_b + 0.5) / (N + 0.5 K)`, where `K` is the number of different first signs among all the inner words of the hand. Two clues give a ratio `a`, 1 meaning "as elsewhere":

- **the word before** (*mot d'avant*). `e` is the last sign of the word that precedes the place. Among the inner words of the other sheets that come after a word ending in `e`, let `n` be their number and `n_b` those that begin with `b`. Then `a = (n_b / q_b + 20) / (n + 20)`;
- **the page** (*page*). First the sheet: among the inner words of the same sheet, except those of the same line, `F` in number, `F_b` begin with `b`, and `s = (F_b / q_b + 100) / (F + 100)`. Then the page: among the inner words of the same page, except those of the same line, `P` in number, `P_b` begin with `b`, and `a = (P_b / q_b + 50 s) / (P + 50)`.

The **note** is `a / (a + 1) − 1/2`: 0 if the sign is expected as elsewhere, up to 1/2 if it is expected much more, down to −1/2 if it is never expected.

**Seen and expected.** Take a group of `n` last words. Word `i` begins with `b_i` and stands at place `i`. Then

- `seen = Σ_i [ note_i(b_i) − mean over j of note_j(b_i) ]`: do the words stand where their first sign is expected, rather than at the places of the other words of the group?
- `expected = Σ_j Σ_b p_j(b) [ note_j(b) − mean over the places of note(b) ]`: the same sum if the first sign at each place `j` had been drawn from the habits, among the first signs of the group.

Here `p_j(b) = v_b a_j(b) / Σ_c v_c a_j(c)`, where `b` and `c` run over the first signs seen in the group. The weights `v` are those for which every sign is foreseen as many times as it is seen: `Σ_j p_j(b) = m_b`, the number of words of the group that begin with `b`. To find them, start from `v_b = m_b / n` and repeat `v_b ← m_b / Σ_j [ a_j(b) / Σ_c v_c a_j(c) ]` until no weight moves by more than `1e-10` of its value.

In both sums, the means run over the `n` places of the group. The first signs of the group are taken as they are: a group with many words in `o` is neither favoured nor penalised for it. If all its words begin with the same sign, both sums are 0, and there is nothing to compare. For groups of the size of ours, `expected` comes within about 1 % of the mean of `seen` when the words of the group are dealt among its places, each deal having a chance proportional to the product of its `a` (checked on simulated books, by random exchanges). For small groups it is a little too low: a true part of 100 would read 101 to 104 with 50 words, and 103 to 111 with 20.

**The part of the link** (*part du lien*). Inner words themselves do not keep the whole of the link that the habits foresee. Let `R = seen / expected` for all the inner words of the hand that come after a word with a readable last sign. In ZL, it is 90/98/97 % for the word before, and 78/78/72 % for the page, hands 1/2/3. The part of a group of last words is

`part = 100 × Σ seen / Σ (expected × R)`

where the sums run over the hands of the question: one hand, or hands 1, 2 and 3 together. 100 means "tied to its place like the inner words", 0 means "not tied at all". It is computed for the last words in `m` or `g`, which get the answer, and for the other last words.

If the denominator of a part is not above `1e-9`, the part is infinite, and the answer is *undecided*. (`R` itself is always a finite number here.)

## Question 2: what stands before `am`?

An **ending in `a`** is `a`, then any number of `i`, then `r`, `l`, `n` or `m` at the end of the word. Take the last words whose ending is `a`, `i`…, `m` (`am`, but also the rare `aim`, `aiim`). What precedes this ending is the **beginning** `x`, which may be empty (`am` alone).

Six lists are learned on the inner words of the hand that do not end with `m` or `g`:

1. *r, l or n*: what precedes the ending, for the words in `a`, `i`…, `r`, `l` or `n` (nothing, for the words `ar`, `al`…: these empty beginnings count too, here and in list 5);
2. *y*: the words in `y`, without their `y`;
3. *whole word*: all these words, whole;
4. *whole word and `d`*: the same, followed by `d`;
5. *without its ending*: all these words, each without its ending. From a word that ends in `a` or `o`, then any number of `i`, then `r`, `l` or `n`, all this is taken away. From a word in `y`, the `y` is taken away, and the `d` before it if there is one. From a word in `o`, `s` or `d`, this sign is taken away. From any other word, nothing. Then all the `e` that are left at the end are taken away;
6. *cut anywhere*: every beginning of every such word, from one sign up to all its signs but the last.

For a last word on the sheet `f`, each list gives a probability from the *other* sheets:

`P(x) = (c(x) + 200 Q(x)) / (N + 200)`

`c(x)` is the number of times `x` stands in the list, `N` the size of the list, both on the other sheets. `Q(x)` is the probability of its chain of signs. Write `x` between a start mark and an end mark. Then `Q(x)` is the product, over its successive pairs `(u, v)`, of `(C(u, v) + 0.1) / (C(u) + 0.1 K)`. `C(u, v)` counts the pair in the list and `C(u)` counts `u` as the first member of a pair, on the other sheets. `K` is the number of different second members seen in the list, all sheets included, the end mark being one of them, plus one. For list 4, `P(x)` is the probability that list 3 gives to `x` without its last sign, if `x` ends with `d` and has more than two signs. Otherwise it is `1e-12`.

The six shares, positive or zero, with sum 1, are those of the mixture that makes the beginnings of all these last words most likely. Any exact method will do: the logarithm of this probability is a concave function of the shares, and the best mixture is unique unless the beginnings are very few. `fin.py` uses an interior-point method and stops at a gap of `1e-10`. The six shares make four parts, in % of the last words in `am`: *r, l ou n* (1), *y* (2), *mot entier* (3 and 4), *autre* (5 and 6).

## Margin

Leave out one folded sheet at a time, among those of the hand that hold at least one word of the group: the last words in `m` or `g`, the other last words, or, for question 2, the last words in `am`. Its places are withdrawn from the sums and from the means, and the part is computed again. So is `R`, without the inner words of this sheet. The habits, the chances `p` and the lists are not learned again: a sheet that is left out still helps to know the ordinary words of the others. With `g` such sheets in a hand and `m` the mean of the `g` results, the variance is `(g − 1)/g × Σ (result − m)²`. For the three hands together, one sheet of one hand is left out each time, and the three variances are added. (A sheet shared by two hands counts once for each.) The margin is the value ± `t √variance`, where `t` is the 97.5 % point of Student's law with as many degrees of freedom as there are such sheets, minus one per hand. It comes from `z + (z³ + z)/4n + (5z⁵ + 16z³ + 3z)/96n² + (3z⁷ + 19z⁵ + 17z³ − 15z)/384n³`, with `z = 1.959964` and `n` degrees of freedom. If a hand has fewer than two such sheets (or none, even when the three hands are put together), or if one of the results is not a finite number, the margin is infinite, and only the value is kept. For question 2, the parts are then not computed at all, and count as infinite.

A part that stays at 0 whichever sheet is left out gets the margin `[0, 0, 0]`. This way of measuring then sees no spread. It does not mean that the part is surely null.

Nothing is drawn at random, so another program must find the same figures.

## Decision

**Question 1**, for each clue, in each hand, then for the three hands together. For the words in `m` or `g`, take the lowest bottom and the highest top of the margins in ZL and IT, before any rounding.

| Answer | Condition |
|---|---|
| *à sa place*, "in its place" | the bottom is above 50 |
| *pas à sa place*, "not in its place" | the top is under 50, and the part of the other last words is above 50 in ZL and in IT (the values, not the margins; an infinite part does not count) |
| *indécis*, "undecided" | anything else |

The second condition for *not in its place* covers a case that a reviewer raised. If the other last words had left their places too, the whole end of the line would depart from the habits, not the words in `m` or `g` alone. The answer would be *undecided*, and the report would say why.

**Question 2**, for each of the four parts, in each hand.

| Answer | Condition |
|---|---|
| *surtout*, "mostly" | the bottom is above 50 |
| *oui*, "yes" | the bottom is above 100/3 |
| *non*, "no" | the top is under 100/3 |
| *indécis*, "undecided" | anything else |

**One check** can only withdraw an answer, and only if a clear answer turns into its contrary. It never did so in the simulated books. In ZL, everything is repeated without the words that touch a doubtful space (*espaces sûrs*): the inner words with a doubtful space on either side, and the last words with a doubtful space right before them. The lines do not change: these words still count towards the three words of a line, and still serve as the word before. IT marks no doubtful space, so it has nothing to check. This reading gives its own answers, by the same rules and in ZL alone. If it says the contrary (*not in its place* against *in its place*; *no* against *yes* or *mostly*; or the reverse), the answer becomes *undecided*.

**Reading the two clues together**, for the three hands together, then for each hand:

| Word before | Page | Name | What it means |
|---|---|---|---|
| in its place | in its place | *mot à sa place* | the beginning is the one expected here. Either the place touched only the ending, or a word in `m` or `g` was wanted there. A word taken without regard to its place is ruled out for more than half of the link |
| in its place, with a margin entirely above 100 in ZL and in IT | in its place, with a margin entirely above 100 in ZL and in IT | *mot choisi pour sa place* | these words suit their place even better than the inner words do, and the other last words do not (see below). This points to words chosen for their place, more than to changed endings |
| in its place | not | *mot accordé à son voisin* | a word chosen to suit its neighbour, not the page |
| not | in its place | *mot de la page* | a word of the page, set there without regard to its neighbour, or against it if that part is entirely under 0 |
| not | not | *mot pris* | these words do not follow the habits of the others. A word taken to finish the line, without regard to its place, becomes the simplest explanation. A new word, or an expected word whose beginning changed too, would read the same |
| not, with a margin entirely under 0 in ZL and in IT | not | *mot à part* | these words go against the habits of the others: they follow a rule of their own |
| one of them undecided | | *indécis* | at least two of these lines remain possible, and the report will say which |

*Mot choisi pour sa place* has one more condition. If the four margins of the *other* last words are all entirely above 100 too (word before and page, ZL and IT, for the hand or hands being read), the whole end of the line suits its place better than the inside, and the reading is only *mot à sa place*. A reviewer found this case, with 20 simulated books of each kind. The last words were the best placed of three ordinary words, always or one time in two, and `r`, `l` or `n` was then replaced in some of them. Without this condition, these changed endings read *mot choisi pour sa place* 11 to 20 times in 20. With it, they never do. It changes no figure below.

The main answers are those of the three hands together. The hands taken one by one come second: the simulated books below show that each of them often stays undecided. If a hand alone gets the answer contrary to the common one, clue by clue, the common answer does not hold for that hand (`fin.py` lists the numbers of these hands). If a hand alone stays undecided, the common answer says nothing about it: with the word before, hand 1 weighs less than one quarter in it, and hand 3 about one half. With the page, each hand weighs about one third (in the simulated books).

## Figures without an answer

They are descriptions, not tests.

- **One sheet less.** For each answer, the sheets that change it when they are taken out altogether: the whole calculation is done again without any word of this sheet, whatever the hand, in the two transcriptions and in the check.
- **First signs in `q`.** Rule 2 at its simplest: after a word in `y`, the next one often begins with `q`. Among the inner words, the last words in `m` or `g`, and the other last words: how many begin with `q` after a word in `y`, and how many after any other readable ending. There is no model here, only counts.
- **By kind of word.** The part of the link for the last words in `am`, for the other words in `m`, and for the words in `g`, the three hands together. Each kind is taken as a group of its own. `am` has the meaning of question 2, with the rare `aim` and `aiim`.
- **Rare first signs.** The share of the words whose first sign opens less than 5 % of the inner words of the hand: inner words, last words in `m` or `g`, other last words. Such words keep less of the link that is foreseen, even inside the lines: 75/95/74 % of it for the word before, 58/70/49 % for the page (ZL, hands 1/2/3), to be compared with `R` above. A group with many of them would read too low. Signs that are almost absent, those that open fewer than 10 inner words of the hand, or none, weigh much more. They open 0.2 to 0.5 % of the inner words. In a reviewer's simulated books, where only the ending changed, the two clues together said *mot à sa place* 17 times in 20 with 2 % of such words, 11 times with 5 %, and never with 10 % (*undecided* 19 times). In the results, each group has two figures: its share of rare first signs, in %, then the number of its words that begin with an almost absent sign. (These ratios are `seen / expected`, computed on the inner words with a rare first sign taken as a group. As for `R`, the last sign of the word before must be readable. The shares and the threshold count all the inner words. The results give both ratios for each hand and each transcription.)
- **Endings by place.** The share of each ending among the usable words of the ordinary lines (no drawing right before them, readable last sign in the word before), according to their place: inside the line (from the second word to the third from the end), second to last, last of a line that is followed, last of a line that carries `<$>`. The endings are `a`, any number of `i`, then `n` (*ain, an*), `r` (*ar*), `l` (*al*) or `m` (*am*); the same after `o` with `r`, `l` or `n` (*or, ol, on*); `y`; any other `m` or `g`; all the rest. The endings already change before the end of the line. In the three hands, second to last words end more often in `ain` or `ar`, and less often in `or` or `ol`, than those before them. So the inside of the line is not a neutral reference, and no answer is drawn from this table.
- **The twelve most frequent last words** in `m` or `g` of each hand in ZL (ties in the order of their signs, compared one by one), with how often they stand at the end (among the last words) and inside (among the inner words). For those in `a` or `o`, any number of `i`, then `m`, three more counts of inner words: those with the same beginning and the same vowel, then any number of `i` and `r`, `l` or `n`; those with the same beginning, then `y`; the same beginning alone.

In the results, a figure with a margin is written `[value, bottom, top]`, with one decimal, and `null` stands for infinity. They also give, for each hand and each transcription, the number of lines that are followed, of their sheets and pages, of inner words (and of those in `m` or `g`), and of last words measured (all, in `m` or `g`, in `am`).

## Can it answer? Simulated scribes

`fin.py etalonner` writes books in which the gesture of the scribe is known, and passes them through the whole measure. It uses no real last word: once they are all replaced by others, it writes the same file, apart from the fingerprints of the two transcriptions (checked).

- **Places.** In each line that is followed, one inner word drawn at random plays the last word. It stands at its real place, after its real neighbour, on its real page. These words no longer count among the inner words. A line is left out if the two transcriptions do not both read it as followed, or share no inner word outside `m` and `g` (49 lines of 2,361).
- **How many.** The number of words in `m` or `g` equals the share published by study 163 for this hand (ZL): 128, 121 and 180 in a book of hand 1, 2 and 3. Some gestures give fewer, because too few of the drawn words fit them: on average 128/101/59 for `ol` and `or` (128/62/46 without the bare words), 52/121/109 for `dy`, 1/121/85 for `edy` (hence the dashes for hand 1), 94/121/141 for words in `o` only (122/121/180 when they are seven in ten). Seven in ten end with `am`, the others with `om`. This is close to the published counts of line ends once `g` is counted: about 71 % in ZL, 68 % in IT ([issue 14](https://github.com/alxbouchard/voynich-research/issues/14#issuecomment-7833694828), [issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869559909)). The words of a stock keep their own ending, and `ol` or `or` always gives `am`.
- **Two transcriptions.** Inner words of ZL and IT are matched line by line (Python's `difflib`, the last words being hidden). The gesture is applied to each reading of the word, so their disagreements are carried over.
- **Gestures.** The first group touches only the ending of the word that was due: `r`, `l` or `n`, with any `i` before it, replaced by `m` (`daiin`, `dam`); `y` replaced by `am`; `am` or `dam` put after the whole word; `am` put after the word without its ending, or cut anywhere. The second group takes another word: any inner word in `m` or `g` (the *stock*); one from the same sheet, on the sheets that hold one; one of the five most frequent words in `am`; one single word of the stock for the whole page; a word drawn from the same page, or among those that follow the same ending, `r`, `l` or `n` being replaced; a new word made sign by sign. Some gestures were written to deceive the test. A scribe who changes no ending keeps, among three words of the stock, the one whose first sign is the most expected there, by the two clues. Another one writes `am` after a word in `y`, and `dam` after any other. Another one touches both ends of the word: `d`, `y` or `s` is put before it (as rule 4 has it at the start of the line), and `r`, `l` or `n` is replaced. Then mixtures, words that mostly or always begin with `o`, traps for question 2 (`ol`, `or`, `dy`, `edy` replaced by `am`), and gestures made mostly in short words, on some pages, or after a word in `y`. Last, two kinds of books where not everything is done the same way: one hand takes words from the stock while the two others replace `r`, `l` or `n`; or half of the *other* last words, those that end neither in `m` nor in `g`, are replaced by inner words drawn at random.

Each case has 40 books per hand (seed 20261225). The figures of the two tables are in [ETALONNAGE.json](ETALONNAGE.json). The numbers of words given above, and the weights of the hands, come from the same books but are not written there.

**Question 1.** Middle readings in ZL, hands 1/2/3, then the three hands together in bold, and the answers given, in % of the books. The last column is the reading of the two clues together.

| Gesture | Word before: part | in its place · not | Page: part | in its place · not | Both clues, the three hands |
|---|---|---|---|---|---|
| `r`, `l` or `n` replaced (`okar`, `okam`) | 102/98/100; **98** | 32/80/90; **100** · 0/0/0; **0** | 120/110/99; **106** | 55/58/25; **100** · 0/0/0; **0** | *mot à sa place* **100** |
| `y` replaced (`chedy`, `chedam`) | 99/108/104; **104** | 48/92/88; **100** · 0/0/0; **0** | 100/93/110; **103** | 48/28/48; **98** · 0/0/0; **0** | *mot à sa place* **98** |
| whole word, then `am` | 100/107/99; **102** | 35/85/82; **100** · 0/0/0; **0** | 111/107/99; **104** | 45/48/30; **92** · 0/0/0; **0** | *mot à sa place* **92** |
| whole word, then `dam` | 93/105/99; **97** | 25/88/70; **98** · 0/0/0; **0** | 99/110/98; **103** | 40/55/30; **100** · 0/0/0; **0** | *mot à sa place* **98** |
| word without its ending, then `am` | 90/87/98; **91** | 28/62/82; **100** · 0/0/0; **0** | 104/99/108; **97** | 45/40/38; **95** · 0/0/0; **0** | *mot à sa place* **95** |
| word cut anywhere, then `am` | 98/103/94; **97** | 28/88/80; **100** · 0/0/0; **0** | 104/107/103; **108** | 45/50/38; **95** · 0/0/0; **0** | *mot à sa place* **95** |
| *stock*: any inner word in `m` or `g` | 3/1/−2; **−1** | 0/0/0; **0** · 32/55/82; **100** | 1/1/−2; **−2** | 0/0/0; **0** · 40/45/22; **90** | *mot pris* **90** |
| *stock* of the same sheet | −8/5/−5; **−6** | 0/0/0; **0** · 40/35/92; **100** | 110/76/119; **108** | 2/0/0; **18** · 0/0/0; **0** | *mot de la page* **18** |
| *stock* of five words in `am` | −2/−1/2; **0** | 0/0/0; **0** · 40/62/50; **100** | 4/6/5; **5** | 0/0/0; **0** · 28/15/12; **68** | *mot pris* **62**, *mot à part* **5** |
| *stock*, the same word for the whole page | −4/5/−3; **−4** | 0/0/0; **0** · 42/40/75; **98** | −6/28/13; **10** | 0/0/2; **0** · 38/8/0; **28** | *mot pris* **22**, *mot à part* **2** |
| another word of the page, `r`, `l` or `n` replaced | 1/0/3; **2** | 0/0/0; **0** · 52/70/68; **100** | 193/146/143; **158** | 100/88/82; **100** · 0/0/0; **0** | *mot de la page* **100** |
| another word that suits its neighbour, `r`, `l` or `n` replaced | 124/104/101; **106** | 75/78/90; **100** · 0/0/0; **0** | 5/10/8; **7** | 0/0/0; **0** · 32/25/25; **85** | *mot accordé à son voisin* **85** |
| a new word, then `am` | 7/−3/−3; **0** | 0/0/0; **0** · 38/75/78; **100** | 1/4/−4; **1** | 0/0/0; **0** · 35/28/32; **82** | *mot pris* **75**, *mot à part* **8** |
| `d`, `y` or `s` put before, and `r`, `l`, `n` replaced (`okar`, `dokam`) | 6/7/1; **4** | 0/0/0; **0** · 15/32/62; **98** | 3/−1/2; **0** | 0/0/0; **0** · 30/52/38; **100** | *mot pris* **92**, *mot à part* **5** |
| *stock*, the best placed of three words | 136/126/125; **127** | 92/82/100; **100** · 0/0/0; **0** | 180/160/152; **162** | 100/85/80; **100** · 0/0/0; **0** | *mot choisi pour sa place* **70**, *mot à sa place* **30** |
| `am` after `y`, `dam` elsewhere | −100/−141/−127; **−124** | 0/0/0; **0** · 100/100/100; **100** | −9/−31/1; **−11** | 0/0/0; **0** · 22/48/20; **98** | *mot à part* **98** |
| ¾ `r`, `l`, `n` replaced, ¼ stock | 83/82/75; **78** | 20/42/35; **82** · 0/0/0; **0** | 92/90/78; **86** | 22/28/10; **68** · 0/0/0; **0** | *mot à sa place* **52** |
| ½ and ½ | 47/68/49; **53** | 0/5/0; **2** · 2/0/2; **0** | 57/64/54; **58** | 2/2/2; **2** · 0/0/5; **0** | *mot à sa place* **2** |
| ¼ and ¾ | 28/35/20; **26** | 0/0/0; **0** · 10/10/38; **55** | 28/29/27; **25** | 0/0/0; **0** · 10/10/12; **30** | *mot pris* **15** |
| ½ `r`, `l`, `n` replaced, ½ `y` replaced | 95/109/102; **102** | 35/80/82; **100** · 0/0/0; **0** | 105/111/98; **105** | 55/50/32; **98** · 0/0/0; **0** | *mot à sa place* **98** |
| ½ `r`, `l`, `n` replaced, ½ whole word | 91/104/102; **98** | 18/90/78; **100** · 0/0/0; **0** | 109/116/103; **110** | 55/55/32; **98** · 0/0/0; **0** | *mot à sa place* **98** |
| ½ `r`, `l`, `n` replaced, ½ cut word | 99/100/100; **97** | 40/72/80; **100** · 0/0/0; **0** | 122/114/103; **109** | 60/52/28; **100** · 0/0/0; **0** | *mot à sa place* **100** |
| ½ `r`, `l`, `n` replaced, ½ without its ending | 94/93/100; **95** | 32/60/92; **100** · 0/0/0; **0** | 109/103/98; **103** | 52/40/20; **95** · 0/0/0; **0** | *mot à sa place* **95** |
| `r`, `l`, `n` replaced on one sheet in two, stock on the others | 49/65/51; **55** | 2/0/0; **0** · 0/0/0; **0** | 63/62/50; **54** | 0/8/0; **0** · 0/0/0; **0** | – |
| `r`, `l`, `n` or `y` replaced, seven times in ten in a word in `o` | 92/104/104; **99** | 8/30/50; **98** · 0/0/0; **0** | 117/111/108; **110** | 25/35/18; **85** · 0/0/0; **0** | *mot à sa place* **82** |
| `r`, `l`, `n` or `y` replaced, only in words in `o` | –/–/–; **–** | 0/0/0; **0** · 0/0/0; **0** | –/–/–; **–** | 0/0/0; **0** · 0/0/0; **0** | – |
| `ol` or `or` replaced (`chol`, `cham`) | 77/80/81; **80** | 12/32/18; **70** · 0/0/0; **0** | 107/46/76; **73** | 52/0/2; **32** · 0/0/0; **0** | *mot à sa place* **22** |
| the same, except in the bare words `ol` and `or` | 93/96/106; **97** | 22/38/32; **92** · 0/0/0; **0** | 122/93/105; **109** | 58/15/8; **75** · 0/0/0; **0** | *mot à sa place* **68** |
| `dy` replaced (`chedy`, `cheam`) | 94/116/100; **109** | 5/90/70; **100** · 0/0/0; **0** | 132/89/117; **102** | 22/12/32; **75** · 0/0/0; **0** | *mot à sa place* **75** |
| `edy` replaced (`chedy`, `cham`) | –/119/108; **114** | 0/98/50; **20** · 0/0/0; **0** | –/94/104; **95** | 0/12/22; **5** · 0/0/0; **0** | *mot à sa place* **5** |
| `r`, `l`, `n` replaced, mostly in short words | 104/97/100; **101** | 45/80/92; **100** · 0/0/0; **0** | 109/111/96; **106** | 58/55/22; **95** · 0/0/0; **0** | *mot à sa place* **95** |
| `r`, `l`, `n` replaced, mostly on some pages | 97/98/98; **97** | 28/80/88; **100** · 0/0/0; **0** | 124/105/99; **110** | 72/55/20; **100** · 0/0/0; **0** | *mot à sa place* **100** |
| `r`, `l`, `n` replaced, mostly after `y` | 108/98/101; **103** | 48/42/88; **100** · 0/0/0; **0** | 122/121/94; **113** | 62/70/30; **98** · 0/0/0; **0** | *mot à sa place* **98** |
| stock, mostly on some pages | −3/9/1; **1** | 0/0/0; **0** · 52/42/88; **100** | −5/−1/4; **2** | 0/0/0; **0** · 35/20/28; **92** | *mot pris* **90**, *mot à part* **2** |
| stock, mostly after `y` | 8/11/5; **8** | 0/0/0; **0** · 28/20/48; **88** | 4/3/1; **2** | 0/0/0; **0** · 42/15/18; **80** | *mot pris* **70** |
| `r`, `l`, `n` replaced; half of the other last words random | 101/102/99; **100** | 50/85/88; **100** · 0/0/0; **0** | 123/110/101; **108** | 70/62/38; **100** · 0/0/0; **0** | *mot à sa place* **100** |
| ½ `r`, `l`, `n` replaced, ½ stock; half of the other last words random | 46/62/50; **52** | 0/0/2; **5** · 2/0/0; **0** | 67/66/57; **57** | 5/12/0; **12** · 0/2/0; **0** | – |
| stock; half of the other last words random | 4/−3/5; **4** | 0/0/0; **0** · 20/40/38; **58** | 1/−6/10; **−1** | 0/0/0; **0** · 20/20/5; **60** | *mot pris* **35** |
| hand 1 takes from the stock, the others replace `r`, `l`, `n` | **83** | **98** · **0** | **73** | **32** · **0** | *mot à sa place* **32** |
| hand 2 takes from the stock, the others replace `r`, `l`, `n` | **75** | **55** · **0** | **73** | **22** · **0** | *mot à sa place* **8** |
| hand 3 takes from the stock, the others replace `r`, `l`, `n` | **51** | **2** · **0** | **77** | **35** · **0** | *mot à sa place* **2** |

- **The three hands together.** When only the ending is touched (thirteen gestures), the two clues together say *mot à sa place* 92 to 100 times in 100: *in its place* 98 to 100 times with the word before, 92 to 100 with the page. When the word is taken without regard to its place, or is new, they say *mot pris* 62 to 90 times in 100: *not in its place* 88 to 100 times with the word before, 68 to 92 with the page. The small stock and the words taken mostly after `y` do worst. If the scribe repeated one single word of the stock on the whole page, they would say *mot pris* only 22 times in 100. If `am` took the place of `dy` alone, or of `edy` alone, they would say *mot à sa place* only 75 and 5 times in 100. The rest of the time, they are undecided, or say *mot à part* by chance (see below). In the thirteen gestures, and in the five where the word is taken without regard to its place or is new, the half-width of the margin is 17 to 27 points for the word before and 26 to 34 for the page. With the stock of the same sheet, or the same word for the whole page, it is 65 to 79 for the page. It is wider when these words begin with few different signs, since less can be compared: 26 and 48 points, for instance, if `am` takes the place of `edy` (IT).
- **Wrong answers.** Apart from the gestures written to deceive the test, the three hands together never got an answer contrary to the gesture. A hand alone got one, for one clue, in one book: hand 3, the page, the same word repeated on the whole page. At half and half, where nothing is right or wrong, *mot à sa place* came in 1 book out of 40, for hand 2 and for the three hands together. *Mot choisi pour sa place* never came for another gesture than its own. *Mot à part* did, up to 8 times in 100, for words of a stock, new words, or words with one more sign: a margin entirely under 0 can come by chance. (With 40 books for a gesture, what never came can still have a chance of up to about 7 in 100.)
- **One hand alone** is often undecided, hand 1 above all, and so is the page for every hand. In the same thirteen gestures, a hand alone gets *mot à sa place* 5 to 35, 18 to 52 and 15 to 42 times in 100, for hands 1, 2 and 3 in turn; when the word is taken, *mot pris* 5 to 20, 0 to 28 and 5 to 28 times. The traps and the word repeated on the page do worse.
- **One hand that differs.** If a single hand took words from the stock, the three hands together would still say *mot à sa place* 32, 8 and 2 times in 100, for hand 1, 2 or 3 in turn. The common answer does not prove that the three hands did the same.
- **A ready-made word chosen with care** can pass for a changed ending. If the scribe keeps the best of three words of the stock, the two clues say *mot à sa place* 30 times in 100, and *mot choisi pour sa place* 70 times. Hands 1, 2 and 3 alone say *mot à sa place* 85, 70 and 80 times in 100 (parts of the three hands: 127 with the word before, 162 with the page). Before `am`, he also leaves *r, l ou n*. So *mot à sa place* only rules out a word taken without regard to its place.
- **A word that was due can read *mot pris*.** With one more sign put before it, it does so 92 times in 100. *Not in its place* only means that the first sign is not the one expected there.
- **A rule of their own.** With `am` after `y` and `dam` elsewhere, the word depends entirely on its neighbour, but against the habits of the others: *mot à part* 98 times in 100.
- **Words that look alike.** With seven words in ten beginning with `o`, the clues still say *mot à sa place* 82 times in 100. If they all begin with `o`, the answer is always *undecided*. In a first version, such words read *mot pris*: a reviewer found it, and the sum `expected` was corrected.
- **A word chosen for its neighbour**, or drawn from the page, is recognised: one clue says *in its place*, the other one *not*, or is undecided.
- **Mixtures.** The answer bears on more or less than half of the link. With three quarters of touched endings, the word before says *in its place* 82 times in 100, and with one quarter, *not in its place* 55 times. At half and half, it is undecided.
- **When the other last words have left their places too.** With half of them replaced, their own part falls to about one half (47 to 51 for the word before, 50 to 55 for the page), and the part of the words in `m` or `g` does not move. The two clues say *mot à sa place* 100 times in 100 when only the ending is touched, and 0 at half and half. For a stock, they say *mot pris* only 35 times, and are undecided otherwise. This is the reason for the scale used here. A first version compared the words in `m` or `g` with the other last words. In this case, a reviewer found, it could say *in its place* wrongly.
- **Cases that it never finds, or seldom.** If the scribe only touched words in `ol` or `or`, the two clues would say *mot à sa place* only 22 times in 100. When the whole word is `ol` or `or`, changing its ending also changes its first sign: it becomes `am`. Without these bare words, the parts are 97 and 109, and the reading comes 68 times. A stock renewed on every sheet keeps its link with the page: read as *mot de la page* 18 times in 100, undecided otherwise.

**Question 2.** Middle readings in ZL, hands 1/2/3, in % of the words in `am`, and the answers given in at least 10 % of the books of at least one hand.

| Gesture | *r, l ou n* | *y* | *mot entier* | *autre* |
|---|---|---|---|---|
| `r`, `l` or `n` replaced (`okar`, `okam`) | 78/91/89 (mostly 88/100/95; yes 12/0/5) | 12/1/3 (no 82/100/100; ? 18/0/0) | 1/0/0 (no 100) | 10/6/8 (no 55/95/85; ? 45/5/15) |
| `y` replaced (`chedy`, `chedam`) | 2/1/0 (no 100) | 89/96/93 (mostly 98/100/100) | 2/1/3 (no 100) | 7/1/3 (no 80/100/100; ? 20/0/0) |
| whole word, then `am` | 0/0/0 (no 100) | 0/0/0 (no 100) | 98/99/99 (mostly 100) | 0/0/0 (no 100) |
| whole word, then `dam` | 0/0/0 (no 100) | 0/0/0 (no 100) | 100/100/100 (mostly 100) | 0/0/0 (no 100) |
| word without its ending, then `am` | 5/6/3 (no 88/45/55; ? 12/55/45) | 0/0/0 (no 98/100/100) | 1/0/2 (no 100) | 93/95/94 (mostly 100/80/75; yes 0/20/25) |
| word cut anywhere, then `am` | 0/0/0 (no 100) | 2/3/4 (no 100/95/100) | 0/0/0 (no 100) | 96/95/96 (mostly 100) |
| *stock*: any inner word in `m` or `g` | 67/86/77 (mostly 22/98/92; yes 62/2/8; ? 15/0/0) | 19/2/13 (no 35/100/95; ? 65/0/5) | 2/3/11 (no 100/100/98) | 11/9/0 (no 32/85/100; ? 68/15/0) |
| *stock* of the same sheet | 78/94/88 (mostly 50/82/52; yes 40/15/35; ? 10/2/12) | 21/0/8 (no 10/98/75; ? 90/2/25) | 0/1/5 (no 100/100/65; ? 0/0/35) | 0/3/0 (no 82/78/95; ? 18/22/5) |
| *stock* of five words in `am` | 95/100/100 (mostly 100) | 0/0/0 (no 100) | 0/0/0 (no 100) | 5/0/0 (no 95/100/100) |
| *stock*, the same word for the whole page | 71/81/75 (mostly 28/52/25; yes 42/18/30; ? 30/30/45) | 21/0/11 (no 22/68/42; ? 78/32/58) | 3/2/11 (no 98/98/40; ? 2/2/60) | 1/13/0 (no 55/40/68; ? 45/60/32) |
| another word of the page, `r`, `l` or `n` replaced | 84/94/88 (mostly 95/100/90; yes 5/0/10) | 7/2/4 (no 95/100/100) | 1/0/1 (no 100) | 4/3/8 (no 72/95/78; ? 28/5/22) |
| another word that suits its neighbour, `r`, `l` or `n` replaced | 100/99/99 (mostly 100) | 0/0/0 (no 100) | 0/0/0 (no 100) | 0/0/0 (no 100) |
| a new word, then `am` | 0/0/0 (no 100) | 0/0/0 (no 100) | 100/100/98 (mostly 100) | 0/0/0 (no 100) |
| `d`, `y` or `s` put before, and `r`, `l`, `n` replaced (`okar`, `dokam`) | 61/74/80 (mostly 32/82/95; yes 60/18/5) | 26/9/3 (no 25/95/100; ? 75/5/0) | 3/1/1 (no 100) | 10/16/16 (no 95/55/65; ? 5/45/35) |
| *stock*, the best placed of three words | 64/87/75 (mostly 38/100/82; yes 35/0/12; ? 28/0/5) | 26/1/14 (no 22/98/95; ? 78/2/5) | 2/3/10 (no 100) | 9/8/0 (no 42/82/92; ? 58/18/8) |
| `am` after `y`, `dam` elsewhere | 100/100/100 (mostly 100) | 0/0/0 (no 100) | 0/0/0 (no 100) | 0/0/0 (no 100) |
| ¾ `r`, `l`, `n` replaced, ¼ stock | 81/92/87 (mostly 68/100/100; yes 30/0/0) | 11/1/6 (no 85/100/100; ? 15/0/0) | 1/1/3 (no 100) | 8/6/5 (no 55/90/88; ? 45/10/12) |
| ½ and ½ | 73/89/82 (mostly 60/100/90; yes 32/0/10) | 16/2/8 (no 42/100/98; ? 58/0/2) | 2/2/5 (no 100) | 11/8/5 (no 48/95/88; ? 52/5/12) |
| ¼ and ¾ | 69/86/80 (mostly 38/95/90; yes 55/5/10) | 16/0/11 (no 55/100/100; ? 45/0/0) | 2/3/8 (no 100) | 9/11/0 (no 35/82/100; ? 65/18/0) |
| ½ `r`, `l`, `n` replaced, ½ `y` replaced | 43/48/43 (yes 5/32/5; ? 95/68/95) | 48/49/50 (yes 32/32/12; ? 68/65/88) | 1/1/2 (no 100) | 7/2/8 (no 42/95/75; ? 58/5/25) |
| ½ `r`, `l`, `n` replaced, ½ whole word | 40/47/44 (yes 8/42/32; ? 92/55/68) | 5/0/2 (no 100) | 49/49/49 (yes 78/68/78; ? 22/32/22) | 4/1/3 (no 92/100/98) |
| ½ `r`, `l`, `n` replaced, ½ cut word | 39/44/39 (? 95/90/95) | 4/3/3 (no 98/100/100) | 0/0/0 (no 100) | 55/53/57 (yes 40/28/40; ? 55/68/55) |
| ½ `r`, `l`, `n` replaced, ½ without its ending | 39/37/43 (? 90/92/98) | 7/1/1 (no 90/100/100; ? 10/0/0) | 1/1/1 (no 100) | 56/60/55 (yes 50/32/20; ? 42/62/75) |
| `r`, `l`, `n` replaced on one sheet in two, stock on the others | 77/89/83 (mostly 65/95/95; yes 25/5/5; ? 10/0/0) | 14/3/8 (no 68/100/98; ? 32/0/2) | 1/2/6 (no 100/100/98) | 9/7/2 (no 50/82/88; ? 50/18/12) |
| `r`, `l`, `n` or `y` replaced, seven times in ten in a word in `o` | 37/48/60 (yes 0/38/62; ? 98/62/30) | 46/47/35 (yes 8/28/0; ? 92/72/100) | 2/1/1 (no 100) | 14/2/5 (no 28/100/88; ? 72/0/12) |
| `r`, `l`, `n` or `y` replaced, only in words in `o` | 36/51/69 (mostly 0/0/35; yes 0/42/62; ? 100/58/2) | 43/46/28 (yes 5/15/0; ? 95/85/92) | 2/1/0 (no 100) | 21/1/3 (no 12/100/100; ? 88/0/0) |
| `ol` or `or` replaced (`chol`, `cham`) | 1/53/38 (yes 0/15/0; no 98/0/0; ? 2/85/100) | 34/0/2 (no 0/100/82; ? 100/0/18) | 0/2/2 (no 100) | 63/47/57 (mostly 15/0/5; yes 68/12/12; ? 18/88/82) |
| the same, except in the bare words `ol` and `or` | 0/20/0 (no 100/22/82; ? 0/78/18) | 40/0/2 (no 0/100/70; ? 100/0/30) | 0/4/4 (no 100) | 59/77/93 (mostly 5/68/80; yes 68/32/10; ? 28/0/10) |
| `dy` replaced (`chedy`, `cheam`) | 0/0/0 (no 100) | 0/45/58 (yes 0/8/20; no 100/0/0; ? 0/92/72) | 16/0/2 (no 28/100/100; ? 72/0/0) | 84/55/40 (mostly 60/2/0; yes 30/12/0; ? 10/85/100) |
| `edy` replaced (`chedy`, `cham`) | –/0/0 (no 0/100/100; ? 100/0/0) | –/0/0 (no 10/100/100; ? 90/0/0) | –/0/0 (no 10/100/100; ? 90/0/0) | –/100/100 (mostly 0/100/100; ? 100/0/0) |
| `r`, `l`, `n` replaced, mostly in short words | 81/93/92 (mostly 72/100/100; yes 25/0/0) | 3/0/1 (no 100) | 0/0/0 (no 100) | 15/6/7 (no 25/92/82; ? 75/8/18) |
| `r`, `l`, `n` replaced, mostly on some pages | 81/92/88 (mostly 85/100/92; yes 15/0/8) | 9/1/3 (no 82/100/100; ? 18/0/0) | 0/0/1 (no 100) | 9/5/7 (no 65/82/80; ? 35/18/20) |
| `r`, `l`, `n` replaced, mostly after `y` | 83/95/89 (mostly 88/100/98; yes 12/0/2) | 8/2/4 (no 88/100/100; ? 12/0/0) | 1/0/1 (no 100) | 6/4/6 (no 78/92/92; ? 22/8/8) |
| stock, mostly on some pages | 69/85/77 (mostly 40/92/90; yes 38/8/8; ? 22/0/2) | 19/1/11 (no 35/92/95; ? 65/8/5) | 2/4/12 (no 100) | 7/12/0 (no 52/75/98; ? 48/25/2) |
| stock, mostly after `y` | 67/85/76 (mostly 32/95/80; yes 45/5/20; ? 22/0/0) | 21/1/12 (no 28/100/95; ? 72/0/5) | 2/4/12 (no 100/100/92) | 11/8/0 (no 45/80/95; ? 55/20/5) |

- **Apart from the traps below, a single gesture that touches the ending is recognised** in every book, or in all but one of a hand when it is made mostly in short words. What is read under the other parts stays small. A stock, whose words are of all kinds, is read as *r, l ou n* less surely: in 34 books out of 40 in hand 1.
- **A stock of inner words in `am` reads as *r, l ou n***, since these words are made like that. This part therefore means "in place of `r`, `l` or `n`, or a word that already ended this way". Question 1 tells them apart only if the ready-made word is taken without regard to its place.
- **Mixtures at equal parts** are seen, but each part stays undecided most of the time, except *mot entier*, which gets at least *yes* 78/68/78 times in 100, and *autre* in hand 1 when half of the words have lost their ending (58 times). In these books, *autre* is over-read (56/60/55 %), and can be called *mostly*. In hand 1, *r, l ou n* then got a wrong *no* in 2 books out of 40.
- **Traps.** If `am` took the place of `ol` or `or`, the reading would be spread over *autre*, *y* and *r, l ou n*. If it took the place of `dy`, over *autre* and *y*. The answer *yes* could then be wrong: up to 15 times in 100 for *r, l ou n* (`ol` and `or`), up to 28 for *y* (`dy`).

**Margins.** In the simulated books, the margin holds the middle value of all the books of the same gesture 96 times in 100 on average (question 1, three hands together).

## Witness

The same measure on real words, without looking at the end of the lines. One group is made of the inner words in `m` or `g`, in all the ordinary lines. The other one holds the inner words with another ending that stand second to last in a line that is followed (`ETALONNAGE.json` files them under *autres derniers mots*, the label of the measure: no real last word is read here). In both, the last sign of the word before must be readable. All these words no longer count among the inner words, neither for the habits, nor for `R`, nor for the lists. With the word before, the three hands together keep 113.6 [91.4, 135.9] in ZL and 111.6 [80.3, 142.9] in IT of the link: these words are in their place. With the page, 90.0 [31.5, 148.5] and 97.2 [42.0, 152.5]: undecided. So a scribe could also place a word in `m` where it fits, inside the line. The second to last words are in their place as well: 106.4 [97.6, 115.3] and 105.7 [96.3, 115.1] with the word before, 119.8 [108.1, 131.6] and 112.1 [101.5, 122.7] with the page.

Without their ending, the inner words in `am` look like words in `ar`, `al` or `ain` without theirs: 72.9/84.2/80.9 % in ZL, 78.5/83.8/75.4 % in IT, hands 1/2/3. By the rules above, this would be *mostly* for hands 2 and 3, and *yes* for hand 1, whose margin goes down to 38 %. This is why the test announced on the rules page could not answer.

## What was known

No page is untouched. Only the count of question 1 is new. ZL and IT transcribe the same manuscript: their agreement is not a replication.

- **[Proposal 41](https://github.com/alxbouchard/voynich-research/pull/41)**, section 5, not merged, has tried question 2 on the pages in Currier's B, all hands together. The beginnings of the last words in `am` were read as a mixture of the beginnings of words in `al`, `ar` and `ain` only: 67, 18 and 15 % in ZL, 57, 24 and 20 % in IT. But the endings that are missing at the end of the line are rather `ain` and `ar`. The author found that the two clues disagree, and gave no answer. A whole word, a word in `y` or a cut word were not among the choices. Question 2 adds them, hand by hand. The same section tried whether `m` marks a word cut in two: the next line begins with a known word as often after `m` or `g` (75.4 %) as after another ending (76.9 %), so nothing supports it.
- **`m` was not simply put behind a whole word.** Words almost never end with `a` (about one inner word in 800), and most of these line ends have `am` ([issue 14](https://github.com/alxbouchard/voynich-research/issues/14#issuecomment-7833694828)). A whole `am` or `dam` could have been. The same comment warns that these data cannot identify the words in which `y` was replaced by `m`: question 2 estimates a share, not single words.
- **Other counts of the endings.** At the end of the line, words in `n` gain 7.3 points in hand 1, and lose 3.9 in hand 2 and 11.2 in hand 3 ([study 165](../2026-12-23-place-a-droite/METHODS.md)). Last words in `m` or `g` are as long as the others, within a tenth of a sign ([study 163](../2026-12-22-regles-des-scribes/METHODS.md)). On the herbal pages, in ZL, `chom` ends the line 5 times in 11, `chol` stands inside it 215 times in 227 ([issue 54](https://github.com/alxbouchard/voynich-research/issues/54)). [Issue 56](https://github.com/alxbouchard/voynich-research/issues/56) gives the places in the line of five frequent words.
- **Two trials that did not decide**, both in [study 59](../2026-11-18-dam-en-fin-de-ligne/RAPPORT.md): to guess the whole word before from a last word in `m`, read as it is, or with `r`, `l` or `iin` in place of `m` (at best [2 right answers in 84](../2026-11-18-dam-en-fin-de-ligne/voisin/RAPPORT.md)), and to foretell `m` at the end of the line where the same beginning follows the same word inside a line ([right 3 times in 21](../2026-11-18-dam-en-fin-de-ligne/photo/RAPPORT.md)). Compared with `daiin` on the same page, `dam` stands at the edge [31 times for 14.1 expected](../2026-12-12-unites-de-lecture/images/COUPURES_RESULTAT.md). Compared with the other words in `am`, longer words in `dam` show no preference for it (study 59). This compares positions. It does not say whether the word suits its place.
- **Elsewhere.** Jorge Stolfi (about 2000) suggested that `m` abbreviates `iin` where space is tight. Claire Bowern and Luke Lindemann (2021) relate `dam` to `daiin`. The programs of Torsten Timm turn `ol`, `or` into `om` and `al`, `ar` into `am` at the end of the line. Prescott Currier (1976) and [Patrick Feaster](https://griffonagedotcom.wordpress.com/2020/08/24/ruminations-on-the-voynich-manuscript/) (2020) describe the endings of the line. Of these authors, only extracts were read. A quick search found no test of the link between the last word and its neighbour or its page.

**What was seen.** To prepare this test, nobody counted nor looked at what precedes `m` or `g` in the real last words, nor at their link with the word before or with the page. The figures and examples quoted here come from the works cited. An article on another subject, sent by the owner of the repository, was checked during the same hours. Pages of the manuscript were read for it with every word in `m` or `g` hidden. The article prints its own reading of some of these words, in other letters. Nothing in it was used here.

## What it cannot tell

- **An ending changed, or a word in `m` that suited the place.** *Mot à sa place* covers both. So would read a word picked with care among a few ready-made ones, a text composed line by line that called for such a word at the end of the line, or a line broken on purpose after such a word. The numbers speak against the last one: to end as many lines this way with words that came by themselves, the scribes would have had to choose where to stop among about 4, 8 and 10 words in a row (hands 1, 2 and 3), nearly the whole line for the last two. The inner words in `m` or `g` are themselves in their place with the word before, and undecided with the page (see *Witness*).
- **The same words, twice.** Question 1 takes all the last words in `m` or `g`, question 2 those in `am` alone. The line *am* of *By kind of word* links the two.
- **What happened to the neighbour.** If the ending of the word before had changed too, if a word had been skipped or repeated, or if a space cut the last word in two, the word before would tell little. The reading could then be *mot de la page* or *mot accordé à son voisin*, wrongly. In a reviewer's simulated books, a skipped word reads *mot de la page* 20 times in 20. The word before, written again with another ending, does so 18 times in 20, though it is a copy of its neighbour. A changed ending cut off by a space reads *mot accordé à son voisin* 14 times in 20.
- **What else changed in the word.** Only the first sign is used in question 1. A word shortened or lengthened by its end reads *in its place* as well. If its beginning changed, it reads *not in its place*, even if it is the word that was due. If the answer is *mot pris*, question 2 only describes the shape of the words that were taken.
- **Every word.** *In its place* means that more than half of the link is kept. A quarter of these words, perhaps a third, may have been taken to finish the line: with a quarter of them, the simulated books still say *mot à sa place* 52 times in 100. They could also be all the words of one hand (see *One hand that differs*). In the same way, *not in its place* does not exclude some changed endings.
- **Who and why**: the scribe, or the author of a model copied line for line. Nor does it say what `m` and `g` stood for, what the words mean, or whether they mean anything.

Rule 5 keeps three proofs out of four whatever the answer. The third one remains to be confirmed.

## Reproduce

Python 3.9 or later, standard library only, no network, from the root of the repository.

```sh
python3 -B research/2026-12-24-dernier-mot/fin.py etalonner --verifier
python3 -B research/2026-12-24-dernier-mot/fin.py mesurer --verifier
python3 -B research/2026-12-24-dernier-mot/recompte.py
```

The calibration takes about five minutes on four cores, and must print `ETALONNAGE.json identique`. The other two commands need `RESULTAT.json`, which `fin.py mesurer` writes in less than a minute. `recompte.py` recomputes everything from this note alone, with its own reader and its own search for the mixture, then compares.

## Credits

Programs and texts: Claude (Anthropic), an AI assistant. The second program was written by another instance of Claude, which saw this note and copies of the text whose last words had been replaced by simulated ones, not the first program. Others criticised the plan, the first program and the texts: they are the *reviewers* of this note. No human has reviewed them. Text: ZL and IT transcriptions, see [NOTICE](../../NOTICE.md).
