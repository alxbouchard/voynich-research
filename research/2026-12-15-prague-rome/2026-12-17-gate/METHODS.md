# Rechecking two sides of APUG 557

**Documentary addendum of 17 December 2026.** [French findings](README.md) · [Plan written after viewing the pages](PLAN.md) · [File and page records](sources.csv) · [Numerical output](scores.csv)

## Evidence

The [GATE record for Baresh](https://gate.unigre.it/wiki/Baresh,_Georg) links the two letters. The index for 27 April 1639 maps PDF pages 1–4 to 353r, 353v, 354r, 354v. The index for 12 September 1640 maps pages 1–2 to 127r, 127v. The second PDF page is viewable even though the transcription link for 127v led to a missing page. GATE labels 354r as [without text](https://gate.unigre.it/w/index.php?title=Page:AKC_1639_04_27_557_353-354.pdf/3&oldid=168703). The file contains an actual photograph with folds, discolouration and show-through. Its right edge includes a very narrow strip of writing beyond the paper edge. I see no separate sample on that face.

All six views were inspected, along with four views of Scafili's letter of 4 December 1652. Its filename starts with **ACK**. The catalogue [changed its category](https://gate.unigre.it/w/index.php?diff=next&oldid=168700&title=Index:ACK_1652_12_04_568_141-142.pdf) from the Kircherian Museum to the Voynich manuscript. The [letter](https://gate.unigre.it/wiki/Index:ACK_1652_12_04_568_141-142.pdf) gives no identified chain of custody from Prague. Its drawing of two sides of a single coin provides a convenient example of show-through. Group membership alone does not establish provenance.

PDFs were rendered with Poppler. For the two newly located faces I also read the full native JPEGs. For 353r, 353v and 127r the details below are recorded in native JPEG pixels, upper-left origin, unrotated, x, y, width, height. The bounds denote inspection windows, not line or character segmentations.

| Face | Bounds | What was checked |
|---|---|---|
| 353r | 160, 1420, 1210, 625 | Earlier attempt, inference from silence, Moretus reporting arrival |
| 353v | 185, 290, 1200, 365 | Passage on secrecy, with a verb reading that differs from GATE |
| 353v | 170, 1360, 1185, 510 | Statement about enclosing a few lines, date and earlier biographical date |
| 127r | 310, 355, 1160, 630 | Note, context and date line |

For each of B1, B2, B3 and M1 in the [earlier inventory](../images.csv), the corresponding GATE JPEG has the same dimensions and a different SHA-256. These are the same four folio sides, regardless of encoding. The previous [negative retrieval log](../unseen.csv) applies only to the queries at the time. No in-person examination, microfilm inspection, new independent Latin edition, or communication with the archive took place. The [earlier interpretation](../LECTURE_353V.md) remains a working hypothesis. The date in the [unproofread transcription](https://gate.unigre.it/w/index.php?title=Page:AKC_1640_09_12_557_127.pdf/1&oldid=168719) conflicts with the 1640 index date and my reading of the image. The edition's table of contents lists 1640. I did not read its pages 72–77.

## Reproduction

Obtain the [Baresch PDF](https://gate.unigre.it/w/images/c/cb/AKC_1639_04_27_557_353-354.pdf), [Marci PDF](https://gate.unigre.it/w/images/a/a1/AKC_1640_09_12_557_127.pdf) and [Scafili PDF](https://gate.unigre.it/w/images/3/3f/ACK_1652_12_04_568_141-142.pdf) from GATE for study. Save them as `b39.pdf`, `m40.pdf` and `s52.pdf` respectively in a separate directory. Consult [GATE's terms](https://gate.unigre.it/wiki/Copyrights). The Historical Archives of the Pontifical Gregorian University hold image rights. We redistribute no facsimiles. [sources.csv](sources.csv) records the PDF sizes and hashes, SHA-256 of each extracted JPEG, original page numbers and wiki revision IDs. A missing transcript ID for 127v refers to the wiki only.

From this folder, point `INPUTS` to that directory. No network is used by either script. Poppler's `pdfimages -j` extracts the embedded JPEGs without resampling. Scripts check digests before scoring. A changed input requires inspection, not automatic replacement of expected hashes.

```sh
python3 -B compare_faces.py "$INPUTS" > "$INPUTS/check.csv"
diff -u scores.csv "$INPUTS/check.csv"
python3 -B check_opencv.py "$INPUTS"
```

The first two commands need Python, NumPy, Pillow and Poppler. The last command is an optional second implementation using OpenCV for numerical checks. Use a separate output path if `check.csv` already exists. The recorded environment used Poppler 26.07.0, CPython 3.12.16 with NumPy 2.3.5 and Pillow 13.0.0. A second run with CPython 3.14.6, NumPy 2.4.6 and Pillow 12.2.0 produced the same six-decimal CSV. The OpenCV 4.13.0 check recovered the same nine displacements. Its largest absolute difference from the rounded scores was below 0.000001. Both implementations were prepared by the same AI assistant (OpenAI Codex). This is a software cross-check on the same data. No third-party reader was involved.

## Interpretation and limits

The [local plan commit](https://github.com/alxbouchard/voynich-research/commit/a684b844f8267f67d66d50dcdb513fbc2a2732ce) preceded the numerical comparison, after visual inspection of all ten views. The regions were selected to test a visible effect. Each matched pair consists of the paler side and the opposite side of the same physical leaf. The reversed view of an unrelated text (353r) and an unreflected view of the paired face have the same translation budget as the reflected paired face. The 142v coin control is evaluated first. A nonpositive score or failure to beat either comparator in the lower band would halt the optical check at this stage.

The scripts convert RGB to an equal-weight channel average, centre the opposite page horizontally, keep the top edge fixed and average non-overlapping 4 × 4 pixel blocks. A 15 × 15 block local mean is subtracted to reduce gradual lighting differences. For each comparison independently, a 41 × 41 grid of displacements is searched for maximum Pearson correlation in the upper band. For ties the main script takes the first position scanning by increasing y then x. In the CSV, dx and dy are added to the compared face coordinates after reflection, if applicable, and centring. One translation is carried down to the lower band unchanged. The lower band was not used to fit the displacement, but it was viewed before selecting the bands. Neighbouring filtered pixels can share local background information. No independent sample count, accuracy estimate, or significance test is implied.

The selected pale regions align best with the horizontal reflection of their own opposite side. The calculation does not attempt to reconstruct all traces or identify the cause of faint marks elsewhere. It cannot exclude erased writing, detect detached sheets, demonstrate a bifolium, or distinguish a true copy from an imitation. Receipt of the earlier communication discussed by Moretus does not verify delivery of anything enclosed with the later letter. No new decipherment test was run.
