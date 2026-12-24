# An added sign at the start of the line?

**Fixed before computing, 24 December 2026 UTC.** [Protocol, in French](PROTOCOLE.md) · [Program](ajoute.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

## Question

`d`, `y` or `s` opens 42 to 57 % of the lines, the first line of each paragraph left aside, but only 7 to 22 % of the words inside lines (rule 4, counted in [study 163](../2026-12-22-regles-des-scribes/METHODS.md)). Call **surplus** the lines opened by these signs beyond the ordinary share. Where does it come from?

- **Added** (*ajouté*). The sign was put before an ordinary word: `chedy` gives `dchedy`.
- **Changed** (*changé*). It replaced the first sign of an ordinary word: `chedy` gives `dedy`.
- **Already so** (*déjà ainsi*). It is an ordinary word that began with this sign, chosen by the scribe or called for by the text: `daiin`.

What follows the opening sign tells them apart. If the sign was added, one should find whole ordinary words behind it. If it was changed, words that have lost their first sign. Otherwise, the usual endings of the words in `d`, `y` or `s`.

1. **By hand**, 1, 2 and 3. This is the main question.
2. **By sign**, `d`, `y` and `s`, the three hands together.
3. **After a drawing**, hand 1. The text resumes to the right of a drawing, and `d`, `y` and `s` are frequent there too. Hand 2 has too few such words: its figures are given without an answer. Hand 3 has almost none.

## Reading

`ajoute.py` reads the text with `regles.py`, the reader of study 163. In full, so that it can be written again:

- **Files.** ZL is `voynich_20261028/data/ZL3b-n.txt` and IT is `voynich_20261028/data/IT2a-n.txt`. The [calibration file](ETALONNAGE.json) gives their SHA-256.
- **Pages.** A line such as `<f1r>  <! $Q=A $P=A $F=a $B=1 … $H=1 …>` opens a page. The *folded sheet* is the value of `$Q` followed by the value of `$B`, or by the page name if there is no `$B`. The hand is the value of `$H` (numbering of Lisa Fagin Davis). A tag `<@H=x>` inside a text line sets the hand from that line on, until the next page.
- **Lines.** A text line is `<page.number,PTT>  text`, where `P` is one character and `TT` two. Only `TT` equal to `P0` is kept. `<%>` marks the first line of a paragraph.
- **Cleaning,** in this order. `<->` and `<~>` become `|`, a drawing. Every other `<…>` is removed. `[a:b]` becomes `a`, what stands before the first colon. `@123;` becomes `*`. Braces, apostrophes and white space are removed.
- **Words.** The text is cut at `.`, at `,` (a doubtful space) and at `|`. Empty pieces are dropped. Between two pieces that are kept, the strongest separator met is kept, in the order `.` < `,` < `|`. Separators before the first piece or after the last one are ignored. A *word* is a piece between two separators, even a doubtful one.
- **Signs.** `cth`, `ckh`, `cph`, `cfh`, `ch` and `sh` are one sign each, read from left to right, longest first. So is any other letter from `a` to `z`, `*` and `?`. Anything else is ignored.

A word is *usable* if it has at least two signs and neither `*` nor `?`.

An **ordinary line** is by hand 1, 2 or 3, has at least three words, does not carry `<%>`, and has a place marker `P` other than `=` (36 lines, mostly beside the lone letters in the margin of f49v and f76r). Everything below is done separately for each hand and each transcription, on its ordinary lines only (except the list of words already known, see *Two warnings*): "the words of a page" are those of this hand on this page. Words are always counted with their repeats.

- **Inner words** are the usable words that are neither the first nor the last of their line and have no drawing on either side. They stand for ordinary words.
- **Opening words** are the first words of the lines, when they are usable, whether or not a drawing follows. For question 3, they are the usable words that follow a drawing without being the last of their line.

## Surplus

The **ordinary share** of `x` on a page is the share of its inner words that begin with `x`. If the page has fewer than 10 inner words, those of its folded sheet are used (and the share is 0 if there is none).

For each sign `x`, let `n_x` be the number of opening words that begin with `x`. The surplus is `S_x = n_x − Σ share_x(page)`, where the sum runs over all the opening words, whatever their first sign. The results give `Σ n_x` as *ouvertures* and `Σ S_x` as *surplus*.

A single-sign word at the start of a line is not usable, so it counts nowhere. These words are frequent inside lines (`s`, `y`, `d`), and so are `d`, `y` and `s` next to a drawing. Study 163 counts both. This is why the ordinary shares found here, 17.6, 10.7 and 5.8 % of the inner words for hands 1, 2 and 3 in ZL, are under its 7 to 22 %.

Subtracting the ordinary share supposes that a word that already began with `d`, `y` or `s` was left alone. A sign that opens no line at all still counts in `S_x`, with its ordinary share.

## Three explanations, three probabilities

Take an opening word `x r`, on the folded sheet `f`. The **rest** `r` is what follows its first sign. The inner words of the hand on its *other* sheets give three lists:

- *added*: all these words, whole;
- *changed*: the rests of those that do not begin with `x`;
- *already so*: the rests of those that begin with `x`.

Each list `M`, of `N` items, gives the probability of `r`:

`P(r) = (c(r) + 200 q(r)) / (N + 200)`

Here `c(r)` is the number of times `r` stands in the list, and `q(r)` is the probability of its chain of signs. Write `r` between a start mark and an end mark. Then `q(r)` is the product, over its successive pairs `(u, v)`, of `(C(u, v) + 0.1) / (C(u) + 0.1 K)`. `C(u, v)` counts the pair in the list, and `C(u)` counts `u` as the first member of a pair. `K` is the number of different second members seen in the list, the end mark being one of them, plus one.

So a rest never seen before is judged by its chain of signs. The weight 200 is the same for the three lists. In the simulated books below, weights of 50 and 500 move the middle readings by 8 points at most. The exceptions are the five traps made of ready-made words followed by `ch` or `sh` (up to 27 points); there, it is the second warning that holds the answer back.

The *added* list keeps the words that begin with `d`, `y` or `s` themselves, and the *changed* list those that begin with one of the two other signs. A few words such as `ydaiin` suggest that a sign was sometimes put before them. If it never was, these words only dilute the two lists. On a simulated text, leaving them out moved the parts by 3 points at most by hand, about 4 by sign, and up to 10 after a drawing.

## Shares

For each sign `x`, look for the mixture of the three probabilities, `a P_added + b P_changed + (1 − a − b) P_already`, that makes the rests of all its `n_x` opening words most likely, with `a`, `b` and `1 − a − b` at least 0. The program climbs by expectation-maximisation, from equal shares (or, when a sheet is left out, from close to the full result), until the moves of `a` and `b` add up to less than one ten-millionth, or for 2,000 steps.

Among the `n_x` lines, some would open with `x` anyway. They are already-so words. So the added and changed ones are related to the surplus only. The three **parts**, in % of the surplus, are

`100 Σ a n_x / Σ S_x`, `100 Σ b n_x / Σ S_x`, and 100 minus these two,

where the sums run over the three signs (questions 1 and 3), or over the three hands for one sign (question 2). A part can fall slightly under 0 or above 100. It does so more clearly if the sign was also put before words that already began with `d`, `y` or `s` (`daiin` gives `ydaiin`).

## Margin

Leave out one folded sheet at a time, among those that hold at least one opening word, whatever its first sign. Compute the parts again, `a` and `b` included. The probabilities are not learned again: a sheet that is left out still helps to know the ordinary words of the others. With `g` such sheets in a hand and `m` the mean of the `g` results, the variance is `(g − 1)/g × Σ (result − m)²`. For question 2, the variances of the three hands are added; each time, one sheet of one hand is left out and the two other hands stay whole. The margin is the value ± `t √variance`, where `t` is the 97.5 % point of Student's law with as many degrees of freedom as there are such sheets, minus one per hand. (For question 2, a finer count of these degrees could widen the margins by a few hundredths of their size.)

`t` comes from `z + (z³ + z)/4n + (5z⁵ + 16z³ + 3z)/96n² + (3z⁷ + 19z⁵ + 17z³ − 15z)/384n³`, with `z = 1.959964` and `n` degrees of freedom. Nothing is drawn at random, so another program must find the same figures.

## Two warnings

The three explanations suppose that the opening words are made like the words inside lines. Two counts watch over this. Both compare what is seen with what the mixture predicts.

- **Unknown rests** (*restes inconnus*). A rest is *known* if it stands in at least one of its three lists. A scribe who used rare words, or words of another kind, leaves too few known rests. For each sign `x`, count the known rests among the `n_x` opening words. The number expected is the sum, over these `n_x` words, of `a h_added + b h_changed + (1 − a − b) h_already`. Here `h_added`, `h_changed` and `h_already` are the shares of known rests among the inner words of the same sheet, once turned into `x r` in three ways: `x` put before each word that does not begin with `d`, `y` or `s`; `x` put in place of the first sign of these same words; the words that begin with `x`, as they are. Each of the three is looked at on its own: if the sheet has no word of that kind, the share is taken over the words of that kind on all the sheets of the hand, each word being judged by the lists of its own sheet (and it is 0 if there is still none).
- **Words already known** (*mots déjà connus*). Some opening words that the mixture reads as *added* or *changed* are also written elsewhere, whole, with their `x`. Chance alone gives a few. A scribe who took ready-made words leaves too many, even when their rests look like whole words. A word is *already known* if it is usable and the hand also writes it in its paragraphs, on any sheet, anywhere but at the start of a line or right after a drawing. Here all the lines kept in *Reading* count, ordinary or not: a word inside a line, at its end, before a drawing or in the first line of a paragraph is known. For each opening word `x r`, the chances of the three explanations are `p_added`, `p_changed` and `p_already`: `a P_added(r)`, `b P_changed(r)` and `(1 − a − b) P_already(r)`, divided by their sum. Over the `n_x` opening words, three sums are taken:
  - `L`, of `p_added + p_changed`: the number of words read as added or changed. It is `(a + b) n_x`;
  - `V`, of the same thing, but only over the words `x r` that are already known;
  - `E`, of `p_added k_added + p_changed k_changed`: the number that chance would give. Among the inner words of the hand that begin with the same sign as `r`, `k_added` is the share of those that give a word already known once `x` is put before them. Among the inner words of the hand that do not begin with `x` and whose second sign is the first sign of `r`, `k_changed` is the share of those that do so once `x` takes the place of their first sign.

If there is no such word, `k` counts as 0. In % of the surplus, the two **excesses** are

`100 Σ (expected − known) / Σ S_x` for the rests, and `100 L (V − E) / (L − E) / Σ S_x` for the words,

where `L`, `V` and `E` are first summed over the same signs or hands as the parts. The second one is 0 if chance explains the known words, and the whole of `L` if they are all known. (If `L − E` is under one billionth, as when `L` is 0, this second excess counts as 0.) Their margins are found in the same way. When a sheet is left out, `a` and `b` are computed again, but not the shares `h` and `k`, nor the lists of known rests and known words.

These margins are given for information only. What an excess does depends on its value, in % of the surplus, before any rounding. Each of the two is compared with the limits on its own.

- **Up to 10** (included), it is ignored.
- **Above 10,** all of it is taken into account. Words with an unknown rest could belong to any of the three explanations, or to none of them: every margin is widened by the excess, on both sides. Words known too often were probably *already so*: the bottoms of *added* and *changed* go down by the excess, and the top of *already so* goes up by it.
- **Above 20,** it also blocks answers (see *Decision*).

If both are above 10, the amounts are added. ZL and IT are treated separately. The results give the margins of the three parts before this change.

## Decision

For each of the three parts, take the lowest bottom and the highest top of the margins, once changed by the warnings, in ZL and IT, before any rounding.

| Answer | Condition |
|---|---|
| *surtout*, "mostly" | the bottom is above 50 |
| *oui*, "yes" | the bottom is above 100/3 |
| *non*, "no" | the top is under 100/3 |
| *indécis*, "undecided" | anything else |

**Blocked answers.** If the excess of unknown rests is above 20 in ZL or in IT, the three answers are *indécis*. If the excess of words already known is above 20 in ZL or in IT, *added* and *changed* cannot get *oui* or *surtout*, and *already so* cannot get *non*: such an answer becomes *indécis*.

One third is what each explanation would get if the three counted equally. "No" therefore means "less than a third of the surplus", not "never". Where the surplus is not above 0, in ZL or in IT, there is nothing to explain, and the three answers are *indécis*.

**One check** can only withdraw an answer. In ZL, everything is repeated without the words that touch a doubtful space (*espaces sûrs*). Inner words with a doubtful space on either side are left out everywhere: from the ordinary shares, before counting whether the page has 10 inner words, from the lists, and from the shares `h` and `k`. An occurrence that touches one does not make a word already known. Opening words followed by a doubtful space are left out too, from `n_x` and from the sum of the ordinary shares; a sheet that has no opening word left is no longer counted among the sheets. IT marks no doubtful space, so it has nothing to check.

This reading, with its own warnings, gives its own answers, by the same rules and in ZL alone. If it says the contrary of the main answer (*non* against *oui* or *surtout*, or the reverse), the answer becomes *indécis*. An *indécis* in the check withdraws nothing, even if it comes from a warning.

## Figures without an answer

They are computed for hands 1, 2 and 3 at the start of lines, in both transcriptions, and are descriptions, not tests.

- **Each sign in each hand:** the three parts with their margins.
- **Missing and found again.** Words are sorted by first sign: `a`; `ch` or `sh`; `cth`, `ckh`, `cph` or `cfh`; `k` or `t`; `p` or `f`; `o`; `q`; `l` or `r`; `e`; then `a`, `k` and `t` together; and `d`, `y` or `s`. A few rare first signs are in no class. For each class:
  - *expected* (*attendus*) is the sum, over all the opening words, of the ordinary shares of its signs on their page, and *seen* (*vus*) is the number of opening words that begin with them;
  - *missing* (*manquants*) is expected minus seen;
  - *behind an added sign* (*derrière un signe ajouté*) is the sum of `p_added` over the opening words in `d`, `y` or `s` whose rest begins with a sign of the class;
  - the *gap* (*écart*) is missing minus behind.

  The last three are in % of the surplus of the hand, each with the half-width of its margin, found as for the parts: when a sheet is left out, the surplus and `p_added` are computed again. If the scribe added the sign before ordinary words, the gap should be close to 0 in every class but the last, where it cannot be. If *added* gets *non* in a hand (question 1), the report will give the gap of `a`, `k` and `t` together in that hand next to the answer: the measure hardly sees a sign added before these words (see *What it cannot tell apart* below).
- **The 25 most frequent opening words** in `d`, `y` or `s`, by number, then in alphabetical order, sign by sign. For each: how often it opens a line, how often it is an inner word, how often its rest is one (always 0 for a rest of one sign, which is not usable), and the mean of `p_added`, `p_changed` and `p_already`, in whole %.
- **Single signs,** as words of their own: how often each one opens an ordinary line, and how often it stands neither first nor last in one, a drawing beside it or not. They are listed by the first number, then in alphabetical order. Unreadable signs are left out, and so is a sign that stands alone only at the end of lines.

In the results, a figure with a margin is written `[value, bottom, top]`, or `[value, half-width]` in the table of missing words, with one decimal. Known rests, seen then expected, are also given in % of the openings, `Σ n_x`. The words already known, `V` then `E`, are given in % of `L` (0 and 0 if `L` is not above 0.05 word).

## Can it answer? Simulated scribes

`ajoute.py etalonner` writes books in which the gesture of the scribe is known, and passes them through the whole measure. It reads the inner words and the percentages published by study 163. It uses no real opening word: replacing them all by invented ones leaves every simulated book unchanged (checked).

- **Places.** One opening word for each ordinary line of ZL (or for each place after a drawing), on its real page.
- **Words.** At each place the scribe is about to write a word, drawn at random from the inner words of the page (of the folded sheet if the page has fewer than 10). If it begins with `d`, `y` or `s`, it stays. Otherwise, with a fixed chance for each sign, the line must open with `d`, `y` or `s`, and the gesture decides how. The chance is set so that the surplus of each sign equals the published one: its share at line starts minus its share inside lines, in ZL. After a drawing, study 163 gives only the total for the three signs, which is shared out as at line starts.
- **Two transcriptions.** Inner words of ZL and IT are matched line by line (Python's `difflib`, the opening words being hidden). The scribe draws a pair, and each transcription reads its own version. So their disagreements inside lines are carried to the line starts. Study 163 counts the single signs too, which the measure leaves aside. So the surplus that will be measured can differ a little from the simulated one.
- **Gestures.** Unless stated otherwise, words are drawn from the page, or from the sheet, then from the whole hand, if the page has none that fits. So a word that was already so is always one of the inner words, except in the three gestures that say otherwise (new words, words from elsewhere, words from all the text). In the real text some may be written at line starts only, and the second warning would not see them.
  - *Added*: before the word that was coming; before a short word (weight `1/length²`), a rare one (weight `1/frequency`), a new one made sign by sign from the two signs before, or only a word in `a`, `ch` or `sh`; or with the opening sign drawn according to the sign that follows it in ordinary words ("matched sign").
  - *Changed*: in place of the first sign of the word that was coming, of a word in `o` only, or of a word in `ch` or `sh` only.
  - *Already so*: any ordinary word in `x`, or rather a long one (weight `length³`), a rare one, a new one, one whose second sign is `ch`, `sh` or `a`, or one whose rest is a frequent word (weight: the frequency of the rest). The last two are drawn from the sheet.
  - *Mixtures*: line by line in fixed proportions, or one gesture on one folded sheet and the other on the next.
  - *Traps*, which break an assumption of the measure. *Added*, but only before one kind of word: in `ch` or `sh`, in `q`, in `o`, in `a`, in `k` or `t`; or only where it makes a word known with that sign inside the lines (`aiin` gives `daiin`); or two signs at once; or a short word in `d`, `y` or `s` joined to the next one. *Changed*, but only in words in `q`, in `l`, or in `l`, `k` or `t`; or `qo` replaced as a whole; or only where the rest is itself a word; or only where this makes a word known inside the lines. *Already so*, but only words followed by `ch` or `sh`, drawn from the same sheet, from the inside of the lines of the hand, or from all its text; or words taken from the places that the measure leaves aside (first lines of paragraphs and last words of lines). And five mixtures in which one fourth or three tenths are added, while the rest is easily taken for added words: already-so words followed by `ch` or `sh` from the same sheet (the sign being added one time in four, or on one sheet in four), or followed by `ch`, `sh` or `a`, or rare; or words changed in `l`, `k` or `t` only. In a last mixture, two signs are added at once on one sheet in two, and the rest is already so.
  - *Cut word*: the end of an ordinary word of the sheet or of the hand, cut before an inner `x`.
  - *Blind spots*, four scribes built on purpose. The first adds the sign before every coming word in `a`, `k` or `t`, and only there. Which sign depends on what is usual before that letter (`d` before `a`, `y` before `k` and `t`, most of the time). The rest of the surplus is already so. The second adds `y` before words in `k` or `t` only, and `d` and `s` before any word. The third writes `y` in place of `o` only, while the words in `d` and `s` are already so. The fourth changes only the words whose second sign is `ch` or `sh`, such as `tchedy` or `lchedy`.

Each case has 40 books per hand (seed 20261224). All figures are in [ETALONNAGE.json](ETALONNAGE.json).

An answer is *false* if it says *oui* or *surtout* for a share under one third, *surtout* for a share under one half, or *non* for a share above one third. The three answers of a book are *right* if none is false and none is *indécis*.

Here are the middle readings in ZL, hands 1 / 2 / 3, in % of the surplus, and the answers given in at least 10 % of the books of at least one hand.

| Gesture | Added | Changed | Already so | Unknown rests | Known words | Answers for added · changed · already so, % of books |
|---|---|---|---|---|---|---|
| added | 93/96/92 | 11/5/6 | −5/1/2 | 0/−1/0 | 8/3/2 | mostly · no · no: 100/100/100 |
| added, short words | 89/84/84 | 14/6/6 | −3/10/10 | −7/−5/−6 | 16/9/4 | mostly · no · no: 65/88/100; ? · no · ?: 18/0/0 |
| added, rare words | 75/71/73 | 20/17/16 | 4/14/12 | 38/40/44 | −6/−9/−5 | ? · ? · ?: 100/100/100 |
| added, new words | 95/96/93 | 12/6/7 | −4/−1/1 | 0/1/1 | 9/6/4 | mostly · no · no: 100/100/100 |
| added, before `a`, `ch` or `sh` | 102/94/91 | 3/1/1 | −5/6/8 | −4/−2/−1 | 12/7/2 | mostly · no · no: 95/88/100; mostly · no · ?: 0/10/0 |
| added, matched sign | 86/86/85 | 6/5/4 | 7/9/10 | 2/0/0 | 6/3/1 | mostly · no · no: 98/100/100 |
| changed | 9/4/5 | 97/100/94 | −5/−4/1 | 0/−1/−1 | 10/4/3 | no · mostly · no: 98/100/100 |
| changed, `o` only | 13/4/4 | 61/90/73 | 27/6/23 | −2/1/1 | 9/4/1 | no · mostly · no: 2/100/62; no · yes · ?: 68/0/0; no · mostly · ?: 8/0/38; no · ? · ?: 22/0/0 |
| changed, `ch` or `sh` only | 4/1/1 | 102/110/101 | −7/−11/−2 | −2/−2/−1 | 16/8/4 | no · mostly · no: 85/100/100; no · ? · ?: 12/0/0 |
| already so | 11/8/10 | 9/4/6 | 80/88/85 | −2/−1/−3 | 20/12/16 | no · no · mostly: 95/100/100 |
| already so, long words | 12/13/12 | 8/5/5 | 81/84/83 | 1/3/1 | 20/16/17 | no · no · mostly: 98/88/82; ? · no · mostly: 0/12/18 |
| already so, rare words | 16/20/17 | 13/9/13 | 72/71/70 | 4/7/2 | 28/30/30 | ? · no · yes: 5/52/42; no · no · mostly: 62/5/28; ? · no · mostly: 12/10/28; ? · ? · yes: 0/25/2; no · ? · mostly: 10/0/0 |
| already so, new words | 7/6/5 | 9/2/3 | 84/92/92 | 0/−2/1 | 8/2/0 | no · no · mostly: 100/100/100 |
| already so, followed by `ch`, `sh` or `a` | 24/17/25 | 7/0/2 | 67/83/72 | −4/−3/−4 | 33/17/28 | ? · no · mostly: 32/82/72; ? · no · yes: 60/5/28; no · no · mostly: 2/12/0 |
| already so, with a common rest | 24/13/15 | 10/1/1 | 66/87/84 | −12/−7/−8 | 34/13/16 | no · no · mostly: 10/90/92; ? · no · yes: 60/0/0; ? · no · mostly: 18/10/8 |
| added 1 time in 2, else already so | 55/53/56 | 9/4/6 | 37/44/40 | −1/−1/−2 | 13/8/10 | yes · no · ?: 25/35/60; ? · no · ?: 72/20/12; yes · no · yes: 0/30/25; ? · no · yes: 2/15/0 |
| added 1 time in 2, else changed | 51/49/47 | 54/54/51 | −4/−2/1 | 0/0/−1 | 9/4/2 | yes · yes · no: 42/60/70; ? · yes · no: 12/35/30; ? · ? · no: 32/0/0; yes · ? · no: 10/2/0 |
| changed 1 time in 2, else already so | 10/5/6 | 57/54/55 | 36/41/40 | −1/−1/−1 | 16/9/10 | no · ? · ?: 90/20/30; no · yes · ?: 5/70/58; no · yes · yes: 2/8/12 |
| added 1 time in 4, else already so | 32/33/33 | 9/3/6 | 58/65/62 | −2/−1/−2 | 18/11/13 | ? · no · mostly: 32/68/50; ? · no · yes: 62/32/50 |
| added 3 times in 4, else already so | 72/75/73 | 9/3/6 | 19/23/21 | 0/−1/−1 | 12/7/6 | mostly · no · no: 15/32/95; mostly · no · ?: 28/60/5; yes · no · ?: 58/8/0 |
| added then already so, from one sheet to the next | 52/52/55 | 8/4/5 | 40/43/41 | −2/2/−3 | 12/11/12 | ? · no · ?: 98/100/100 |
| added, before `ch` or `sh` only | 103/105/103 | 1/0/0 | −5/−5/−3 | −3/−2/−1 | 9/9/3 | mostly · no · no: 100/100/100 |
| added, before `q` only | 115/111/107 | 1/0/0 | −16/−11/−7 | 7/−2/−1 | 9/5/3 | mostly · no · no: 100/100/100 |
| added, before `o` only | 27/61/68 | 91/40/36 | −19/0/−3 | 4/−1/1 | −12/1/0 | yes · ? · no: 0/62/58; ? · mostly · no: 95/0/0; mostly · ? · no: 0/0/42; ? · ? · no: 0/35/0 |
| added, before `a` only | 7/2/29 | 70/36/15 | 23/63/56 | 0/−3/−1 | 6/2/1 | no · ? · mostly: 0/78/5; no · mostly · ?: 60/0/0; ? · ? · yes: 0/0/58; no · mostly · no: 35/0/0; ? · ? · mostly: 0/0/25; no · ? · yes: 0/22/0 |
| added, before `k` or `t` only | 8/2/2 | 51/73/62 | 41/24/35 | 3/7/5 | 7/1/0 | no · mostly · ?: 2/45/88; no · yes · ?: 68/5/10; no · mostly · no: 0/50/0; no · yes · yes: 12/0/0; no · ? · ?: 10/0/0 |
| added, if it makes a known word | 55/44/23 | 3/1/1 | 43/55/76 | −14/−10/−8 | 58/45/24 | ? · no · ?: 92/80/0; ? · no · mostly: 0/0/55; no · no · mostly: 0/0/45; ? · no · yes: 8/20/0 |
| added, two signs | 13/9/7 | 10/2/3 | 79/88/91 | 62/78/79 | −3/−2/−4 | ? · ? · ?: 100/100/100 |
| added, a short word joined | 11/16/13 | 6/1/4 | 83/83/84 | 79/77/81 | −1/−6/−17 | ? · ? · ?: 100/100/100 |
| changed, `q` only | 14/10/21 | 108/101/85 | −22/−11/−6 | 8/−1/−2 | −25/−4/−2 | no · mostly · no: 70/98/15; ? · mostly · no: 30/2/85 |
| changed, `qo` as a whole | 19/2/2 | 48/81/70 | 31/18/29 | 0/−1/−3 | 9/8/2 | no · mostly · ?: 0/32/85; no · mostly · no: 0/68/15; ? · ? · ?: 38/0/0; no · yes · ?: 28/0/0; ? · yes · ?: 18/0/0; no · ? · ?: 18/0/0 |
| changed, `l` only | 36/69/35 | 57/19/47 | 8/13/18 | −4/−6/−6 | 13/18/10 | ? · ? · ?: 78/52/52; ? · ? · no: 12/0/20; ? · yes · no: 10/0/22; ? · no · ?: 0/32/0; yes · no · ?: 0/12/0 |
| changed, `l`, `k` or `t` only | 37/32/21 | 65/51/62 | −1/17/17 | −5/−5/−2 | 21/12/6 | ? · ? · ?: 88/82/0; ? · yes · no: 5/8/75; no · mostly · no: 0/0/12; no · yes · no: 0/0/10 |
| changed, if the rest is a known word | 19/14/19 | 86/87/80 | −2/−1/3 | −10/−7/−10 | 17/2/4 | no · mostly · no: 50/100/78; ? · mostly · no: 10/0/22; no · ? · ?: 22/0/0 |
| changed, if it makes a known word | 4/5/0 | 49/22/32 | 47/74/69 | −10/−9/−7 | 53/26/32 | no · ? · mostly: 0/48/70; no · ? · ?: 75/0/0; no · ? · yes: 25/10/30; no · no · mostly: 0/40/0 |
| added 1 time in 4, else changed, `l`, `k` or `t` only | 50/49/42 | 54/39/47 | −3/12/12 | −5/−3/−2 | 18/11/5 | ? · ? · no: 52/40/58; ? · ? · ?: 48/60/0; ? · yes · no: 0/0/42 |
| already so, followed by `ch` or `sh` | 72/55/65 | 1/0/0 | 27/45/35 | −14/−10/−12 | 73/55/65 | ? · no · ?: 100/88/100; ? · no · yes: 0/12/0 |
| already so, followed by `ch` or `sh`, from its sheet | 79/90/84 | 1/0/0 | 19/10/16 | −13/−7/−13 | 81/90/84 | ? · no · ?: 100/100/100 |
| already so, followed by `ch` or `sh`, from all its text | 79/71/79 | 1/0/1 | 19/29/20 | −2/−8/−10 | 63/66/73 | ? · no · ?: 100/100/100 |
| added 1 time in 4, else already so, followed by `ch` or `sh`, from its sheet | 86/92/91 | 3/0/1 | 12/8/9 | −10/−5/−11 | 62/64/68 | ? · no · ?: 100/100/100 |
| added on 1 sheet in 4, else already so, followed by `ch` or `sh`, from its sheet | 86/92/93 | 3/0/1 | 11/8/6 | −10/−4/−11 | 61/66/68 | ? · no · ?: 100/100/100 |
| added, two signs on 1 sheet in 2, else already so | 13/8/8 | 9/3/4 | 79/89/88 | 32/38/38 | 8/5/5 | ? · ? · ?: 100/98/100 |
| added 3 times in 10, else already so, followed by `ch`, `sh` or `a` | 46/40/48 | 7/1/3 | 48/59/49 | −4/−2/−3 | 22/13/20 | ? · no · yes: 32/82/82; ? · no · ?: 65/10/18 |
| added 3 times in 10, else already so, rare words | 41/46/42 | 12/6/11 | 49/49/47 | 3/5/1 | 20/21/21 | ? · no · ?: 45/82/65; ? · no · yes: 55/18/35 |
| already so, words from elsewhere | 14/4/9 | 12/17/12 | 75/79/79 | 17/9/17 | 21/20/20 | no · ? · mostly: 10/40/62; no · no · mostly: 5/60/5; ? · ? · ?: 40/0/8; ? · ? · yes: 38/0/2; ? · ? · mostly: 2/0/15 |
| cut word | 9/1/0 | 32/37/14 | 59/63/86 | −6/0/2 | 6/5/1 | no · ? · mostly: 35/85/0; no · no · mostly: 2/0/100; no · ? · yes: 60/15/0 |
| added before every word in `a`, `k` or `t` and no other, else already so | 9/6/9 | 11/4/5 | 80/91/86 | 0/0/−2 | 17/8/12 | no · no · mostly: 95/100/100 |
| `y` added before `k` or `t` only, `d` and `s` before any word | 41/68/57 | 6/3/4 | 53/30/39 | 1/1/2 | 7/2/1 | mostly · no · ?: 0/85/42; ? · no · yes: 70/0/0; yes · no · ?: 2/8/42; yes · no · yes: 15/0/10 |
| `y` in place of `o` only, `d` and `s` already so | 10/6/8 | 26/18/15 | 65/75/77 | −2/0/−1 | 11/9/10 | no · no · mostly: 15/85/98; no · ? · yes: 48/2/2; no · ? · mostly: 38/12/0 |
| changed, only words such as `lchedy` | 102/99/102 | 1/0/1 | −3/1/−2 | −13/−8/−8 | 34/35/20 | ? · no · ?: 100/100/58; mostly · no · no: 0/0/42 |

**What this shows.**

- **One gesture alone** (the first 15 rows). By hand, over 1,800 books, the three answers are right in 75 % of the books. In the others, one at least stays undecided; none is false. By sign, the hands pooled: 78 % right, 19 % with an undecided answer, 2 % false. The false ones all come from one gesture, `y` put in place of `o` (see below). After a drawing, over 600 books: 52 % right, 48 % with an undecided answer, none false.
- **Mixtures** (the next six rows). When the rest is already so, "added" is read too high for small shares: 32 or 33 for one time in four, 52 to 56 for one time in two, 72 to 75 for three times in four. When the other half is changed, it is read 47 to 51. "Already so" is read too low: 36 to 44 for one time in two. The three answers are right in 22 % of the 720 books by hand; in the others one at least stays undecided. Out of 40 books, two halves both get *oui* 0, 12 and 10 times in hands 1, 2 and 3 when they are added and already so; 1, 3 and 5 times when they are changed and already so; 18, 24 and 28 times when they are added and changed. After a drawing, the three answers are right in 4 % of the 240 books. No answer is false, by hand, by sign or after a drawing.
- **What the margin holds.** It only counts the chance of the sheets, not the leanings of the measure. In a separate run (the 15 plain gestures and the three mixtures with "already so", 20 books for each hand), the true share is within the margins used for the decision 83 times in 100: 81 for added, 85 for changed, 82 for already so. Otherwise it falls outside by 3 points in the middle case, by less than 14 nine times in ten, and by 41 at most. The traps are made to mislead the measure: with the 20 of them that use one gesture alone, the true share is within the margins only 52 times in 100, and it falls outside by 24 points in the middle case.
- **Changing from sheet to sheet.** If the scribe added on one sheet and not on the next, the margins of "added" are 1.9, 2.8 and 3.6 times wider than when the two gestures alternate line by line. By hand, "added" is then undecided in every book but one.
- **The readings lean towards "added".** When nothing was added, the plain gestures are still read as 1 to 25 % added by hand, and up to 45 % for `y` alone. This is one reason for asking the whole margin to pass one third. In three traps, words that already had their sign before `ch` or `sh` are read as 55 to 90 % added, and only the second warning holds the answer back.
- **Weak point.** Some words that already began so look like added ones. If the scribe chose words such as `dchedy` (second sign `ch`, `sh` or `a`), "added" stays undecided in 95, 88 and 100 % of the books. With rare words, in 18, 92 and 72 %.
- **A false *oui* to "added" when nothing was added.** This is the case in 2,760 books by hand (23 gestures, traps and blind spots included). "Added" gets *oui* or *surtout* in 23 of them, all from two scribes built on purpose: the one who changes only words whose second sign is `ch` or `sh` (17 books out of 40 in hand 3), and the one who changes only words in `l` (6 books out of 40 in hand 2). By sign, 14 books out of 2,760 (all in `s`), and after a drawing 9 out of 920, from the first of these scribes.
- **A false *oui* to "added" when a little was added.** With one fourth or three tenths added, there is none if the rest is already so, by hand, by sign or after a drawing, traps included. If the rest is changed, but only in words in `l`, `k` or `t`, there is none by hand; by sign, there are 1, 28 and 10 out of 40 books for `d`, `y` and `s`; after a drawing, 2.
- **Reviewers' scribes.** We also ran 49 scribes written by the reviewers, or after their remarks (40 books for each hand; they are not in the calibration file). They add on some sheets only, take ready-made words from various places, or mix three gestures in amounts just under the limits of the warnings.
  - One of them copies, 7 times out of 10, the last word that opened a line of the same sheet with the same sign. Only 40 % of the surplus is added anew, but the copies are read as "added" too: *surtout* in nearly every book (see the last section).
  - With the 48 others, 71 books out of 5,760 hold a false answer. In all of them the scribe also changed words in `l`, `k` or `t`, or like `lchedy`. The worst adds the sign one time in four, changes words like `lchedy` one time in four, and changes any word the rest of the time: "added" gets *oui* in 2, 7 and 38 books out of 40 in hands 1, 2 and 3.
- **Two signs at once, or a short word joined to the next one.** If the scribe did so on every line, the first warning leaves the three answers undecided in every book, by hand, by sign and after a drawing. With two signs on one sheet in two only, it does so in all the books but one, by hand.

**How the two warnings were corrected.** All this was done before anyone looked at the real line starts.

- *Words already known.* In a first version, a scribe who kept taking the same few words in `ch` and `sh` that already had their sign was read as adding it. We added a count of the whole words known on other sheets. The last reviewer then found that this count missed ready-made words taken from the same sheet: "added" got a false *oui* in 39 books out of 40 for hand 2. The warning described above replaced it.
- *Unknown rests.* The author of the second program found that a sheet without any word in `y` or `s` counted as "no known rest" instead of "cannot tell". In hand 1 this nearly silenced the warning. The share is now taken over the whole hand in that case.
- *Sheets.* The last reviewer then wrote scribes who add on some sheets and take ready-made words on the others, or who take these words from the places that the measure leaves aside. At that time, only the bottom of the margin of an excess was taken into account, and the list of known words held the inner words only. "Added" got a false *oui* in up to 40 books out of 40. Hence the present rule: the excess itself is taken into account, a large one blocks the answer, and the list holds all the words written elsewhere.
- *Chance.* Another author of the second program found that chance was taken as nil, instead of being measured, for rests that begin with `d`, `y` or `s`. In a simulated book of hand 1, this alone made 4 of the 15 points of an excess. It is now measured like the others.

**How the 10 and the 20 were chosen.** We compared about ten rules, on simulated books only (20 for each hand and gesture of the table as it was then, and the reviewer's scribes). With 20 as the upper limit, "added" got a false *oui* in 7 books out of 1,320 in which nothing was added; with 25, in 21; without it, in 60; with 15, in none, but fewer books with one gesture alone got three right answers (72 % instead of 75). Moving the lower limit to 8 or to 12 changed these figures by less than one point.

**What it cannot tell apart.** Two gestures can give the same word. The measure then reads the wrong one, whatever the margin.

- **A sign that makes an ordinary word.** `d` or `s` before a word in `a`, and `y` before a word in `k` or `t`, often do (`daiin`, `ykeey`). The measure hardly sees such additions, and reads "already so" or "changed".
  - A scribe who added the sign before all these words, and nowhere else, gets *non* for "added" in every book by hand. Yet these words are 48, 30 and 28 % of the surplus of hands 1, 2 and 3 (44, 28 and 26 % in IT). In hand 1 this *non* is false.
  - If `y` is added before `k` or `t` only, and `d` and `s` before any word, the whole surplus is added. Yet "already so" gets *oui* or *surtout* in 92, 0 and 15 % of the books.
  - If the sign is added only where this makes a word known inside the lines, "already so" gets *oui* or *surtout* in 8, 20 and 100 % of the books.
  - In hand 1, a sign added before words in `o` only is read as "changed" in every book: `okeey` is also what is left of `qokeey` without its first sign.
  - A sign added before a word of one sign (`o` gives `do`) is never read as "added": these words are not in the lists. They are 3 to 6 % of the words inside the lines in ZL, 1 to 4 % in IT.
- **A sign put in the place of another, which makes an ordinary word.** `okeey` and `qokeey` both give `ykeey`. If `y` replaced `o`, while the words in `d` and `s` were already so, "changed" makes 61, 30 and 39 % of the surplus. It gets *non* in 15, 85 and 98 % of the books: a false answer in hands 1 and 3, where `y` makes more than a third of the surplus. "Already so" gets *oui* or *surtout* in every book; in hand 1, *surtout* (21 books out of 40) is false, since the true share is 39 %. By sign, `y` in place of `o` is read 5 / 35 / 60, and `y` in place of `qo` 6 / 17 / 77: "already so" gets *oui* or *surtout* in every book there too. More generally, if the first sign is replaced only where this makes a word known inside the lines, "already so" gets *oui* or *surtout* in 25, 100 and 100 % of the books by hand.
- **A sign put in the place of the one before `ch` or `sh`.** `tchedy` and `lchedy` both give `dchedy`, exactly like `d` added before `chedy`. If the scribe changed only such words, they are read as 99 to 102 % "added". "Changed" gets *non* in every book by hand, a false answer. "Added" gets *surtout* in 17 books out of 40 in hand 3, and stays undecided in the others. Such words would have to be chosen on purpose: as they come, they are 19, 11 and 6 % of the surplus.

So a *non* to "added" will be read as "less than a third of the surplus, leaving aside possible additions before `a`, `k`, `t` or `o`". A scribe who chose such words on purpose could hide nearly the whole surplus there. The answers that keep a doubt of this kind are listed in the protocol.

**The check** withdrew no answer in these 8,000 books. The doubtful spaces do not depend on the gesture there; the check is for the real text.

## What was known before

- **All these pages were already open.** Every page of the three hands has been studied, by us and by many others. Only this count is new. An announced count on open pages is weaker evidence than a success on untouched ones.
- [Study 81](../2026-12-26-debuts-de-ligne/RAPPORT.md) gave part of the answer, for the A and B pages. Opening words are known as ordinary words 59 % (A) and 69 % (B) of the time, and 78 and 80 % once their first sign is removed. For ordinary words it is the reverse: 76 and 84 %, then 67 and 68 %. In bits per word, "added" cost 14.9 and 14.8, "chosen" 14.5 and 13.1, their equal mixture 13.1 and 12.2. These figures are for all the opening words, whatever their first sign: `d`, `y` and `s` open 43 % (A) and 52 % (B) of these lines. The true proportion was not estimated, hands were not separated, and "changed" was not tried.
- `dshedy` opens the line 19 times out of 20, and `shedy` 6 times out of 299, in three groups of pages ([a note of November](../2026-11-18-etoile-ou-figure/DEBUTS.md)). This is the most direct hint of an added `d`, but the note warns that the two spellings may have different functions or meanings.
- [Study 84](../2026-12-12-initiales-masquees/RAPPORT.md) removed the opening `d`, `y` or `s` to predict the next word. It was found 17 times in 497 instead of 8, but the probabilities got worse by 0.182 bit per word. Its artificial trials show that this test can miss a true addition. The same study built a detector that had to choose between a sign added, a sign changed by a fixed rule, and neither. It chose right in all its artificial books where the gesture was regular (16 out of 16 for each). On the training pages of the manuscript it abstained, in the three transcriptions.
- [An older test](../2026-11-18-d-initial-et-formules/RAPPORT.md) treated words in `d` before `ch` or `sh`, such as `dshedy`, as the same words without `d`, then did the same for all the words in `d` whose rest is a known word. There was no gain on the next word.
- [Study 163](../2026-12-22-regles-des-scribes/METHODS.md) removed the sign and looked again at the link with the end of the previous line. It did not come back.
- **"Changed" has been tried before,** as a fixed rule. On the manuscript, study 84 also replaced the opening `d`, `y` or `s` by the most usual first sign before the same rest. In ZL the next word was found 12 times in 497 instead of 8, but the probabilities got worse by 0.133 bit per word. In IT it was found no more often. (These figures and the abstention above are in its result files, not in its report.) Phases [36](../../voynich_phase36/RAPPORT.md) and [37](../../voynich_phase37/RAPPORT.md) tested such a rule on other texts only. The method failed there (3 controls passed out of 12, then 18 wrong words) and was not applied to the manuscript.
- [Pull request 36](https://github.com/alxbouchard/voynich-research/pull/36), an open draft, points both ways after a drawing, so question 3 is partly known.
  - Its main result: before the same ending in `k…` or `t…`, the share of `y` against `o` goes from 20.0 to 47.4 % in ZL and from 25.7 to 44.0 % in IT (48 and 62 matched words). This looks like `y` in place of `o`. No word starts with `k`, `t`, `p` or `f` there (0 in 599 and 0 in 621).
  - A later, exploratory comparison leaves out every word with one of these four signs. It takes the same string in `ch` or `sh` with and without `d`, `y` or `s` before it, on the same folded sheet. The weighted share of the longer form goes from 2.2 to 34.5 % in ZL and from 4.6 to 34.0 % in IT (43 and 50 matched words). This looks like an added sign.
- [Issue 54](https://github.com/alxbouchard/voynich-research/issues/54) lists a few words at line starts in the herbal pages: `daiin` 60 times out of 459, `dain` 12 out of 92, `ydaiin` 6 out of 10, `sol` 5 out of 14. It concludes that `daiin` and `dain` open the line at about the rate of the other words there. In the whole manuscript, `aiin` never opens a line, in 459 cases in ZL and 425 in IT.

To prepare this test we used only the inside of lines and percentages already published. We neither counted nor looked at what follows these three signs at line starts, apart from the figures and examples above. The result files of study 84 already hold close counts (known rests and known whole words among the openings in `d`, `y` or `s`): we did not use them.

**Expected.** *Oui* or *surtout* for "added" and *non* for "changed", in the three hands. For "already so", *oui* or *indécis*.

## Prior work by others

Prescott Currier (1976) noted that `ch` and `sh` are rare at the start of lines, and that an extra sign there could be the reason ([his observations on position](https://voynich.nu/extra/curr_main.html), as reported in [an older protocol of this project](../2026-11-18-d-initial-et-formules/PROTOCOLE.md)). We know the following only from the extracts shown by a search engine on 24 December 2026, because this machine cannot open these sites. Torsten Timm ([2016](https://www.arxiv.org/pdf/1601.07435)) reports that words at line starts more often carry an additional sign than words inside lines. On the Voynich.ninja forum, one thread asks about [the first glyph of every line](https://www.voynich.ninja/thread-5644.html) and finds that the words behave more normally without it, and [another](https://www.voynich.ninja/thread-734.html) discusses `aiin`, never seen at line starts, and added letters. Elmar Vogt and [Patrick Feaster](https://ceur-ws.org/Vol-3313/paper12.pdf) described other effects of the line. We found no count of the share of each explanation, with a margin and trials on simulated scribes, hand by hand. This search was short: such a count may exist.

## What the answer will not tell

- **Who added the sign, and how.** A mark of the scribe, an ornament, or a word of one sign joined to the next, like "and" in Hebrew, would give the same result. So would a word cut at the end of the line above, if its last sign alone came down and joined the next word: `y`, when it does not open a word, is its last sign 97 to 99 times out of 100. A cut that brings down several signs is read mostly as "already so" (for `s`, as "changed").
- **Added at the start of the line, or left out elsewhere.** The measure compares two places. It cannot tell which of the two was altered.
- **"Changed from `o`" or "already so", for `y`.** Words in `ok…` and `ot…` have the same endings as words in `yk…` and `yt…`. A scribe who turned `o` into `y` would be read mostly as "already so". This matters for question 1 too, above all in hands 1 and 3, where `y` makes 61 and 39 % of the surplus.
- **A separate list.** If these words came from a list of their own, the three parts would still add up to 100. The two warnings see such a list only if its rests are unknown, or if its words are written elsewhere too. A list of special opening words, each made of `d`, `y` or `s` and a common word, and used only at line starts, would be read as "added" without any warning. So would words copied from one line start to the next. The measure cannot tell a sign added while writing from such a list or such copies.
- **Meaning.** None of this says what the words mean, or whether they mean anything.

Rule 4 keeps three proofs out of four whatever the answer.

## Reproduce

Python 3.9 or later, standard library only, no network, from the root of the repository.

```sh
python3 -B research/2026-12-24-signe-ajoute/ajoute.py etalonner --verifier
python3 -B research/2026-12-24-signe-ajoute/ajoute.py mesurer --verifier
python3 -B research/2026-12-24-signe-ajoute/recompte.py
```

The calibration takes four to ten minutes on four cores, and must print `ETALONNAGE.json identique`. The other two commands take a few seconds and need `RESULTAT.json`, which `ajoute.py mesurer` writes. `recompte.py` recomputes everything from this note alone, with its own reader and its own search for the mixture (nested bisections instead of expectation-maximisation), then compares.

## Credits

Programs and texts: Claude (Anthropic), an AI assistant. The second program was written by five other instances of Claude, one after the other. They saw this note and a copy of the text in which the opening words had been replaced by simulated ones, not the first program. Others criticised the plan and the first program. No human has reviewed them. Text: ZL and IT transcriptions, see [NOTICE](../../NOTICE.md).
