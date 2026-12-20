# Round 11 · Position and initial variation in ASCII

20 December 2026 UTC · [French conclusions](README.md) · [English summary](SUMMARY_EN.md) · [Data, credits and earlier work](ORIGINS.md)

## Replay

Use the standard library, Python 3.10+ on a copy you have reviewed. Byte-for-byte replay was tested with CPython 3.14.6 on arm64 macOS. Seed streams and floating point rounding can be version-dependent. From this folder or the extracted `Voynich-Round-11` folder run the first command without any original text. The other commands use the directory containing the original files. Relative paths below assume a repository checkout. Replace them for an extracted kit. Use real files with the listed digests.

```sh
python3 -I -B verify.py
python3 -I -B audit.py ../../voynich_20261028/data
python3 -I -B replay.py ../../voynich_20261028/data
python3 -I -B replay.py ../../voynich_20261028/data --others /path/to/other-ascii
python3 -I -B viewer.py ../../voynich_20261028/data ../../../Voynich-R11-ASCII.html
```

- [verify.py](verify.py) checks the file set and [manifest](MANIFEST.sha256), counts the 60,000 simulation records and checks the main rates, exact conditional tails, scores and mixture calculation against the individual registers. It does not rerun the simulations or check unlisted upstream material. `--tables-only` skips integrity checks for testing. The manifest does not authenticate its own origin.
- [audit.py](audit.py) reads the two archived ASCII files independently of the measurement modules. The second parser walks separators, keeps all fields, checks local hand changes and regenerates inclusions and exclusions. It checks 7,769 P0 records, 1,527 aligned or misaligned interruption records, 1,091 entries across the three matched tests including overlaps, 63 three-position strata and 3,892 candidates on the 592 edition-specific trials. These are test rows, not independent counts of manuscript sites. This is an internal code audit written after opening the results.
- [replay.py](replay.py) includes both checks. With ZL and IT it rebuilds 45 output files in a temporary directory. With the additional three ASCII files in `--others` it rebuilds 48, including [other.json](results/other.json), [currier.csv](results/currier.csv) and [gc.json](results/gc.json). Exact comparison fails on any changed output. The known readings are never a fresh holdout during replay.
- [viewer.py](viewer.py) combines a [local template](reader.html.in) and the two text files. Give it an unused output path outside the study. The standalone HTML is bytewise ASCII with numeric entities for French. It presents recorded decisions for the 270 ZL and 322 IT trials. No network or manual results submission. It masks the answer for illustration. The embedded answer key is intentionally inspectable. No diagnostic changes the weights shown.

## Timeline and scope

All decision records are **local Git commits**, pushed together after the work. The chronology is auditable within this branch. No external registration, independent time stamp, outside human judgement or sealed historical reserve is claimed. The same manuscript and portions of its layout have been studied repeatedly.

| Local step | Record |
|---|---|
| Reserve three pilot quires for development | [9037daa](https://github.com/alxbouchard/voynich-research/commit/9037daa67e16be7003e09f437eb123da29bad496) · [Design](DESIGN.md) |
| Fix matched contrasts and hidden-location predictions | [6bbc940](https://github.com/alxbouchard/voynich-research/commit/6bbc9402dafc13c5c34f7fde1de8f86cb0d6d2b2) · [Protocol](PROTOCOL.md) |
| Check positive and competing processes, then measure | [32,000 control rows](https://github.com/alxbouchard/voynich-research/commit/64613d481dd29b0af5f2a2aaa98261a5fb6e8463) · [Primary output](https://github.com/alxbouchard/voynich-research/commit/8acb25189783f76763b189bc99fb5d8a8d09634a) |
| Review agreement, word context and alternate notations | [Post-result checks](CHECKS.md) · [Additional editions](OTHER_ASCII.md) · [Currier result](https://github.com/alxbouchard/voynich-research/commit/fe1d7566aaea9f85be559eb73081e34f66afa146) |
| Compare coincident three-position strata | [Diagnostic plan](THREE.md) · [14,000 controls](https://github.com/alxbouchard/voynich-research/commit/6069fcf72de01fcaf6081cad0389e324c476f9b8) · [Result](https://github.com/alxbouchard/voynich-research/commit/6b0219bbbe5d51b95d06d1f1b6c4b2830764f0d7) |
| Challenge an explanation limited to the four letters | [Report before this check and decision rule](https://github.com/alxbouchard/voynich-research/commit/7e10cd0f238696f0fa830cd9c723b3fe7dafb84a) · [14,000 controls](https://github.com/alxbouchard/voynich-research/commit/932496c420edadf6109e9c235edc7011590fffb8) · [Result](https://github.com/alxbouchard/voynich-research/commit/12a7d1a361dafdf95a616f2dad863b53823467d6) |

[corpus.py](corpus.py) reads only pinned files. The source documents are ASCII even though the main parser decodes the two pinned byte sequences with UTF-8. A second reader requires strict ASCII. Distinguish `<->` (aligned interruption D), `<~>` (misaligned), period (M), comma (uncertain), and line onset L. Only numbered P0 text records enter the inventory. Separate rows with `<%>` anywhere and, for the remainder, extra fragments marked `=P0`. The 10 non-opening `=P0` interruptions per edition explain the difference from the prior issue totals. This inventory does not find out which way the pen moved. Its observed zeroes apply to literal initial ASCII characters. Braces, brackets and question marks can obscure the first character. Multiple marks can occur within one line.

For tests, use non-opening `+`, `*`, `@` P0s outside pilot quires A, C and H. A readable group is a nonempty sequence of lowercase letters, with no uncertain separator or misaligned interruption touching it. An interior candidate requires the immediately preceding group to be letters as well. The earlier boundary of that predecessor may be tentative. A narrower check in [short.py](short.py) excludes that case. There is no skipping over an illegible group. Local hand tags on f115r take effect within the panel. Use the supplied Currier A/B, named section and hand 1–5 in the matched tests. The location task uses all continuation lines meeting its own eligibility rules.

## Conditional comparisons

The complete remaining string R begins with `k` or `t` followed by one or more letters. No claim that R is an independent word or unit. [measure.py](measure.py) compares Y among `yR, oR` at D versus M, and Q among `qoR, oR, yR` at L versus D. Strata have identical R, quire, hand, Currier group, section and line-final status. Y also requires the previous group to be in the same final-y class. Role M includes ordinary periods on interrupted lines. L carries no invented left neighbour. A cell needs both positions regardless of outcome. An occurrence may belong to both questions. The common subset restricts to identical locus, field count, field index, sheet, role, tested form and matching variables. It rematches after restriction.

| Test, first arm minus second | First raw | Second raw | Strata | R | Weighted difference, pp | One-sided conditional p | Quire signs + / 0 / − |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Y ZL](results/observed/ZL_Y_cells.csv) | 23/48 | 20/138 | 44 | 28 | +27.36 | 0.000283643 | 9 / 0 / 0 |
| [Y IT](results/observed/IT_Y_cells.csv) | 28/62 | 34/146 | 56 | 31 | +18.30 | 0.00804537 | 8 / 0 / 1 |
| [Q ZL](results/observed/ZL_Q_cells.csv) | 83/115 | 7/45 | 36 | 27 | +41.84 | 5.11e-7 | 6 / 3 / 0 |
| [Q IT](results/observed/IT_Q_cells.csv) | 81/116 | 7/49 | 39 | 25 | +40.42 | 3.00e-7 | 7 / 2 / 0 |

Q uses line start minus restart in code. The French report gives restart minus line start. Unweighted pooling need not reproduce the two weighted percentages. For cell sizes a,b and successes u,v, weight each rate by ab/(a+b). The weighted difference numerator is the sum of u − a(u+v)/(a+b). At fixed margins the tail event is thus a large sum of u. [matched.py](matched.py) distributes u+v labelled successes among slots using integer combinations, then convolves the cell histograms. [verify.py](verify.py) selects the a slots of the first arm from the success and failure pools, using exact rational probabilities. Both assume exchangeability within cells and independent assignments across cells. Repetition, uneven annotation or shared context may violate this assumption. The p-values give no project-wide error guarantee.

Each comparison required ≥35 matched restarts, ≥15 distinct R, ≥6 quires, ≥15 pp difference, one-sided p ≤0.01, positive contrasts leaving out any quire or R and at least four positive quires outnumbering negative ones. Both editions had to pass. [Y details](results/observed/Y.json) · [Q details](results/observed/Q.json). Minimum differences after omitting one quire were +25.40 and +15.39 pp for Y, +37.62 and +34.76 for Q (ZL then IT). The tests compare associations after conditioning. The counts cannot establish whether `q` disappears or whether a writer selects another group.

[followup.py](followup.py) further assesses leverage after the scores were opened. Fix each quire's contribution to the numerator, then flip its sign as a block. Under independent quire sign symmetry, Y gives 1/512 and 2/512 at least as high, Q 1/64 and 1/128, dropping all zero contributions. That symmetry is also a model. The tiny [exact-predecessor subset](results/scope/exact_previous.csv) was found after inspection and is illustrative only. All five rows are shown. Separate diagnostics are in [scope.json](results/scope/scope.json).

## Conditional location

[locate.py](locate.py) sees only fields and separators after replacing the single aligned break with a period. There can be no misaligned mark. Disallow an initial k/t/p/f at every candidate, including the true site. Require at least two admissible options. ZL has 316 suitable single-mark lines before candidate checks, 44 unusable answers and 2 with no distractor. IT has 328, 6 and 0. These trials assume both the existence and the admissibility of a break. Their scores are conditional on that selection.

B uses relative slot number, right length and left ending. L uses B times the line-start factors in the [protocol](PROTOCOL.md). H averages B and L before normalization. D multiplies B by 3 for y and for s outside sh, by 0.35 for q, otherwise by 1. All models normalize across eligible slots. Choose the first in a top tie and report fractional credit separately. The additional d/y/s test did not change this rule. `uniform` in a line register defaults to the first slot when tied. For an actual random draw the expected hit count is the sum of inverse candidate counts, 53.71 ZL and 50.51 IT.

| Lines | D hits | B / L / H hits | D minus B / L / H, mean log2 probability of the true gap |
|---|---:|---:|---:|
| [ZL 270](results/observed/ZL_candidates.csv) | 134 | 107 / 130 / 130 | +0.1858 / +0.0862 / +0.0775 |
| [IT 322](results/observed/IT_candidates.csv) | 139 | 112 / 129 / 130 | +0.1768 / +0.0557 / +0.0564 |
| ZL 180, same answer index and field count | 87 | 72 / 86 / 90 | +0.1601 / −0.0003 / +0.0226 |
| IT 180, same answer index and field count | 82 | 65 / 81 / 83 | +0.1681 / +0.0068 / +0.0251 |
| ZL 104, also same candidates | 40 | 37 / 43 / 42 | +0.0920 / −0.0921 / −0.0426 |
| IT 104, also same candidates | 40 | 37 / 42 / 41 | +0.0886 / −0.0825 / −0.0407 |

The [complete trial sets](results/observed/location.json) meet the primary size, gain, leave-one-quire and top-hit conditions. Gains over L fall to 25/1,024 and 137/2,048 upper-tail whole-quire sign flips. The [partition](results/scope/agreement.csv) shows why agreement matters. Of 104 shared trials, 77 also have identical words and boundaries. On those 77, D gets 33 hits to L's 32, but loses 0.0435 bits per line. The remaining 27 give D only 7 hits against L's 11 or 10. These subsets were inspected after scoring. The stricter comparisons weaken a general claim of superiority. No several-model sweep or threshold revision follows.

## Further questions using exposed data

1. **Can an ordinary mixture suffice?** [three.py](three.py) requires the same family at D, M and L in the same stratum. The previous-y flag is omitted since L has no predecessor. The [exploratory score](THREE.md) is the smaller of two products of positive linear factors at the endpoints of a fixed mixture. Log-concavity puts the minimum at an endpoint. A value ≥20 in both editions, with positive mean contrasts on each quire removal, was required. [Results](results/three/diagnostic.json) are 143.41 and 10.22, so the fixed-mixture challenge fails jointly. Freeing one weight per quire yields 42.29 and 1.67, per stratum 10.64 and 0.53. These scores are neither odds for competing stories nor probabilities of historical truth.

2. **Does a rule affecting only k/t/p/f suffice?** [short.py](short.py) counts `R`, `dR`, `yR` and `sR` for R beginning ch/sh plus at least one additional lowercase letter, excluding k/t/p/f anywhere in the group. It retains the same Y filters and criteria but matches by folded sheet before aggregating by quire. Directly comparable targets do not overlap Y/Q. Out of 81 and 98 eligible restarts, 43 and 50 match. Of 43 and 48 distinct restart lines, 36 and 39 were used in localization. The [follow-up plan](SHORT.md) was written after the earlier results. Its pilot counts of 17/550 and 24/665 at M included unknown Currier. The actual filter removes one and two unmarked pilot entries on f65v, yielding 17/549 and 24/663. No change to evaluation. The [correction before opening](SHORT_CONTROLS.md) reports 20 distinct IT tails instead of the mistakenly typed 21. No threshold changed.

| Other family | D | M | Matched strata with variable outcomes | Difference | Conditional p |
|---|---:|---:|---:|---:|---:|
| [ZL](results/short/ZL_cells.csv) | 14/43 | 3/115 | 15 of 39 | +32.30 pp | 4.16e-7 |
| [IT](results/short/IT_cells.csv) | 16/50 | 8/164 | 20 of 46 | +29.46 pp | 1.70e-6 |

The [diagnostics](results/short/observed.json) give contributions in pp for d, y and s of +20.27, +4.17, +7.85 in ZL and +16.93, +5.66, +6.87 in IT. Deleting any one quire leaves ≥26.79 pp and ≥22.18 pp. Only five quires have nonzero effects, all positive. With whole-quire sign symmetry that is 1/32 for each edition. This limits inference from the small cell-level p-values. Among concordant matched sites the effect is +41.59 pp on 22 restarts against 56 regular spaces. That selection is small. Same-panel sensitivity gives +33.24 pp (23/29 sites) and +28.46 pp (27/54 sites). Uninterrupted comparator lines give +31.55 and +31.10 pp. The sign agrees in ch and sh. The [individual cases](results/short/IT_members.csv) also include disputed readings. [IT f55v.3–4](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1506-L1507) suggests `al.chedy` versus `al<->ychedy`. [ZL](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L2419-L2420) has an uncertain space and `ochedy`. This pair cannot establish equivalence.

This test challenges the **joint** assumption that only a leading k/t/p/f triggers an added character and that other choices are exchangeable at the matched positions. Alternatives include position-dependent selection, segmentation, unequal space and continuation length. In particular, a longer string costs another ASCII character. The four-position filter says nothing about actual pen height. No method here sees a writer deciding to change a particular word.

## Controls and stopping rule

Each cell contains 1,000 fresh simulations at the fixed design. See the [primary table](CALIBRATION.md), [primary controls](results/controls.json), [mixture controls](results/three/controls.json) and [additional controls](results/short/controls.json). The three batches are 32,000 + 14,000 + 14,000 trials. Each test had to detect at least 800 strong positives and at most 50 positives in each named null or reverse arm. They passed. These simulations assess the chosen data-generating cases only. Moderate sensitivity is limited. The ZL/IT counts for moderate effects were 225/300 for Y, 179/210 for Q, 312/334 for location, 541/607 for the mixture score and 456/493 for the family without the four letters.

All code uses Python's local seeded generator. [calibrate.py](calibrate.py) generates fresh choices in matched slots and resamples pilot line templates for masked location. [three.py](three.py) tests fixed mixtures, quire-specific mixtures and a repeat process. The [final controls](SHORT_CONTROLS.md) add variation by panel and repeated choices, including a check that additions restricted to k/t/p/f cannot contaminate the selected set. This last exclusion is intentional by design. It verifies parsing, without covering every historical process.

## Other ASCII readings and scope

In [GC](results/gc.json) the ordinary-group correspondence passes both directions under [the recorded checks](CHECKS.md). None of 3,885 P0 records has an aligned or misaligned mark. Likewise FG supplies none in 3,825. Inserting another edition's marks would defeat this check. CD supplies 216 aligned non-opening marks in five quires, including pilot H. Four remain, below the specified minimum of six. There is no further prediction test on these readings.

[Currier as a documentary check](OTHER_ASCII.md) has 85 non-opening cases with equal indices and layout. The potential exception at f41r.4 is its fifth field, line 1,133. In ordinary aligned cases the letter F has the strongest correspondence to EVA k (24/24 and 88/89 among EVA k, 24/24 and 88/90 in reverse). This is an approximate cross-notation association. All four initials taken together clear both calibration stages, while individual p and f lack adequate support at one or both stages. The [record](results/currier.csv) keeps the disagreement, along with the opening case at f40r.8. The two primary transcriptions agree on `ytedy` at f41r.4. ASCII alone cannot adjudicate the physical sign.

No further thresholds, marker choices or alternative readings are being fitted. Reopening the stronger question would require identified repetition of a passage under different layout conditions, or external evidence that distinguishes selection from alteration. An alignment chosen only because its initial characters fit the proposed rule would be circular.
