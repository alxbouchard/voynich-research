# What an AI-run session announced, and what survived

No decipherment, no translation. This is a short ledger, kept because this repository asks contributors to preserve corrections and failed claims.

The work behind [RAPPORT.md](RAPPORT.md) went through three passes. Each pass corrected the one before, including the pass that did the correcting.

| Pass | Date | Who ran it |
|---|---|---|
| 1. Exploration | 21 November 2026 | an AI assistant (Gemini), one long session |
| 2. Audit | 24 November 2026 | another AI assistant (Claude), with its own reader and its own estimator |
| 3. This folder | 19 December 2026 | Claude Fable 5.2, under a protocol committed first, on this repository's files |

The scripts and notes of passes 1 and 2 are not included here. What follows states what they claimed and what happened to each claim. Only the figures in [RESULTATS.json](RESULTATS.json) are asserted.

## Pass 2 on pass 1

**The numbers were reproduced.** An independent reader and estimator returned near-corner and far-corner values for Currier B within 0.003 bit of the announced ones (+0.205 and +0.007 over all neighbouring pairs, for +0.207 and +0.007 announced).

**Five headlines were not supported by those numbers.**

1. *A ratio produced by a floor.* The script computed `near / max(0.005, far)`. For every text whose far corner was at or below 0.005, the published "asymmetry" was the near corner divided by the constant. A generator was said to "match the manuscript's asymmetry" on that basis. This folder reports the two values and no ratio.
2. *"The only volunteer who did this."* Two volunteer documents met the stated criterion, not one. The honest statement is a base rate.
3. *"Four coarse rules reproduce the signature."* The generator's rule table had seven entries, with weights copied from the largest cells of the measured table. That shows a taught habit is sufficient. It is calibration, not emergence.
4. *"The generator ties the published one."* The score counted three metrics the generator's rules had been calibrated on. Without them it did not tie.
5. *A percentage with no baseline.* 68.2% of page-first words beginning with `p` or `f` become attested words when the first character is removed. So do 63.5% of all word types beginning with `p` or `f`. Study 81 of this repository makes the same comparison properly, against ordinary words.

Smaller: one sentence of a generated report was hard-coded and contradicted its own table; a count of documents appeared as 42, 38 and 37 in three places.

**Two findings presented as new were already described.** The detachable first character of paragraph-initial words is John Grove's observation, recorded in Jorge Stolfi's notes. The biased combinations of characters across spaces are in Smith and Ponzi (2019), after Currier.

**Pass 2 made its own error and caught it.** Its first stability check resampled lines with replacement, which repeats pairs and inflates mutual information computed from counts. It was replaced by half-samples without replacement before anything was reported.

## Pass 3 on pass 2

Pass 2 left four statements standing that this folder's run does not support.

| Statement left by pass 2 | What the run under protocol found |
|---|---|
| Only the near corner carries information | The far corner is small but above every one of thirty seam-only texts. First-with-first is further above. "Mostly the seam." |
| No natural language shows this pattern | Too strong. Latin verse in this repository shows a near corner as large and the same loss at line breaks. Its far corner is about four times the manuscript's and passes the limit set in advance only between long words. The pattern separates the manuscript from the prose tested. Against this one poem, what is left is a quieter far corner. The earlier language panel was nearly all prose (scripture translations, encyclopaedia articles, technical texts), and nobody had checked whether its few verse texts kept their lines. |
| 16 of 83 manuscript blocks exceed the strongest volunteer text | 5 of 83. Pass 2 had taken the volunteer values from pass 1's output file instead of recomputing them. |
| Adjacency as read by the script | The script joined words across unreadable tokens and drawing gaps. Breaking adjacency there moves the main figures in the third decimal. |

Pass 3 also misread a locus code in its own protocol and corrected it in an addendum before measuring.

## Status of the November material that is not in this folder

None of this is asserted here. It is listed so that nobody takes its absence for a result.

| Item | Status |
|---|---|
| A copy-and-modify generator in four versions, with a seam rule in the last | Not included. Its scores were inflated by calibrated metrics (point 4). A sufficiency demonstration at most. Study 79 of this repository pursues the same idea with noise estimates |
| A frozen battery of 13, then 22 metrics | Not included. Frozen on the honour system, with no version history |
| The near-corner coupling surviving removal of repeated word pairs | Pass 1 figure, never audited |
| Correlation of seam tables across sections | Pass 1 figure, never audited |
| Tests on labels and on star names | Pass 1 figures, never audited |
| A panel of 71 natural and constructed languages | Pass 1 figures, never audited. Nearly all prose, which matters given the verse result |
| Any statement about meaning, intent or how the book was made | Withdrawn from this contribution. The measurements do not reach that far |

## What we would keep from the exercise

- Recompute a number before repeating it, including a number that a previous audit accepted.
- A ratio whose denominator is near zero is a formatting decision, not a finding.
- A control from the right family matters more than many from the wrong one. One poem read verse by verse showed what a large panel, nearly all prose, had not.
