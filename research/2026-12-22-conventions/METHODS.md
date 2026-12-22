# How much space comes before a marginal star?

A supplement to studies 111 and 112. Four of the five [illustrated observations](README.md) revisit archived results. The addition is a within-page check of the space left on the preceding line. A reader can compare the stars at lines 6 and 10 on [f111r](https://collections.library.yale.edu/iiif/2/1006266/112,352,2256,592/1128,/0/default.jpg). Line 51 on that same page is a useful exception.

## What was already known

The photographs, the transcription flags, the published star placements and the concentration on bifolium T6 were known when we wrote the [plan](PLAN.md). Its [original local commit](https://github.com/alxbouchard/voynich-research/blob/14bfc528ee9f28ff0b5d73852d59de6b763b38aa/docs/2026-12-22-conventions/PLAN.md) predates the new calculation of line endpoints. The unchanged plan moved here with the tables. This is an exploratory consistency check on previously examined leaves. No new blind reading or independent replication took place.

The [quire description](https://voynich.nu/q20/index.html) already notes the long second paragraph on f111r. A [separate count at a fixed revision](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/README.md#L32) also reports a split of 269 and 54. We recover those counts using ZL alone. IT alone gives 266 and 57. There is no evidence here that identifies either group as recipes or instructions.

## Reproduce the tables

Run in this directory with Python 3.9 or newer and its standard library. Pick an output directory that does not exist. No downloads, network calls or external programs are needed by the two Python scripts.

```sh
python3 -B recount.py --controls-only
python3 -B recount.py --out replay
diff -rq tables replay
python3 -B verify.py
```

The first command reports the positive controls. The second recalculates from the transcriptions, the earlier placements and the [bundled word register](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). The third checks bytes. The fourth verifies archived rows using sorted ranks and binary searches, independently of the pairwise counting implementation. It includes the two counterexamples and removal of each bifolium in turn.

For an optional source-level check, set `MAP` to the local path of the original Allen archive. Its size is 87,500,918 bytes and its SHA-256 is `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`. The public download can change. The script refuses other versions.

```sh
python3 -B recount.py --map "$MAP" --out replay-from-archive
diff -rq tables replay-from-archive
```

Both routes were run. Each reproduced all five files byte for byte. The archive route also checked all word readings and right edges against the register and recalculated all 323 nearest-line flags from the original word boxes. The register route reuses the published vertical flags. Both routes verify the hashes of the inputs and recover all 186 reference line ends in [study 146](../2026-12-15-blanc-au-dessus/resultats/lines.csv).

## Inventory and eligibility

- Use the 23 written faces in [the image list](../2026-12-14-rouge-et-lune/resultats/01-sources/images.csv). Read the paragraph-open mark `<%>` and preceding paragraph-close mark `<$>` from [ZL 3b](../../voynich_20261028/data/ZL3b-n.txt) and [IT 2a](../../voynich_20261028/data/IT2a-n.txt). Both describe the same object. Their agreement cannot establish the writer's intent.
- Match [324 visual centres](../2026-12-14-rouge-et-lune/resultats/03-centres/centres.csv) to the [323 main assignments](../2026-12-14-deux-voix/resultats/02-liens/stars.csv). The small companion on f106r is excluded. Keep the documented placement at f107v.45 where the ZL note is absent. There are 262 common openings, 50 common non-openings, seven openings in ZL only and four in IT only. Of 278 common openings, 16 have no assigned star. See [inventory.csv](tables/inventory.csv).
- Use successive P0 lines on the same face with no drawing interruption. Both editions must agree on the two boundary flags. In [lines.csv](tables/lines.csv) each row is the line being considered. The coordinate `end_x` belongs to the line **above** it. Smaller values indicate more free space on the right, relative to other lines on that face.
- Require at least three mapped groups above, the first and last present, the last number equal to the strict ZL field count, a certain final reading matching the map, and the last ink edge as far right as any mapped group. Unknown coordinates stay missing. Of 1,084 ZL lines (1,083 IT, gap at f106r.29), remove 23 page starts, eight missing or non-P0 pairs, 14 flag disagreements, 70 box or numbering failures, 154 uncertain final readings and one edge out of position. The remaining 814 comprise 194 starred openings (A), 567 unstarred continuations (B), 40 starred continuations (C) and 13 unstarred openings (D). D is retained for inspection.
- Ten of the 50 C cases have unusable preceding lines. The final reading is uncertain at f108v.40, f111r.8, f111v.8 and f112r.33. Box coverage or field numbering fails at f103r.9, f111r.34, f111v.16, f111v.18, f116r.13 and f116r.21. These locators name the starred lines.
- Sensitivity analysis keeps a star only when the median vertical centre of the first three boxes on its assigned line is uniquely closest to the star. This retains 237 assignments before width filters. Removed stars never become controls. Of 27 usable C lines, four at f111v have no remaining A on that face, leaving 23 for comparison.

## Decision and results

Compare all pairs within a face. A pair contributes 1 when the first category's preceding line ends farther left, 0 for farther right and 0.5 for a tie. Average pairs within each face, faces within each bifolium and finally bifolia with equal weights. For AB include every face with A and B. For AC and CB require A, B and C on the same face. Scores use exact rational numbers before rounding. Each line appears in many pairs.

First require AB of at least 0.75 on T6 and separately outside T6, with at least four other bifolia above 0.50. Require at least 15 comparable C lines on at least three faces. The preselected description `running` requires AC of at least 0.75 and CB between 0.35 and 0.65. The reverse pattern favors `opening`. Abstain otherwise, including disagreement across the two subsets or fewer than two faces in either. These descriptive cutoffs do not constitute an equivalence test.

| Selection | AB control | Comparable C / faces | AC | CB |
|---|---:|---:|---:|---:|
| [Main](tables/main.csv) | 0.9750 | 40 / 15 | 0.9336 | 0.5639 |
| Main, T6 | 0.8857 | 25 / 4 | 0.8875 | 0.4620 |
| Main, other bifolia | 0.9929 | 15 / 11 | 0.9429 | 0.5843 |
| [Nearest](tables/nearest.csv) | 0.9671 | 23 / 13 | 0.9228 | 0.5160 |
| Nearest, T6 | 0.8384 | 12 / 3 | 0.8222 | 0.5003 |
| Nearest, other bifolia | 0.9929 | 11 / 10 | 0.9429 | 0.5192 |

Both controls passed and both selections fit the running-text description. AC exceeds 0.50 on all 15 comparable faces in the main analysis. CB varies substantially. Excluding one bifolium at a time after the planned analysis gives AC 0.9204–0.9775 and CB 0.4767–0.5870. Full counts and per-bifolium scores appear in [summary.json](tables/summary.json).

The defensible observation is that a star can occur within continuous, full-width writing. The layout may have influenced the editors' paragraph marks. Scores describe the distribution of line ends in this sample. They cannot decide whether a mark aided navigation, decorated the page or was added later. The handwriting, identity of the person who added the stars, and meaning of any text remain separate questions.

## Provenance and credits

Photographic details in the five plates are cropped from Beinecke Rare Book & Manuscript Library, [Yale University, MS 408](https://collections.library.yale.edu/catalog/2002046). Courtesy of the Yale University Library. The plates supply references and point to locations outside the photographic details. The Yale image identifiers are 1006256 (104r), 1006097 (11v), 1006152 (40r), 1006276 (116r) and 1006266 (111r).

**Ryan Allen, Voynich glyph map, [ryanallen.com/voynich](https://ryanallen.com/voynich/)**. [Release and terms](https://ryanallen.com/voynich/glyph-map.html) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 22 November 2026 snapshot credits nablator, christopear, Shlomo1, EMZS and powder9. It incorporates Zandbergen–Landini ZL 3b (CC0) and Voynichese Project word boxes. This adaptation filters and combines ink coordinates with transcription boundaries and existing star positions, and derives relative positions in cropped photographs. Derived map data retain the CC BY 4.0 credit and terms. See [earlier detailed credits](../2026-12-14-gestes-du-scribe/SOURCES.md) and [repository notices](../../NOTICE.md).

The [TM 771 example](https://www.textmanuscripts.com/blog/entry/03-22-margins-the-limit-of-the-text) and [Christian Goursaud's comparison of the two lists, PDF p. 26](https://www.open-access.bcu.ac.uk/10223/1/The%20Production%20and%20History%20of%20Valencia%20835%202.5.pdf#page=26) illustrate possible scribal practices. Neither identifies the origin or purpose of the Voynich.
