# Scribal habits recounted hand by hand

**Retrospective recount, 22 December 2026 UTC.** The pages were open and the main effects were known. [French report](RAPPORT.md) · [Protocol](PROTOCOLE.md) · [Synthesis of the rules](../../docs/REGLES_DES_SCRIBES.md) · [Results by hand](REGLES.json) · [Shuffled copies](TEMOINS.json) · [Fabricated texts](COMPARAISON.json) · [Exploratory detail](DETAIL.json)

**Result.** One program counts fifteen writing habits in the ordinary paragraph lines of the ZL and IT transliterations, separately for each hand in Lisa Fagin Davis’s attribution. Ten of the fifteen are followed by hands 1, 2 and 3 in both transliterations. Hands 4 and 5 have two folded sheets each and are not judged. For the order of signs inside words and for the junction between neighbouring words, the reference table comes from the other hands only, so these two habits are shared and not merely similar. The copy procedure of study 79 (version 4) misses at least three habits of the manuscript: consecutive lines avoid opening with the same sign, `p` and `f` fill the first line of a paragraph, and in the B pages `m` and `g` are rarer when a paragraph stops than when it goes on. No cause, language or meaning is established.

## Order and scope

- The purpose of the project is to explain how the text was produced and to prove the rules its scribes followed. The habits tested here come from earlier studies in this repository and from contributors’ proposals. Their definitions and expected directions were set with those results in view. This is a uniform recount, not a discovery and not a preregistration.
- Commit `f49d104b` holds the protocol and the program before any effect was computed on the manuscript. `603db8de` corrects a sheet count in the protocol (hand 3 has 8 sheets, one had been counted twice), also before computing. `7e055a80` holds the results by hand, together with a complement that fixes the comparison with fabricated texts before that comparison was run.
- `detail.py` was written after these results and is **exploratory**. `temoins.py` extends the shuffled control of the protocol from one copy to 200, also after the results.
- Code, runs and text: Claude (Anthropic), in a Claude Code session, at the request of the repository’s maintainer. Five other instances of Claude then looked for errors in this study and in the synthesis. One of them wrote its own reader and its own program and found the published figures again. The counts on opposed pairs, on `lk`, on the forms without `o`, on `p` and `f` alone, on plain `t` and `k`, and the three objections below were added after that review. No independent human reader reviewed this work.

## Inputs and credits

- **Transliterations.** [ZL3b-n.txt](../../voynich_20261028/data/ZL3b-n.txt) by René Zandbergen and Gabriel Landini, and [IT2a-n.txt](../../voynich_20261028/data/IT2a-n.txt) by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). They describe one manuscript and are not two samples.
- **Hands and groups.** Lisa Fagin Davis’s five hands (`$H`) and Prescott Currier’s A and B (`$L`), as recorded in these files. The attribution is itself a scholarly judgement. Hand 1 writes only A pages here. Hands 2 and 5 write only B pages, and hand 3 almost only B pages (79 of its 1,213 lines are in group A and 6 have no group). **Scribe and group can therefore not be separated.**
- **Copy procedure.** [fabriquer4.py](../2026-12-19-fabrication/fabriquer4.py) of study 79, imported unchanged, with [REGLAGES4_A.json](../2026-12-19-fabrication/REGLAGES4_A.json) on the A pages and [REGLAGES4b.json](../2026-12-19-fabrication/REGLAGES4b.json) on the B pages. The repository also contains versions 5 to 7, which were not run here.
- **Timm and Schinner.** [timm_generated_text.txt](../../voynich_phase6/data/timm_generated_text.txt), comment lines removed, pages of 29 lines as its header states ([licence](../../voynich_phase38/sources/timm/LICENSE)).
- **Latin prose.** Pliny, *Natural History*, book 16, [nathist_book16.txt](../../voynich_20261028/controls/input/nathist_book16.txt), pages of 30 lines. A sign is a letter. The lines are those of the digital edition.
- **Latin verse.** *Macer floridus*, 77 plant entries, 2,269 verses, [vers.tsv](../2026-11-18-opcheor-paralleles/latin/vers.tsv) ([source](../2026-11-18-opcheor-paralleles/latin/SOURCE.md)). One verse is a line, one entry is a page.
- **Earlier descriptions.** None of the habits counted here is claimed as new. The link between neighbouring words: Prescott Currier, then Emma May Smith and Marco Ponzi (2019). The signs that open lines, and one sign found at the end of the last word of a line 85 % of the time: Currier’s [observations on position](https://voynich.nu/extra/curr_main.html), 1976. Effects of the place in the line, `m` at line ends among them: [Patrick Feaster](https://ceur-ws.org/Vol-3313/paper12.pdf), and [Claire Bowern and Luke Lindemann](https://alumniacademy.yale.edu/sites/default/files/2021-07/The%20Linguistics%20of%20the%20Voynich%20Manuscript.pdf). The loss of the link at the line return, and again `m` or `g` at line ends: [Per E. Kummervold’s preprint](https://arxiv.org/abs/2612.17262), Tessio22 and [proposal 7](https://github.com/alxbouchard/voynich-research/pull/7). The same first sign on consecutive lines: Tavie, 2024, quoted in [issue 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170), where [Casey Handmer](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7908474881) (0.54 times the expected number on pages held out, 329 pairs) and [Jeffares, 2026](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7944296351) are quoted too. The place after a drawing: MarcoP, 2019. The tall letters that open paragraphs: John Tiltman, as cited in the [proceedings of the 2022 Voynich conference](https://ceur-ws.org/Vol-3313/paper13.pdf), and, for the idea of a detachable letter, John Grove, recorded in Jorge Stolfi’s notes. `p` and `f` in first lines: Lisa Fagin Davis, Nick Pelling and Ger Hungerink, cited by [study 146](../2026-12-15-blanc-au-dessus/METHODS.md). These references come from the repository’s own reports and issues, except Currier’s 85 % and Tiltman, which come from the summary of a web search. They were not all reopened here.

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
| Junction | two junctions `(a, b)` and `(c, d)` of the same page, with no shared word: the sum of `log2((n(x, y) + 1) / (n(x) n(y) / N + 1))` learned on the **other** hands must be higher for `a b`, `c d` than for `a d`, `c b`. Each junction serves once at most: it is paired with the next one on the page that shares no word with it, and those skipped in between are not used. One half is chance |
| `q` after `y` | share of words in `q` after a word in `y`, minus the share after any other ending, inside the line |
| Line start | share of `d`, `y`, `s` among first words of ordinary lines, minus the share among inner words of the same lines |
| First and last word | mean length in signs, minus the mean of the inner words of the same lines. The last word counts only when the paragraph goes on |
| Same first sign | consecutive ordinary lines of a paragraph that open with the same sign, over the number expected if the lines of that paragraph were reordered |
| `m`, `g` at the line end | share among last words before a return, minus the share among words followed by a sure space |
| Goes on or stops | share of `m`, `g` among last words before a return, minus the share among last words of paragraphs |
| Paragraph start | share of `p`, `t`, `k`, `f` among first words of paragraphs, minus the share among first words of other lines |
| `p`, `f` in first lines | share of words with `p`, `f`, `cph` or `cfh` in first lines of paragraphs, first word excluded, minus the share in other lines, first word excluded |
| Neighbours | adjacent identical words, or words one sign apart, over the number expected if the words of the page were shuffled |

An *ordinary* line is a line that does not open a paragraph. Text written on the same row as an earlier text (locator `=`) is not counted as a line start, and the text before it is not counted as a line end. First and last words are measured on ordinary lines of at least three words.

For any tested hand, sheets it shares with another hand are removed from the learning side. In `REGLES.json`, group A is tried with the tables of group B, and the reverse. In `COMPARAISON.json`, for groups A and B and for the comparison texts, tables are learned on every other sheet (or page) and tried on the rest, then the reverse.

## Results by hand

| Measure | Edition | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| `q` first in the word | ZL | 0.993 [0.989, 0.997] | 0.994 [0.989, 0.998] | 0.995 [0.992, 0.997] |
|  | IT | 0.993 [0.989, 0.997] | 0.993 [0.987, 0.998] | 0.995 [0.990, 0.998] |
| `q` followed by `o` | ZL | 0.975 [0.961, 0.988] | 0.980 [0.973, 0.988] | 0.980 [0.973, 0.987] |
|  | IT | 0.974 [0.958, 0.990] | 0.980 [0.973, 0.987] | 0.977 [0.971, 0.984] |
| `n` last in the word | ZL | 0.991 [0.986, 0.996] | 0.991 [0.989, 0.995] | 0.987 [0.981, 0.992] |
|  | IT | 0.989 [0.982, 0.995] | 0.993 [0.991, 0.997] | 0.992 [0.987, 0.996] |
| `m` last in the word | ZL | 0.969 [0.947, 0.987] | 0.963 [0.952, 0.984] | 0.965 [0.950, 0.982] |
|  | IT | 0.950 [0.923, 0.977] | 0.961 [0.947, 0.983] | 0.966 [0.954, 0.983] |
| usual order of signs | ZL | 0.833 [0.822, 0.847] | 0.892 [0.882, 0.902] | 0.885 [0.873, 0.896] |
|  | IT | 0.831 [0.820, 0.845] | 0.889 [0.877, 0.899] | 0.883 [0.870, 0.895] |
| junction inside the line | ZL | 0.601 [0.587, 0.612] | 0.647 [0.632, 0.660] | 0.640 [0.626, 0.652] |
|  | IT | 0.604 [0.588, 0.616] | 0.653 [0.640, 0.665] | 0.657 [0.636, 0.672] |
| junction at a line return | ZL | 0.488 [0.445, 0.529] | 0.507 [0.480, 0.533] | 0.503 [0.477, 0.536] |
|  | IT | 0.485 [0.454, 0.516] | 0.510 [0.483, 0.537] | 0.488 [0.457, 0.511] |
| junction across a drawing | ZL | 0.505 [0.447, 0.557] | 0.527 [0.474, 0.567] | abstention |
|  | IT | 0.515 [0.457, 0.563] | 0.507 [0.443, 0.567] | abstention |
| `q` after `y`, difference | ZL | 0.085 [0.059, 0.108] | 0.269 [0.190, 0.329] | 0.232 [0.197, 0.253] |
|  | IT | 0.082 [0.057, 0.106] | 0.268 [0.188, 0.329] | 0.235 [0.201, 0.255] |
| `d` `y` `s` open lines, difference | ZL | 0.202 [0.141, 0.251] | 0.335 [0.298, 0.382] | 0.506 [0.428, 0.564] |
|  | IT | 0.195 [0.136, 0.244] | 0.332 [0.290, 0.380] | 0.506 [0.425, 0.564] |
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
| `p` `f` in first lines, difference | ZL | 0.175 [0.147, 0.202] | 0.199 [0.151, 0.251] | 0.156 [0.126, 0.193] |
|  | IT | 0.175 [0.147, 0.206] | 0.203 [0.155, 0.256] | 0.154 [0.122, 0.191] |
| near-identical neighbours, ratio | ZL | 1.34 [1.22, 1.47] | 1.13 [1.00, 1.28] | 1.45 [1.21, 1.61] |
|  | IT | 1.46 [1.32, 1.61] | 1.09 [0.98, 1.25] | 1.46 [1.20, 1.65] |
| identical neighbours, ratio | ZL | 1.33 [0.96, 1.73] | 1.11 [0.91, 1.29] | 1.74 [1.32, 2.13] |
|  | IT | 1.35 [1.01, 1.74] | 1.09 [0.94, 1.27] | 1.67 [1.35, 1.96] |

**Common to hands 1, 2 and 3 (10 of the 15 rules):** place of `q` and `o`, place of `n` and `m`, usual order, junction, `q` after `y`, line start, same first sign, `m` and `g` at the line end, paragraph start, `p` and `f` in first lines. Two of the fifteen rules have two parts of which only one is common: the junction fades at the line return for all three hands, but hand 3 has too few drawings to be judged there; the first word is longer for all three, but the last word is shorter for hands 2 and 3 only. Not common: `m` and `g` rarer at a paragraph stop (hands 2 and 3), near-identical neighbours (hands 1 and 3), identical neighbours (hand 3).

**A longer first word does not prove a scribal rule.** Pliny’s prose, wrapped by an edition, shows a stronger effect (+1.07 signs): a long word is more likely to overflow and start the next line. A sign added at the line start would also lengthen the first word. In the copy procedure of study 79 the number of words per line is fixed in advance, so nothing overflows, and the first word is still longer in 39 of 40 runs. The two causes are not separated here.

## Shuffled copies

In 200 copies of each transliteration with the words of every page shuffled, no copy reaches the manuscript for the common rules in any hand. The one exception is one copy of 200 for the same first sign in IT, hand 3. Rules inside the word do not change under this shuffle and are not tested by it. For them the signs of each word are shuffled instead, in one copy per transliteration (`mot_signes_melanges` in `DETAIL.json`, added after the results). `q` then opens the word 18–20 % of the time, `o` follows it 22–35 %, `n` and `m` close the word 18–19 % and 24–29 %, and the usual order falls to 50 %. For identical neighbours, hand 1 also exceeds all 200 copies (1.33 in ZL, 1.35 in IT), but its folded sheets vary too much for the rule above.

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
- **Given to the procedure in advance.** It draws its words from the 392 (A) or 480 (B) most frequent words of the manuscript and learns on them how a sign follows the two before it. Its line lengths and paragraph breaks are those of the manuscript. Inside the line, and only there, it is told to put `q` before `o` after a word in `y`, to take it away after `r`, `l`, `n` or `s`, and to drop an initial `d` after `r` or `l`. The signs added at line starts and paragraph starts follow the frequencies of the manuscript, and a list of endings turns some last words into words in `m` or `g`. Its agreement on the order of signs, the junction, the loss of the junction at the line return, line starts, line ends and paragraph starts therefore explains nothing.
- Timm and Schinner’s text has a clear sign order and a line-end `m`, but a much weaker junction, no `q` after `y`, no line-start signs and no avoidance. Its sign order is also given: the program starts from [line f103v.9 of the manuscript](../../voynich_phase24/vendor/timm/source/src/main/java/de/voynich/text/Constants.java), and [a list](../../voynich_phase24/vendor/timm/source/src/main/java/de/voynich/text/canfollow/CurveLineCanFollow.java) fixes which signs may open a word, close it or follow one another.

A procedure that reproduces a habit shows that the habit can arise without a message. It does not show that the scribes worked that way.

## Exploratory detail

Added after the results above. Nothing here was predicted.

- **Which junctions.** 37 pairs (ending, beginning) have at least 20 expected occurrences in the six counts (three hands, two transliterations). Fifteen go the same way in all six, at least 1.25 times or at most 0.80 times the expected number. On shuffled text none of 47 does. After `y`: `q` and `s` more often, `a`, `sh` and `ch` less often. After `r`: `a` and `sh` more often, `q`, `d` and `k` less often. After `l`: `q` and `a` less often. After `n`: `k` and `t` less often. After `s`: `q` less often. The junction `r a` depends on word division: ZL marks 28 % of these spaces as uncertain, against 8 % overall. One pair of the 37 is sought by some hands and avoided by another in both transliterations: `k` after `l` comes 0.59 times as often as expected in hand 1, and 2.46 and 2.91 times in hands 2 and 3 (0.66, 2.73 and 3.15 in IT). None does on shuffled text. Word division weighs on this pair too. ZL doubts 51 of 106 and 85 of 178 spaces between `l` and `k` in hands 2 and 3, that is 48 %, and 9 of 42 in hand 1. The sequence `lk` is also common inside the words of hands 2 and 3 (24 % and 34 % of the `l` that do not close a word) and rare in those of hand 1 (4 %).
- **Signs, not ready-made pairs.** Restricted to pairs of words never seen side by side in the other hands, the junction is still found: 0.594, 0.617 and 0.627 in ZL, 0.592, 0.631 and 0.644 in IT, all intervals above 0.57. This selection is conservative, since it removes the most frequent pairs.
- **Which word stands at the edge.** The program hides which word opens or closes the line, or opens the paragraph. It sets the true word beside one other candidate at a time and must pick it out with a table of first or last signs from the other hands. It ranks the true word above 69 %, 78 % and 81 % of inner words for line starts, 58 %, 58 % and 65 % for line ends, and 94 %, 93 % and 94 % of other line starts for paragraph starts (ZL; IT within 1 point). Comparing only words of the same length changes little, so word length is not the reason. The same test applies to the paragraph. The first line, its first word removed, is told from the other lines of the page 87 %, 87 % and 86 % of the time with the signs of the other hands, in ZL and in IT, against 49–50 % on shuffled text. With `p`, `f`, `cph` and `cfh` as the only signs, it is 82 %, 85 % and 85 % (83, 85 and 84 in IT), against 49–52 %. The last word of a paragraph is told from the words that end the other lines 54 %, 57 % and 66 % of the time (54, 58 and 66 in IT), and the interval of hand 1 includes one half.
- **In the first line, `p` and `f` replace `k` and `t` in some words and come on top of them in others.** The first line of a paragraph is compared with the other lines of the **same page**, first words excluded. The table gives the change in the share of words, in points of percentage, with intervals (ZL; IT agrees within 1 point). Each page weighs a·b/(a+b), where a and b are its numbers of words in first lines and in other lines. `ch` stands here for `ch` or `sh`.

  | Words with | Hand 1 | Hand 2 | Hand 3 |
  |---|---|---|---|
  | `p` or `f` just before `ch` | +8.2 [+6.6, +10.3] | +11.3 [+8.8, +14.4] | +9.8 [+7.7, +11.6] |
  | `k` or `t` just before `ch` | −0.8 [−2.5, +0.9] | +1.9 [+0.7, +3.5] | +3.1 [+0.8, +5.3] |
  | `ch`, and no `ch` of the word has one of the four before it | +1.5 [−1.5, +5.0] | −7.5 [−10.5, −4.0] | −7.7 [−9.8, −5.2] |
  | `p` or `f`, no `ch` after | +4.9 [+3.6, +6.2] | +6.8 [+4.5, +9.7] | +5.1 [+3.4, +7.8] |
  | `k` or `t`, no `ch` after | −7.5 [−9.6, −5.5] | −7.3 [−15.9, −0.5] | −2.5 [−8.7, +3.0] |
  | any of the four, no `ch` after | −3.0 [−5.7, −0.8] | −1.7 [−7.0, +2.8] | +1.8 [−3.0, +7.1] |
  | `cph` or `cfh` | +4.7 [+3.5, +6.1] | +2.4 [+1.3, +3.5] | +1.1 [+0.7, +1.6] |
  | `ckh` or `cth` | −3.3 [−5.5, −1.2] | −3.6 [−5.2, −2.3] | −1.4 [−2.1, −0.6] |
  | any of these crossed forms | +1.2 [−1.1, +3.5] | −1.3 [−2.8, 0.0] | −0.3 [−1.2, +0.9] |

  For the crossed forms the exchange is complete: `cph` and `cfh` rise, `ckh` and `cth` fall, and their sum does not move. Where no `ch` follows, `p` and `f` gain while `k` and `t` lose, but the two balance only in hand 2. In hand 1 `k` and `t` lose more than `p` and `f` gain, and in hand 3 their loss is not established. Taken apart, it is `k` that loses (−8.5 [−10.3, −6.7], −6.6 [−12.2, −1.5] and −4.9 [−8.5, −1.0]) while `t` does not move (+0.6, −0.7 and +2.5, all three intervals include 0), and IT agrees (−8.8, −7.3 and −4.6 for `k`). Before `ch` there is no such exchange: `p` and `f` come on top of `k` and `t`. In hands 2 and 3, words whose `ch` are all bare lose more than half of what the words with one of the four before `ch` gain, as if a tall letter had been added to them.

  Two simple readings therefore do not account for everything. If `p` were a `t` drawn taller, `t` would fall. Counting `cth` with `t` and `ckh` with `k`, it hardly moves (−0.5, −1.5 and +3.8, all three intervals include 0), and it is `k` that falls (−11.5, −7.5 and −4.6, no interval includes 0). With the plain signs only, `t` gives +2.0, −0.1 and +4.2 and `k` gives −10.7, −5.3 and −3.5, and the interval of `k` in hand 2 then just includes 0 in ZL. If `p` wrote `ke` and `f` wrote `te`, as Lisa Fagin Davis proposed for uncrossed forms, only `ke` and `te` should fall. `ke` loses 3.9, 2.2 and 1.7 points, but `k` followed by neither `e` nor `ch` loses at least as much (4.7, 4.4 and 3.3), and `te` does not fall. [Study 145](../2026-12-15-lettres-abregees/RAPPORT.md) and [study 147](../2026-12-15-contrepartie/RAPPORT.md) had stopped before a verdict on such replacements because their controls failed. The split between words with and without `ch` was chosen after looking, so it is a lead for a prediction fixed beforehand. Free space above also matters within first lines ([study 146](../2026-12-15-blanc-au-dessus/RAPPORT.md)).
- **The place after a drawing is a place of its own.** In ordinary lines cut by a drawing, 47 % (hand 1) and 40 % (hand 2) of the words that follow the drawing begin with `d`, `y` or `s`, close to the line starts of the same hands (42 % and 46 %) and far above their inner words (21 % and 12 %). A table learned on the **line starts of the other hands** picks the word after a drawing against 62 % and 67 % of inner words (ZL; 60 % and 66 % in IT). None of the 586 words after a drawing in ZL, nor of the 597 in IT, begins with `k`, `t`, `p` or `f`, while 7 % and 12 % of line starts do. `q` is also rare there: 1.9 % and 9.2 %, against 15.6 % and 22.1 % of line starts and 10.0 % and 21.2 % of inner words. So this place resembles a line start for `d`, `y` and `s` only. [Proposal 36](https://github.com/alxbouchard/voynich-research/pull/36) had shown the same scarcity of `qo` on matched words. The word *before* a drawing seldom ends in `m` or `g` (2.3 % and 3.6 %, against 14 % and 16 % at the line end). Hand 3 has 18 cases on two sheets and is not judged. The absence of `k`, `t`, `p` and `f` was reported by MarcoP in 2019 and counted in [issue 23](https://github.com/alxbouchard/voynich-research/issues/23#issuecomment-7885570835) and [proposal 34](https://github.com/alxbouchard/voynich-research/pull/34), which could not decide between a lack of height and a writing habit.
- **After `n` and after `l`.** Take the words whose remainder, once an initial `o` or `qo` is removed, begins with `k`, `t` or `l` and has at least two signs. The share that carries `o` or `qo` is 90 %, 98 % and 93 % after a word in `n`, and 82 %, 66 % and 58 % after a word in `l` (hands 1, 2 and 3, ZL, sure spaces; 90, 98, 93 and 79, 59, 52 in IT). After any other ending it is 69 %, 81 % and 77 % (66, 79 and 74 in IT). So `n` calls for `o` or `qo` in all three hands. After `l` the hands part: the form without `o` is rarer than after the other endings in hand 1 (−13.1 points [−19.5, −6.9]) and more frequent in hands 2 and 3 (+14.5 [+8.8, +20.5] and +18.7 [+12.9, +22.6]), and IT agrees (−13.3, +19.7 and +22.2). In the B pages this is 94.6 % against 60.1 % in ZL and 94.5 % against 53.3 % in IT, or 52.7 % after `l` in ZL once uncertain spaces are included. Smith and Ponzi described the `n`–`o` preference in 2019, and [Valery35 and issue 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746) counted this contrast. [Round 7](../2026-12-20-round-7/METHODS_EN.md) found it on the same page and for the same remainder (99.2 % against 59.9 % in ZL, 98.7 % against 64.1 % in IT), and [issue 18](https://github.com/alxbouchard/voynich-research/issues/18#issuecomment-7857380139) on eight folded sheets of the B pages counted apart, which the project had already seen (382 of 415 against 212 of 362 in ZL, 445 of 485 against 246 of 477 in IT). No single figure holds everywhere: on the 50 matched cells where the two editions agree fully, [proposal 38](https://github.com/alxbouchard/voynich-research/pull/38) finds +35.8 points for `o`, −22.0 for `qo` and only +13.8 for both. The copy procedure of study 79 (version 4) misses it: −4.5 to +1.0 points in 20 runs on B, against +34.5 in ZL and +41.2 in IT, and −5.1 to +9.9 on A, against +8.3 and +10.8. A program that is given these frequencies reproduces them (issue 25), so the contrast is a constraint on any explanation and not a proof of language.
- **Words in `edy` differ most between the hands, and the person is not the whole reason.** They make 0.16 % [0.04, 0.32] of the words of hand 1, 20.5 % [14.2, 25.6] of those of hand 2 and 13.4 % [10.0, 16.3] of those of hand 3 in ZL (0.17, 20.7 and 13.7 % in IT). [Issue 14](https://github.com/alxbouchard/voynich-research/issues/14#issuecomment-7833694828) had counted this contrast, which is part of what separates Currier’s groups. Within hand 2 the share is 13.2 % [8.7, 17.3] on five sheets of plants and 25.9 % [20.0, 31.2] on five sheets of baths (13.1 and 26.1 % in IT). [Study 60](../2026-11-18-etoile-ou-figure/DEBUTS.md) had found the same direction on a stricter selection. The only leaf of group A given to hand 3, f58, has 6 such words in 747 (0.8 %), against 14.2 % [11.9, 17.0] on its seven sheets of group B. If the attributions are right, one person wrote at very different rates. The baths fill one quire and f58 is a single leaf, so subject, quire and time of writing cannot be told apart.
- **The avoidance by hand 3 is weak in the last quire only.** In quire 20, 70 pairs of consecutive lines open with the same sign for 82.8 expected in ZL (0.85) and 69 for 81.9 in IT (0.84). On the two other folded sheets of hand 3 there are 5 for 13.6 (0.37) and 6 for 14.1 (0.43), as strong as in hand 1. In 999 reorderings of the lines inside each paragraph, repeats are as rare as in the manuscript in 1 % of cases for quire 20 and fewer than 1 % elsewhere. The numbers are small, but the difference in strength follows the quire at least as much as the person.
- **A weak link does cross the line.** Two different neighbouring words that end in the same sign are slightly more frequent than expected at a line return: 1.12 [1.04, 1.20], 1.10 [1.03, 1.18] and 1.14 [1.03, 1.28] times in ZL, 1.10, 1.09 and 1.17 in IT. With the last two signs the ratios are 1.05, 1.04 and 1.19, and all intervals include 1. Inside the line they are 1.21, 1.17 and 1.16. For the B pages, [proposal 7](https://github.com/alxbouchard/voynich-research/pull/7) and [issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869617096) had reported that endings of two letters still agree at the line return, 1.21 times the expected number. What stops at the line end is the link from the end of a word to the beginning of the next one, not every dependence.
- **Is it one continuous text cut into lines?** If the scribe copied a running text, cut it at the margin and added a sign at the line start, removing that sign should restore the junction with the previous line. It does not: 0.493, 0.504 and 0.502 in ZL, 0.508, 0.502 and 0.518 in IT. The same test on junctions taken inside the line and disguised in the same way gives a median of 0.55, 0.61 and 0.60 in ZL, 0.55, 0.62 and 0.61 in IT, and none of the 40 trials falls as low as the manuscript. This form of the explanation is ruled out for hands 2 and 3 and is unlikely for hand 1. It treats `d`, `y`, `s` and `t` as added signs when the rest of the word is known elsewhere, which is an approximation.
- **Three objections.** (1) *Another grouping of the letters.* The words are cut into single EVA letters, then with runs of `i` and `e` as one sign, then with `qo`, `ol`, `dy`, `ain` and the like as one sign. The usual order of the other hands is still respected 83, 88 and 87 %, then 81, 87 and 87 %, then 81, 88 and 88 % of the time in ZL (IT within 1 point). These are regroupings of one alphabet. A transliteration that separates the shapes otherwise, such as v101, was not available. (2) *Words cut in two.* Pairs of neighbours whose union is itself a word of the transliteration are removed, from the table and from the test. The junction is then 0.580 [0.567, 0.592], 0.630 [0.614, 0.645] and 0.623 [0.608, 0.636] in ZL, 0.582, 0.634 and 0.639 in IT, against 0.601, 0.647 and 0.640 with all pairs in ZL. Split words account for a small part of it. (3) *Paragraphs decided by the transcribers*, perhaps with the tall letter in view. Only the paragraphs that follow, on the same page, a line shorter than 80 % of the median width of the lines that return are kept (width in letters and spaces, pages with at least four such lines). `p`, `t`, `k` or `f` still opens 60 of 79, 63 of 75 and 195 of 225 of them in ZL, that is 76, 84 and 87 %, and 60 of 78, 62 of 73 and 193 of 223 in IT. Where no transcriber had to decide, on the first line of running text of each page, one of the four opens 95 of 109, 43 of 45 and 29 of 31 pages, that is 87, 96 and 94 % (98 of 112, 44 of 46 and 31 of 32 in IT).
- **A test left unopened.** Where one drawing cuts the line, the words that follow it start a second left edge. In runs of consecutive ordinary lines of this kind, a random order would repeat the first sign after the drawing 38.7, 8.8 and 2.7 times on 187, 60 and 8 pairs of lines (hands 1, 2 and 3, ZL). `epreuve_a_venir` stores these expected numbers only. The observed ones were neither computed nor looked at here, so that the test can be announced beforehand.
- **From one line to the next.** The first sign of a line helps to predict the first sign of the next, with a table from the other hands: 0.61, 0.62 and 0.57 in ZL, 0.60, 0.62 and 0.56 in IT. Once equal signs are removed, 0.53–0.57 remains. Twelve shuffled controls range from 0.43 to 0.53. Beyond the avoidance, this is only a lead.
- **Latin verse.** In *Macer* the junction holds inside the verse (0.642 [0.630, 0.654]) and nearly vanishes at the verse end (0.521 [0.497, 0.545]). A text composed line by line behaves like the Voynich in this respect, so the break at the line end does not by itself point to a copying procedure. Verses do not avoid the same first letter (0.92 [0.81, 1.04]). [Proposal 7](https://github.com/alxbouchard/voynich-research/pull/7) saw no loss at the line breaks of this poem, but its program cuts the text every nine words and not at the verse ends.
- **Twelve-slot grid.** The grid of study 79 reads 80 %, 87 % and 81 % of the words of the three hands in one pass, against 31 %, 23 % and 19 % once the signs of each word are shuffled. The grid was drawn while looking at the text. [Study 80](../2026-12-21-formation-des-mots/RAPPORT.md) found that a chain on the two previous signs predicts new words better.
- **Length of the last word.** The result for hand 1 depends on the unit. Counted in EVA letters (`ch` = 2), on lines of at least four words without a drawing, the last word is shorter in all three hands: −0.16, −0.50 and −0.44 letter in ZL, −0.35, −0.65 and −0.70 in IT. Counted in signs (`ch` = 1), hand 1 gives +0.05 and −0.11. [Issue 17](https://github.com/alxbouchard/voynich-research/issues/17#issuecomment-7855102212) used letters and reported the same direction in A and B. The two counts agree once the unit is the same.
- **Junction across drawings.** By a different measure (information in bits), hand 2 keeps a small link across drawings (0.12 bit in ZL on 166 pairs, 0.10 in IT on 157). The planned measure does not find it and the sample is small. It is not retained.

## Corrected flaw

A first version of the line-to-line test paired couples that shared a line, so a line could be compared with itself. It gave 0.66–0.78, and up to 0.95 once equal signs were removed. The published version forbids shared lines and equal signs in all four pairings. The first values were never committed.

## Agreement with earlier counts

- Same first sign: 197 cases for 349.39 expected in IT, identical to [issue 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170); 198 for 353.24 in ZL, against 197 for 351.44 there.
- `m` and `g` in B: 416 of 1,847 before a return and 35 of 440 at a paragraph stop in ZL, 419 of 1,848 and 39 of 458 in IT. [Issue 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869559909) gives 409 of 1,821 and 35 of 437, then 418 of 1,839 and 39 of 456. The selection of lines differs slightly.
- Words with `o` or `qo` after `n` and after `l` in B, uncertain spaces included: 1,066 of 1,127 and 596 of 1,132 in ZL, 1,083 of 1,146 and 588 of 1,103 in IT. [Issue 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746) gives 1,052 of 1,114 and 593 of 1,124, then 1,103 of 1,168 and 604 of 1,123.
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

The four stored outputs were recomputed identically under Python 3.13 and 3.9. Each run takes between 10 and 40 seconds on four cores.
