# Round 15 · Two recipes, one purpose?

**22 December 2026. We stopped at the historical controls.** When we hid the headings in 14 recipe books, the rule found 108 of 116 breaks. It recognized only 7 of 58 cases in which two preparations served the same purpose. We did not apply this rule to the Voynich text.

[French report](README.md) · [Technical record](METHODS_EN.md) · [Source register](SOURCES.md) · [One decision per row](results/decisions.csv) · [Machine-readable verdict](results/verdict.json)

![Of 116 two-way choices, the correct boundary won 108, tied 3 and lost 5. The detector called 7 of 58 genuine alternatives correctly.](results_en.png)

## Two ways to make rose oil

At [Cambridge University Library, MS Add. 9308, ff. 18r–v](https://cudl.lib.cam.ac.uk/view/MS-ADD-09308/50), a second heading explicitly offers another way to make rose oil. Remove both headings. The first opening mentions rose flowers, the second mentions oil. The only words they share in the six retained positions are common words for “take” and “of.” The method locates the second recipe and declares a new subject. See `MS-ADD-09308_18r-78_18v-79`.

The opposite error occurs in the same book. A word for “white” connects white wine to egg white in two remedies with different eye symptoms. The proposed common purpose depends on how finely we separate those symptoms. Shared vocabulary can mislead in both directions.

## What the test asked

Could a manuscript mark indicate another solution to the same problem? We first needed to recover that relation in readable historical books. Each trial offered two possible breaks, one between preparations and one at an internal action. We hid headings and common explicit cross-references from the scoring rule. Editorial markup, titles, and English verb cues helped prepare the choices. This was an easier task than finding a boundary anywhere on a page.

Two AI readers saw the headings and context in separate sessions. They did not see the proposed answers or predictions. Their agreement provides internal quality control. Independent human review is still missing. Of 117 proposed alternatives with matched comparisons, 58 complete sets survived in six CoReMA, one Cambridge and seven Folger volumes. The material spans several centuries.

An opening cue by itself found 105 of the 116 breaks. The full rule made 108 correct choices, with three ties and five losses. Of 58 alternatives, 40 were assigned to a new subject and 11 to the next step of an existing recipe. The rule also falsely called four of the 58 topic changes alternatives. In 50 of 58 actual alternatives, the two openings shared no term rare enough to qualify. Better boundary placement alone cannot fix that limitation.

## The decision that matters

The previously counted positions outside the group that inspired the question allow at most eight observations, four in one group. We approximated that imbalance in the controls with batches of eight passages from five families of books. Within a batch, each family carried the same weight. Declaring a batch positive required 80% weighted success on both location and role.

Under this sampling scheme, the exact chance of passing on the accepted alternatives was **0.031%** against a required 80%. In stress tests on different subjects, replacing the first two retained words of the second opening with those of the first gave **8.52%** positive batches. Replacing six gave **88.95%**. The maximum allowed for each was 5%. These are conditional rates on this particular sample. The edits can spoil a sentence. They show how to fool the rule and cannot establish historical copying.

Moving the decision cutoff cannot solve both problems. Lowering it would retain at least as many false alarms. Raising it could only maintain or reduce detection.

There were at most two disjoint batches, and no matched case reproduced two marks in one paragraph. The [full results](results/lots.csv) show where comparisons had insufficient support. The [existing geometry](planning/positions.csv) served only to design this trial.

**The method failed.** A predictable opening can coexist with a missed relationship in a book whose contents we can read. This leaves the role of the stars, the meaning of the writing and the intentions of the authors open. The controls are now exposed. They can support a software check. A redesigned method needs fresh controls.
