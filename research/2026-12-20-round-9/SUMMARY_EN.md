# Round 9 · The imitation fooled the test

**Could we match two paragraph openings to the right endings with the middle hidden?** If the surrounding words carry a consistent topic or instruction, the rest of the book might teach us which words go together. A scribe following a template could produce the same effect. We tested that ambiguity first.

![Of the same 80 titles, 2 met the cutoff with authentic paragraph windows and 66 with artificial pairings. The manuscript was left unscored.](controls-en.png)

We held out 80 English books on cooking, health and plants. For each one, a program saw only three anonymous words near the start and three near the end of each paragraph. It learned associations on other groups of pages, excluded direct word matches and tried to reconnect 42 pairs. To count as a detection, a book had to clear the cutoff twice, once with its original spelling and once with simulated spelling changes.

* **Real paragraphs** cleared the cutoff in 2 of 80 books. The target was at least 64, even before accounting for uncertainty.
* **Artificial formulas** cleared it in 66 of 80 versions. The limit was four. We took locally copied fragments and inserted one of eight arbitrary opening–ending pairs about half the time.
* **Both real books that passed also passed in their artificial versions.** Sixty-four passed only with the formulas. The remaining fourteen passed in neither condition.

The mean score on the original spellings was 52.10% with authentic endings and 52.09% with endings assigned by a coin toss. Simple word overlap scored 52.60% on the authentic material. Half credit for abstentions and equal weighting of each virtual sheet apply throughout.

**Could we fix the cutoff?** Relax it and all 66 formula cases still pass. Tighten it and at most two real books pass. No single change to that cutoff can meet both targets here.

A second implementation reproduced every choice internally. Even a flawless calculation can measure the wrong thing. The method picks up a mechanical dependency very well. It cannot tell us whether a writer needed a meaningful paragraph to produce it.

**We stopped before scoring the Voynich manuscript.** Its layout informed the feasibility check. Its repetitions remain unexplained. No word was translated and no historical mechanism was established.

[Two-page report in French](Voynich-Round-9-2026-12-20.pdf) · [All title pairs](results/paired.csv) · [Technical details](METHODS_EN.md) · [Frozen protocol](PROTOCOL.md) · [Decision record](results/decision.json) · [Source list](sources.csv)
