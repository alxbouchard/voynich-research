# Testing a necessary condition on letter identities

[Protocol](PROTOCOLE.md) · [Gates before manuscript](PORTEE.md) · [Results in French](RAPPORT.md)

## Claim

Take aligned groups and words. A decoding map g is fixed across the text and sends each symbol to exactly one letter. Homophones and arbitrary permutations inside every word are allowed. For an observed symbol s, define A(s) as the set of word indices containing s at least twice. Define B(a) similarly in the plaintext. Necessarily A(s) ⊆ B(g(s)). This holds for each s on each subset of indices and therefore for the largest incidence count across signs. The strongest test against a proposed aligned text compares **the actual sets**. We give [indices for C](resultats/positions.csv) from the annotated source, one-based within each Reddy record. These include records with unknown symbols, reported explicitly. An asterisk is never matched as a sign.

The maximum fraction may become smaller with homophones. It cannot increase. Equality of the maximum is required for a bijection. If the values in the encrypted and reference texts differ, this alone does not rule out a language. In particular the six texts used for calibration are not the plaintext. If a proposed plaintext is required to stay below fraction b, at least max(0, |A(s)| − floor(b n)) words have to change, at fixed n. For the secondary length-specific bound, minimize the sum of integer excesses over candidate letters, keeping the same letter and spelling convention across bins. The maximizers of individual calibration cells can differ between bins. This bound is generous. The global and length-specific gaps can overlap.

## Inputs

Reuse the directories and exact editions in [study 125](../2026-12-15-profils-de-repetition/METHODS.md). Put the nine new JSON files in `UDHR`, with names and original SHA-256 digests in [sources.csv](resultats/sources.csv). This file includes version, license as reported, and download URL. For the source of each text see [Sefaria Export](https://github.com/Sefaria/Sefaria-Export). We count all Hebrew-letter runs in main text fields, flattening nested structures. Normalization removes tags, marks and internal quotes as in [transfer125.py](../2026-12-15-profils-de-repetition/transfer125.py). This keeps editorial matter inside the text. `guide_ar` and `kuz_ar` are Judeo-Arabic and never enter training or gates. The comparison texts in Latin come from [study 123](../2026-12-15-place-de-daiin/METHODS.md). We do not reissue editions or scans.

The earlier five Sefaria JSON files, two Reddy B files, `HEBREU`, `PLACE_91` and `VOYNICH_REFS` inputs are needed. The repository provides IT and ZL, the earlier tables and the Timm and Schinner comparison. For the simulations the program regenerates 30 texts with the seeds and procedure of study 125 and checks hashes against the previous results. The simulations involve reused manuscript forms. They are controls for the inference from a pattern to a message. The presence of Voynich-derived words limits what can be learned from them. The 2016 and 2021 archives used for language ranking in study 125 are not needed in the new calculation.

## Procedure and verification

In a separate checkout with the input paths above, from this directory and with assertions enabled, run the following. Tested with CPython 3.14.6 and NumPy 2.4.6. Files inside `resultats` are rewritten. All 14 files matched byte for byte in a second directory.

```sh
set -e
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for step in bound126 control126 manuscript126 group126
do
    python3 -B "$step.py"
done
python3 -B verify126.py
```

1. [bound126.py](bound126.py) uses six complete texts and 217 non-overlapping blocks of 4,000 per orthography. The final incomplete block counts only in the book total. The two renderings of the same source are paired. In the separate length table, `0/1` with an empty work means no eligible observation, assigned zero as in the program. No result about Hebrew letter impossibility follows.
2. [control126.py](control126.py) uses the same block definition on eight other texts or sections. Draw the reversible mapping with random seed 126101, shuffle each word's letters and verify the sorted decoded list against the source. For the 35-sign homophonic version, sample distinct letters to receive one additional sign and choose uniformly for each occurrence. The program has the test keys to check every inequality. There is **no** key recovery task in this study. A failure of a necessary inequality aborts before output. The two `wrong` fields are zero by that assertion. The deliberately concentrated variants preserve every word's multiplicity profile, even by position, and each sign's totals by length. A target sign in exactly two positions of a recipient replaces another repeated sign. Two unused donor words of the same length with one copy of the target sign and none of the displaced sign receive one copy each in exchange. This is one deterministic pass, with no claim of optimality.
3. [manuscript126.py](manuscript126.py) checks every count by enumerating equal pairs of positions and deduplicating their identity within words. The 49 sets of token hashes must agree with [the earlier reading definitions](../2026-12-15-profils-de-repetition/resultats/queries.csv). Verification uses all rows, including zeros. A tie is shown in `ties` with the first coded value used in the length diagnostic. Simulated and masked controls are in [separate](resultats/copy.csv) [tables](resultats/masked.csv).
4. [group126.py](group126.py) is a diagnostic added **after** inspecting manuscript counts. Triple units have priority over pairs. The new names are unique, the transformation is reversible, and each unmodified sign retains its original count. It uses no selection based on the Hebrew ceiling. See [Claston's keyboard](https://www.voynich.nu/img/extra/v101a.jpg) and [transcription history](https://www.voynich.nu/transcr.html) for the separate v101 convention.

## Chronology

[Protocol](https://github.com/alxbouchard/voynich-research/commit/cbf3bfae94faf665ee38db49ba89c0565d86f32e), [training](https://github.com/alxbouchard/voynich-research/commit/6ee2fbd63e1a25442db426ac154095cdcc035408), [controls](https://github.com/alxbouchard/voynich-research/commit/bca90253af8bf331784d3cad0a6f51877e24e0da), [decision](https://github.com/alxbouchard/voynich-research/commit/2b88b2e22edf6e22966c6eb260cdfb026257d290), [manuscript counts](https://github.com/alxbouchard/voynich-research/commit/f84948c7e7d0f01716003664b2980e17e13e6674), [additional grouping](https://github.com/alxbouchard/voynich-research/commit/c3cdb23d97457bc2959ea5b64ad04dbe52ba7862). These records document work order in a local repository, not third-party preregistration.
