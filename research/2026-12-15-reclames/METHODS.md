# 148 · Looking for catchwords on surviving surfaces

[French findings](RAPPORT.md) · [Decision plan](PROTOCOLE.md) · [Secondary check](superposition.md) · [Detailed visual record](resultats/PHOTOS.md)

## Design

A catchword can externally anchor two copies of the same writing even before its language is known. Sources for the distinction between catchwords and numbers are the [IRHT](https://lemo.irht.cnrs.fr/45/enjeux-scientifiques.htm) and [Leiden](https://digmanclass.universiteitleiden.nl/glossary/). The question is whether such a pair survives at the lower edge and at the next opening. The photographic sequence, the present order of leaves and the order when the text was copied are different variables. We make no assumption that the third can be reconstructed from the first.

The protocol was committed before the survey. One AI reader performed the visual work, including prior work with some of these images and familiarity with the marks and marginalia. In [Munich Cgm 730](https://kdih.badw.de/datenbank/handschrift/87/1/8), scans 176–177 were a known example and excluded. Every even scan from 124 to 174 was inspected in a 920-pixel rendition, bottom quarter, followed by recording [all calls](munich.csv). Each selected scan gets seven alternatives sampled deterministically from the remaining scans by ascending SHA-256 of `alt{query}_{even}`. The eight odd scans are ordered by ascending SHA-256 of `slot{query}_{odd}`. Letters A–H are assigned in order. At image width 920 the rectangle from x 80 to 663 and y 6.6% to 19% of height excludes the outer foliation. The choices were [recorded](answers.csv) before consulting the key. The foil pool overlaps and the sample is tiny. This checks feasibility in a legible book, with known letter shapes and an easier writing system. One successful match was required. These are catches in the order of the scans. We have not verified physical sewing through every gathering of Cgm 730.

On the [204-photo inventory](../2026-12-15-encre-seule/inventory.csv) we selected every row whose page description includes a verso, plus f67r and f103r. This gives 109 + 2 separate photographs, including partial views and multiple openings. The 102 represented verso numbers are verified against missing leaves. They describe visible areas, not guaranteed coverage of every folded flap or original edge. Each bottom quarter was displayed as a complete strip fitting in 2440 × 345 pixels. [Screening notes](versos.csv) were committed at this point. A count of 15 of 17 already documented marks was required as a visibility check, not a blinded detection task. [Collation](collation.csv) comes from [Davis](https://manuscriptroadtrip.wordpress.com/2025/01/19/voynich-codicology/) and [Zandbergen](https://www.voynich.nu/descr.html) with individual links in [gatherings.csv](resultats/gatherings.csv). The 14 bridges count intact nominal transitions between consecutive numbered positions, not 14 clear opening words, independent trials or original joins. No opening was nominated by reordering the manuscript.

The 44 [windows](windows.csv) in panel coordinates are mapped by separate horizontal and vertical ratios to floor/ceiling bounds in source space, including the top offset. The 44 [judgments](details.csv) follow native inspection and review of potential successors. Those checks also include 20 [upper 30% strips](resultats/tops.csv), with two photos already in the lower set. The first running text on f100r is below that strip and was checked in the transcriptions. No claim of independent confirmation from two related transcriptions. [IVTFF](../../voynich_phase15/data/IVTFF_format.txt) categories include Pr for a roughly right-justified line, Lf for a plant-fragment label and L0 for a label not clearly near an element. In particular, the precise referent of a legend in the Rosettes is unknown. [Excerpts](resultats/readings.csv) preserve alternatives, editorial marks and empty rows for missing fRos loci in IT. The identification for d31 is tentative at best.

## Two views of one inscription

A spot check motivated by the apparent duplication uses high-pass shade, the positive part of the difference between grayscale images blurred with radii 10 px and 1 px. In each known pair of detail windows the left patch is used to estimate a similarity transform from the first to the second image. Translation was roughly initialized by eye. Local grid refinement uses bilinear interpolation and Pearson correlation. With origin at the left patch center the linear part has rows `(1+k, −t)` and `(t, 1+k)`. The [output](resultats/registration.csv) gives the two patches in local detail coordinates with exclusive right and bottom endpoints, dx, dy, k and t. Scores are also evaluated on the right patch without adjustment there. Comparisons shift the target 40 pixels in four directions and 66 pixels up for the text. A check of both regions is rendered in red and green outside the repository. These are post-inspection diagnostics. They do not estimate a false match rate. The contour of the edge and the location in the sequence support the physical interpretation. A repeated photograph of a word is not a second token.

## Reproduction

- Provide the 129 distinct Yale photographs from the `source` columns of [yale.csv](resultats/yale.csv) and [tops.csv](resultats/tops.csv) as `<oid>.jpg` in the directory given by `YALE` or `ADDITIONS`. These are Yale University Library, Beinecke Rare Book and Manuscript Library, MS 408. Cropped IIIF links are for visual access. The code crops the original JPEGs and checks their size and SHA-256.
- Put the 40 distinct 920-pixel files in [munich_versos.csv](resultats/munich_versos.csv) and [openings.csv](resultats/openings.csv) in `ADDITIONS` as `cgm-<scan>.jpg`, unpadded. Source is Bayerische Staatsbibliothek, Munich, Cgm 730, BSB ID bsb00110714. No scan is redistributed. If a server re-encodes the JPEG the byte check may fail. Keep the recorded hashes for comparison.
- Use Python with NumPy and Pillow. The recorded run used NumPy 2.4.6 and Pillow 12.2.0. Set `PANELS` to an empty work directory outside the study. Commands below run here, with assertions enabled and both text files present in [phase 15](../../voynich_phase15/data/).

```sh
python3 -B images148.py m
python3 -B images148.py b
python3 -B margins148.py
python3 -B native148.py
python3 -B fits148.py
python3 -B follow148.py
python3 -B audit148.py
python3 -B verify148.py
```

The CSV and Markdown results are deterministic from these inputs, including the recorded readings. A rerun checks reconstruction and consistency. It cannot repeat the visual decisions independently or verify sensitivity to faint, lost or inaccessible writing. Use `python3 -B verify148.py` alone to check the eleven tracked output files without obtaining images.
