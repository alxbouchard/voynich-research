# Voynich MS 408 · 50 documented crops

[Research project](https://github.com/alxbouchard/voynich-research) · [Source guide](https://github.com/alxbouchard/voynich-research/blob/main/sources/README.md) · [Rebuild script](https://github.com/alxbouchard/voynich-research/blob/main/tools/rebuild_regions.py)

**Français.** Cet ensemble restitue les 50 fichiers PNG historiques des audits des phases 8, 14, 16 et 31. Chaque empreinte du fichier reconstruit concorde avec celle du document d’origine. Plusieurs cadrages peuvent représenter la même inscription. Cet ensemble ne remplace pas l’atlas et ne valide aucune traduction.

**English.** This is a reconstruction of 50 specific PNG files with matching historical SHA-256 digests. Some boxes overlap. Their selection is a record of earlier work and cannot serve as a fresh blind evaluation. The images do not establish a reading, transliteration or translation on their own.

## Credits and coordinates

- **46 crops** from [Cipher manuscript, Beinecke Rare Book & Manuscript Library, Yale University, MS 408](https://collections.library.yale.edu/catalog/2002046). Yale University Library. Identify each view by the `page` and `oid` columns in `sources/regions.csv`. Original photographs are linked in `original`. Consult [Yale’s reuse guidance](https://library.yale.edu/find-request-and-use/use/using-special-collections/copyright-and-permissions).
- **Four crops** of processed JPEGs of **Beinecke Rare Book & Manuscript Library MS 408, f116v**. Credit **The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology**. See the [collection notice](https://drive.google.com/file/d/1nzKNlV2BqCEz3VvheAFZ_4IULFwLExng/view) and [Lisa Fagin Davis’s introduction](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/). Keep the folio and credits with any reuse.
- `x0,y0,x1,y1` use top-left origin, right and bottom exclusive. Phase 16 applies EXIF orientation before cropping. Other sources use native JPEG coordinates. A live `iiif_preview` is a convenient JPEG rendition and can differ from the archived crop. Use `source_sha256` and `png_sha256` for byte checks. Only 14 phase 31 boxes have an additional historical hash of the decoded pixels.
- `row` is one-based in the cited JSON array, or its `items` array for phase 8. The phase 8 PNG hashes come from [the binary inventory](https://github.com/alxbouchard/voynich-research/blob/main/artifacts/omitted_binary_assets.json). `png_path` is relative to the ZIP root. The diagnostic boxes of phase 31 were added after observation. No new licence is granted for third-party material.

## Reproduce

From a checkout with the original Drive files in a separate directory, run the following. Rebuilding all PNGs needs only `Voynich_Yale_images_01.zip`, `Voynich_Yale_images_02.zip` and `Voynich_multispectral_et_analyses_01.zip`. For one PNG, the script also accepts a matching source image at its archive member path in the supplied directory.

```sh
python3 -B tools/rebuild_regions.py /path/to/archives
python3 -B tools/rebuild_regions.py /path/to/archives --one voynich_phase14/audit/f82v_44.png --out f82v_44.png
python3 -B tools/rebuild_regions.py /path/to/archives --out regions.zip
```

With Python 3.12, Pillow 12.3.0 or 13.0.0 built with zlib-ng 2.3.3 reproduced all 21 phase 31 files directly. For the 29 files of phases 8, 14 and 16, only the lossless IDAT stream needed repacking with standard zlib at level 6, memory level 9, filtered strategy and 65,536-byte chunks. This preserves the filtered image data and colour profile. The tool checks the whole-file digest before allowing output. A different encoder can produce the same pixels with different bytes.

The separate `--matrix` mode uses the four `Voynich_TIFF_bruts_0*.zip` files. It reproduces `voynich_phase17/data/f116v_native_roi_22bands.npz` with NumPy 2.3.5. Each raw capture rotates 90° counterclockwise, then uses the [archived box and band hashes](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase17/data/raw_roi_sources.json). This matrix is outside the 50-crop ZIP. No spectral analysis or reading is performed.
