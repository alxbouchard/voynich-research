# Where does rule 6 apply?

**Fixed before computing, 23 December 2026 UTC.** [Protocol, in French](PROTOCOLE.md) · [Program](dessus.py) · [Second program](recompte.py) · [Calibration](ETALONNAGE.json) · [Rules of the scribes, in French](../../docs/REGLES_DES_SCRIBES.md)

**Result.** Not computed when this note was published.

## Question

Two consecutive lines of a paragraph open with the same sign less often than expected by chance (rule 6). Where did the scribe avoid the sign above? Two places never counted before separate the answers.

| After a drawing | Mid-line, under another word | Answer |
|---|---|---|
| avoids | avoids | everywhere |
| avoids | does not avoid | at every start, including after a drawing |
| does not avoid | does not avoid | mostly at the start of the line |
| does not avoid | avoids | everywhere but weakly, or everywhere except after a drawing |

"Undecided" rules nothing out, so it leaves several answers standing. Rule 6 then stays as it is.

The outcome locates the avoidance. It does not name its cause.

- "At every start" is compatible with an opening habit, with a scribe who looks up only when starting, with a right-hand block written separately, and with rule 3: at both starts the previous word does not govern the first sign, so the scribe was freer to avoid.
- "Mostly at the start of the line" is compatible with an order of openings, with content, and with a scribe who looks up mostly there. It does not exclude a weaker avoidance after a drawing.

## Known beforehand

- The pages are open and have been studied here before. ZL and IT transcribe the same manuscript, so their agreement is not a replication.
- Rule 6 at the start of the line, for all three hands.
- Which signs occur at the two new places, hence the repeats expected by chance. After a drawing, `d`, `y` or `s` open 45 % of words in ZL and 44 % in IT, against 42 % at the start of the line and 24 % and 25 % mid-line. (Study 163 gave 47 % after a drawing because it also counted lines cut several times.)
- One repeat after a drawing is already published. On f53r, lines 6 and 7 both resume with `y` ([study 92](../2026-12-14-autour-des-tiges/RAPPORT.md)). A few other lines were seen when the files were opened, without any count.
- [Study 93](../2026-12-14-reperes-du-copiste/RAPPORT.md) found that a word slightly resembles the word above it, all hands together. It did not report first signs. [Study 57](../2026-11-18-du-dessin-au-paragraphe/lignes/RAPPORT.md) counted 17 whole words identical to the word above among 1,238, against 12 to 15 by chance. [Study 78](../2026-12-18-listes-et-nombres/RAPPORT.md) compared words of the same rank in consecutive lines: 1.00 times chance in ZL and 1.34 in IT on the A pages, 1.68 and 1.70 on the B pages. Together these make "everywhere" unlikely in advance.
- [Study 163](../2026-12-22-regles-des-scribes/METHODS.md) published another chance value after a drawing, 38.7 in ZL and 39.4 in IT, with signs kept inside their run of consecutive lines. It depends on the order of the signs, so it carries a weak hint about the result. The limits were set without regard to it.
- Neither the author nor the reviewers counted the actual repeats at the two new places. The reviewers worked on copies in which these signs had been redistributed within each page. While testing a correction, one reviewer saw the effect of about a dozen real lines on the totals of the two reading-order measures.
- No earlier count of this kind was found in this repository or by a web search. The voynich.ninja forum and a related paper ([Steckley and Steckley, 2024](https://arxiv.org/abs/2404.13069)) could not be reopened, so it may already have been published.

## Reading rules

The reading rules are those of [study 163](../2026-12-22-regles-des-scribes/METHODS.md), with the same reader, `regles.py`: paragraph loci `P0`, hands of Lisa Fagin Davis, first reading of `[a:b]`, and `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` as one sign each. A word whose first sign is unreadable has no sign. Lines that open a paragraph are left out.

## Places and pairs

**After a drawing.** A line cut by exactly one drawing (`<->` or `<~>`) has one place, the first sign after it. Two lines make a pair when their locus numbers follow each other in the same paragraph and both have a place. A numbered stray sign in the margin breaks the sequence, as in study 163. This leaves out eight pairs, one on f11v and seven on f49v.

**Mid-line.** A place is the first sign of a word that follows a space marked as certain (`.`). Words that open the line or follow a drawing are excluded. Doubtful spaces (`,`) do not split words, because the map does not split them.

- The position of a word is the left edge of its ink on the photograph, in the [map by Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) (CC BY 4.0). The map follows ZL and numbers its words in the same order. A word is dropped when the map does not place it, or when its letters there differ from ZL. Only the letters `a` to `z` are compared: unreadable signs, and rare signs written as a number (such as `@204;`), are ignored on both sides.
- An IT word takes the position of the ZL word it corresponds to, by aligning the two lines word by word (`difflib`, ZL first, equal words or replaced runs of equal length). The separator before it is the one IT gives.
- Each word is paired with the mid-line word of the previous line that starts nearest, on the same photograph, if the two starts are at most 38 pixels apart. This is close to the median width of one sign in hand 1 (37 pixels). Signs are narrower in hands 2 and 3 (31 pixels), where the same limit is used.
- Study 93 placed words with the same map. It checked 40 windows on the photographs and accepted 39.

## Measure and decision

For a page with `n` places, paired or not, `m` pairs and `k` occurrences of a sign, the expected number of repeats is `m·Σk(k−1)/(n(n−1))`. It is the exact mean over all redistributions of the page's signs on the same places. The score is observed over expected, summed over pages.

The margin is the central 95 % of 20,000 resamples of the folded sheets that hold at least one pair, rounded to three decimals. At each place, in ZL and in IT:

- **avoids** if the upper bound is below 1,
- **does not avoid** if the upper bound is at least 1 and the lower bound is above 0.65,
- **undecided** otherwise, or when ZL and IT disagree.

As in study 163, a measure that rests on fewer than four folded sheets gets no margin and no verdict. No measure here is in that case.

One of two notes goes with the verdict whenever it holds in both texts.

- "Repeats exceed chance": the whole margin is above 1.
- "Weaker than at the start of the line": the verdict is "avoids" and the whole margin is above the mean score, at the same place, of the simulated scribe who avoids as strongly as at the start of the line. These scores are 0.54 in ZL and 0.51 in IT after a drawing, 0.19 and 0.21 mid-line. Because they differ, the scores of the two places must not be compared with each other.

Neither the limits nor the selection of lines will change afterwards, and neither transliteration will be preferred to the other.

**Control.** At the start of the same cut lines, the program must first find the known avoidance, or it stops. It finds it: 5 repeats for 21.6 expected in ZL (margin 0.05 to 0.46) and 5 for 22.2 in IT (0.05 to 0.43).

**Recount.** `recompte.py` repeats the main counts. Another instance wrote its first version from this note before opening `dessus.py`. The rule on unreadable and rare signs in the map was then added, with the ratio to shifted words, and the author of `dessus.py` tidied the code. The two programs share only the reader of study 163 and the map. On a copy with redistributed signs, both programs gave the same counts. If the counts are the same and no bound differs by more than 0.03, which random draws can explain, the margin of `dessus.py` stands. Otherwise the error will be sought and both counts published. The protocol, and this note for the details, prevail over the programs.

## Secondary measures

They cannot change the answer. The first two have a role fixed in advance. The others are descriptive.

- **Well-aligned pairs.** Pairs after a drawing whose two words have a position on the same photograph and start at most 38 pixels apart. In ZL, 120 pairs are aligned, 28 are not and 39 have no known position (107, 20 and 62 in IT). The expected number still uses all the places of the page. If their verdict is the opposite of the main one, this will be reported with the answer.
- **Shifted words.** Every pair of mid-line words of consecutive lines whose starts are more than 76 and at most 152 pixels apart, not only the nearest. Used only if the answer is "everywhere", the first row of the table. The score of the aligned words is divided by that of the shifted words, on the same resampled sheets. If the whole margin of this ratio is below 1 in both texts, the scribe mainly avoided the sign just above. Otherwise the report will only say that signs of the previous line were avoided.
- **Reading order.** On every line cut by exactly one drawing: the sign that opens the line against the sign after the drawing, then the sign after the drawing against the sign that opens the next line of the paragraph. For a page with `n` such lines, the expected number is `Σa·b/n`, where `a` and `b` count each sign on the two sides. Pages with a single such line are left out.
- **Hands 2 and 3.** After a drawing, hand 2 has only 60 pairs in ZL and 57 in IT. The eight pairs of hand 3 are not counted.
- **Chance of rule 6.** Signs stay within their run of consecutive lines: `Σk(k−1)/L` for a run of `L` lines, as in study 163.
- **Share of shuffles.** `(r+1)/1000`, where `r` counts the shuffles, out of 999, with no more repeats than the manuscript.
- **By sign.** The eight families of the calibration.

## Calibration

Simulated scribes rewrite each page with the same signs on the same places. Each repeated pair of sign `g` multiplies the probability of a page by `exp(force[g])`. The forces are fitted on the starts of lines in ZL, so that each family of signs repeats there as often as in the manuscript. Families are the seven signs expected at least five times at the start of the line, and all others together. A scribe who avoids "once in two" multiplies by `(1 + exp(force[g]))/2` instead, and "once in four" by `(3 + exp(force[g]))/4`.

ZL and IT read the same simulated page, each at its own places. The percentages are those of the joint verdict, over 1,000 trials after a drawing and 200 mid-line, with 500 resamples for each margin.

| Simulated scribe | Mean score, ZL and IT | Avoids | Does not avoid | Undecided |
|---|---:|---:|---:|---:|
| After a drawing, avoids nothing | 1.00 and 1.00 | 2.5 % | 84.6 % | 12.9 % |
| After a drawing, once in four | 0.93 and 0.92 | 10.3 % | 67.0 % | 22.7 % |
| After a drawing, once in two | 0.83 and 0.82 | 33.4 % | 28.1 % | 38.5 % |
| After a drawing, as at the start of the line | 0.54 and 0.51 | 99.7 % | 0 % | 0.3 % |
| Mid-line, avoids nothing | 1.00 and 1.00 | 1.0 % | 95.5 % | 3.5 % |
| Mid-line, once in four | 0.83 and 0.83 | 80.5 % | 11.5 % | 8.0 % |
| Mid-line, once in two | 0.64 and 0.65 | 100 % | 0 % | 0 % |
| Mid-line, as at the start of the line | 0.19 and 0.21 | 100 % | 0 % | 0 % |

The answers combine the two places as if they were independent.

| Simulated scribe avoids | Right | Several | Wrong |
|---|---:|---:|---:|
| everywhere | 99.7 % | 0.3 % | 0 % |
| at every start | 95.2 % | 3.8 % | 1.0 % |
| at the start of the line only | 80.8 % | 15.9 % | 3.3 % |
| everywhere, once in two | 61.5 % | 38.5 % | 0 % |
| at every start, but once in two after a drawing | 31.9 % | 40.7 % | 27.5 % |

For the scribe who avoids everywhere once in two, "everywhere" and "everywhere but weakly" both count as right. Mid-line, the whole margin of the ratio to shifted words falls below 1 in 2.5 % of trials when nothing is avoided, 60 % once in four and 100 % once in two.

In the manuscript, the start of the line scores 0.36 in ZL and 0.35 in IT. The simulated scribe with the same forces scores higher after a drawing, mainly because signs must repeat there. Few lines per page are cut (a median of 4, against 10 lines at the start), and on 10 of the 52 pages in ZL one sign opens more than half of the cut lines. The composition of the pages forces at least 8 repeats after a drawing and none at the start of the line. The limit of 0.65 is deliberately higher than both simulated means. Study 163 published 0.41 at the start of the line in ZL, 54 repeats for 132, because its chance keeps signs inside their run of lines. Here the chance of the whole page gives 54 for 148.5.

`ETALONNAGE.json` also holds a dry run of the whole chain on a copy with redistributed signs. Its numbers say nothing about the manuscript.

## Limits known in advance

- An avoidance half as strong after a drawing would be missed or misread more often than not.
- A general resemblance between neighbouring lines, such as copied words, would raise the mid-line score. It could hide a weak avoidance.
- The force for `ch` rests on 0 repeats where 5.8 are expected at the start of the line, while `ch` makes 26 % of the repeats expected after a drawing.
- A drawing may sometimes cut a word. Study 92 finds no sign of it but cannot exclude up to 38 %. The sign after the drawing would then not open a word, which would hide avoidance.
- The positions come from a map, not from a new measurement of the photographs.
- One manuscript, one scribe for the main answer, 23 folded sheets after a drawing in ZL and 24 in IT.

Protocol, programs and reviews: Claude (Anthropic), an AI assistant. No human has reviewed them.

## Reproduction

```sh
python3 -B research/2026-12-23-signe-du-dessus/dessus.py etalonner --verifier
python3 -B research/2026-12-23-signe-du-dessus/dessus.py mesurer
python3 -B research/2026-12-23-signe-du-dessus/recompte.py
```

Standard library only, Python 3.9 or later, no network. The first command takes about a minute.
