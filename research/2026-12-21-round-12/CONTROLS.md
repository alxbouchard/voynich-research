# Control books / Round 12

Frozen on 21 December 2026 UTC before simulations. [Decision](PROTOCOL.md) and [original proposal](plan/PLAN.txt). Calibration is conditional on the [response-free design](shape/slots.csv). No other book or observed Y letter supplies outcomes. Controls exercise a proposed test of position, not a complete historical simulation of handwriting.

## How the synthetic books work

Each book uses 3,634 eligible ASCII sites on the same 1,271 lines. All line lengths, X equality classes, attribution tags and overlaps are fixed. We draw fresh effects in blocks at quire, sheet and line level. Each group at the same address is generated once, including the 40 shared response sites. Two readings derive from the same latent book. The 58 reserved X classes and all 302 lines are excluded from both fits. Segmentation experiments below start at the same size then repeat eligibility and matching. Use all a-z in the classifier, even if a simulator uses fewer.

The simulated alphabet is the 12 ASCII letters a through l. Shuffle this alphabet once per book and split it into two sets of six. When drawing a letter with probability p for the first set, use weights 30, 22, 17, 13, 10, 8 within each set, in shuffled order. The two sets have equal weight for a neutral draw. The classifier never sees this partition. The only inputs to the final choice are two letters and the learned table. The simulated page frame is conditional. X is represented by its identity class, not by reading a possible word.

Draw one neutral letter for each quire, sheet, line, X class and hand. Once per site, a common background component can override the proposed draw. Probabilities are 0.02 for the quire, 0.03 for the sheet, 0.03 for the line and 0.02 for the X class, mutually exclusive. These shared random effects are drawn afresh per book. Sheet or line content shared between readings is never resampled independently. The remaining 0.90 keeps the proposed draw. Draw a replacement neutral letter independently with probability 0.025 per site for ZL and 0.05 for IT. These corruption rates and alphabet weights are design choices. They are not estimated rates for the real transcriptions.

### Positive controls

- **strong**. Put p = 0.875 at the second group and p = 0.125 at all later tested groups in all quires, before common background noise. This is a strong effect with substantial within-set variation. An oracle that ranks only the two letter sets has expected raw accuracy 0.875 with half credit for ties, before noise. The learned classifier receives no oracle.
- **middle** and **weak**. Use 0.70 / 0.30 and 0.60 / 0.40 for descriptive sensitivity. Do not use these to select the decision.
- Report a separate **loss_positive** stress test. Use the strong effect with extra transcription losses and fully repeated selection as below. This describes a positive under altered design, distinct from the mandatory positive on the actual frame.

### Competing controls

1. **neutral**. Use p = 0.5 for every position. Apply the common block effects.
2. **first_only**. Preserve the actual position-specific composition of X classes. Give each X a preferred letter used 80% of the time everywhere it occurs, with a neutral draw otherwise. This can reward the classifier on unpaired data. The effect is confined to X choice and the ordinary dependence of Y on X.
3. **local**. Draw independent, balanced, shuffled partitions in each quire and apply the strong contrast within each. Count a transfer even when the two random preferences happen to align. There is no imposed cross-quire relation. With two quires accidental agreement is a real risk.
4. **formulas**. In each sheet draw three preferred letters for each position class, independently across sheets. For each sheet and X draw a preferred index among the three. With probability 0.8 use the indexed letter of that position class. Otherwise use a neutral draw. This simulates locally repeated sequences, including repeated pairs, with local positional preferences.
5. **hand**. With probability 0.5 use the hand's preferred letter and with the next 0.25 the sheet's preferred letter, otherwise use a neutral letter. No preference at the second group is imposed.
6. **end**. Use 0.875 when at least 5 groups follow Y, 0.125 otherwise, ignoring the left edge. This competitor can look strong on equal-length lines. The right control exactly matches the determinant.
7. **gradient**. Use p = 0.10 + 0.80 * min(1, max(0, (remaining - 1)/7)), with the number of groups after Y as the only predictor.
8. **swap**. Start from a strong book. After corruption exchange the two sides of each evaluation pair as a block by the sheet of its line-start site. Use one fair coin per such sheet common across both readings and both lists. Training remains unchanged. This is a randomization of pair labels, not a new transcription. The permutation diagnostic in the protocol uses precisely those blocks.
9. **loss_null**. Use first_only with extra transcription losses and new selection.
10. **loss_end**. Use end with the same extra losses and new selection.

All ten competitors must pass their own false call limits. A shared arbitrary positional rule can produce the same distribution as a scribal convention. A positive result cannot choose between those explanations. Learning a table from changes in subject matter alone or from the mixture of X types may be possible, hence the exact X match at evaluation.

### Losses and resegmentation

In the three loss experiments independently mark each ZL line with probability 0.035 and each IT line with probability 0.055. On marked lines replace one uniformly chosen definite dot by a doubtful comma in that reading. For each position retain readable status with probabilities 0.98 and 0.96, independently per reading, otherwise obscure the first letter of Y. A missing Y also disqualifies its use as a required immediate predecessor of the next eligible X. Compare the full separator patterns first. Even if both readings introduce the same comma, enforce the proposal's left and right separator tests. A comma or a lost reading cannot create a formerly ineligible odd anchor. The site table has only previously eligible positions. Generate masks for all needed even fields, including those just before X. Rebuild the shared frame, both lists, exclusions and training sets on every such book. In addition, for IT collapse the lowest-weight letter into the highest-weight letter within each of the two sets. Unmarked trials use the original selection unchanged. Losses are stress tests of the specified edits. A missing or newly inserted whole group that changes parity is outside this test.

## Seeds, separation and decision

Order of scenarios is strong, middle, weak, loss_positive, neutral, first_only, local, formulas, hand, end, gradient, swap, loss_null, loss_end. Use Python standard library Random with integer seed 120000000 + 10000 * index + trial on the work split. Both indexes start at zero. For the fresh evaluation split use 220000000 instead. Trial numbers are 0 through 249 and 0 through 999, respectively. Use separate streams for the order of presentation and block swaps, derived by adding 400000000 and 800000000. Historical presentation seed is 91352617. All decisions use integer scores or exact rational comparisons. Save individual trial counts, including ties, instead of storing synthetic text.

The [decision rule](PROTOCOL.md) applies. The positive rates depend strongly on the chosen intensity. The negative controls are illustrative competing mechanisms, not an exhaustive list of all possible generators.
