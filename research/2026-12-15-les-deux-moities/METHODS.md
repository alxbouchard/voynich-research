# Study 150 · Which openings distinguish two proposed orders?

[Report in French](RAPPORT.md) · [Plan](PROTOCOLE.md) · [Pictures](resultats/PHOTOS.md)

## Evidence

- Beinecke Rare Book and Manuscript Library, Yale University, MS 408. The [quire 13 catalogue](https://www.voynich.nu/q13/index.html) distinguishes 2014 ([Beinecke](https://collections.library.yale.edu/catalog/2002046)) and 2004 ([Jason Davies, Voynich Voyager](https://www.jasondavies.com/voynich/)) scans. We use its labels. They show the same object and do not provide independent replication. See [margin URLs and digests](resultats/margins.csv), [details](resultats/details.csv), [tile URLs](resultats/tiles.csv) and the [original image index](../2026-12-15-encre-seule/inventory.csv).
- **Ryan Allen, Voynich glyph map, [ryanallen.com/voynich](https://ryanallen.com/voynich/glyph-map.html)**, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [2026-11-22 archive credits and contributors](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md), [upstream ZIP](https://ryanallen.com/voynich/glyph-map/glyph-map.zip), SHA-256 `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`. [Filtered word records](resultats/mapped.csv) include 80 placements, 79 with automatic provenance. The map is incomplete for the 12 lines, in particular after the gap in 76v.1. Use the photographs and the actual [Zandbergen–Landini and Takahashi readings](resultats/readings.csv) from [ZL3b](../../voynich_20261028/data/ZL3b-n.txt) and [IT2a](../../voynich_20261028/data/IT2a-n.txt). The line numbers in the CSV count the original files from 1. Transliterations do not give a pronunciation.
- [Layfield and Davis, 2026, tables 5, 14, 15](https://doi.org/10.4000/16k0a). Their averages .461, .517 and .494 are reported values for the current arrangement and their top two sequential arrangements respectively. We only use the two orders and the matching of conjugates. We do not compute or test the latent semantic scores. The conjugate of leaf i is 159 − i. A turn of a bifolium, e.g. reversing the 75 and 84 halves as considered by [Pelling](https://ciphermysteries.com/2009/06/18/q13-and-voynich-balneology-sources), is outside this model.

## Reproduction

Reference Python 3.14, Pillow 12.2 with WebP support. Keep assertions enabled. In a full checkout, set `YALE` to a directory containing the 22 distinct original JPEGs, named `OID.jpg`, and `allen-glyph-map.zip` with the digest above. Set `CHECK150` to a directory holding the 47 original tiles named as in the CSV. Set `BOARDS` to an empty external work directory. Work from this study directory.

```sh
set -e
python3 -B fold150.py
python3 -B orders150.py
python3 -B galleries150.py
python3 -B verify150.py
```

Native pixels are indexed from the upper left. Rectangles use x, y, width, height. The overview strips shown side by side are for screening, not distance measurement. The tiles are contiguous, without resizing, at Voyager level 5. For 76v the left strip is supplementary and the main crop uses rows 0–2 and columns 15–17. The other main crops follow the listed tile ranges. The dark unused strip in some tiles lies outside the source image. It is not a gap in the manuscript.

[Notes](notes.csv) are a single observer's fixed annotations on known material, committed before the pairwise table was computed. We retained only the examined side of the seam. Slots with a positive annotation require at least two branches with distinct contours at the fold at 40–70% image height, or at least two detached dots right next to the gutter in the top tenth. The midsection and top windows refer to full image coordinates. Qualitative judgements at bends and the choice of proximity remain limitations. This is a check of two prior suggestions against a field of alternatives. No blinded replication, affinity estimate or statistical independence is claimed. The photographic witness at 33v–40r establishes visibility of distinctive adjacent fragments under the present binding, not an automated match.

The [100 pairs](resultats/contacts.csv) cross each of ten margins with each of the ten opposite margins, including ten same-leaf combinations that cannot be facing pages. For fixed bifolium orientations, the program constructs all sequential and nested orders, with nine within-quire openings apiece. The sequential orders have five invariant edges and four variable directed edges. Given k distinct consecutive true variable edges, glue the corresponding pieces and permute the remaining 5 − k blocks. There are (5 − k)! orders. This is verified by enumeration for each order. The nested version uses each front half and then the conjugates in reverse order. The tests do not date any fold, recover lacunae or imply narrative continuity. Running the code reproduces the tables conditional on the annotations. It does not redo the act of looking at the page.
