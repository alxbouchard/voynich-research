# `m` or `g` at the end of the line: did the place change the ending, or the word?

**Fixed before computing, 24 December 2026 UTC.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Program](fin.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Results](RESULTAT.json) · [Added afterwards](APRES_COUP.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

**Result.** *Mot à sa place*, "a word in its place", for the three hands together. Their last words in `m` or `g` keep 94 % [80, 108] of the link with the word before in ZL and 89 % [76, 102] in IT, then 96 % [77, 116] and 94 % [76, 113] of the link with the page. So most of these words were not ready-made ones, taken without regard to their place. Hands 1 and 2 alone give the same answer, but one sheet can undo it: it becomes *undecided* if any one of 11 sheets (of 27) is left out in hand 1, or any one of 6 sheets (of 12) in hand 2. Hand 3 is *in its place* with the word before, and *undecided* with the page. Before `am`, *r, l ou n* gets *surtout* in hands 1 and 2 and is *undecided* in hand 3, while *y* and *mot entier* get *non* in the three hands. The *non* for *y* is weak (checked afterwards): at the end of the line, this test recognises only four words in `y` out of ten.

This answer is narrow (checked afterwards). A simulated scribe who only compares, at each place, two real last words in `m` or `g`, and keeps the one that suits best the word before and the page, gets it 42 times in 100. With three words, it is 97 times. These words also begin otherwise than those inside the lines, as the other last words do. So nothing here tells a changed ending from a word in `m` or `g` that suited the place. Rule 5 keeps three proofs out of four, the third one still to be confirmed.

This note was first published in commit `f56b29cf`, before the computation. The result above, the sections *Results* and *Added after the result*, the links to later files and the last command were added afterwards. The running times cover the new command, and the credits now name the authors of the transliterations and the source of the Latin poem. Nothing else changed. Five sentences that need a correction are listed under *Corrections to the text above*.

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

## Results

The protocol was committed as [`f56b29cf`](https://github.com/alxbouchard/voynich-research/commit/f56b29cf849a0fd0e7ab589568b64e7a76edf018) at 21:05:42 UTC on 24 December 2026, pushed, and compared with the online files. The first computation started at 21:05:58 UTC. The two programs agree on the 925 values, and on every answer. Python 3.9 and 3.13 write the same file.

**Question 1.** Part of the link, in %, value [margin]. 100 means "tied to its place like the inner words". An answer needs ZL and IT together.

| | Text | Word before: `m` or `g` | the others | Page: `m` or `g` | the others |
|---|---|---|---|---|---|
| **three hands** | ZL | 94.3 [80.5, 108.2] | 98.0 [88.6, 107.4] | 96.4 [77.2, 115.7] | 84.8 [73.7, 95.8] |
|  | IT | 89.3 [76.3, 102.3] | 97.9 [87.7, 108.2] | 94.1 [75.5, 112.7] | 84.8 [71.5, 98.1] |
|  | ZL, sure spaces | 91.0 [74.9, 107.2] | 96.3 [83.7, 108.9] | 97.3 [75.1, 119.6] | 86.1 [76.3, 95.8] |
| | *answer* | *à sa place* | | *à sa place* | together: *mot à sa place* |
| hand 1 | ZL | 84.8 [53.1, 116.5] | 91.0 [71.5, 110.4] | 112.8 [77.9, 147.8] | 78.4 [61.2, 95.7] |
|  | IT | 96.5 [60.5, 132.5] | 92.6 [73.6, 111.6] | 102.2 [52.0, 152.4] | 79.3 [59.5, 99.0] |
|  | ZL, sure spaces | 80.6 [45.1, 116.1] | 82.4 [58.1, 106.7] | 103.7 [50.3, 157.1] | 72.9 [57.6, 88.1] |
| | *answer* | *à sa place* | | *à sa place* | together: *mot à sa place* |
| hand 2 | ZL | 93.5 [56.8, 130.1] | 108.1 [94.5, 121.7] | 97.6 [58.5, 136.8] | 91.8 [67.2, 116.4] |
|  | IT | 81.7 [54.5, 108.9] | 105.2 [89.0, 121.4] | 98.8 [67.3, 130.3] | 89.9 [57.6, 122.2] |
|  | ZL, sure spaces | 86.1 [45.1, 127.2] | 109.8 [91.6, 128.0] | 105.5 [72.1, 138.9] | 98.0 [66.6, 129.4] |
| | *answer* | *à sa place* | | *à sa place* | together: *mot à sa place* |
| hand 3 | ZL | 99.0 [76.4, 121.7] | 89.0 [63.1, 115.0] | 80.5 [25.4, 135.7] | 83.8 [46.0, 121.7] |
|  | IT | 92.3 [67.5, 117.1] | 90.6 [60.4, 120.8] | 83.6 [48.7, 118.4] | 85.4 [55.4, 115.3] |
|  | ZL, sure spaces | 97.7 [69.9, 125.5] | 88.1 [51.5, 124.7] | 84.6 [32.6, 136.5] | 89.3 [59.9, 118.8] |
| | *answer* | *à sa place* | | *indécis* | together: *indécis* |

No hand gets the contrary of the common answer. For hand 3, two lines of the table of the protocol remain possible: *mot à sa place*, or *mot accordé à son voisin*.

**Question 2.** In % of the last words in `am`.

| Before `am` | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| *r, l ou n* | ZL | 71.2 [55.4, 87.0] | 71.3 [60.8, 81.8] | 53.3 [29.0, 77.5] |
|  | IT | 78.8 [59.9, 97.8] | 70.8 [63.7, 77.9] | 58.7 [34.6, 82.8] |
|  | ZL, sure spaces | 68.3 [51.9, 84.7] | 67.4 [53.9, 80.9] | 52.2 [26.8, 77.5] |
| | *answer* | *surtout* | *surtout* | *indécis* |
| *y* | ZL | 9.4 [−5.8, 24.5] | 5.9 [−3.1, 14.9] | 13.8 [4.3, 23.2] |
|  | IT | 9.3 [−1.2, 19.8] | 3.9 [−5.1, 13.0] | 12.5 [4.7, 20.3] |
|  | ZL, sure spaces | 9.6 [−6.7, 25.8] | 6.3 [−3.3, 16.0] | 15.3 [4.8, 25.8] |
| | *answer* | *non* | *non* | *non* |
| *mot entier* | ZL | 7.0 [−2.2, 16.3] | 10.7 [3.3, 18.1] | 17.1 [6.8, 27.4] |
|  | IT | 2.8 [−2.2, 7.8] | 10.0 [0.7, 19.3] | 11.9 [3.3, 20.5] |
|  | ZL, sure spaces | 7.7 [−1.8, 17.3] | 10.6 [3.1, 18.2] | 16.3 [6.4, 26.1] |
| | *answer* | *non* | *non* | *non* |
| *autre* | ZL | 12.4 [−5.7, 30.5] | 12.1 [1.8, 22.5] | 15.9 [−0.8, 32.6] |
|  | IT | 9.1 [−6.0, 24.2] | 15.3 [2.5, 28.2] | 16.9 [−3.3, 37.2] |
|  | ZL, sure spaces | 14.4 [−4.3, 33.0] | 15.6 [3.2, 28.1] | 16.2 [−2.3, 34.8] |
| | *answer* | *non* | *non* | *indécis* |

**What was announced.** *Mot à sa place* for the three hands together: found. For each hand, *oui* or *surtout* for *r, l ou n*: found in hands 1 and 2, undecided in hand 3, which proves us neither right nor wrong.

**One sheet less.** The sheets that change an answer when they are taken out altogether:

- three hands, word before: none.
- hand 1, word before: C1 (*indécis*), C2 (*indécis*), D3 (*indécis*), F2 (*indécis*), S1 (*indécis*).
- hand 2, word before: G2 (*indécis*), M1 (*indécis*), M3 (*indécis*), M5 (*indécis*), N1 (*indécis*).
- hand 3, word before: none.
- three hands, page: none.
- hand 1, page: A1 (*indécis*), C1 (*indécis*), C2 (*indécis*), D1 (*indécis*), D3 (*indécis*), G3 (*indécis*), O1 (*indécis*), O2 (*indécis*), Q1 (*indécis*).
- hand 2, page: F3 (*indécis*), M1 (*indécis*), M3 (*indécis*), N1 (*indécis*).
- hand 3, page: none.
- hand 1, before `am`: O1 (*autre: indécis*), S2 (*autre: indécis*).
- hand 2, before `am`: M2 (*autre: indécis*), M4 (*autre: indécis*).
- hand 3, before `am`: T2 (*autre: non*).

So the answer *mot à sa place* of hand 1 alone does not survive the loss of any one of 11 sheets out of 27, nor that of hand 2 the loss of any one of 6 sheets out of 12. It then becomes *undecided*, never the contrary.

**How many words.** The lines followed, their sheets, and the inner words are in [RESULTAT.json](RESULTAT.json).

| | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---:|---:|---:|
| Last words: all, those in `m` or `g`, those in `am` | ZL | 846, 122, 65 | 761, 122, 96 | 585, 190, 157 |
| Last words: all, those in `m` or `g`, those in `am` | IT | 845, 119, 64 | 769, 127, 102 | 592, 191, 156 |

### Figures without an answer

**By kind of word**, rounded to whole numbers. Here and below, whole numbers come from the one-decimal values of the output files, so a few are off by one.

| Last words, three hands | Words (ZL; IT) | Word before (ZL; IT) | Page (ZL; IT) |
|---|---|---|---|
| in `am` | 318; 322 | 91 [76, 106]; 89 [75, 102] | 83 [58, 108]; 89 [67, 110] |
| other words in `m` | 67; 87 | 133 [89, 177]; 103 [55, 150] | 151 [93, 209]; 117 [67, 167] |
| in `g` | 49; 28 | 96 [39, 152]; 100 [46, 153] | 140 [87, 192]; 123 [60, 186] |

**First signs in `q`.** Words that begin with `q` / all words.

| Begin with `q` | Text | Hand 1: after `y`; after another ending | Hand 2 | Hand 3 |
|---|---|---|---|---|
| inner words | ZL | 269/1558 (17 %); 281/3502 (8 %) | 1156/3102 (37 %); 245/3298 (7 %) | 884/2718 (33 %); 354/4045 (9 %) |
|  | IT | 271/1547 (18 %); 275/3445 (8 %) | 1155/3111 (37 %); 244/3285 (7 %) | 884/2726 (32 %); 353/4022 (9 %) |
| other last words | ZL | 22/221 (10 %); 21/503 (4 %) | 82/336 (24 %); 6/303 (2 %) | 42/167 (25 %); 8/228 (4 %) |
|  | IT | 20/215 (9 %); 23/511 (5 %) | 81/336 (24 %); 8/306 (3 %) | 41/160 (26 %); 8/241 (3 %) |
| last words in `m` or `g` | ZL | 4/30 (13 %); 6/92 (7 %) | 6/54 (11 %); 3/68 (4 %) | 14/56 (25 %); 2/134 (1 %) |
|  | IT | 4/27 (15 %); 6/92 (7 %) | 7/56 (12 %); 3/71 (4 %) | 14/57 (25 %); 2/134 (1 %) |

**Rare first signs.** Share of the words with a rare first sign, in %. In brackets, the number of words with an almost absent one. ZL, then IT.

| First sign rare, in % (almost absent, words) | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| inner words | 14 (25); 14 (22) | 20 (20); 20 (27) | 13 (17); 13 (19) |
| last words in `m` or `g` | 25 (0); 25 (0) | 36 (0); 37 (0) | 19 (2); 20 (3) |
| other last words | 21 (6); 21 (4) | 33 (1); 33 (1) | 21 (1); 21 (2) |

All the last words have more rare first signs than the inner words, and very few almost absent ones.

**Endings by place.** In %, inside the line · second to last · last of a line that is followed · last of a paragraph.

| Ending | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| *words* | ZL | 4,408 · 974 · 846 · 169 | 5,620 · 899 · 761 · 130 | 5,908 · 870 · 585 · 288 |
|  | IT | 4,337 · 994 · 845 · 184 | 5,585 · 925 · 769 · 141 | 5,877 · 886 · 592 · 297 |
| `ain`, `an` | ZL | 13.1 · 17.7 · 21.9 · 25.4 | 14.7 · 18.8 · 11.7 · 10.0 | 20.4 · 24.4 · 8.9 · 23.3 |
|  | IT | 13.1 · 18.2 · 21.4 · 25.5 | 14.7 · 19.1 · 11.4 · 10.6 | 20.6 · 25.6 · 9.5 · 23.2 |
| `ar` | ZL | 4.6 · 5.9 · 5.6 · 1.8 | 8.8 · 10.3 · 4.2 · 3.8 | 10.9 · 13.2 · 4.8 · 4.2 |
|  | IT | 4.3 · 6.2 · 5.6 · 2.7 | 8.5 · 10.3 · 4.4 · 5.0 | 10.5 · 12.8 · 4.9 · 3.7 |
| `al` | ZL | 2.6 · 4.1 · 6.5 · 1.8 | 6.2 · 5.9 · 5.7 · 3.8 | 7.7 · 8.0 · 9.1 · 4.5 |
|  | IT | 2.7 · 3.7 · 6.4 · 2.2 | 6.2 · 6.1 · 5.5 · 5.0 | 7.6 · 8.4 · 8.8 · 4.7 |
| `or`, `ol`, `on` | ZL | 31.8 · 26.5 · 8.0 · 10.7 | 14.3 · 10.3 · 10.9 · 13.8 | 10.5 · 7.2 · 4.6 · 8.0 |
|  | IT | 32.4 · 27.8 · 8.2 · 10.3 | 14.9 · 10.6 · 10.7 · 12.8 | 10.9 · 7.6 · 4.7 · 7.4 |
| `y` | ZL | 34.1 · 32.1 · 32.0 · 39.6 | 50.4 · 50.1 · 43.9 · 59.2 | 41.8 · 38.5 · 30.8 · 46.2 |
|  | IT | 34.4 · 31.0 · 32.7 · 37.5 | 50.4 · 49.4 · 43.7 · 56.7 | 42.0 · 37.7 · 30.7 · 45.5 |
| `am` | ZL | 1.0 · 1.5 · 7.7 · 6.5 | 0.4 · 1.2 · 12.6 · 5.4 | 0.6 · 2.1 · 26.8 · 7.6 |
|  | IT | 1.0 · 1.8 · 7.6 · 6.5 | 0.5 · 1.2 · 13.3 · 5.0 | 0.7 · 2.1 · 26.4 · 8.8 |
| other `m`, `g` | ZL | 0.7 · 1.4 · 6.7 · 7.1 | 0.1 · 0.0 · 3.4 · 1.5 | 0.2 · 0.1 · 5.6 · 0.3 |
|  | IT | 0.8 · 1.3 · 6.5 · 7.1 | 0.0 · 0.0 · 3.3 · 1.4 | 0.2 · 0.1 · 5.9 · 0.7 |
| others | ZL | 12.0 · 10.8 · 11.6 · 7.1 | 5.1 · 3.3 · 7.6 · 2.3 | 7.9 · 6.4 · 9.4 · 5.9 |
|  | IT | 11.3 · 10.0 · 11.7 · 8.2 | 4.9 · 3.4 · 7.8 · 3.5 | 7.6 · 5.8 · 9.1 · 6.1 |

**The most frequent last words** in `m` or `g`, in ZL: at the end / inside. For those in `am` or `om`, three more counts of inner words: the same beginning and vowel, then `r`, `l` or `n` / the same beginning, then `y` / the same beginning alone.

- Hand 1: `dam` 16/11/380/31/0; `am` 7/1/84/0/0; `dom` 4/0/74/31/0; `om` 4/3/146/0/0; `otam` 3/3/26/12/1; `cheom` 2/3/91/69/0; `chom` 2/6/352/78/0; `cthom` 2/3/66/58/0; `kam` 2/0/23/13/0; `qokam` 2/1/21/16/3; `ram` 2/0/3/1/0; `sam` 2/0/26/1/0.
- Hand 2: `okam` 9/3/174/20/1; `dam` 8/4/254/42/0; `am` 7/2/263/0/0; `otam` 7/7/122/20/2; `qokam` 7/2/374/40/1; `olkam` 4/0/49/10/0; `cham` 3/1/13/13/0; `lom` 3/0/14/0/0; `ram` 3/0/19/0/0; `tam` 3/0/30/5/0; `aim` 2/0/263/0/0; `dag` 2/1.
- Hand 3: `am` 18/6/507/0/0; `alam` 8/1/8/2/102; `otam` 8/4/229/17/5; `qokam` 8/1/264/24/3; `okam` 7/3/244/8/0; `dam` 6/0/144/9/0; `om` 5/1/173/0/0; `oram` 4/0/10/0/67; `qotam` 4/2/76/8/1; `aram` 3/1/8/1/132; `dalam` 3/0/3/4/22; `lkam` 3/0/72/2/0.

## Added after the result

These counts are exploratory. They change no answer. Two values in a cell are ZL, then IT. Margins come from leaving out one folded sheet at a time, as in the protocol. Under *Compared with the closest words only* and in the second table of *First signs*, the sheets of the three hands make a single series, so the margins are slightly wider. [Program](apres_coup.py) · [Output](APRES_COUP.json)

Four other instances of the same assistant tried to break the result, each on its own: on the measure, on other gestures that could give the same answer, on the examples, and on what this project already knew. A fifth one then wrote its own program from this note alone, found the values of question 1 again, and checked their serious findings. No answer turned out wrong. Their work led to most of the counts below, and to the corrections that follow.

Five more read the texts. One of them computed the counts that this section held at that time again, from the note alone: the 1,135 values that did not come from random draws were all found again, and its own draws led to the same conclusions. The others found sentences that were false or said too much, a slip in this program (one value of the Latin poem moved by 0.1 point), and the weakness of the *non* for *y*. All this is corrected here. The counts that came from these readings (*Question 2, tried on other last words*, the second table of *First signs*, the draws that only look at the word before, the page in *Real verse*, and the passages with one word left free) were first made with the readers' own programs, then again with `apres_coup.py`. Both agree, up to chance for the random draws. Two more then read the corrected texts, before publication. No independent human has reviewed this work.

### Corrections to the text above

It was fixed before computing, and is kept as it was. Five sentences now need a correction.

- *Mot à sa place* was explained by "the beginning is the one expected here". This is too strong. The beginnings are tied to their place almost as much as those of the inner words, but they are not the same beginnings (see *First signs*).
- "If its beginning changed, it reads *not in its place*": only if it changed in most words. When it changes in about a quarter of them, the answer is mostly *undecided* (see *More simulated scribes*).
- "A quarter of these words, perhaps a third, may have been taken to finish the line." With the margins found, about a quarter, if the others are tied to their place like the inner words. It can be a little more if the others were chosen with care: with a third of the words taken at random, and the best placed of three elsewhere, the answer is still *mot à sa place* about 20 times in 100, against about 70 with a quarter (a reviewer's test, done again with another program).
- "They could also be all the words of one hand." With the word before as the clue, the last words are *in their place* in each hand taken alone. So this is not the case here.
- "A single gesture that touches the ending is recognised" (question 2). This was tried with inner words only. At the end of the line, most of the words in `y` are missed (see *Question 2, tried on other last words*). So the *non* for *y* does not show that they give less than a third of the words in `am`.

### A simple count

The same clues, without the model of the notes. A first sign is *favoured* at a place if its ratio `a` is above 1 there. Below: out of 100 words, those whose first sign is favoured by their place. In brackets, the mean of the same count if the first signs of the group were dealt at random among its places, hand by hand.

| | Clue | Three hands | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|---|
| inner words | word before | 65 (44); 65 (45) | 65 (51); 64 (51) | 68 (43); 68 (44) | 62 (41); 63 (42) |
|  | page | 62 (48); 61 (47) | 61 (45); 60 (45) | 65 (49); 64 (49) | 60 (48); 59 (46) |
| last words in `m` or `g` | word before | 64 (44); 64 (44) | 62 (47); 62 (48) | 67 (45); 65 (45) | 63 (41); 64 (41) |
|  | page | 61 (46); 61 (46) | 64 (42); 64 (44) | 70 (52); 69 (51) | 54 (45); 53 (43) |
| other last words | word before | 67 (46); 67 (46) | 64 (49); 64 (49) | 72 (44); 72 (45) | 64 (41); 65 (42) |
|  | page | 59 (45); 58 (45) | 53 (40); 54 (42) | 65 (48); 64 (48) | 60 (48); 57 (45) |

**Compared with the closest words only.** Each last word in `m` or `g` is now compared with the other such words of its page (for the word before), or of its sheet (for the page): 1 if its first sign is favoured at its place, 0 if not, minus the share of these other words whose first sign is favoured there. A word alone on its page or sheet is left out. The mean, in points:

- word before: 17.9 [11.5, 24.4]; 15.8 [9.4, 22.3], against 20.2 and 19.6 in the table above. The habits of the page do not explain this link;
- page: 3.1 [−0.1, 6.3]; 4.0 [0.7, 7.4], against 14.9 and 15.0. The clue called *page* is mostly a clue of the folded sheet.

For the other last words: 20.5 [17.1, 24.0]; 20.2 [16.4, 24.0] and 2.4 [0.8, 3.9]; 2.6 [0.7, 4.4].

### First signs

Out of 100 last words, those that begin with these signs. In brackets, those that would be expected from the word before: for each last word, the share of these signs among the inner words of the hand's other sheets that follow the same last sign.

| Begin with | | Three hands | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|---|
| `q`, `ch` or `sh` | in `m` or `g` | 21 (48); 20 (48) | 25 (48); 23 (48) | 15 (50); 16 (50) | 22 (47); 21 (47) |
|  | the others | 24 (49); 24 (48) | 24 (48); 24 (47) | 24 (50); 24 (50) | 26 (48); 24 (48) |
| `q` | in `m` or `g` | 8 (16); 8 (15) | 8 (11); 8 (11) | 7 (20); 8 (20) | 8 (16); 8 (16) |
|  | the others | 10 (17); 10 (17) | 6 (11); 6 (11) | 14 (23); 14 (22) | 13 (19); 12 (18) |
| `ch` or `sh` | in `m` or `g` | 12 (32); 12 (33) | 16 (37); 14 (38) | 7 (30); 8 (30) | 13 (31); 13 (31) |
|  | the others | 14 (32); 14 (32) | 18 (36); 18 (36) | 11 (28); 10 (28) | 13 (30); 12 (30) |
| `a`, `d`, `l` or `r` | in `m` or `g` | 41 (17); 42 (17) | 37 (15); 39 (15) | 40 (15); 43 (15) | 44 (19); 43 (19) |
|  | the others | 38 (16); 38 (16) | 36 (15); 36 (15) | 38 (16); 38 (15) | 42 (19); 44 (19) |

So the last words are not simply the words expected there with another ending: about 27 in 100 of those in `m` or `g`, and 24 in 100 of the others, begin otherwise (at least 23 and 21 with the margins, a reviewer's count done again). For the rest, this count cannot tell. Fewer than expected begin with `q`, `ch` or `sh`, and more with `a`, `d`, `l` or `r`. The last words in `m` or `g` share this with the other last words.

Part of the gap comes from the reference, which is all the inner words. Take only the last words in `am` or `om`, and compare them with the only inner words whose ending could have become `am` or `om`: those in the same vowel, then `r`, `l` or `n`. The gap is half as wide, and it stays (about 14 in 100 begin otherwise, at least 10 with the margin):

| Out of 100 last words in `am` or `om`, begin with | Seen | Expected, all the inner words | Expected, those in `r`, `l` or `n` | Gap with these |
|---|---|---|---|---|
| `q`, `ch` or `sh` | 21; 20 | 48; 48 | 35; 35 | −14 [−18, −10]; −15 [−20, −10] |
| `a`, `d`, `l` or `r` | 41; 42 | 17; 17 | 28; 27 | +12 [7, 18]; +15 [10, 20] |

The measure of question 1 does not see it, on purpose: it takes the first signs of the group as they are.

### Endings by place, with margins

Differences between two places, in points. The places are those of the table *Endings by place*, and the same words are left out. *Before a drawing* is any of these words with a drawing right after it, but the last of its line; the first word of a line is never one of them. This column is given if the hand has more than 100 such words. Here too, `ain` includes `an`.

| Ending | Hand | Last − second to last | Last of the paragraph − last | Before a drawing − second to last |
|---|---|---|---|---|
| `ain`, `ar`, `al` | 1 | 6 [0, 12]; 5 [−1, 11] | −5 [−14, 4]; −3 [−11, 5] | −2 [−7, 3]; −1 [−6, 4] |
|  | 2 | −14 [−20, −6]; −14 [−21, −7] | −4 [−13, 5]; −1 [−10, 9] | −21 [−31, −10]; −20 [−28, −13] |
|  | 3 | −23 [−29, −17]; −24 [−28, −19] | 9 [4, 14]; 8 [2, 15] | – |
| `ain` | 1 | 4 [−1, 9]; 3 [−2, 8] | 4 [−4, 11]; 4 [−3, 11] | −1 [−7, 5]; 0 [−6, 6] |
|  | 2 | −7 [−10, −4]; −8 [−11, −4] | −2 [−7, 4]; −1 [−6, 4] | −15 [−18, −12]; −14 [−17, −10] |
|  | 3 | −16 [−20, −11]; −16 [−20, −12] | 14 [10, 19]; 14 [9, 19] | – |
| `ar` | 1 | 0 [−2, 2]; −1 [−3, 2] | −4 [−6, −2]; −3 [−5, 0] | −2 [−5, 2]; −2 [−5, 1] |
|  | 2 | −6 [−11, −1]; −6 [−10, −2] | 0 [−4, 3]; 0 [−4, 5] | −5 [−14, 3]; −7 [−14, 0] |
|  | 3 | −8 [−13, −4]; −8 [−12, −4] | −1 [−4, 2]; −1 [−4, 2] | – |
| `al` | 1 | 2 [0, 5]; 3 [0, 5] | −5 [−8, −2]; −4 [−7, −1] | 1 [−2, 3]; 1 [−1, 3] |
|  | 2 | 0 [−2, 2]; −1 [−2, 1] | −2 [−6, 2]; 0 [−4, 3] | −1 [−5, 3]; 0 [−5, 5] |
|  | 3 | 1 [−2, 4]; 0 [−2, 3] | −4 [−8, −1]; −4 [−8, 0] | – |
| `or`, `ol`, `on` | 1 | −18 [−22, −15]; −20 [−23, −17] | 3 [−4, 9]; 2 [−5, 9] | −17 [−20, −13]; −17 [−21, −13] |
|  | 2 | 1 [−3, 4]; 0 [−4, 4] | 3 [−5, 11]; 2 [−5, 9] | 1 [−7, 8]; −3 [−10, 4] |
|  | 3 | −3 [−6, 1]; −3 [−6, 0] | 3 [0, 7]; 3 [0, 5] | – |
| `y` | 1 | 0 [−5, 5]; 2 [−3, 7] | 8 [−2, 17]; 5 [−4, 14] | 13 [7, 20]; 13 [7, 19] |
|  | 2 | −6 [−11, −1]; −6 [−10, −1] | 15 [0, 31]; 13 [0, 26] | 6 [−8, 20]; 8 [−6, 21] |
|  | 3 | −8 [−14, −2]; −7 [−13, −1] | 15 [7, 23]; 15 [6, 24] | – |
| `am` | 1 | 6 [3, 9]; 6 [2, 9] | −1 [−8, 5]; −1 [−7, 5] | 0 [−2, 2]; 0 [−2, 2] |
|  | 2 | 11 [6, 17]; 12 [6, 18] | −7 [−12, −2]; −8 [−13, −4] | 3 [−3, 9]; 2 [−4, 8] |
|  | 3 | 25 [21, 29]; 24 [21, 28] | −19 [−23, −15]; −18 [−22, −13] | – |
| other `m`, `g` | 1 | 5 [3, 8]; 5 [3, 7] | 0 [−5, 5]; 1 [−4, 5] | 0 [−2, 1]; 0 [−1, 1] |
|  | 2 | 3 [1, 5]; 3 [1, 5] | −2 [−5, 2]; −2 [−5, 1] | 0 [0, 0]; 1 [−1, 3] |
|  | 3 | 6 [4, 7]; 6 [4, 7] | −5 [−8, −3]; −5 [−7, −4] | – |

If `am` took the place of `ain`, `ar` or `al`, these endings should be missing where `am` comes, and come back where it does not.

- **Hand 3.** `ain` (mostly `aiin`) and `ar` go down when `am` goes up. At the end of a paragraph, `am` goes down and `ain` comes back. `ar` does not. Part of this is automatic: when `m` and `g` take 32 places in 100, every other ending loses about a third of its share. `ain` would go from 24 to 17, `ar` from 13 to 9, and `y` from 39 to 27. In fact `ain` goes to 9, `ar` to 5, and `y` to 31 only. So `ain` and `ar` are missing, and `y` is not. This fits `am` in place of `ain`, but it is no more than a clue.
- **Hand 2.** `ain` and `ar` go down as well, and more than the automatic part (19 to 12 instead of 16, 10 to 4 instead of 9), but do not come back at the end of a paragraph. `ain` is rarer still before a drawing, where `am` is less frequent than at the end of the line (4 % of the words, against 13 %).
- **Hand 1.** `ain`, `ar` and `al` are not missing. `or` and `ol` are, but they are missing just as much before a drawing, where `am` stays rare (2 % of the words). Nothing shows where its words in `m` come from.

The line ends have other habits of their own, so none of this is a proof. Question 2 has the same weakness: words in `am` that always ended so give the same answer (see *Witness*).

### Question 2, tried on other last words

The calibration only used inner words. Here, the real last words that end neither in `m` nor in `g` are put into `am`, so that what stands before is known. *y* should be read for the first group, *r, l ou n* for the second, *mot entier* for the third. Then, known mixtures of the first two: as many words as the hand has last words in `am`, drawn 100 times. ZL, then IT; the answers need both.

| Real last words, put into `am` | Read, in % | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| in `y`, `y` replaced | *y* | 41; 37 | 44; 44 | 37; 40 |
|  | *r, l ou n* | 36; 40 | 27; 28 | 35; 32 |
| in `ar`, `al`, `ain`, `r`, `l` or `n` replaced | *r, l ou n* | 91; 94 | 94; 93 | 78; 77 |
| all, `am` put after them | *mot entier* | 97; 96 | 98; 97 | 95; 96 |

| Known mixtures | Answer | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| 40 % from `y`, 60 % from `r`, `l` or `n` | *non* for *y* | 58 | 84 | 63 |
| | *surtout* for *r, l ou n* | 66 | 90 | 37 |
| 60 % from `y`, 40 % from `r`, `l` or `n` | *non* for *y* | 16 | 18 | 4 |
| | *surtout* for *r, l ou n* | 13 | 14 | 1 |

A whole word is recognised, and so is a word in `ar`, `al` or `ain`. A word in `y` is not: about 40 % are read as *y*, against 89 to 96 % in the calibration. Many of the last words in `y` are short (`dy`, `oly`, `oky`), and `dam` made from `dy` looks like an old `dar`. So the *non* for *y* is weak. *Surtout* for *r, l ou n* holds better: when only 40 % of the words come from them, it is seldom given.

### Small words joined

Some last words look like two words written without a space: `alam`, `oram`, `aral`, `dalam`. A *known word* is an inner word of the same hand and transcription that ends with `r` or `l` and has at least two signs. A *small run* is `a`, any number of `i`, then `r`, `l`, `n` or `m`. The two are *joined* when a usable word is made of a known word followed by a small run. They are *apart* when the small run is a usable word by itself and stands right after a known word, without a drawing between them. The first word of a line is never counted as joined, nor as a small run, but it can be the known word of a pair. A joined word counts even right after a drawing. Joined, out of all; no margin is given under 20 pairs.

| Joined, out of all | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| elsewhere in the line | 32/57, 56 % [35, 77]; 33/58, 57 % [35, 79] | 62/209, 30 % [18, 41]; 66/197, 34 % [23, 44] | 109/381, 29 % [20, 37]; 119/391, 30 % [22, 39] |
| of these, `am` | 1/1, 100 %; 0/2, 0 % | 0/3, 0 %; 1/3, 33 % | 6/11, 55 %; 8/11, 73 % |
| of these, `ar`, `al`, `ain`… | 31/56, 55 % [32, 78]; 33/56, 59 % [36, 82] | 62/206, 30 % [19, 41]; 65/194, 34 % [23, 44] | 103/370, 28 % [20, 36]; 111/380, 29 % [21, 37] |
| last word | 11/23, 48 % [25, 71]; 10/24, 42 % [21, 63] | 25/45, 56 % [38, 73]; 27/48, 56 % [39, 73] | 56/69, 81 % [70, 92]; 47/63, 75 % [65, 84] |
| of these, `am` | 2/5, 40 %; 2/6, 33 % | 11/18, 61 %; 12/19, 63 % | 37/44, 84 % [69, 99]; 31/39, 79 % [66, 93] |
| of these, `ar`, `al`, `ain`… | 9/18, 50 %; 8/18, 44 % | 14/27, 52 % [33, 71]; 15/29, 52 % [33, 71] | 19/25, 76 % [55, 97]; 16/24, 67 % [52, 81] |
| last word of the paragraph | 2/3, 67 %; 1/2, 50 % | 5/7, 71 %; 5/8, 62 % | 17/19, 89 %; 21/22, 95 % [84, 107] |
| of these, `am` | 0/1, 0 %; 0/1, 0 % | 1/1, 100 %; 1/1, 100 % | 4/4, 100 %; 5/5, 100 % |
| of these, `ar`, `al`, `ain`… | 2/2, 100 %; 1/1, 100 % | 4/6, 67 %; 4/7, 57 % | 13/15, 87 %; 16/17, 94 % |

In hand 3, the small run is joined far more often at the end of the line. Lack of space is probably not the reason: it is joined just as often at the end of a paragraph, where the line is almost always short. With a space put into all these joined words, and into those that open a line, everything being computed again, question 1 does not change for the three hands together:

| | Word before | Page | *r, l ou n* | *mot entier* |
|---|---|---|---|---|
| three hands | 102 [89, 115]; 98 [86, 111] | 108 [90, 126]; 97 [77, 117] |  |  |
| hand 1 | 88 [53, 122]; 94 [59, 129] | 117 [80, 154]; 99 [48, 150] | 73 [56, 89]; 82 [61, 104] | 6 [−1, 12]; 0 [−1, 1] |
| hand 2 | 103 [71, 136]; 97 [71, 122] | 98 [57, 138]; 95 [59, 131] | 80 [70, 90]; 78 [69, 87] | 3 [0, 7]; 4 [−3, 10] |
| hand 3 | 107 [89, 125]; 101 [77, 124] | 110 [75, 146]; 98 [60, 135] | 74 [59, 88]; 72 [55, 88] | 1 [−1, 3]; 1 [−1, 2] |

Hand 3 would then be *in its place* with both clues, and *r, l ou n* would be *surtout* before its `am`. Hand 1 would be *undecided* with the page. The official answers stay as they are.

### How firm the answer is

The three hands together, then two of them, with other weights or without some last words. The bottom of every margin stays above 50 (the lowest is 51.1).

| Last words in `m` or `g` | Word before | Page |
|---|---|---|
| three hands, weights 40, 200 and 100 instead of 20, 100 and 50 | 95 [81, 109]; 90 [77, 103] | 97 [78, 116]; 94 [76, 111] |
| three hands, weights 10, 50 and 25 | 94 [80, 107]; 88 [75, 101] | 96 [76, 116]; 94 [74, 114] |
| three hands, without `dam` and `am` | 100 [85, 114]; 94 [78, 110] | 98 [79, 118]; 100 [81, 120] |
| three hands, without the words that begin with `q` | 90 [74, 106]; 83 [69, 98] | 95 [76, 115]; 93 [73, 113] |
| three hands, words in `m` only | 95 [80, 110]; 89 [75, 102] | 92 [70, 115]; 93 [74, 112] |
| three hands, words of five signs or more | 99 [76, 123]; 88 [67, 109] | 86 [51, 120]; 82 [51, 112] |
| three hands, words of two to four signs | 92 [72, 112]; 88 [68, 107] | 106 [81, 131]; 109 [79, 139] |
| two hands, without hand 1 | 97 [80, 113]; 88 [73, 103] | 89 [62, 116]; 91 [71, 111] |
| two hands, without hand 2 | 95 [79, 110]; 93 [76, 111] | 96 [71, 121]; 92 [66, 117] |
| two hands, without hand 3 | 90 [67, 113]; 86 [68, 105] | 105 [82, 128]; 100 [74, 126] |

### More simulated scribes

The middle value for the three hands together, and the reading of the two clues together. The *best placed* word is the one that suits best the two clues, except in the two lines that say otherwise.

| What the simulated scribe does | Word before | Page | Reading of the three hands, in % |
|---|---|---|---|
| keeps the best placed of two inner words in `m` or `g` (40 books) | 89; 89 | 106; 104 | *mot à sa place* 80, *indécis* 20 |
| keeps the best placed of two real last words, at the real places (100 draws) | 70; 72 | 90; 88 | *indécis* 58, *mot à sa place* 42 |
| keeps the best placed of three real last words, at the real places (100 draws) | 107; 109 | 136; 134 | *mot à sa place* 97, *mot choisi pour sa place* 3 |
| the same, looking only at the word before | 135; 138 | 10; 7 | *mot accordé à son voisin* 90, *indécis* 10 |
| the same, with words of the same sheet only | 135; 136 | 90; 80 | *indécis* 53, *mot à sa place* 47 |
| replaces `r`, `l` or `n`, and changes the beginning of 23 % of the words too (40 books) | 71; 74 | 83; 79 | *indécis* 70, *mot à sa place* 30 |
| *the manuscript, on the same 418 lines* | 91; 89 | 97; 91 | *mot à sa place* |

- *Two inner words*: the gesture of the calibration called *the best placed of three words*, with two. As there, the word that is kept has the highest product of the ratios `a` of the two clues in ZL. With 40 books, 80 % can stand for about 64 to 91 %; a reviewer found 89 % with 240 books. Hands 1, 2 and 3 alone then read *mot à sa place* 18, 8, 10 times in 100.
- *Two or three real last words, at the real places*: only the lines that both transcriptions read as followed and as ending with `m` or `g`. For each of these places, two or three of the *other* such words of the same hand are drawn, and the one with the highest product of the ratios `a` (two clues, or the word before alone; two transcriptions) is set there. In one line, the words are drawn from the same folded sheet only, and a word alone on its sheet stays. The other last words stay. There is no check on doubtful spaces here.
- *The beginning changed too*: `r`, `l` or `n` is replaced as in the calibration. Then, six times in ten, a first sign `q` is dropped, or a first sign `ch` or `sh` becomes `d`, `a` or `l`, in the words of three signs or more.

So a light choice is enough to read *mot à sa place*, if it follows the habits of the page as well as the word before. If the scribe only listens to the word before, the reading is *mot accordé à son voisin*, unless the words come from the same sheet. In the calibration, the best placed of three *inner* words in `m` or `g` read *mot choisi pour sa place* 70 times in 100, and *mot à sa place* 30 times. With real last words, it is 3 and 97. So the absence of the reading *mot choisi pour sa place* says nothing against a choice.

### Real verse

Can words have endings of their own at the end of the line, and still suit their place, when nobody changed them? A medieval poem in Latin, *Macer floridus*, from [the copy already in this repository](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), was read as if it were the manuscript: a verse is a line, a letter is a sign, a plant is a page, and four plants in a row are a folded sheet. Accents are removed. The first verse of each plant is left aside. The endings of one to three letters were kept if at least 25 last words have them, in longer words, and if they are at least three times as frequent there as in the inner words (one being added to their number inside): `-das`, `-em`, `-eto`, `-gat`, `-jus`, `-lis`, `-lit`, `-rem`, `-res`, `-rum`, `-sta`, `-ti`, `-to`, `-vum`. Of the 2,115 last words, 597 have one of them. They keep 136 [128, 145] % of the link with the word before, and the other last words 126 [121, 132] %. Nobody changed these endings: the words were chosen.

Two limits. The page cannot be tried here: the inner words of the poem keep only 15 % of the link that is foreseen with it, and the two parts are 116 [−64, 295] and 14 [−80, 107]. And the contrast is weaker: these endings close 28 % of its last words and 7 % of its inner words, against 20 and 1 % for `m` or `g` in the manuscript (ZL).

### Reviewers' checks

Their programs are not in this folder.

- **Chance.** When the last words in `m` or `g` of a hand are dealt at random among their places, 10,000 times, their first signs never suit the word before as well as in the manuscript, in any of the three hands.
- **Another measure.** Counting only the pairs "last sign, first sign" that the inner words favour or avoid, the last words in `m` or `g` keep 92 % [78, 107] of the link in ZL and 89 % [75, 103] in IT.
- **Moved to another line of the same sheet**, these words keep most of the link with the page (80 to 84 % in ZL, 77 or 78 % in IT, with two programs), and almost nothing of the link with the word before (5 to 14 %).
- **Other beginnings: changed, or other words?** If a scribe changed first signs at random until the last words began as they do, the part of the link would fall to about 50 for the word before and 60 for the page, and the answer would be *undecided* 100 times in 100. If other words were taken, tied to their place, it would stay near 100. So the last words are more likely another mixture of words than inner words with a changed beginning.
- **A changed beginning in fewer words.** In 10 to 12 % of them, the answer stays *mot à sa place* 76 to 79 times in 100. In 21 to 24 %, 21 to 29 times.
- **A line broken on purpose after a word in `m`** is not the main explanation. Such lines would differ from their neighbours by about 1.7, 2.7 and 3.7 words (hands 1, 2, 3). They differ by 0.9, 1.2 and 1.7, like the other lines (1.2, 1.2 and 1.7).
- **The same two words, then the same beginning,** with `r`, `l` or `n` inside the line and `m` at its end: 11 cases in ZL and 13 in IT, for about 5 expected by chance. This is a little more than chance, and a well-chosen word would do the same.

### Words and their relatives

**Different words.** Out of all the last words, 61 % of those in `m` or `g` are not among the inner words of the same hand (ZL), against 31 % of the others. If the words next to a drawing are counted as inside too, 59 and 30 % (a reviewer's count).

| Last words: all, different, not among the inner words (ZL; IT) | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| in `m` or `g` | 122, 86, 72; 119, 82, 65 | 122, 70, 76; 127, 73, 78 | 190, 108, 116; 191, 104, 104 |
| the others | 724, 400, 225; 726, 388, 217 | 639, 317, 172; 642, 318, 168 | 395, 278, 152; 401, 271, 149 |

- **Relatives on the page.** The last words in `am` or `om` (379 and 394) whose beginning and vowel also stand on another line of the page, inside, before `r`, `l` or `n` (`qokam`, `qokar`): 47 (43); 50 (44) %. In brackets, the mean if these words were dealt at random among the line ends of the hand. Such pairs prove very little.
- **An old bet.** [Study 59](../2026-11-18-dam-en-fin-de-ligne/RAPPORT.md) had bet that long words in `da`… would end with `m` at the end of the lines of the last quire, and seldom inside. Its count left out the words in `dain`, `daiin`… With them (folios 103 to 116, any hand, in the paragraphs, words that ZL and IT read alike once matched as in the calibration, made of at least one sign, `da`, any number of `i`, then `r`, `l`, `n` or `m`; the first word of the line is left out), `m` comes 26 of 52 times at the end of the line, and 9 of 416 inside. Without the last lines of paragraphs, it comes 25 of 37 times. Words where something else follows `da` (`chdaly`, `okeedaram`) are left out. After `da`, at the end: `m` 26, `in` 8, `iin` 7, `l` 5, `r` 3, `iiin` 1, `im` 1, `n` 1. Inside: `iin` 127, `r` 113, `in` 82, `l` 68, `ir` 14, `m` 9, `iiin` 3. The habit is clear, but it was already known, and no threshold had been fixed.
- **No long passage comes twice.** To see a word change at the end of a line, one would need the same passage twice, with a word in `m` or `g` at the end of a line on one side, and another word there, not at the end of a line, on the other. In the paragraphs, all hands, each passage taken within one page and without doubtful signs, with this word left free: 18 and 16 passages of four words, none of five. Four words are too few to be sure that they are the same passage. Word for word, the last one included, and with the spaces as they are: 163 and 134 sequences of three words stand at least twice, 1 and 2 of four words, none of five. In 10 and 7 of the sequences of three words, the copies are not all cut at the same place by the end of a line (a copy may not be cut at all). This happens in none of the longer ones. With the spaces left aside, the longest sequence cut at two places has 23 signs, in both transcriptions: `olchedy / qokain olshey qokain` at f75v.46 and `ol chedy qokain olshey qokain /` at f80v.31 (`/` marks the end of a line). Both words at the end of a line kept their ending there. Outside the paragraphs, the circle of f57v repeats the same series of 17 single signs four times.

## Reproduce

Python 3.9 or later, standard library only, no network, from the root of the repository.

```sh
python3 -B research/2026-12-24-dernier-mot/fin.py etalonner --verifier
python3 -B research/2026-12-24-dernier-mot/fin.py mesurer --verifier
python3 -B research/2026-12-24-dernier-mot/recompte.py
python3 -B research/2026-12-24-dernier-mot/apres_coup.py --verifier
```

The calibration takes about five minutes on four cores, and must print `ETALONNAGE.json identique`. The next two commands take less than a minute each and compare with `RESULTAT.json`, which `fin.py mesurer` writes. The last one takes about a minute on four cores and must print `APRES_COUP.json identique`. `recompte.py` recomputes everything from this note alone, with its own reader and its own search for the mixture, then compares.

## Credits

Programs and texts: Claude (Anthropic), an AI assistant. The second program was written by another instance of Claude, which saw this note and copies of the text whose last words had been replaced by simulated ones, not the first program. Others criticised the plan, the first program and the texts: they are the *reviewers* of this note. No human has reviewed them. Transliterations: ZL by René Zandbergen and Gabriel Landini, IT by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). Latin poem: *Macer floridus* (*De viribus herbarum*), from Latin Wikisource and *Corpus Corporum*, University of Zurich, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ([source and changes](../2026-11-18-opcheor-paralleles/latin/SOURCE.md)).
