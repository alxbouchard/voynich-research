# Round 8B · The retest reached the manuscript

**The revised test detected 198 of 200 simulated books with first-word edits and raised zero false alarms in 600 controls. The Voynich passages lacked the expected pattern.**

[French report](README.md) · [Technical method](METHODS_EN.md) · [Download the kit](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8b-2026-12-20.zip) · [43 passage pairs](results/pairs.csv) · [800 book scores](results/scores.csv)

## The question

Suppose a scribe copies a block of four words and rewrites the first one, sometimes keeping its beginning. We see **A B C D X** in one passage and **A′ B C D Y** in another. The three words B C D repeat. Would A and A′ look more alike than X and Y?

[Valery35’s public simulation](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) prompted us to look for that trace. The [original Round 8 test](../2026-12-20-round-8/SUMMARY_EN.md) had too many false alarms. Alex suggested using that first sample to choose a new cutoff and testing it on 800 fresh books.

## One change, one new evaluation

We froze the midpoint of the gap observed in the first sample. We kept the four simulators, text profile, scoring method and pass criteria fixed. An internal agent held the new labels until [all predictions were published](https://github.com/alxbouchard/voynich-research/commit/d879a409bd1ec76276c023345a40bc7237f02b79). The second sample uses new seeds drawn from the same model families. Independent external replication remains open.

| New sample, 200 books per procedure | Old cutoff | New cutoff |
|---|---:|---:|
| Copied four words, altering the first | 200 detected | **198 detected** |
| Chose the preceding word separately | 13 false alarms | **0** |
| Repeated a three-word formula | 12 false alarms | **0** |
| Copied four words, altering the last | 0 false alarms | **0** |

The revised cutoff avoided 25 false alarms at the cost of missing two positive books. We had required at least 160 detections and at most ten false alarms per control group. The observed scores now overlap at the extremes. Zero errors in a control group of 200 still allows a false alarm rate up to about 1.88% under a 95% Wilson interval.

![The manuscript score lies near zero, inside both central control ranges and well below the first-word edit range.](scores.png)

## What the manuscript showed

We tested 43 pairs of passages spanning 17 physical sheets in Currier B. We found scores of **−0.0084 and +0.0037** in two transcriptions of the same material. Both fell below the central 95% of the simulated first-word edits and inside the reference ranges for both a separately chosen preceding word and a recurrent formula.

One change in word division at f80v.20 [accounts for the difference between the scores](results/pairs.csv#L20). Both readings yield the same decision. The manuscript concentrates its repeats on fewer lines than the simulations do. Omitting quire M leaves too few pairs to meet the support rule.

**We reject this specific procedure at the tested rate as an explanation for these repetitions.** Other copying practices remain possible. The two compatible controls cannot be distinguished here. We have learned something about how the text may have been made. No word meaning follows from this result.

## Short version for X

> Voynich Round 8B. We adjusted the cutoff and tested 800 new simulated books. We caught 198 of 200 cases with zero false alarms in 600 controls. Then we checked 43 pairs of Voynich passages. The specific copying pattern we tested was missing. Still no verified word.
