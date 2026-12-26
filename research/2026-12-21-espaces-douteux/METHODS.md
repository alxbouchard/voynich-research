# Uncertain spaces and word-to-word dependence against the copy procedure

**Exploratory note, 21 December 2026 UTC, corrected 22 December 2026. Post hoc: the stored results of study 83 were known before any computation.** [French report](RAPPORT.md) · [Note written before computing](AVANT.md) · [Study 83](../2027-01-02-signes-interchangeables/RAPPORT.md) · [Decomposition](DECOMPOSITION.json) · [Dispersion](DISPERSION.json) · [Uncertain spaces](ESPACES.json) · [Pairs](COUPLES.json) · [Shuffle noise](BRUIT.json)

Added on 22 December: [possible cuts, settings and controls](CONTROLES.json) · [long words and published settings](REPARTITION.json) · [re-tuning](REREGLAGE.json) · [word exchanges](ECHANGES.json) · [Timm and Schinner’s text](TIMM.json)

**Result.** In the Currier B pages, each word depends in part on the previous one. Compared with the same words shuffled within each page, this link is worth 0.21 bits per word in ZL (it multiplies the probability given to the next word by 1.16, in geometric mean), 0.18–0.19 in IT and 0.14 in ZL with its uncertain spaces joined. The repository’s copy procedure is a program that writes meaningless text. Its agreement rule fits the start of a word to the end of the previous one, and its cutting step sometimes writes a word as two. Versions 6 and 7 draw more than three quarters of their own link from pairs where a word may have been cut in two, such as `or aiin`. In the manuscript the share is about half. On all other pairs the manuscript keeps 0.08–0.10 bits, and the procedure 0.01–0.05 depending on which of its twelve published settings is used (means over 20 runs). Much of that gap comes from pairs of two long words, of at least five characters each: about half to all of it, depending on the setting and on the way of counting. Between these words it has two causes: their link is weaker in the procedure, and pairs of two long words that recur are rarer there (4–11% of pairs, against 15% in the manuscript). In the A pages the gap is smaller.

One change closes this gap. When version 7 always applies its agreement rule, instead of 28% of the time, it keeps 0.10–0.11 bits on the other pairs. Between two long words that are both frequent, its link is then as strong as in the manuscript. The two texts still differ. The procedure has about half as many of these pairs, and its link is on average two to three times too strong when one word is shorter. The link with the end of the previous word also becomes too strong. The setting was chosen after the fact.

The level of this link is therefore not enough to separate the manuscript from fabricated text, although no run tried here matches all of its parts. It neither indicates nor excludes a language: Pliny’s Latin keeps 0.16 bits on the same pairs, almost none of it between long words, which rarely recur there. The rule written before computing concerned the total. It does not retain the gap, because IT fails its second condition. No passage is deciphered and no meaning is proposed.

**Correction, 22 December 2026.** The [first version](https://github.com/alxbouchard/voynich-research/blob/5f4022aae2b479e07a0e54a1cea383b66afe3ed4/research/2026-12-21-espaces-douteux/METHODS.md) said that the gap closes when uncertain spaces are joined (lines 5 and 108). That holds for the total only, and mainly against version 7. The other corrections are listed [below](#corrections). The published scripts, outputs and table values are unchanged. The conclusion is replaced.

## Order and scope

- The stored values of study 83 ([RESULTATS.json](../2027-01-02-signes-interchangeables/RESULTATS.json)) were read first. Study 83 was carried out on 8–9 December 2026; its folder date is an ordering label ([dating note](../../DECOUVERTES.md)).
- [AVANT.md](AVANT.md) was written and timestamped `2026-12-21T22:56:05Z` before any computation, in the same session. It was not committed before the runs, so the order of decisions cannot be checked in Git. This records a workflow, not a preregistration. SHA-256 `853e8e8ed4db17746c96074ad7a0106c6bac00f2eb30b81698c79a5e0758a9eb`.
- AVANT.md fixed one decision rule (question 1) and one descriptive question with expected controls (question 2). Four analyses were added on 21 December, after the first results: the pair list (`couples.py`), six further page partitions (`dispersion.py`), the treatment of uncertain spaces (`espaces.py`) and the shuffle-noise check (`bruit.py`). The uncertain-space analysis was chosen after seeing which pairs carried the whole-word supplement.
- Five scripts were added on 22 December. Four test the published conclusion: `controles.py` (possible cuts, agreement rule, cutting rate, random joins, size-matched texts, other partitions), `reregler.py` (re-tuning), `echanges.py` (word exchanges) and `timm.py` (pages of Timm and Schinner’s text). The fifth, `repartition.py` (long and shorter words, settings published for versions 1 to 5), was added last and extended as the corrected text was reviewed. Sections and bullets that rest on them are marked “22 December”.
- What kind of work this is: the copy procedure and the reader are the repository’s original code, imported unchanged. The study 83 measure is reimplemented and checked to give identical values (below). The decomposition, the possible-cut split, the comparison with the procedure by word length and frequency, and the exchange test are new here. Proposal 28 had already compared the manuscript with texts that share only its junctions. Nothing here is an independent reproduction.
- Code, runs and text: Claude (Anthropic), in a Claude Code session, at the request of the repository’s maintainer. The 22 December correction comes from the same assistant, after several reviews by other instances of it. No independent human reader reviewed this work.

## Inputs and credits

- **Transcriptions.** [ZL3b-n.txt](../../voynich_20261028/data/ZL3b-n.txt) (version 3b of 13 May 2025) and [IT2a-n.txt](../../voynich_20261028/data/IT2a-n.txt), by René Zandbergen and Gabriel Landini, and by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). In IVTFF a comma marks a space the transcriber is not confident about ([format, section 6.7](../../voynich_20261028/data/IVTFF_format.txt#L914-L915)). The text of IT2a-n contains no comma.
- **Reader.** `lire_ivtff` of [study 68](../2026-12-08-message-ou-generateur/commun.py), through `batterie.voynich` of [study 79](../2026-12-19-fabrication/batterie.py). Paragraph loci only (locus type starting with `P`), Currier language from the page header (`$L`). Comments are removed, other tags become spaces, the first reading of `[a:b]` is kept, ligature braces are dropped, `@nnn;` becomes unreadable, commas become spaces by default, and any group with a character outside `a`–`z` becomes a gap. As in study 83, gaps are removed before pairing, so a pair can span an unreadable group.
- **Timm and Schinner.** [timm_generated_text.txt](../../voynich_phase6/data/timm_generated_text.txt), [MIT licence](../../voynich_phase38/sources/timm/LICENSE). The first version cut it into pages of 30 lines, as in study 83. The scripts of 22 December use its real pages of 29 lines ([below](#timm-and-schinners-pages-22-december)).
- **Latin.** Pliny, *Natural History*, book 16, [nathist_book16.txt](../../voynich_20261028/controls/input/nathist_book16.txt), normalised with `commun.normaliser`, pages of 30 lines as in study 83.
- **Naibbe.** [naibbe_ciphertext.txt](../../voynich_20261028/controls/generated/naibbe_ciphertext.txt), an encipherment of the same book by Michael A. Greshko’s Naibbe method; its plaintext matches the normalised book 16 up to `u`/`v`. Pages of 10 lines (1,063 lines, 107 pages). Study 83 did not use this text. [Licence](../../voynich_20261028/controls/LICENSE_GRESHKO).
- **Copy procedure.** [fabriquer4.py](../2026-12-19-fabrication/fabriquer4.py) with [REGLAGES6_A.json](../2026-12-19-fabrication/REGLAGES6_A.json) or [REGLAGES7_A.json](../2026-12-19-fabrication/REGLAGES7_A.json), seeds 2001–2003 in `decomposition.py`, `dispersion.py`, `espaces.py` and `echanges.py`, 2001 alone in `couples.py` and `bruit.py`, and 2001–2020 in `controles.py` (2001–2010 for the re-tuned settings) and `repartition.py`. The settings were tuned on the A pages and applied unchanged to the B pages in [study 82](../2026-12-30-formes-uniques/RAPPORT.md), which kept version 6 and did not keep version 7. The layout, the pool of 786 words and the line-start marks come from ZL through `debuts.lire` of [study 81](../2026-12-26-debuts-de-ligne/debuts.py).
- **What the procedure writes.** Each word starts from the section-wide pool, from a word already on the page, or from one of the last three words of the line. With probability 0.073 it is replaced by a newly generated word. Otherwise it is altered: always if it comes from the line, and with probability 0.784 if it comes from the pool or the page. The setting for the line is 0.273 in version 6 and 0.28 in version 7, which gives about one word in five. Version 7 first returns to one of 50 favourite words, written unchanged, with probability 0.205. Word sequences are copied only within a page. Two further rules act on neighbours. Their rates here are those of versions 6 and 7. The **agreement rule**, applied with probability 0.28, adds `q` to a word in `o` after a word in `y`, removes the `q` of `qo` after `r`, `l`, `n` or `s`, and removes the initial `d` of a word of more than two letters after `r` or `l`. The **cutting step**, tried with probability 0.094 on words of at least four letters that are not last in the line, splits a word before a final `aiin`, `ain`, `ar`, `or`, `al`, `ol`, `am`, `dy`, `s` or `y`, if at least two letters remain before it.

## Measure F

For training pages `T` and test pages `S`, let `c(b)` be the count of word `b` in `T`, `N` the number of tokens and `V` the number of types + 1. Let `c(a, b)` be the number of adjacent pairs `(a, b)` within lines of `T`, `n(a)` the number of those pairs that begin with `a`, and `t(a)` the number of distinct words that follow `a`.

- `p_uni(b) = (c(b) + 1) / (N + V)`
- `p_F(b | a) = λ_a c(a, b) / n(a) + (1 − λ_a) p_uni(b)`, with `λ_a = n(a) / (n(a) + t(a))`. If `n(a) = 0`, `p_F = p_uni`.
- `gain = mean over adjacent pairs (a, b) within lines of S of log2(p(b | a) / p_uni(b))`

Pages are split into even and odd positions. The gain is computed in both directions and averaged. The same quantity is computed on five copies in which the words of each page are shuffled, keeping line lengths. The dependence is the observed value minus the mean of the five shuffled values. Some tables use two or 20 shuffles, as stated.

**F is a contrast, not a number of bits saved** (22 December). The observed gain is negative in every text, from −0.34 to −0.59 bits per word. For ZL B it is −0.384, against −0.597 for the shuffled copies. With this smoothing, using the previous word predicts held-out pages worse than word frequency alone, and shuffling makes it worse still.

`decomposition.py` reimplements this measure from `fusion.py` lines 25–53. `bruit.py` checks it on the eight texts of study 83. On the same pages the reimplementation and `fusion.py` give identical observed gains. With the same shuffle seed they give identical dependences: the absolute differences are 0 to 12 decimals. The stored values of study 83 differ only by the shuffle draw. Over 20 shuffle seeds, the `fusion.py` value ranges over 0.2073–0.2194 for ZL B, 0.1797–0.1898 for IT B and 0.1218–0.1432 for Timm. All eight stored values and all eight values recomputed here fall inside their ranges.

## Decomposition

All predictors use the same training pages, test pairs, unigram baseline and shuffle correction.

| Model | Context | Smoothing |
|---|---|---|
| F | full previous word | Witten–Bell over `p_uni` |
| J1, J2 | last 1 or 2 EVA characters of the previous word | Witten–Bell over `p_uni` |
| H1, H2 | full previous word | Witten–Bell over J1 or J2 instead of `p_uni` |

`LEX = H2 − J2` measures what the whole previous word adds beyond its last two characters. EVA characters are counted one by one, so `ch` counts as two. Pairs are also classed as identical, one edit apart (one substitution, insertion or deletion) or other. Their raw contributions, before the shuffle correction, are stored as `classes_brutes`.

## Question 1

Rule, as written in AVANT.md: the gap is retained if ZL B and IT B both exceed the maximum of the six B runs of the procedure, and if the gap exceeds the range observed over five page partitions. The note does not say whose range. The range of the transcription concerned was used, over the even/odd split and four random partitions with two shuffles each.

| | F, even/odd split | Gap to the procedure maximum (0.156) | Range over five partitions | Verdict |
|---|---:|---:|---:|---|
| ZL B | 0.212 | 0.056 | 0.021 (0.191–0.212) | passes |
| IT B | 0.186 | 0.030 | 0.038 (0.163–0.201) | fails |

The gap is therefore not retained. Another reading compares the manuscript’s minimum with the procedure’s maximum, each text being measured over five partitions of its own. It gives the same outcome: 0.191 against 0.167 for ZL, 0.163 against 0.167 for IT. Against version 6 alone, both transcriptions would pass. The rule, however, covered the six runs.

This verdict depends on the partitions drawn (22 December). The IT range is only 0.028 over the six partitions of `dispersion.py` and 0.012 over the ten of `controles.py`, below the gap. The verdict stays that of the first partitions, as the rule required.

## Question 2 and its controls

Values are in bits per word, observed minus shuffled, on the even/odd split. Ranges cover three seeds.

| Text | F | J2 | LEX | H2 |
|---|---:|---:|---:|---:|
| Voynich B, ZL | 0.212 | 0.329 | 0.087 | 0.416 |
| Voynich B, IT | 0.186 | 0.312 | 0.079 | 0.391 |
| Procedure v6, B | 0.112–0.121 | 0.228–0.236 | 0.030–0.040 | 0.261–0.276 |
| Procedure v7, B | 0.146–0.156 | 0.251–0.268 | 0.032–0.047 | 0.298–0.302 |
| Voynich A, ZL | 0.125 | 0.223 | 0.057 | 0.279 |
| Voynich A, IT | 0.091 | 0.170 | 0.045 | 0.215 |
| Procedure v6, A | 0.077–0.102 | 0.183–0.204 | 0.021–0.039 | 0.204–0.242 |
| Procedure v7, A | 0.095–0.130 | 0.191–0.238 | 0.022–0.050 | 0.222–0.289 |
| Timm and Schinner | 0.131 | 0.148 | 0.074 | 0.222 |
| Timm and Schinner, real pages (22 December) | 0.086 | 0.124 | 0.039 | 0.163 |
| Pliny, book 16 | 0.158 | 0.175 | 0.054 | 0.229 |
| Naibbe encipherment of Pliny | 0.161 | 0.079 | 0.132 | 0.212 |

- **Controls.** Both go in the direction AVANT.md expected. It set no numerical threshold. Latin shows a positive whole-word supplement: 0.054, and 0.056–0.064 over six partitions. The procedure is mostly explained by the word ending: J2 is 0.228–0.268 and LEX 0.030–0.047 on B. By the note’s own condition, the decomposition can be read.
- **The reason given for the second control was not the main one** (22 December). AVANT.md credited the agreement rule and local copying. Without the cutting step, mean J2 falls from 0.237 to 0.065 in version 6 and from 0.253 to 0.081 in version 7 (20 seeds each). In the procedure, the word ending mostly signals a cut word. A high J2 is therefore not, by itself, a sign of agreement between words.
- **Ending.** In every text except the Naibbe cipher, J2 exceeds F. An ending recurs more often than a whole word, which favours J2 on held-out pages. The Naibbe text is the only one with the reverse profile. It is one cipher with its own tables, not a class of ciphers.
- **Size.** LEX also depends on text size and vocabulary richness. It is compared here only between the manuscript and the procedure.
- **Near-identical pairs.** Identical pairs and pairs one edit apart make up 4.1–5.1% of adjacent pairs in the manuscript and 3.2–4.4% in the procedure. They carry a small part of the gap (22 December). Without them, the mean link per pair on B goes from 0.212 to 0.196 in ZL and from 0.184 to 0.177 in IT. In the procedure it goes from 0.122 to 0.116 in version 6 and from 0.153 to 0.150 in version 7.

Over six further random partitions with two shuffles each (`dispersion.py`), F ranges over 0.194–0.216 for ZL B, 0.166–0.194 for IT B, 0.101–0.136 for version 6 and 0.138–0.169 for version 7 on B.

## Uncertain spaces

`espaces.py` counts separators in the paragraph loci with the same cleaning as `lire_ivtff`, before commas are handled. A separator between two groups is uncertain if it consists of commas only. No separator mixes a comma with another break.

| Prose lines | Certain | Uncertain | `or aiin` certain | `or aiin` uncertain | `oraiin` |
|---|---:|---:|---:|---:|---:|
| ZL, B pages | 19,076 | 1,634 | 20 | 24 | 23 |
| ZL, A pages | 8,971 | 809 | 8 | 2 | 8 |
| IT, B pages | 20,357 | 0 | 41 | 0 | 27 |
| IT, A pages | 9,576 | 0 | 10 | 0 | 8 |

The same file gives `ar aiin` and `s aiin`. The pairs carrying the most LEX in ZL B are `or aiin` (44 times on 29 pages), `shey qokain`, `ar aiin`, `qol chedy`, `shedy qokaiin`, `or aiiin`, `chedy qokeey` and `chedy qokain` (`couples.py`, raw held-out contributions of H2 − J2, used for ranking only). Joining the two groups gives a form attested elsewhere in the same text for 7.9% of adjacent pairs in ZL B as read by the repository, 5.4% with commas joined and 5.8% in IT.

**Joined reading.** `lire_ivtff(ZL, virgule_espace=False)` deletes commas, so the two groups become one. The manuscript is measured as above, with `random.Random(7)`. To rebuild the procedure on the same reading, `espaces.py` writes a temporary copy of ZL whose locus text has its commas deleted. While `section` of `fabriquer4.py` runs, it points the reader of study 81 at that copy, so that the layout, word pool and line-start marks change. Settings and seeds are unchanged. The copy is written outside the repository and deleted at the end.

| Commas joined | F | J2 | LEX | H2 |
|---|---:|---:|---:|---:|
| Voynich B, ZL | 0.139 | 0.280 | 0.057 | 0.337 |
| Procedure v6, B | 0.122–0.165 | 0.247–0.282 | 0.043–0.060 | 0.290–0.342 |
| Procedure v7, B | 0.153–0.186 | 0.273–0.286 | 0.033–0.064 | 0.317–0.350 |
| Voynich A, ZL | 0.077 | 0.175 | 0.035 | 0.210 |
| Procedure v6, A | 0.078–0.089 | 0.228–0.243 | 0.023–0.027 | 0.251–0.270 |
| Procedure v7, A | 0.092–0.114 | 0.205–0.233 | 0.030–0.041 | 0.241–0.269 |

On B, the manuscript’s totals fall within the range of the six runs. F falls from 0.212 to 0.139 in the manuscript and rises from 0.112–0.156 to 0.122–0.186 in the procedure. Over the even/odd split and four random partitions, F is 0.131–0.157 for ZL B and 0.1045–0.1978 across all procedure runs. With 20 runs per setting (22 December, `REPARTITION.json`), version 7 exceeds ZL in 19 of 20 comparisons, but ZL still exceeds version 6 in 17 of 20 and the ten settings of versions 1 to 5 in 199 of 200. Even for the total, the gap closes clearly against version 7 only. On A, the manuscript falls below the procedure for F, narrowly (0.0775 against 0.0784–0.1141), and for J2 and H2. Over 20 runs (22 December) it falls within the range of version 6 for F and J2, and below that of version 7.

**Random joins** (22 December). Joining spaces lowers F by itself. `controles.py` joins, on each page, as many certain spaces drawn at random as the page has uncertain ones, and keeps the uncertain spaces as breaks. Over 20 draws, F on B averages 0.177 (0.164–0.187), from 0.212 with every space kept. The commas bring it to 0.140. About half of that fall is therefore not specific to them. Joining at random the same share of the procedure’s own spaces (7.9%), rather than rebuilding it, gives mean totals of 0.096 for version 6 and 0.123 for version 7. On average, only version 7 reaches the manuscript’s total, and only when it is rebuilt on the joined reading.

## Possible cuts (22 December)

`controles.py` splits the adjacent pairs `(a, b)` into two classes. A **cut is possible** if `b` is one of the ten finals of the cutting step, or if `ab` is a word of the same text. The second class holds all other pairs. On B, the first class holds 9.7–13.9% of adjacent pairs in the manuscript, 13.3–18.0% in versions 6 and 7, and 8.1–15.5% in the ten other settings.

The contribution of the other pairs is their share of the pairs in the text, multiplied by the difference between their mean gain in the text and in its shuffled copies. The contribution of possible cuts is the rest of F. It therefore includes the fact that possible cuts are more frequent in the text than in its shuffled copies. Another way of counting is compared [below](#long-and-shorter-words-22-december). The word list used for the second condition is that of the text being measured, except in the bullet on uncertain spaces.

| B pages | F | Cut possible | Other pairs |
|---|---:|---:|---:|
| Voynich, ZL | 0.212 | 0.113 | 0.099 (0.070–0.104) |
| Voynich, ZL, commas joined | 0.140 | 0.063 | 0.077 (0.056–0.081) |
| Voynich, IT | 0.184 | 0.082 | 0.102 (0.099–0.108) |
| Procedure v6 | 0.122 | 0.100 | 0.022 (0.012–0.035) |
| Procedure v6, commas joined | 0.127 | 0.104 | 0.022 (0.004–0.036) |
| Procedure v7 | 0.153 | 0.116 | 0.037 (0.019–0.051) |
| Procedure v7, commas joined | 0.172 | 0.134 | 0.038 (0.023–0.064) |
| Timm and Schinner | 0.083 | 0.056 | 0.027 (0.010–0.034) |
| Pliny, book 16 | 0.161 | 0.000 | 0.162 (0.137–0.176) |
| Naibbe encipherment of Pliny | 0.161 | 0.011 | 0.150 (0.135–0.149) |

For the procedure, the table gives the mean and range over seeds 2001–2020 on the even/odd split, with five shuffles each. For the other texts, the value uses the even/odd split and 20 shuffles, and the bracket gives the range over ten random partitions with five shuffles each. Totals differ from the earlier tables by a few thousandths because the shuffles were redrawn, and for the procedure because there are 20 runs instead of three.

- **Published settings of versions 6 and 7.** On the same random partition, ZL exceeds the procedure on the other pairs in 80 of 80 comparisons: two seeds on each of ten partitions, for two versions and two readings.
- **Contiguous halves.** With the first and second half of the pages instead of even and odd pages, the other pairs give 0.087 in ZL, 0.071 with commas joined and 0.100 in IT, against means of 0.021–0.035 in the procedure.
- **Uncertain spaces.** Pairs are classed here with the word list of the split reading in both cases. Joining the commas lowers the possible-cut contribution of the manuscript from 0.113 to 0.056. Joining as many certain spaces at random leaves it at 0.096 (0.091–0.102). On the other pairs the two operations give 0.084 and 0.080. The uncertain spaces of ZL are where possible cuts concentrate.
- **Without the cutting step.** With its probability set to 0, mean F falls from 0.122 to 0.028 in version 6 and from 0.153 to 0.038 in version 7.
- **Long words.** For pairs of two words of at least five EVA characters, a threshold taken from proposal 28, the mean link per pair on B is 0.146 in ZL, 0.112 with commas joined and 0.144 in IT. Procedure means are 0.012–0.039. Timm and Schinner’s text gives 0.012, Pliny 0.032 and its encipherment 0.146. Contributions are given [below](#long-and-shorter-words-22-december).
- **Size.** Timm and Schinner’s text has 10,832 words, about half of the B pages. Random sets of B pages of that size keep on average 0.076 bits on other pairs in ZL, 0.064 with commas joined and 0.093 in IT (20 draws each).
- **A pages.** Other pairs give 0.047 in ZL, 0.046 with commas joined and 0.047 in IT, against procedure means of 0.010–0.024. The ranges partly overlap. For long words there is no clear gap: 0.021, 0.008 and 0.035, while procedure runs reach 0.038.

## Agreement rule and cutting rate (22 December)

The agreement rule has the same probability, 0.28, in versions 6 and 7. `controles.py` raises it to 0.8 or 1, and lowers the cutting rate from 0.094 to 0.03, with nothing else changed. J2 is given on the other pairs, as a contribution. Long words are given as the mean link per pair, over all pairs of two long words. Means over 20 seeds.

| B pages | F | Cut possible | Other pairs | J2, other pairs | Long words, per pair |
|---|---:|---:|---:|---:|---:|
| Voynich, ZL | 0.212 | 0.113 | 0.099 | 0.207 | 0.146 |
| v7, published settings | 0.153 | 0.116 | 0.037 | 0.097 | 0.033 |
| v7, agreement 80% | 0.192 | 0.120 | 0.072 | 0.211 | 0.068 |
| v7, agreement always | 0.230 | 0.129 | 0.101 | 0.289 | 0.092 |
| v7, agreement always, cuts 3% | 0.145 | 0.047 | 0.098 | 0.284 | 0.094 |
| Voynich, ZL, commas joined | 0.140 | 0.063 | 0.077 | 0.195 | 0.112 |
| v7, published settings, commas joined | 0.172 | 0.134 | 0.038 | 0.106 | 0.039 |
| v7, agreement 80%, commas joined | 0.217 | 0.140 | 0.077 | 0.226 | 0.074 |
| v7, agreement always, commas joined | 0.248 | 0.142 | 0.106 | 0.311 | 0.097 |
| v7, agreement always, cuts 3%, commas joined | 0.151 | 0.051 | 0.100 | 0.306 | 0.096 |

- **Other pairs.** With the rule always applied, the 20 runs of version 7 range over 0.073–0.123 with commas split and 0.091–0.117 with commas joined. On the same random partition, ZL exceeds them in 5 of 20 comparisons and 0 of 20. In the second case the procedure is above the manuscript every time.
- **A pages.** The same setting gives 0.044 with commas split and 0.046 joined, against 0.047 and 0.046 in ZL.
- **What does not match.** The sum of the other pairs is reached, and exceeded with commas joined, but not its split between long and shorter words ([below](#long-and-shorter-words-22-december)), nor the frequency of the words ([below](#strength-of-the-link-and-number-of-pairs-22-december)). The link with the word ending overshoots. At 80%, neither reading matches on both: with commas split the ending matches but the other pairs do not, and with commas joined the reverse holds.
- **Version 6.** The rule always applied gives 0.054 on other pairs with commas split and 0.052 joined. Version 6 has no return to favourite words, so its long words recur less.

The setting was chosen knowing the value to reach, on a version that study 82 did not keep, and it was not judged on held-out measures. It shows that a meaningless text can reach this level on the sum of the other pairs, not that the manuscript was written this way.

## Long and shorter words (22 December)

`repartition.py` splits the contribution of the other pairs. The part of long words is the share of pairs of two words of at least five EVA characters, a threshold taken from proposal 28, multiplied by the difference between their mean gain in the text and in its shuffled copies. The rest of the class holds the pairs with at least one shorter word. It also absorbs the effect of class proportions, which change in the shuffled copies. Classes, seeds and partitions are those of `controles.py`. The script checks that it finds the same values in the 144 cases both files have in common.

It also runs the ten settings published by studies 79–82 for versions 1 to 5, each with the program of its version. None was chosen for F. The table gives means over 20 seeds. The first column says which version it is and which pages it was tuned on.

| Version, tuned on | Agreement | Cutting rate | Other pairs, commas split | of which long words | Other pairs, commas joined | of which long words |
|---|---:|---:|---:|---:|---:|---:|
| 1, B pages | 65% | 7.5% | 0.025 | 0.004 | 0.023 | 0.006 |
| 2, B pages | 65% | 6.0% | 0.019 | 0.006 | 0.013 | 0.004 |
| 3, B pages | 53% | 6.0% | 0.030 | 0.009 | 0.032 | 0.011 |
| 3, B pages, second tuning | 91% | 4.3% | 0.049 | 0.017 | 0.049 | 0.022 |
| 4, B pages | 67% | 6.4% | 0.025 | 0.006 | 0.024 | 0.007 |
| 4, B pages, second tuning | 56% | 4.7% | 0.021 | 0.005 | 0.018 | 0.006 |
| 2, A pages | 65% | 6.0% | 0.013 | 0.003 | 0.016 | 0.005 |
| 3, A pages | 40% | 4.5% | 0.019 | 0.006 | 0.017 | 0.006 |
| 4, A pages | 46% | 4.7% | 0.020 | 0.006 | 0.025 | 0.008 |
| 5, A pages | 39% | 7.0% | 0.019 | 0.006 | 0.019 | 0.006 |
| 6, A pages | 28% | 9.4% | 0.022 | 0.004 | 0.022 | 0.005 |
| 7, A pages | 28% | 9.4% | 0.037 | 0.011 | 0.038 | 0.015 |

On the same random partition, ZL exceeds these twelve settings in 480 of 480 comparisons, for the other pairs and for their long words alike. For pairs with a shorter word it does so in 357 of 480. Long words account for 73–119% of the gap, depending on the setting and reading. The share exceeds 100% in two settings with commas joined, where pairs with a shorter word already get more link than in the manuscript. The six settings tuned on the B pages apply the agreement rule 53–91% of the time, so a frequent agreement does not bring these contributions to the manuscript’s level by itself.

The next table compares the manuscript with the changed settings and the reference texts. The bracket gives the range over 20 runs for the procedure, and over ten random partitions for the other texts.

| B pages | Other pairs | Two long words | A shorter word |
|---|---:|---:|---:|
| Voynich, ZL | 0.099 | 0.066 (0.052–0.072) | 0.033 |
| Voynich, ZL, commas joined | 0.077 | 0.055 (0.043–0.060) | 0.022 |
| Voynich, IT | 0.102 | 0.068 (0.061–0.072) | 0.034 |
| v7, published settings | 0.037 | 0.011 (0.002–0.023) | 0.025 |
| v7, published settings, commas joined | 0.038 | 0.015 (0.004–0.028) | 0.023 |
| v7, agreement 80% | 0.072 | 0.023 (0.017–0.030) | 0.049 |
| v7, agreement 80%, commas joined | 0.077 | 0.029 (0.018–0.038) | 0.048 |
| v7, agreement always | 0.101 | 0.031 (0.019–0.039) | 0.069 |
| v7, agreement always, commas joined | 0.106 | 0.039 (0.027–0.047) | 0.068 |
| v7, agreement always, cuts 3% | 0.098 | 0.036 (0.025–0.054) | 0.062 |
| v7, agreement always, cuts 3%, commas joined | 0.100 | 0.043 (0.032–0.056) | 0.056 |
| v6, agreement always | 0.054 | 0.012 (0.003–0.020) | 0.042 |
| v6, agreement always, commas joined | 0.052 | 0.013 (0.003–0.025) | 0.039 |
| Timm and Schinner | 0.027 | 0.003 (−0.008 to 0.011) | 0.024 |
| Pliny, book 16 | 0.162 | 0.014 (0.006–0.020) | 0.147 |
| Naibbe encipherment of Pliny | 0.150 | 0.072 (0.063–0.073) | 0.078 |

- **Sum reached, different split.** With agreement always applied, the contribution of two long words closes 37% of its gap with commas split and 59% with commas joined. ZL still exceeds it there in 20 of 20 and 15 of 20 comparisons. Pairs with a shorter word contribute 2.1 and 3.1 times as much as in the manuscript, or 1.2 and 1.8 times with the second way of counting described below. The next section separates the number of pairs from the strength of their link.
- **Threshold.** The split depends on the length chosen (table below). The excess of version 7 on the other pairs does not. Its deficit between long words is also found at four and at six characters, except at four with commas joined, where ZL exceeds it in only 11 of 20 comparisons. From four characters up, pairs of two long words carry the whole gap in every published setting, and the rest of the manuscript has almost no link: 0.002 bits, and 0.000 with commas joined. From six up, they are only 20–25% of the manuscript’s pairs and carry 22–37% of the gap. At each of the three thresholds, ZL exceeds the published settings between long words in 480 of 480 comparisons.
- **Another way of counting.** The shuffled copies hold slightly more of the other pairs than the text, with a negative mean gain. The contribution used here leaves this difference out. `F_autres_sommes` and `F_autres_longs_sommes` include it: they are the sum of the gains of these pairs in the text minus the same sum in the shuffled copies. The other pairs then give 0.119 in ZL, 0.091 with commas joined and 0.117 in IT, against 0.020–0.054 for the published settings. ZL is ahead in 480 of 480 comparisons. Version 7 with agreement always applied gives 0.107 and 0.113, and ZL exceeds it in 13 of 20 and 0 of 20. Pairs of two long words give 0.050, 0.046 and 0.052 in the manuscript, and ZL exceeds the published settings there in 480 of 480, but they carry only 48–74% of the gap. Possible cuts then carry 72–78% of F in versions 6 and 7, and 35–44% in the manuscript. The manuscript therefore stays ahead of every published setting with both counts. With commas split, version 7 with agreement always applied is level with ZL on the first count and slightly below it on the second. The place of the gap also depends on the count. For pairs with a word of at most three characters, the two counts even order the manuscript and most published settings in opposite ways (output not archived), so nothing is concluded about them.
- **Reference texts.** F sees little link between long words in Timm and Schinner’s text or in Pliny. For Pliny this is partly a limit of the measure: F counts whole words, and his long words rarely recur. The encipherment of Pliny has as much as the manuscript there, but more than twice as much on the pairs with a shorter word. With the second count it is the reverse: half as much again between long words (0.075 against 0.050), and about the same on the others (0.075 against 0.069). Five Latin letters and five EVA characters are not the same length of word, so this is only a description.
- **Programs.** On the seeds tested, the programs of versions 1, 2, 3 and 7 return the published measures of their evaluations. `fabriquer4.py` gained random draws after versions 4 to 6 were evaluated, so a given seed now writes another text. In a check whose output is not archived, the averages of six measures stay close to the published ones.

| Contribution of two long words, by threshold | 4 characters | 5 characters | 6 characters |
|---|---:|---:|---:|
| Voynich, ZL | 0.097 | 0.066 | 0.022 |
| v7, published settings | 0.020 | 0.011 | 0.003 |
| v7, agreement always | 0.053 | 0.031 | 0.007 |
| Voynich, ZL, commas joined | 0.076 | 0.055 | 0.015 |
| v7, published settings, commas joined | 0.026 | 0.015 | 0.004 |
| v7, agreement always, commas joined | 0.062 | 0.039 | 0.010 |

## Strength of the link and number of pairs (22 December)

A contribution is the share of a class of pairs times their mean link. F sees almost no link between rare words, because a sequence has to recur to be learned. Two texts can therefore differ only because their words do not recur equally often. `repartition.py` also sorts the other pairs into twelve classes: two long words or not, and six classes for the number of occurrences, in the measured text, of the rarer of the two words. A word is called frequent from 20 occurrences up. The strength of a class is its mean gain in the text minus its mean gain over all shuffled copies. At equal composition, the strengths of the twelve classes are summed with the shares these classes have in ZL, in the same reading and on the same partition.

| B pages | Two long frequent words, share of pairs | Strength | Two frequent words, one of them shorter: strength | Other pairs, at equal composition |
|---|---:|---:|---:|---:|
| Voynich, ZL | 14.8% | 0.42 | 0.17 | 0.089 |
| Voynich, ZL, commas joined | 14.6% | 0.40 | 0.14 | 0.070 |
| Voynich, IT | 15.4% | 0.41 | 0.17 | 0.088 |
| Twelve published settings | 3.8–11.5% | 0.06–0.23 | 0.05–0.19 | 0.029–0.077 |
| Twelve published settings, commas joined | 4.3–10.9% | 0.08–0.24 | 0.06–0.19 | 0.033–0.071 |
| v7, published settings | 6.3% | 0.12 | 0.11 | 0.041 |
| v7, published settings, commas joined | 7.2% | 0.15 | 0.11 | 0.041 |
| v7, agreement 80% | 6.2% | 0.31 | 0.26 | 0.093 |
| v7, agreement 80%, commas joined | 7.2% | 0.31 | 0.28 | 0.085 |
| v7, agreement always | 6.3% | 0.39 | 0.35 | 0.127 |
| v7, agreement always, commas joined | 7.2% | 0.43 | 0.40 | 0.116 |
| v6, agreement always | 4.7% | 0.20 | 0.22 | 0.087 |
| v6, agreement always, commas joined | 4.6% | 0.22 | 0.26 | 0.084 |

| Two long words, commas split; occurrences of the rarer word | 1–4 | 5–9 | 10–19 | 20–39 | 40–79 | 80 or more |
|---|---:|---:|---:|---:|---:|---:|
| Voynich, ZL, share of pairs | 22.7% | 5.1% | 4.4% | 5.0% | 3.2% | 6.6% |
| Voynich, ZL, strength | −0.023 | 0.061 | 0.103 | 0.202 | 0.426 | 0.538 |
| v7, published settings, share of pairs | 18.5% | 4.4% | 5.2% | 2.6% | 0.9% | 2.8% |
| v7, published settings, strength | 0.006 | 0.027 | 0.048 | 0.107 | 0.069 | 0.153 |
| v7, agreement always, share of pairs | 18.2% | 4.6% | 4.9% | 2.4% | 1.3% | 2.6% |
| v7, agreement always, strength | 0.005 | 0.055 | 0.098 | 0.266 | 0.424 | 0.494 |

- **Recurring words carry the link.** Pairs of two long frequent words give 0.062 of the 0.066 bits of long words in ZL, and all of it with commas joined. The procedure has fewer of them. In ZL, 66% of words are long and 34% are long and frequent. In version 7 the figures are 58% and 24%.
- **Published settings.** ZL has the stronger link between long frequent words in 480 of 480 comparisons. At equal composition it is ahead on the other pairs in 428 of 480. The second tuning of version 3 on the B pages, with 91% agreement, comes close: 0.077 against 0.089, and 0.071 against 0.070 with commas joined. This is by compensation. Its link between long frequent words is a little over half as strong (0.23 and 0.24, against 0.42 and 0.40), while at equal composition pairs with a shorter word give more than in ZL (0.036 against 0.027, and 0.027 against 0.017).
- **Agreement always applied.** Between long frequent words, ZL exceeds version 7 in only 6 of 20 comparisons in each reading. At equal composition, version 7 exceeds ZL every time, in both readings, mostly because its link is too strong when one word is shorter (84% of the excess with commas split, 64% with commas joined). For these pairs the excess is moderate when the rarer word is seen 80 times or more (0.51 against 0.36 with commas split) and large from 40 to 79 times, where the manuscript has almost no link (0.38 against 0.00). What it lacks is long words that recur, not a link between them. Version 6 also reaches the level of ZL at equal composition (0.087 and 0.084), again by compensation: its link between long frequent words stays about half as strong (0.20 and 0.22).
- **Other groupings.** The comparison at equal composition was repeated with three other ways of grouping frequencies, one of which uses the frequency of each of the two words (eight runs per setting, output not archived). In all three, version 7 with agreement always applied exceeds ZL: 0.108–0.123 against 0.089–0.093, and 0.108–0.116 against 0.071–0.074 with commas joined. The second tuning of version 3 gives 0.060–0.078 and 0.053–0.070, so how close it comes depends on the grouping.

## Re-tuning (22 December)

`reregler.py` repeats the search of `fabriquer4.py chercher` for version 6 on the A pages, in each reading of ZL. It starts from the published settings, varies them with `varier` of [fabriquer2.py](../2026-12-19-fabrication/fabriquer2.py), and keeps a trial if it lowers the sum of squared standardised deviations over the 13 measures of the study 79 battery. F is not one of them. There are four searches per reading, each with 59 trials after the starting settings.

Targets are recomputed for each reading. Two of them compare one half of the A pages with the other. The original halves are not recorded, so even and odd pages were used. One measure of the battery iterates over a Python set, whose order changes from one run to the next and between Python versions. The script replaces it with the same calculation in alphabetical order, so that its output is reproducible. A trial is rejected if the battery divides by zero, which happened four times out of 472.

| Reading | Cost, published settings | Cost, four searches | F on B, mean of ten seeds | Other pairs |
|---|---:|---:|---:|---:|
| Commas split | 152.5 | 152.5, 152.5, 151.9, 139.7 | 0.120, 0.120, 0.079, 0.154 | 0.022, 0.022, 0.013, 0.016 |
| Commas joined | 242.0 | 151.6, 108.7, 110.1, 117.0 | 0.131, 0.125, 0.132, 0.084 | 0.015, 0.008, 0.022, 0.014 |

On the joined reading the fit to the A pages improves markedly, and the contribution of the other pairs on B does not rise. The split reading serves as a control for the effect of a further search. Two of its searches found nothing better than the published settings.

This search was not aimed at the gap. The 13 measures give no consistent signal on the agreement rule. Compared with the published rate, the mean cost over four seeds changes by −23% to +5% at 80%, and by −10% to +3% when the rule is always applied:

| | Published | 80% | Always |
|---|---:|---:|---:|
| v6, commas split | 167.1 | 175.6 | 167.7 |
| v6, commas joined | 230.4 | 178.3 | 209.1 |
| v7, commas split | 464.3 | 419.6 | 415.6 |
| v7, commas joined | 1,074.4 | 1,057.6 | 1,105.8 |

## Exchanges between words with the same edges (22 December)

`echanges.py` asks whether the link passes through the edges of words. Within each page, it shuffles words among the places held by words with the same first `k` and the same last `k` characters. The sequence of word edges is then exactly that of the text. In the control, the words changed by the exchange are shuffled among the same places without regard to their edges. If the link depended on the edges alone, the exchange would not lower F. If it depended on whole words alone, the exchange would lower F as much as the control. Each cell uses 20 copies, and the share is the mean F of the copies divided by F of the text. The control changes as many words, to within two points.

| B pages | F | Words changed, `k` = 1 | F kept | Control | Words changed, `k` = 2 | F kept | Control |
|---|---:|---:|---:|---:|---:|---:|---:|
| Voynich, ZL | 0.212 | 67% | 55% | 13% | 32% | 87% | 46% |
| Voynich, ZL, commas joined | 0.141 | 70% | 58% | 11% | 35% | 83% | 40% |
| Voynich, IT | 0.190 | 68% | 57% | 13% | 32% | 89% | 45% |
| Procedure v6, 3 runs | 0.107–0.122 | 63% | 44–49% | 19–21% | 26–27% | 93–102% | 72–81% |
| Procedure v7, 3 runs | 0.147–0.156 | 60% | 54–60% | 24–28% | 26% | 97–103% | 77–81% |
| Procedure v7, agreement always applied, 3 runs | 0.227–0.239 | 59–60% | 66–71% | 17–20% | 26–27% | 95–97% | 57–62% |
| Timm and Schinner | 0.084 | 63% | 38% | 17% | 31% | 71% | 44% |
| Pliny, book 16 | 0.159 | 43% | 32% | 24% | 4% | 99% | 98% |
| Naibbe encipherment of Pliny | 0.161 | 67% | 5% | 3% | 27% | 38% | 26% |

- **Remainder.** With `k` = 2, the manuscript exceeds 59 of its 60 exchanged copies. On ten random partitions it exceeds all 20 copies in nine cases for ZL, seven with commas joined and nine for IT. Whole words, or characters farther from the edge, therefore count a little. The remainder is smaller in the procedure: 1 to 15 of the 20 copies reach the value of the text with the published settings, 0 to 3 with agreement always applied. Fewer of its words change, so the comparison is only approximate.
- **Pliny.** With `k` = 2 only 4% of the words change, so the test says nothing about that text.
- **Within lines.** Shuffling the words of each line, with the first and last word kept in place, leaves 25–28% of F in the manuscript, 5–16% in the six runs of the published procedure, 10–12% in the three runs with agreement always applied and 31% in Timm and Schinner’s text.
- **A pages.** With `k` = 1 the exchange keeps 45–51% of F, against 20–30% for the control.
- **Other pairs alone.** With `k` = 1, the exchange keeps 55–56% of the link per pair in the manuscript, 48–72% in version 6, 65–90% in version 7 and 80–92% in version 7 with agreement always applied. Between long words it keeps 53–55% in the manuscript and 86–101% in the last case. There the manuscript’s link depends less on word edges than that of the tuned procedure.
- **Language.** With `k` = 1 the manuscript’s total behaves like the procedure’s, and not like that of Pliny’s prose or its encipherment, where word edges matter far less. This is not evidence against a language: proposal 28 finds an equally strong junction in a Latin poem.

## Timm and Schinner’s pages (22 December)

The file opens with 35 comment lines and its header gives `text.lines_per_page=29` and `method.sourceChooser=page`. The text copies its words from the current page. Study 83 and the first version of this one read the comments as text and cut every 30 lines, so that almost every slice mixed two generated pages. Lines of one page could then fall in both the training and the test half. `timm.py` compares both readings.

| | Pages of 29 lines | Pages of 30 lines, with comments |
|---|---:|---:|
| F, `decomposition.py` | 0.086 | 0.133 |
| Study 83, before merging (20 seeds) | 0.083 (0.070–0.091) | 0.134 (0.122–0.143) |
| Study 83, after merging | 0.059 (0.051–0.068) | 0.115 (0.103–0.124) |
| Study 83, ratio | 0.72 (0.58–0.83) | 0.86 (0.78–0.96) |

Shifting the 29-line grid supports these page boundaries, to within a line. F is 0.087 without a shift, 0.079 and 0.091 one line away on either side, and up to 0.141 in the middle of a page. Study 83 published a ratio of 0.75 for this text from one draw, just below the range found here with the same reading. Replaying that draw returns its published values, and gives 0.74 with the real pages. The text declines after merging in both readings, as that study said. [Study 104](../2026-12-14-codes-et-passages/METHODS.md) and [study 133](../2026-12-15-sens-de-copie/METHODS.md) already used the real pages. Studies [68](../2026-12-08-message-ou-generateur/mesures.py), [75](../2026-12-15-transposition/transposition.py), [76](../2026-12-16-repertoire/repetition.py), [77](../2026-12-17-roues-combinatoires/roues.py), [78](../2026-12-18-listes-et-nombres/listes.py) and [79](../2026-12-19-fabrication/batterie.py) also read the comments as text. The [report of study 76](../2026-12-16-repertoire/RAPPORT.md) already says so for its own calculation. `timm.py` reruns the functions of studies 68, 76, 77, 78 and 79 with both readings. The old one returns the published values.

| Value for this text | Published reading | Real pages |
|---|---:|---:|
| Study 68, resemblance between neighbours, excess over chance | 0.020 | 0.013 |
| Study 68, line-start effect in bits | 0.069 | 0.058 |
| Study 68, immediate repetition, ratio to chance | 0.91 | 0.81 |
| Study 76, immediate repetition, ratio to chance | 0.89 | 0.79 |
| Study 77, only one part of the word changes, ratio to chance | 1.05 | 1.04 |
| Study 78, vertical alignment, ratio to chance | 1.61 | 1.28 |
| Study 78, repeated sequences of three words, ratio to chance | 1.69 | 1.36 |
| Study 78, pairs of line starts, ratio to chance | 1.37 | 1.19 |
| Study 79, measures inside the intervals of the B pages, 30 shuffles | 6 of 11 | 7 of 11 (see below) |

The verdicts of these five studies concern the manuscript and stand. Two sentences do not. In study 68 ([report](../2026-12-08-message-ou-generateur/RAPPORT.md), line 81) the generator no longer repeats a word as often as chance. In study 78 ([report](../2026-12-18-listes-et-nombres/RAPPORT.md), line 22) the vertical excess of the B pages, 1.68 and 1.70, is no longer equal to the generator’s. A third, in study 76 ([report](../2026-12-16-repertoire/RAPPORT.md), line 43, now 45), holds less well: it says that the manuscript behaves like the generator on immediate repetition, but the ratios are 1.04 to 1.16 against 0.79. The last table of that report calls fabricated text compatible with all measures, which rests partly on this comparison. The count of study 79 ([report](../2026-12-19-fabrication/RAPPORT.md), line 51, six measures of 11) holds, but not with the same measures. With the real pages, resemblance between neighbours enters its interval and vertical alignment leaves it: 1.28 with the 500 shuffles of study 78, below the minimum of 1.3216. The 30 shuffles of study 79 give 1.326, hence seven. That draw is favourable: only 16 of 200 seeds reach the minimum. With 500 shuffles, study 79’s own function gives 1.285, hence six. The solvers of studies 68 and 75 were not rerun, so the gain that study 75 reports for this text may change. The direction index of studies 77 and 79 depends on the order of a Python set. Over four hash seeds it stays between 0.15 and 0.16 in both readings (output not archived). It enters only the count of study 79, inside its interval in both readings.

The reports of studies 68, 76, 78, 79 and 83 have since received a dated erratum each, and that of study 75 a dated caveat. Their original text, tables, scripts and outputs are unchanged. In `TIMM.json`, `lignes_completes` holds the values quoted in the errata of studies 76, 78, 79 and 83, with study 83’s own draw. The means over twenty seeds are in `etude_83`, and the values of study 68 in `autres_etudes`.

## Related work

Currier noted the link between the end of one word and the start of the next. [Study 86](../2026-12-13-signes-aux-espaces/METHODS.md) cites him and Smith and Ponzi.

[Proposal 7](https://github.com/alxbouchard/voynich-research/pull/7), by marceloadryao (stolenangel), opened on 14 December and not merged at the time of writing, had already compared Voynich B with version 4 of the procedure, on one run ([report at `5b9e144`](https://github.com/alxbouchard/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/RAPPORT.md)). It reports 0.195 bits (ZL) and 0.204 (IT) between Brown word classes within lines, against 0.034 for the procedure. The held-out gain of its hidden Markov model is 0.045 and 0.060, against 0.006. It also isolates `s aiin`, `r aiin` and `or aiin` as likely false spaces. Its figures were not recomputed here. [Study 155](../2026-12-15-fins-de-ligne/METHODS.md) re-tested another of its measures.

[Proposal 28](https://github.com/alxbouchard/voynich-research/pull/28), by rrhoopes3, also open, measures the information between the two characters on either side of the space ([report at `b42acc7`](https://github.com/alxbouchard/voynich-research/blob/b42acc797f9e1356bafb83a51dc6e0621a834f62/research/2026-12-19-bords-des-mots/RAPPORT.md), CC BY 4.0). It compares only the first and last characters of neighbouring words, and reports that this junction carries nearly all of the dependence between them. In its B pages the junction falls from 0.247 to 0.207 bits in ZL when groups are joined at uncertain spaces, and it is 0.153 bits between words of at least five characters. It also compared the manuscript with thirty planted texts that have only this junction, and found a small remainder. It did not run the repository’s generators.

[Proposal 35](https://github.com/alxbouchard/voynich-research/pull/35) concerns line breaks and generators, according to its title. Its folder carries a licence that excludes use by this assistant, so its contents were not opened.

Earlier studies already read ZL both ways, for example [study 33](../2026-11-18-otoldy-dessin/RAPPORT.md). This note adds the possible-cut split, the comparison with the procedure by word length and frequency, the effect of the agreement rule and the exchanges at equal edges.

<a id="corrections"></a>

## Corrections to the first version

Line numbers refer to METHODS.md at `5f4022a`. The French report lists those of RAPPORT.md. The old summary was also at line 124 of DECOUVERTES.md.

- **Conclusion** (lines 5 and 108). The gap closes for the total only, and mainly against version 7.
- **Cutting step.** It was not mentioned.
- **Timm and Schinner** (lines 19 and 73). Wrong pages, see above.
- **Question 1, other reading** (line 57). Each text is measured over partitions of its own. The text said they were the same.
- **Formula of F** (lines 28–30). The denominator is the number of pairs that begin with `a`, not the count of `a`. The code was right. The negative observed gains were not stated.
- **Controls** (line 77). The reason AVANT.md gave for the second control was accepted without checking.
- **Near-identical pairs** (line 80). The text set their raw contribution, at most 0.012 bits, against F. The two cannot be compared, because the raw total is negative.
- **Copy procedure** (line 22). Words other than copied sequences were said to be drawn one at a time from the pool. Alterations of a neighbouring word, the agreement rule and the cutting step were left out.
- **Related work** (line 112). The comparison with the procedure was presented as new. Proposal 7 had already made one.

## Limitations

- Post hoc, on data already seen. AVANT.md was not committed before the runs, and the uncertain-space analysis was chosen after seeing the pairs. The analyses of 22 December were chosen to test a published conclusion.
- Possible cuts are defined by the procedure’s own finals. The class therefore also contains genuine short words of the manuscript, such as `ar` or `ol`.
- The split between long and shorter words was added after the four other scripts of 22 December, when a review of the corrected text showed that the equality found held for a sum only. The control by word frequency followed a second review, and the other way of counting a final check.
- No setting was found that matches the total, the other pairs, the word ending and the long words together. To reach these four values, only the agreement rule and the cutting rate were varied.
- Only ZL marks uncertain spaces, so only ZL can be joined.
- No formal error bars. Page-partition and seed spreads are reported instead.
- One Latin text, one cipher and one text by Timm and Schinner as references. All but the cipher are shorter than the B pages.
- Whether the merge ratios of study 83 also depend on the commas was not checked.
- No independent human review.

## Reproduction

Run from this directory with Python 3.9 or later and the standard library only. Do not use `-I`, which removes this directory from the import path. Each of the first five commands takes under a minute.

```sh
python3 -B decomposition.py DECOMPOSITION.json
python3 -B dispersion.py DISPERSION.json
python3 -B espaces.py ESPACES.json
python3 -B couples.py COUPLES.json
python3 -B bruit.py BRUIT.json
```

The next five were added on 22 December. They use every core. On four cores the first four take two to six minutes each, and the last takes one to two.

```sh
python3 -B reregler.py REREGLAGE.json
python3 -B controles.py CONTROLES.json
python3 -B repartition.py REPARTITION.json
python3 -B echanges.py ECHANGES.json
python3 -B timm.py TIMM.json
```

The commands overwrite the archived outputs and should reproduce them byte for byte. To keep the archived files intact, work in a copy. The archived outputs were produced with Python 3.13. A second run in a clean copy, with Python 3.9, gave the same bytes. `timm.py` was extended afterwards for the errata, and its new output is also identical under both Python versions. `bruit.py` reads `DECOMPOSITION.json`, `controles.py` reads `REREGLAGE.json` and `repartition.py` reads `CONTROLES.json`. Seeds: `random.Random(20261221)` in `decomposition.py`, `random.Random(1221)` in `dispersion.py`, `random.Random(7)` and `random.Random(8)` in `espaces.py`, seeds 0–19 in `bruit.py`, searches 1–4 in `reregler.py`. In the scripts of 22 December each task has its own seed, so the result does not depend on the number of cores. The scripts import modules of studies 68, 76–79, 81 and 83 without changing them.
