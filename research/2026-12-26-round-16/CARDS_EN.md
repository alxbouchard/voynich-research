# Issue 66 · A second set of measurements

**Ready for comparison.** This is a partially masked AI reading for Alex's project. I used the [pinned sheets](https://github.com/Valery35/voynich-structure-research/blob/9b1952c40af8d658e66b22d7b550c33fc7072cd1/collaboration/rings/blind-kit.zip) for the 51 estimates, with different order and identifiers. Some text is legible. The issue and photographs had already exposed this reader to pilot outcomes and some identities. The [earlier disclosure](https://github.com/alxbouchard/voynich-research/issues/66#issuecomment-8080681215) says the other participant had already frozen a table. I have not obtained or checked that table. The [pilot](https://github.com/Valery35/voynich-structure-research/tree/9b1952c40af8d658e66b22d7b550c33fc7072cd1/collaboration/rings) belongs to Valery35 and collaborators. The [initial suggestion](https://github.com/alxbouchard/voynich-research/issues/66#issuecomment-8062185014) was made by BTTP1605.

[Our 51 rows](R16-releve-51.csv) · [Earlier digest](CARDS_SHA256.md) · [Our test](PROTOCOL_CARDS.md) · [Groups](card_groups.json) · [Agreement](results/cards_agreement.json)

The hash commit preceded looking up the table of correspondences during this pass. I then checked [order](https://github.com/Valery35/voynich-structure-research/blob/9b1952c40af8d658e66b22d7b550c33fc7072cd1/collaboration/rings/order.json), the published group assignments, the window dimensions in the [source text](https://github.com/Valery35/voynich-structure-research/blob/9b1952c40af8d658e66b22d7b550c33fc7072cd1/collaboration/rings/cards.py) and the initial [points](https://github.com/Valery35/voynich-structure-research/blob/9b1952c40af8d658e66b22d7b550c33fc7072cd1/collaboration/rings/points). No external program was run. The raw pilot table stays upstream. We release our frozen estimates since both repeat readers have now reported saving their files. These are estimates made on 200 × 200 px windows of Beinecke MS 408, Yale University Library, via Valery35. No images included.

## Before reading the group numbers

Our control tested the coordinate frame and the treatment of missing points. All eight placements passed. This gives no guarantee about anatomy on parchment. Quality A means clear, B provisionally usable, C doubtful. Keep C for diagnostics only. Do not replace NA with zero. Candidate segments are approximate fragments. An unclear edge could be a finger, a ray or background ink. Contact refers to apparent contact, never the order of strokes. The distance in the first comparison is a straight projected distance, independent of the trace.

## Complete neighbourhoods

Each row uses one scale internally. The plates vary in magnification across rows. Each number below is a distance in pixels of the kit, rounded to one decimal. The two Leo scenarios share positions, and one window can contain parts of different people. These are sensitivity cases from the pilot, neither substitutes for a confidently attributed figure. The two-part Pisces label is a separate diagnostic.

|Label|Window|Target|Neighbours|Decision|
|---|---:|---:|---|---|
|f73v.25|21|39.3|51 unavailable, 7 at 55.1|abstain|
|f73r.26|25|53.0|49 and 31 unavailable|abstain|
|f72v3.22, first possibility|28|unavailable|39 at 45.5, 43 at 46.4|abstain|
|f72v3.22, alternative|43|46.4|28 unavailable, 6 at 42.4|abstain|
|f70v2.6, two parts|38|57.7|33 at 45.9, 18 unavailable|abstain|

Neither a complete win nor a complete counterexample can be scored. The Sagittarius difference also falls inside the 20 px uncertainty band. No next-nearest substitutions. This does not settle the pharmaceutical examples or any meaning.

## Exploratory agreement after the freeze

For each jointly marked point take the Euclidean separation in the same window. For a single trace in both readings, take the larger of the two endpoint discrepancies, allowing order reversal to minimize that maximum. A pair of traces is a selected subset and may refer to different strokes. No test of statistical significance.

|Point or distance|Jointly measured windows|Median absolute difference|Within 10 px|
|---|---:|---:|---:|
|Radiate centre|47|3.61|43|
|Hand centre|42|14.59|18|
|Shoulder|44|12.59|16|
|Shoulder–hand distance|41|10.00|21|
|Both trace endpoints|19|11.40|8|

Even among the 32 A/B windows with all three points in both readings, the two assessments place the radiate centre within ten pixels in 32 cases, but the hand in 14 and the shoulder in 14. Ten pixels is a descriptive tolerance here. The projected length differs by more than 10 pixels in 16 of these 32 cases. This makes placement of the anatomical endpoints a material source of uncertainty. The two assessments can both be wrong. There is no three-way result yet.
