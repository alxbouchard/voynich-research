# Comparing the two faces of a leaf at APUG

This is a targeted, exploratory examination of historical correspondence. The 353–354 and 127 record pages, the facsimiles, their editorial labels and both sides of the coin drawing on 142 were already seen. This note precedes computation. All choices below apply to both halves of the record. This is an internal check, with no claim of blind validation.

**Question.** Can the faint lines in the lower half of 354r be located by the address on 354v? As a positive control use 142r–v in the 1652 Scafili letter. It has strong marks including two unequal coin faces on one side and a faint image on the other. As a second comparison use Marci’s 127r–v. A matching impression may be visible by transmission or ink penetration. No inference about the chemical process or the presence of a separate enclosure follows from the measurement.

**Inputs.** Extract the embedded JPEGs with Poppler `pdfimages -j`, not web previews. Define rectangles in pixels of the more legible face in the original orientation with zero-based upper left and exclusive upper bounds. Split vertically in the middle by x, without using any contrast on the weaker face to tune the split.

| Letter | More legible | Fainter | x range | y range |
|---|---|---|---|---|
| Scafili, coin and caption | 142r | 142v | 224–1164 | 766–1350 |
| Marci, upper body | 127r | 127v | 385–1385 | 115–900 |
| Baresch, address | 354v | 354r | 360–1060 | 1110–1440 |

**Measurement.** Green channel at native scale. Difference of Gaussian means with standard deviations 20 and 3 pixels to suppress slow lighting gradients and very fine texture. Bound the effect of a few spots by clipping each whole face to four standard deviations, same prescription for both. Compare each half to a corresponding region on the other side. Reverse left and right about the centre of the frame, allowing for differences in frame width. Search residual translations up to 64 pixels in each axis. No rescaling, rotation fitting or warping. Repeat the same search for three competing orientations, identity, top–bottom and 180°. Also compare each target with the two unrelated reference leaves using all four orientations and a centred position in frame coordinates. All negatives receive the same search budget.

**Decision.** For a positive call require both halves to select the left–right reflection, to exceed the best wrong orientation and unrelated leaf for that half, and to reach a normalized correlation of at least 0.20 in each half. Require displacements in the two halves to agree within 24 px per axis, and positive correlation above 0.10 on each half when applying the other half’s displacement. Test the Scafili control first. If it fails, report all measurements but make no positive calls from this procedure. A failure does not show that a trace is independent text. The numerical thresholds are practical screens chosen after seeing the pages. No significance, population sensitivity or independence across neighbouring patches is assumed.

**Scope.** No attempt to recover erased text, enhance the photographs for publication or identify writing from other manuscripts. Report any clearly visible independent inscription even if a mirrored feature matches. Distinguish the editorial status of the page, the inspection of the photograph and any numerical support.

## Geometric correction before the first output

The initial bounds check stopped on the unrelated comparison of the tall Marci sheet with the shorter Scafili sheet. Centring the complete frames would place the top edge of the source patch above the smaller image. For comparisons between different leaves only, clamp the predicted search centre to the nearest location that allows the full ±64 px grid without padding. Preserve both patch sizes, all displacements on the true pairs and all rules. The program halted before printing or saving any scores.
