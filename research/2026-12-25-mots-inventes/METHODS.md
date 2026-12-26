# Methods · Are the words made up as the pen goes?

**Published before the closed sheets were measured.** [Report, in French](RAPPORT.md) · [Results](RESULTAT.json) · [Protocol, in French](PROTOCOLE.md) · [Program](inventer.py) · [Second program](recompte.py) · [Trials](ESSAIS.json) · [Later calculations](apres_coup.py) and [their output](APRES_COUP.json)

**Result.** Test A, copying: *no* in hands 1, 2 and 3. Test B, known vocabulary: *no* in the three. Test C: *yes* for the rules, *yes* for the vocabulary, with exactly the 12 similar counts required. Test D, the echo: *yes* in the three. Apart from this line, the links above, [Results](#results), [Later calculations](#later-calculations) and the last command, this page is the one published in commit `2747ccb9`.

## Idea

The recipe of [study 176](../2026-12-25-recette/METHODS.md) follows most of the eleven rules, but takes its words from the manuscript. Here we ask whether words are copied from the page (test A), known in advance (test B), or can be made up sign by sign (test C), and what such a hand still lacks (test D).

## Material

Text, hands, folded sheets and *study* / *closed* sheets are those of study 176: 13 study sheets of hand 1 and 6 of hand 2; closed, their 14 and 6 others and the 8 of hand 3. Tests A, B and D use **ordinary words** only: readable, neither first nor last in the line, not in the first line of a paragraph, not next to a drawing. `q` is dropped before `o` when something follows (study 176 treats it as a linking gesture). Number of ordinary words, ZL / IT: study 2,710 / 2,606 and 3,142 / 3,117; closed 2,714 / 2,608, 3,530 / 3,432 and 6,987 / 6,821.

## The hand

State = the last two signs written, word edges included, and one flag: has the word already received a tall sign (`p t k f cph cth ckh cfh`)? The next sign, or the end of the word, is drawn with the frequencies seen after this state. [Study 80](../2026-12-21-formation-des-mots/RAPPORT.md) had found two signs to be the best memory for new words. The flag was added after looking at the study sheets: without it the chain writes 1.6 and 1.9 % of words with two tall signs, against 0.37 and 0.35 % in the manuscript.

## The scissors

For each page, a text is drawn **uniformly among all texts** with the same number of words and exactly the same count of every passage from state to state. The words form a closed walk through the start state; the walk is shuffled exactly (random last exits taken from a uniform spanning tree by Wilson's algorithm, other exits permuted; Kandel, Matias, Unger and Winkler 1996). Checked by full enumeration on three small cases of 80, 2,400 and 3,800 texts.

`added` = mean number of different words after the scissors / number in the real text − 1. Counted **by page** (sum over pages) and **over all** sheets. A text made by the hand gives about 0, with no fitted parameter, whatever the habits. Repeated whole words, copied or known, give more than 0.

The real text gets 100 draws, each simulated book 8, each known text 10.

## Test A, copying

100 books: every word made with the habits of its own sheet. 100 others: each word is, with probability 0.10, an exact copy of an earlier word of the page. `added` by page.

- **No**: at most 5 % of the books with copies give as little as the manuscript. **Yes**: at most 5 % give as much. **Undecided** otherwise, or if ZL and IT differ.

Also given: the estimated number of copied words per hundred, by linear interpolation between the two means, and an upper bound, the share of copies for which only 5 % of the books would give as little. On books of known origin: *no* 100 of 100 without copies, *yes* 100 of 100 with twenty copies per hundred, in the four sets.

## Test B, a known vocabulary

`added` over all sheets, against the smallest value of three texts in a language, poured word by word into the same pages: Pliny's *Natural History*, *Macer floridus*, Dante's *Commedia* (files and cleaning of [study 163](../2026-12-22-regles-des-scribes/METHODS.md) and [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md); the Timm and Schinner sample and our copying program come from study 163, the Naibbe text from `voynich_20261028/controls/generated/`). In these texts the letters `p t k f` also raise the flag, so that the test is the same.

- **No** if `added` + 2 s is under half of that value, **yes** if `added` − 2 s is above it, **undecided** otherwise, or if ZL and IT differ. s = standard deviation over the 100 books without copies.

## Test C, the recipe that makes up its words

Same gestures and same seven numbers as study 176. Habits, frequency of first signs and small signs of the margin are learned on **other sheets** than those being written. The first sign of a word is drawn as in study 176, then the hand goes on. A tall sign put in front of a paragraph sets the flag. Two controls: a hand that keeps one sign instead of two; and whole words taken at random from those other sheets.

- **Rules**, scored as in study 176 (rule 10 is not redone: it depends on the first sign only). Hands 1 and 2: learned on study sheets, closed sheets written. Hand 3: sheets in two halves, each written with the other. **Yes** if no hand loses more than one rule against the borrowed words, **no** if one loses three or more, **undecided** otherwise. 100 books, 30 for each control, ZL only.
- **Vocabulary**, all readable words. Three disjoint sets of sheets: learned, judged, and *elsewhere*. Five counts: different words; share of them written once; share of the text made of words that exist elsewhere; the same among different words; weight of the ten most frequent. Hands 1 and 2: closed sheets in two halves, judged in turn, the other being *elsewhere*. Hand 3, and the trials: quarters, twelve ways. A count is *similar* if recipe / manuscript is between 0.85 and 1.15. **Yes** from 12 of 15, **no** up to 7, **undecided** between.

## Test D, the echo

Pairs of ordinary words of three signs or more, in the same line or up to two lines apart, same page: identical, or one sign added, removed or replaced. Compared with 200 draws of the scissors. **Yes** if at most 5 % of the draws give as many, for both kinds of pairs and in both transcriptions. **No** otherwise.

## Trials on the study sheets

`added` by page / over all, and the answers of tests A and B on texts whose making is known, ZL:

| Text | Pages of hand 1 | A | B | Pages of hand 2 | A | B |
|---|---:|---|---|---:|---|---|
| **Manuscript, study sheets** | 0.0 / 0.5 | **no** | **no** | −0.2 / 4.6 | **no** | **no** |
| Books made by the hand | 0.1 / 0.1 |  |  | 0.0 / −0.1 |  |  |
| The same, 10 % of words copied | 3.1 / 4.0 |  |  | 3.2 / 4.1 |  |  |
| Pliny, Latin prose | 4.0 / 26.0 | yes | yes | 10.3 / 30.4 | yes | yes |
| The same, two signs for each letter | 3.1 / 24.7 | undecided | yes | 6.2 / 27.1 | yes | yes |
| *Macer floridus*, Latin verse | 4.9 / 48.2 | yes | yes | 10.1 / 56.1 | yes | yes |
| Dante, Italian verse | 2.2 / 19.1 | no | yes | 5.5 / 25.1 | yes | yes |
| Latin enciphered with the Naibbe | 2.0 / 3.4 | no | no | 4.8 / 2.8 | yes | no |
| Timm and Schinner's program, copies with changes | −1.2 / 13.9 | no | yes | 1.1 / 14.7 | no | undecided |
| Our copying program (study 79), pages A | 2.5 / 6.8 | undecided | no | 3.6 / 6.8 | undecided | no |
| Our copying program (study 79), pages B | 1.8 / 6.3 | no | no | 3.9 / 7.4 | undecided | no |

With one sign of memory instead of two, the manuscript gives +19 and +25 % over all: one sign is not enough. In hand 2, +4.6 % is more than chance (s = 1.1): its words are slightly more regular than two signs of memory.

Vocabulary, manuscript, recipe, then the two controls (one sign; borrowed words):

| | Hand 1 | Hand 2 |
|---|---|---|
| Different words | 651, **566**, 660, 485 | 475, **424**, 519, 384 |
| Written once, share of them | 0.73, **0.68**, 0.77, 0.55 | 0.66, **0.64**, 0.72, 0.52 |
| Text made of words found elsewhere | 0.59, **0.63**, 0.53, 0.63 | 0.68, **0.69**, 0.60, 0.68 |
| Different words found elsewhere | 0.31, **0.33**, 0.25, 0.36 | 0.36, **0.36**, 0.27, 0.38 |
| Ten most frequent, share of the text | 0.18, **0.20**, 0.18, 0.21 | 0.24, **0.26**, 0.23, 0.25 |

Rules found, of 10: 8 and 9 for the recipe and for both controls. Rule 11 is too weak and hand 1 does not follow rule 9, as in study 176.

Echo, ZL: identical pairs 356 for 279 expected and 776 for 605; one sign apart, 1,155 for 1,020 and 2,394 for 2,059. Exact copies of a word at most two lines away, 5 per hundred, raise identical pairs by 24 and 19 % and leave the others at 0.96 and 0.99.

**Also tried on the study sheets, not used.** A hand that sometimes repeats the sign it last wrote in the same state, within two lines: with probability 0.2, identical pairs rise by 34 and 37 %, pairs one sign apart only by 5 and 7 %. Scissors restricted to blocks of three lines leave little echo (identical 1.09 and 1.02, one sign apart 1.05 and 1.03): the habits themselves drift down the page.

## What was already seen

All these sheets served other questions. Studies [79](../2026-12-19-fabrication/RAPPORT.md), 80 and [82](../2026-12-30-formes-uniques/RAPPORT.md) measured vocabulary, rare words and new words on the whole book, closed sheets included, and study 80 chose the two-sign memory there. Study 176 counted identical neighbours on the closed sheets. Not computed before: the scissors, the echo against them, and the recipe that makes up its words, on closed sheets and in hand 3.

Synthetic Voynich text from an order-2 character chain is not new: Christophe Parisel's [2026 preprint](https://arxiv.org/abs/2604.25979) uses one, for another question (seen in search extracts only). We did not find the scissors test applied to the manuscript elsewhere, which does not prove that it is new.

## Limits

- **A sees exact copies only.** A scribe who copies and changes a sign escapes it. The Timm and Schinner sample does this and answers *no* to test A four times out of four. Test B answers *yes* three times and *undecided* once.
- **B does not exclude a cipher.** Latin enciphered with the Naibbe answers *no* to B as well, and sometimes to A. B can only set aside texts in which a word is always written the same way, for three texts tested.
- Habits are learned from the manuscript. They are not explained.
- Other devices could produce the same sequences: a table, a wheel, a list of syllables.
- Hands are Lisa Fagin Davis's attribution, not proven here.

## Checks

The second program reads the transcriptions with its own reader, cuts the words by another method (random exchanges of word ends between two places in the same state, thousands of times), and recounts tests A, B and D for the manuscript, and its vocabulary. Counts must be equal; means must agree within four standard errors. It does not redo the recipe's books, the rules or the known texts. On the study sheets: 54 values, 0 different.

**Rehearsal.** Both programs were run in full on two fake manuscripts whose closed sheets had been rewritten. Words made up by the recipe: A *no*, B *no*, C *yes* and *yes*, D *no*. Pliny with two signs per letter and one word in five copied from the page: A *yes*, B *yes*, vocabulary *no*, D *no*.

## Results

One run, after publication. Closed sheets of hands 1 and 2, all sheets of hand 3. Values ZL / IT.

| | Hand 1 | Hand 2 | Hand 3 |
|---|---:|---:|---:|
| `added` by page, % | −0.30 / −0.23 | 1.01 / 0.85 | −1.47 / −1.48 |
| Books without copies, then with 10 % | −0.09, 2.73 / 0.03, 2.89 | 0.08, 3.96 / 0.07, 4.20 | 0.02, 4.98 / −0.03, 4.98 |
| Books with copies that give as little | 0 / 0 | 0 / 0 | 0 / 0 |
| Books without copies that give as much | 0.69 / 0.72 | 0.02 / 0.10 | 1.00 / 1.00 |
| Copied words per hundred, estimate (at most) | −0.8 (1.5) / −0.9 (0.9) | 2.4 (4.4) / 1.9 (3.9) | −3.0 (−1.6) / −2.9 (−1.4) |
| **Test A** | **no** | **no** | **no** |
| `added` over all, % (s) | −1.09 (0.88) / −1.43 (1.09) | 3.71 (1.12) / 3.54 (1.17) | 4.11 (0.82) / 3.59 (0.89) |
| Half of the lowest language | 9.88 / 9.79 | 13.71 / 13.22 | 18.68 / 17.84 |
| **Test B** | **no** | **no** | **no** |
| With one sign of memory, over all, % | 14.4 / 14.9 | 24.8 / 25.4 | 27.8 / 26.5 |
| Identical pairs, real / expected | 1.19 / 1.25 | 1.18 / 1.21 | 1.20 / 1.21 |
| Pairs one sign apart, real / expected | 1.18 / 1.19 | 1.14 / 1.14 | 1.12 / 1.12 |
| **Test D** (chance 0.005 everywhere) | **yes** | **yes** | **yes** |

Hands 2 and 3 have a small excess over all, 3 to 5 s: their words are slightly more regular than two signs of memory. Hand 3 repeats itself within a page slightly *less* than its habits give. We had feared the opposite.

**Known texts in the same pages**, ZL: `added` by page / over all, answers A and B.

| Text | Pages of hand 1 | Pages of hand 2 | Pages of hand 3 |
|---|---|---|---|
| Pliny, Latin prose | 4.2 / 26.7, yes, yes | 10.8 / 32.3, yes, yes | 11.5 / 39.9, yes, yes |
| The same, two signs for each letter | 2.9 / 24.9, undecided, yes | 6.5 / 29.1, yes, yes | 7.3 / 41.5, yes, yes |
| *Macer floridus*, Latin verse | 4.3 / 47.6, yes, yes | 11.1 / 57.6, yes, yes | 14.2 / 82.6, yes, yes |
| Dante, Italian verse | 2.1 / 19.8, undecided, yes | 5.3 / 27.4, yes, yes | 6.3 / 37.4, yes, yes |
| Latin enciphered with the Naibbe | 2.2 / 4.0, undecided, no | 5.1 / 3.2, undecided, no | 5.0 / 2.5, undecided, no |
| Timm and Schinner's program | −1.6 / 14.1, no, yes | 0.9 / 15.5, no, undecided | 2.2 / 18.0, no, undecided |
| Our copying program (study 79), pages A | 2.2 / 7.9, undecided, no | 3.8 / 8.3, undecided, no | 5.7 / 9.7, undecided, no |
| Our copying program (study 79), pages B | 1.8 / 6.3, no, no | 3.9 / 7.6, undecided, no | 4.2 / 9.8, undecided, no |

Only Latin and Italian were tried as languages. One with short and very regular words might answer *no* to test B, like the manuscript. Jorge Stolfi explored East Asian samples in 2002 (seen in search extracts only).

**Rules**, of 10: 9, 10 and 7 in hands 1, 2 and 3, for the recipe and for both controls. Same failures as in study 176: rule 11 too weak in hand 1 (0.018 for 0.081); in hand 3, rules 5 (0.115 for 0.297) and 9 (0.103 for 0.226) too weak, rule 6 just too strong (0.452 for 0.222). As before, the recipe does not shorten the last word of the line, as hands 2 and 3 do.

**Vocabulary.** Manuscript, recipe, one sign, borrowed words. Bold: recipe outside 0.85–1.15.

| | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| Different words | 1,100; 945; 1,134; 804 | 985; **721**; 911; 627 | 1,231; 1,068; 1,288; 915 |
| Written once, share of them | 0.73; 0.67; 0.75; 0.53 | 0.70; 0.64; 0.71; 0.51 | 0.71; 0.68; 0.75; 0.56 |
| Text made of words found elsewhere | 0.69; 0.71; 0.61; 0.72 | 0.72; 0.77; 0.68; 0.78 | 0.67; 0.69; 0.58; 0.69 |
| Different words found elsewhere | 0.36; 0.36; 0.27; 0.40 | 0.36; 0.39; 0.29; 0.43 | 0.34; 0.33; 0.24; 0.37 |
| Ten most frequent, share of the text | 0.18; 0.19; 0.17; 0.20 | 0.18; **0.25**; 0.22; 0.24 | 0.14; **0.18**; 0.16; 0.17 |

Similar counts, of 15: recipe 12, one sign 11, borrowed words 6. The recipe passes at the exact threshold. Its three misses go the same way: too little variety.

The second program compared 81 values: 0 different.

## Later calculations

Chosen after seeing the answers, in `apres_coup.py`. They try to break the result, then to understand it. They prove nothing.

- **One sheet removed at a time.** No sheet changes A or B, in ZL or IT. With any sheet removed, none of 40 books with 10 % of copies gives as little as the manuscript. The highest `added` over all is −0.3, 4.3 and 5.2 %.
- **Other definitions**, ZL. With `q` kept before `o`, or with all readable words of the line, `added` by page stays between −1.5 and 1.2 % and over all between −1.1 and 4.2 %.
- **Favourite words.** Share of the text due to words more frequent than the habits of their page allow (over 3 standard deviations): manuscript 0.5, 1.8 and 3.2 % in ZL, 0.6, 2.4 and 3.0 % in IT. Same pages, ZL: Pliny 21 to 43 %, Macer 34 to 59 %, Dante 6 to 25 %, Naibbe 6 to 15 %, Timm and Schinner 7 to 11 %, our copying program 2 to 5 %. `ol`, `oty` and `ody` tend to be rarer than the hand gives; in hands 2 and 3, `odaiin`, `lchedy` and `cheol` are more frequent.
- **Where the echo comes from.** With habits taken from three lines instead of the page, identical pairs fall from 1.17, 1.19, 1.19 to 1.07, 1.05, 0.98 (IT: 1.24, 1.22, 1.23 to 1.08, 1.06, 0.99), pairs one sign apart from 1.17, 1.15, 1.11 to 1.05, 1.03, 1.01 (IT: 1.19, 1.14, 1.13 to 1.04, 1.03, 1.01). Such short blocks also see less. In books where 5 % of the words are copied from at most two lines away, 43 or 44 % of the trace remains for exact copies, 40 to 71 % for copies with one sign changed. In the manuscript 20 to 41 % remains in hands 1 and 2, nothing or almost nothing in hand 3. Habits that change along the page thus explain most of the echo. Some copying remains possible in hands 1 and 2.
- **Word length.** The hand makes words of too uneven length. Words of nine signs or more: 9, 9 and 41 in the manuscript, 20, 37 and 115 after the scissors (IT: 8, 10 and 41, for 20, 39 and 120). Words of one to three signs: 4 to 9 % fewer in the manuscript. None of 30 draws is as narrow as the real text, in any of the six sets. The narrow distribution of word lengths was described by [Jorge Stolfi in 2000](https://www.ic.unicamp.br/stolfi/voynich/00-12-21-word-length-distr/) (seen in search extracts only).
- **A word-for-word code**: each word of Pliny, Macer or Dante gets its own made-up word, always the same. When codes are given in order of arrival, `added` over all can be as low as in the manuscript (Pliny: −1.9, 1.4 and 8.3 %). Test B does not see it. But 15 to 58 % of its text is due to words repeated too often, and pairs one sign apart are *rarer* than expected (0.30 to 0.78), the opposite of the manuscript.
- **Habits of the same sheet**, ordinary words. Different words, manuscript → books: 856 → 772, 901 → 853, 1,599 → 1,581. A good part of the missing variety comes from learning on other sheets.
- **How much the hand must know.** 904, 878 and 1,155 different passages from a state to a sign. 235, 192 and 196 of them make nine passages out of ten.
- **The page shown in the report**, f37v: 72 of the 89 invented words exist elsewhere in the manuscript, 70 of the 89 real ones.

## Commands

Python 3.9 or later, standard library only.

```sh
python3 -B research/2026-12-25-mots-inventes/inventer.py --essais
python3 -B research/2026-12-25-mots-inventes/recompte.py --essais
python3 -B research/2026-12-25-mots-inventes/inventer.py
python3 -B research/2026-12-25-mots-inventes/recompte.py
python3 -B research/2026-12-25-mots-inventes/inventer.py --page f37v
python3 -B research/2026-12-25-mots-inventes/apres_coup.py
```
