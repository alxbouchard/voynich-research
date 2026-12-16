# Voynich MS 408 · Historical figures and count tables

[Source register](https://github.com/alxbouchard/voynich-research/tree/main/sources) · [Historical file hashes](https://github.com/alxbouchard/voynich-research/blob/main/artifacts/omitted_binary_assets.json) · [Project credits](https://github.com/alxbouchard/voynich-research/blob/main/NOTICE.md)

**Français.** Ces 43 fichiers ont été reconstruits à partir des données et paramètres conservés du projet. Chaque taille et chaque SHA-256 correspondent au registre historique. L’archive ne contient ni nouvelle expérience, ni texte déchiffré, ni journaux recréés.

**English.** These are 43 verified historical derivatives. The archive matches the recorded contents of the individual files, not the packaging of the original research sessions. It also includes this guide and a copy of the Greshko notice. Preserve attribution and check the source terms before reuse. All commands below use the public repository root. The input, output and font paths are examples. Use separate, new output folders.

## f116v · Phase 17

For the 22 captures, nine principal component projections and three comparison plates, credit **The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology**, **Beinecke Rare Book & Manuscript Library MS 408, f116v**. [Collection notice](https://drive.google.com/file/d/1nzKNlV2BqCEz3VvheAFZ_4IULFwLExng/view) · [Original 2014 images](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig) · [Acquisition record](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase17/data/raw_roi_sources.json).

The band PNGs show relative contrast after alignment. The nine projections reuse the recorded principal component analysis (PCA). These are visualizations from phase 17. The [22-band NPZ](https://drive.google.com/file/d/1NoC7KxeJpUhLnyewvAZOYzvcqv0mAJgW/view) contains unenhanced 16-bit ROI values after rotation and cropping. It is a separate file. Its SHA-256 is `4bb679fad02eaeaea1495133919022b3c1e79d427f2fa1bd8633a792885d9c7c`.

```sh
python3 -B tools/rebuild_spectral.py projections /data/f116v_native_roi_22bands.npz /tmp/f116v-verified
python3 -B tools/rebuild_spectral.py panels /path/to/DejaVuSans.ttf /tmp/f116v-verified
```

[Reconstruction](https://github.com/alxbouchard/voynich-research/blob/main/tools/rebuild_spectral.py) uses [stored shifts, coefficients, offsets and display limits](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase17/results/spectral.json). No fit or re-estimation. To reproduce the archive on arm64, the script evaluates the [NumPy 2.3.5 vector log approximation](https://github.com/numpy/numpy/blob/v2.3.5/numpy/_core/src/umath/loops_exponent_log.dispatch.c.src#L540-L662) with [its coefficients](https://github.com/numpy/numpy/blob/v2.3.5/numpy/_core/src/umath/npy_simd_data.h#L112-L123), then rounds each product before adding it in float32 in the published band order. See [NumPy’s SSE arithmetic](https://github.com/numpy/numpy/blob/v2.3.5/numpy/_core/src/common/simd/sse/arithmetic.h#L303-L306) and the [licence](https://github.com/alxbouchard/voynich-research/blob/main/reproduction/NUMPY_LICENSE.txt). This reproduces the checked files only. It does not identify the historical CPU or establish any reading.

The direct local implementation matched 2/22 band PNGs and 1/9 PCA files. Matching the log approximation alone yielded 22/22 and 0/9. Matching both rounding steps yielded 22/22 and 9/9. Tested on arm64 with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Pillow 12.3.0. The separate label rendering used Python 3.14.6, Pillow 12.2.0, Raqm 0.10.3, HarfBuzz 13.2.1, FreeType 2.14.3 and DejaVu Sans (SHA-256 `3fdf69cabf06049ea70a00b5919340e2ce1e6d02b0cc3c4b44fb6801bd1e0d22`). Text layout and PNG compression can change file hashes. The [original panel script](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase17/src/make_figures.py) specifies the labels and boxes.

## Summary charts · Phases 6 to 9

```sh
python3 -B tools/rebuild_graphs.py --out /tmp/charts-verified
```

[Four plots](https://github.com/alxbouchard/voynich-research/blob/main/tools/rebuild_graphs.py) are redrawn only from verified summary tables. No models were fitted. The original plot definitions and phase-specific source credits remain in the reports and directories of [phase 6](https://github.com/alxbouchard/voynich-research/tree/main/voynich_phase6), [7](https://github.com/alxbouchard/voynich-research/tree/main/voynich_phase7), [8](https://github.com/alxbouchard/voynich-research/tree/main/voynich_phase8) and [9](https://github.com/alxbouchard/voynich-research/tree/main/voynich_phase9). Tested with Python 3.12.16, Matplotlib 3.10.8, NumPy 2.3.5 and Pillow 12.3.0.

## Count tables · Phases 2 and 10

```sh
python3 -B tools/rebuild_lm.py --out /tmp/tables-verified
```

Five paths, four distinct files. The two Latin tables without spaces are identical. These are log probabilities of four-character sequences calculated from the frozen input strings. They are little-endian float64 data, never executables. The script uses the original normalization, space convention and smoothing. No key search or evaluation. [Script](https://github.com/alxbouchard/voynich-research/blob/main/tools/rebuild_lm.py) · [Data provenance](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase2/SOURCES_AND_LIMITS.json).

- Julius Caesar, [De bello Gallico](https://github.com/PerseusDL/canonical-latinLit/blob/1b9f321c10eb85985386f135c3974a1f7f0b43b3/data/phi0448/phi001/phi0448.phi001.perseus-lat2.xml), ed. T. Rice Holmes, Perseus Digital Library, Tufts University. The normalized Latin material and its derivatives retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Dante Alighieri, Inferno and Purgatorio, source provided by Michael A. Greshko. See the included `voynich_phase10/data/LICENSE_GRESHKO`. Phase 10 documents [the normalization with spaces](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase10/prepare_boundary_lm.py).
