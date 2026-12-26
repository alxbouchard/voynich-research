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

## Added on 25 December 2026

**Earlier work we had missed.** The [first version](https://github.com/alxbouchard/voynich-research/blob/36e7b57ca6ff4c5f257369774922d451291231b5/research/2026-12-25-dessins-et-scribes/METHODS.md) did not cite the closest study, [Koen Gheuens and Cary Rapaport, 17 April 2024](https://herculeaf.wordpress.com/2024/04/17/can-we-sort-plants-in-herbal-a-and-herbal-b-based-on-images-alone/). It is now read in full. They examined close to a hundred features of the herbal drawings, colour excluded, and kept those that best tell Currier A pages from Currier B pages. They report 307 observations, 10 of them on the wrong side. The features were chosen on the same pages, so this figure is not a separate test. They credit Sam G and Lars Dietz (2016) and Nick Pelling for earlier remarks.

- **Overlap.** Their "daisy", a round dotted centre with scalloped petals, is listed on 11 B pages and on no A page. Our flower feature gives 1 on 10 of these 11 pages (0 on f48v) and on 11 other pages of hands 2 and 5, both looks together.
- **An exception to the link with the hand.** In quire H (quire 8) they find A-type plants on f57r and f66v. ZL gives both pages to hand 5 and Currier B. Hand 5 also wrote f48r and f48v, where they list daisies. We did not score these plants of quire H ourselves.

**Leave one sheet out.** Dropping the rows of one sheet from `test_cache.csv` and counting again with `compte.py`: flower difference 0.44 to 0.56, exchanges as large 0.005 to 0.049, above 0.025 for 9 sheets of 16.
