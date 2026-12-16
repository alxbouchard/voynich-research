# Voynich MS 408 · 46 archived image files

[Source index](https://github.com/alxbouchard/voynich-research/tree/main/sources) · [File checksums](https://github.com/alxbouchard/voynich-research/blob/main/reproduction/files.csv) · [Reconstruction](https://github.com/alxbouchard/voynich-research/blob/main/tools/rebuild_panels.py)

**Français.** Cet ensemble donne accès aux 46 PNG de preuve des phases 40, 41, 42, 44, 45 et 46. Il conserve les recadrages et transformations historiques, y compris les aperçus réduits. Ces fichiers ne représentent ni 46 feuillets indépendants ni une nouvelle validation des lectures. Les dossiers contiennent les coordonnées enregistrées et les notices associées.

**English.** All 46 PNG files are checked against the byte lengths and SHA-256 values of the earlier phase manifests. Multiple panels can come from one page. Some are overviews, rotations or sections of an unwrapped ring. They do not establish what any sign means. Keep the source notices with the corresponding images. Each path is relative to the project root.

## Attribution

- [Cipher manuscript, Yale University, Beinecke Rare Book & Manuscript Library, MS 408](https://collections.library.yale.edu/catalog/2002046). See the relevant `NOTICE.md` or `SOURCES.json`, and the [Yale register](https://github.com/alxbouchard/voynich-research/blob/main/sources/yale.csv) for the exact image IDs, rendition links and checksums. The original photographs cover f68r and f68v in P40, f57v in P41, f49v in P42, f17r in P44 and the folios listed in the notices of P45 and P46.
- **Beinecke Rare Book & Manuscript Library MS 408, f17r**. Multispectral sources for P44 from **The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology**. [Colour source](https://drive.google.com/file/d/1vG_-oLxf1ChLhI2s5NlvQcu8JsHJRTen/view) · [Grayscale source](https://drive.google.com/file/d/1C7Z2sythCjTy6BoPBmUlfYIo0ckzX7dC/view) · [Collection notice](https://drive.google.com/file/d/1nzKNlV2BqCEz3VvheAFZ_4IULFwLExng/view).
- P40 includes the original anchors. P41, P42, P44, P45 and P46 include the recorded geometry. Relative references in historical notes can point outside this subset. Consult the full repository for the reports and other inputs.

## Verify or rebuild

From the repository root, place `Voynich_Yale_images_01.zip`, `Voynich_Yale_images_02.zip` and `Voynich_multispectral_et_analyses_01.zip` in `../inputs`. Use Pillow 12.2.0 and NumPy for reconstruction. The script uses only the archived geometry, image sources and earlier checksums. A different image library may change compressed bytes. The check stops on any unexpected byte difference.

```sh
python3 -B tools/rebuild_panels.py ../inputs
python3 -B tools/rebuild_panels.py ../inputs --out ../Voynich_planches_P40-P42_P44-P46.zip
```

To check a downloaded copy without image libraries, use `python3 -B tools/verify_sources.py ../Voynich_planches_P40-P42_P44-P46.zip`.
