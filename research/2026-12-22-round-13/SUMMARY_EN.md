# Round 13 · Can the text tell us what is in a hidden picture?

**I stopped before testing the Voynich.** The detector failed on controls with known answers. That leaves the question of meaning in the manuscript open. [French report](README.md) · [Technical record](METHODS_EN.md) · [Sources](ORIGINS.md)

Here is a simple failure anyone can check. Which part of the plant is blue?

> Leaf is blue here. Root is pink here.
>
> Leaf is pink here. Root is blue here.

Strip the punctuation. Count every word, then every pair of neighbouring words in order. Both lists are identical. People can answer this question. A reader limited to those lists always ties. A different cutoff cannot recover the missing distinction. In another control, individual word counts selected the right picture 100% of the time. Zero sets passed the test for added value from order. Even perfect recovery of information can be invisible to that particular test.

![Original and shuffled choices alongside the number of simulated sets meeting every condition.](validation-en.png)

The reader saw opaque word identifiers. It had to beat single-word frequencies, layout, chance and sixteen versions with words shuffled within tight constraints. The first three rows above were required positives. Each had to pass in at least 80% of held-out sets, including a one-sided uncertainty check. [Complete results](results/reserved_summary.csv)

- Simple, adjacent colour assignments passed in 999 of 1,000 sets. With changes in phrasing, position and background, 766 passed. That is real sensitivity in this simulation. Its two-sided 95% interval reaches only 79.19% at the upper end.
- When a short sentence explicitly described a blue or pink flower, 85.22% of individual choices were correct on average. Shuffled text still reached 83.98%. Only 9 of 1,000 full sets passed. A subsequent count showed why this comparison was weak. In 83.35% of reshuffled pages the colour and “flower” were still together in their original positions.
- Five separate controls without the intended relation triggered no detections in 1,000 held-out sets each. An imitation designed to put marks in a different order depending on the picture passed all 1,000 times. That rule genuinely carries one bit. The result alone cannot tell us whether anyone used language.

The printed controls raised a second problem. Across three series, 57 matched pairs yielded no advantage for original order over reshuffled text. Among 25 passages judged to describe blue flowers before pixel measurement, only 15 illustrations crossed the blue threshold. [Reed, page 150](https://www.gutenberg.org/cache/epub/45676/pg45676-images.html#Page_150) is a striking example. The prose describes sky blue and pale blue. The fixed filter found zero qualifying pixels. These are descriptive checks by one analyst. [Printed results](results/printed_summary.csv)

A separate inventory of existing manuscript metadata and colour counts yielded just one candidate pair for a two-colour organ comparison. Even that pair has no verified swap. The weaker whole-page test has at most 21 choices on 18 folded sheets. No manuscript text was scored. The protocol, controls, failures and reproduction instructions are preserved so the next study can start with the limits already established.
