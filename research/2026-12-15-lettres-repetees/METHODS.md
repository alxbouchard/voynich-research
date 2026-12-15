# Study 124 · Identifying an edition before comparing languages

[Report in French](RAPPORT.md) · [Evidence before locating the edition](DOSSIER.md) · [Input manifest](resultats/author_sources.csv) · [Integrity check](verify124.py)

## Inputs and commands

From this directory, use Python 3.14.6 with assertions enabled and Poppler pdftotext 26.07.0. Set `UDHR` to an external directory containing the four unchanged ASCII files listed in [the input manifest](resultats/author_sources.csv), [reddy.pdf](https://aclanthology.org/W11-1511.pdf) and [voynich_now.txt](https://voynich.nu/hist/rand/voynich_now.txt). Put [voynich.now](https://www.voynich.net/reeds/gillogly/voynich.now) in `HEBREU`. `PLACE_91` must be set when importing earlier libraries. It may point at an empty directory for this study. The scripts check the hashes of input files they read and overwrite the tables in `resultats`. They use the other studies' code at the same revision of this repository.

```sh
set -e
export PYTHONDONTWRITEBYTECODE=1
for step in source124 recover124 impact124 spot124 other124 authors124
do
    python3 -B "$step.py"
done
python3 -B verify124.py
```

## What was fixed when

1. Text coverage, the illustrative figure in [Reddy & Knight 2011](https://aclanthology.org/W11-1511/) and the published token counts suggested an edition and an encoding. [The first decision](https://github.com/alxbouchard/voynich-research/commit/73cc80ede56f1f1eeed89cf70117830f2638d202) preceded the first full alignment. Fig. 1 was used to fit the conversion. [A subsequent correction](CORRECTION.md) mapped a stray `c` to `C`. [The recovered statistics](resultats/corrected.json) were recorded before scoring the five clues. The [later checks](other124.py) on Table 3 and page adjacency were suggested after fitting. No retrospective check is a preregistered replication.
2. [Five unaligned proposals](EXTENSION.md) use the fixed solvers of study 121. One distinct plaintext letter for each distinct used cipher symbol, a single substitution, free internal order, five different positions. The two algorithms use key assignment and incidence of signs across a set of five positions. An unreadable character as a wildcard can remove a constraint. Treating it as an ordinary unique alphabet symbol is a different model. The post hoc one-gap audit checks 36 possible signs and one new distinct symbol. The two candidate completions and all positions are public. No guessed letter is promoted to an observation.
3. The [earlier results](https://github.com/alxbouchard/voynich-research/commit/a98c94b0fccb1f62b76cd43e123639e5eae9453a) predate the comparison to Reddy's repository. [Reddy's project description](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/README.md) identifies the work and [her script](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/basic_stats.py#L64) names the B file. The exact files resolve issues that matching totals alone could not. The `H` in all annotated records is distinct from a modern hand or illustration metadata field. Compare the [Landini–Stolfi interlinear](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/) and the [IT2a transcription](../../voynich_20261028/data/IT2a-n.txt) revised in 2025. The full edition's f101r1 and f101v2 occupy the slots of IT f101r and f101v and match their word counts after standardizing gaps.
4. The [comparison script](authors124.py) tests equality of all nonempty annotated B records to the subset of the complete annotated file. It serializes both paged files exactly from these records. It compares position by position, then checks the full multiset of groups on each page. Ordered differences count positions. Changed counts count unmatched occurrences per side. The adjustment for f75v and the truncation of runs of unknowns were identified after inspection. Leave them out when reproducing statistics on the actual files. The entropy uses base 2. Nearest-page ties are checked using exact squared cosines of raw frequency vectors. Contiguity uses immediate indices in the file under study. A different unit of analysis or an unreported filter could explain the open discrepancy.
5. This study establishes a strong candidate for the B sample used in [Hauer & Kondrak 2016](https://aclanthology.org/Q16-1006/). We lack a checksum or complete transcription from their own experiment. Nothing about the choice of source was fitted to a language score. None of these steps translates a word.

## Inspected images

Yale University Library, Beinecke MS 408. JPEG SHA-256 values are for the returned derivatives. A changed JPEG may still depict the same page. The scripts operate on transcriptions and do not read the scans. Independent model inspection of f1r was aided by a choice of shape descriptions. No blind human reading has been obtained.

| Image | SHA-256 |
|---|---|
| [f1r, two lines](https://collections.library.yale.edu/iiif/2/1006076/515,735,2012,245/full/0/default.jpg) | `d67d73f9cb420fd8514258faaf0a859bc8660d5cfbea9b6d0f1b75769438be57` |
| [f1r.4](https://collections.library.yale.edu/iiif/2/1006076/1370,697,379,195/full/0/default.jpg) | `089e2340fa91952df2086cda5ca0bba7a86eac470f416a51cb2cb9aba46f1217` |
| [f1r.5](https://collections.library.yale.edu/iiif/2/1006076/722,757,361,191/full/0/default.jpg) | `0f87b311dee0a6f63643c1bb752687d511b40a4ac74f645c5e13e6b42f10b40d` |
| [f103r, right of upper text](https://collections.library.yale.edu/iiif/2/1006254/1140,326,1250,318/full/0/default.jpg) | `5b4c5bea303289374a24ba09265cf25852e5408458564cc122521fe7a85b469e` |

The integrity check on archived outputs covers both studies 123 and 124. Run the [preceding study's own instructions](../2026-12-15-place-de-daiin/METHODS.md) to regenerate its ten tables. The check alone does not rerun the experiment.
