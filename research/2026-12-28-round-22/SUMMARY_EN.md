# Round 22 · Could leaf and root readers recover the same illustration?

**Feasibility stop, 28 December 2026 UTC.** Two readers independently screened 515 drawings. Of 132 known Vienna–Naples subject pairs, they both found usable leaves and roots in both drawings for **81 pairs**. The [preregistered study plan](https://github.com/alxbouchard/voynich-research/blob/d6eb821bf73967be1fb1bfc886224435de8a46b5/research/2026-12-28-round-22/PROTOCOLE.md) required 96. The fraction 81/132 measures visibility. Recognition accuracy, false identifications and transfer to the Voynich manuscript remain unmeasured.

[French report](README.md) · [Offline verification](REPRODUCTION.md) · [Context in issue 77](https://github.com/alxbouchard/voynich-research/issues/77#issuecomment-8137417756)

## Intended positive and negative controls

If small plant illustrations share individual models with larger plates, a leaf-only reader and a root-only reader might independently select the same reference drawing. A popular distractor or a common botanical shape could attract both readers. The historical test would require 48 known targets present in a gallery of 131 Vienna drawings and 48 targets deliberately absent. The correct choice would have to be recovered jointly at least 24 times in the first arm, with at most one shared wrong choice there and none in the absent arm. Abstention was allowed. Two earlier examples from Florence and Oxford were development cases.

## Source and exposure

The [Purdue Herbal Images database](https://tulip.hort.purdue.edu/herbalimages/index.php) links illustrations in the Juliana Anicia Codex in Vienna (JAC) and the Codex Neapolitanus (NAP). They belong to the same historical tradition. The reference unit is a catalogue subject. This correspondence alone cannot establish a direct copying relationship or its direction.

In the archived tables, 383 JAC entries and 405 NAP entries with a key yield 350 unambiguous shared subjects. The targeted subjects of S90 and S138 excluded 148 shared subjects. Excluding entire Naples pages bearing a previously targeted subject, including those with no Vienna counterpart, removed 70 more pairs. This left 132 pairs on 66 Naples pages and 128 Vienna pages. No Vienna target page spans multiple Naples blocks. These are holdouts relative to specified target lists only. Some drawings may previously have appeared as distractors. The two books do not provide independent historical replications.

## What was actually done

- All 515 JPEGs matched their archived digests. A and B each inspected 132 NAP and 383 JAC drawings on 26 numbered sheets, in different shuffled orders without a key. Original lettering could remain visible. The task excluded identification and use of writing. Each reader required an intact attached leaf and a separable root, bulb or bundle with a visible ending. Uncertainty excluded an image. A numerical mark gives the approximate root boundary, measured from the top in five percentage point increments. Boundary differences did not change eligibility.
- A pair needed four positive votes. On the 132 common subjects, 112 Naples drawings and 90 Vienna drawings passed both readers. Exactly 31 pairs failed in Vienna only, 9 in Naples only and 11 in both. A alone would retain 91 pairs and B alone 89. They agreed on 114/132 pair decisions. Pooling their positive votes with an OR would change the frozen rule.
- Jointly usable pairs per Naples page were 0 on 12 pages, 1 on 31, 2 on 19 and 3 on 4. Exact subset enumeration gives a best whole-page split of 40 and 41, hence at most 40 per equal arm. The 246 usable JAC images exceed the numerical pool requirement of 179. The shortfall is in eligible pairs.
- Overall binary agreement was 459/515, with Cohen’s κ of 0.7104. The two root boundaries differed by more than ten percentage points on 4 of 358 jointly retained images. Removing one Naples page at a time gives 60.5–62.8% pair retention. The 2.5th and 97.5th percentiles from 20,000 resamples of Naples pages are 52.9% and 69.4%. This describes sensitivity within a fixed inventory. The pages were not a random sample of historical herbals.
- A third agent implemented a separate recount before receiving any votes. Two programs agree on all 515 images, 132 paired subjects, 66 page blocks and the stop decision. All five agents used separate sessions of the same model. Shared model errors and differences in display resolution remain possible. This was an organizational blind. Readers did not receive the key or other readers’ decisions. It was not a technical isolation experiment.

## Follow-up on the digital frame

After freezing the primary result, two fresh readers, C and D, [inspected 54 original JPEGs](CADRAGE.md). The comparison included 27 images rejected by both primary readers for the root alone, and 27 jointly accepted images sampled to match the book counts (19 JAC and 8 NAP per group). Both readers saw a clear interruption at the image edge in 12/27 rejected cases and 0/27 accepted cases. The two groups were selected on earlier ratings, so this cannot estimate prevalence or accuracy. One discrepancy is [Naples 9, right](https://tulip.hort.purdue.edu/herbalimages/data/images/nap_9r.jpg), where both new readers saw space below the tips. The primary votes stand.

The 12 interrupted images map to 11 subjects. Both images of subject 295 were flagged. Three other subjects still fail on the opposite drawing. If all 12 flagged files alone became usable, at most eight additional pairs could pass, bringing the total to **89**. The existence of additional lines on the original folio is unverified. [Inspect the 11 cases](results/frame_cases.csv).

## Decision

No recognition masks or evaluation gallery were constructed. No recognition or transfer simulations and no Voynich comparisons were run. New material would need at least 15 additional qualifying pairs under the same rules, enough separate pages and successful isolation of the organs. The planned recognition and transfer controls would still have to pass before any claim about graphic reuse.

[Pair decisions](results/pairs.csv) · [Image receipts](results/images.csv) · [Page blocks](results/pages.csv) · [Full counts](results/screen.json) · [Second recount](audit22.py)

Credit for the referenced image database belongs to Purdue University, Jules Janick, Anna Whipkey and John Stolarczyk. No scans or contact sheets are redistributed.
