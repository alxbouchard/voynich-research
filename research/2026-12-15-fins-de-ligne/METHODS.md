# Study 155 · Can shared endings recover line order?

**Result.** The two-character cross-line agreement reported by [marceloadryao (stolenangel), PR 7](https://github.com/alxbouchard/voynich-research/pull/7) replicates against the published marginal shuffle. Under a conditional whole-line shuffle the observed score is ordinary. In a two-way choice the score picks 52 correct orders and 46 inversions in ZL, with 281 ties. The corresponding numbers in IT are 59, 51 and 267. This is a test of one possible use of a descriptive statistic. The PR makes no claim to recover line order or translate the manuscript.

[French report](RAPPORT.md) · [Protocol](PROTOCOLE.md) · [Implementation note](LECTURE.md) · [All primary lines](resultats/lines.csv) · [All primary joins](resultats/joins.csv)

## Evidence and chronology

The input files are [ZL3b-n](../../voynich_20261028/data/ZL3b-n.txt) and [IT2a-n](../../voynich_20261028/data/IT2a-n.txt) from [voynich.nu](https://www.voynich.nu/transcr.html), covering Yale, Beinecke MS 408. The two transliterations of the same pages share evidence. Hand and sheet identifiers come from the files. See [metadata](../../voynich_20261028/data/000_README.txt) and [IVTFF 2.0](../../voynich_20261028/data/IVTFF_format.txt#L743-L755). Input hashes are checked by [lines155.py](lines155.py). No image reannotation was attempted.

The public [original report](https://github.com/marceloadryao/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/RAPPORT.md) and its [counts](https://github.com/marceloadryao/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/resultats/summary.json) were known before this audit. The local commit sequence records the [question and decision rule](https://github.com/alxbouchard/voynich-research/commit/8f1af4ad8480d30e8579bad76011445461781708), [calibration](https://github.com/alxbouchard/voynich-research/commit/92d68e2dcb10d36a12884964b25f8c7ffd53350d), [marginal replication](https://github.com/alxbouchard/voynich-research/commit/5c1ce45ed0acb7a120f73b279ec6289b5260c818) and [implementation decisions](https://github.com/alxbouchard/voynich-research/commit/34693da1d19c29e728e4c70686d48ba8a9683553) before the [order results](https://github.com/alxbouchard/voynich-research/commit/e8c9ca22af347dbe3db5578b7b020ec72bc684bf). The commits were prepared locally for publication together. They document the workflow, without independent registration or a fresh manuscript holdout.

## Reproducing the published comparison

[compare155.py](compare155.py) independently implements [cleaning](https://github.com/marceloadryao/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/src/corpora_and_transforms.py#L109-L122), [paragraph assignment](https://github.com/marceloadryao/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/src/corpora_and_transforms.py#L249-L301) and [Suf2](https://github.com/marceloadryao/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/src/corpora_and_transforms.py#L1162-L1249) with the [published settings](https://github.com/marceloadryao/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/src/run_audit.py#L251-L256). No PR code was executed. The comparison uses all selected pairs. The train/test results for other PR diagnostics are outside this replication.

Within each corpus, use NumPy seed 42, 40 right-side shuffles within the pooled intra-line list followed by 40 in the pooled cross-line list. Exclude equal words and lengths below three before shuffling. The [existing generator](../2026-12-19-fabrication/fabriquer4.py) uses its B settings, the learned `fabriquer3.CHAINE` and seed 42. [Replication](resultats/replication.csv) checks page and token counts, both ratios and both sample z scores at the reported precision for ZL-B, IT-B, ZL-A and generator 4. IT-A is supplementary. Forty shuffles give a noisy mean. The exact mean in each stratum is the sum over endings of the left count times the right count, divided by the pair count.

The source uses `@` and `*` to infer paragraph starts. It also treats `=` as an end flag. [Paragraphs](../../voynich_20261028/data/IVTFF_format.txt#L952-L959) use `<%>` and `<$>`. [Drawing gaps](../../voynich_20261028/data/IVTFF_format.txt#L888-L899) imply spaces. Removing all tags can fuse word fragments. [Marginal comparisons](resultats/margins.csv) first preserve the original token choices and disallow unmarked or cross-paragraph links, then also remove links touching shared lines. Strata are either global or panel and ordered hand pair. This shuffle may reintroduce identical words. Its ratios describe agreement and do not establish a predictive rule.

## Testing the order

[Parsing](lines155.py) splits before filtering. A break in panel, assigned hand, paragraph or admissibility ends a run. Both parts touching `=` are excluded. Strict runs have at least four consecutive normal prose rows. A border with ambiguity, ligature notation or uncertain spacing scores zero. Each adjacency scores one for different legible words of length at least three with identical last two EVA characters. All other edges stay in the denominator and score zero, including after shuffling.

[Randomization](orders155.py) fixes both endpoints of each run. For a pool of *m* mobile lines across *r* runs, let *A* sum all possible fixed-start to mobile and mobile to fixed-end scores. Let *B* sum scores for all ordered distinct mobile pairs. The exact mean is

`A / m + B × (m − r) / (m × (m − 1))`.

The primary pool is one run. The panel and hand sensitivity pools interiors across runs. [Tests](tests155.py) sum the scores over runs for each of 19,999 independent shuffles. The upper probability is (number at least observed + 1) / 20,000. [Distributions](resultats/distribution.csv) and [seeds](resultats/orders.csv) are included. The second test partitions each run from its start into disjoint quadruples, discards any remainder, and compares ABCD to ACBD. A conditional one-sided binomial test among decisive blocks assumes exchangeable orientations. The joint decision requires both probabilities at most 0.025 in each edition and positive excess after each sheet omission.

[Calibration](controls155.py) uses 512 separately drawn interior permutations per run, with seeds offset by 901 from the reference. Each of 1,000 synthetic manuscripts per condition independently draws an order per run from that finite pool, with weight `w` raised to its score. The strong positive, moderate, neutral and reverse settings use `w` of 2, 1.25, 1 and 0.5. This calibrates the global score against those preferences. It cannot exclude small effects. [Exhaustive checks](resultats/exhaustive.csv) cover 20,832 orders in 96 small problems plus known placement examples.

## Offline reproduction

Tested with Python 3.14.6 and NumPy 2.4.6. In a fresh checkout run the following from this directory, with assertions enabled.

```sh
set -e
python3 -B lines155.py
python3 -B controls155.py
python3 -B compare155.py
python3 -B tests155.py
python3 -B audit155.py
python3 -B plot155.py
python3 -B verify155.py
```

[audit155.py](audit155.py) uses the standard library to check exported borders against source rows, recompute primary scores, expectations, tails, decisions and marginal counts. It uses the selected rows and saved distributions, so it does not independently validate every selection decision. [verify155.py](verify155.py) compares output names, byte counts and SHA-256 digests to [RESULTATS.csv](RESULTATS.csv). All 14 outputs were regenerated byte for byte in a separate extraction without using the saved result files as inputs.
