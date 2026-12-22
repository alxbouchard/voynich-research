# Scribal habits recounted hand by hand

**Retrospective recount, 22 December 2026 UTC.** The pages were open and the main effects were known. [French report](RAPPORT.md) · [Protocol](PROTOCOLE.md) · [Synthesis of the rules](../../docs/REGLES_DES_SCRIBES.md) · [Results by hand](REGLES.json) · [Shuffled copies](TEMOINS.json) · [Fabricated texts](COMPARAISON.json) · [Exploratory detail](DETAIL.json)

**Result.** One program counts fifteen writing habits in the ordinary paragraph lines of the ZL and IT transliterations, separately for each hand in Lisa Fagin Davis’s attribution. Ten of the fifteen are followed by hands 1, 2 and 3 in both transliterations. Hands 4 and 5 have two folded sheets each and are not judged. For the order of signs inside words and for the junction between neighbouring words, the reference table comes from the other hands only, so these two habits are shared and not merely similar. The copy procedure of study 79 (version 4) misses at least three habits of the manuscript: consecutive lines avoid opening with the same sign, `p` and `f` fill the first line of a paragraph, and in the B pages `m` and `g` are rarer when a paragraph stops than when it goes on. No cause, language or meaning is established.

## Order and scope

- The purpose of the project is to explain how the text was produced and to prove the rules its scribes followed. The habits tested here come from earlier studies in this repository and from contributors’ proposals. Their definitions and expected directions were set with those results in view. This is a uniform recount, not a discovery and not a preregistration.
- Commit `f49d104b` holds the protocol and the program before any effect was computed on the manuscript. `603db8de` corrects a sheet count in the protocol (hand 3 has 8 sheets, one had been counted twice), also before computing. `7e055a80` holds the results by hand, together with a complement that fixes the comparison with fabricated texts before that comparison was run.
- `detail.py` was written after these results and is **exploratory**. `temoins.py` extends the shuffled control of the protocol from one copy to 200, also after the results.
- Code, runs and text: Claude (Anthropic), in a Claude Code session, at the request of the repository’s maintainer. No independent human reader reviewed this work.

## Inputs and credits

- **Transliterations.** [ZL3b-n.txt](../../voynich_20261028/data/ZL3b-n.txt) by René Zandbergen and Gabriel Landini, and [IT2a-n.txt](../../voynich_20261028/data/IT2a-n.txt) by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). They describe one manuscript and are not two samples.
- **Hands and groups.** Lisa Fagin Davis’s five hands (`$H`) and Prescott Currier’s A and B (`$L`), as recorded in these files. The attribution is itself a scholarly judgement. Hand 1 writes only A pages here. Hands 2 and 5 write only B pages, and hand 3 almost only B pages (79 of its 1,213 lines are in group A and 6 have no group). **Scribe and group can therefore not be separated.**
- **Copy procedure.** [fabriquer4.py](../2026-12-19-fabrication/fabriquer4.py) of study 79, imported unchanged, with [REGLAGES4_A.json](../2026-12-19-fabrication/REGLAGES4_A.json) on the A pages and [REGLAGES4b.json](../2026-12-19-fabrication/REGLAGES4b.json) on the B pages. The repository also contains versions 5 to 7, which were not run here.
- **Timm and Schinner.** [timm_generated_text.txt](../../voynich_phase6/data/timm_generated_text.txt), comment lines removed, pages of 29 lines as its header states ([licence](../../voynich_phase38/sources/timm/LICENSE)).
- **Latin prose.** Pliny, *Natural History*, book 16, [nathist_book16.txt](../../voynich_20261028/controls/input/nathist_book16.txt), pages of 30 lines. A sign is a letter. The lines are those of the digital edition.
- **Latin verse.** *Macer floridus*, 77 plant entries, 2,269 verses, [vers.tsv](../2026-11-18-opcheor-paralleles/latin/vers.tsv) ([source](../2026-11-18-opcheor-paralleles/latin/SOURCE.md)). One verse is a line, one entry is a page.

## Reading rules

- Loci of type `P0` only: 3,885 lines and 33,976 words in ZL, 3,884 lines and 33,455 words in IT. A hand change inside a page (`<@H=n>`) is followed.
- `ch`, `sh`, `cth`, `ckh`, `cph` and `cfh` count as one sign, every other EVA letter as one. The first reading of `[a:b]` is kept. `@nnn;`, `*` and `?` are unreadable: a word with an unreadable edge is left out of the measures that use that edge, and a word with any unreadable sign is left out of the measures on whole words.
- `.` and `,` both separate words. Junctions between words use `.` only, because ZL marks 2,391 spaces as uncertain (`,`). IT marks none, so some of its junctions correspond to spaces that ZL doubts.
- A line *returns* when the next line continues the same paragraph: consecutive number, same page, same hand, no paragraph mark between the two.

## Unit and intervals

The unit of uncertainty is the folded sheet (quire and bifolio in the page header). There are 27 sheets for hand 1, 12 for hand 2, 8 for hand 3 and 2 each for hands 4 and 5. Intervals are the 2.5th and 97.5th percentiles over 1,000 resamples of whole sheets. Below four sheets the program abstains.

**These intervals are slightly too narrow.** In 40 copies per transliteration whose words were shuffled within each page, the interval fell on the expected side in 6.6 % of 2,880 cases, where 2.5 % would be expected (`TEMOINS.json`). The rate reaches 15 % for `p` and `f` in first lines and for the contrast between a paragraph that goes on and one that stops. An interval that barely clears its limit is weak evidence. No correction is made for the number of rules.

## Decision rule

A rule is *followed* by a hand when the interval lies on the expected side in ZL **and** in IT. It is *common* when hands 1, 2 and 3 all follow it. The limits are 0.9 for the places of `q`, `o`, `n` and `m`, the interval of Pliny’s Latin for the order of signs, 0.5 for the junction, 0 for differences and 1 for ratios. The weakening at a line return or a drawing requires non-overlapping intervals.

## Measures

| Measure | Definition |
|---|---|
| Place of a sign | share of its occurrences in first or last place of the word |
| Usual order | over all pairs of different signs in a word, share placed in the order that is more frequent in the **other** hands (tie: one half) |
| Junction | two junctions `(a, b)` and `(c, d)` of the same page, with no shared word: the sum of `log2((n(x, y) + 1) / (n(x) n(y) / N + 1))` learned on the **other** hands must be higher for `a b`, `c d` than for `a d`, `c b`. One half is chance |
| `q` after `y` | share of words in `q` after a word in `y`, minus the share after any other ending, inside the line |
| Line start | share of `d`, `y`, `s` among first words of ordinary lines, minus the share among inner words of the same lines |
| First and last word | mean length in signs, minus the mean of the inner words of the same lines. The last word counts only when the paragraph goes on |
| Same first sign | consecutive ordinary lines of a paragraph that open with the same sign, over the number expected if the lines of that paragraph were reordered |
| `m`, `g` at the line end | share among last words before a return, minus the share among words followed by a sure space |
| Goes on or stops | share of `m`, `g` among last words before a return, minus the share among last words of paragraphs |
| Paragraph start | share of `p`, `t`, `k`, `f` among first words of paragraphs, minus the share among first words of other lines |
| `p`, `f` in first lines | share of words with `p`, `f`, `cph` or `cfh` in first lines of paragraphs, first word excluded, minus the share in other lines, first word excluded |
| Neighbours | adjacent identical words, or words one sign apart, over the number expected if the words of the page were shuffled |

For any tested hand, sheets it shares with another hand are removed from the learning side. For groups A and B and for the comparison texts, tables are learned on every other sheet (or page) and tried on the rest, then the reverse.

## Results by hand

| Measure | Edition | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| `q` first in the word | ZL | 0.993 [0.989, 0.997] | 0.994 [0.989, 0.998] | 0.995 [0.992, 0.997] |
|  | IT | 0.993 [0.989, 0.997] | 0.993 [0.987, 0.998] | 0.995 [0.990, 0.998] |
| `q` followed by `o` | ZL | 0.975 [0.961, 0.988] | 0.980 [0.973, 0.988] | 0.980 [0.973, 0.987] |
|  | IT | 0.974 [0.958, 0.990] | 0.980 [0.973, 0.987] | 0.977 [0.971, 0.984] |
| `n` last in the word | ZL | 0.991 [0.986, 0.996] | 0.992 [0.989, 0.995] | 0.987 [0.981, 0.992] |
|  | IT | 0.989 [0.982, 0.995] | 0.994 [0.991, 0.997] | 0.992 [0.987, 0.996] |
| `m` last in the word | ZL | 0.969 [0.947, 0.987] | 0.963 [0.952, 0.984] | 0.965 [0.950, 0.982] |
|  | IT | 0.950 [0.923, 0.977] | 0.961 [0.947, 0.983] | 0.966 [0.954, 0.983] |
| usual order of signs | ZL | 0.833 [0.822, 0.847] | 0.892 [0.882, 0.902] | 0.885 [0.873, 0.896] |
|  | IT | 0.831 [0.820, 0.845] | 0.889 [0.877, 0.899] | 0.883 [0.870, 0.895] |
| junction inside the line | ZL | 0.601 [0.587, 0.612] | 0.647 [0.632, 0.660] | 0.640 [0.626, 0.652] |
|  | IT | 0.604 [0.588, 0.616] | 0.653 [0.640, 0.665] | 0.657 [0.636, 0.672] |
| junction at a line return | ZL | 0.488 [0.445, 0.529] | 0.506 [0.480, 0.533] | 0.503 [0.477, 0.536] |
|  | IT | 0.485 [0.454, 0.516] | 0.510 [0.483, 0.537] | 0.488 [0.457, 0.511] |
| junction across a drawing | ZL | 0.504 [0.447, 0.557] | 0.527 [0.474, 0.567] | abstention |
|  | IT | 0.515 [0.457, 0.563] | 0.507 [0.443, 0.567] | abstention |
| `q` after `y`, difference | ZL | 0.085 [0.059, 0.108] | 0.269 [0.190, 0.329] | 0.232 [0.197, 0.253] |
|  | IT | 0.082 [0.057, 0.106] | 0.268 [0.188, 0.329] | 0.235 [0.201, 0.255] |
| `d` `y` `s` open lines, difference | ZL | 0.202 [0.141, 0.251] | 0.335 [0.298, 0.382] | 0.506 [0.428, 0.564] |
|  | IT | 0.195 [0.136, 0.244] | 0.332 [0.290, 0.380] | 0.505 [0.425, 0.564] |
| first word longer, signs | ZL | 0.54 [0.42, 0.69] | 0.54 [0.42, 0.71] | 0.25 [0.14, 0.40] |
|  | IT | 0.50 [0.38, 0.66] | 0.52 [0.41, 0.66] | 0.29 [0.20, 0.39] |
| last word longer, signs | ZL | 0.18 [0.06, 0.32] | −0.27 [−0.42, −0.09] | −0.28 [−0.47, −0.12] |
|  | IT | 0.01 [−0.13, 0.17] | −0.37 [−0.54, −0.19] | −0.52 [−0.73, −0.29] |
| same first sign on consecutive lines, ratio | ZL | 0.41 [0.31, 0.53] | 0.54 [0.43, 0.69] | 0.78 [0.60, 0.90] |
|  | IT | 0.40 [0.30, 0.53] | 0.55 [0.45, 0.70] | 0.78 [0.61, 0.90] |
| `m` `g` end lines, difference | ZL | 0.119 [0.091, 0.150] | 0.151 [0.103, 0.219] | 0.297 [0.269, 0.322] |
|  | IT | 0.118 [0.090, 0.149] | 0.155 [0.104, 0.231] | 0.295 [0.268, 0.322] |
| `m` `g`, paragraph goes on minus ends | ZL | 0.003 [−0.088, 0.079] | 0.091 [0.046, 0.150] | 0.226 [0.199, 0.262] |
|  | IT | −0.002 [−0.087, 0.072] | 0.099 [0.049, 0.157] | 0.208 [0.174, 0.249] |
| `p` `t` `k` `f` open paragraphs, difference | ZL | 0.764 [0.693, 0.834] | 0.764 [0.692, 0.818] | 0.811 [0.697, 0.876] |
|  | IT | 0.772 [0.703, 0.838] | 0.771 [0.700, 0.825] | 0.808 [0.698, 0.874] |
| `p` `f` in first lines, difference | ZL | 0.174 [0.147, 0.202] | 0.199 [0.151, 0.251] | 0.156 [0.126, 0.193] |
|  | IT | 0.175 [0.147, 0.206] | 0.203 [0.155, 0.256] | 0.154 [0.122, 0.191] |
| near-identical neighbours, ratio | ZL | 1.34 [1.22, 1.47] | 1.13 [1.00, 1.28] | 1.45 [1.21, 1.61] |
|  | IT | 1.46 [1.32, 1.61] | 1.09 [0.98, 1.25] | 1.46 [1.20, 1.65] |
| identical neighbours, ratio | ZL | 1.33 [0.96, 1.73] | 1.11 [0.91, 1.29] | 1.74 [1.32, 2.13] |
|  | IT | 1.35 [1.01, 1.74] | 1.09 [0.94, 1.27] | 1.67 [1.35, 1.96] |

**Common to hands 1, 2 and 3 (10 of the 15 rules):** place of `q` and `o`, place of `n` and `m`, usual order, junction, `q` after `y`, line start, same first sign, `m` and `g` at the line end, paragraph start, `p` and `f` in first lines. Two of the fifteen rules have two parts of which only one is common: the junction fades at the line return for all three hands, but hand 3 has too few drawings to be judged there; the first word is longer for all three, but the last word is shorter for hands 2 and 3 only. Not common: `m` and `g` rarer at a paragraph stop (hands 2 and 3), near-identical neighbours (hands 1 and 3), identical neighbours (hand 3).

**A longer first word is not a scribal rule.** Pliny’s prose, wrapped by an edition, shows a stronger effect (+1.07 signs), and so does wrapping in general: a long word is more likely to overflow and start the next line.

## Shuffled copies

In 200 copies of each transliteration with the words of every page shuffled, no copy reaches the manuscript for the common rules in any hand. The one exception is one copy of 200 for the same first sign in IT, hand 3. Rules inside the word do not change under this shuffle and are not tested by it. For identical neighbours, hand 1 also exceeds all 200 copies (1.33 in ZL, 1.35 in IT), but its folded sheets vary too much for the rule above.

`essai_synthetique.py` runs the same program on texts written by simple rules, without reading the manuscript. The planted rules are found. On texts without rules, or once words are shuffled, a few intervals miss the null value, in line with the rate measured above.

## Fabricated texts and Latin

Number of runs out of 20 on the expected side, and median, for the copy procedure; value and page-level interval for the two single texts. A dash means that the measure does not apply.

| Measure | Study 79, A: runs on the expected side | median (manuscript) | Study 79, B: runs | median (manuscript) | Timm and Schinner | Pliny |
|---|---|---|---|---|---|---|
| `q` first in the word | 4/20 | 0.892 (0.992) | 14/20 | 0.911 (0.995) | 0.967 [0.950, 0.984] | — |
| `q` followed by `o` | 4/20 | 0.945 (0.976) | 14/20 | 1.000 (0.979) | 1.000 [1.000, 1.000] | — |
| `n` last in the word | 20/20 | 0.984 (0.990) | 20/20 | 0.986 (0.989) | 0.811 [0.763, 0.857] | — |
| `m` last in the word | 20/20 | 0.974 (0.970) | 20/20 | 0.981 (0.965) | 0.774 [0.728, 0.825] | — |
| usual order of signs | 20/20 | 0.853 (0.851) | 20/20 | 0.878 (0.892) | 0.840 [0.827, 0.854] | 0.627 [0.623, 0.631] |
| junction inside the line | 20/20 | 0.575 (0.601) | 20/20 | 0.610 (0.642) | 0.521 [0.509, 0.533] | 0.541 [0.520, 0.563] |
| junction at a line return | 20/20 | 0.493 (0.510) | 20/20 | 0.505 (0.500) | 0.483 [0.453, 0.512] | 0.512 [0.471, 0.551] |
| junction across a drawing | — | — | — | — | — | — |
| `q` after `y`, difference | 20/20 | 0.133 (0.085) | 20/20 | 0.218 (0.247) | −0.003 [−0.013, 0.007] | — |
| `d` `y` `s` open lines, difference | 20/20 | 0.323 (0.208) | 20/20 | 0.434 (0.419) | −0.025 [−0.055, 0.009] | — |
| first word longer, signs | 20/20 | 0.36 (0.53) | 19/20 | 0.14 (0.38) | 0.31 [0.20, 0.41] | 1.07 [0.86, 1.27] |
| last word longer, signs | 0/20 | 0.16 (0.16) | 0/20 | 0.21 (−0.31) | −0.50 [−0.59, −0.41] | 0.20 [−0.04, 0.48] |
| same first sign on consecutive lines, ratio | 7/20 | 1.03 (0.40) | 10/20 | 1.01 (0.67) | 1.03 [0.92, 1.15] | 1.04 [0.83, 1.25] |
| `m` `g` end lines, difference | 20/20 | 0.194 (0.128) | 20/20 | 0.224 (0.220) | 0.309 [0.282, 0.337] | — |
| `m` `g`, paragraph goes on minus ends | 14/20 | 0.026 (0.018) | 14/20 | 0.015 (0.146) | — | — |
| `p` `t` `k` `f` open paragraphs, difference | 20/20 | 0.861 (0.761) | 20/20 | 0.850 (0.790) | — | — |
| `p` `f` in first lines, difference | 20/20 | 0.035 (0.181) | 20/20 | 0.021 (0.170) | — | — |
| near-identical neighbours, ratio | 20/20 | 1.37 (1.35) | 20/20 | 1.47 (1.28) | 1.48 [1.39, 1.57] | 0.79 [0.51, 1.13] |
| identical neighbours, ratio | 12/20 | 1.04 (1.32) | 13/20 | 1.03 (1.38) | 0.80 [0.65, 0.94] | 0.00 [0.00, 0.00] |

- **Missed by the procedure in both groups:** the avoidance of the same first sign (never below 0.90 in 40 runs), and most of the excess of `p` and `f` in first lines (at most 0.045, against 0.17–0.18).
- **Missed on B:** `m` and `g` rarer at a paragraph stop (at most 0.032 against 0.146), and the shorter last word (always longer).
- **Weaker than the manuscript in every run:** the junction inside the line, and `q` in first place.
- **Put in by hand** when the procedure was written: `q` after `y`, the signs of line starts, line ends and paragraph starts. Their agreement confirms nothing about the scribes.
- Timm and Schinner’s text has a clear sign order and a line-end `m`, but a much weaker junction, no `q` after `y`, no line-start signs and no avoidance.

A procedure that reproduces a habit shows that the habit can arise without a message. It does not show that the scribes worked that way.

## Exploratory detail

Added after the results above. Nothing here was predicted.

- **Which junctions.** 37 pairs (ending, beginning) have at least 20 expected occurrences in the six counts (three hands, two transliterations). Fifteen go the same way in all six, at least 1.25 times or at most 0.80 times the expected number. On shuffled text none of 47 does. After `y`: `q` and `s` more often, `a`, `sh` and `ch` less often. After `r`: `a` and `sh` more often, `q`, `d` and `k` less often. After `l`: `q` and `a` less often. After `n`: `k` and `t` less often. After `s`: `q` less often. The junction `r a` depends on word division: ZL marks 28 % of these spaces as uncertain, against 8 % overall.
- **Signs, not ready-made pairs.** Restricted to pairs of words never seen side by side in the other hands, the junction is still found: 0.594, 0.617 and 0.627 in ZL, 0.592, 0.631 and 0.644 in IT, all intervals above 0.57. This selection is conservative, since it removes the most frequent pairs.
- **Which word stands at the edge.** The program hides which word opens or closes the line, or opens the paragraph, and must pick it out with a table of first or last signs from the other hands. It ranks the true word above 69 %, 78 % and 81 % of inner words for line starts, 58 %, 58 % and 65 % for line ends, and 94 %, 93 % and 94 % of other line starts for paragraph starts (ZL; IT within 1 point). Comparing only words of the same length changes little, so word length is not the reason.
- **After a drawing the scribe starts afresh, before it the scribe does not finish.** In ordinary lines cut by a drawing, 47 % (hand 1) and 40 % (hand 2) of the words that follow the drawing begin with `d`, `y` or `s`, close to the line starts of the same hands (42 % and 46 %) and far above their inner words (21 % and 12 %). A table learned on the **line starts of the other hands** picks the word after a drawing against 62 % and 67 % of inner words (ZL; 60 % and 66 % in IT). None of the 586 words after a drawing in ZL, nor of the 597 in IT, begins with `k`, `t`, `p` or `f`, while 7 % and 12 % of line starts do. The word *before* a drawing seldom ends in `m` or `g` (2.3 % and 3.6 %, against 14 % and 16 % at the line end). Hand 3 has 18 cases on two sheets and is not judged. The absence of `k`, `t`, `p` and `f` was reported by MarcoP in 2019 and counted in [issue 23](https://github.com/alxbouchard/voynich-research/issues/23#issuecomment-7885570835) and [proposal 34](https://github.com/alxbouchard/voynich-research/pull/34), which could not decide between a lack of height and a writing habit.
- **Is it one continuous text cut into lines?** If the scribe copied a running text, cut it at the margin and added a sign at the line start, removing that sign should restore the junction with the previous line. It does not: 0.493, 0.504 and 0.502 in ZL, 0.508, 0.502 and 0.518 in IT. The same test on junctions taken inside the line and disguised in the same way gives a median of 0.55, 0.61 and 0.60 in ZL, 0.55, 0.62 and 0.61 in IT, and none of the 40 trials falls as low as the manuscript. This form of the explanation is ruled out for hands 2 and 3 and is unlikely for hand 1. It treats `d`, `y`, `s` and `t` as added signs when the rest of the word is known elsewhere, which is an approximation.
- **From one line to the next.** The first sign of a line helps to predict the first sign of the next, with a table from the other hands: 0.61, 0.62 and 0.57 in ZL, 0.60, 0.62 and 0.56 in IT. Once equal signs are removed, 0.53–0.57 remains. Twelve shuffled controls range from 0.43 to 0.53. Beyond the avoidance, this is only a lead.
- **Latin verse.** In *Macer* the junction holds inside the verse (0.642 [0.630, 0.654]) and nearly vanishes at the verse end (0.521 [0.497, 0.545]). A text composed line by line behaves like the Voynich in this respect, so the break at the line end does not by itself point to a copying procedure. Verses do not avoid the same first letter (0.92 [0.81, 1.04]).
- **Twelve-slot grid.** The grid of study 79 reads 80 %, 87 % and 81 % of the words of the three hands in one pass, against 31 %, 23 % and 19 % once the signs of each word are shuffled. The grid was drawn while looking at the text. [Study 80](../2026-12-21-formation-des-mots/RAPPORT.md) found that a chain on the two previous signs predicts new words better.
- **Length of the last word.** The result for hand 1 depends on the unit. Counted in EVA letters (`ch` = 2), on lines of at least four words without a drawing, the last word is shorter in all three hands: −0.16, −0.50 and −0.44 letter in ZL, −0.35, −0.65 and −0.70 in IT. Counted in signs (`ch` = 1), hand 1 gives +0.05 and −0.11. [Issue 17](https://github.com/alxbouchard/voynich-research/issues/17#issuecomment-7855102212) used letters and reported the same direction in A and B. The two counts agree once the unit is the same.
- **Junction across drawings.** By a different measure (information in bits), hand 2 keeps a small link across drawings (0.12 bit in ZL on 166 pairs, 0.10 in IT on 157). The planned measure does not find it and the sample is small. It is not retained.

## Corrected flaw

A first version of the line-to-line test paired couples that shared a line, so a line could be compared with itself. It gave 0.66–0.78, and up to 0.95 once equal signs were removed. The published version forbids shared lines and equal signs in all four pairings. The first values were never committed.

## Agreement with earlier counts

- Same first sign: 197 cases for 349.39 expected in IT, identical to [issue 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170); 198 for 353.24 in ZL, against 197 for 351.44 there.
- `m` and `g` in B: 416 of 1,847 before a return and 35 of 440 at a paragraph stop in ZL, 419 of 1,848 and 39 of 458 in IT. [Issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869559909) gives 409 of 1,821 and 35 of 437, then 418 of 1,839 and 39 of 456. The selection of lines differs slightly.
- First signs in B: `d` 19.0 %, `y` 17.5 % and `s` 15.0 % of line starts, `p` 55.8 % and `t` 22.2 % of paragraph starts. [Study 81](../2026-12-26-debuts-de-ligne/RAPPORT.md) gives 18.7, 17.5, 15.4, 54.7 and 22.9 %.

## Limits

- The attribution to hands is not independent of the look of the script, and hand and Currier group are almost the same variable here. “Same rules, different strengths” may describe groups of pages, subjects or periods as well as people.
- Eight to 27 sheets per hand, intervals slightly too narrow, about fifty decisions with no correction.
- A rule shared by three hands can come from common training, from a model being copied, from the writing system itself or from the way transcribers cut the text into signs and words.
- Lines, paragraphs and spaces are those of the transcribers. No image was measured, so the space left at the end of a line, or above it, is not controlled here.
- Only paragraph text is counted. Labels, circles and texts around drawings are not covered.
- Nothing here bears on the presence of a message, on a language or on intent.

## Checks and reproduction

Python 3.9 or later, standard library only, no network. From the repository root:

```sh
python3 -B research/2026-12-22-regles-des-scribes/essai_synthetique.py
python3 -B research/2026-12-22-regles-des-scribes/regles.py --verifier
python3 -B research/2026-12-22-regles-des-scribes/comparer.py --verifier
python3 -B research/2026-12-22-regles-des-scribes/detail.py --verifier
python3 -B research/2026-12-22-regles-des-scribes/temoins.py --verifier
```

The four stored outputs were recomputed identically under Python 3.13 and 3.9. The runs take about 7, 12, 6 and 30 seconds on four cores.
