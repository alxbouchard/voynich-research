# Study 129 | Learning a pair of variable slots from anonymous openings

Read the [question](PROTOCOLE.md), [decisions before fitting](ETALONS.md) and [interpretation in French](RAPPORT.md). All calculations use the Python standard library. The tests used CPython 3.14.6. Source strings, counts and window lengths were already familiar during design. The chronological partitions block training leakage within this run and cannot replace fresh independent evidence.

## Reproduction

Run from this study directory in a full checkout. The first command only checks integrity of the 17 result files. Use a separate checkout for regeneration. Leave assertions enabled.

```sh
set -eu
python3 -B verify129.py
export CIRCA="$(mktemp -d)"
curl -fLsS 'https://medimanus.chs.harvard.edu/app/en/pharmantica/tacuinum_sanitatis' -o "$CIRCA/tac.html"
curl -fLsS 'https://api.wellcomecollection.org/text/v1/b31364317' -o "$CIRCA/fr.txt"
python3 -B control129.py
python3 -B application129.py
python3 -B audit129.py
python3 -B verify129.py
```

- Sources downloaded on 15 December 2026 UTC. The [MediManus text](https://medimanus.chs.harvard.edu/app/en/pharmantica/tacuinum_sanitatis) is the transcription of BnF latin 9333. Two valid responses had different raw checksums because the envelope varies. [data129.py](data129.py) records the first whole response in PINS for provenance and enforces the full main element up to the closing tag (excluded) by SHA-256. The 204 labelled blocks run through 060v for fitting, then to the end for scoring. Repeated labels are disambiguated in file order. Counts are per block. Discard superscript notes, strip leading isolated Roman numbers and HTML, keep Arabic numbers. The fixed input audit on both downloads gave byte-identical output tables.
- [Wellcome Collection b31364317](https://wellcomecollection.org/works/qbfergkx), Dorveaux, *Le livre des simples médecines* (1913), OCR. [Rubric boundaries](dorveaux.csv) were recorded separately using titles, numbers and pagination. The [manifest](https://iiif.wellcomecollection.org/presentation/v2/b31364317) identifies printed pages and plates. The code skips the five missing starts, removes identifiable foliation and note markers, rejoins explicit hyphenation, strips accents and extracts alphabetic runs. It leaves OCR errors, spacing and residual note contamination in place. A single spot check of [another edition](https://archive.org/details/BIUSante_pharma_res011020) informs interpretation only. No wholesale alignment of these witnesses is assumed.
- [Macer](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), 77 ordered entries. The [shared IVTFF reader](../2026-12-12-initiales-masquees/src/corpus.py) checks [IT](../../voynich_20261028/data/IT2a-n.txt) and [ZL](../../voynich_20261028/data/ZL3b-n.txt). Use literal EVA, preserving unusable positions as separate slots. Take the first 24 P0 fields from each eligible face, recording manuscript loci and drawing breaks. The first 12 positions are primary. A break does not consume a slot. This tests a formula in transcription order, even if a line or illustration intervenes. The secondary window specificity check uses only complete pairs of 12. The table of [openings](resultats/openings.csv) reports the first 12 fields and the loci of all 24. Witness prose is recorded by fingerprints and matches to allow checking against its original source.
- [Knapp and Zora](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/NOTES.md#L167-L178) compare entry lengths under proposed identifications. The present work tests a different prediction. It requires no mapping to plant species. It does not reproduce their length analysis.

## Two separate questions

**Learnability.** [axes129.py](axes129.py) replaces each form with an opaque identifier. For a center c, an edge x to z exists when x c z occurs in a training opening. Its weight is the number of openings containing it. Retain complete 2 by 2 subgraphs on four different forms, all distinct from c. Maximize the weakest edge, then the number of distinct openings in the union, then the total edge weight. Abstain on ties or lack of a candidate. Apply only the selected table to the other openings. Require all four cells, coverage at least one quarter, higher incidence than in the paired second windows and two one-sided p values at most 0.005. Each permutation test uses (1 + number at least as large) / 10000. The first shuffles each opening internally and the second shuffles each observed position across available openings. [Historical outputs](resultats/historical.csv) include the offset controls. In a row ending in `_after`, `matched` scores the second window and `lead` and `later` describe the two complete paired windows. No permutation p value is defined for an abstention. Header-only [matches](resultats/formulas.csv) and [histogram](resultats/hist.csv) are intentional.

**Possibility.** Ignore order and adjacency. A form maps to a bit set of openings containing it. Let A and B be the two unions for two disjoint pairs. G and H encode rows with at least one and at least two usable gaps. The covered rows are

```text
(A AND B) OR ((A OR B) AND G) OR H.
```

Each incidence class needs at most four different representatives because a full table contains four forms. Without wildcards, search the pairs by descending support, skipping any that cannot improve the incumbent. With wildcards, fixing A covers H plus the single-gap rows hit by A. The live rows are the gap-free rows hit by A and the single-gap rows missed by A. Bound the remaining gain by the sum of the two separate live supports. The first expensive ZL run was stopped after IT was visible. This optimization changed the traversal, including the order in which ties are seen. The target, inputs, thresholds and all historical results were unchanged. Tables may show one arbitrary attaining witness. A nonexistent word could always be replaced by a distinct existing form without decreasing this permissive bound.

[control129.py](control129.py) checks 200 tiny exhaustive cases with both gap rules, then 100 artificial samples with 34 of 45 and 38 of 50 planted cells, 256 independent background forms and random within-window offsets. Test recovery of all five identifiers on clean openings. Separately test inclusion of every planted row after scrambling each opening and dropping each field with probability 0.10 when gaps are free. Column permutations within each split form negative controls. [application129.py](application129.py) requires the main gate. [audit129.py](audit129.py) performs an independent set-based search on the primary panel with all 690 forms and no incidence reduction. To tie or beat 20, each pair must cover at least 20 rows even if every gap is credited to it. The surviving disjoint pairs of pairs are scored exactly. The audit also checks the absence of any fitting square, all published bounds and witnesses, and the double occurrence at 063v.

The two spelling lists for French in [spelling.csv](resultats/spelling.csv) are post hoc diagnostics. The unlabelled maximum is only a necessary condition for two binary choices under a fixed spelling convention. This cannot identify a language or the meanings of any signs.
