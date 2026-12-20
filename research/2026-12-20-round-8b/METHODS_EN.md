# Round 8B · Prospective evaluation after changing the cutoff

[Summary](SUMMARY_EN.md) · [French protocol](PROTOCOL.md) · [Original methods](../2026-12-20-round-8/METHODS_EN.md) · [Results](results/verdict.json)

## What changed

The [original study](https://github.com/alxbouchard/voynich-research/tree/36286723afab4de2094d9ee877cdbc8d9754c861/research/2026-12-20-round-8) stopped at its control check. Its 800 disclosed books became the development material for this follow-up. We used the gap between the highest negative and lowest positive observed scores in that first sample. The midpoint maximizes the minimum distance to those two observed extremes. It can be sensitive to a single unusual observation. We did not assume that separation would persist.

| Step | Public record |
|---|---|
| Original controls and stop | [3628672](https://github.com/alxbouchard/voynich-research/commit/36286723afab4de2094d9ee877cdbc8d9754c861) |
| New cutoff, protocol, scoring inputs, prior commitment to the masked plan | [9c8573d](https://github.com/alxbouchard/voynich-research/commit/9c8573d03b8689249c4ee11620b3a20a9fe0bc55) |
| 800 masked predictions, prior to label release | [d879a40](https://github.com/alxbouchard/voynich-research/commit/d879a409bd1ec76276c023345a40bc7237f02b79) |
| Opened labels, control decision and digests before historical comparison | [affa254](https://github.com/alxbouchard/voynich-research/commit/affa2545182cbfbf25c294ca94cb0791d97525c2) |
| Historical application including all omissions | [837b2b3](https://github.com/alxbouchard/voynich-research/commit/837b2b341460dfc824f2e6e3065dd21cf31400d1) |

The old rule was S > 0.035294117647. The new rule is S > (0.074137931034 + 0.080555555556) / 2 = **0.077346743295**. We committed to one fresh evaluation, with no further adjustment. The [generator, two scoring implementations and derived profile](bundle.json) match the earlier [bundle](../2026-12-20-round-8/development/bundle.json) byte for byte. Only the threshold file differs among the inputs to the masked run. The profile uses the known transcription layout, uncertainty masks, editorial overlap and fitted distributions. No original historical passages were used as test books.

The previous prototype by [Valery35](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) motivated this question. This study uses the local implementation from Round 8. See [issue 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746) for the earlier audit and a distinction between counting repeated triples and identifying how they might have been produced. No third-party code was executed.

## Matched controls and blinding

The [custodian program](../2026-12-20-round-8/keeper.py) drew 200 new seeds, assigned 800 anonymous IDs, shuffled the order and held the plan. Both IDs and seeds were disjoint from the original evaluation. The original pilot and development seeds were excluded. Each seed generates four texts sharing a background and placement schedule. The units of simulation are the 200 matched sets. The two editorial projections of one simulation are dependent. Internal agents shared one machine and account. The commitment checks integrity and preserves the public sequence. This design does not supply an independent institution or an externally authored blind challenge.

Every book has both editions. Two scorers enumerate complete five-word windows, select the same repeated three words across editions with both flanks readable, and require different physical sheets for each pair. They exclude the previously exposed type. The [original specification](../2026-12-20-round-8/PROTOCOL.md) defines prefix handling and counting units. For distinct normalized words we divide the length of their shared beginning by the shorter unit count. Identical normalized words contribute zero. Subtract right similarity from left, average within a triple type and give equal weight to the types. Round each edition score to 12 decimals. S is the lower of those two scores. [study.py](study.py) preserves the original [decision functions](../2026-12-20-round-8/decide.py). It runs [a separate decimal audit](audit_blind.py) before allowing the historical comparison.

Every simulated book had at least 20 cross-sheet pairs, 15 distinct eligible types and eight sheets. All group medians passed the predeclared [diagnostic ranges](../2026-12-20-round-8/PROTOCOL.md#témoins-et-réalisme). For first-word edits both edition medians were positive. For last-word edits both were negative. We required at least 160 positive detections and at most ten flags in each of the three other arms. See [controls](results/controls.json) and [audit](results/audit.json).

| New sample | Current flags | 95% Wilson interval | Flags under old rule on the same books | Central 95% for S | Median S |
|---|---:|---:|---:|---:|---:|
| First-word edit | 198/200 | 96.43–99.73% | 200 | 0.11164 to 0.31335 | +0.20940 |
| Separate preceding word | 0/200 | 0–1.88% | 13 | −0.08596 to 0.05183 | −0.01274 |
| Recurring formula | 0/200 | 0–1.88% | 12 | −0.08543 to 0.04746 | −0.01337 |
| Last-word edit | 0/200 | 0–1.88% | 0 | −0.32689 to −0.13480 | −0.23090 |

Only the current flags determined eligibility. The old cutoff serves as a prespecified descriptive comparison on the same observations. It would have triggered both middle arms on 11 shared backgrounds, plus two separate-word cases and one formula case. These 25 alerts span 14 matched sets. The first-word minimum was 0.05588 and the highest comparator 0.07092. Thus the former perfect rank separation did not persist. All 800 scores and decisions are in [scores.csv](results/scores.csv) and the paired counts in [comparison.json](results/comparison.json).

## Application to the known passages

The comparison uses ZL3b-n and IT2a-n, two transcriptions of the same manuscript. We used the known [inventory of Currier B](../2026-12-20-round-8/inventory.csv), excluding the previously identified pair at f78r.7 and f108r.31 from study 107. The remaining 43 pairs span 33 distinct triples on 61 lines, 17 bifolios and seven quires. They are dependent and previously inventoried. The score was first computed after the simulated control check passed. This is an exploratory material comparison with a fixed rule.

The numbers below are central 95% intervals of simulated **edition scores**. We used linear interpolation at zero-based positions (n−1)p, p = 0.025 and 0.975. These are reference ranges for the model output. They quantify neither posterior probabilities of the procedures nor sampling uncertainty around a historical population mean.

| Source | ZL | IT |
|---|---:|---:|
| MS 408 observed | −0.008417508418 | +0.003703703704 |
| First-word edit | +0.12064 to +0.33682 | +0.11232 to +0.32240 |
| Separate preceding word | −0.07681 to +0.05204 | −0.07448 to +0.06333 |
| Recurring formula | −0.08257 to +0.04896 | −0.07066 to +0.05562 |
| Last-word edit | −0.32678 to −0.12053 | −0.30687 to −0.11505 |

Both historical scores lie below the low end of the positive ranges. Both also lie in the central ranges of the same two competing procedures. These conditions and the full support rule yielded **`reject_this_setting`**. Missing the cutoff alone would not have sufficed. The first-word rule at this setting, with these fitted probabilities and frequency of reuse, gives a poor account of this feature. The test does not exclude occasional editing or other forms of copying. It cannot select between the middle two procedures.

### Recount of contributions

[audit_result.py](audit_result.py) matches every released pair to the original inventory, rechecks the reported similarities using rational arithmetic, reweights the 33 types, checks each omitted quire, recalculates reference endpoints from the blinded scores and checks the classification. It uses released observations without adjusting the procedure. [The pair table](results/pairs.csv) gives the two addresses, the four neighboring forms and the left, right and net contributions in each reading. The exact edition scores are −5/594 and 1/270.

In six pairs at least one flanking form differs across editions. Only one pair changes its numerical contribution. At f80v.20 compare [ZL line 4688](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/ZL3b-n.txt#L4688) with [IT line 3089](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/IT2a-n.txt#L3089). Before the repeated triple `ol cheey daiin`, ZL has `ysheeyqorar` and IT has `ysheey.qorar`. At f84v.11 both [ZL](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/ZL3b-n.txt#L5114) and [IT](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/IT2a-n.txt#L3421) have `qoeedy`. Here IT’s two shared initial units divided by five give an increase of 2/5 for the pair, or 2/165 for the book. This observation explains the sign change. It was identified after scoring and does not enter the decision.

All [seven leave-one-quire-out calculations](results/by_quire.csv) stayed below the book cutoff. The largest remaining S was +0.02315 after omitting T. Omitting M left 14 pairs of ten types, below the support minimum. The [decision rule](PROTOCOL.md) requires stability and adequate support across omissions to favor a procedure. The rejection branch uses the full material with the two edition ranges. We do not claim seven adequately supported replications.

## Limitations and closure

The synthetic groups had median counts of 44–45 pairs, 38–39 distinct triples and 79 contributing lines. The manuscript has more concentrated repetitions. The two middle arms share most of their construction and can give similar scores. The text generator and the similarity measure both implement the concrete idea of preserving part of a word’s beginning. Good recovery of that operation says little about models outside this set. Differences in transcription, scribal conventions and occasion-specific copying could matter. The meaning and purpose of the manuscript remain unresolved. We make no claim of fraud, language identification or translation. Both sets of simulations and the material comparison are now exposed.

## Offline verification

Use the repository or the [standalone ZIP](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8b-2026-12-20.zip) with the original and follow-up folders next to each other. The quick verification uses stored data and the Python standard library. From `research/2026-12-20-round-8b` run

```sh
python3 -I -B test_study.py -q
python3 -I -B replay.py
python3 -I -B audit_result.py
```

For a full numerical replay, use `python3 -I -B replay.py --full --workers 3`. This reconstructs the same synthetic inputs from the opened plan and compares both their digest and the digest of their predictions before replaying the archived historical result. It does not draw new cases. The masked evaluation used Python 3.13.12. The verification also passed on Python 3.14.6.

For the full replay from the standalone kit, save [ZL3b-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/ZL3b-n.txt) and [IT2a-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/IT2a-n.txt) unchanged in one directory and add `--data /path/to/directory`. The [original SHA-256 values](../2026-12-20-round-8/inventory.py#L15-L18) are checked. The files are credited to René Zandbergen, Gabriel Landini, Takeshi Takahashi and contributors named in their headers. See [source credits](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/NOTICE.md). No raw transcription is bundled. The original and new [manifests](MANIFEST.sha256) have separate scopes. The optional [figure script](report_fr.py) uses ReportLab, TrueType system fonts and Poppler. Run it in a separate copy to preserve archived hashes.
