# Round 7 | What the end of a line tells us

**We are stopping here with the evidence we have.** Across seven rounds, we could not verify what a single word of the Voynich manuscript means. We did find patterns that a convincing account of its production will have to explain.

[Illustrated report in French](Voynich-Round-7-2026-12-20.pdf) · [Methods and exact counts](METHODS_EN.md) · [Decision record](PROTOCOL.md) · [Sources and credits](ORIGINS.md) · [Reproduction guide](README.md#replay)

## The same position, two different jobs

A line can end because the writer has run out of room, or because the paragraph has ended. Does the writing distinguish those situations? We compared 1,438 lines followed by more text in the same paragraph with 399 paragraph endings in the group known as Currier B. We can observe whether the paragraph continues. We cannot tell exactly why a writer chose a particular break.

After matching on the same panel, final signs transcribed as `m` or `g` appeared on **24.64%** of continuing lines and **8.37%** of paragraph endings in the ZL transcription. The adjusted difference, calculated before rounding, was **16.26 percentage points**. A second transcription of the same pages, IT, gave **16.58 points**. The direction held on 17 of 19 comparable folded sheets. Removing one particularly influential gathering, quire T, reduced the contrasts to 9.46 and 10.45 points.

The largest gap in 100 simulated books produced by one fixed copy-and-vary procedure, version 4, was **6.19 points**. This challenges that version under these conditions. It leaves open other procedures and the presence or absence of a message. The earlier [issue 21 analysis](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869617096) had already detected a difference. Round 7 matched panels, compared both patterns on the same material and checked what happened when we omitted individual sheets and gatherings. [Results](results/B/decisions.json) · [Sensitivity to the sample](results/B/sensitivity.csv)

## A second pattern worth keeping

Inside lines, we matched the same remainder of a word on the same panel. After a word ending in `n`, an initial `o` or `qo` on the next word was more frequent than after `l`. The difference had the same sign on all **13 comparable sheets** in both transcriptions. In 54 of the 100 simulations there were too few matched cases. The even-sheet subset of the manuscript also fell short of the specified sample size. The association is worth preserving. The comparison against the model remains undecided. [Matched counts](results/B/effects.csv) · [Sheet breakdown](results/C/by_sheet.csv)

## Why the project stops

We first asked whether statistical similarities could distinguish known examples of meaningful writing from deliberately invented pseudo-text. Our procedure recognized 63 of 72 meaningful controls but misclassified 13 of 35 invented samples. On shorter blocks with different features it misclassified 15 of 30. It recognized only 7 of 15 constructed-language texts in a separate comparison with natural languages using the published measurements. The pre-set safeguards therefore prevented us from assigning a class to the manuscript. [Control results](results/A/decisions.json)

A natural language, a constructed language and a sufficiently capable imitation remain possible. A professional shorthand might record a language. A prestige object might contain a readable text. Our working idea is that the writing follows conventions sensitive to nearby signs and line position. This does not establish intent, sounds or meanings.

A credible reason to reopen the investigation would be an independently linked source, such as an annotated copy, that makes specific predictions on passages set aside in advance. For a proposed production mechanism, we would first need evidence that the comparison distinguishes known alternatives on fresh examples.

## What was reviewed

The source snapshot predates this report. We checked the file hashes of **215 separate reports** covering 51 phases, 161 studies and five supplements. The index also summarizes 46 audit replies across GitHub issues 12–21, as recorded on 20 December 2026 at 02:35 UTC. Later submissions fall outside that snapshot. Only the targeted comparisons described above and in the methods were recomputed. Some dates inside earlier reports conflict with the snapshot, so the source record uses fixed revisions and file hashes.

Alex Bouchard directed the investigation. Astra, the name used in the project for the OpenAI assistant, prepared the analysis, software and reports. Repeating our own computations checks reproducibility. Independent review is still needed.
