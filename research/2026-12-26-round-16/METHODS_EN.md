# Round 16 · Methods, decisions and replay

[Findings](SUMMARY_EN.md) · [All seven decisions in French](README.md) · [Inputs and reuse](SOURCES.md) · [Portable verification](verify.py)

## Scope and chronology

This is a cross-study supplement on layout. The source checkout is [718162a](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b). The letters A–G reflect the order of the work on 26 December 2026 UTC. Earlier results affected later questions. All references to a freeze mean a local Git commit. These versions were prepared on one branch, with no external registration or independent date certification. No reader was an independent human annotator. An automated replay reuses the recorded points and classifications.

| Question | Protocol commit | Key intervening record | Result commit |
|---|---|---|---|
| [A · Alignment across plants](PROTOCOL.md) | b78fd57 | 67a7f26 inventory | dedc117 |
| [B · Obstacle above a letter](PROTOCOL_DRAWINGS.md) | 8c8f4fd | 4c1b6ed ratings | e276418 |
| [C · A calendar selected by its archer](PROTOCOL_SERIES.md) | 4eae2be | da0812e controls | d4dc478 |
| [D · Correspondence of leaf sides](PROTOCOL_CENTRES.md) | 0c4aca4 | b9b8efd registration method | 62ec657 |
| [E · Head spacing](PROTOCOL_SPACE.md) | 1bdcfee | f9eb39d simulations, 8303dec heads, 76c125a placement, 7564d4c test | 6faf02c |
| [E · Subsequent audit](AUDIT_SPACE.md) | d27791d | separate implementation | d334de8 |
| [F · Form width within length](PROTOCOL_PITCH.md) | 052fe5b | 6cdf6f5 transfer, d4c16b8 test | ea21b9d |
| [G · Arm measurements](PROTOCOL_CARDS.md) | a763f65 | 042ceae demo, 67b1586 digest | b02eebb |
| [E · Numerical verification after G](exact_note.md) | 86b8f3d | same comparison space | de2c9b5 |

The controls apply within each question. Only C reserved new calendar images for a visual comparison, and D reserved six openings for a registration check. Those choices are described below. The Voynich transcriptions, many image regions and previous results were exposed. The family of questions has no global significance threshold. Several scripts include assertions, so run Python without optimization.

## E · What is predictable within the same ring?

### Locations, counts and qualification

We were aware of differences **between** rings. [S157](../2026-12-15-deux-couronnes/PROTOCOLE.md) fixed a subset of rings and their order. Its exclusions include f70v1, f72r2 and f72v1, open rows and, on f72r3, the outermost ring. The Pisces and Gemini [pilot](pilot_layout.py) used strips 2,400 pixels wide, a top origin, angles clockwise and tentative head centres. It placed 24 of 25 available first-word centres. Neither panel enters E. The pilot script records these preliminary points retrospectively. The main analysis was committed separately.

For the other eight panels, [ring_view.py](ring_view.py) gives the image index (zero-based in [zodiac.csv](results/zodiac.csv)), centre (x,y in native pixels from upper left), nominal radii and sampling. In the 2,000-column flattened views, x = 0 is above the centre. Increasing x is clockwise. A point at angular column u and radius r is sampled at image coordinates (cx + r sin(2πu/2000), cy − r cos(2πu/2000)). The [head columns](heads.csv) were read visually before association with lengths. The working bands can contain letters. This matters if a reader unconsciously uses text spacing to infer the head centre. The radius used for a centre sensitivity check is approximate. A fold in f72v3-1 made one head ambiguous, excluding all 18 positions of that ring before testing.

Let h be the vector of head angles and t the ZL clock angles. Among the cyclic offsets k, minimize the sum of the shortest angular distances between h(i+k) and t(i), divided by 360°. This is the mean error in units of a nominal slot. Require best cost ≤ 0.35 and runner-up at least 0.20 worse. Use the clockwise gap to the next head, including the last-to-first gap. Neither length nor word-box location enters the offset criterion. The clocks still encode editorial judgments. [Offsets and exclusions](results/space_rings.csv)

Check against the polar angle of the centre of every available first-word ink box. Require at least 45, at least 80% in the predicted interval, at most 15% in either immediate neighbour. The [72 checks](results/space_checks.csv) span all 15 rings. There are 57 automatic, 14 auto-checked and one owner-traced. 69 hit, one is one position earlier, none one later. f72r3.33 falls just outside. The f72v2.9 and f72v2.19 boxes appear nearly exchanged. These ZL strings have the same first-choice letters and different editorial flags. All three remain. The register uses ZL identifiers, so these are placement checks with shared sources.

Take the [S105 alignment](../2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv). Discard inline notes, take the first alternative in square brackets, count all a–z characters across groups, discard delimiters. When the chosen reading in either edition contains a question mark, digits or no letters, do not assign a count in either. Keep the entire position in the geometry. The four missing pairs are f72r3.20, f72v2.28, f73r.24, f73v.26. [Placement and coverage](results/space_gate.json) passed the minimum of 120 lengths, 12 rings, six panels and both bifolia. Of 157 positions, 153 yielded two lengths. [Field extracts](results/space_readings.csv) retain the original S105 notes and line numbers in the two base files. Exact field equality holds in 90, equality ignoring notes in 92, equality of selected a–z strings in 105 and equal length in 148. These definitions are descriptive. The primary test uses only the counts.

### Statistic, simulation and data

Within a ring compute midranks separately for physical widths and for nonmissing lengths. Subtract each rank mean and divide by the population standard deviation on the same observations. Set standardized missing and constant entries to zero. Concatenate these vectors across rings. The score is their dot product divided by the product of their norms. A ring with more measurements has more influence. This is neither an unweighted average of per-ring correlations nor a correlation on raw widths across rings.

[Simulation](ring_sim.py) generated 1,000 books per condition. Head error SD was 4% of the nominal pitch. The model varied baseline length by ring and added one-character reading error with probability 0.24 to each edition. The two counts share the same latent length. Missingness was 10% in the first simulation, then fixed to the observed mask. The moderate and strong parameters are correlations of latent Gaussian inputs, not claimed correlations of the final ranks. The smooth control applies circular nearest-neighbour smoothing. The off-by-one control has strong coupling shifted one position. See [intended sizes](results/space_calibration.json) and [actual coverage](results/space_actual_calibration.json), each obtained before the observed association was scored.

| Detections per 1,000 | Independent | Smooth | Off by one | Moderate, 0.30 | Strong, 0.60 |
|---|---:|---:|---:|---:|---:|
| Intended 175 | 0 | 8 | 0 | 466 | 999 |
| Retained 157 | 2 | 8 | 0 | 554 | 1,000 |

For each simulated book, use 999 draws. Independently for each ring, rotate the entire vector of readings, including the mask, by an integer number of slots. Use the same shift for both editions. Include the original configuration in the denominator. The upper-tail comparison allows a 1e−12 rounding tolerance. Require score ≥ 0.22 and one-sided fraction ≤ 0.01 **in both**. Calibration required at least 800 positives in the strong setting and at most 30 in each of the first three. These checks concern the core rule. No simulated false discovery rate for all questions or every robustness condition is implied.

[On the data](results/space.json), 99,999 random draws and the observed assignment gave 0.00001 in each edition. The two scores were 0.47998957 and 0.48969150. Each of the eight leave-one-panel-out comparisons, both bifolia, removal of first and last slots of every ring and four nominal centre shifts of 50 px retained the positive sign. With no wrap at the end, neighbouring changes agreed in 68 versus 33 comparisons for ZL, 70 versus 34 for IT. There were respectively 33 and 30 ties and eight missing comparisons in each. The predefined checks all passed. Both calendar examples in the report were chosen later and neither has a first-word box in the 72 checks.

### Audits after the result

* [Separate code](other_measure.py) checked the underlying line references, readings, alignment and scores. On 113 strictly continuous readings in both editions, the scores are 0.377 and 0.388. Removing both rings with box failures and intervals touching flagged heads gives 0.499 and 0.508 on 120 positions. The first harmonic removed, scores are 0.377 and 0.381. GC2a counts give 0.359 across 152 usable entries and 13 positive rings. [Audit table](results/space_audit.json)
* On six rings with 45 existing text-masked readings, the earlier AI assessors gave ZL scores of 0.340 and 0.442, with exact rotation tails of 0.044968 and 0.012832. IT gave 0.348 and 0.444, with tails of 0.043152 and 0.013144. No masked comparison alone reached 0.01. These are the same positions, assessed by the same model family. The optional leave-panel-out illustration uses the **target ring's known mean**. Its reduction in centred squared error of about 22% cannot be claimed as a prediction of an unseen ring's absolute lengths.
* The [counting check](exact_space.py) works on twice-centred integer midranks. For each ring and shift, the difference from the observed dot product is an integer times the square root of a rational number. The global norms are fixed. Bounds at 36 decimal places from integer square roots let the program classify entire products of shifts. Equalities are certified by rational cancellation, and any unresolved assignments are reported. Ten small products are checked against direct enumeration. Of 638,668,800,000,000 assignments, ZL has 1,766,798 above and 4 equal. IT has 1,107,309 above and 8 equal. No unresolved cases. These are [exact counts](results/space_exact.json) of mathematical ties and exceedances, calculated after the Monte Carlo test.
* A more restrictive comparison gives K1 and L1 one independent uniform angle each. Within a bifolium every ring receives the same angle rounded to its nearest integer number of positions. [One implementation](other_measure.py) integrates over the 60 × 27 angular cells. [Another](verify.py) uses a uniform grid fine enough to place every rounding boundary on a grid edge. In both editions only assignments that leave all positions unchanged reach the observation. Their measure on the unit square is 1/(18 × 16) = **1/288** because the largest retained rings have 18 and 16 slots. This is a weighted area, not a count of 288 random draws. It is a sensitivity check, not a registration of recto to verso.

These ratios are conditional on arbitrary relative origins. A shared orientation rule, a template, local material constraints or text-influenced annotation can induce association. The sample covers two physical bifolia under the ZL Q+B convention. No extension to unrelated pages or scribes follows.

## The other six tests

### A · Small vertical deviations across plant stems

Of 411 single-gap ZL lines, 13 lack the agreed interruption in IT and 92 lack usable adjacent boxes. From 306 candidates, 98 consecutive same-paragraph triples with a common horizontal gap remained. Local centres use median column-balanced vertical ink in up to two consecutive edge words per side. The [inventory](results/inventory.json) records 700 boxes, with [20 local image checks](audit.csv). For each side and three centres a,b,c, scale the middle deviation by half the outer spacing. Keep absolute deviation ≤ 0.40 in those units, and require mutual nearest rows in all four combinations of reflecting b about (a+c)/2. This guard reduces artificial association from selecting the best match. Truncate deviation divided by 0.10 at ±1, multiply the two sides and average within bifolium, then equally over bifolia. Triples overlap. The null assumes joint sign symmetry within each bifolium and independent flips across them.

[Ramuz](results/ramuz.json) yielded 181 triples across ten known handwritten pages, S = 0.08927, page-sign p = 0.01172 at the control cutoff 0.05. [Latin control](results/latin.json) matched fragments of known words more closely than a one-row displacement in 63/64 Oxford and 14/14 London cases. The AI located the boxes, and earlier readings were available. In [initial simulations](results/simulation.json) the strong shared-deviation condition detected 963/1,000 and the three negatives 7, 8 and 7. The same coordinates can be produced by filling one column after another along common guides.

[Primary result](results/test.json) on 69 triples, 28 pages and 17 bifolia across nine quires gave 35 concordances, 28 reversals, six ties, S = 0.05436. The exact one-sided fraction on 131,072 sign patterns was 0.24057. The 95% bifolium bootstrap interval was [−0.08974, 0.19420]. The achieved, uneven cluster sizes gave only 702/1,000 detections and a fifth percentile of 0.12814 in the reference simulation. Neither the positive criterion nor the criterion for excluding that reference was met. Omitting the mutual-neighbour safeguard gives 98 triples, S = 0.12870 and p = 0.02442. This sensitivity is one reason to retain the guarded decision.

### B · Space above writing

An idea in [PR 67](https://github.com/alxbouchard/voynich-research/pull/67) motivated this feasibility study. On paragraph starts with one tall k/f/p/t in a matched group after the first word, 1,155 sites gave 188 with prior writing above, 39 unsupported, one too small and 927 masked contexts. The initial box ordering bug (804 tiny contexts) was corrected in d4f0eda before inspecting the cards. The retained coordinates use x0,y0,x1,y1. [Input sites](results/eligibility.csv) · [Ratings](ratings.csv)

The [controls](results/drawings.json) scored 18/20 on placed nearby drawings and 18/20 on blanks. Of the 927, 747 were blank, 86 uncertain, 34 distant drawings, 39 writing and 21 near drawings. The 21 near cases come from 18 lines, 14 also have blank sites. Only ten pairs on seven bifolia survived the nearest admissible pairing rule, five in either orientation. Twenty pairs over ten bifolia with six in each direction were required. There is no comparison of letter choices or heights conditional on these ratings.

### C · Does the archer predict other features?

The archer was already reported. It selected Heidelberg and contributed zero points. The checklist was informed by Yale and the two known related comparison books. Corresponding sets from Munich and the Vatican agreed on 9/9 constellation and 8/9 planetary features. Switching between series in the same codex produced 5/9 and 6/9. These are training contrasts. They do not estimate a general false-match rate. [Controls](results/series_controls.json)

The Heidelberg images were already obtained but their other scenes had yet to be opened for this comparison. [Twelve codings](heidelberg.csv) give [nine scores](results/series.json). Pisces, Aries, Virgo and Libra agreed. Taurus feeding, the two Gemini contacts, the number of Cancer animals, the path of the Leo tail and the appendages of Scorpio differed. Even removing two discrepancies would leave three, above the stipulated maximum of two. This bears only on the specified unmirrored close-reproduction model. It cannot exclude a common tradition, adaptation or distant source.

### D · Can we place one side of a leaf on the other?

[Nine apertures](apertures.csv) were marked on both sides. Using features away from a withheld centre, the mirrored similarity procedure requires local support in several directions, a residual limit and consistency over three starting guesses. The three [development apertures](results/reg_development.json) were found within 1.98–4.37 px at a reference height of 3,750 px. Only f28 and f99 passed the [six-case check](results/reg_check.json), at 4.000 and 4.044 px. Four abstentions and no accepted false pair in 30. The rule required at least five within 15 px, no accepted error above 25 px and no accepted decoy. No zodiac wheels were registered. The question of a shared compass point stays open.

### F · Does expected width carry information beyond count?

The E result and sample sizes were known. Fit linear ridge contrasts with penalty 30 on 17,038 ZL groups in 6,454 line-by-length cells outside the zodiac under hand IDs 1, 2, 3 and 5. Predict centred ink width from counts of characters and eleven overlapping frequent pairs. Test transfer to 170 hand-4 prose groups in 68 cells on seven other panels. Within-cell rank scores were 0.343 on box width and 0.309 on the 3–97% range of image contrast near the same boxes. Permutation tails were 0.0004 and 0.001. The image estimate also uses the boxes. [Coefficients](results/pitch_beta.csv) · [Transfer and calibration](results/pitch_gate.json)

In 1,000 simulations per condition, shared shape coupling at 0.80 or 0.45 produced 1,000 or 806 joint detections. The independent and angular controls gave five and three. The simulation imposed the trained ZL predictor, so its power applies to that proxy. Among 84 continuous readings of matching lengths in 27 ring-by-count strata, use 99,999 common permutations within strata, requiring both scores ≥ 0.25 and both tails ≤ 0.01 plus stability checks. Observed scores were −0.09344 and −0.02848, p = 0.75205 and 0.58223. Pair counts are ZL 51 for, 56 against, three ties, IT 53 for, 53 against, four ties. These pairs share observations. [Results](results/pitch.json) fall below both strong fifth percentiles. A weak association, a poor model for zodiac shapes or adaptation of writing size to space are all possible.

### G · Assessing whether a hand, a shoulder and a star can be placed reliably

[Issue 66](https://github.com/alxbouchard/voynich-research/issues/66) and [the report on 51 cards](CARDS_EN.md) give scope and exposure. Eight synthetic checks tested the coordinate frame and arithmetic only. The [digest](CARDS_SHA256.md) was fixed before consulting the correspondence table during this pass. The images were partially masked. No complete high-enough quality target–neighbour triplet was available for the projected arm measure. Keep missing entries missing. The descriptive comparison with the public pilot is not a three-way replication. Neither the pharmaceutical scenes nor word meanings are settled here.

## Reproduce in layers

Run from the root of the Round 16 directory. Do not run with `-O`. Markdown links under this folder are local in the kit. Links to older research and the repository guides require the full checkout.

### Standalone kit

The following two commands need only Python 3.10 or later and the files in this directory. The first checks the manifest and recomputes the E scores, layout, descriptive counts and the weighted sheet comparison. For A–D, F and G it checks stored decisions. The second recomputes the large independent-ring enumeration and compares with the saved output using the system diff utility.

```sh
python3 -B verify.py
python3 -B exact_space.py | diff -u results/space_exact.json -
```

[Each retained position](results/space_measures.csv) has a matching row in [space_readings.csv](results/space_readings.csv). To recreate that extract use [align.csv](../2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv), join on `locus` in measurement order and keep the five named fields unaltered, UTF-8, LF. [check_inputs.py](check_inputs.py) checks every cell in a full checkout. The portable verifier starts from those fields and cannot authenticate them without the source files. The SHA-256 list identifies the version only.

### Full repository, no image downloads

```sh
python3 -B check_inputs.py
python3 -B other_measure.py
git diff --exit-code -- results/space_audit.json
```

These commands require the full repository and only the standard library. The last two recompute the post-result checks from the archived source files on a disposable copy. For the pilot and simulation path, NumPy, SciPy, OpenCV and Pillow are also needed due to shared imports. With those installed, `pilot_layout.py`, `ring_sim.py`, `ring_check.py` and `ring_test.py` can be run in that order with the stored head positions and no scans.

### Full image and numerical replay

Use a **fresh copy** because the scripts regenerate results in place. The [complete command sequence](replay.sh) starts and ends with digest verification. It includes the selection and control steps, the optional local image gallery, both numerical checks and all scoring scripts. [Required directories and the sources of all files](SOURCES.md) are described separately. Give absolute paths and a new output directory. Partial or mismatched files stop the full replay. The command below assumes those four environment variables point to the described locations.

```sh
sh replay.sh
git diff --exit-code -- .
```

Tested on macOS with CPython 3.13.12, NumPy 2.5.1, SciPy 1.18.1, Pillow 12.2.0, OpenCV 5.0.0 and a single thread for BLAS. Numerical libraries and renderers may differ across platforms. The replay verifies the saved decisions and regenerates the numerical files, subject to those version limits. It does not regenerate a new independent assessment or repeat external retrieval. [Image inventories](results/images.csv), [Latin boxes](marks.csv), [A spot checks](audit.csv), [B control locations](controls_drawings.csv), [ratings](ratings.csv), [C readings](series_controls.csv), [Heidelberg](heidelberg.csv), [D points](apertures.csv), [E points](heads.csv), [G annotations](R16-releve-51.csv) and other input tables are part of the evidence. A new observer should have the responses and comparisons hidden where possible and keep new estimates separate.

To build only the visual companion, supply the Yale images in [zodiac.csv](results/zodiac.csv) and the Heidelberg h8–h19 images in [libraries.csv](results/libraries.csv). Use an unused output name.

```sh
python3 -B build_explorer.py "$R16_LIBRARIES" "$TMP_R16/explorer.html"
```

This last file includes image details for local inspection. A slider illustrates a rotation on a selected ring. The pooled result uses the procedure above. The polar views in the companion are illustrations of the measurement rule and are resampled from the photographs. Compare underlying images for any visual judgment. The browser view and PDF are separate from the numerical record.
