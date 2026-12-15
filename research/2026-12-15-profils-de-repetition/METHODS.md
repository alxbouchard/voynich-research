# Reproducing the published distances, then testing what they identify

[Main report](RAPPORT.md) · [Initial decisions](PROTOCOLE.md) · [Historical transfer](TRANSFERT.md) · [Later laboratory archive](DORABELLA.md)

## What was actually run

The reference implementation is [Bradley Hauer and Grzegorz Kondrak, *Decoding Anagrammed Texts Written in an Unknown Language and Script*, TACL 2016](https://aclanthology.org/Q16-1006/), [source at e86ef47](https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45). We ran their actual Perl driver and probability module, unmodified, for two distribution methods in section 5.2 of the paper. We also implemented the calculations independently in Python. No search for a decipherment, trial language model, alphagram solver, original train/test accuracy replication or English-to-Hebrew lexicon is included here. See [study 118](../2026-12-14-cle-hebraique/RAPPORT.md) for the printed reading and [study 124](../2026-12-15-lettres-repetees/RAPPORT.md) for the sample.

The option `-s` disables filtering and lowercasing of the ciphertext. The data include numeric encodings for genuine signs. The plaintext switch is `-r`. No actual VMS command is in the 2016 README. Our command is a reconstruction tested against several distinct published numbers. The closest reproduction uses 2021 inputs identified later. The original Perl code reports full precision in its ranking output when the target file has a nonmatching language name. We parse this list and compare all entries with the Python calculations before rounding. Agreement means absolute error under 10⁻¹². Ties at 12 decimals share the lowest rank. Unique hits require no tie. CSV output normally rounds to ten decimal places.

## Data

Set `UDHR` to a directory containing these unchanged files. Both archives are read by name, without unpacking their trees. The reference run copies only the two pinned Perl files and selected, validated text file names into a temporary directory.

| Source | Files and verification |
|---|---|
| [Sravana Reddy and Kevin Knight, 2011](https://aclanthology.org/W11-1511/) | Four files in [the previous manifest](../2026-12-15-lettres-repetees/resultats/author_sources.csv). In particular `voy.b.paged.wds` has SHA-256 `723cb2746da37c8272005f71298917abfed60412b23597b2b8aecb95dc7a0ee4`. |
| [Guy Emerson, Liling Tan, Susanne Fertmann, Alexis Palmer and Michaela Regneri, SeedLing, 2014](https://aclanthology.org/W14-2211/) | [udhr-unicode.tar](https://raw.githubusercontent.com/alvations/SeedLing/8b7ed1cfd162982672a9eb3885e1b4b8794904de/seedling/data/udhr/udhr-unicode.tar) · SHA-256 `df1f1819b47b21d287d80a6c272994bc14e52cbdabd9fed927c1122e2feeb25e`. [388 members](resultats/versions.csv), including the eight excluded short files. |
| [Hauer and Kondrak, 2016](https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45) | [langid_probdist.pl](https://raw.githubusercontent.com/bmhauer/hk-langid/e86ef47f79fef9a68438260436050a37e29d4c45/langid_probdist.pl) and [ProbDist.pm](https://raw.githubusercontent.com/bmhauer/hk-langid/e86ef47f79fef9a68438260436050a37e29d4c45/ProbDist.pm) · [pinned hashes](measure125.py). |
| [Bradley Hauer, Colin Choi, Anirudh S Sundar, Abram Hindle, Scott Smallwood and Grzegorz Kondrak, HistoCrypt 2021](https://softwareprocess.es/pubs/hauer2021HistoCrypt-dorabella.pdf#page=5) | [dorabella-code-and-data.tar.gz](https://zenodo.org/api/records/4819086/files/dorabella-code-and-data.tar.gz/content) · [record](https://doi.org/10.5281/zenodo.4819086) · SHA-256 `83c095505dbb94c82a2c586b772321a78a58ea9437b7a01661885de7efabb422`. Select `dorabella-experiments/LanguageIdentification/AccuracyOnSyntheticCiphers/TrainingData/udhr-unicode/udhr-*.txt.tra` with spaces. [380 hashes](resultats/dora_manifest.csv). No files from the parallel directory without spaces. |
| [Sefaria and its contributors](https://github.com/Sefaria/Sefaria-Export/blob/b271cadec2cb978599a7742a7626eefc37a41cfa/books.json) | [Five version-specific URLs, provenance, credits, licenses and hashes](resultats/books.csv) for `kuz_ar.json`, `kuz_heb.json`, `torat.json`, `ikkarim.json` and `sefer.json`. |

Keep `HEBREU` for `oshb.zip` from Open Scriptures Hebrew Bible and `kiddush.json` from Sefaria, and `PLACE_91` for Currier `CD2a-n.txt`. [Links and digests](../2026-12-14-cle-hebraique/sources.csv). Set `VOYNICH_REFS` for `celsus.xml` and `coquina-a.html`. Put `latVUC_vpl.zip` and `GC2a-n.txt` in `PLACE_91`. [Additional data, attribution and simulation details](../2026-12-15-place-de-daiin/METHODS.md). The source archive and the 2016 code are external dependencies, not vendored in this directory. Code and text licenses remain those of the sources. The 2016 authors specify [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for their program. Any adaptations of its calculations in `measure125.py` and `reference125.py` are offered under that license with the credit above. The Zenodo record identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We do not distribute the modern editions.

## Recalculation

Run from this directory in a separate copy. Output tables are overwritten. Tested on arm64 with CPython 3.14.6, NumPy 2.4.6 and Perl 5.34.1. Keep assertions on. No model download or network call is made by the scripts.

```sh
set -e
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for step in positive125 reference125 versions125 transfer125 dorabella125 check125
do
    python3 -B "$step.py"
done
python3 -B verify125.py
```

The decisive reference runs are equivalent to the following, with the 380 relevant files alone in the working directory.

```sh
perl -I. langid_probdist.pl -c 'voy.b.paged.wds' -p 'udhr-*.txt.tra' -d pattern -s
perl -I. langid_probdist.pl -c 'voy.b.paged.wds' -p 'udhr-*.txt.tra' -d unigram -s
```

[check125.py](check125.py) redoes the central distance with 50-digit decimal arithmetic and a separate count of the multiplicity of each symbol. The two program files inside the 2021 archive match the original hashes after the first line is removed. The combined hash in [precision.json](resultats/precision.json) uses the sorted base name, a tab, lowercase SHA-256 hex, and LF per training file. In the Amharic witness replacing Unicode punctuation with spaces and collapsing whitespace on the first 55 source lines reproduces the 55 training lines, including 570 replacements of U+1361. The two-thirds ceiling of the original line count agrees on only 246 of 380 files. No guessed slicing replaces the archive.

## Scoring, coverage and limits

For every word, sort the character multiplicities in decreasing order. The pattern coefficient is the sum over patterns of the square root of the product of the two probabilities. The length coefficient replaces each pattern by its sum. Write these as `B_P` and `B_L`. Conditioning on length gives `B_P = Σ_k sqrt(p_k q_k) B_k`, where `B_k` compares normalized conditional distributions at fixed length. Consequently `B_P ≤ B_L` and the distance splits exactly into `−ln(B_L)` and `−ln(B_P/B_L)`. This second term still weights lengths by the two samples. Column `equal` uses `−ln((B₃+B₄+B₅+B₆)/4)`. Require 20 observations in the reference and 10 in the query at each of these lengths. Ineligible entries are blank. The unigram score compares frequency tables sorted separately with no sign labels. The original pattern reader ignores lengths above 50, while the unigram reader keeps their signs. Leading empty strings from splitting an initially indented filtered line are retained as in Perl. The full SeedLing data include 988 such fields. The 380 laboratory files have none.

The first, locally specified controls use fixed splits at floors of 66% and 83% of retained groups by version. The cipher substitutes distinct private-use characters for distinct input characters in each segment, then shuffles each word. An adversary uses a fresh injection per word. A conflict in the generated keys is recorded before shuffling. It is evidence of the generator used, without claiming a proof from the final text that every alternative key is impossible. The test pairs a translation with other parts of the **same** translation. Recognition rates cannot be extrapolated to medieval writing. [Controls](resultats/controls.csv) and [calibration](resultats/calibration.csv).

The 49 query definitions are in [queries.csv](resultats/queries.csv) and [versions125.py](versions125.py). A row for the 20 pages restricts the other readings to CD's coverage. P0 means a paragraph record with that metadata field, not an assertion that columns of two editions are aligned. The strict reader discards groups containing invalid characters, commas or uncertain fields. The additional comma policies join or split such fields before validation. The EVA unit variant groups `cth ckh cph cfh ch sh iii ii eee ee` greedily. IT and ZL Currier use [the earlier table](../2026-12-15-lettres-repetees/source124.py). RK uses the published file. Frequency analysis of patterns from overlapping readings does not supply independent trials. Distances files keep every version for the primary reading and leading or named candidates for the other readings. The Hebrew files retain its exact rank for every comparison and the number of eligible competitors.

The transfer check uses all top-level text in Torat HaAdam and both editions of the Kuzari, the 613 entries in the unnamed field of Sefer HaChinukh, and the main unnamed field of each of four Maamar sections in HaIkkarim. Strip tags, combining marks and internal quotation marks, then retain Hebrew-letter runs. This removes marks distinguishing some Judeo-Arabic sounds. Editorial additions within the main text can remain. The alternate 22-letter reading merges five Hebrew finals with their ordinary forms. Each text is compared to the **same** reference set as the manuscript. The strongest false-positive controls use a generator whose vocabulary and geometry derive from this manuscript. They test whether arrangements with no new plaintext retain the result. They do not model the spontaneous invention of that vocabulary. No independent evidence about the manuscript's original function follows.

## Chronology

[Initial protocol](https://github.com/alxbouchard/voynich-research/commit/7be44003dd91ab107a4c89a70a12d3c4ad16928c), [masked controls](https://github.com/alxbouchard/voynich-research/commit/f201a5b4381400dcc92728fd2c1acc2bfa515dcd), [first scores](https://github.com/alxbouchard/voynich-research/commit/e63b80250e904716c4db2b2c9125db5ae16cfbd1), [historical transfer decision](TRANSFERT.md), [decision on the later source](DORABELLA.md). These local records establish the order of our work. They were not registered with an independent third party.
