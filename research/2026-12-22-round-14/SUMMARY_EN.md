# Round 14 · Which plant flowers in April?

22 December 2026 UTC · [French report](README.md) · [Protocol](PROTOCOL.md) · [Results and reproduction](METHODS_EN.md) · [Sources](ORIGINS.md)

**We stopped before testing the Voynich Manuscript.** Our reader made 31 correct choices in 35 original passages. Pairing the first plant with the first candidate month in the passage gave exactly the same answers, including the same four mistakes. A proximity rule got 32 right. This sample gave us no evidence that our reader did better than those simple rules.

![The reader and first-mention order make four identical mistakes. The same simulated texts score 40,000 correct against the original facts and 19,926 against an unrelated set.](validation-en.png)

## Why the errors matter

In [Samuel Arnott’s *The Book of Bulbs*](https://www.gutenberg.org/cache/epub/44843/pg44843-images.html), a gardener might plant the first bulb in April. It flowers around June. The second variety flowers around April. Our reader was given both names and both candidate months, yet it assigned April to the first plant. Distinguishing planting from flowering was essential. Both the order and distance rules made the same mistake. See [case 195](results/discordances.csv), edition 44843, starting at line 3112.

There was one tempting success. [John Parkinson’s 1629 garden book](https://www.gutenberg.org/cache/epub/69425/pg69425-images.html) presents a white asphodel before a yellow one. Its calendar lists the yellow one in July before the white one in August and September. Our reader handled the reversal. This example prompted a separate exploratory search, and we supplied the two relevant headings. In the other 14 selected cases from the book, mention order did just as well. That first success cannot count as fresh confirmation.

## What we measured

We screened 64 English-language publications with Project Gutenberg IDs absent from the two earlier comparison lists. Of 98,322 blocks screened, 295 met the search criteria and 35 passages in 13 publications yielded two named subjects with distinct flowering months. They include two tables and a nursery advertisement. The target was the first month in each relevant flowering expression, which could include the end of a flowering season. We measured textual attribution. Botanical accuracy was outside the experiment.

| Evidence | Cases | Reader | Mention order | Closest pairing |
|---|---:|---:|---:|---:|
| Original passages | 35 | 31 | 31 | 32 |
| Two entries joined at their date fields | 80 | 77 | 77 | 77 |
| Two prose notices joined by the analyst | 27 | 27 | 27 | 27 |
| Selected Parkinson cross-references | 15 | 15 | 14 | 0 |

Abstentions count as misses. Closest pairing abstained twice in the originals and on all 15 Parkinson items. The joined entries were never a single author-written paragraph. Across these four strata 18 publications contributed. The largest original-passage group supplied six cases. The design required at least 14 independent groups of 40 cases with enough variation to separate strategies. We had no qualifying group, no second independent annotation and no independent registry of analogous Voynich facts. [Source decisions](controls/screening.csv) · [All choices](results/printed.csv) · [Breakdown](results/printed_summary.csv)

## What the simulations taught us

We gave a writer two plants and two possible months. A separate draw decided which plant received which month. Some writers could see that draw. Others had access to an unrelated choice, visual cue or copied text. We tried different wordings for each assignment and then reversed the assignment. The frozen reader received four marked candidates and word identities.

- With familiar references it recovered **40,000 of 40,000** primary assignments. The identical passages gave **19,926 of 40,000** against an independently drawn registry. The answer depends on which fact we can check.
- A deterministic rule with access to the fact also recovered **40,000 of 40,000**. A mechanical procedure can carry information.
- A writer with the correct fact used unfamiliar referring terms. The reader recovered only **20,010 of 40,000**. An unfamiliar convention can make a real message look like chance to this reader.

All required simulation families met the advance criteria. A [post-score diversity check](results/variety.csv) found 1,200 distinct primary inputs in 40,000 familiar-reference choices, and only 16 in the deterministic family. Repeated trials do not provide independent writing conventions. The unfamiliar terms were a separate stress test. A writer kept blind to the fact cannot react to its reversal by design. Counting primary accuracy alone gave 4 to 11 alerts per 1,000 lots for these writers. The simulated trials measure this specific reader and the supplied constructions. [Held-out counts](results/reserve_summary.csv) · [Verification](results/audit.json)

**The question remains open.** These tests give no basis for calling the Voynich meaningful or meaningless. To reopen this test, we would need comparable subjects and attributes identified independently, enough cases where order and proximity predict the wrong association, and a checkable source for the right one. No manuscript reading or translation is claimed.
