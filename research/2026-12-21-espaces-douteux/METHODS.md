# Uncertain spaces and word-to-word dependence against the copy procedure

**Exploratory note, 21 December 2026 UTC. Post hoc: the stored results of study 83 were known before any computation.** [French report](RAPPORT.md) · [Note written before computing](AVANT.md) · [Study 83](../2027-01-02-signes-interchangeables/RAPPORT.md) · [Decomposition](DECOMPOSITION.json) · [Dispersion](DISPERSION.json) · [Uncertain spaces](ESPACES.json) · [Pairs](COUPLES.json) · [Shuffle noise](BRUIT.json)

**Result.** The repository reads ZL with a word break at every uncertain space (comma). Under that reading, the previous word yields 0.212 bits per word in the Currier B pages of ZL and 0.186 in IT. Six runs of the repository’s copy procedure, versions 6 and 7, yield 0.112–0.156. The rule written before computing does not retain this gap, because IT fails its second condition. The commas can instead be joined in the manuscript, with the procedure rebuilt on the same reading. The manuscript (0.139) then falls within the procedure’s range (0.122–0.186), and it stays within range on the three other components. No passage is deciphered and no meaning is proposed.

## Order and scope

- The stored values of study 83 ([RESULTATS.json](../2027-01-02-signes-interchangeables/RESULTATS.json)) were read first. Study 83 was carried out on 8–9 December 2026; its folder date is an ordering label ([dating note](../../DECOUVERTES.md)).
- [AVANT.md](AVANT.md) was written and timestamped `2026-12-21T22:56:05Z` before any computation, in the same session. It was not committed before the runs, so the order of decisions cannot be checked in Git. This records a workflow, not a preregistration. SHA-256 `853e8e8ed4db17746c96074ad7a0106c6bac00f2eb30b81698c79a5e0758a9eb`.
- AVANT.md fixed one decision rule (question 1) and one descriptive question with expected controls (question 2). Four analyses were added after the first results: the pair list (`couples.py`), six further page partitions (`dispersion.py`), the treatment of uncertain spaces (`espaces.py`) and the shuffle-noise check (`bruit.py`). The uncertain-space analysis was chosen after seeing which pairs carried the whole-word supplement.
- What kind of work this is: the copy procedure and the reader are the repository’s original code, imported unchanged. The study 83 measure is reimplemented and checked to give identical values (below). The decomposition is new. Nothing here is an independent reproduction.
- Code, runs and text: Claude (Anthropic), in a Claude Code session, at the request of the repository’s maintainer. No independent human reader reviewed this work.

## Inputs and credits

- **Transcriptions.** [ZL3b-n.txt](../../voynich_20261028/data/ZL3b-n.txt) (version 3b of 13 May 2025) and [IT2a-n.txt](../../voynich_20261028/data/IT2a-n.txt), by René Zandbergen and Gabriel Landini, and by Takeshi Takahashi, with the contributors named in their headers ([credits](../../NOTICE.md)). In IVTFF a comma marks a space the transcriber is not confident about ([format, section 6.7](../../voynich_20261028/data/IVTFF_format.txt#L914-L915)). IT2a-n contains no comma.
- **Reader.** `lire_ivtff` of [study 68](../2026-12-08-message-ou-generateur/commun.py), through `batterie.voynich` of [study 79](../2026-12-19-fabrication/batterie.py). Paragraph loci only (locus type starting with `P`), Currier language from the page header (`$L`). Comments are removed, other tags become spaces, the first reading of `[a:b]` is kept, ligature braces are dropped, `@nnn;` becomes unreadable, commas become spaces by default, and any group with a character outside `a`–`z` becomes a gap. As in study 83, gaps are removed before pairing, so a pair can span an unreadable group.
- **Timm and Schinner.** [timm_generated_text.txt](../../voynich_phase6/data/timm_generated_text.txt), [MIT licence](../../voynich_phase38/sources/timm/LICENSE), cut into pages of 30 lines as in study 83.
- **Latin.** Pliny, *Natural History*, book 16, [nathist_book16.txt](../../voynich_20261028/controls/input/nathist_book16.txt), normalised with `commun.normaliser`, pages of 30 lines as in study 83.
- **Naibbe.** [naibbe_ciphertext.txt](../../voynich_20261028/controls/generated/naibbe_ciphertext.txt), an encipherment of the same book by Michael A. Greshko’s Naibbe method; its plaintext matches the normalised book 16 up to `u`/`v`. Pages of 10 lines (1,063 lines, 107 pages). Study 83 did not use this text. [Licence](../../voynich_20261028/controls/LICENSE_GRESHKO).
- **Copy procedure.** [fabriquer4.py](../2026-12-19-fabrication/fabriquer4.py) with [REGLAGES6_A.json](../2026-12-19-fabrication/REGLAGES6_A.json) or [REGLAGES7_A.json](../2026-12-19-fabrication/REGLAGES7_A.json), seeds 2001, 2002 and 2003. The settings were tuned on the A pages and applied unchanged to the B pages in [study 82](../2026-12-30-formes-uniques/RAPPORT.md), which kept version 6 and did not keep version 7. The layout, the reserve of 786 words and the line-start marks come from ZL through `debuts.lire` of [study 81](../2026-12-26-debuts-de-ligne/debuts.py). Word sequences are copied only within a page. Other words are drawn one at a time from the section-wide reserve.

## Measure F

For training pages `T` and test pages `S`, with unigram counts `c(b)`, `N` tokens and `V` = number of types + 1:

- `p_uni(b) = (c(b) + 1) / (N + V)`
- `p_F(b | a) = λ_a c(a, b) / c(a) + (1 − λ_a) p_uni(b)`, with `λ_a = c(a) / (c(a) + t(a))`, where `t(a)` is the number of distinct successors of `a` in `T`. If `a` is unseen, `p_F = p_uni`.
- `gain = mean over adjacent pairs (a, b) within lines of S of log2(p(b | a) / p_uni(b))`

Pages are split into even and odd positions. The gain is computed in both directions and averaged. The same quantity is computed on five copies in which the words of each page are shuffled, keeping line lengths. The dependence is the observed value minus the mean of the five shuffled values.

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

The gap is therefore not retained. Another reading compares the manuscript’s minimum with the procedure’s maximum over all these partitions. It gives the same outcome: 0.191 against 0.167 for ZL, 0.163 against 0.167 for IT. Against version 6 alone, both transcriptions would pass. The rule, however, covered the six runs.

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
| Pliny, book 16 | 0.158 | 0.175 | 0.054 | 0.229 |
| Naibbe encipherment of Pliny | 0.161 | 0.079 | 0.132 | 0.212 |

- **Controls.** Both behave as AVANT.md expected, so the decomposition is interpretable. Latin shows a positive whole-word supplement: 0.054, and 0.056–0.064 over six partitions. The procedure is mostly explained by the word ending: J2 is 0.228–0.268 and LEX 0.030–0.047 on B.
- **Ending.** In every text except the Naibbe cipher, J2 exceeds F. An ending recurs more often than a whole word, which favours J2 on held-out pages. The Naibbe text is the only one with the reverse profile. It is one cipher with its own tables, not a class of ciphers.
- **Size.** LEX also depends on text size and vocabulary richness. It is compared here only between the manuscript and the procedure.
- **Near-identical pairs.** Identical pairs and pairs one edit apart make up 4.1–5.1% of adjacent pairs in the manuscript and 3.2–4.4% in the procedure. Their raw contribution to F is at most 0.012 bits per word.

Over six further random partitions with two shuffles each (`dispersion.py`), F ranges over 0.194–0.216 for ZL B, 0.166–0.194 for IT B and 0.138–0.169 for version 7 on B.

## Uncertain spaces

`espaces.py` counts separators in the paragraph loci with the same cleaning as `lire_ivtff`, before commas are handled. A separator between two groups is uncertain if it consists of commas only. No separator mixes a comma with another break.

| Prose lines | Certain | Uncertain | `or aiin` certain | `or aiin` uncertain | `oraiin` |
|---|---:|---:|---:|---:|---:|
| ZL, B pages | 19,076 | 1,634 | 20 | 24 | 23 |
| ZL, A pages | 8,971 | 809 | 8 | 2 | 8 |
| IT, B pages | 20,357 | 0 | 41 | 0 | 27 |
| IT, A pages | 9,576 | 0 | 10 | 0 | 8 |

The same file gives `ar aiin` and `s aiin`. The pairs carrying the most LEX in ZL B are `or aiin` (44 times on 29 pages), `shey qokain`, `ar aiin`, `qol chedy`, `shedy qokaiin`, `or aiiin`, `chedy qokeey` and `chedy qokain` (`couples.py`, raw held-out contributions of H2 − J2, used for ranking only). Joining the two groups gives a form attested elsewhere in the same text for 7.9% of adjacent pairs in ZL B as read by the repository, 5.4% with commas joined and 5.8% in IT.

**Joined reading.** `lire_ivtff(ZL, virgule_espace=False)` deletes commas, so the two groups become one. The manuscript is measured as above, with `random.Random(7)`. To rebuild the procedure on the same reading, `espaces.py` writes a temporary copy of ZL whose locus text has its commas deleted. During `F4.section` it then points the reader of study 81 at that copy, so that the layout, reserve and line-start marks change. Settings and seeds are unchanged. The copy is written outside the repository and deleted at the end.

| Commas joined | F | J2 | LEX | H2 |
|---|---:|---:|---:|---:|
| Voynich B, ZL | 0.139 | 0.280 | 0.057 | 0.337 |
| Procedure v6, B | 0.122–0.165 | 0.247–0.282 | 0.043–0.060 | 0.290–0.342 |
| Procedure v7, B | 0.153–0.186 | 0.273–0.286 | 0.033–0.064 | 0.317–0.350 |
| Voynich A, ZL | 0.077 | 0.175 | 0.035 | 0.210 |
| Procedure v6, A | 0.078–0.089 | 0.228–0.243 | 0.023–0.027 | 0.251–0.270 |
| Procedure v7, A | 0.092–0.114 | 0.205–0.233 | 0.030–0.041 | 0.241–0.269 |

On B, the gap closes from both sides. F falls from 0.212 to 0.139 in the manuscript and rises from 0.112–0.156 to 0.122–0.186 in the procedure. Over the even/odd split and four random partitions, F is 0.131–0.157 for ZL B and 0.1045–0.1978 across all procedure runs. On A, the manuscript falls below the procedure for F, narrowly (0.0775 against 0.0784–0.1141), and for J2 and H2.

## Related work

Currier noted the link between the end of one group and the start of the next. [Study 86](../2026-12-13-signes-aux-espaces/METHODS.md) cites him and Smith and Ponzi. [Proposal 28](https://github.com/alxbouchard/voynich-research/pull/28), open and not merged into this repository at the time of writing, measures the information between the two characters on either side of the space. It reports that this junction carries nearly all of the neighbour dependence. In its B pages the junction falls from 0.247 to 0.207 bits in ZL when groups are joined at uncertain spaces. It did not run the repository’s generators. Earlier studies already read ZL both ways, for example [study 33](../2026-11-18-otoldy-dessin/RAPPORT.md). The comparison with the copy procedure under a common reading of the spaces is what this note adds.

## Limitations

- Post hoc, on data already seen. AVANT.md was not committed before the runs, and the uncertain-space analysis was chosen after seeing the pairs.
- Three seeds per procedure version. The settings were not re-tuned for the joined reading.
- Only ZL marks uncertain spaces, so only ZL can be joined.
- No formal error bars. Page-partition and shuffle-seed spreads are reported instead.
- One Latin text and one cipher as references.
- Whether the merge ratios of study 83 also depend on the commas was not checked.
- No independent human review.

## Reproduction

Run from this directory with Python 3.9 or later and the standard library only. The archived outputs were produced with Python 3.13. Each command takes under a minute. Do not use `-I`, which removes this directory from the import path.

```sh
python3 -B decomposition.py DECOMPOSITION.json
python3 -B dispersion.py DISPERSION.json
python3 -B espaces.py ESPACES.json
python3 -B couples.py COUPLES.json
python3 -B bruit.py BRUIT.json
```

The commands overwrite the archived outputs and should reproduce them byte for byte. To keep the archived files intact, work in a copy. Seeds: `random.Random(20261221)` in `decomposition.py`, `random.Random(1221)` in `dispersion.py`, `random.Random(7)` and `random.Random(8)` in `espaces.py`, seeds 0–19 in `bruit.py`. `bruit.py` reads `DECOMPOSITION.json`. The scripts import modules of studies 68, 79, 81 and 83 without changing them.
