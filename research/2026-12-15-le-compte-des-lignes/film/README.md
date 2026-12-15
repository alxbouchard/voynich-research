# Room for Ink · The Voynich Manuscript

A 32-second portrait film with English text and an original instrumental score. It visualizes an exploratory measurement from [study 146](https://github.com/alxbouchard/voynich-research/tree/f1f8b32ae0b39d52af8410b8514ad6086adfc508/research/2026-12-15-blanc-au-dessus). [Transcript and scene descriptions](Transcript.en.md) · [English findings](../FINDINGS.md)

## Sources

The photographs are [104r](https://collections.library.yale.edu/iiif/2/1006256/full/full/0/default.jpg) and [112v](https://collections.library.yale.edu/iiif/2/1006269/full/full/0/default.jpg) from [Beinecke Rare Book and Manuscript Library, Yale University, MS 408](https://collections.library.yale.edu/catalog/2002046). Download the two full-size JPEGs from the links above as `1006256.jpg` and `1006269.jpg` respectively. These images are external to this repository. The animated overlays, crops, geometric measurements, script and music were produced for this research project. [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Full data attribution, including Zandbergen–Landini, Takahashi and the volunteer tracers](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). The map supplied word and letter locations adapted here for drawing guides, classification and measurement. Crossbar estimates use the scan and the local reference line of small characters. The film does not reconstruct strokes in missing areas.

## Evidence behind the film

The two contrasting examples were selected for display after analysis. In `lines.csv`, line 35 of f104r ends at x = 1929. The script draws a guide through this location. The zones used in the research are at least 60 native pixels before or after the endpoint. “Under text” includes internal spaces. “Open space” is beyond the end of the preceding line. It does not promise an entirely blank upper region. Shape labels follow EVA. No letter sound is assumed.

`film.c` loads the scan dimensions and the positions of the crossbars for groups 7 and 8 of f104r.36 and 3 and 8 of f112v.30. The two panels for each line have the same scale. Displayed figures are native pixel estimates rounded to one decimal to trace the source table. This precision should not be mistaken for accuracy. The side-by-side panels align the fitted reference lines beneath the selected signs, with separate slopes. The guides measure from that estimate to the crossing of the two stems. The point at the join and the surrounding ring are annotations. The source images remain unchanged.

The dot sequences use `measure=px` in `crossbar_pairs.csv` in source order for each shape. One dot compares two **medians** on a single line. If a shape appears more than once on the same side, that side still contributes one median. In 110 comparisons across 99 lines on 21 page sides, the side beyond the previous paragraph has a higher crossbar 61/72 times for `k` and 27/38 for `t`. The other 22 comparisons go the other way. These pairs are dependent. The comparison is a follow-up on the same images as the primary analysis. It cannot identify a particular person, equivalence of signs, or meaning. See [study methods, positive controls and limitations](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-15-blanc-au-dessus/METHODS.md).

## Build

The review system was macOS with Apple Clang, CoreGraphics, CoreText, ImageIO, Avenir Next, Baskerville, FFmpeg 8.1.2 with libx264 and AAC, and ffprobe. The musical instrument synthesis reuses the project's earlier resonator models with a new score. The score uses Python 3, NumPy (tested with 2.4.6) and FFmpeg. Encoders, fonts and math libraries may change the exact byte output.

From the directory containing this README, use a Bash shell. The commands below make a separate working directory for the generated files. Place the two JPEGs in that directory before running the checksum test. If a hash differs, check the affected input before rendering. The music generator also writes measured levels to `metrics.json`.

```bash
set -eo pipefail
work=$(mktemp -d)
cp film.c score.py build.sh check.sh inputs.sha256 "$work/"
cp ../../2026-12-15-blanc-au-dessus/resultats/{observations,lines,crossbar,crossbar_pairs,summary,crossbar_contrasts}.csv "$work/"
cd "$work"
pwd
# Save the two full-size JPEGs here.
python3 -B score.py
shasum -a 256 -c inputs.sha256
bash build.sh render
bash check.sh | tee quality.txt
```

The checks decode all 960 frames, report loudness and verify the MP4 atom order. `quality.json` and `quality.txt` describe your render. The [original checksums](delivered.sha256) refer to the delivered film and three source files. `bash build.sh frame 348` produces a full-resolution still. `bash build.sh sheet` produces a 12-frame proof. The AAC track has no spoken narration.

## Repeat render

A second build in an empty directory matched all nine source checksums, the compiled program and the AAC stream. The two compressed movies differed in size by 1,619 bytes. Of 960 decoded frames, 794 matched byte for byte, six differed during the opening and 160 from the transition to the end card onward. FFmpeg's SSIM comparison averaged 0.999347, with a minimum of 0.993378. The measurement displays and all dot counts matched exactly. The MP4 checksum identifies the delivered copy. The build does not guarantee identical encoded video bytes.
