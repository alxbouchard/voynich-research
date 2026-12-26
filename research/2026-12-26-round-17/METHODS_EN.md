# Round 17 · Comparing ordered illustrations with readable witnesses

An ordered visual match would need to predict details that a shared subject does not already explain. Here the strongest recurring zodiac centres lack the individual scenes that would let us align corresponding captions. No plant sequence meets the decision rule. A separate approach allowing gaps failed its second calibration and was stopped before Yale.

## Offline check of published rows

From this directory, run `python3 -B verifier.py` with Python 3.9 or newer. No packages, network or scans required. It verifies the local file inventory, crop bounds, sequence counts, recorded attribute comparisons, selected degree positions, decile rules, overlap counts, recorded tails, and the longest chains in the two calibration files. It checks the published counts against the rows. Only a full recomputation regenerates the image ranks and permutation counts. Image interpretations need checking against originals.

### Zodiac and degrees

[The source index](SOURCES.md) gives credits. [images.csv](images.csv) lists zero-based pixel rectangles in the downloaded orientation with exclusive right and bottom edges. Each row represents a scene position. A page can contain more than one. Use the URL and SHA-256 digest, then inspect the entire image as well as the crop. In [cycles.csv](cycles.csv) the sequence is in physical order except for the documented spatial arrangement of Cgm 312. No mirroring or circular wrapping for the literal sequence. Merge adjacent repetitions only in the separate ten-sign comparison. Two holes in Graz 287 are missing images, even though captions survive.

[relectures.csv](relectures.csv) records a separate descriptive check. Join each row on `series`, `item` and `sign` to [images.csv](images.csv). In 147r of Heidelberg 298, compare the dark text just above the rubric with the red initial and the two short lines at the right of the medallion. The former refers to the previous sign. At the Vatican compare the cropped outer scenes with the corresponding Yale panels, without assuming a starting degree or a common reading direction.

The nine binary or categorical traits from [Round 16 C](https://github.com/alxbouchard/voynich-research/blob/f64a4e0ebd565946b754218a022b836db1aa60f2/research/2026-12-26-round-16/PROTOCOL_SERIES.md) exclude Sagittarius, which selected the candidates. Use the same scoring for each crossbowman. A minimum of three observed differences rules out only a model allowing at most two changes. At least seven agreements would justify further inspection. The reference scenes were previously known.

The new [degree-image check](AVANT_DEGRES.md) used six details selected after viewing the Aries section of Heidelberg 832. All six recur at the predicted positions in 833. Neither ordered triplet appears among the 30 Taurus scenes of 833, with wrapping and both directions allowed. A single comparison sign cannot estimate specificity. In [degres.csv](degres.csv) and [sources_degres.csv](sources_degres.csv), select degree 21 or 22 and read the **black** line of text above the small image. Compare the **red** prognostication and the corresponding Latin passage in Munich, view 99. The printed book is illustrative only. For Yale, check both entire Aries panels and 30 locations in [belier.csv](belier.csv). The bodies of the central rams are excluded. None of the required groups is visible around them. No assignment of degree numbers to individual Yale figures follows. The reader had prior knowledge of the Yale illustrations. The selections and controls are internal to this study.

## Recompute botanical results from local images

Tested on macOS arm64, CPython 3.9.6, PyTorch 2.8.0 CPU, NumPy 1.26.4, Pillow 11.3.0, two Torch threads. All commands run offline in a copy of the project with the adjacent [study 90 directory](../2026-12-14-manuscrits-apparentes). Only the binary parameters of [DINOv2-S/14](https://huggingface.co/facebook/dinov2-small/blob/ed25f3a31f01632728cabb09d1542f84ab7b0056/model.safetensors) are needed. Expected SHA-256 `ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1`. [vision90.py](../2026-12-14-manuscrits-apparentes/vision90.py) has its own pinned digest in [extraire.py](extraire.py). The full-page model may have encountered public scans during pretraining.

To list the exact input filenames, URLs and SHA-256 digests in one CSV, run `python3 -B reperes.py` and redirect its output to a file **outside** this directory. With local files already in place, `python3 -B reperes.py --verify "$ORIG" "$NEW"` checks all 1,983 inputs without downloading anything. Both commands require the adjacent study 90 and only Python's standard library.

Prepare two local photo directories outside the checkout. Use the original bytes and the filename `item.jpg` for each row. The catalogues contain the URLs. Obtain only data you are entitled to access. Re-encoded files may fail verification.

- `ORIG` holds 1,602 images from the [study 90 catalogues](../2026-12-14-manuscrits-apparentes/catalogues). Select `ox` (164), `nap` (405), `jac` (383) and `m652` (450) with status `available` in external.csv. Also select `fi` (96) with status `available`, order 10 through 105 in supplement.csv and `search` plus `held` (104) in yale.csv. Hashes are in the corresponding `hash-*.csv`.
- `NEW` holds all 197 images in [penn419.csv](penn419.csv) plus 184 in [autres.csv](autres.csv). The eight high-resolution views in [details.csv](details.csv) are for visual review only.
- `WEIGHTS` is the local file path above. Set all three environment variables before running the following commands from this directory. The controls step for the extension reuses the same 15 known sequences. Both sets of Yale results are exploratory. The script will refuse to overwrite selection tables or features. Each execution needs a fresh output directory.

```sh
set -eu
: "${ORIG:?local S90 images}" "${NEW:?additional images}" "${WEIGHTS:?local checkpoint}"
D=$(mktemp -d)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B extraire.py "$WEIGHTS" "$ORIG" "$NEW" "$D/cache" witnesses
python3 -B plantes.py "$D/cache" "$D/plantes" controls
python3 -B extraire.py "$WEIGHTS" "$ORIG" "$NEW" "$D/cache" search
python3 -B plantes.py "$D/cache" "$D/plantes" select
diff plantes/choix.csv "$D/plantes/choix.csv"
python3 -B extraire.py "$WEIGHTS" "$ORIG" "$NEW" "$D/cache" held
python3 -B plantes.py "$D/cache" "$D/plantes" test
python3 -B extraire.py "$WEIGHTS" "$ORIG" "$NEW" "$D/cache" extra
python3 -B extension.py "$D/cache" "$D/extension" controls
python3 -B extension.py "$D/cache" "$D/extension" select
diff extension/choix.csv "$D/extension/choix.csv"
python3 -B extension.py "$D/cache" "$D/extension" test
python3 -B purdue.py "$WEIGHTS" "$ORIG" "$D/cache"
python3 -B lacunes.py "$D/cache" "$D/lacunes" controls
diff -qr plantes "$D/plantes"
diff -qr extension "$D/extension"
diff -qr lacunes "$D/lacunes"
```

The expected final message is `Controls failed. No Yale comparisons.` This applies to the gapped method only. The wrapper compares fresh output with the released files. Two runs from the same locally archived image bytes gave identical feature arrays on disk for 1,983 inputs. All result tables were byte-identical as well. This does not establish external reproducibility across software versions or a successful re-download.

### Ordered four-image comparison

1. [extraire.py](extraire.py) crops margins by fixed collection-specific fractions, applies the inherited 224-pixel preprocessing and saves only the 384-element global descriptor. [plantes.py](plantes.py) centres and normalizes each gallery and each separate query batch. Rank cosine similarities rounded to seven decimal places with stable ties. Keep the earliest minimum of the product of ranks in positions 1 and 3. Normalize by the square of gallery size only when comparing different galleries in a control. For Yale choose once per gallery per pair. Check positions 2 and 4 **after** locking choices. The criterion is rank ≤ floor(N/10) on every page.
2. The [15 control windows](../2026-12-14-manuscrits-apparentes/resultats-complets/transfer.csv) in each direction are disjoint within each book. A correct result needs the exact book, position and all four admissible ranks. Shift the second and fourth query images together to the next known sequence, with wraparound, for a mismatched continuation. See [both](plantes/controles.csv) [runs](extension/controles.csv). The initial run used the control entry point in the pre-test version of the code. Run the commands above on the final tree.
3. For Yale the two physical orders share six pairs. The unique key is gallery plus the pair of rectos. Across the two results files this gives 384 keys and 165 eligible front pairs. Positions overlap within books, both orders reuse images, and the Penn recto gallery is a subset of Penn. The 35,520 distance comparisons of four-page windows are descriptive.
4. [Exact permutations](plantes.py) hold the rectos and the selected reference positions fixed. Exchange paired versos among bifolia within quire letter and attributed hand, keeping both halves together and preserving their internal order. Include the identity in all 248,832 arrangements. An alert sufficient to proceed requires two disjoint first-choice hits in the same gallery and physical order, without sharing sheets or candidate images, plus an upper-tail proportion ≤ 0.05/6 in the initial search or ≤ 0.05/12 in the extension. No comparison qualifies. Secondary counts for any window are retained separately. The visual screen for contradictory structures also fails the isolated Munich example. See [PLANTES.md](PLANTES.md).

### Gaps allowed, validation only

[purdue.py](purdue.py) processes the full Purdue cutouts. [lacunes.py](lacunes.py) requires two matching catalogue numbers and reciprocal top ranks in both reference books. Ignore tied top ranks after rounding. Ambiguous or missing numbers can compete visually without supporting a match. A chain must increase strictly in all three material orders. Use 9,999 random permutations of Naples page blocks, preserving internal order, seed 261217, and add one to numerator and denominator. Rotate only the known IDs of one reference by one position as a negative control. The resulting tests are on two known families and do not exclude systematic mistakes shared by both references.

Naples passes its predefined conditions. Penn LJS 46 against Florence and Oxford recovers only two of the six selected known motifs, below the minimum of three. The longest chain there does not override this rule. The second control is conditional on prior inspection of the selected motifs. **No gapped comparison was made with Yale.** Full [outcomes](lacunes/results.json) and [stopping rule](AVANT_LACUNES.md).
