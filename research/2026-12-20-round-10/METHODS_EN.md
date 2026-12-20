# Round 10 · Technical record and replication

**Decision on 20 December 2026 UTC.** Abstain on both proposed explanations. The internal calibration passed. The evidence for a broad clearance claim failed the visual and bifolium requirements. A large obstruction effect also missed its criteria. [Recorded decisions](results/verdict.json) · [Summary](SUMMARY_EN.md) · [Inputs and rights](ORIGINS.md).

## What was fixed, and when

The base is [718162a](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b). This self-contained branch adds R10 separately from the [Round 9 draft](https://github.com/alxbouchard/voynich-research/pull/33). That earlier paragraph experiment does not supply inputs to this geometric test.

| Step | Record |
|---|---|
| Question, bifolium partition, prior exposure | [65cc170](https://github.com/alxbouchard/voynich-research/commit/65cc170cd9ea7bca8454bd3db160b9a9a83ffa58) · [Design](DESIGN.md) |
| Numerical rules, software, development findings | [4d494aa](https://github.com/alxbouchard/voynich-research/commit/4d494aa1ab7f399da90e355c6b1fa4af5f05a220) · [Protocol](PROTOCOL.md) |
| Masked calls on control cards | [0cef7c4](https://github.com/alxbouchard/voynich-research/commit/0cef7c478ee88baf4a7bf5356680869e190f4337) · [91 calls](results/C_read.csv) |
| Control results and evaluation release | [cc8100c](https://github.com/alxbouchard/voynich-research/commit/cc8100c9a870e34263f65173fdacb98052163a97) · [Geometric checks](results/check_gate.json) · [Visual checks](results/open.json) |
| Evaluation calls before joining indices and outcomes | [30c27f1](https://github.com/alxbouchard/voynich-research/commit/30c27f105a6cff5ee2d01f961b46d81d5b30c4ba) · [104 contexts](results/B_read.csv) · [189 initials](results/I_read.csv) |
| Measurements and individual vetoes | [c6a80a7](https://github.com/alxbouchard/voynich-research/commit/c6a80a7011436714929c7380b5966ffa394ede4f) · [Review log](results/visual_review.csv) |

These were **local commits**, pushed together after the experiment. They provide a change history, without an independent timestamp or an externally guarded reserve. The study author and masked reader were the same AI. Codes and ordering concealed metadata while reading. The reader had prior exposure to the hypothesis and some pages. The input keys were available locally. Nothing prevented recognition of distinctive details. The control and test subsets were kept separate for this measurement. Treat them as disclosed in all future work.

## Population and exclusions

[reperes.py](reperes.py) identifies numeric P0 lines with a single `<->` and no `<%>`, removes angle-bracket markup and takes the first two nonempty fields split on periods or commas after the interruption. Both fields must be lowercase ASCII letters and identical across ZL3b and IT2a at that numeric locus. Agreement is a selection criterion. These labels include compounds. They do not identify graphemes with known sound values. In the selected 263 lines, 29 W2 starts divide into k 17, t 10, p 1 and f 1. Zero W1 starts and nearly balanced any-position counts were known before this test. An [earlier audit](https://github.com/alxbouchard/voynich-research/issues/23#issuecomment-7885570835) separately inspected f28v.7 and f40r.8, two paragraph-initial exceptions. The strict sample excludes them. The first-column zero makes an obstruction gradient *within* W1 unestimable.

Link by numeric locus and verify the gap record, first group and two relevant parsed fields. Of 263 lines, 137 link to the herbal position inventory. Only 73 have the previous body-level measurement in Study 91. The 126 unmatched lines lack a link to this inventory. Of 137, 123 have a corresponding word ID in the separate Allen table before alignment filters. No missing case is evidence of an obstruction. A stable digest of the bifolium code splits the inventory.

| Partition | Bifolia | Panels | Gap records | Use |
|---|---:|---:|---:|---|
| Development | 6 | 8 | 16 | Filters and tolerances |
| Control | 6 | 15 | 39 | Known starts and implanted challenges on these panels. No restart scoring. |
| Evaluation | 17 | 33 | 82 | Frozen geometry and decision |
| Measured evaluation subset | 15 | 29 | 62 | Includes 42 matched pairs |

The [position ledger](results/test_positions.csv) retains all 82 starts and 42 comparison positions. Twenty starts lack a baseline (9), usable map (7), donor (3) or agreement with the mapped reading (1). Of those measured, 30 were auto-placed, 17 auto-checked, 14 auto and one owner-answered. There were no owner-traced recipient groups in this final set. The inherited strata are hand 1/A (48), 2/B (10), 5/B (4). Subgroup tests were not planned. The `prior`, `key` and hand fields on a matched control refer to the associated restart, not a new label for the control.

## Pixel procedure

[sites.py](sites.py) checks the ZIP digest, image identities and reference tables before loading coordinates. Each 317 × 317 window is centered on the left ink edge and the estimated baseline. The nearby lower edges of low signs provide a robust local line and median body height. The code checks the extent of the initial mask, local scale, placement error and continuity. It selects at most three real, unscaled word initials from the same panel at non-first positions on non-opening lines. Some donors can be on the same line as a restart. The panel is controlled. A drawing’s chronology, a writer’s intent, local color variation and the adequacy of the masks are not.

The selected donor must exceed 1.78 target body heights, with donor-to-target body ratio 0.74 to 1.35. The ordering uses absolute differences in body height, vertical and horizontal position, then ID. It does not consult the collision scores. No rotation, resizing or search for a favorable point is used. The [267 trials](results/test_placements.csv) comprise 162 restart placements (121 k, 33 t, 5 p, 3 f) and 105 interior placements (79 k, 20 t, 3 p, 3 f). There are 85 distinct donors across both arms. Some repeat many times. Neither the placements nor the 117 shifts are independent experimental units.

[geometry.py](geometry.py) works with native pixels, using the part of the donor at or above the rounded body height. It masks all allocated letter pixels of the target **group** with a two-pixel expansion, retaining unassigned ink. It therefore tests a replacement. It never asserts that an extra sign could be inserted before an unchanged word. A threshold relative to the local light background and additional pigment tests classify visible foreground. The main grid uses all integer offsets in ±4 horizontally and ±6 vertically. At fixed shift `nominal` is the overlap count. The `best` and `worst` columns record the minimum and maximum across shifts.

| Site class | Requirement across all donors |
|---|---|
| Free | Zero overlap at every shift. |
| Contact | At least 12 pixels and 2.5% of the upper mask at every shift. |
| Uncertain | Mixed or marginal evidence. |

Two diagnostics are separate. A wider grid uses ±6 and ±9 pixels, 247 positions including the original 117. A more sensitive threshold uses 25 grey levels instead of 34 and removes only one pixel around the recipient. For the per-placement data, `sweep`, `sweep_strict` and `wide` count distinct foreground pixels in the corresponding union of shifted silhouettes. In the position table, `wide` and `strict` are instead binary flags for zero such contacts for all donors. `raw_head` at position level means that every donor has at least 100 pixels in its central envelope above 1.65 body heights and there is zero overlap in this cap on the untouched image at the more sensitive threshold. The actual word may already have a tall stroke there. A nonzero count on raw ink need not be foreign ink.

## Reserved controls

[controls.py](controls.py) evaluated real tall initials and artificial obstacles. The [exact table](results/check_real.csv) contains 53 known tall starts with a substitute across six bifolia and 14 of the 15 control panels. Baseline error was at most six pixels for 43/53. Putting the original shape back at zero shift is a mask consistency check. This succeeded at 53/53, but only 27/53 under all shifts. At least one distinct candidate fit at zero shift in 42/53, across all shifts in 35/53, and every candidate fit across all shifts in just 20/53. One of 53 positions was classified as definite contact. The substitute check has limited sensitivity even where a tall initial is known to occur.

The [obstacle challenge](results/check_arcs.csv) paints brown or green arcs into photographs before segmentation. Of 136 position–donor pairs, 54 were initially clear, comprising 27 known tall starts and 27 ordinary starts. None of the 54 stayed free with a crossing arc. Forty-three became contacts and eleven became uncertain. All 54 stayed free when the arc was moved nearby. Across all 136, 118 became contacts with a crossing arc, none remained free and the nearby arc preserved every original class. These results do not estimate errors for weak or degraded strokes.

On anonymous control cards C, 52/53 tall and 36/38 other calls agreed with the reference, counting three unknowns as misses. On evaluation cards B, 59 of 62 masked restarts showed a neighboring drawing, three were unclear and all 42 controls were read as ordinary. On cards I, 79/85 donor and 102/104 other initial calls agreed, with eight unknowns. The two unknown initial calls in the latter group were interior controls. All 62 restart calls were N. The reader called standalone initials, distinguishing a low start followed by a high stroke and a bench crossing a tall shape from a standalone tall initial. These internal judgments may be wrong.

## Decision trace

- Of the 62 placements at site level, 35 admit at least one donor under all standard shifts. All donors fit at zero shift at 25 sites. All fit over the standard grid at 16 sites. Eleven of the 16 stay clear on the expanded grid, four on the more sensitive setting and three on both. Only one site clears the untouched upper-cap diagnostic for every donor.
- The prefilter additionally required two or more donors, a clear drawing, an ordinary initial call and tall calls on every donor. It retained ten positions on A2, B1, B2, D3 and G2. Those ten and all three contacts were inspected on the original and on overlays, including enlarged donor views and high-contrast views of weak strokes. Such views were inspection aids added after measurement. No thresholds or masks were refitted. [The individual vetoes](results/visual_review.csv) are subjective observations, recorded after unmasking. No initially failing case could be promoted.
- Before vetoes, the filtered sites covered five sheets, three with a strict example. The numerical screen alone would have been misleading. Seven vetoes leave f2r.10, f7r.7 and f7r.9, on **A2 only**. The latter two share the same donors. The remaining five unique donors are all k. Only f2r.10 also clears the more sensitive setting. No reviewed witness remains if A2 is omitted. The cap-only success at f30r.10 was vetoed because a source mask appears to carry ink from the line above. None of these observations establishes what the scribe would have written.
- The opposite screen requires at least half of measured restarts to be definite visually supported contacts. Only f27r.8, f40v.17 and f51v.5 were so classified. The contact at f40v.17 includes a donor with an uncertain I call. The other donor also contacts upper ink. Even counting all three contacts, the broad obstruction requirement fails.
- [sampling.py](sampling.py) greedily matches 42 restarts without replacement to ordinary non-tall starts on uninterrupted lines of the same panel, within 750 vertical pixels and a 0.76 to 1.32 local height ratio. The cost uses both coordinates, body height and group length. The paired subsets have 11/28/3 versus 6/36/0 free/uncertain/contact. Uncertain counts remain in denominators. For D3, E1 and G3 the proportions of definite contacts differ by +0.25, +0.25 and +0.20. Twelve other sheets tie. The equal-sheet mean difference is +0.046667, leave-one-out range +0.032143 through +0.050000. An exact one-sided sign calculation on the three nonzero sheets yields 1/8 under independent symmetric signs. Seven nonzero sheets, p ≤ 0.01 and a mean of at least +0.20 were required. With three signed differences the probability criterion is unattainable. The comparison has little resolution for moderate effects.

The final [record audit](verify.py) uses the standard library. It recomputes these gates, the pairing statistic and veto decision, and checks row-level consistency. [The separate sum check](crosscheck.py) reuses the same masks and anchors and tests all 13 pixel fields by direct indexing across 31,239 ordinary placements and 65,949 expanded placements including the ordinary ones. Agreement is a numerical check, with no external confirmation of segmentation.

## Replay

Tested on macOS arm64, Python 3.14.6, NumPy 2.4.6 and OpenCV 4.13.0. Figure typography used Python 3.12.16 and ReportLab 4.4.10. The record audit requires Python 3.10+ only. From the study directory in the checkout or the extracted kit, run

```sh
python3 -I -B verify.py
```

The kit omits the full research checkout, the 56 JPEGs and the upstream ZIP. For the full replay, keep this study inside a complete checkout at `research/2026-12-20-round-10`. Supply the [verified files](ORIGINS.md) separately. Use original JPEG names of the form `1006078.jpg`. No network access is needed. A missing dependency or hash mismatch must stop the replay. Do not use Python optimization. The output directories for the optional commands must be new.

```sh
python3 -B checks.py
python3 -B replay.py --map /path/to/allen-glyph-map.zip --scans /path/to/yale
```

The replay checks the six source hashes, partitions, 56 image hashes, control positions, numerical and recorded visual gates, card indices and measurements. It recreates the three diagram PNGs and compares bytes. Compression libraries and platform-specific image processing could cause a mismatch elsewhere. The frozen low-level `run.py test` rechecks **only** numerical controls. Use `replay.py` for the combined gate and comparisons against the recorded decisions. Neither command can recreate a new blind reader.

To regenerate the 13-case offline viewer with 35 placements, run the optional command below. The single file `Voynich-R10-observatoire.html` contains cropped photographs. Keep the generated viewer local. Original, masked, nominal transfer and tolerance views can be compared on each donor. No background network request is required.

```sh
python3 -B illustrate.py --map /path/to/allen-glyph-map.zip --scans /path/to/yale --out /path/to/new/viewer --local-viewer
```

[plates.py](plates.py), [donors.py](donors.py) and [fringes.py](fringes.py) accept the same map, scan and output arguments, plus `--ids` followed by space-separated `wid` values from [cases.csv](results/cases.csv). For example, use `--ids f2r.10.w6 f27r.8.w7 f30r.10.w5`. The first two inspection scripts were used on all 13 sites, the last on the ten candidate clear sites. The local contact sheets themselves are excluded. [report_fr.py](report_fr.py) renders the included PDF from the three public diagrams with optional Open Sans, Roboto Mono and Merriweather fonts. Run the renderer in a disposable copy because it writes the study PDF.

## What could change this conclusion

A new study would need independently traced marks on other bifolia with real examples of faint contact and demonstrable separation of donor and upper-line ink. The 13 detailed cases are useful for developing such a procedure. They cannot validate a rule chosen to rescue this result. No inference about language, translation, copying versus invention, the order of writing and painting or a complete word’s width is warranted.
