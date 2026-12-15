# Reading a proposed month · Study 130

Three published readings motivated the test. The [first plan](PROTOCOLE.md) records exposure to those examples. The [supplement](LIGNES.md) was written after seeing the twelve-sector diagram and the proposed alternatives for f33v, before measuring the historical prose endings or counting rhyme pairs. The prespecified outcome is conditional on orthographic assumptions. It is not a test of all Turkic languages.

## Images and signs

[Panel](resultats/panel.csv) contains the Yale IIIF URLs, original SHA-256, centers, rotation and shuffled indices. Use the full-resolution files under `YALE` named by image id with a `.jpg` extension. Original photographs from the Beinecke Rare Book and Manuscript Library, Yale University, MS 408. Word and letter locations use Ryan Allen, *Voynich glyph map*, ryanallen.com/voynich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), nablator, christopear, Shlomo1, EMZS and powder9. See the [archive receipt and changes](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). We sampled estimated centers, not class masks. Automatic placement may reflect the prior letter assignment. The nine subject and wheel crops were located manually with knowledge of their positions. The prose candidates come from a search for the first `o[rs]a` in complete matched strings that also satisfy alignment and size conditions. There were 81 r and 18 s candidates. Eighteen per class were retained by digest. The wheel is a separate domain and its own gate is essential.

Make an empty working directory `ATA` outside the checkout and set the environment variable of that name. Place the [base table](https://turkicresearch.com/docs/BaseAlphabetTrancription.pdf) in it as `base.pdf`. The table and drawings have separate rights. The project distributes coordinates and recorded votes. Regenerating all candidate centers requires the November 2026 snapshot of `allen-glyph-map.zip` under `YALE` with `glyph-map/letters.tsv` SHA-256 `a1db678831f4b914f764a9a83b30e5a00a065928ac5bc58449596dcd8dc8fe23`. The option `--existing` in [panel130.py](panel130.py) instead replays the deposited centers. Run within this study directory.

```sh
python3 -B panel130.py
pdftoppm -scale-to 1180 -singlefile -png "$ATA/base.pdf" "$ATA/base"
J=/opt/homebrew/opt/jpeg-turbo
c++ -O2 -std=c++17 -I"$J/include" -L"$J/lib" proof130.cpp -ljpeg -o "$ATA/proof130"
for j in 1 2;do
 "$ATA/proof130" < "$ATA/plan$j.tsv" | ffmpeg -nostdin -hide_banner -loglevel error -f image2pipe -c:v ppm -i - -frames:v 1 -y "$ATA/board$j.png"
done
python3 -B score130.py
```

The recorded run used the Homebrew prefix above. Use the local libjpeg include and library paths elsewhere. Tool versions can change PNG byte hashes. The [instructions and votes](lectures130.json) are observations by two context-separated AI readers, not recomputable independent human judgments. The program scores those frozen responses in the original shuffled coordinate systems. It uses the expected r/R and s/Z associations for controls. In [calls.csv](resultats/calls.csv) a 1 in a target correctness field means a match to the EVA-based expectation, not confirmation of ATA. [Visual result](resultats/visual.json) records the abstention.

| Location | IT2a / ZL3b source line | GC2a | FG2a example |
|---|---|---|---|
| f67r1.15 | 1782 / 2841 | 1900, `+cosap` | — |
| f68r2.2, group 8 | 1953 / 3116 | 2076, `oyaQ` | 1715, `ORAK` |
| f33v.11, group 4 | 852 / 1400 | 915, `oyap` | 851, joined in `DCCGORAK` |

Line numbers include comments and headers. IT and ZL are in [the repository](../../voynich_20261028/data/). GC and FG are comparison readings from the [IVTFF distributions](https://www.voynich.nu/transcr.html), not program inputs. SHA-256 values are `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` and `a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06` respectively. The six further IT prose P0 matches outside the motivating leaves are f79v.17, f85r1.8, f104v.2, f108v.24, f112r.4 and f112r.6. They are not six independent glosses. ZL joins the end differently in f104v.2 and f112r.6. A P1 example on f84v is outside the population.

## Numbered lines

See [source extraction notes](README130.md) for the three university PDFs, page intervals, and editorial limitations. Put `okun.pdf`, `tosun.pdf`, `simsek.pdf` and [Özcan 2023](https://tdkbelleten.gov.tr/tam-metin-pdf/1087/tur) as `ozcan.pdf` under `ATA`. Use Python 3.14.6, Poppler 26.07.0, the frozen editions and the included [parser](../2026-12-12-initiales-masquees/src/corpus.py).

```sh
LINES130_PDF_DIR="$ATA" python3 -B -m unittest -q test_lines130
python3 -B lines130.py --pdf-dir "$ATA" --audit resultats/audit130.json
python3 -B edges130.py
python3 -B pairs130.py
python3 -B verify130.py
```

All eleven tests ran including the PDF checks. The [receipt](resultats/audit130.json) reports omissions. Poppler layout extraction is sensitive to versions. For the joint IT/ZL sample, require equal numbers of fields at the same locus and blank out any field that is missing or differs. The endpoint denominator includes blanked endpoints. Do not pool the transcriptions. We count `am` literally and compare it with normalized `ak` or `ek`. A specialized graphic ending, a different syllable segmentation or deliberate line filling breaks this comparison.

On each informative line with k hits among n eligible positions the probability assigned to a hit at the edge is kt/(n−k+kt). Solve the conditional score equation for the common odds multiplier t. Convolve the independent Bernoulli laws to invert both tails at 0.005. Lines are likely dependent, so these intervals are model diagnostics. [Informative rows](resultats/informative.csv) include all the counts. [Block omissions](resultats/conditional.csv) give the range of the remaining sum of observed hits minus their null expectations. Artificial multipliers 1 and 6 reuse the observed baskets. They check estimation and power, not the choice of a language or witness.

For the verse check, [pairs130.py](pairs130.py) enumerates all unordered matchings in blocks of 10 or 11, retaining the best consecutive pairing and doubling the tail for the two offsets where applicable. The alternatives for f33v refer to the proposed readings on [pp. 16–26](https://turkicresearch.com/files/articles/84985f2e-212e-4b2f-97da-8903cda2a3ba.pdf#page=16). Normalization ignores selected vowel distinctions, preserves ç and ş, and gives a hit if any pair of allowed endings agrees. The edited poem contains 126 couplets, of which 125 enter 25 complete blocks. The poem is an edited metrical arrangement. Even this narrowly defined test did not have enough negative blocks in the history witness.

## External reading fingerprints

| File | SHA-256 |
|---|---|
| [Illustrated associations](https://turkicresearch.com/files/articles/11.pdf) | `c61b6cc9adcd3b0a1696a6fec8bbe8dffd8f01cdec839577602ebb1c37112adb` |
| [Rhyme diagram](https://turkicresearch.com/files/articles/17.pdf) | `5ead8ec5f6876a3c3afbe708df9c782cf5f40380df534f03814b63e3662e39d4` |
| [ATA 2025](https://turkicresearch.com/files/articles/4071.pdf) | `2c3a5962f51fa6ada1719a181eef9dd4aa5891144af04cf9c35055766244c5f5` |
| Base chart | `97720abb14597ef162cb76d7d49a160819823e5fca2649cdc055fb76add5056d` |
| Proposed f33v readings | `f64804b340f4dd9e5b6aeac53ceee58c671a8d459cbad9d9e129437f950f1b1a` |
| [Numerals](https://turkicresearch.com/docs/PhonoticValuesOfVMNumbers.pdf) | `45a3a4f358b26c64777455eba3636cc9d01d136896a0fb97d8a55a348e41a413` |
| Özcan | `5c4d6af56c804edd0b8926be08897b552cb63e6308aacbe14e09543a12a63304` |
