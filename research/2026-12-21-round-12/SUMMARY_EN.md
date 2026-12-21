# Round 12 / How far does the start of a line reach?

**We found a small advantage in one direction. It failed to travel back.** The same first group can be followed by opposite choices in almost identical comparisons. A retrospective check also exposed a limit of our test. The best possible ranking on the main comparison fell short of our threshold, even with all the answers available.

[Plain text examples](review/CAS.txt) | [French report](README.md) | [Methods](METHODS_EN.md) | [Sources](ORIGINS.md)

## A concrete prediction

In two lines the exact same group X occurs once at the beginning and once in the interior. Can a ranking learned in another quire tell which occurrence was at the beginning, given only the two first letters of the following groups? Each choice is presented in random order. Letters are literal ASCII transcription units. No meaning or sound is assigned.

Our example in the [original plan](plan/PLAN.txt) was f77r.31 against f77r.28. Both readings put `qokain.chckhy` at the start and `qokain.olcheedy` inside the other line. The ranking learned in quire T chooses `c` over `o`, correctly. In two other comparisons in the same target quire M, selected afterwards to illustrate reversals, `qokain.ol` and `qokain.olshey` open the lines while `qokain.chey` and `qokain.chedy` occur inside. The classifier receives exactly the same two letters in the same order. It loses twice. See L008, L090 and L098 in the [concordance](review/CAS.txt).

## What happened on every pair

| Matched on | Learned in | Tested in | Correct | Wrong | Tied | Score |
|---|---|---|---:|---:|---:|---:|
| Total groups | T | M | 23 | 14 | 19 | 58.04% |
| Total groups | M | T | 13 | 14 | 12 | 48.72% |
| Groups remaining | T | M | 20 | 13 | 6 | 58.97% |
| Groups remaining | M | T | 6 | 10 | 5 | 40.48% |

Ties earn half a point. The two directions have equal weight. The means are **53.38%** and **49.73%**. Each mean is identical across the two transcriptions. The weakest mean, both directions, sensitivity checks and blocked comparisons all failed the [decision rule](PROTOCOL.md). The advantage from T to M survives each specified deletion. We retain it as a descriptive observation. There is no comparable advantage from M to T. The two readings share a manuscript and the two lists share 60 lines. The 16 and 10 additional comparisons outside M and T cannot rescue the result.

## A limit we discovered after scoring

Of the 95 primary comparisons, 31 present identical letters. For distinct letters the same pair can require opposite answers. Even if every unordered letter pair could pick its own majority winner, the highest mean would be 67.20%. A cycle in M forces an ordered ranking to surrender one further point. The most generous exact ceiling, fitting each target separately after seeing the answers, is **66.31%**, below the **67.5%** threshold fixed on simulations. The second list could have reached 76.47%. The actual learned ranking scored near chance there.

The test recovered 986 of 1,000 strong simulated effects, 139 of 1,000 intermediate effects and one of 1,000 weak effects. The largest false call count across ten competing scenarios was 39 of 1,000. None of the strong simulated books had as many identical-letter pairs as the real data. Sensitivity on that control does not establish sensitivity on this manuscript. [Calibration](CALIBRATION.md) and [collision counts](results/audit/collision_check.csv).

**Stop here.** We withdraw the strong two-way claim for this observable and sample. A weaker association, a local habit and differences in subject matter or writing hand remain possible. The threshold is unchanged. The historical data had already been consulted. This is internal validation. The test does not establish a general writing convention or a reading of a single word.
