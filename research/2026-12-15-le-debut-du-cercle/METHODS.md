# Choosing a direction on the Voynich rings

**Studies 158–160 · 15 December 2026 · Technical note**

[French report](RAPPORT.md) · [Photographic checks](PHOTOS.md) · [English animation and transcript](film/README.md)

Boundary preferences learned in paragraph text favour the recorded direction on 32, 38 and 36 of the same 41 circular inscriptions, depending on the treatment of uncertain spaces and on the edition. Every ring admits other arrangements with identical forward and reverse scores. A preference for the arrangement with smaller edit distance to fixed neighbours at least three times in four fails in a constrained choice test. No passage is deciphered.

## Reproduction

In a repository checkout, from the repository root, run

```sh
python3 -B research/2026-12-15-le-debut-du-cercle/verify.py
```

The reference environment was CPython 3.14.6 on macOS. Only the Python standard library is needed. Keep assertions enabled. [The verifier](verify.py) writes into a temporary directory, reproduces all 28 CSV and JSON results and compares them byte for byte. Seeds, the ordering of source records and floating-point library calls are part of the reference build. Minor differences in serialization, random sampling or rounding on other runtimes can trip the strict comparison. The verifier never downloads images. To include SHA-256 verification of all 18 Yale files, append `--images /path/to/full-frames` with the original JPEGs named `1006194.jpg` and so on. The [scan manifest](resultats/scans.csv) provides IDs, roles, URLs and hashes. Visual judgements are inputs to the replay. The illustration and film are separate from the quantitative results.

[Inputs](corpus.py) include the [Zandbergen–Landini version 3b](../../voynich_20261028/data/ZL3b-n.txt) and the [modified Takahashi interlinear extract version 2a](../../voynich_20261028/data/IT2a-n.txt), the [existing split](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json) and [photo index](../2026-12-15-encre-seule/inventory.csv). [The IVTFF specification](../../voynich_20261028/data/IVTFF_format.txt#L267-L275) explains the source relationship. One manuscript, two readings. These samples have appeared in earlier explorations. None is a newly discovered independent holdout.

## What was decided when

The local history preserves the order of the decisions and results. The sequence was prepared locally for a single push. This is an exploratory record, without an independent preregistration timestamp.

| Commit | Step |
|---|---|
| [40cfd3e](https://github.com/alxbouchard/voynich-research/commit/40cfd3e49a7a5519dd1902fade98194d54947e11) | Two study questions and decision rules |
| [0bc50a2](https://github.com/alxbouchard/voynich-research/commit/0bc50a2551ea911878cf6ea4c455435a55a4ea37) | Measurement details and the two image inventories |
| [3050d1e](https://github.com/alxbouchard/voynich-research/commit/3050d1e1af025623b22e397282ff03a4d4d44a0c) | Visual comparison and the failed paragraph gate |
| [5d4093e](https://github.com/alxbouchard/voynich-research/commit/5d4093e6e38ff9afc33f5ee26759d6d8aeebdfee) | Orientation controls |
| [082f061](https://github.com/alxbouchard/voynich-research/commit/082f06136202db5a82340f7c216a9cedfc93aa09) | Ring scoring implementation |
| [45f1290](https://github.com/alxbouchard/voynich-research/commit/45f129068127bc9457406d576f496a0db4eac361) | Primary ring results |
| [f6f230c](https://github.com/alxbouchard/voynich-research/commit/f6f230cbf721ca4b313a5799481fa5bbacec3cdf) | New diagnostic defined after the results |
| [47fb7e6](https://github.com/alxbouchard/voynich-research/commit/47fb7e6a28724eecdfe3a4243ada5c9aa9e18cff) | Independent arithmetic, example correction and counting code |
| [6e8da7e](https://github.com/alxbouchard/voynich-research/commit/6e8da7e6b8af7a5119c2ad6dbf9c777e00d27479) | Non-uniqueness certificates |
| [faf7efd](https://github.com/alxbouchard/voynich-research/commit/faf7efd5fe2dd406fafe0a86b5c17a97c73340b7) | Follow-up decision rule after inspecting the number of available pairs |
| [9b72ed3](https://github.com/alxbouchard/voynich-research/commit/9b72ed3b362896f75b713e0254a4422d6cae93eb) | Masked feasibility, distances without their signs and controls |
| [eb11943](https://github.com/alxbouchard/voynich-research/commit/eb1194331d5fa0ef1af936db3eb9b9c887c61c9e) | Choice scoring code |
| [7a3c701](https://github.com/alxbouchard/voynich-research/commit/7a3c7015d57e617ded98a28f52f82740ebd72029) | Matched outcomes |
| [f20369e](https://github.com/alxbouchard/voynich-research/commit/f20369e34a4f40255fb6420c71185ba8500f47f6) | Post-score audit of geometry, bounds and ties, offline replay |

[Initial decisions](PROTOCOLE.md) · [Operational definitions](AVANT.md) · [Bound](BORNE_AVANT.md) · [Choice study](PROTOCOLE_160.md). No changes to estimates or the scoring rule were made after seeing the photographic checks. The counts, alternative arrangements and tests of ties are audits of the information in a score. They do not add independent replications.

## Reading conventions

A group is a transcription field. Lowercase EVA characters are handled literally. A multicharacter EVA spelling can represent a single graphic form. Periods separate fields, commas are either removed or made into separators, and ligature braces are stripped while keeping the contents. Angle-bracket comments, inline changes and paragraph tags are stripped. Explicit `<->` and `<~>` markers block adjacency. There is a silent slot for each such marker. A comment describing a gap has no such effect. An unresolved reading or special code disables both adjacent junctions. Nothing is joined across the disabled field. Slot numbers in the numerical loop tests include silent slots. Field counts and photographic ranks exclude drawings. A group length is an EVA string length, independent of the actual pen width.

The support key is the header quire and bifolium code `$Q$B`. Treat I1, J1, K1 and L1 as four material units for clustering. See the gathering diagrams for [9](https://www.voynich.nu/q09/index.html), [10](https://www.voynich.nu/q10/index.html), [11](https://www.voynich.nu/q11/index.html) and [14](https://www.voynich.nu/q14/index.html). Hand is the header attribution `$H`. The 45 training lines under the mixed f115r header remain in that category. The [inline tags](../../voynich_20261028/data/ZL3b-n.txt#L8271-L8297) refer to hands 2 and 3. Neither reattribution nor a new palaeographic identification is attempted.

## 158 · Large initials as a proposed origin marker

The proposed transfer was from paragraph starts to the first form following a unique visible break. For context see [Zandbergen, section 3](https://www.voynich.nu/wmod/m6_consider.html) and [the earlier discussion of ring origins](https://voynich.ninja/printthread.php?tid=3496), including [editorial choices](https://voynich.ninja/printthread.php?page=2&tid=3496). Our filters differ from earlier published counts.

Two AI readers separately recorded [A](releves/A.csv) and [B](releves/B.csv) from the photographic material without being given transcription data or the target initial rule. They shared a model. They were asked to inspect 16 images, including a frame where no full ring was reported. The pilot and the prose-only image make 18 source files. Panel codes in the image records concern location within a scan. In particular L1 in those records can mean the leftmost or only panel, independently of support L1. [Matching](inventory158.py) uses image, panel, band, high confidence, a box, line or other autonomous mark, and Euclidean distance at most 40 original pixels. All resulting matches were one to one. The final 25 include two bands with two marks each. The preliminary count of 24 was superseded before scoring. Several bands can share a physical interruption. The status `unique_in_both` does not guarantee eligibility under all the text filters.

The positive control uses `P0` and `P1` with `<%>`. A field starting with one of `p t k f` counts as a success, a unanimous alternative also counts, and unknown beginnings contribute only to the upper bound. At least two thirds had to be certain and fewer than a third possible on ordinary lines, both overall and in the target hand. [Control results](resultats/control158.json) also include the mean fraction at other origins per initial line and separate `Pb` summaries. The local control failed at 5/8 in both editions. The threshold was 6/8. We did not map the marks to target initials, compute a target success rate or change the rule. No inference about the first word of a ring follows.

## 159 · Boundary statistics without a start

[Currier](https://www.voynich.nu/extra/curr_main.html) and [project phase 9](../../docs/phases/09_rapport_integral.txt) motivate the focus on cross-space dependencies. The specific task here transfers a fixed boundary score to circular sequences in another format. The [format itself](../../voynich_20261028/data/IVTFF_format.txt#L793-L795) already states that `Cc` follows the clockwise course. Every target is `Cc`. A constant clockwise answer given that metadata would have perfect accuracy. The contrast is between a ring and its reverse, after hiding that information from the score. It measures orientation asymmetry relative to the convention used for straight lines, with internal order within each group held fixed. It cannot infer the historical order of pen strokes, the direction of speech or the language.

### Sampling and calibration

The [scope](resultats/scope159.csv) starts with all 84 circular records in ZL. The mutually exclusive reasons in code order are other hand (10), arc (3), spiral (1), pilot f71r (3), no second edition (9), too short (17). The 41 retained common loci have at least 18 joined fields in each transcription, including unresolved forms, before splitting uncertain spaces. They occupy 19 panels, four supports and a single attributed hand. `fRos.114` is a short arc, the lone `Ca`. It provides no long counterclockwise comparison. Both IT treatments have identical groups and training counts here, leaving three distinct series of measurements.

Fit on `P0` internal adjacencies of the old fit set outside H, I, J, K, L and N. No training edge crosses lines. The 24 training supports supply 1,994 ZL lines or 1,993 IT lines, yielding 13,777, 15,067 and 15,391 valid pairs for ZL joined, ZL split and IT respectively. A separate 21 supports supply panel-wise control blocks. Ordinary controls concatenate `P0` by panel in file order and take disjoint blocks of 30 fields, discarding the tail. Local controls take one full block per eligible hand 4 panel with at least 18 fields of `P0 P1 Pb` in I and J. Connecting consecutive lines and closing these blocks adds imperfect adjacencies. They are positive controls for discrimination of recorded order. They do not constitute independent samples of the circular format.

The [control runs](resultats/control159.json) use seed 1590101, random start and orientation, with 199 shuffle trials and half credit for ties on shuffles only. Ordinary controls recover 320/362, 354/391 and 344/382. Local controls recover 7/9, 8/9 and 9/9 with positive aggregate margins on both supports. The three mixed ordinary rates are .500319, .498830 and .499974. [Blocks](resultats/blocks159.csv) · [Shuffle trials](resultats/shuffles159.csv).

The adversarial [generator](direction159.py) draws 30 final characters uniformly from `yl` and carries the previous final into the next initial through `y→q` and `l→o`. It draws the interior from `ax ee zz sh`. The chain closes. It receives no plaintext. All 1,000 generated sequences score positive and the same 1,000 are used under each treatment. Shuffling gives 401 positive, 193 tied, 406 negative. The construction demonstrates a false semantic inference. It is neither an archaeological model nor an estimate of the fraction of historical generators that would pass.

### Statistic

For final character `a` and initial character `b` set `C[a,b] = count[a,b] + 1/2` over the full 26 × 26 alphabet. Let `R` and `S` be row and column sums and `T` the total. For a group `x` let `i(x)` and `f(x)` be its first and last characters.

```text
w(a,b) = log2(C[a,b] T / (R[a] S[b]))
d(x,y) = w(f(x),i(y)) − w(f(y),i(x))
D = sum of d over the cyclic list, including the closing link
```

An unavailable pair has weight zero. A positive sum above 1e−9 favours the recorded direction and a negative sum below −1e−9 favours its reversal. No target was tied. These log contrasts are not calibrated posterior odds. On a wholly legible closed loop all marginal terms cancel. With gaps, the ends of the remaining runs matter. A [separate raw parser and exact rational implementation](check159.py) doubled the counts and added one, tested 5,518 rotations including the original orientations across 164 records, checked every edge including the 5,101 available ones, and compared exact products with the published rounded summaries. These totals include the duplicate IT run. [Audit](resultats/audit159.json).

| Setting | Correct | Independent ring sign tail | Largest hit count in 4,999 shuffles | Any single edge deleted, still correct | Omit closing link | Omit edges at q-initial groups |
|---|---:|---:|---:|---:|---:|---:|
| ZL joined | 32 | 0.0002154 | 31 | 28 | 33 | 33 |
| ZL split | 38 | 5.240 × 10⁻⁹ | 33 | 38 | 38 | 38 |
| IT | 36 | 3.921 × 10⁻⁷ | 31 | 31 | 37 | 37 |

The predeclared lower threshold was 28/41, plus a positive sum on each support and both one-sided tails at most .025 in every run. The [orientation table](resultats/rings159.csv) includes the counterfactual `worst_for_winner` which removes the best edge for whichever direction won. A negative prediction can turn positive. Robust positive counts above use `min_bits > 0`. Of 31 unanimous positives, 26 survive deletion of any one edge in all runs. Two unanimous negatives include f69v.2 which remains negative under any such deletion. Eight are sensitive to transcription or splitting.

[Shuffles](resultats/permutations159.csv) permute entire groups including unavailable slots within each ring, seed 1592601. No replicate attained the observed count. The corrected tail is (0 + 1)/5,000 = .0002 for each variant. The sign flip and permutation checks have closely related symmetry assumptions, since each permutation has a reversed counterpart with the opposite score. Neither rules out segmentation conventions, copying or stronger structured nulls. Simultaneous sign flips at the support level on aggregate margins give 1/16 = .0625. With four units this cannot meet the primary ring-level cutoff. The [photo audit](PHOTOS.md) is guided by the transcriptions, and the map was built from ZL. It cannot supply independent replication.

## How many orders can have exactly the same two scores?

This [post-score construction](BORNE_AVANT.md) counts a subset of the ambiguity class. A group signature is its ordered pair of first and last characters. Split at unavailable slots, keeping them fixed. In each legible run keep the first and last whole groups fixed. Keep the inventory of whole groups and the directed counts `M[u,v]` of consecutive signatures. This preserves both sets of boundary counts, including at the closing junction even when the file cut splits a legible run. Thus **both directional sums** are individually unchanged, even for a different table of boundary weights. This constructive claim does not depend on having chosen mutual information.

For a run of at least three groups let `t` be its terminal signature and `d[u]` its outdegree. Count directed trees toward `t` by the minor of the row Laplacian with row and column `t` removed. Self loops remain in the degree and cancel from the diagonal. The empty determinant is one. The number of distinct signature sequences with these endpoints is

```text
det((diag(d) − M) without row and column t)
× ∏u (d[u] − 1 + 1[u=t])! / ∏u,v M[u,v]!
```

For each such sequence, distribute the interior groups to positions of their signature. Multiply the factorials of interior signature multiplicities and divide by the factorials of interior whole-group multiplicities. Shorter runs contribute one. Multiply across runs. With `N` anchored possibilities and `m` the lesser of the two multiplicities of the original first and last fields in the full input, at most `m` rotations can place the same two anchors. The reported circular lower bound is `ceil(N/m)`. The physical widths of the ink, plausible linguistics and possible visual constraints are not part of this bound.

See [Whittle (1955)](https://doi.org/10.1111/j.2517-6161.1955.tb00197.x) and [Pethel & Hahs, p. 3](https://arxiv.org/pdf/1302.1500#page=3) for transition-constrained counts. The integer implementation uses Bareiss elimination. In [the second calculation](proofs.py) we instead enumerate all choices of the last distinct successor of each nonterminal vertex, reject any cycle avoiding the terminal, and count the remaining distinct successor queues by successive binomial coefficients. The terminal queue is unrestricted. Each valid set of queues yields a single path because the last exits lead to the terminal and the degrees match the original path. This checks all 164 counts without a determinant. A third method recurses over unused transitions on f67r1.5. For the 37 ZL groups it gives 2,496 signature sequences with 5,760 assignments per sequence. For the 36 IT groups it gives 3,600 and 1,920.

The [synthetic check](CONTROLE_BORNE.md) grouped all 87,380 strings of lengths 1 through 8 over `a aa ab b` by explicit invariant, compared exact counts and checked the rotational bound. A mistaken hand prediction in an extra tiny example stopped the first run. The correction preceded application to the manuscript. [The code](paths159.py) also generates 256 randomized Hierholzer walks and assignments per eligible ring using seed 1592602, keeping a non-rotational witness with as many changed whole-group adjacencies as found in that sample. The ZL joined witnesses lose 689 of 1,157 available ordered pairs by multiset difference. The examples are deliberately selected, without a uniformity or maximum claim. Read [large integers](resultats/bounds159.csv) as integers or strings to avoid spreadsheet rounding. [Witnesses](resultats/examples159.csv) use `|` for silent drawing slots.

## 160 · Recovering positions while holding all boundary information fixed

[The choice protocol](PROTOCOLE_160.md) followed 159. The number of potential pairs and some individual examples were already known. [The matching function](control160.py) uses positions where the target and both neighbours are readable, grouped by first character, EVA length and last character. Smallest classes first, then earliest field, greedily take the earliest two available nonadjacent locations. Block targets and their neighbours from future selection as targets. If the words are identical, skip that comparison but keep the block. No interior determines which locations are offered. Neighbours can be shared but cannot move. File origin affects the matching. The available choices are not an unbiased sample of all word placements in the book.

For each pair, present the unordered alternatives and their two fixed contexts. Sum the four Levenshtein distances, each divided by the longer word length. Prefer the smaller total. Ties abstain. [Masked absolute gaps](resultats/blind160.csv) fixed availability without showing the preferred assignment. [Scoring](choices160.py) used exact fractions, a second edit-distance implementation and swap checks at both the individual and the simultaneous levels.

Let `h` be the number of choices agreeing with the smaller distance out of `n` untied. Reject indifference in favour of positive association using `Pr(Bin(n,.5) ≥ h)`. Reject the specific strong mechanism with `Pr(Bin(n,.75) ≤ h)`. Each cutoff is .025. A strong preference also requires positive balance after removing each support and no rejection at .75. Every setting must agree. The strong-model lower tail is also conservative if the conditional probability of success given previous choices and fixed contexts is always at least .75. A mere marginal average of .75 under arbitrary dependence is insufficient.

| Setting | Untied | Reject .75 at most | Reject .50 at least | Power at .50 against .75 | Power at .75 against .50 | Observed | Upper tail at .50 | Lower tail at .75 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL joined | 51 | 31 | 33 | .9540 | .9647 | 28 | .2879 | .001417 |
| ZL split | 53 | 32 | 35 | .9508 | .9483 | 27 | .5000 | .000135 |
| IT | 63 | 39 | 40 | .9785 | .9853 | 33 | .4007 | .0000858 |

Power here concerns each component rejection separately. It does not apply to the joint cross-edition rule. No p-values were combined. The [calibration](resultats/control160.json) used 1,000 sets of 50 synthetic choices per rule, seed 160231. Each flank was a one-edit variant of its source group. The script swaps the two planted assignments with probability .25 or .50. In 945 and 946 trials it rejected the competing rule, with 15 rejections of each true model. The same measurements on [archived Timm output](../../voynich_phase6/data/timm_generated_text.txt) skip the first data line and close successive 30-group blocks. The 10,823 groups yield 360 blocks, 23 unused, 176 hits, 153 misses, 97 ties. This is a scope check on existing synthetic output, not a rerun of the generator.

### Exact ties after adding the second statistic

The post-score [certificates](resultats/proofs.csv) check all subsets of the matched tie swaps within each ring. Each swap leaves all pointwise boundary features and the total normalized edit distance around the ring unchanged. The fixed sequence of shapes has no nontrivial period, so these are different circular orders. There are respectively 10, 14 and 10 such swaps on 9, 12 and 10 rings. They guarantee 1,024, 16,384 and 1,024 ways of arranging **the set of 41 rings** under each reading, including the original. These products count constructions on distinct locations. They are neither per-ring counts nor evidence of independent observations. They cannot be multiplied with the broader bounds in 159.

For f70v1.12 the original assignment and its swap both cost 89/28. Both candidates are at exactly the same distance from each of the four fixed neighbours. This survives any weighting that uses those distances alone. For f67r1.6 the total is 25/7 under ZL joined and 24/7 under IT. The [exact examples](resultats/proofs.json) include both word forms and all component distances. These results constrain the statistics one could use in a decipherment. They supply no semantics, historical motive or key.
