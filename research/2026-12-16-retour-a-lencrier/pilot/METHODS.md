# Can a dry scan reveal a fresh dip?

**Prospective protocol v1.1 · 16 December 2026 · Modern materials only**

The [writer sheet and private keeper log](Voynich-Quill-Pilot-EN-v1.1.pdf) are designed for one short session. [Study 161](../RAPPORT.md) stopped because its quill profile failed a preliminary control. A separate brush example involved deliberate contrast. Neither result licenses a claim about medieval ink. This folder supplies a prospective test. It contains zero participant observations. The repository count remains at 161.

## Decisions before collecting a page

1. **What would make us stop?** Failure to separate ink from background on either development sheet stops the procedure before any key is opened. If the development dip check fails for either writer, keep all validation scans closed. If the complete validation fails either primary target, retire this rule for these conditions. No adjustment on the six validation sheets.
2. **What would favor the proposed rule?** Given four candidate positions per set, a fixed darkening score should identify real dips across writers, beat the simulated pause and survive a check against real pause durations. A positive result advances one modern method to a new experiment with unknown positions and dip-free passages. It cannot by itself distinguish physical mechanisms or show that every dip is detectable.
3. **Can the evidence answer the question now?** No. We need paired films and scans from eight distinct consenting writers, separate roles, a prospective record of assignments and witnessed predictions. Unit tests and brush images cannot satisfy that requirement.

## Enrollment and concealment

The coordinator agrees on private handling, intended use, withdrawal, retention and deletion with each writer and helper before recording. Do not collect files in public replies. Keep written permissions and the identity register outside the analysis directory. Participants keep control of their originals. Use random 12-hex-digit session IDs without initials or dates. Do not put actual study data in this repository.

Before viewing a scan assign eight distinct adult writers to two development slots D1–D2 and six reserved slots V1–V6. Register the roster, protocol revision and exact software environment with a witness. Assign slots independently of expected contrast. Do not allow a writer in two slots, even with a new pen. Record every attempt, its slot, private reason codes and eligibility decision in a coordinator ledger. Retain the first eligible attempt per person, determined before scoring. An attempt with a leaked order cannot be used for blind scoring. If a leak or substitution affects a locked batch, invalidate the batch. Do not replace a person because of contrast, handwriting or outcome. Aggregate counts of ineligible attempts and withdrawals without identities. A missing writer leaves the stage incomplete.

A helper draws the slips, a keeper verifies the complete recording, a reader sees only neutral scans, and a witness stores the original files and hashes before keys are opened. The helper can keep the film. When the helper also reviews it, record that fact. Conceal the draw column while entering the observed gestures from the video. Resolve uncertainty as ineligible rather than guessing from the scan. An independent review may be claimed only if it happened. Prevent the reader from accessing films, names, allocation slips, key files, timing, extra metadata or filenames that encode actions. Hashing helps detect changes. It cannot prevent deliberate communication or certify a human review.

## Page and ground truth

Use a fresh, unruled animal parchment sheet, a bird-feather quill, dark ink, one nib and a continuous overhead film. Keep the page, pen tip and inkwell in view, including near the rim so a sham can be distinguished. Use a stable camera without audio or identifying details. Allow a practice run separately. Record nib, ink, surface, side, scan settings, video time base and any problems. Use the same direction and usual letterforms throughout. The arbitrary words *luna nova* keep the shapes roughly comparable.

Four sets of four lines. Leave extra space between sets. Every line starts with a standard dip just before *luna*. The helper shuffles four indistinguishable folded slips at every set boundary. Draw only after the first word, silently signal the action and remove the slip until the next set. The fourth action can be inferred. Preserve the draw order and the observed action in separate columns.

| Code | Between the words |
|---|---|
| A | Dip once and resume at the original angle. |
| B | Reproduce the path of A, stopping above the ink without contact. |
| C | Roll the shaft slightly and write at the changed angle without dipping. |
| D | Retrace the final stroke of *luna* once without dipping. |

Aim for the same five-second interval on all lines. Take video timestamps at first completion of *luna*, before any retrace, and first nib contact for *nova*. Include drawing the slip and retouch time. Record elapsed seconds with fractions on paper and convert to integer milliseconds, rounded once to the nearest millisecond, for the key. Keep frame references privately when available. Report actual gaps. No exclusion by duration. No rescue dips, erased lines or dropped faint strokes. If no ink appears, preserve the line's place in the sequence. A visible movement with a dry pen remains eligible.

Exclude a whole session before analysis for practice paper, nonconforming setup, missing permission, unreadable film, uncertain action, missed, extra or mismatched gesture, invalid shuffle, leaked answers or missing records. If uncertain which blank line is which, keep all 16 physical slots and flag genuinely unavailable words as missing. Do not infer the gesture from darkness. Log any reason for repetition, use a new random ID and retain both records subject to consent. The keeper certifies eligibility separately. Code cannot review a film for the keeper.

## Optical procedure fixed before participant data

Scan in colour at a true optical resolution of at least 600 ppi, square pixels, automatic contrast and sharpening off. Retain the source. Use one lossless, upright, 8-bit RGB PNG or TIFF derivative per page, no names or metadata, no editing of strokes. The keeper verifies the scale and removes identifying metadata before sealing this exact copy. Record any conversion. No user-supplied scan or film belongs in a pull request.

A reader blind to actions marks axis-aligned word boxes using the top-left image origin, inclusive left and top and exclusive right and bottom, in native pixels. Use the entire visible word, including any final retrace, with a small even margin of bare surface, about 1 mm where possible. Keep within the line and split the word gap at its midpoint. Never select only the darkest portion. Where a stroke is invisible, use the corresponding physical word area on that row, matching adjacent rows, and record uncertainty. Preserve the geometric line order and non-overlap. The method assumes two left-to-right words with overlapping vertical spans. Geometric problems are recorded before running the code. A correctly logged page which cannot be boxed under this rule stops the procedure as a measurement failure. Do not silently substitute an easier page.

On each development page also mark 20 blank and 20 clear-stroke squares of edge round(48 × ppi / 600) pixels, disjoint from one another. They may overlap word boxes. Before any extraction, split the page into four bands corresponding to the four sets. In each band mark five blank samples distributed across the left and right margins, interline and interword areas. Include natural background variation. Take five distinct visible stroke examples per band, one in each line and a fifth from the other word of the first line. Alternate the starting word across bands and use the first clear downstroke in writing order, avoiding subjective selection for darkness. If genuinely absent, take the first available clear stroke in the next word or line of the band, recording the exception and never reusing the same patch. Stop if twenty distinct clear examples cannot be found. This check does not measure sensitivity on weak or dry strokes. Have the witness retain the exact boxes and their hashes before scoring. Labels and positions can be reviewed for geometry before the freeze only.

[optics.py](optics.py) rescales each crop to 600 ppi with Pillow BOX if needed and converts it to 8-bit luminance with Pillow L. Take the lower sample at the 90th percentile as local light background P. If P < 80, report missing. Ink requires a luminance drop of at least 20% of P. A core pixel and its four immediate axial neighbours must all meet that condition. Ignore the outer one-pixel edge for core centres. Fewer than eight core pixels gives a missing reading. Apply this same rule to the 40 control squares and to words.

The primary word value is the median core drop divided by P, rounded to the nearest millionth. The line score is the value for *nova* minus the value for *luna*, in integer millionths. Larger values favor a dip. No fitting or adjustment by row, slot, set number or ink type. Refer to [the implementation](optics.py) for exact rounding. The constants are prospective choices. We have no estimate of their detection power on actual parchment.

## Gates and interpretation

* **Filter.** Require ≥19/20 correctly rejected blanks and ≥19/20 detected ink patches **separately on each development page**. Failure ends the procedure before action keys. No pooling.
* **Development.** Require ≥3/4 sets correct on each of the two filmed pages. Do not treat development as validation. A software change, a box change after locking or a failed gate precludes releasing the six pages under this protocol.
* **Validation.** Open the six clean scans only following a witnessed development pass. Freeze one complete file with the 96 scores or explicit abstentions, all 24 choices or no-choice entries, diagnostic values, receipt hashes and code identity before receiving any validation answers. Require ≥3/4 correct sets in ≥5/6 writers **and** A strictly higher than B in ≥19/24 sets. These are joint practical targets on the same data. They are not independent tests or population error estimates.

A set is correct only if A is the unique maximum of its four scores. A top tie scores zero. A tie elsewhere can coexist with a win. A tie between A and B never wins the paired comparison. A top tie with C or D can still yield A > B. A missing primary score anywhere in a set costs both the top choice and the paired win. Report the denominator unchanged. Uniform guessing has probability 1/4 for one set under concealed uniform allocations. A correct forced choice cannot measure false alerts when no dip occurred.

The longest actual interval among four is a prespecified competitor. If it also reaches ≥3/4 in ≥5/6, label any primary pass **timing confounded**. Use strict unique maxima here too. Record all actual intervals. A failure of that single timing rule does not eliminate smaller duration effects.

Two descriptive diagnostics use the same top-choice rule. Compare the change in apparent width, defined as twice the thresholded area over its four-connected exposed perimeter with zero padding, rounded to 0.001 of a 600-ppi pixel. Also try the negative darkness of the left half of *luna*, well before the action and away from the usual retouch, to flag anticipation or uneven starting load. Report their performance and the fourth-row pattern separately. For a descriptive first-three check, omit sets with the dip in position four. In the remainder, require A to strictly beat both other scores among the first three, with no missing value in those three. Keep the four-way primary denominator unchanged even if the fourth action was predictable. The left half can still be affected by long final strokes. If width does as well, a darkness-specific mechanism has not been demonstrated. A successful pre-action rule requires a future design that conceals the fourth draw. Neither diagnostic can rescue a failed primary test.

## What a failure or a pass means

Missing data, compromised concealment and a failed test on complete data are different outcomes. Logs, code, settings and receipts must be checked independently of the reported score. A failure here would reject this rule in these conditions. It would leave other physical processes open. Even success would warrant only a second modern study of freely written passages, new people, unknown event positions, pages without refills and errors per page. A separate historical validation would still be needed before scoring any Voynich page. No linguistic or intentional inference follows from this experiment.

See the [offline procedure](RUN.md) and [French decision note](DECISIONS.md).
