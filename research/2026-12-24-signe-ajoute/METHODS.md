# An added sign at the start of the line?

**Fixed before computing, 24 December 2026 UTC.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Program](ajoute.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Results](RESULTAT.json) · [Added afterwards](APRES_COUP.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

**Result.** Partly added. "Added" gets *surtout* in hand 1: 69.5 % of the surplus [54.8, 84.2] in ZL, 68.4 [54.3, 82.5] in IT. It gets *oui* in hand 2, 50.4 [38.3, 62.5] and 55.1 [42.9, 67.3], but by little (checked afterwards): without one of three folded sheets, or without the two words `dshedy` and `dchedy`, this answer becomes "undecided". It stays undecided in hand 3, 43.9 [29.1, 58.7] and 46.4 [32.5, 60.3], where "already so" gets *oui* (55.4 and 52.8). "Changed" gets *non* in the three hands: less than a third of the surplus, not "never". By sign, in the three hands together, `y` is mostly read as added (*surtout*), `d` gets *oui* to "added", and `s` mostly opens words read as already so. After a drawing, in hand 1, "already so" gets *oui* and "added" is undecided. All these clear answers keep the reserves of the protocol: other gestures can give the same words. The signs read as added stand before `ch` or `sh` 60 to 76 times in 100. The shares are approximate: on simulated scribes who put the signs mostly there, the test read, on average, up to 6 points too few or 10 too many. Eight of the nine expected answers came out, two of them as "undecided". The ninth, "added" in hand 3, did not. Rule 4 keeps three proofs out of four.

This note was first published in commit `ad0af0f0`, before the computation. The result above, the sections *Results* and *Added after the result*, the links to later files and the last command were added afterwards. The running times cover the new command, and the credits now name the authors of the transliterations. One sentence was corrected, in *What was known before*: the 459 and 425 cases of `aiin` are those of the paragraphs, not of the whole manuscript. Nothing else changed.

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
- [Issue 54](https://github.com/alxbouchard/voynich-research/issues/54) lists a few words at line starts in the herbal pages: `daiin` 60 times out of 459, `dain` 12 out of 92, `ydaiin` 6 out of 10, `sol` 5 out of 14. It concludes that `daiin` and `dain` open the line at about the rate of the other words there. In the paragraphs, `aiin` never opens a line, in 459 cases in ZL and 425 in IT.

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

## Results

The protocol was committed at 12:49:51 UTC on 24 December 2026, pushed, and compared with the online files. The first computation started at 12:50:04 UTC. The two programs agree on the 2,408 values, within 0.1.

In % of the surplus, value [margin]. *Unknown rests* and *Words already known* are the two warnings, *Counted* what the decision took from them. An answer needs ZL and IT together. Here and below, whole numbers are rounded from the one-decimal values of the output files, so some are off by one.

| | Text | Openings | Surplus | Added | Changed | Already so | Unknown rests | Words already known | Counted |
|---|---|---:|---:|---|---|---|---|---|---|
| hand 1 | ZL | 476 | 282.5 | 69.5 [54.8, 84.2] | 9.0 [2.7, 15.2] | 21.5 [4.3, 38.8] | −6.6 [−12.2, −0.9] | −4.1 [−10.9, 2.8] | 0.0 + 0.0 |
|  | IT | 476 | 268.9 | 68.4 [54.3, 82.5] | 9.9 [2.9, 16.9] | 21.7 [3.8, 39.6] | −5.6 [−10.7, −0.5] | −6.3 [−13.1, 0.4] | 0.0 + 0.0 |
|  | ZL, sure spaces | 455 | 269.0 | 67.6 [52.9, 82.3] | 9.0 [3.0, 15.1] | 23.4 [6.1, 40.6] | −7.4 [−13.2, −1.6] | −5.7 [−11.3, −0.1] | 0.0 + 0.0 |
| | *answer* | | | **mostly** | **no** | undecided | | | |
| hand 2 | ZL | 408 | 310.0 | 50.4 [38.3, 62.5] | 1.4 [−0.7, 3.5] | 48.2 [36.1, 60.3] | 1.3 [−4.8, 7.4] | 6.0 [−1.2, 13.3] | 0.0 + 0.0 |
|  | IT | 411 | 307.6 | 55.1 [42.9, 67.3] | 0.7 [−0.8, 2.1] | 44.2 [31.8, 56.6] | 1.2 [−4.5, 6.9] | 9.4 [1.5, 17.2] | 0.0 + 0.0 |
|  | ZL, sure spaces | 386 | 291.9 | 49.2 [36.5, 61.9] | 2.4 [−1.3, 6.1] | 48.4 [36.2, 60.7] | 1.8 [−5.5, 9.1] | 6.6 [−1.0, 14.2] | 0.0 + 0.0 |
| | *answer* | | | **yes** | **no** | undecided | | | |
| hand 3 | ZL | 481 | 430.7 | 43.9 [29.1, 58.7] | 0.7 [−1.1, 2.4] | 55.4 [40.4, 70.5] | 6.7 [0.9, 12.6] | 0.1 [−1.2, 1.4] | 0.0 + 0.0 |
|  | IT | 506 | 451.4 | 46.4 [32.5, 60.3] | 0.8 [−1.3, 2.9] | 52.8 [38.7, 66.9] | 6.0 [0.7, 11.2] | 1.5 [−0.3, 3.3] | 0.0 + 0.0 |
|  | ZL, sure spaces | 450 | 402.6 | 43.8 [28.2, 59.5] | 1.4 [−1.1, 3.9] | 54.8 [39.4, 70.1] | 6.4 [−0.6, 13.4] | 0.1 [−1.7, 1.9] | 0.0 + 0.0 |
| | *answer* | | | undecided | **no** | **yes** | | | |
| `d` | ZL | 555 | 325.9 | 62.1 [47.2, 77.1] | 2.2 [−0.3, 4.7] | 35.7 [20.4, 51.0] | −2.8 [−6.9, 1.3] | 6.5 [−0.4, 13.3] | 0.0 + 0.0 |
|  | IT | 555 | 318.9 | 64.8 [49.7, 79.9] | 1.7 [−0.9, 4.3] | 33.5 [17.8, 49.2] | −3.4 [−7.2, 0.3] | 6.1 [−0.5, 12.6] | 0.0 + 0.0 |
|  | ZL, sure spaces | 531 | 315.2 | 59.1 [45.0, 73.2] | 2.4 [−0.3, 5.0] | 38.5 [24.1, 53.0] | −3.9 [−8.0, 0.2] | 6.0 [−1.0, 12.9] | 0.0 + 0.0 |
| | *answer* | | | **yes** | **no** | undecided | | | |
| `y` | ZL | 465 | 385.6 | 66.6 [59.0, 74.2] | 1.3 [−0.6, 3.2] | 32.1 [24.3, 39.8] | 4.1 [−0.4, 8.7] | −2.3 [−5.7, 1.1] | 0.0 + 0.0 |
|  | IT | 489 | 402.3 | 64.8 [57.3, 72.4] | 0.5 [−0.5, 1.5] | 34.7 [27.1, 42.2] | 6.7 [1.6, 11.7] | −0.8 [−4.4, 2.9] | 0.0 + 0.0 |
|  | ZL, sure spaces | 442 | 362.1 | 65.2 [57.6, 72.8] | 2.2 [−0.4, 4.8] | 32.6 [25.1, 40.0] | 5.2 [−0.3, 10.7] | −2.5 [−5.7, 0.8] | 0.0 + 0.0 |
| | *answer* | | | **mostly** | **no** | undecided | | | |
| `s` | ZL | 345 | 311.7 | 26.4 [19.0, 33.8] | 6.5 [1.0, 12.1] | 67.1 [58.2, 75.9] | 2.5 [−1.3, 6.2] | −0.7 [−4.2, 2.8] | 0.0 + 0.0 |
|  | IT | 349 | 306.7 | 31.2 [22.8, 39.5] | 8.1 [2.0, 14.2] | 60.8 [51.4, 70.2] | −0.1 [−3.7, 3.5] | 1.7 [−2.9, 6.2] | 0.0 + 0.0 |
|  | ZL, sure spaces | 318 | 286.1 | 27.8 [19.3, 36.3] | 7.5 [1.7, 13.3] | 64.7 [55.5, 73.9] | 1.6 [−3.0, 6.3] | −0.8 [−4.3, 2.6] | 0.0 + 0.0 |
| | *answer* | | | undecided | **no** | **mostly** | | | |
| after a drawing, hand 1 | ZL | 143 | 94.6 | 22.7 [6.2, 39.1] | 13.8 [−0.5, 28.2] | 63.5 [42.2, 84.8] | −4.4 [−13.8, 4.9] | −3.4 [−10.1, 3.4] | 0.0 + 0.0 |
|  | IT | 152 | 93.4 | 15.5 [1.8, 29.2] | 14.0 [0.7, 27.3] | 70.5 [51.0, 89.9] | 2.8 [−5.5, 11.1] | −1.2 [−6.8, 4.3] | 0.0 + 0.0 |
|  | ZL, sure spaces | 138 | 91.5 | 23.1 [7.5, 38.8] | 15.4 [−0.8, 31.6] | 61.5 [38.8, 84.2] | −5.3 [−14.8, 4.2] | −2.6 [−10.5, 5.3] | 0.0 + 0.0 |
| | *answer* | | | undecided | **no** | **yes** | | | |

Known rests, in % of the openings, seen (expected), ZL / IT: hand 1 91 (87) / 91 (88); hand 2 89 (90) / 89 (90); hand 3 84 (90) / 85 (90); `d` 91 (90) / 92 (90); `y` 83 (86) / 81 (86); `s` 90 (92) / 93 (93); after a drawing, hand 1 92 (89) / 89 (90).

Words already known, in % of those read as added or changed, seen (expected), ZL / IT: hand 1 36 (40) / 35 (40); hand 2 43 (36) / 47 (36); hand 3 20 (20) / 23 (20); `d` 43 (37) / 41 (35); `y` 24 (26) / 26 (27); `s` 34 (36) / 39 (36); after a drawing, hand 1 47 (51) / 46 (48).

After a drawing, hand 2, without an answer: ZL, 55 openings, surplus 39.4, added 27 [−10, 64], changed 4 [−10, 17], already so 70 [40, 99]; IT, 52 openings, surplus 36.6, added 33 [−6, 72], changed 2 [−5, 10], already so 65 [30, 100].

**Each sign in each hand.**

| Hand | Sign | Text | Added | Changed | Already so |
|---|---|---|---|---|---|
| 1 | `d` | ZL | 90 [28, 152] | 3 [−4, 9] | 7 [−53, 68] |
|  |  | IT | 90 [27, 152] | 3 [−4, 10] | 7 [−56, 70] |
|  | `y` | ZL | 82 [69, 95] | 3 [−2, 8] | 14 [1, 28] |
|  |  | IT | 82 [68, 95] | 0 [0, 0] | 18 [5, 32] |
|  | `s` | ZL | 17 [0, 34] | 30 [2, 57] | 54 [27, 80] |
|  |  | IT | 16 [−3, 34] | 40 [10, 70] | 44 [16, 73] |
| 2 | `d` | ZL | 76 [44, 108] | 2 [−2, 7] | 22 [−11, 54] |
|  |  | IT | 77 [48, 106] | 0 [0, 0] | 23 [−6, 52] |
|  | `y` | ZL | 46 [19, 74] | 0 [−3, 3] | 54 [28, 79] |
|  |  | IT | 44 [14, 74] | 2 [−3, 8] | 54 [24, 84] |
|  | `s` | ZL | 33 [25, 42] | 1 [−2, 5] | 65 [54, 77] |
|  |  | IT | 46 [32, 60] | 0 [0, 0] | 54 [40, 68] |
| 3 | `d` | ZL | 42 [17, 67] | 2 [−3, 7] | 56 [31, 82] |
|  |  | IT | 47 [22, 72] | 2 [−4, 8] | 51 [25, 77] |
|  | `y` | ZL | 62 [53, 72] | 0 [0, 0] | 38 [28, 47] |
|  |  | IT | 62 [51, 72] | 0 [0, 0] | 38 [28, 49] |
|  | `s` | ZL | 24 [4, 44] | 0 [0, 0] | 76 [56, 96] |
|  |  | IT | 24 [10, 39] | 0 [0, 0] | 76 [61, 90] |

**Missing and found again**, in % of the surplus: missing / behind an added sign / gap ± half-margin (ZL, then IT).

| First sign | Text | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| `a` | ZL | 7 / 1 / 6 ± 3 | 14 / 6 / 8 ± 7 | 18 / 4 / 13 ± 6 |
|  | IT | 6 / 1 / 5 ± 2 | 12 / 4 / 8 ± 6 | 17 / 4 / 12 ± 6 |
| `ch`, `sh` | ZL | 97 / 50 / 46 ± 16 | 65 / 32 / 32 ± 12 | 40 / 33 / 6 ± 18 |
|  | IT | 100 / 51 / 49 ± 18 | 66 / 33 / 33 ± 13 | 40 / 35 / 5 ± 19 |
| `cth`, `ckh`, `cph`, `cfh` | ZL | 34 / 0 / 34 ± 10 | 1 / 0 / 1 ± 2 | 0 / 0 / 0 ± 1 |
|  | IT | 37 / 0 / 37 ± 11 | 1 / 0 / 1 ± 1 | 0 / 0 / 0 ± 1 |
| `k`, `t` | ZL | 5 / 6 / 0 ± 18 | −11 / 1 / −12 ± 12 | −4 / 1 / −5 ± 9 |
|  | IT | 3 / 4 / −1 ± 18 | −12 / 1 / −13 ± 12 | −3 / 1 / −5 ± 8 |
| `p`, `f` | ZL | 0 / 0 / 0 ± 1 | −9 / 0 / −9 ± 5 | −2 / 0 / −2 ± 2 |
|  | IT | 0 / 0 / 0 ± 1 | −8 / 0 / −8 ± 6 | −2 / 0 / −2 ± 2 |
| `o` | ZL | −24 / 6 / −30 ± 25 | 43 / 10 / 33 ± 17 | 16 / 4 / 13 ± 9 |
|  | IT | −26 / 6 / −32 ± 26 | 43 / 15 / 28 ± 20 | 16 / 4 / 12 ± 10 |
| `q` | ZL | −22 / 0 / −23 ± 24 | −2 / 0 / −2 ± 13 | 20 / 0 / 20 ± 6 |
|  | IT | −23 / 0 / −24 ± 25 | −2 / 0 / −2 ± 14 | 20 / 0 / 20 ± 7 |
| `l`, `r` | ZL | 0 / 0 / 0 ± 3 | −1 / 0 / −1 ± 12 | 11 / 0 / 11 ± 8 |
|  | IT | 0 / 0 / 0 ± 4 | −1 / 0 / −1 ± 12 | 12 / 0 / 12 ± 8 |
| `e` | ZL | 2 / 0 / 2 ± 1 | 1 / 0 / 1 ± 1 | 0 / 0 / 0 ± 1 |
|  | IT | 2 / 1 / 1 ± 2 | 1 / 0 / 1 ± 1 | 0 / 0 / 0 ± 1 |
| `a`, `k`, `t` together | ZL | 12 / 7 / 5 ± 19 | 3 / 6 / −4 ± 12 | 14 / 6 / 8 ± 9 |
|  | IT | 9 / 5 / 3 ± 18 | 0 / 5 / −5 ± 11 | 14 / 6 / 8 ± 7 |
| `d`, `y`, `s` | ZL | −100 / 5 / −105 ± 3 | −100 / 1 / −101 ± 1 | −100 / 1 / −101 ± 1 |
|  | IT | −100 / 5 / −105 ± 3 | −100 / 0 / −100 ± 1 | −100 / 1 / −101 ± 2 |

**Most frequent opening words** (ZL): word, times at line starts / inside lines / its rest inside lines, then the average chances in %, added – changed – already so.

- Hand 1: `daiin` 53/241/46, 1–0–99; `dain` 13/42/6, 0–0–99; `dar` 13/33/15, 2–0–97; `ychor` 13/0/121, 97–1–2; `dchor` 11/7/121, 50–0–50; `dor` 11/28/60, 10–1–88; `dol` 8/39/68, 10–2–88; `sor` 8/5/60, 4–25–72; `sol` 7/3/68, 4–44–52; `dchey` 6/2/69, 65–1–34; `soiin` 6/2/12, 4–9–87; `ycheey` 6/0/33, 98–1–1; `ycheor` 6/0/39, 98–0–1; `ychol` 6/1/224, 95–1–4; `ykeey` 6/14/18, 15–1–84; `doiin` 5/4/12, 14–1–86; `dsho` 5/3/53, 54–0–45; `dshor` 5/3/26, 36–0–64; `saiin` 5/15/46, 2–22–76; `ychey` 5/1/69, 89–1–11; `ydaiin` 5/3/241, 91–0–9; `dcheey` 4/0/33, 93–1–6; `dchol` 4/3/224, 79–0–21; `dchy` 4/13/78, 25–1–74; `sar` 4/4/15, 1–9–90.
- Hand 2: `daiin` 31/87/101, 8–0–92; `sol` 20/10/225, 16–1–83; `dshedy` 19/0/216, 98–0–1; `saiin` 19/17/101, 7–0–92; `dain` 13/31/25, 4–0–96; `sor` 13/5/118, 21–0–79; `sar` 12/8/76, 6–0–93; `dar` 11/74/76, 6–0–94; `sain` 11/13/25, 1–0–99; `dchedy` 10/2/217, 87–1–12; `sal` 6/7/32, 3–0–97; `ykaiin` 6/12/20, 4–0–96; `dair` 5/4/10, 18–1–82; `dol` 5/24/225, 37–1–62; `schedy` 5/1/217, 66–1–33; `ychedy` 5/2/217, 72–0–28; `yshedy` 5/0/216, 95–0–5; `ykar` 4/13/28, 4–0–96; `ysheey` 4/1/41, 65–0–35; `yshey` 4/1/81, 66–0–34; `dal` 3/54/32, 4–0–96; `dcheol` 3/0/31, 100–0–0; `dchey` 3/1/87, 84–1–15; `dsheol` 3/0/28, 100–0–0; `dshey` 3/0/81, 98–0–2.
- Hand 3: `daiin` 57/62/166, 7–0–93; `saiin` 28/10/166, 8–0–92; `sain` 20/3/49, 2–0–98; `dain` 19/23/49, 3–0–97; `sar` 14/6/132, 6–0–94; `dair` 12/12/29, 5–0–95; `dar` 11/22/132, 10–0–90; `ycheey` 9/1/76, 80–0–20; `ycheo` 7/0/26, 96–0–4; `dshedy` 6/0/65, 99–1–0; `sor` 6/1/67, 14–0–86; `dchedy` 5/2/154, 68–1–31; `dsheey` 5/0/38, 100–0–0; `sair` 5/2/29, 4–0–96; `soiin` 5/0/7, 19–0–81; `yshey` 5/0/69, 96–0–4; `dor` 4/0/67, 50–2–48; `sol` 4/2/90, 9–0–91; `ycheeo` 4/0/13, 96–0–4; `ycheol` 4/0/47, 98–0–2; `ykaiin` 4/8/28, 14–0–86; `ykeey` 4/10/18, 9–0–91; `ytar` 4/5/9, 5–0–95; `dcheey` 3/0/76, 98–1–1; `dcheol` 3/0/47, 99–1–0.

**Single signs** (ZL): times at line starts / inside lines.

- Hand 1: `y` 11/49, `o` 8/44, `s` 4/139, `l` 2/24, `sh` 1/8, `a` 0/1, `c` 0/1, `ch` 0/1, `cth` 0/2, `d` 0/22, `e` 0/1, `g` 0/1, `m` 0/1, `r` 0/41, `t` 0/6.
- Hand 2: `y` 19/42, `s` 5/45, `d` 2/5, `o` 2/28, `l` 1/26, `r` 1/34, `a` 0/1, `ch` 0/2, `sh` 0/3, `t` 0/1.
- Hand 3: `y` 32/37, `o` 8/27, `s` 3/30, `a` 0/4, `ch` 0/2, `d` 0/1, `e` 0/1, `k` 0/1, `l` 0/82, `r` 0/31, `sh` 0/2.

- **The warnings.** None passes 10. The highest is 9.4 (words already known, hand 2, IT). The check on sure spaces withdraws nothing.
- **Expected and found.** "Changed" is *non* in the three hands, as expected. "Already so" was expected *oui* or undecided: it is undecided in hands 1 and 2, and *oui* in hand 3. "Added" was expected *oui* or *surtout* in the three hands: it is undecided in hand 3, so the test did not settle it there. Nothing had been announced for questions 2 and 3.
- **Reserves.** By the table of the protocol, all these clear answers keep a doubt about gestures that give the same words. See *Unfavourable cases* below.
- **Missing and found again.** If a sign was put before ordinary words, the words that are missing at line starts should be found behind it. For words in `ch` and `sh` in ZL, 273, 200 and 171 are missing in hands 1, 2 and 3, and 142, 101 and 143 are found behind a sign read as added (IT: 268, 204 and 180 missing, 136, 102 and 156 found). So this check fails in hands 1 and 2. In hand 3 the totals come close, but not the detail: see *The balance of first words*. For words in `a`, 20, 43 and 76 are missing and 4, 17 and 18 found: this is the blind spot announced in the protocol. For words in `o`, 134 and 71 are missing in hands 2 and 3, and 31 and 17 found.

## Added after the result

These counts are exploratory. They change no answer. Two values in a cell are ZL, then IT. Margins come from leaving out one folded sheet at a time, as in the protocol. [Program](apres_coup.py) · [Output](APRES_COUP.json)

Six other instances of the same assistant then tried to break the result. Five worked apart: on the measure, on the counts below, on other ways to produce such line starts, on the examples, and on what this project already knew. The sixth wrote its own program from this note alone, found the published values again, and checked what the five had found. Five more then read the texts: the numbers, the reasoning, the wording, the repository. The fifth of them recomputed the counts below from this note alone: 2,182 values, with two differences, both on `chor` in IT, now corrected. Three more read the corrected texts a last time. No answer turned out wrong. Their work changed what follows:

- Leaving `daiin` and similar words out of the line starts only, or counting a word once per sheet while still expecting as many, raised the share by itself. Both counts were redone.
- The unfavourable cases first counted some words twice, then covered too few words. They were redone. A check built on the verifier's own reader gives the same values, within 0.2.
- The two controls, the second kind of simulated scribe, the count of second words after `daiin` and similar words, and the check for copied line starts were added.
- Several sentences said more than the counts.

Some of their own checks are quoted below as a reviewer's. Their programs are not in this folder. One of these checks: when sheets are drawn at random with replacement, hand 1 gets *surtout* in 77 % of the draws and *oui* in 23 %, and hand 2 gets *oui* in 61 % and "undecided" in 39 %. Another reviewer, with another program, found 79 and 21 %, then 60 and 40 %. No independent human has reviewed this work.

### How firm the answers are

Answers to added · changed · already so, then the share read as added. Words that are left out are removed from line starts and from inside the lines.

| | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| As in the protocol | mostly · no · undecided<br>69.5 [54.8, 84.2]; 68.4 [54.3, 82.5] | yes · no · undecided<br>50.4 [38.3, 62.5]; 55.1 [42.9, 67.3] | undecided · no · yes<br>43.9 [29.1, 58.7]; 46.4 [32.5, 60.3] |
| Without `dshedy`, `dchedy` | mostly · no · undecided<br>69.5 [54.8, 84.2]; 68.4 [54.3, 82.5] | undecided · no · yes<br>43.3 [32.2, 54.3]; 49.1 [37.0, 61.2] | undecided · no · yes<br>42.5 [28.1, 56.9]; 45.0 [31.4, 58.5] |
| Without `daiin` | mostly · no · undecided<br>68.9 [58.0, 79.7]; 66.3 [56.0, 76.5] | yes · no · undecided<br>52.9 [40.7, 65.1]; 58.2 [45.5, 70.8] | undecided · no · yes<br>48.8 [33.0, 64.6]; 50.6 [36.9, 64.4] |
| Without `daiin`, `dain`, `saiin`, `sain` | mostly · no · undecided<br>71.0 [60.0, 81.9]; 68.5 [58.7, 78.4] | yes · no · undecided<br>60.6 [48.2, 73.1]; 64.7 [51.2, 78.2] | yes · no · undecided<br>60.1 [48.9, 71.4]; 61.7 [51.5, 71.9] |
| Weight 50 instead of 200 | mostly · no · undecided<br>69.6 [55.0, 84.2]; 69.2 [55.3, 83.1] | yes · no · undecided<br>50.6 [38.8, 62.4]; 55.3 [43.6, 67.0] | undecided · no · yes<br>42.8 [28.5, 57.2]; 45.1 [32.2, 58.1] |
| Weight 100 | mostly · no · undecided<br>69.3 [54.6, 83.9]; 68.5 [54.6, 82.5] | yes · no · undecided<br>50.1 [38.2, 62.0]; 54.9 [42.9, 67.0] | undecided · no · yes<br>43.1 [28.5, 57.7]; 45.4 [32.0, 58.8] |
| Weight 500 | mostly · no · undecided<br>71.1 [56.1, 86.0]; 69.4 [54.8, 84.0] | yes · no · undecided<br>51.7 [39.3, 64.1]; 56.2 [43.8, 68.6] | undecided · no · yes<br>46.0 [30.8, 61.2]; 48.9 [34.2, 63.5] |
| Weight 1,000 | mostly · no · undecided<br>73.1 [57.7, 88.5]; 71.0 [55.9, 86.2] | yes · no · undecided<br>53.3 [40.7, 65.8]; 57.4 [45.0, 69.8] | undecided · no · yes<br>47.9 [32.2, 63.5]; 51.0 [35.9, 66.2] |
| Lists learned without the words in `d`, `y`, `s` | mostly · no · undecided<br>67.6 [52.3, 82.9]; 67.1 [53.3, 80.9] | undecided · no · undecided<br>50.6 [38.2, 63.0]; 55.6 [42.9, 68.3] | undecided · no · yes<br>43.5 [28.7, 58.2]; 45.7 [31.4, 59.9] |
| Ordinary words: the 2nd of the lines only | mostly · no · no<br>65.9 [54.9, 76.9]; 64.2 [54.0, 74.3] | yes · no · undecided<br>64.4 [56.2, 72.5]; 62.8 [55.0, 70.6] | mostly · no · undecided<br>68.2 [58.3, 78.0]; 71.3 [60.7, 82.0] |
| Ordinary words: the 2nd and 3rd | yes · no · undecided<br>59.2 [47.7, 70.6]; 57.2 [47.6, 66.8] | yes · no · undecided<br>57.9 [48.9, 67.0]; 56.8 [47.8, 65.8] | yes · no · undecided<br>52.3 [38.7, 65.9]; 49.3 [34.2, 64.3] |
| Ordinary words: from the 4th on | mostly · no · no<br>86.1 [62.4, 109.8]; 85.6 [60.8, 110.4] | undecided · no · undecided<br>53.9 [39.8, 68.1]; 57.3 [44.4, 70.3] | undecided · no · yes<br>46.2 [31.3, 61.0]; 49.4 [35.1, 63.7] |

- **Without one folded sheet** (its line starts are removed, but it still helps to know the ordinary words). Hand 1: the answers are the same for each of the 27 sheets. Hand 2: "added" becomes undecided without the sheet of f33 and f40, without the one of f85r1 and f86v3 to f86v6, or without f115r. The share hardly moves, but the warning on words already known passes 10 in IT. Hand 3: "added" becomes *oui* without the sheet of f107 and f112. "Changed" is always *non*.
- **The same word counted once per sheet** (opening words only; `a` and `b` are computed again). 190, 135 and 175 lines are then read as added, instead of 196, 156 and 189 (IT: 176, 140 and 187 instead of 184, 170 and 210). So the gesture does not rest on a few words repeated on the same sheet. In hand 2, two words still matter: without `dshedy` and `dchedy`, "added" is undecided.
- **Leaving words out moves the share by itself.** In two reviewers' simulations, taking out `daiin`, `dain`, `saiin` and `sain` raised the share read as added by 1 to 9 points. The higher shares without them do not make the answers firmer.
- **The shares do not rank the hands.** They depend on which words are called ordinary: from 59 to 86 % in hand 1, 50 to 64 in hand 2 and 44 to 68 in hand 3 (ZL). The answers change too.

### Unfavourable cases of the reserves

What the parts would be if a gesture that the test cannot see had made the words described below the table: one gesture at a time, then the last two together. This is not the extreme case. A scribe who chose such words on purpose could mislead the test far more: see the calibration in the protocol.

| | | Added | Changed | Already so | Answers |
|---|---|---|---|---|---|
| Missing words in `a`, `k`, `t` or `o` had received a sign | hand 1 | 77 [68, 86]; 71 [59, 84] | 9 [3, 15]; 10 [3, 17] | 14 [4, 24]; 19 [3, 34] | mostly · no · undecided |
|  | hand 2 | 76 [64, 87]; 77 [66, 88] | 1 [−1, 4]; 1 [−1, 2] | 23 [11, 35]; 22 [12, 32] | mostly · no · undecided |
|  | hand 3 | 68 [53, 83]; 68 [56, 81] | 1 [−1, 2]; 1 [−1, 3] | 31 [16, 47]; 31 [17, 44] | mostly · no · undecided |
| Surplus words in `yk` or `yt` had another first sign | hand 1 | 64 [50, 78]; 64 [50, 78] | 21 [13, 30]; 22 [12, 32] | 14 [−2, 31]; 14 [−3, 31] | mostly · no · no |
|  | hand 2 | 49 [38, 61]; 54 [42, 66] | 14 [4, 24]; 13 [3, 23] | 36 [24, 50]; 33 [21, 44] | yes · no · undecided |
|  | hand 3 | 43 [28, 57]; 45 [31, 59] | 11 [6, 15]; 10 [6, 14] | 47 [30, 64]; 44 [28, 61] | undecided · no · undecided |
| Missing words such as `kchor` or `lchedy` had been changed | hand 1 | 62 [50, 74]; 61 [48, 74] | 16 [7, 26]; 18 [8, 28] | 22 [4, 39]; 22 [4, 40] | yes · no · undecided |
|  | hand 2 | 48 [36, 60]; 53 [42, 65] | 3 [0, 7]; 2 [0, 5] | 48 [36, 60]; 44 [32, 57] | yes · no · undecided |
|  | hand 3 | 41 [25, 56]; 43 [28, 58] | 4 [2, 6]; 4 [1, 7] | 55 [40, 70]; 53 [39, 67] | undecided · no · yes |
| The last two together | hand 1 | 56 [45, 68]; 56 [44, 69] | 29 [18, 40]; 30 [18, 42] | 14 [−2, 31]; 14 [−3, 31] | yes · undecided · no |
|  | hand 2 | 47 [36, 59]; 52 [41, 64] | 16 [6, 26]; 15 [5, 25] | 36 [24, 50]; 33 [21, 44] | yes · no · undecided |
|  | hand 3 | 39 [24, 55]; 42 [26, 57] | 14 [10, 18]; 14 [10, 18] | 47 [30, 64]; 44 [28, 61] | undecided · no · undecided |

- **Missing words in `a`, `k`, `t` or `o`.** For each of these four signs, take the smaller of two numbers: the words missing at line starts, and the surplus of the words where the sign follows `d`, `y` or `s`. Take away those already read as added. What is left, if any, is moved to "added".
- **Surplus words in `yk` or `yt`** are moved to "changed", and those read as added are taken back.
- **Missing words such as `kchor` or `lchedy`:** a sign other than `d`, `y` or `s`, then `ch` or `sh`. For each such sign, as many words as are missing at line starts are moved from "added" to "changed".

With one gesture at a time, "changed" stays *non* in the three hands, and "added" keeps at least *oui* in hands 1 and 2, but "already so" loses its *oui* in hand 3 in the first two cases. With the last two together, "changed" is undecided in hand 1.

### The same word, without any model

Words in `ch` or `sh` that the hand also writes inside its lines. How often do they carry one more `d`, `y` or `s`?

| With one more `d`, `y` or `s` | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| At the start of the line | 171 of 296, 57.8 % ± 10.6; 170 of 292, 58.2 % ± 10.0 | 105 of 153, 68.6 % ± 7.2; 111 of 154, 72.1 % ± 7.7 | 133 of 189, 70.4 % ± 8.9; 152 of 211, 72.0 % ± 7.8 |
| Inside the line | 61 of 1,894, 3.2 % ± 1.4; 71 of 1,858, 3.8 % ± 1.3 | 27 of 1,838, 1.5 % ± 0.9; 30 of 1,831, 1.6 % ± 1.0 | 13 of 1,966, 0.7 % ± 0.5; 17 of 1,944, 0.9 % ± 0.7 |

Four words chosen as examples, in the paragraphs of all the hands:

| | Opens a line | Is elsewhere |
|---|---:|---:|
| `ychor` | 15; 16 | 0; 0 |
| `chor` | 9; 10 | 199; 207 |
| `dshedy` | 27; 27 | 3; 4 |
| `shedy` | 7; 7 | 401; 395 |

### Per 100 lines

| Per 100 lines | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| *Lines* | 1,133; 1,136 | 914; 924 | 856; 891 |
| Signs read as added | 17.3 ± 3.1; 16.2 ± 3.0 | 17.1 ± 3.4; 18.3 ± 3.5 | 22.1 ± 8.8; 23.5 ± 8.6 |
| Words read as already so, beyond the ordinary share | 5.4 ± 5.3; 5.1 ± 5.1 | 16.4 ± 5.8; 14.7 ± 5.6 | 27.9 ± 8.2; 26.7 ± 7.9 |
| *Extra signs* in the first word | 49.0 ± 14.1; 49.5 ± 14.2 | 55.0 ± 13.5; 54.6 ± 12.6 | 33.4 ± 10.2; 30.6 ± 9.6 |
| The same, without the signs read as added | 31.6 ± 15.0; 33.3 ± 15.3 | 37.9 ± 15.2; 36.3 ± 15.2 | 11.3 ± 13.3; 7.0 ± 12.2 |

*Lines*: those whose first word is usable. *Extra signs*: the length of the first word, in signs, minus the mean length of the inner words of its page.

The gesture is common in the three hands, but these numbers do not rank them. With only the 2nd words of the lines as ordinary words, 20, 24 and 35 signs per 100 lines are read as added (IT: 19, 23 and 37). The added signs explain about a third of the extra length of the first word in hands 1 and 2. In hand 3 the margin is too wide to tell.

### The balance of first words

How many first words of each sort, and how many if first words were like the inner words of their page. The margin is that of the difference. *Tall letter further on*: `k`, `t`, `p`, `f`, `cth`, `ckh`, `cph` or `cfh` later in the word. *Another sign*: neither `d`, `y`, `s` nor `ch`, `sh`.

| First words, seen (expected) ± half-margin | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| `ch`, `sh`, no tall letter further on: as they are | 108 (331) ± 41; 109 (327) ± 40 | 51 (180) ± 52; 48 (182) ± 56 | 68 (181) ± 32; 68 (185) ± 34 |
| – behind `d`, `y`, `s` | 167 (16) ± 34; 165 (19) ± 33 | 109 (4) ± 39; 113 (4) ± 42 | 156 (2) ± 75; 180 (2) ± 87 |
| – behind another sign | 51 (49) ± 22; 47 (46) ± 21 | 80 (31) ± 15; 79 (31) ± 19 | 35 (25) ± 21; 39 (27) ± 29 |
| – in all | 326 (396) ± 32; 321 (392) ± 32 | 240 (215) ± 39; 240 (217) ± 39 | 259 (208) ± 66; 287 (215) ± 80 |
| `ch`, `sh`, a tall letter further on: as they are | 43 (93) ± 17; 43 (93) ± 16 | 5 (76) ± 25; 6 (76) ± 25 | 8 (66) ± 18; 6 (69) ± 18 |
| – behind `d`, `y`, `s` | 18 (0) ± 9; 20 (0) ± 10 | 14 (0) ± 9; 12 (0) ± 10 | 12 (0) ± 8; 11 (0) ± 6 |
| – behind another sign | 10 (1) ± 6; 12 (1) ± 6 | 2 (2) ± 4; 1 (2) ± 3 | 0 (1) ± 1; 0 (1) ± 1 |
| – in all | 71 (94) ± 12; 75 (95) ± 14 | 21 (79) ± 24; 19 (78) ± 25 | 20 (66) ± 21; 17 (70) ± 20 |
| `daiin`, `dain`, `saiin`, `sain` | 72 (64) ± 28; 69 (68) ± 26 | 74 (22) ± 34; 71 (24) ± 32 | 124 (12) ± 66; 121 (13) ± 63 |
| `a…` | 1 (21) ± 10; 1 (17) ± 8 | 2 (45) ± 16; 2 (39) ± 15 | 3 (79) ± 29; 2 (78) ± 27 |
| `o…` | 226 (158) ± 47; 229 (160) ± 44 | 77 (211) ± 57; 82 (215) ± 57 | 139 (210) ± 31; 148 (220) ± 39 |
| `q…` | 180 (117) ± 48; 181 (118) ± 49 | 208 (202) ± 36; 210 (204) ± 38 | 69 (156) ± 36; 70 (162) ± 40 |
| `l…` | 7 (6) ± 9; 7 (7) ± 9 | 40 (33) ± 28; 39 (34) ± 28 | 14 (52) ± 37; 14 (58) ± 40 |
| `d` before `ch`, `sh` | 83 (14) ± 18; 83 (15) ± 18 | 67 (2) ± 26; 69 (2) ± 27 | 62 (1) ± 35; 62 (1) ± 35 |
| `d` before `k`, `t` | 0 (0) ± 0; 0 (0) ± 0 | 0 (0) ± 1; 0 (0) ± 1 | 2 (0) ± 4; 2 (0) ± 4 |
| `d` before `a` | 91 (91) ± 35; 85 (94) ± 32 | 77 (42) ± 30; 74 (42) ± 28 | 109 (23) ± 46; 102 (24) ± 46 |
| `d` before `o` | 28 (22) ± 8; 36 (22) ± 10 | 10 (7) ± 9; 12 (8) ± 10 | 6 (2) ± 3; 11 (2) ± 6 |
| `y` before `ch`, `sh` | 87 (1) ± 31; 85 (1) ± 28 | 41 (1) ± 22; 43 (2) ± 26 | 97 (1) ± 48; 120 (2) ± 62 |
| `y` before `k`, `t` | 71 (35) ± 19; 71 (38) ± 20 | 60 (21) ± 18; 60 (22) ± 18 | 58 (15) ± 11; 59 (16) ± 11 |
| `y` before `a` | 3 (0) ± 4; 2 (0) ± 3 | 2 (0) ± 3; 3 (0) ± 3 | 4 (0) ± 4; 5 (0) ± 5 |
| `y` before `o` | 12 (1) ± 8; 11 (0) ± 7 | 1 (0) ± 2; 1 (0) ± 2 | 2 (0) ± 3; 1 (0) ± 2 |
| `s` before `ch`, `sh` | 15 (2) ± 7; 17 (3) ± 8 | 15 (1) ± 10; 13 (1) ± 8 | 9 (0) ± 9; 9 (0) ± 9 |
| `s` before `k`, `t` | 0 (0) ± 1; 0 (1) ± 1 | 0 (0) ± 0; 0 (0) ± 0 | 1 (0) ± 2; 1 (0) ± 2 |
| `s` before `a` | 18 (6) ± 9; 16 (8) ± 8 | 59 (10) ± 32; 51 (12) ± 27 | 80 (4) ± 56; 82 (4) ± 56 |
| `s` before `o` | 42 (4) ± 12; 45 (6) ± 12 | 66 (3) ± 40; 74 (3) ± 47 | 36 (1) ± 24; 34 (1) ± 21 |
| `t` before `ch`, `sh` | 21 (17) ± 12; 20 (15) ± 12 | 34 (3) ± 14; 32 (3) ± 14 | 16 (2) ± 8; 17 (2) ± 8 |
| `o` before `ch`, `sh` | 27 (0) ± 14; 27 (1) ± 14 | 5 (1) ± 6; 6 (1) ± 7 | 7 (1) ± 6; 9 (1) ± 10 |
| `p` before `ch`, `sh` | 0 (1) ± 1; 0 (1) ± 1 | 15 (3) ± 13; 12 (3) ± 12 | 4 (1) ± 4; 4 (1) ± 3 |
| `cth`, `ckh`, `cph`, `cfh`, anywhere in the word | 34 (137) ± 22; 34 (139) ± 24 | 17 (52) ± 15; 18 (52) ± 16 | 11 (34) ± 15; 10 (36) ± 14 |
| `t`, `k`, `p`, `f` just before `ch`, `sh`, anywhere | 209 (130) ± 28; 214 (132) ± 32 | 93 (37) ± 33; 90 (40) ± 35 | 45 (42) ± 15; 47 (45) ± 13 |

- **Words in `ch` or `sh` without a tall letter further on** are all there in hands 2 and 3, bare or behind a sign. In hand 1, 70 ± 32 of 396 are not found. In hand 2 a third of those found are behind another sign: `t` (33 of 80 in ZL), `l` (25) or `p` (14).
- **Those with a tall letter further on,** such as `chckhy`, seldom open the line in hands 2 and 3, even behind a sign: there is a choice of words too. In hand 1, 71 of the 94 expected are found.
- **The sign fits the next one.** The surplus is mostly `y` before `ch`, `sh`, `k` and `t`, `d` before `ch` and `sh` (before `a` too in hands 2 and 3), and `s` before `o` and `a`.
- **Crossed tall letters** (`cth`, `ckh`, `cph`, `cfh`) are three to four times rarer than expected in the first word. This is a lead, not a result.

### Two controls

**Other places.** The same reading for words in `d`, `y` or `s` that do not open the line and have no drawing beside them. There is no surplus to explain there, so the share is that of these words (their number in brackets).

| Read as added, % of the words in `d`, `y` or `s` at this place | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| First word of the line | 41 ± 6 (476); 39 ± 6 (476) | 38 ± 9 (408); 41 ± 9 (411) | 39 ± 13 (481); 41 ± 12 (506) |
| Second word | 9 ± 8 (126); 7 ± 6 (146) | 8 ± 10 (65); 1 ± 6 (68) | 13 ± 13 (39); 14 ± 20 (42) |
| Last word | 3 ± 2 (379); 3 ± 2 (404) | 1 ± 2 (159); 2 ± 2 (166) | 8 ± 11 (87); 4 ± 7 (89) |

**Other signs.** The whole rule of the protocol, for the other signs that open at least 20 lines beyond their ordinary share.

| Hand | Sign | Openings (surplus) | Added | Answers |
|---|---|---|---|---|
| 1 | `t` | 64 (34); 61 (34) | 16 [−11, 44]; 28 [−15, 70] | undecided · undecided · undecided |
| 1 | `o` | 226 (68); 229 (69) | 85 [31, 140]; 79 [28, 129] | undecided · undecided · undecided |
| 1 | `q` | 180 (63); 181 (63) | 3 [−4, 10]; 2 [−5, 8] | no · no · mostly |
| 2 | `t` | 80 (63); 81 (64) | 54 [38, 71]; 58 [42, 74] | yes · no · undecided |
| 2 | `p` | 31 (28); 27 (24) | 91 [43, 138]; 91 [30, 152] | undecided · no · undecided |
| 3 | `t` | 56 (43); 54 (39) | 55 [−5, 115]; 47 [−8, 103] | undecided · undecided · undecided |

The gesture may not be limited to `d`, `y` and `s`: `t` gets *oui* in hand 2 and is undecided in hands 1 and 3. These `t` and `p` do not look like unmarked starts of paragraphs. A reviewer found that none of the 111 lines that they open in hand 2 follows a short line (under three quarters of the median length of the lines of the page, in signs), while 64 of the 103 marked first lines do.

### The leaning of the test

Simulated books where a part of the surplus is a sign put before a word of the page and the rest is already so. The cells give the mean share read as added. In the first rows the sign is put only before `ch` or `sh`, for true shares of 30 to 70 % (20 books each). In the last row the simulated scribe does what we read: each sign added as often, before the same sorts of words. The cell then gives the true share first (40 books each). It is 73 and not 69.5 in hand 1 because the simulated surplus of each sign is the one published by study 163.

| True share | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| Only before `ch`, `sh`: 30 % | 38; 36 | 38; 38 | 40; 38 |
| Only before `ch`, `sh`: 40 % | 45; 43 | 50; 49 | 50; 48 |
| Only before `ch`, `sh`: 50 % | 58; 56 | 57; 57 | 59; 57 |
| Only before `ch`, `sh`: 60 % | 65; 64 | 66; 66 | 69; 67 |
| Only before `ch`, `sh`: 70 % | 77; 76 | 76; 75 | 78; 76 |
| As we read it | 73 %: 68; 67 | 51 %: 49; 47 | 45 %: 48; 46 |

The leaning depends on the gesture. If the signs were put only before `ch` or `sh`, our readings would stand for true shares of about 64, 45 and 36 % in hands 1, 2 and 3. If the scribes did what we read, the test is on average within 6 points of the truth, mostly below it. One book alone can be further off: by up to 16 points in a reviewer's run. Other gestures mislead the test far more: see the calibration in the protocol.

### Not the end of a word cut at the margin

If the opening sign were the end of a word cut at the end of the line above, that line would often end with a sign that rarely ends a word (less than 5 % of its uses inside lines). The line above is the one numbered just before, if its last word is readable. *Cut word* tells how often this would be: among the inner words that end with this sign, the share whose sign just before it rarely ends a word.

| Before a line opened by | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| `d` and `ch` or `sh` | 3 of 83 (cut word: 16 %); 3 of 83 (cut word: 16 %) | 2 of 66 (cut word: 94 %); 2 of 68 (cut word: 94 %) | 3 of 62 (cut word: 96 %); 1 of 62 (cut word: 96 %) |
| `y` and `ch` or `sh` | 7 of 85 (cut word: 96 %); 8 of 84 (cut word: 95 %) | 0 of 41 (cut word: 99 %); 0 of 43 (cut word: 98 %) | 2 of 96 (cut word: 98 %); 2 of 119 (cut word: 52 %) |
| `s` and `ch` or `sh` | 0 of 15 (cut word: 40 %); 1 of 17 (cut word: 42 %) | 1 of 15 (cut word: 91 %); 1 of 13 (cut word: 89 %) | 0 of 9 (cut word: 92 %); 0 of 9 (cut word: 92 %) |
| another sign, % | 4.9; 5.3 | 3.8; 3.7 | 5.4; 2.1 |

For `y`, and for `d` in hands 2 and 3, this explanation is very unlikely. For `d` in hand 1 the count could hardly tell. The 52 % for `y` in hand 3 comes from the limit of 5 %: there, `d` ends a word in 4.75 % of its uses in ZL and in 5.02 % in IT.

### Not copied from the line starts just above

Lines opened by `d`, `y` or `s` before `ch` or `sh`. In how many is the rest of the word already the first word of one of the three lines above on the page, with or without its first sign? The control takes the fourth to the sixth line above.

| | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| Lines | 185; 185 | 123; 125 | 168; 191 |
| The rest is in one of the three lines above | 4; 4 | 8; 7 | 4; 7 |
| Control: the 4th to the 6th line above | 6; 7 | 7; 8 | 9; 10 |

Such copies are rare, and no more frequent than with lines further up. At f75r.42 to 45, the example of the report, a copy is possible.

### Leads, not results

- **The second word.** After a first word without `ch` or `sh` in its first two signs, the second word begins with `ch` or `sh` more often than after the same word inside the lines. Only first words found there at least three times are counted, with a second word that is an inner word. A sign put before a fixed text does not explain this.

| Second words in `ch` or `sh`, seen (expected), lines | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| After all these first words | 184 (110), 353; 194 (122), 374 | 192 (142), 401; 195 (150), 410 | 148 (103), 308; 151 (107), 320 |
| After `daiin`, `dain`, `saiin`, `sain` | 32 (21), 69; 31 (19), 66 | 47 (33), 72; 45 (32), 69 | 80 (51), 122; 75 (50), 120 |

- **A sign that stands alone.** In 13, 26 and 34 ordinary lines of hands 1, 2 and 3 in ZL (9, 17 and 9 in IT, 28 in both), a `d`, a `y` or a `s` opens the line and is separated from the next word, a usable one, as in f79r.20 `y.shal` and f83v.25 `y.shey`. ZL marks this space as doubtful in 59 of these 73 lines. The measure leaves them aside.

**Not done.** Nobody looked at a photograph for this study. Is there a gap after the opening sign, or does it stand out into the margin? This is left for a test with its own protocol.

## Reproduce

Python 3.9 or later, standard library only, no network, from the root of the repository.

```sh
python3 -B research/2026-12-24-signe-ajoute/ajoute.py etalonner --verifier
python3 -B research/2026-12-24-signe-ajoute/ajoute.py mesurer --verifier
python3 -B research/2026-12-24-signe-ajoute/recompte.py
python3 -B research/2026-12-24-signe-ajoute/apres_coup.py --verifier
```

The calibration takes four to ten minutes on four cores, and must print `ETALONNAGE.json identique`. The next two commands take a few seconds and need `RESULTAT.json`, which `ajoute.py mesurer` writes. The last one takes one or two minutes on four cores and must print `APRES_COUP.json identique`. `recompte.py` recomputes everything from this note alone, with its own reader and its own search for the mixture (nested bisections instead of expectation-maximisation), then compares.

## Credits

Programs and texts: Claude (Anthropic), an AI assistant. The second program was written by five other instances of Claude, one after the other. They saw this note and a copy of the text in which the opening words had been replaced by simulated ones, not the first program. Others criticised the plan and the first program. No human has reviewed them. Transliterations: ZL by René Zandbergen and Gabriel Landini, IT by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)).
