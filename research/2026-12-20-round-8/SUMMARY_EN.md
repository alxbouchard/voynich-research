# Round 8 · Did a scribe change just the first word?

**The test found every simulated book with first-word changes. Two other ways of writing triggered too many false alarms. We stopped before scoring the Voynich manuscript.**

[French report](README.md) · [Two-page PDF in French](Voynich-Round-8-2026-12-20.pdf) · [Methods](METHODS_EN.md) · [All scores](results/scores.csv) · [Download the audit kit](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8-2026-12-20.zip)

## The idea

A sequence of three words appears twice. Did a scribe copy four words and change the first one? Or could the same three-word phrase have come up in two different contexts?

[Valery35’s public experiment](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) inspired a check that goes beyond counting repeats. Imagine two invented passages, **A B C D X** and **A′ B C D Y**. If A′ keeps the beginning of A, the words before B C D might look more alike than the words after it. We tested whether that difference could identify the writing process in a whole simulated book.

## What happened

We used 400 development books to set a cutoff. We then committed [800 predictions](https://github.com/alxbouchard/voynich-research/commit/af4282d1abda7305c59f9756653761f52eb33a0b) before [revealing the labels](https://github.com/alxbouchard/voynich-research/commit/b51ed2f358b025d310f90f8f7948a85e6435c143). Each of 200 new backgrounds produced four matched books. An internal agent held the labels. All agents shared a machine. External replication remains open.

| What the simulator did | Books flagged | Allowed |
|---|---:|---:|
| Copied four words and altered the first | 200/200 | At least 160 |
| Reused three words after a separately chosen word | **15/200** | At most 10 |
| Reused a three-word formula | **14/200** | At most 10 |
| Copied four words and altered the last | 0/200 | At most 10 |

![Four distributions of scores. All 200 first-word changes rank above the 600 controls. At the fixed cutoff, two groups exceed their false alarm limit.](scores.png)

**The ranking is worth keeping.** The lowest score in the target group was 0.08056. The highest in the other three groups was 0.07414. We saw this separation after opening the labels. Our earlier cutoff of 0.03529 let too many controls through. Moving it now would use the answers to set the rule.

The two groups with excessive false alarms shared the same background in 14 cases. All 29 false alarms came from just 15 of the 200 matched sets. The 95% intervals for both rates include 5%. The test missed its operational target on this sample. How often it would do so in other samples remains uncertain.

## What we can say about the manuscript

We identified 43 eligible pairs of passages across 17 physical sheets in two transcriptions of Currier B, excluding an example already known from study 107. We used layout and frequency information to design the simulations. We never computed this test’s similarity score on the manuscript. **We cannot say whether its scribes used this technique. No word meaning has been verified.**

The most useful independent contribution would be a blinded set of matched texts made by someone else, with the production history recorded and realistic competing procedures. The 800 disclosed cases are now suitable for checking software and explaining the result. They cannot provide a fresh test of a rule chosen from these scores.

## Short version for sharing

> Voynich Round 8. Could we spot a scribe changing just the first word of a copied phrase? We caught all 200 simulated cases. Two control groups triggered 15 and 14 false alarms, above our limit of 10 each. We stopped before scoring the manuscript. Still no verified word.
