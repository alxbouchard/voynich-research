# Exceptions et précisions pour la page des règles

25 décembre 2026. Note de complément, sans numéro d’étude. **Aucun mot traduit.** `sh`, `q` ou `k` sont des noms de signes, pas des sons.

La page [Les règles des scribes](../../docs/REGLES_DES_SCRIBES.md) en disait parfois trop, ou pas assez. Les messages reçus dans ce dépôt nous ont fait voir des exceptions. Cette note les recompte, avec un [programme](precisions.py) que chacun peut relancer.

**Réponse.** Aucune règle ne gagne ni ne perd de preuve. Plusieurs deviennent plus précises. Tout est compté après coup, sur des pages déjà connues : ce sont des indices, pas des épreuves.

## Ce que nous avons compté

Les nombres vont du scribe 1 au scribe 3, dans la transcription ZL. L’autre transcription, IT, dit la même chose, sauf mention contraire. Les marges d’erreur sont dans la [méthode](#numbers).

- **Le début d’un mot oriente aussi le suivant** (règle 2). Prenons deux mots de la même page qui ne diffèrent que par leur premier signe, comme `shey` et `chey`. Après celui en `sh`, le mot suivant commence par `q` 17, 51 et 47 fois sur 100. Après celui en `ch`, c’est 8, 38 et 30 fois. L’écart reste entre mots de la même partie de la ligne.
- **`k` ou `t` revient par-dessus un mot** (règle 3). Prenons deux mots séparés par un mot sans grande lettre. Ils portent la même, `k` ou `t`, 5 à 6 points plus souvent que si l’on mélangeait ces deux lettres dans la page. L’accord ne se limite donc pas à deux mots côte à côte. Chez le scribe 3, la marge d’erreur touche presque zéro dans ZL.
- **La place compte tout le long de la ligne** (entre les règles 4 et 5). Du premier au dernier cinquième de la ligne, `sh` recule devant `ch` : de 34 à 20 %, de 53 à 37 %, de 39 à 15 %. Et `t` avance devant `k` : de 25 à 42 %, de 30 à 37 %, de 22 à 37 %. À feuille et à mot égaux, c’est net chez les scribes 2 et 3. Chez le 1, le sens est le même, mais ce n’est pas certain.
- **Au bout de la ligne, `m` et `g` ne sont pas seuls à changer** (règle 5). Les mots qui contiennent un `e` y sont deux fois trop rares : 476, pour 1 085 attendus d’après l’intérieur des lignes. Ceux en `ey` le sont quatre fois trop : 77 pour 322. En fin de paragraphe, il en manque peu : 205 pour 219, et 53 pour 65. À l’inverse, les mots en `ly` ou `ry` sont près de sept fois trop nombreux au bout des lignes, 196 pour 29. Ils le sont aussi en fin de paragraphe, 33 pour 4 ou 5.
- **La grande lettre du paragraphe n’était pas mise à l’aveugle** (règle 7). Un mot ordinaire porte une grande lettre environ une fois sur deux, et presque jamais deux. Ajoutée devant un mot pris au hasard, elle en rencontrerait donc souvent une autre : 44, 50 et 52 fois sur 100. Mise à la place de son premier signe : 30, 45 et 47 fois. Dans les vrais mots d’ouverture, c’est 9, 15 et 11.
- **Une page commence presque toujours par une grande lettre** (à côté de la règle 7). C’est le cas de 178 pages sur 202. Si un texte suivi passait d’une page à l’autre, on en attendrait 36. Dans le dernier cahier, qui n’a pas de grands dessins, c’est 22 pages sur 23, pour 6 attendues. Donc presque chaque page commence un paragraphe, ou bien le haut de la page appelle ces lettres.
- **La règle 9 tient sans le bas des pages.** Là, un paragraphe s’arrête peut-être seulement parce que la page finit. Sans ces fins, `m` ou `g` ferme 5 % des paragraphes du scribe 2, contre 16 % de ses autres lignes, et 8 % contre 30 % chez le 3.
- **Deux chiffres de la page dépendent de la façon de compter.** Dans les pages B, un mot revient au même rang de la ligne suivante 1,7 fois plus que par hasard pour les cinq premiers mots, et 1,5 fois sur toute la ligne. Le même mot vient deux fois de suite 269 fois : autant que si l’on mélangeait chaque ligne (268), plus que si l’on mélangeait la page (212).

**Et le procédé de copie ?** Celui qui imite le mieux le manuscrit ([étude 79](../2026-12-19-fabrication/RAPPORT.md)) ne montre ni le lien entre `sh` et `q`, ni le `k` ou le `t` repris par-dessus un mot, ni le glissement le long de la ligne. On ne les lui avait pas demandés. Il ajoute sa grande lettre d’ouverture à l’aveugle, et notre compte le voit : une autre la suit dans 51 et 57 % de ses mots d’ouverture.

## Ce que cela ne montre pas

- **La raison.** Une langue, un code ou une habitude de la main pourraient donner ces écarts. Nous ne les avons pas comptés dans de vrais livres.
- **D’où part le glissement.** Le scribe suivait-il la distance depuis le début de la ligne, ou jusqu’au bout ? Nous n’avons pas regardé. Cette question attend un protocole publié d’avance.
- **Deux preuves.** ZL et IT recopient le même manuscrit.

## Method

[Program](precisions.py) · [Results](PRECISIONS.json). Standard library only, no network, about ten seconds:

```sh
python3 -B research/2026-12-25-precisions-des-regles/precisions.py --verifier
```

**Status.** A post-hoc recount of known pages, made to correct a page of this repository. It is not a test, and nothing here was announced beforehand.

**Text.** Transcriptions ZL and IT, read with the program of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): paragraph text, hands 1 to 3 of Lisa Fagin Davis, first reading where two are offered. Words with an unreadable sign are left out. *Tall letters* are `p t k f` and their crossed forms `cph cth ckh cfh`. An *ordinary* line does not open a paragraph.

**Margins.** 95 %, by redrawing whole folded sheets 1,000 times.

- **`q` next.** First two rows of the tables: every word of two signs or more and the next one, with a sure space, by the last and first signs of the word.
- **After `sh`, after `ch`.** A word and the next, with a sure space, neither at an edge of the line. The two words in `sh` and `ch` share the page and all other signs. Each such group weighs *nm* / (*n* + *m*). A second version groups by folded sheet and third of the line.
- **Over a word.** Ordinary lines. Both words have one tall letter, `k` or `t`, and differ otherwise. The word between has none. Chance is exact: `k` and `t` are shuffled between words of the same page, place (first, second, last, or quarter of the line) and kind (opened by `q` or not, crossed or not). This is a link within pages. According to pbaylies ([issue 24](https://github.com/alxbouchard/voynich-research/issues/24)), Bystroushaak found such a link within pages too, and could not establish it from page to page.
- **Along the line.** Ordinary lines of six words or more without a drawing, edge words left out. The slope is a least-squares line with one level for each group of words that share the sheet and all other signs.
- **Last words.** Lines of four words or more, not stopped by a drawing. Expected numbers come from the inner words of the same page.
- **Opening words.** Expected shares come from the inner words of ordinary lines: the share with a tall letter (added blindly), and with one after the first sign (put blindly in place of the first sign).
- **Top of the page.** Pages of four lines or more, all hands. Expected: the share of the other lines of the page that open with a tall letter.
- **Same word again.** Twice in a row: words shuffled within the line, then within the page. At the same rank of the next line: B pages, words shuffled within the page.
- **Copying program.** Version 4 of [study 79](../2026-12-19-fabrication/RAPPORT.md) as called in study 163, six texts for each of the two groups of pages, A and B.

### Numbers

Hands 1, 2 and 3, with their margins. Points are differences out of 100.

**ZL**

| | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| `q` after a word in `y` that opens with `sh`, `ch`, another sign, % | 24, 12, 16 | 48, 31, 32 | 44, 31, 31 |
| … after a word with another ending, % | 15, 6, 7 | 26, 8, 7 | 29, 11, 8 |
| `q` after `sh`, after `ch`, % | 17, 8 | 51, 38 | 47, 30 |
| … difference, same page | +9 (4 to 16) | +13 (7 to 18) | +17 (12 to 25) |
| … difference, same sheet and third of the line | +7 (2 to 14) | +10 (5 to 14) | +14 (10 to 22) |
| `k` or `t` again over a word, points above chance | +6.1 (3.4 to 8.8) | +6.4 (4.4 to 8.5) | +5.4 (0.0 to 10.2) |
| `sh` against `ch`, first to last fifth, % | 34 to 20 | 53 to 37 | 39 to 15 |
| … slope, same sheet and word | −16 (−28 to 4) | −27 (−36 to −15) | −21 (−28 to −16) |
| `t` against `k`, first to last fifth, % | 25 to 42 | 30 to 37 | 22 to 37 |
| … slope, same sheet and word | +9 (−13 to 25) | +8 (1 to 15) | +14 (9 to 21) |
| Second tall letter in opening words, % | 9 | 15 | 11 |
| … expected if added blindly, if put blindly in place, % | 44, 30 | 50, 45 | 52, 47 |
| Ordinary words with two tall letters, % | 0.52 | 0.46 | 0.37 |
| Last words with an `e`, lines that go on | 124 for 262, ×0.47 (0.37 to 0.57) | 196 for 417, ×0.47 (0.41 to 0.54) | 156 for 407, ×0.38 (0.34 to 0.42) |
| Last words with an `e`, paragraph ends | 32 for 37, ×0.85 (0.59 to 1.18) | 58 for 56, ×1.04 (0.81 to 1.21) | 115 for 126, ×0.91 (0.76 to 1.11) |
| Last words in `ey`, lines that go on | 21 for 100, ×0.21 (0.08 to 0.34) | 35 for 101, ×0.34 (0.22 to 0.52) | 21 for 121, ×0.17 (0.10 to 0.23) |
| Last words in `ey`, paragraph ends | 11 for 14, ×0.76 (0.44 to 1.22) | 19 for 14, ×1.35 (0.91 to 2.00) | 23 for 36, ×0.63 (0.39 to 1.05) |
| Last words in `ly`, `ry`, lines that go on | 41 for 12, ×3.45 (2.38 to 4.73) | 97 for 8, ×12.56 (7.24 to 17.71) | 58 for 10, ×5.89 (2.57 to 19.21) |
| Last words in `ly`, `ry`, paragraph ends | 8 for 2, ×5.01 (2.10 to 9.93) | 3 for 1, ×2.76 (0.00 to 7.49) | 22 for 2, ×12.39 (5.34 to 22.04) |
| `m`, `g`: lines that go on | 161 of 1188, 13.6 % | 146 of 939, 15.5 % | 276 of 907, 30.4 % |
| `m`, `g`: paragraph ends inside the page | 14 of 105, 13.3 % | 5 of 102, 4.9 % | 20 of 265, 7.5 % |
| `m`, `g`: paragraph ends at the bottom | 13 of 99, 13.1 % | 4 of 37, 10.8 % | 3 of 29, 10.3 % |

**IT**

| | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|
| `q` after a word in `y` that opens with `sh`, `ch`, another sign, % | 23, 12, 16 | 47, 31, 31 | 43, 31, 31 |
| … after a word with another ending, % | 14, 6, 7 | 24, 8, 6 | 28, 10, 7 |
| `q` after `sh`, after `ch`, % | 15, 6 | 49, 36 | 44, 29 |
| … difference, same page | +9 (4 to 15) | +13 (7 to 17) | +15 (11 to 21) |
| … difference, same sheet and third of the line | +8 (3 to 14) | +11 (5 to 14) | +13 (10 to 21) |
| `k` or `t` again over a word, points above chance | +5.3 (2.4 to 8.1) | +6.4 (3.8 to 8.9) | +5.8 (1.5 to 10.1) |
| `sh` against `ch`, first to last fifth, % | 35 to 20 | 55 to 38 | 41 to 16 |
| … slope, same sheet and word | −15 (−24 to −5) | −27 (−35 to −18) | −22 (−27 to −16) |
| `t` against `k`, first to last fifth, % | 30 to 44 | 31 to 37 | 24 to 39 |
| … slope, same sheet and word | +16 (−3 to 35) | +10 (3 to 18) | +16 (11 to 21) |
| Second tall letter in opening words, % | 11 | 13 | 11 |
| … expected if added blindly, if put blindly in place, % | 45, 31 | 51, 46 | 54, 49 |
| Ordinary words with two tall letters, % | 0.65 | 0.52 | 0.35 |
| Last words with an `e`, lines that go on | 116 for 270, ×0.43 (0.34 to 0.51) | 189 for 425, ×0.45 (0.39 to 0.50) | 155 for 418, ×0.37 (0.32 to 0.41) |
| Last words with an `e`, paragraph ends | 33 for 42, ×0.79 (0.58 to 1.00) | 60 for 62, ×0.97 (0.80 to 1.13) | 114 for 133, ×0.86 (0.70 to 1.06) |
| Last words in `ey`, lines that go on | 18 for 102, ×0.18 (0.07 to 0.28) | 34 for 102, ×0.33 (0.23 to 0.48) | 20 for 123, ×0.16 (0.10 to 0.21) |
| Last words in `ey`, paragraph ends | 11 for 16, ×0.68 (0.40 to 1.09) | 19 for 15, ×1.24 (0.82 to 1.93) | 26 for 38, ×0.68 (0.43 to 1.13) |
| Last words in `ly`, `ry`, lines that go on | 44 for 13, ×3.50 (2.36 to 4.77) | 103 for 8, ×12.14 (7.36 to 17.24) | 66 for 11, ×6.12 (2.69 to 18.57) |
| Last words in `ly`, `ry`, paragraph ends | 8 for 2, ×4.54 (2.31 to 7.55) | 5 for 1, ×4.01 (0.91 to 9.50) | 21 for 2, ×9.73 (3.89 to 17.57) |
| `m`, `g`: lines that go on | 159 of 1188, 13.4 % | 150 of 940, 16.0 % | 275 of 907, 30.3 % |
| `m`, `g`: paragraph ends inside the page | 16 of 114, 14.0 % | 4 of 106, 3.8 % | 25 of 272, 9.2 % |
| `m`, `g`: paragraph ends at the bottom | 14 of 107, 13.1 % | 5 of 43, 11.6 % | 4 of 32, 12.5 % |

**All hands together**

| Seen, for expected | ZL | IT |
|---|---|---|
| Pages opened by a tall letter | 178 of 202, for 36 | 189 of 202, for 37 |
| … last quire | 22 of 23, for 6 | 23 of 23, for 6 |
| Same word at the same rank, first five words, B pages | 132 for 77 | 132 for 78 |
| … whole line | 203 for 134 | 193 for 133 |
| Same word twice in a row, line shuffled, page shuffled | 269 for 268, 212 | 277 for 260, 210 |

**Copying program**

| | Pages A | Pages B |
|---|---|---|
| `q` after `sh`, after `ch`, % | 12, 10 | 26, 26 |
| … difference, same page | +1 (−4 to 5) | +1 (−2 to 3) |
| … difference, same sheet and third of the line | +1 (−1 to 3) | 0 (−2 to 1) |
| `k` or `t` again over a word, points above chance | +0.5 (−1.2 to 2.0) | +0.5 (−0.5 to 1.5) |
| `sh` against `ch`, first to last fifth, % | 32 to 33 | 41 to 38 |
| … slope, same sheet and word | +2 (−4 to 7) | −2 (−5 to 1) |
| `t` against `k`, first to last fifth, % | 44 to 42 | 37 to 37 |
| … slope, same sheet and word | −1 (−4 to 2) | +1 (−2 to 2) |
| Second tall letter in opening words, % | 51 | 57 |
| … expected if added blindly, if put blindly in place, % | 54, 38 | 55, 46 |
| Ordinary words with two tall letters, % | 3.34 | 2.58 |

**Checks.** A second program, written separately with another reader and other formulas, recounted the 584 numbers drawn from the manuscript, margins excepted. Its first run found four differences, all from one mistake in the program above: the last line of hand 2 on f115r had been taken for the bottom of the page. This is corrected, and no difference is left. The margins and the copying program were not recounted. The second program is not kept here.

**What changed on the way.** Our first notes said that the drift along the line held for all three hands. Compared within the same sheet, it is no longer certain for hand 1, and the page says so.

### Earlier work

None of these habits is claimed as new.

- `sh` before `q`: Patrick Feaster, [2020](https://griffonagedotcom.wordpress.com/2020/08/24/ruminations-on-the-voynich-manuscript/). Drift along the line: Patrick Feaster, [2021](https://griffonagedotcom.wordpress.com/2021/08/18/rightward-and-downward-in-the-voynich-manuscript/) and [2022](https://ceur-ws.org/Vol-3313/paper12.pdf). We could read search extracts only, not the pages themselves.
- `k` or `t` from word to word: [Voynich Ninja, thread 3942](https://www.voynich.ninja/archive/index.php/thread-3942-2.html), JohnnyToxic6986 ([issue 12](https://github.com/alxbouchard/voynich-research/issues/12)), pbaylies reporting Bystroushaak ([issue 24](https://github.com/alxbouchard/voynich-research/issues/24)), cicada3301_kig ([issue 61](https://github.com/alxbouchard/voynich-research/issues/61)).
- A tall letter set before an ordinary word: John Grove. Words with two tall letters are rare: Jorge Stolfi, [word grammar, 2000](https://www.ic.unicamp.br/stolfi/voynich/00-06-07-word-grammar/). Search extracts only.
- Words in `ly` and `ry` at line ends: Voynich Ninja, threads [3195](https://www.voynich.ninja/thread-3195.html) and [3961](https://www.voynich.ninja/thread-3961.html), search extracts only.
- `m` and `g` at paragraph ends: aregt counted 12.4 and 8.9 points less than at other line ends, on two groups of B pages ([issue 30](https://github.com/alxbouchard/voynich-research/issues/30#issuecomment-7883147935)). We have not checked that count.
