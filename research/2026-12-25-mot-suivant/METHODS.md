# Methods · Going to the next line, did the scribe already hold the next word?

**Published before the answer was computed.** [Report, in French](RAPPORT.md) · [Results](RESULTAT.json) · [Protocol, in French](PROTOCOLE.md) · [Program](suivant.py) · [Second program](recompte.py) · [Trials](ESSAIS.json) · [Medieval registers, for comparison](registres.py) and [their output](REGISTRES.json)

**Result.** *Undecided* (*indécis*): link 0.017, margin −0.028 to 0.067. Apart from this line, the links above and [Results](#results), this page is the one published in commit `e3652120`.

## Idea

In a running text, a line ends when the next word no longer fits. Long words fail to fit more often, and they leave larger blanks. So the blank at the end of a line says a little about the first word of the next line. If each line was made for itself, or if words were chosen as the scribe went along, the blank says less about it.

## What was seen before publication

- The blanks at the line ends, alone, and the widths of the first words, alone, both by place in the paragraph.
- The link between a blank and the first word of the same line, of lines one to three places higher, and of lines two to four places lower.
- Everything in the registers.
- One earlier look at real successions. On 18 December 2026, [a comment on issue 17](https://github.com/alxbouchard/voynich-research/issues/17#issuecomment-7855630646) checked, for hand 3 in the last quire, whether one straight margin per page leaves too little room for the next word. It does for all 232 successions kept, with a tolerance so wide that the author calls the test too permissive. Two pairs of f112r are quoted there. The same comment prepared the question asked here, found that it would be answered only 54 times in 100 on those lines, and left it closed.
- The mean link of a first version of the fabricated books described below. That version left the true next word out of each draw, so this mean leaned away from the true link, by about 7 % of it. The second programmer noticed it before the answer was computed. The mean, 0.000, points to a weak link, between about −0.03 and 0.06. The same defect was in two exploratory programs run before the limit was fixed; their outputs (mean links of −0.003 and 0.000) had been displayed to us, and we had not noticed what they said. The limit can be found again from the registers alone (below). Question, limit and expectation were kept; the wording of *no* was narrowed later, after a review. The draw was corrected and the books were made again.

**Not computed**, neither here nor in any earlier study we found in this repository: the link between the blank at the end of a line and the first word of the next line. `suivant.py` and the exploratory programs stop if they are asked for it before the trial proper. To count the usable lines, all words are given the same width.

## Lines and positions

- **Text.** Transcription ZL, read with `regles.py`, the reader of [study 163](../2026-12-22-regles-des-scribes/METHODS.md): paragraph text (`P0`), hands 1, 2 and 3 of Lisa Fagin Davis, first reading of `[a:b]`. Braces and apostrophes are removed first; a sign is then one of `cth ckh cph cfh ch sh` or a single EVA letter, so `c'h` is the sign `ch`. A line *continues* when another line of the same paragraph follows it.
- **Map.** The place of each word comes from the [map by Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) (CC BY 4.0), in pixels of the Yale photographs, read as in [study 165](../2026-12-23-place-a-droite/METHODS.md). It does not divide words at doubtful spaces (`,`), so the pieces are joined first. The key is `page.line.wN`. A word is *placed* when the map has it and its letters `a` to `z` are those of ZL. `ink` gives left, top, right and bottom.
- **Page.** If the words of a line lie on several photographs (f101v only), its height, its end and its first word are read on the photograph of its last placed word. The widths of the signs, below, use all its placed words, each with the scale of its own photograph. A page is a page of the transcription on one photograph. Its lines are those of hands 1 to 3 with at least one placed word, in the order of their numbers.
- **Height and end of a line.** The height is the mean of `(top + bottom) / 2` over its last three placed words, or over those it has. The *end* is the right side of its last word, if this word is placed.
- A line is *followed* when it continues and the next line of the page has the next number and the same hand.

## Natural width of a word

The first word of a line is measured by its signs, not by its ink. Its ink depends on the scale of the photograph and on how tightly it was written.

1. For each hand, take the placed words inside the lines: neither the first nor the last two, and no unreadable sign. Keep the signs seen at least 15 times in these words, and the words made only of such signs.
2. The width of a word is modelled as `scale of its page × (sum of the widths of its signs + a constant)`, one width per sign and one constant for each hand. Least squares, three rounds: all words, then without those off by 60 pixels or more; then the scale of each page is the sum of its measured widths over the sum of its natural widths, all words of step 1 included. Scales start at 1.
3. The **mean word** of a page is the mean measured width of these inner words (13 at least), and their mean natural width is used in the same way. On f115r, the only page written by two hands, each hand has its own scale, and both means are taken over the two hands together.
4. The natural width of a first word is its own sum plus the constant, divided by the mean natural width of its page. It is unknown if a sign is unreadable or was not kept. All widths below are in mean words.

## The blank

For a followed line of at least four words, whose end is known and whose next line opens with a word of known width:

1. Take the other continuing lines of the page whose end is known, without this line and without the next one. Keep the six nearest in height.
2. Drop those that end more than half a mean word away from the median of their ends. At least two must remain. The mean of their ends is the **edge**.
3. The blank is the edge minus the end of the line, in mean words. Below −0.5 or above 2 the line is dropped: either the edge is not where we think, or something else stopped the line. The rest is brought between 0 and 0.5: of the lines read, 960 have a blank of 0, since the edge is a mean and about half of the lines reach it, and 137 have a blank of 0.5. The registers below are treated in the same way.

This leaves 1,963 lines on 170 pages and 47 sheets (a sheet written by two hands counts twice):

| Hand | Lines that continue | Read | End not on the map | Edge unknown, passed or too far | Too short, or next word unknown |
|---|---:|---:|---:|---:|---:|
| 1 | 1,189 | 584 | 215 | 335 | 55 |
| 2 | 937 | 543 | 294 | 84 | 16 |
| 3 | 909 | 836 | 49 | 11 | 13 |

## The link

Within each page, take the blanks and the widths of the next first words, each minus its mean over the lines read on that page. The **link** is the correlation of these two sets of differences over all pages: 0 if the blank says nothing of the next word, above 0 if long words follow large blanks.

**Margin.** 10,000 times, the units (folded sheet and hand of the first line of the page) are drawn at random with replacement, as many as there are among the lines used. The page means are not computed again. The margin runs from the 2.5th to the 97.5th percentile.

## Decision

| Answer | Condition |
|---|---|
| *Yes* (*oui*) | the whole margin is above 0 |
| *No, even the reverse* (*non, et même l'inverse*) | the whole margin is below 0 |
| *No* (*non*) | the whole margin is below 0.055 |
| *Undecided* (*indécis*) | otherwise |

The first condition that holds is the answer. It is given for the three hands together, from ZL alone: the map follows its word division. ZL sees a doubtful space inside 9 first words in 100, and IT cuts 5.5 in 100 at that place.

## Medieval registers

`registres.py` applies the same measure to texts that were copied or composed as running text:

- **17 cartularies**, books where charters were copied, 12th to 14th century: the [HOME-Alcar corpus](https://zenodo.org/records/5600884) of Dominique Stutzmann, Paul Chaffenet and Sergio Torres Aguilar (CC BY 4.0), `Database.zip`, md5 `ae7cdbb52bdcbb3df08e890787aa249b`.
- **Six scribes of Nuremberg**, 15th century, drafts of letters, read as in [study 169](../2026-12-25-scribes-de-nuremberg/METHODS.md), books 2 to 5.

Neither archive is copied here. They give the place of the lines, not of the words. So:

- **Lines.** In the cartularies, a line runs from the first to the last point of its baseline, its height is the mean height of these points, and a page is one text region of one image. In Nuremberg, a page is one letter on one image. Lines are taken in the order of their heights. Pages of fewer than six lines serve only to measure the letters.
- **Words.** A word is a run of letters or figures, with inner apostrophes; the mark `¬` shows a word cut at the line end and is not a letter. A letter seen fewer than 60 times in the register shares one common width with the other rare ones.
- **Natural widths.** The width of a line is modelled as `scale of its page × (sum of the widths of its letters + number of spaces × width of a space)`. Least squares, four rounds, each width being held towards 1 with a weight of 9 times the squared mean scale. A page of fewer than five lines takes the common scale. The mean word of a page is the mean over its lines of the mean width of their words. The first word of a line gets the sum of its letters.
- **Lines used.** A line can give the edge if it is at least 0.8 times as wide as the median line of its page. A line is followed if, moreover, the next one comes later in the edition, lies between 0.5 and 1.6 times the usual distance below, and is at least 0.3 times as wide as the median line. The rest is as above. Margins: 2,000 draws of images (cartularies) or of letters on an image (Nuremberg).

**As if they were the Voynich.** The first words of the Voynich vary less in width than those of the registers, which weakens the link. For each of the 18 registers with at least 2,200 lines, 200 books of 1,963 lines or a little more are drawn: images at random with replacement, and in each image each line is kept with a chance that gives the first words the widths they have in the Voynich (14 equal classes; words outside its range are left out). Each book gets the margin of 400 draws and an answer.

| 18 registers | Link as it is | Link as if the Voynich | *yes* | undecided | *no* |
|---|---:|---:|---:|---:|---:|
| Mean | 0.086 | 0.065 | 70 % | 25 % | 4.5 % |
| Weakest to strongest | 0.050 to 0.123 | 0.032 to 0.104 | | | |

The five smaller registers have 661 to 1,784 usable lines, too few for this. Their links as they are: 0.155, 0.105, 0.033, 0.019 and −0.050. With all 23, a wrong *no* would come about 10 times in 100 (a rough count by the reviewer, not in the program).

**The limit 0.055** comes from this table. It is the largest step of 0.005 at which a register is wrongly given *no* less than 5 times in 100 on average.

On average over these registers, and against the mean of its page, the next first word is narrower by 0.02 mean word after a blank of less than 0.1 mean word, wider by 0.05 after a blank of 0.1 to 0.3, and wider by 0.09 after a larger one. For the other lines (−1, 0, +2, +3) their links lie between −0.043 and 0.032.

**Words cut at the line end.** In the cartularies, 9 to 39 % of the lines end inside a word. A cut word leaves a small blank and a short piece below, which makes part of the link. Without these lines, the mean link falls from 0.065 to 0.040 and a wrong *no* would come 22 times in 100 (27 in the 15 cartularies alone). We do not use this figure for the limit: the lines left out are the very ones where the next word did not fit, and no scribe wrote the rest alone. The three large registers of Nuremberg, whose scribes cut a word on 4 lines in 100 at most, have strong links (0.085 to 0.104, *yes* 94 % of the time). We do not know whether the scribes of the Voynich cut words. If they did and hid it well, a *no* is less sure.

## Trials with a known answer

**Fabricated books.** Each blank stays in its place. The next first word is drawn from all the first words of the same page, first lines of paragraphs excluded. The true one is among them, and nothing marks it: leaving it out would give the answer away (see *What was seen*). The chance of a word grows as `exp(v × standardized blank × standardized width)`. 1,000 books for each v, 400 draws each. The books *drawn* take a link at random between −0.03 and 0.06, the range left open by the leak; three rows give a link of 0.10 to one hand and none to the others:

| Link set | Link found, mean | *yes* | undecided | *no* | *no, even the reverse* |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.001 | 2.6 | 36.1 | 58.1 | 3.2 |
| 0.02 | 0.019 | 14 | 53.9 | 31.6 | 0.5 |
| 0.04 | 0.039 | 39.1 | 51.5 | 9.4 | 0 |
| 0.065 | 0.061 | 72.2 | 26.2 | 1.6 | 0 |
| 0.09 | 0.086 | 94 | 5.9 | 0.1 | 0 |
| 0.1 in hand 1 | 0.033 | 30.1 | 58.3 | 11.6 | 0 |
| 0.1 in hand 2 | 0.033 | 24.1 | 64.1 | 11.8 | 0 |
| 0.1 in hand 3 | 0.031 | 21.3 | 62.2 | 16.5 | 0 |
| drawn between −0.03 and 0.06 | 0.016 | 20.8 | 37.7 | 37.4 | 4.1 |

So six or seven chances in ten of a right and clear answer, if there is no link or an ordinary one.

**Other lines of the Voynich.** The blank against the first word of another line, counted in the order of the page, across paragraphs. Little link is expected. Some of these words open a paragraph and are wider (1.32 mean words, against 1.13), which the real question never meets:

| Line | −3 | −2 | −1 | same | +2 | +3 | +4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Link | −0.004 | 0.003 | 0.042 | −0.013 | −0.019 | 0.016 | −0.013 |

All seven margins contain 0. The highest is −0.016 to 0.089, for the line above.

**Place in the paragraph.** First lines of paragraphs leave smaller blanks (0.089, against 0.118 in the middle), and the word that follows them is a little narrower. These means alone would make a link of 0.003: their covariance over the lines read, divided by the two standard deviations. Here the widths come from all followed lines, against the mean of the first words of the page that do not open a paragraph.

**The programs** were also run on three false manuscripts, where the first words were shuffled inside each page: at random, with long words after large blanks, or the reverse. They answered *no*, *yes* and *no, even the reverse*.

## Published without a decision

None of these can change the answer: the link and its margin

- for each hand;
- with the first word as IT reads and divides it, whenever its width is known, even if that of ZL is not;
- without the opening `d`, `y` or `s` of words of three signs or more (rule 4), since this sign may have been added at the line start;
- with the ink width of the first word on the photograph, whenever this word is placed, over the mean word of the page;
- for lines that do not end in `m` or `g`;
- without the first lines of paragraphs, and without the last lines but one (the next line carries the end mark `<$>`);
- for the other lines, as above;
- without each sheet and hand in turn (2,000 draws): how many give the same answer, and the lowest and highest link.

Also the mean width of the next first word after a small, a middle and a large blank, against the mean of its page.

## Results

Computed after the protocol was online (commit `e3652120`). The second program finds the 113 values compared and the same answer.

| | Lines | Link | Margin |
|---|---:|---:|---:|
| **Three hands** | 1,963 | **0.017** | −0.028 to 0.067, *undecided* |
| Hand 1 | 584 | 0.087 | −0.008 to 0.185 |
| Hand 2 | 543 | 0.009 | −0.065 to 0.074 |
| Hand 3 | 836 | −0.035 | −0.101 to 0.038 |
| First word from IT | 1,971 | 0.017 | −0.030 to 0.066 |
| Without the opening `d`, `y`, `s` | 1,963 | 0.020 | −0.029 to 0.071 |
| Ink width | 1,766 | 0.008 | −0.040 to 0.062 |
| Lines not ending in `m` or `g` | 1,546 | 0.033 | −0.025 to 0.093 |
| Without first lines of paragraphs | 1,510 | 0.015 | −0.042 to 0.075 |
| Without last lines but one | 1,517 | 0.025 | −0.030 to 0.085 |

Without each sheet and hand in turn, the answer is the same 47 times and the link lies between 0.010 and 0.025. After a blank below 0.1, of 0.1 to 0.3, and larger, the next word is −0.002, −0.014 and +0.030 mean word from the mean of its page (registers: −0.02, +0.05, +0.09).

The margin holds both 0 and the mean of the registers, 0.065, the latter barely. We expected *no*. The hands give different values, but their margins overlap. All readable lines of hands 1 to 3 have been used: with this map, the measure stops here.

## Earlier work

- In this repository: [study 91](../2026-12-14-place-du-mot/RAPPORT.md) asked the same question at drawings and could not tell which word was meant to follow. [Study 165](../2026-12-23-place-a-droite/RAPPORT.md) measured the room at line ends for `m` and `g`; it also found that lines end more evenly than the same words would if simply run on. [Study 135](../2026-12-15-place-restante/RAPPORT.md) bounds what shortening at the edge could do to `ee` and `e`. [Issue 17](https://github.com/alxbouchard/voynich-research/issues/17), after a remark of baramdol, compares last words with a line budget.
- Elsewhere, seen only as extracts from a search engine: [Elmar Vogt, 2012](https://voynichthoughts.files.wordpress.com/2012/11/the_voynich_line.pdf), and discussions on Voynich Ninja ([thread 4343](https://voynich.ninja/thread-4343-post-72838.html), [thread 4869](https://voynich.ninja/thread-4869.html), [thread 5021](https://www.voynich.ninja/archive/index.php/thread-5021-8.html)), explain short last words and long first words by the line running out of room. [M. Zattera](https://mzattera.github.io/v4j/011) and [Torsten Timm](https://arxiv.org/pdf/1407.6639) describe the line in other ways. We found nobody who compares the real blank with the real next word.

## Limits

- *No* has several possible causes: lines composed one by one, lines copied one for one from a model, or words chosen as the scribe went along. This test cannot tell them apart. It says that the link is below 0.055, and so below the mean of the registers (0.065), not that there is none. Seven of the 18 registers are below 0.055 too. Three of them would wrongly get *no* 16 to 23 times in 100.
- *No, even the reverse* would mean narrower words after large blanks. None of our explanations announces it.
- *No* could also come from a scribe who held the next word but evened out the lines ([study 165](../2026-12-23-place-a-droite/RAPPORT.md) finds very even lines).
- IT gives another width to the next word in 243 of the 1,963 lines (12.4 %). If its answer differs, this is said beside the answer.
- The [stop rule after study 165](../../docs/PISTES.md) closed the measure of room at line ends with this map. It aimed at `m` and `g` far from the edge, with 95 lines; this question uses 1,963.
- *Yes* would mean that the next word was there before the line ended, in a model or in the head. It would say nothing of its meaning.
- More than a third of the lines that continue cannot be read, more than half of them in hand 1. The map stops before their last word, or the edge cannot be told, often because of a drawing. In the lines that are read, a drawing may still blur the edge in hands 1 and 2. This would weaken the link and favour *no*. Hand 3 writes beside almost no drawing, and its link is given apart.
- The places of the words come from a single map, mostly placed by a program. The registers are measured on baselines, less finely. A less precise measure weakens the link: this favours *yes* for the Voynich, not *no*.
- The registers are not herbals. We found none measured in this way.
- Claude (Anthropic) wrote and checked this study. Other AI assistants reviewed the protocol and wrote the second program. No human has reviewed it.

## Commands

Python 3.9 or later, standard library only, no network. The commands take a few minutes together on four cores. From this folder:

```sh
python3 -B suivant.py --essais                    # trials: ESSAIS.json
python3 -B recompte.py --essais                   # second program
python3 -B registres.py Database.zip labels.zip   # registers: REGISTRES.json; archives described above and in study 169
```

Once this page is published, and only then:

```sh
python3 -B suivant.py                             # RESULTAT.json
python3 -B recompte.py
```
