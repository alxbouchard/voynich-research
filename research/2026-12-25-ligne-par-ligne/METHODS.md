# Methods · At each new line, does the scribe start afresh?

**Published before the answer was computed.** [Report, in French](RAPPORT.md) · [Protocol, in French](PROTOCOLE.md) · [Program](ligne.py) · [Second program](recompte.py) · [Trials with a known answer](ESSAIS.json) · [Results](RESULTAT.json) · [All frequent letters](TOUTES.json) · [Real texts, for comparison](temoins.py) and [their output](TEMOINS.json) · [Added afterwards](apres_coup.py) and [its output](APRES_COUP.json)

**Result.** *Undecided* (*indécis*). About 40 % of the habit seems to pass to the next line, more than by chance and less than all; we cannot say whether it is more or less than half. A check announced here turned out to be too weak, and the same weakness touches the main measure: the likeness of close lines may be enough. Details are in [Results](#results). Apart from these lines, that section and the end of *Commands*, this page is the one published in commit `693bca1c`.

## What was seen before publication

- Everything inside the lines, even across a drawing. The two habits were found there, after the fact.
- Lines that do not follow each other, 2 to 14 lines apart.
- The number of usable line ends and pairs of words, by scribe and by distance, counted without the letters.
- In a first exploration inside the lines, chance was taken from the lines −3 to +3, the two adjacent ones included, for all pairs of signs. No figure was given for the adjacent lines alone.
- Likenesses between successive lines, for all signs and not for these two choices. For scribe 1, in the middle of the line, words a little shifted from one line to the next begin with the same sign 15 % more often than by chance ([study 164](../2026-12-23-signe-du-dessus/RAPPORT.md)). In the B pages, a word comes back at the same rank of the next line 1.7 times as often as by chance ([study 78](../2026-12-18-listes-et-nombres/RAPPORT.md)). There too, the last word of a line and the first of the next end in the same two signs about 1.1 times as often as chance on the same page gives, but no more than when whole lines are shuffled inside their paragraph: 104 for 101.6 in ZL ([study 155](../2026-12-15-fins-de-ligne/RAPPORT.md)). The opposite is also known: successive lines avoid the same opening sign (rule 6). And tails from the line above fall less often on a `t` than on other letters ([study 166](../2026-12-24-place-au-dessus/RAPPORT.md)).

**Not computed**, neither here nor in any earlier study we found in this repository: for these two choices, whether the end of a line agrees with the start of the next one, or whether two successive lines are alike. `ligne.py --essais` was run with a check that stops the program if it ever compares the letters of a line with those of the next line. It never did.

Changes made on the way, before the comparison:

- A first version followed only the last letter written, for both choices. Inside the lines, this does not describe `ch` and `sh`.
- A second one gave every cut the same weight. Giving every pair of words at a line end the same weight is more precise on the trials below.
- A reviewer, another AI assistant, then tried to break the protocol with fabricated letters. Three rules were added after its report: the answer *he takes the other letter*, the check against the line above, and no common answer when the whole and one of its parts disagree. The real texts were counted again, in both ways. After a second reading, one count was added beside the answer: chance without the lines two places apart.

## Text

Transcriptions ZL and IT, read with `regles.py`, the reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): paragraph text (`P0`), hands 1, 2 and 3 of Lisa Fagin Davis, folded sheets. Where a transcriber gives two readings, `[a:b]`, the first is used. A sign is one of `cth ckh cph cfh ch sh` or a single EVA letter. A code such as `@192;` is one unreadable sign. Any space separates two words: sure (`.`), doubtful (`,`) or a drawing (`<->` or `<~>`).

The paragraph lines of a page written by hands 1, 2 or 3 are numbered in order. *Line l + d* is the line d places further on the same page, if the same hand wrote it. A line *continues* when the next one, with the next number in the transcription, belongs to the same paragraph.

## Carriers

| Choice | First letter | Second letter | Signs that block |
|---|---|---|---|
| `k` or `t` | `k`, `ckh` | `t`, `cth` | `p`, `f`, `cph`, `cfh` |
| `ch` or `sh` | `ch` | `sh` | none |

- A *carrier* is a word with exactly one sign of the choice, no blocking sign and no unreadable sign (`*`, `?`).
- A word *blocks* if it has two or more signs of the choice, a blocking sign, or an unreadable sign. The first word of a paragraph always blocks, because it follows rule 7. A line opens a paragraph where the transcription marks `<%>`.
- Any other word is *empty*.

## Two habits, inside the lines

For the j-th carrier after a carrier in the same line, the table gives how often both have the same letter, and how often chance would give it. For chance, in each of the lines −3, −2, +2 and +3, the first carrier is compared with the carrier nearest to the place of the second, and the second with the one nearest to the place of the first. A place is the number of words before, divided by the number of words in the line. The nearest carrier must be less than 0.15 away; on a tie, the left one is taken. The mean of these comparisons is the expected value. A pair without any is dropped. ZL, scribes 1 to 3:

| Next carrier | `k` or `t` | expected | `ch` or `sh` | expected |
|---|---:|---:|---:|---:|
| 1st | 63.0 | 58.5 | 64.7 | 60.7 |
| 2nd to 5th | 58.7 | 57.3 | 63.1 | 59.7 |
| 5th alone | 56.9 | 56.1 | 59.3 | 60.2 |

IT gives the same picture (`ESSAIS.json`, `habitude selon le rang`). For `k` or `t`, the last letter matters most and little is left beyond it. For `ch` or `sh`, a taste lasts for several words. So the two choices are not counted in the same way:

- `k` or `t`: on each side of a cut, only the nearest word that is not empty counts. If it blocks, there is no carrier on that side.
- `ch` or `sh`: every carrier counts, and words that block are skipped.

## The share that passes

**Cut.** The place between two consecutive words, inside a line or from the last word of a line to the first word of the next.

**Pairs.** A carrier with `a` words between it and the cut, before the cut, and one with `b` words after it, are `a + b + 1` words apart. Only pairs at most 7 words apart are kept. *Near* pairs are 1 to 3 words apart, *far* pairs 4 to 7. The two classes are counted apart, each with its own yardstick.

**What chance gives.** The same places in other lines, in the same class of distance:

- *At a line end*, between line l and line l + 1, for d = −3, −2, −1, 2 and 3: the end of line l with the start of line l + d, and the end of line l + 1 − d with the start of line l + 1. None of these pairs of lines follow each other in reading order. The end of a line that does not continue and the start of a line that opens a paragraph are never used, on either side.
- *Inside a line* of n words, after c words, 3 ≤ c ≤ n − 3, with no drawing at the cut: for d = −3, −2, 2 and 3, if line l + d has N ≥ 6 words, it is cut after k words, k = `int(c / n * N + 0.5)` kept between 3 and N − 3, even at a drawing. The left side of each line is paired with the right side of the other.

For one cut and one class, each comparison that has at least one pair gives the share of its pairs with the same letter. The mean of these shares is what chance gives for every pair of this cut in this class. Without any comparison, the cut is dropped for this class. In `ESSAIS.json`, `coupures` counts the cuts with at least one pair and one comparison, both classes taken together.

**Habit.** For one choice, one class and one scribe: N pairs, S of them with the same letter, and E the sum of what chance gives them. `h = (S − E) / (N − E)`. It is 0 by chance and 1 if the letter is always the same.

**Share that passes.** Over the choices, classes and scribes concerned: `λ = Σ (S − E) / Σ h (N − E)`, where S, N and E are counted at the line ends and h inside the lines. If nothing passes, λ is 0. If a line end changes nothing, λ is 1. Chance can push it below 0 or above 1. If the habit inside the lines, `Σ h (N − E)`, is 0 or less, there is no λ (`null` in the files).

**Weight of each habit.** Every pair at a line end counts once. `ch`/`sh` has more of them, because all its carriers count: 12,315 of the 14,592 pairs in ZL, 12,516 of 14,851 in IT. With the numbers of pairs at line ends, and the habits and chance seen inside, `ch`/`sh` weighs 7 times as much as `k`/`t` in ZL and 9 times in IT. With chance taken from lines 2 or 3 places away only, it is 5.9 and 7.2 times (`déjà su` in `ESSAIS.json`). So the common answer is mostly that of `ch`/`sh`, and the answer of each habit is given beside it. Inside the lines, a pair counts at each cut between its two words.

**Margin.** 10,000 times, the folded sheets of each scribe are drawn at random with replacement, with their line ends and their insides. The margin runs from the 2.5th to the 97.5th percentile. The habit inside the lines has its own margin, computed in the same draws: `Σ h (N − E) / Σ (N − E)`, with N and E from the line ends. A draw where this habit is 0 or less gives no λ either. It is left out of the margin of λ, but kept in the margin of the habit.

## Decision

The conditions are tried in this order:

| Answer | Condition |
|---|---|
| *No object* (*sans objet*) | the margin of the habit inside the lines reaches 0: nothing sure could pass |
| *He takes the other letter* (*il prend plutôt l'autre lettre*) | the whole margin of λ is below 0 |
| *He goes on* (*il continue*) | λ is at least 0.5 and the whole margin is above 0 |
| *He starts afresh* (*il repart*) | the whole margin of λ is below 0.5 |
| *Undecided* (*indécis*) | otherwise |

These answers are given for scribes 1, 2 and 3 with both choices together (the whole), for each scribe and for each choice. Then, in this order:

1. **ZL and IT.** The answer must be the same in both. If one says *afresh* and the other *the other letter*, it is *afresh*. Otherwise it is *undecided*. The next steps use these agreed answers.
2. **No common answer** (*pas de réponse commune*) if, among the whole and the three scribes, or among the whole and the two choices, one answer is *goes on* and another is *afresh* or *the other letter*.
3. **The line above.** The whole is measured again with chance taken from the line above only, d = −1 at the line ends: the end of line l with the start of line l − 1, and the end of line l + 2 with the start of line l + 1. These are the nearest lines, but not in reading order. The habit inside the lines keeps its usual yardstick. *Goes on* stands only if this margin is wholly above 0 in ZL, and also in IT. If it fails in one of them, *goes on* becomes *he goes on, or two neighbouring lines are alike* (*il continue, ou deux lignes voisines se ressemblent*).
4. In all other cases, the answer of the study is that of the whole.

One half lies between real prose and real verse (below). *Afresh* therefore means that less than half of the habit passes, not that nothing does. The answers of scribes and choices have no check against the line above. If one of them is *undecided* or *no object*, the common answer says nothing about it.

## Trials with a known answer

**Fabricated books.** Words and places are those of the manuscript. Only the letters of the carriers are drawn: from the place in the line, the scribe, the drift of the page, a taste, and, for `k` or `t`, a repeat of the last letter (7/10 of the habit; the taste makes up the rest). The habit has the strength seen inside the lines. The taste changes at the line end. When nothing changes there, it changes at a random word of the next line instead. 100 books per row, half on the places of ZL and half on those of IT, 200 draws each. Every rule above applies, except the agreement of ZL and IT:

| Fabricated truth | afresh | undecided | goes on | goes on, or alike | no common answer | other letter | no object | median λ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| The line end always resets | **86** | 8 | 0 | 0 | 4 | 2 | 0 | 0.04 |
| Nothing changes at one line end in four | 43 | 41 | 2 | 1 | 13 | 0 | 0 | 0.22 |
| … one in two | 3 | 62 | 15 | 12 | 8 | 0 | 0 | 0.42 |
| … three in four | 0 | 12 | **57** | 25 | 5 | 0 | 1 | 0.68 |
| The line end never changes anything | 0 | 4 | **79** | 15 | 0 | 0 | 2 | 0.96 |
| Goes on for `k`/`t`, afresh for `ch`/`sh` | 10 | 8 | 1 | 0 | **80** | 1 | 0 | 0.14 |
| Afresh for `k`/`t`, goes on for `ch`/`sh` | 0 | 9 | 37 | 14 | **36** | 0 | 4 | 0.68 |
| Only scribe 1 goes on | 3 | 39 | 7 | 6 | **45** | 0 | 0 | 0.38 |
| Only scribe 2 goes on | 48 | 25 | 0 | 0 | **27** | 0 | 0 | 0.14 |
| Only scribe 3 goes on | 20 | 17 | 0 | 0 | **63** | 0 | 0 | 0.18 |
| Resets, page drift twice as strong | **85** | 8 | 0 | 0 | 6 | 1 | 0 | 0.04 |
| Resets, neighbouring lines a little alike (correlation 0.4) | **46** | 39 | 2 | 0 | 13 | 0 | 0 | 0.23 |
| Resets, neighbouring lines much alike (0.7) | **11** | 55 | 2 | 19 | 12 | 0 | 1 | 0.37 |
| Each line takes the opposite taste (−0.7) | 1 | 0 | 0 | 0 | 0 | **99** | 0 | −0.53 |

Bold marks the right answer. What these trials teach:

- A clear mistake is rare. But *afresh* can hide a small share that passes, or one scribe who goes on. *Goes on* can hide `k`/`t` that do not.
- Neighbouring lines that are merely alike were the main trap: without the check against the line above, *goes on* came out 21 times in 100 in the last row but one.
- How alike are neighbouring lines in the manuscript? We have not looked. Lines 2 or 3 places apart can be compared (next paragraph). A correlation of 0.7 between neighbours would leave a third to a half of the taste at these distances. For `ch`/`sh`, which carries most of the answer, nothing is left. For `k`/`t`, a third is left: their neighbouring lines may be that much alike. So a *goes on* for `k`/`t` must be read beside its value against the line above.
- The two rows in bold for *goes on* are cautious. When nothing changes at the line ends, the fabricated habit inside the lines is weaker than the real one: a median of 0.057, against 0.085 in ZL and 0.094 in IT.
- One habit or one scribe alone has less to say. If the line end always resets, the answer is *afresh* 86 times for `ch`/`sh` and 34 for `k`/`t`; 72, 20 and 51 times for scribes 1, 2 and 3. It is wrongly *goes on* 3 times for scribe 2, once for scribe 3, never otherwise.

**Likeness of distant lines**, with the real letters, never for two lines that follow each other. For each carrier, p is the share of the second letter at this place for this scribe: one plus the number of second letters, divided by two plus the number of carriers. The places are, in this order, the first word, the second, the last and the last but one, then three equal parts of the rest: `int(3 * (i - 2) / (n - 4))` for word i, counted from 0, of n. Let e be 1 or 0 (second or first letter) minus p, and w = √(p(1 − p)). A line has E = Σe and W = Σw. Two lines are alike by Σ E·E′ / Σ W·W′, over all pairs of lines at the same distances; a line is alike to itself by Σ (E² − Σe²) / Σ (W² − Σw²).

| ZL (IT) | same line | 2 or 3 lines apart | 4 to 7 | 8 to 14 | what is left 2 or 3 lines apart |
|---|---:|---:|---:|---:|---|
| `ch` or `sh` | 0.129 (0.129) | 0.045 (0.045) | 0.055 (0.052) | 0.046 (0.044) | −1 %, −20 to 14 (1 %, −16 to 16) |
| `k` or `t` | 0.134 (0.134) | 0.071 (0.071) | 0.053 (0.052) | 0.039 (0.039) | 34 %, 22 to 48 (34 %, 22 to 47) |

The lines 8 to 14 places apart stand for what the whole page shares. The last column takes it away: likeness 2 or 3 lines apart minus this value, divided by likeness in the same line minus this value. Its margin comes from 2,000 draws of folded sheets from one pool of 47, where a sheet shared by two scribes counts once for each.

**Known beforehand** (`déjà su` in `ESSAIS.json`). For the whole, each scribe, each choice, and each choice of each scribe: the habit inside the lines and its margin, with 10,000 draws, as under *Margin* above. The only difference is at the line ends. There the pairs are counted but their letters are not compared, so S is not used, and chance comes from the lines d = −3, −2, 2 and 3 alone. Pairs that can only be compared with the line above are dropped: 17 in ZL, 16 in IT. The weight of `ch`/`sh` against `k`/`t` is the ratio of their `Σ h (N − E)` over the classes and scribes.

**Real letters across cuts.** λ, with its margin:

| Case | Right answer | ZL | IT |
|---|---|---|---|
| Cut one or two words after the start of the line | goes on | 0.91 [0.63; 1.25] | 0.88 [0.61; 1.20] |
| Cut one or two words before its end | goes on | 1.31 [0.96; 1.69] | 1.28 [0.93; 1.65] |
| One cut drawn inside each line, 20 times | goes on | 20 of 20 | 20 of 20 |
| Two lines 4 to 12 lines apart, up or down, 18 times | afresh | 12 of 18, 6 undecided | 13 of 18, 5 undecided |

The margins come from 2,000 draws, or 200 for the cuts drawn inside each line. `ESSAIS.json` also has the cuts at a drawing, described below, with 10,000 draws. For the first two rows, both cuts are used, at one word and at two words, except at a drawing. The other lines (−3, −2, +2 and +3) need at least 6 words. They are cut at the same number of words from the same edge, even at a drawing. Both habits are thus at work near the two edges of the line. For `k`/`t` alone, the habit is even 1.7 to 1.8 times as strong just before the line end as in the middle. For these two letters, 0.5 therefore leans towards *goes on*.

With all the rules but the check against the line above, ZL and IT together, the last row gives 12 *afresh*, 6 *undecided* and nothing else. These 18 comparisons share the same text and are not independent. They have fewer pairs than the real successions (4,500 to 10,000 against 14,600). A right *afresh* may still come out as *undecided*. We accept that risk rather than a wrong answer.

## Real texts

`temoins.py` applies the same measure to texts whose history is known, for all pairs of their 16 most frequent letters where neither has less than a fifth of the total. A carrier is a word with exactly one of the two. It counts in both ways: only the nearest word that is not empty, as for `k`/`t`, or all carriers, as for `ch`/`sh`. One random cut is drawn in each line. The classes of distance and the comparisons are those above. The texts are divided by image for Nuremberg (one page or two facing pages), by canto for Dante, by plant for Macer, by scribe and folded sheet for the Voynich. These units are shared among ten parts. Nine parts choose the pairs of letters whose habit exceeds 3 %, and its direction; the tenth measures the share that passes; and so on ten times. Margins: 400 draws of units, without choosing the pairs of letters again.

| Text | Nearest word | Margin | All words | Margin |
|---|---:|---|---:|---|
| Letter drafts of Nuremberg, 15th century, scribe N1 | 0.80 | 0.69 to 0.93 | 0.83 | 0.69 to 0.98 |
| … scribe N9 | 0.67 | 0.59 to 0.76 | 0.78 | 0.71 to 0.88 |
| … scribe N7 | 0.58 | 0.44 to 0.72 | 0.70 | 0.55 to 0.87 |
| Verse: Dante, *Divine Comedy* | 0.11 | −0.04 to 0.29 | −0.34 | −0.60 to −0.16 |
| The same verse, cut three words later | 0.64 | 0.41 to 0.89 | 0.83 | 0.53 to 1.39 |
| Voynich, ZL, with the line 4, 5, 6, 7 or 8 lines lower | −0.19 to 0.12 | | −0.28 to 0.26 | |
| Voynich, IT, the same | −0.16 to 0.12 | | −0.24 to 0.21 | |

- `ch`/`sh` carries most of the answer, so the column *All words* matters most.
- Verse can fall below 0. In Dante the cause is rhyme: two lines in three rhyme with the second line below, and these lines raise what chance gives. With the lines −3, −1 and 3 only, the share is −0.01 (−0.22 to 0.19). So *the other letter* would have more than one possible cause. The same verse cut three words later falls from 0.83 to 0.66 (0.37 to 1.12), and the prose moves by 3 points at most. The reviewer found this, then looked for the same trap in the Voynich: at its line ends, lines two places apart are no more alike than lines three places apart (−0.2 points in what chance gives, both in ZL and in IT, over the cuts that have both, each counted as many times as it has pairs; for `k`/`t` alone, −2 points; not in the result files). The share without these lines will still be given beside the answer.
- For the Voynich, the letters that depend on the line are left out (`p f cph cfh m g`), and every cut inside the lines is used, even at a drawing. The five distances scatter around 0. Two of the twenty margins just miss 0, both for all words and five lines lower: 0.02 to 0.52 in ZL, 0.0002 to 0.41 in IT.
- The Nuremberg texts are those of [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md), read from the same archive, which is not copied here. The Dante is the one of the same study. Its Latin poem, Macer, is too short for this measure: −0.29 (−1.15 to 0.17) and −0.20 (−3.10 to 0.97).

## Published without a decision

None of these can change the answer of the study. Unless stated, each gives a share, a margin and an answer by the first table above, for both choices together and for each choice.

- **Each choice for each scribe.** For `k`/`t` and scribe 1, the habit inside the lines is already known to be too weak in IT: 0.05 (−0.02 to 0.12), so the answer will be *no object*. In ZL it is 0.07 (0.01 to 0.13).
- **Different words.** Only pairs whose two words remain different once `k t ch sh` are replaced by one mark and `ckh cth` by another. This applies to every pair: at line ends, inside, and in the comparisons.
- **The line above only**, for each choice apart. For both together, it is part of the decision. If the answer is *afresh* while the line above alone gives *goes on*, we will say so beside it.
- **Chance without the lines two places apart**: lines −3, −1 and 3 only at the line ends (see Dante, above). The habit inside the lines keeps its usual yardstick.
- **At a drawing.** Cuts inside a line where the space is a drawing, 1 ≤ c ≤ n − 1, take the place of line ends. They are compared like the other cuts inside. This lies inside the lines, so it is already known (`ESSAIS.json`). Both choices together: 1.06 (0.23 to 2.46) in ZL and 0.94 (0.02 to 2.05) in IT, where the margin all but touches 0: with other draws, the answer in IT can be *undecided*. `ch`/`sh`: 1.42 (0.50 to 3.47) and 1.22 (0.29 to 2.56). `k`/`t`: −0.73 and −1.04, *undecided* in both.
- **End to end.** All pairs of carriers between line l, if it continues, and line l + 1, at any distance and in one class. Chance: lines l and l + 1, each with the lines 3 and 2 places before and 2 and 3 places after it. The yardstick is each line with itself: all pairs of two different carriers, against the same four lines. No answer is given, because this share does not run from 0 to 1. In 40 fabricated books of each kind, the median is 0.05 if the line end always resets and 0.33 if it never changes anything.
- **Near pairs alone, far pairs alone.** For `k`/`t`, the habit of far pairs is already known to be too weak: 0.04 (−0.06 to 0.11) in ZL, 0.02 (−0.07 to 0.08) in IT, with 4,000 draws. The answer will be *no object*.
- **One sheet removed**, at line ends and inside, for each sheet of each scribe that has a pair at a line end. The sheet is removed for that scribe only. The full answer of the study is computed again, with every rule above and 2,000 draws. Only the number of sheets for each answer is published. A change can also come from the smaller number of draws. An edition where this sheet has no pair keeps its answers.
- **The other letters.** `temoins.py --voynich` applies the measure used for the real texts to the line ends of the Voynich.

## Results

*Added after the computation.*

**Order of events, 25 December 2026, UTC.** The protocol was committed as [`693bca1c`](https://github.com/alxbouchard/voynich-research/commit/693bca1c70b7e061e176569cb0f168cf75105d5d) at 09:26:45, pushed, and compared with the online files. Then `ligne.py` ran from a clone of that commit and ended at 09:27:16. The second program ended at 09:28:41, and `temoins.py --voynich` at 09:28:51.

**Answer: *undecided* (*indécis*)**, in ZL, in IT and together. We expected *afresh* (*il repart*). Share that passes, with its margin:

| | ZL | IT | Common answer |
|---|---:|---:|---|
| Three hands, both choices | 0.43 (0.18 to 0.78), *undecided* | 0.37 (0.16 to 0.62), *undecided* | *undecided* |
| Hand 1 | 0.32 (−0.10 to 0.87), *undecided* | 0.18 (−0.15 to 0.52), *undecided* | *undecided* |
| Hand 2 | 0.26 (−0.20 to 0.74), *undecided* | 0.41 (−0.05 to 1.04), *undecided* | *undecided* |
| Hand 3 | 0.82 (0.19 to 2.08), *goes on* | 0.65 (0.21 to 1.29), *goes on* | *goes on* |
| `ch` or `sh` | 0.40 (0.12 to 0.76), *undecided* | 0.32 (0.10 to 0.56), *undecided* | *undecided* |
| `k` or `t` | 0.63 (−0.04 to 1.76), *undecided* | 0.73 (0.09 to 2.16), *goes on* | *undecided* |

For the main answer, the gain at the line ends is 0.037 in ZL and 0.035 in IT, against 0.085 and 0.093 inside the lines. It rests on 14,592 and 14,851 pairs on 47 sheets. The answer stays *undecided* without any one of the 47 sheets. The second program finds the same 596 values, with no answer on the edge.

**Announced, without a decision.** *a* afresh, *g* goes on, *u* undecided, *n* no object:

| | Both, ZL | Both, IT | `ch`/`sh`, ZL | `ch`/`sh`, IT | `k`/`t`, ZL | `k`/`t`, IT |
|---|---:|---:|---:|---:|---:|---:|
| Near pairs, 1 to 3 words apart | 0.27 (−0.10 to 0.71) *u* | 0.23 (−0.11 to 0.63) *u* | −0.02 (−0.57 to 0.43) *a* | 0.01 (−0.46 to 0.44) *a* | 0.81 (0.24 to 2.19) *g* | 0.67 (0.10 to 1.80) *g* |
| Far pairs, 4 to 7 | 0.52 (0.20 to 1.11) *g* | 0.44 (0.18 to 0.83) *u* | 0.55 (0.20 to 1.16) *g* | 0.42 (0.15 to 0.79) *u* | −0.17 (−8.64 to 5.35) *n* | 1.36 (−5.74 to 15.95) *n* |
| Different words only | 0.47 (0.21 to 0.82) *u* | 0.40 (0.18 to 0.67) *u* | 0.42 (0.14 to 0.78) *u* | 0.34 (0.12 to 0.58) *u* | 0.73 (0.09 to 1.80) *g* | 0.82 (0.18 to 2.27) *g* |
| The line above only | 0.40 (0.01 to 0.86) *u* | 0.48 (0.12 to 0.91) *u* | 0.33 (−0.14 to 0.84) *u* | 0.40 (0.01 to 0.84) *u* | 0.85 (0.00 to 2.11) *u* | 1.16 (0.33 to 3.02) *g* |
| Without the lines two places apart | 0.40 (0.09 to 0.80) *u* | 0.38 (0.11 to 0.72) *u* | 0.40 (0.06 to 0.81) *u* | 0.35 (0.07 to 0.67) *u* | 0.41 (−0.29 to 1.43) *u* | 0.59 (−0.10 to 2.04) *u* |
| At a drawing | 1.06 (0.23 to 2.46) *g* | 0.94 (0.02 to 2.05) *g* | 1.42 (0.50 to 3.47) *g* | 1.22 (0.29 to 2.56) *g* | −0.73 (−3.77 to 1.02) *u* | −1.04 (−9.23 to 0.90) *u* |
| End to end | 0.40 (0.27 to 0.54) | 0.38 (0.26 to 0.51) | 0.44 (0.30 to 0.62) | 0.42 (0.29 to 0.60) | 0.36 (0.15 to 0.58) | 0.34 (0.13 to 0.55) |

| Hand | `ch`/`sh`, ZL | `ch`/`sh`, IT | `k`/`t`, ZL | `k`/`t`, IT |
|---|---:|---:|---:|---:|
| 1 | 0.33 (−0.17 to 0.92), *undecided* | 0.16 (−0.24 to 0.45), *afresh* | 0.31 (−0.62 to 2.86), *undecided* | 0.46 (−0.78 to 7.40), *no object* |
| 2 | 0.41 (−0.15 to 0.90), *undecided* | 0.52 (−0.15 to 1.20), *undecided* | −0.60 (−2.88 to 0.82), *undecided* | −0.15 (−2.08 to 1.90), *undecided* |
| 3 | 0.54 (−0.00 to 1.87), *undecided* | 0.47 (0.07 to 1.19), *undecided* | 1.94 (0.64 to 5.56), *goes on* | 1.53 (0.66 to 3.93), *goes on* |

All frequent letters, as in the real texts:

| | Nearest word | All words | Nearest, without the lines two places apart | All, without them |
|---|---:|---:|---:|---:|
| Voynich, ZL | 0.46 (0.21 to 0.85) | 0.64 (0.50 to 0.82) | 0.58 (0.32 to 0.92) | 0.73 (0.55 to 0.94) |
| Voynich, IT | 0.42 (0.23 to 0.70) | 0.59 (0.47 to 0.74) | 0.49 (0.27 to 0.77) | 0.66 (0.49 to 0.86) |
| Nuremberg, scribe N9 | 0.67 (0.59 to 0.76) | 0.78 (0.71 to 0.88) | 0.66 (0.57 to 0.76) | 0.77 (0.68 to 0.86) |
| Nuremberg, scribe N1 | 0.80 (0.69 to 0.93) | 0.83 (0.69 to 0.98) | 0.82 (0.70 to 0.96) | 0.86 (0.71 to 1.02) |
| Nuremberg, scribe N7 | 0.58 (0.44 to 0.72) | 0.70 (0.55 to 0.87) | 0.58 (0.42 to 0.73) | 0.69 (0.53 to 0.85) |
| Dante | 0.11 (−0.04 to 0.29) | −0.34 (−0.60 to −0.16) | 0.13 (−0.01 to 0.32) | −0.01 (−0.22 to 0.19) |
| Dante, cut three words further | 0.64 (0.41 to 0.89) | 0.83 (0.53 to 1.39) | 0.64 (0.40 to 0.89) | 0.66 (0.37 to 1.12) |

### Added after the result

`apres_coup.py` writes `APRES_COUP.json`. These counts explain; they decide nothing.

**Our check against the line above was too weak.** The line above can belong to the paragraph before; the next line never does. Lines of one paragraph may be more alike. So the count was made again with comparison lines of the same paragraph only, at the line ends and inside:

| | ZL | IT |
|---|---:|---:|
| The two habits, line above only, as announced | 0.40 (0.01 to 0.86) | 0.48 (0.12 to 0.91) |
| … same paragraph | 0.15 (−0.47 to 0.85) | 0.21 (−0.24 to 0.74) |
| … same paragraph, `ch` or `sh` | 0.03 (−0.81 to 0.86) | 0.11 (−0.45 to 0.66) |
| … same paragraph, `k` or `t` | 0.70 (−0.29 to 1.96) | 0.86 (0.04 to 2.25) |
| The two habits, usual chance, same paragraph | 0.39 (0.03 to 0.94) | 0.26 (0.02 to 0.59) |
| All frequent letters, nearest word, line above only | 0.51 (0.19 to 0.90) | 0.41 (0.13 to 0.76) |
| … same paragraph | 0.51 (0.11 to 1.10) | 0.63 (0.17 to 1.22) |
| All frequent letters, all words, line above only | 0.49 (0.21 to 0.72) | 0.37 (0.15 to 0.61) |
| … same paragraph | 0.71 (0.34 to 1.25) | 0.59 (0.20 to 1.10) |

For the two habits, the margin of the check now contains 0: we cannot say that the order of the lines matters. The answer of the study would still be *undecided*. For all frequent letters, the next line stays more alike than the line above.

**The same weakness touches the main measure.** A reviewer split the line ends by the length of their paragraph, with the program of the study and its rule; the lengths were chosen after the fact. In short paragraphs, most comparison lines come from another paragraph:

| Paragraphs | Comparison lines from another paragraph, % (ZL) | Share of the line ends of hands 1, 2, 3, % (ZL) | ZL | IT |
|---|---:|---:|---:|---:|
| 2 to 4 lines | 70 | 17, 9, 55 | 0.84 (0.16 to 1.67), *goes on* | 0.71 (0.23 to 1.25), *goes on* |
| 5 lines or more | 14 | 83, 91, 45 | 0.29 (0.04 to 0.60), *undecided* | 0.24 (0.03 to 0.51), *undecided* |
| 8 lines or more | 7 | 47, 59, 22 | 0.11 (−0.22 to 0.43), *afresh* | 0.12 (−0.15 to 0.39), *afresh* |

In long paragraphs, where the comparison is fairest, our rule would say *afresh*. So the likeness of close lines may be enough to make the shares of the answer, and we do not know whether anything truly passes from one line to the next for these two choices. Hand 3 *goes on* in the answer; more than half of its line ends are in short paragraphs, but it still goes on in those of five lines or more, and no longer in those of eight or more.

**Two words that touch, or words further apart.** Here "habit" means any link between the same two letters, whether one calls the other or avoids it. *Touching*: the last word of a line and the first of the next. *Further*: pairs with neither of these two words, three to seven words apart. The yardstick is the same kind of pairs around the cuts inside the lines.

| All frequent letters | Nearest word | All words | Touching | Further |
|---|---:|---:|---:|---:|
| 20 prose texts, median (middle half of the texts) | 0.84 (0.62 to 1.12) | 0.85 (0.78 to 1.00) | 0.77 (0.66 to 0.93) | 0.88 (0.71 to 1.30) |
| **Voynich, ZL** | 0.46 (0.21 to 0.85) | 0.64 (0.50 to 0.82) | 0.07 (−0.22 to 0.41) | 0.75 (0.47 to 1.14) |
| **Voynich, IT** | 0.42 (0.23 to 0.70) | 0.59 (0.47 to 0.74) | −0.01 (−0.24 to 0.28) | 0.71 (0.44 to 1.13) |
| … same paragraph, ZL | 0.40 (0.09 to 0.88) | 0.74 (0.52 to 1.03) | −0.05 (−0.41 to 0.31) | 1.01 (0.60 to 1.55) |
| … same paragraph, IT | 0.46 (0.16 to 0.87) | 0.71 (0.49 to 1.00) | 0.02 (−0.26 to 0.36) | 1.11 (0.61 to 2.25) |
| … habits chosen in each hand, ZL | 0.42 (0.25 to 0.67) | 0.61 (0.47 to 0.80) | 0.18 (−0.22 to 0.80) | 0.76 (0.43 to 1.21) |
| … habits chosen in each hand, IT | 0.49 (0.29 to 0.74) | 0.58 (0.45 to 0.77) | 0.28 (−0.05 to 0.71) | 0.82 (0.52 to 1.31) |
| … hand 1, ZL | 0.33 (0.14 to 0.55) | 0.64 (0.44 to 0.99) | 1.83 (−0.14 to 12.38) | 1.18 (0.60 to 3.37) |
| … hand 1, IT | 0.35 (0.16 to 0.58) | 0.49 (0.36 to 0.74) | 0.40 (−0.20 to 1.34) | 0.71 (0.30 to 1.57) |
| … hand 2, ZL | 0.44 (0.01 to 0.94) | 0.75 (0.48 to 1.07) | −0.12 (−0.47 to 0.43) | 0.67 (0.13 to 1.28) |
| … hand 2, IT | 0.51 (−0.05 to 1.18) | 0.97 (0.69 to 1.48) | 0.06 (−0.28 to 0.87) | 1.34 (0.70 to 4.21) |
| … hand 3, ZL | 0.89 (0.33 to 2.63) | 0.47 (0.12 to 0.69) | 0.53 (−0.01 to 1.32) | 0.23 (−0.32 to 0.60) |
| … hand 3, IT | 0.83 (0.30 to 1.95) | 0.43 (0.23 to 0.57) | 0.48 (0.12 to 0.95) | 0.39 (0.04 to 0.62) |
| Dante | 0.11 (−0.04 to 0.29) | −0.34 (−0.60 to −0.16) | 0.08 (−0.01 to 0.19) | −0.36 (−1.29 to 0.02) |
| Macer | −0.29 (−1.15 to 0.17) | −0.20 (−3.10 to 0.97) | −0.11 (−0.49 to 0.26) | 0.19 (−0.14 to 1.03) |

The 20 prose texts are the three Nuremberg scribes and the 17 cartularies of the [HOME-Alcar corpus](https://zenodo.org/records/5600884), 12th to 14th century, by Dominique Stutzmann, Paul Chaffenet and Sergio Torres Aguilar (CC BY 4.0; `Database.zip`, md5 `ae7cdbb52bdcbb3df08e890787aa249b`, not copied here). There, a page is one text region of one image with at least six lines, taken by height, and a unit is an image. A line follows another if it comes later in the edition, lies between 0.5 and 1.6 times the usual distance below, and if the line above is at least 0.8 times as wide as the median line and does not cut its last word (`¬`). Capitals count as small letters. As in the other real texts, one random cut is drawn inside each line, which adds noise: the shares of the smaller books are very uncertain, and some exceed 1 by far. In one book, *further* has no share, since no habit is found inside its lines; the figures are those of the 19 others.

In the Voynich, almost nothing passes between the two words that touch, less than in each of the 20 prose texts (lowest: 0.25). For all words, one prose text of the 20 gives less than the Voynich (lowest: 0.56). Yet the first and the last word of a line are not cut off from the words beside them:

| Two words that touch | ZL | IT |
|---|---:|---:|
| First and second word of a line | 0.92 (0.72 to 1.11) | 0.90 (0.70 to 1.11) |
| Next to last and last word | 0.78 (0.49 to 1.08) | 0.75 (0.50 to 1.05) |
| Last word and first word of the next line | 0.07 (−0.22 to 0.41) | −0.01 (−0.24 to 0.28) |

**This is mostly the link of rule 3.** Two words that touch inside a line do not simply share a letter: the end of the first calls the start of the second. A reviewer saw it, and the program checks it: without the last two signs of the first word and the first two of the second, the link of touching words inside the lines falls from 0.089 to 0.047 in ZL and from 0.088 to 0.043 in IT, and it no longer seems lost at the line end (0.72 (−0.28 to 1.39) and 0.42 (−0.59 to 1.24), very wide margins). [Study 163](../2026-12-22-regles-des-scribes/METHODS.md) had found this loss in the three hands, with a measure made for it. The one used here is coarser: taken one by one, only hand 2 shows it. In hand 3, the further words pass less than the touching ones, the reverse of the whole. When the habits are chosen in each hand before the hands are joined, the share of the touching words is higher, and its margin overlaps that of the further words. The margin of the Voynich also overlaps that of the lowest prose text (0.25 (−0.04 to 0.63)): its rank is clear, the gap is not. For the two habits of this study, without the two touching words the share is 0.67 (0.26 to 1.32) in ZL and 0.48 (0.18 to 0.83) in IT.

**In plain counts.** From one line to the next, how often two carriers have the same letter, out of 100, and how often by the usual chance:

| | ZL, seen / expected | IT, seen / expected |
|---|---:|---:|
| `ch` or `sh` | 62.7 / 61.4 | 62.6 / 61.3 |
| … near pairs | 61.3 / 61.4 | 61.2 / 61.1 |
| … far pairs | 63.1 / 61.4 | 62.9 / 61.4 |
| `k` or `t` | 57.8 / 55.7 | 58.2 / 56.1 |
| … near pairs | 57.1 / 53.8 | 57.0 / 54.3 |

**What stays open.** Whether more or less than half of the habit passes, and whether anything passes at all once the likeness of close lines is set aside. Whether the order of the lines matters for these two choices. Why a part is lost. All the lines of hands 1 to 3 have been used, so this measure cannot settle it.

## Earlier work

Repetition of `k` or `t` from word to word: [Voynich Ninja, thread 3942](https://www.voynich.ninja/archive/index.php/thread-3942-2.html), where a contributor also wonders whether runs of `t` go through line breaks; [issue 12](https://github.com/alxbouchard/voynich-research/issues/12) (JohnnyToxic6986), [issue 24](https://github.com/alxbouchard/voynich-research/issues/24) (pbaylies, reporting Bystroushaak) and [issue 61](https://github.com/alxbouchard/voynich-research/issues/61) (cicada3301_kig). Place of `ch` and `sh` along the line: [Patrick Feaster, 2022](https://ceur-ws.org/Vol-3313/paper12.pdf). We have read only search extracts of the first and the last. We found no count of what passes from one line to the next for these letters.

The general link between neighbouring words stops at the line end (rule 3, [study 163](../2026-12-22-regles-des-scribes/RAPPORT.md)). In the Nuremberg letters, 65 to 83 % of it passes, depending on how the words are read ([study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md)). That link joins the end of a word to the start of the next. The present habits skip words, so the question is a different one.

## Limits

- The habits are small, 3 to 5 points out of 100 (about 1 for `k`/`t` four to seven words apart), and were found on these same pages. No page was kept aside.
- *Afresh* has several possible causes: a pause at each line, a line prepared as a block, lines not written one after the other, or first words that follow a rule of their own. This test cannot tell them apart.
- *Goes on* may be wrong if neighbouring lines share a topic or a mood. The check against the line above catches most of these cases, not all.
- The letters `k`, `t`, `ch` and `sh` are those of the transcribers.
- Nothing here says that `k` and `t`, or `ch` and `sh`, are two forms of one letter, nor what they mean.
- Claude (Anthropic) wrote and checked this study. Other AI assistants reviewed the protocol and wrote the second program. No human has reviewed it.

## Commands

Python 3.9 or later, standard library only, no network. Each command takes about two minutes on four cores. From this folder:

```sh
python3 -B ligne.py --essais        # known answers
python3 -B recompte.py --essais     # second program: inside the lines, and lines 2 to 14 apart
python3 -B temoins.py labels.zip    # real texts; archive described in study 169
```

Once this page is published, and only then:

```sh
python3 -B ligne.py                 # RESULTAT.json
python3 -B recompte.py
python3 -B temoins.py --voynich     # TOUTES.json
python3 -B apres_coup.py --verifier # added afterwards: recounts the Voynich part and compares with APRES_COUP.json
```
