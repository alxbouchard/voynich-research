# The Direction Test

An original 40-second English film with a stereo instrumental score. [Screen text and descriptions](Transcript.en.md) · [Results and technical limits](../METHODS.md) · [Photographic references](../PHOTOS.md)

## Scope

The film illustrates two tests on the same manuscript. The 41 rows from [agreement159.csv](../resultats/agreement159.csv) drive the three dot charts. The first 21 rings appear on the upper line and the next 20 on the lower line, in source order. The two IT settings are identical here. The synthetic example comes from the first trial of the seeded no-message generator. Its link rules were chosen to make this score succeed without plaintext. A 1,000/1,000 result has no implication that the manuscript was produced that way.

The f70v1.12 example uses the [matched choices](../resultats/choices160.csv) and [exact distances](../resultats/proofs.json). It is one of the two common orientation errors, and it was selected after scoring. Only the transcribed labels trade places. The photographs stay with their source positions. The final count is a [lower bound](../resultats/bounds159.csv) on circular orders of the ZL groups in **another inscription**, f67r1.5. It retains their boundary scores in both directions. It does not constrain physical width, neighbouring edit distances or language. The gold markers show three ranks. Equal spacing of the 37 dots is schematic.

## Rebuild

Use macOS with Apple command-line tools, the system fonts Baskerville, Avenir Next and Menlo, Python 3.10 or newer, FFmpeg with libx264 and AAC, and ffprobe. From the repository checkout, first [verify the numerical outputs](../METHODS.md#reproduction). Download the full Yale originals [1006194.jpg, f67r](https://collections.library.yale.edu/iiif/2/1006194/full/full/0/default.jpg) and [1006201.jpg, f70v](https://collections.library.yale.edu/iiif/2/1006201/full/full/0/default.jpg). Save them using the numeric IDs with the .jpg extension in the same folder. The output directory must be new.

```sh
bash research/2026-12-15-le-debut-du-cercle/film/build.sh /path/to/scans /path/to/new-render
```

[Checks before rendering](assertions.py) include both original hashes, the example groups, the lower bound, performance figures, the control and all four distances. [Build](build.sh) produces the MP4, cover, WAV and probe report, decodes the entire file, checks dimensions and timing, then prints hashes. The supplied [digests](delivered.sha256) identify the delivered versions. A different encoder, font or operating system can alter bytes. No scanned image or movie binary is added to this source directory.

## Credits

[Beinecke Rare Book and Manuscript Library, Yale University, MS 408](https://collections.library.yale.edu/catalog/2002046). The camera extracts, rotates or enlarges regions for display. The ink was not retouched. The [Ryan Allen glyph map](https://ryanallen.com/voynich/glyph-map.html) supplied initial location guides on f70v1.12, adapted for the two details. [Source record and contributor credits](../../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The contributors named in that snapshot include nablator, christopear, Shlomo1, EMZS and powder9, with Voynichese Project word boxes. Transliterations by Zandbergen–Landini and the Takahashi interlinear tradition. The [CoreGraphics renderer](rings.c) reuses low-level drawing and typography utilities from the project's [Room for Ink](../../2026-12-15-le-compte-des-lignes/film/film.c). [Counterturn](music.py) is an original synthesized score for this film.
