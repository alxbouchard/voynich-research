# Reconstructing the numbered Turkish prose lines

This package prepares an in-memory collection of numbered lines from two manuscript witnesses. Its only command-line output is an audit of source identity, coordinates and selection. It contains no transcribed passages or lexical statistics.

## Reproduction

Use Python 3.10 or later with Poppler's `pdftotext` and `pdfimages` on a POSIX path. The recorded extraction used Poppler 26.07.0. Save the three linked PDFs in a local directory under the filenames below. The examples assume that directory is `../ata` and that the current directory contains this module.

```sh
python3 -B lines130.py --pdf-dir ../ata --audit audit130.local.json
LINES130_PDF_DIR=../ata python3 -B -m unittest -v test_lines130
```

Omitting `--audit` prints the structural JSON to standard output. The tests use `resultats/audit130.json` as a fixed reference. Keep that file separate from the regenerated output. Without `LINES130_PDF_DIR` the six synthetic tests run and the five PDF tests are skipped.

The program hashes each complete PDF for identification. Both Poppler commands are restricted to the inclusive PDF page windows below. The program checks the raw SHA-256 of the UTF-8 `pdftotext -layout` output, including form feeds, and the exact pages containing rasters reported by `pdfimages -list`. A mismatch stops the run before any source contributes a line. Check extraction differences before changing a digest. The three local text excerpts agreed byte for byte with the fresh Poppler output during preparation. They are unnecessary for reproduction.

## Sources and units

| Local PDF and thesis | Witness | PDF pages | Printed pages | Manuscript faces |
|---|---|---:|---:|---|
| [okun.pdf · Zahide Okun, 2015](https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/4D/D0398CDD-3CE4-9646-90DA-D0878BAA9E06.pdf) | Medical | 91–296 | 77–282 | 1b–203b |
| [tosun.pdf · Mustafa Tosun, 2015](https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/2C/EC320199-96AD-854C-A707-05EB6EF23F9D.pdf) | History | 87–112 | 75–100 | 121b–151a |
| [simsek.pdf · Meltem Şimşek, 2016](https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/1A/F75731F7-4432-DC41-90BD-F38305BF0EC0.pdf) | History | 96–123 | 84–111 | 241b–271a |

Okun edits the medical *Kitāb-ı Keḥḥāl-nāme-i Nūrü’l-ʿUyūn* (Ali Emiri Tıb 254). Tosun and Şimşek edit disjoint portions of the same Turkish *Kitâbu Behçeti’t-Tevârîh* (Beyazıt, Veliyüddin Efendi 2342–2343). Keep the two history excerpts together when counting independent witnesses. Keep the editor identifier in every coordinate. The dates above refer to the theses. They cannot independently date the physical copies.

The observational unit is the line identified by its transcription marker. The labels follow the editors' readings of the manuscripts. The sample review checks those labels on the typeset pages. It cannot certify the placement of every token against a manuscript photograph. Editorial spelling, word spacing and interpretation of marginal additions survive this procedure.

## Python interface

```python
from lines130 import iter_lines, normalize_word, audit

rows = iter_lines("../ata")
metadata = audit("../ata")
assert normalize_word("AĀEĖKḲĶ") == "aāeėkḳķ"
```

`iter_lines(pdf_dir)` validates all three inputs and yields immutable `Line` records in editor and source order. `audit(pdf_dir)` returns the corresponding structural dictionary. Both read the PDFs locally.

| Field | Meaning |
|---|---|
| `author` | Thesis editor key `okun`, `tosun` or `simsek` |
| `witness` | `medical` or `history` |
| `pdf_page`, `pdf_end` | One-based PDF page with the line marker and final page with line material, inclusive |
| `face` | Editor's folio and side as a string, for example `"6b"` |
| `line` | Printed manuscript line number as an integer |
| `words` | Tuple of normalized whitespace tokens |
| `face_has_image` | Whether any page from the face label to its last line contains a raster. Each retained line's own pages are image-free. |

Use `(author, face, line)` as the unique key. Filtering leaves gaps. A pair of consecutive returned rows need not be consecutive manuscript lines. A stricter page policy can remove retained rows with `face_has_image` set. The original numbering and primary inclusion decisions remain unchanged.

## Extraction and review rules

1. **Page structure.** Validate and remove each printed footer. Start at the first expected bracketed face, excluding chapter matter before it. Trim notes from the first unindented, standalone note number. Review exceptions on Okun p. 103 and Şimşek p. 115 where earlier notes continue, and Şimşek p. 113 where a note begins before its extracted numeral. On Tosun p. 94 the standalone 98 in the body precedes the footnote area beginning with 97. Validate the complete sequences 45–86, 94–129 and 119–136 in the footnotes and again in the body. An additional 129 on Tosun p. 100, 138a/11, is omitted only from this cross-check. That line is on a masked page.
2. **Physical boundaries.** A bracketed face label changes the active folio side. A parenthesized integer begins a line. A following marker closes it. Printed wraps and page breaks inside one numbered line contribute whitespace. Both pages are recorded when a line continues. Preserve zero-padded numbers as integers. Reject unexpected material between a face label and its first marker, apart from the known opening ellipsis on Tosun p. 87.
3. **Numbering.** Check every consecutive face label and the full marker sequence before filtering lines. Require exactly 1 through 15 in order for inclusion. Exclude even plausibly complete exceptional faces under this uniform rule. On Okun, 1b has 13 markers, 73a is reordered, 93b skips 11, 203a has 17 markers and 203b has 10. Tosun 130b skips 12 and 143a skips 7. Şimşek 261a skips 8. Any new deviation aborts the run. There is no renumbering or reconstruction of missing material.
4. **Raster gaps.** Exclude each line touching any page that contains a raster, including a line continuing into or out of such a page. Also exclude a line whose terminating marker is on a raster page even if no intervening text was extracted there. A silent image may precede that marker. The all-raster rule is deliberately conservative and may exclude incidental images. Structural numbering is still checked on those pages.
5. **Prose selection.** Explicit coordinate lists in `lines130.py` mask lines intersecting direct quotations, identified attributed passages and labelled verse, including interiors without quotation marks. Review extends across page boundaries. An unmatched or nested quote can lead to a wider exclusion through a sentence or section boundary. Guard checks cover quote delimiters and explicit verse labels. Exclude the initial medical inventory, runs of enumerated chapter contents and marked alphabetical headings. The remaining unversified material can include running headings, recipes, names, narrative reports and technical phrases. Unmarked borrowings and silent editorial changes may remain.
6. **Uncertain joins.** Exclude both lines at a signalled manuscript break, including a break across faces. A terminal dash or unresolved apostrophe, or a leading dash on the following line, triggers this rule. Reject separated dashes even inside a line because a printed wrap, a parenthetical aside and a hyphenated element can look alike. Reject numeric note calls, editorial brackets, ellipses, question marks, quote marks and unresolved tokens. Discard the whole line when a token fails. Review masks also cover Okun 105b/15–106a/1, Tosun 121b/1 and 135b/10, and Şimşek 271a/15.

The page and line masks were prepared from layout, source markers and editorial content without testing a word-ending or rhyme hypothesis. They trade coverage for fewer uncertain boundaries. The retained lines form a selected sample of each edition.

## Normalization

`normalize_word(token)` accepts one token. It strips peripheral sentence punctuation, composes Unicode to NFC, converts `I` to `ı` and `İ` to `i`, applies lowercase and composes again. It maps a right typographic apostrophe to an ASCII apostrophe. An initial apostrophe attached to a letter is permitted, as in Şimşek's transcription. Internal attached apostrophes and hyphens are retained. Letters such as `ʿ`, `ʾ` and `ǿ` remain distinct. The contrasts `a/ā`, `e/ė/ē`, `ı/i/ī/į` and `k/ḳ/ķ` survive. There is no dictionary correction, stemming or equivalence between editors' alphabets.

A token with whitespace, a digit, a dangling join or unsupported punctuation raises `ValueError`. The line filter runs before token normalization and is stricter about uncertainty. It skips isolated sentence punctuation when splitting on whitespace. An otherwise clean token on the far side of a doubtful word cannot rescue the line.

## Structural audit

| Editor | Faces inspected | Numbered lines | PDF pages with rasters | Faces contributing | Lines retained | Retained across PDF pages | Retained on faces with a raster elsewhere |
|---|---:|---:|---:|---:|---:|---:|---:|
| Okun | 405 | 6,069 | 52 | 325 | 3,840 | 78 | 483 |
| Tosun | 60 | 898 | 11 | 37 | 278 | 3 | 50 |
| Şimşek | 60 | 899 | 3 | 54 | 429 | 8 | 9 |
| Total | 525 | 7,866 | 66 | 416 | 4,547 | 89 | 542 |

The primary sample consists of 3,840 medical lines and 707 history lines. The audit reports `exclusions_first_reason` for mutually exclusive accounting. Its sum plus retained lines equals the number of observed markers. `flags_including_overlaps` counts all applicable structural flags. Token validation runs only after structural clearance, so the unresolved-token flag applies only to rows reaching that step. Per-face lists contain the retained original line numbers.

## Spot checks against rendered thesis pages

| Pages and manuscript labels | Observation |
|---|---|
| Okun pp. 95–96, 6b/8 | One numbered line continues before marker 9. Both PDF pages are recorded. |
| Okun p. 98, 9a/6–8 | A visible split straddles marker 7. Lines 6 and 7 are excluded and line 8 survives. |
| Okun p. 165, 73a and note 66 | The editor explains the rearrangement. The face is excluded as a unit. |
| Okun pp. 187–188, 93b | The visible labels jump from 10 to 12 across the page break. |
| Tosun p. 94, 130b–131a | Embedded script images interrupt the body. The early 98 is above note 97. |
| Tosun pp. 102–103, 141a/6 and 141a/11 | Line 6 spans the page break. The proper name on line 11 does not introduce a verse. |
| Tosun pp. 111–112, 151a/7–15 | The verse heading on p. 111 also governs the continuation on the image-free p. 112. |
| Şimşek pp. 97–98, 242b/12–14 | Line 12 spans the break. Line 13 is intact. Line 14 carries a note call. |
| Şimşek pp. 113 and 115 | Page 113 skips marker 8 on 261a and includes raster text. Page 115 carries an earlier footnote below the rule. |
| Şimşek p. 123, 271a/15 | The excerpt ends with an ellipsis, excluding this line. |

The regression fixtures record identifiers, page spans and token counts for six visually checked lines. They include no text from those lines. The public PDFs remain with the source institution.
