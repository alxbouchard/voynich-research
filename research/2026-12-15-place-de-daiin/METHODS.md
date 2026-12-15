# Local removal test with the target identity supplied

[Report](RAPPORT.md) · [Design](PROTOCOLE.md) · [Pre-score choices](MODELE.md) · [Post-score design](APRES.md)

## Rebuild

CPython 3.14.6, NumPy 2.4.6, assertions enabled. No online calls from these scripts. Set `VOYNICH_REFS` to the directory containing both Latin witnesses, and `PLACE_91` to the directory containing the Vulgate and GC. From this directory run the following in a clean checkout. The programs overwrite the result tables.

```sh
set -e
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B score123.py controls
python3 -B score123.py manuscript
python3 -B copy123.py
python3 -B check123.py
```

The [eligibility and source reader](data123.py) uses [the previous parser and checksums](../2026-12-12-initiales-masquees/src/corpus.py) and [normalisation](../2026-12-08-message-ou-generateur/commun.py). ZL3b, IT2a and [Timm's generated control](../../voynich_phase6/data/timm_generated_text.txt) are in the repository. Obtain [celsus.xml](https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/669d3657637ee44fb0aed2c37dd0f95c2b062193/data/phi0836/phi002/phi0836.phi002.perseus-lat5.xml), [coquina-a.html](https://corpus.atliteg.org/testi/liber-de-coquina-a/93) from Francesca Cupelloni’s edition of the Liber de coquina (A), and [latVUC_vpl.zip](https://ebible.org/Scriptures/latVUC_vpl.zip). For `GC2a-n.txt` see [source provenance](../2026-12-12-initiales-masquees/src/sources.py) and [the distribution](https://www.voynich.nu/transcr.html). Exact hashes are enforced. If bytes change, use the pinned version before reproduction. The example at GC lines 75 and 181 uses its own alphabet. Only the additional copy control needs GC to reproduce the old sheet split. No images are entered into the predictor.

The deletion test differs from [round 20](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round20_aiin.py#L58-L73). No next-token entropy is estimated. The [analysis](score123.py) does not call upstream code from that repository.

## What is conditioned on

Eligibility is from strict EVA P0 rows with hand and Currier group. Commas, unclear fields and the limits of drawing breaks block movement. A row needs exactly one legible token identical to the target. Its original ordinal third is supplied, along with its uninterrupted run, all the other words in order and the entire geometry. Every gap choice must leave the target strictly inside that run. Each possible reconstruction is checked by running the eligibility logic anew. Agreement means identical tuples of parsed fields (including masked slots) and identical break indices, never a guarantee that damaged ink is read correctly. The agreement flag is only used for reporting. The Latin series uses sequential text after normalisation, including the beginning of the Vulgate in the order of the eBible archive. Artificial lines may cross sentence boundaries. No block partition is evidence for historical Latin line breaks.

## Computation

For each fold, centre all candidate features inside their line. Use k−1 for the chosen option among k and −1 elsewhere. For the training matrix X and evaluation matrix U, logits are `U Xᵀ (X Xᵀ + 65 I)⁻¹ Y`. Apply softmax inside each held-out line. Per-line bits are `log2(k × probability of true gap)`. Learning the map in this dual form permits fitting all 4,999 reassignments with the same design. Unknown features at test time have zero coefficient. In particular, the train and test token frequencies are never pooled. The [matrix check](check123.py) constructs a primal solve using only columns in the training set on fold 2 for both models and the first four response vectors. Each of the 2,352 comparisons must agree within 1e-9 bit. The script independently checks the reported ranks, scores and IDs from the per-row tables.

The primary Monte Carlo p is (1 + count of simulated mean scores at least the observed score) / 5,000. Uniform independent gap choices, not arbitrary intrapage dependence, define this reference. The indicator `passes` in a row checks the two numeric thresholds only. The declared manuscript rule additionally requires positive subgroup gains in A, B and the agreement subset in both transcriptions. All subgroup p values are descriptive. `extra_p_uniform` compares the lexical increment against the same uniform null, not against a fully specified copy model. Neither character-level nor full-word statistics are pure tests of meaning. A comparison of texts cannot supply a key.

## Additions and source checks

The design history is [b0a09b0](https://github.com/alxbouchard/voynich-research/commit/b0a09b0b8c8a7a3e02ee5a993b9b349652d3f3f0), then [d963299](https://github.com/alxbouchard/voynich-research/commit/d963299fa2791d473f781074eb51136ebe28cb79) before scores. Both are local history, without external registration. Initial scores were available when the [additional diagnostics](copy123.py) were specified. The [copy settings](../2026-12-19-fabrication/REGLAGES6_A.json) interpolate a vocabulary of the old training sheets. Synthetic manuscripts may share a lexicon with their test folds by construction. Each of the 30 full simulations is tested as one text. No second independent transcription, image, page layout inference or vocabulary discovery is implied. The [manual placement output](resultats/mechanical_scores.csv) uses real reduced ZL rows and an artificial location choice. None of these simulated cases were used to choose score cutoffs.

Yale Beinecke MS 408, direct [f3r.3](https://collections.library.yale.edu/iiif/2/1006080/351,695,1022,146/full/0/default.jpg) and [f6v.7](https://collections.library.yale.edu/iiif/2/1006087/516,929,938,179/full/0/default.jpg) details inspected after scoring. The observed JPEG fingerprints are `32ee048982566679b0b37c42ccaa2ba0629e841ec616b2e87056aadc275de13b` and `8059c53272096e55eaa14b4bb88ed260ec57a57e2f21af28b25bddef733e8899`. The two examples are checks of location, without independent palaeographic validation.
