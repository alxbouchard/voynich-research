# Methods · Do the plant drawings change with the scribe?

[Report, in French](RAPPORT.md) · [Rule, in French](REGLE.md) · [Program](compte.py) · [First look](premier_regard.csv) · [Masked test](test_cache.csv)

**Status.** Small and exploratory. The rule of the masked test was written before its pages were viewed for scoring, but was not published beforehand. Several of these pages had been opened earlier in the project for other questions.

**Pages.** Quires D to G, 16 folded sheets, four pages each. Hands are Lisa Fagin Davis's attribution, as recorded in the ZL transcription: hand 1 on ten sheets, hand 2 on D2, E1, E2, F3, G2, hand 5 on F1. Hand 1 is Currier A here and the others Currier B, so hand and variety cannot be separated. Photographs: Beinecke Library, Yale; the `image_yale` column gives the image number in the library's IIIF service. No image is copied here.

**First look.** Two pages per sheet, shuffled, whole page visible, scored by the assistant that asked the question. Six features were chosen after seeing the pages. Not blind.

**Masked test.** The other two pages of each sheet. The same assistant, who knew the pages, drew one rectangle around the clearest flower head or cluster and one around the root, in units of a page resized to 470 × 670 (`*_cadre`, left, top, right, bottom). Two pages show no flower (f25v, f47r). Flower crops have rounded corners on grey. Scraps of writing remain in some. The green ring of f28v was cropped as a flower, a doubtful choice; the reader gave it 0.

**Reader.** One fresh AI instance saw six sheets of labelled crops and nothing else. It was asked for 1 if a flower carries "at least eight small repeated elements packed close together into a ball, a crown/ring or scales", and 1 if a root shows "eight or more separate strands/branches (tips)", with `?` for hesitation. It was not told the subject, the hands or the question.

**Count.** Mean per sheet, then hands 2 and 5 minus hand 1. Chance: all 576 exchanges of sheets inside each quire. Rule: *found* if at most 2.5 % of the exchanges do as well in the expected direction, feature by feature.

| | Hands 2, 5 | Hand 1 | Difference | Exchanges as large |
|---|---:|---:|---:|---:|
| Flower | 10/12 | 6/18 | 0.48 | 0.017, *found* |
| … without `?` | 8/10 | 5/11 | 0.31 | 0.125 |
| Root | 10/12 | 11/20 | 0.28 | 0.146, *not found* |
| … without `?` | 10/11 | 9/16 | 0.36 | 0.073 |

The first look gave 11/12 against 4/20 for the flowers and 10/12 against 6/20 for the roots.

**Limits.** Same sheets in both looks, one reader, crops made with knowledge of the hands, one sheet for hand 5. The test cannot count illustrators, nor tell different people from one person working at different times or from different models. Earlier work: [study 138](../2026-12-15-feuilles-et-ombelles/METHODS.md) coded leaves and flower clusters for another question and could not compare them at constant hand.
