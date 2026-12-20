# Round 8 · Method and evidence

**Outcome** · The [decision file](results/verdict.json) records `stop_calibration` and `scored: false`. Two of the three competing procedures exceeded the predeclared false alarm cap. The outcome concerns the detector on synthetic data. It leaves the production of the historical text unresolved.

[Summary](SUMMARY_EN.md) · [Original decision rule in French](PROTOCOL.md) · [Freeze record](FREEZE.md) · [All 800 observations](results/scores.csv)

## Scope and origin

The starting point was [the public audit of issue 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746). [Valery35’s experiment 502](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) modifies the first word in a four-word block. Its [neighbor check](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/extra.py#L4-L21) distinguishes identical and different forms. Our follow-up asks how much of the beginning survives **between different forms**. We implemented a separate set of matched simulators, inspired by that operation and [the earlier V6 procedure](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/research/2026-12-19-fabrication/fabriquer3.py#L13-L37). We inspected the external source as text at revision `08ec5582907584e69182be08ebf238582b5ca529`. We ran no external repository code. We make no claim to have reproduced the exact generator, its parameter search or the scripts in experiment 502.

## Public sequence of commitments

| Stage | Published evidence |
|---|---|
| Before simulation | [db23e56](https://github.com/alxbouchard/voynich-research/commit/db23e5610c249c0c7de3846672a260a948261ea2) · protocol, existing inventory, exclusions, commitment to the evaluation plan |
| After pilots, before development | [00fbb44](https://github.com/alxbouchard/voynich-research/commit/00fbb447597d17cd9842f42d111e888d59663704) · simulator, two scorers, gate, pilot settings and diagnostic results |
| Before evaluation | [1407146](https://github.com/alxbouchard/voynich-research/commit/1407146353ecae3d3b730d7d24c7c4a070eb77c6) · 400 development records and fixed threshold |
| Before label release | [af4282d](https://github.com/alxbouchard/voynich-research/commit/af4282d1abda7305c59f9756653761f52eb33a0b) · 800 anonymous predictions and receipt |
| Release | [b51ed2f](https://github.com/alxbouchard/voynich-research/commit/b51ed2f358b025d310f90f8f7948a85e6435c143) · label map, predeclared controls and stop decision |

An internal custodian prepared 200 distinct seeds and 800 masked IDs. The custodian shuffled the stream and held the labels. The scorer saw each pair of readings with a single surrogate ID. Each book stood alone. It never received the mechanism, seed, block positions or another book’s score as a predictor. An additional agent wrote a separate implementation of the score and independently recounted the released results on the same machine. This is an internal separation of roles. The shared local account and absence of a third-party evaluation set limit the strength of the blinding claim. No signed third-party timestamp or external validation is asserted.

The operational note [PROTOCOLE.md](PROTOCOLE.md) describes the custodian’s generic interface. Its example paths and placeholder helper names are illustrative. The commitment called `engagement.sha256` there is published as [plan.sha256](plan.sha256). Use [replay.py](replay.py) to verify this exact run. It checks the code, the canonical [released plan](blind/plan-ouvert.json), [predictions](blind/predictions.jsonl) and [receipt](blind/manifeste.json). It does not generate a new plan.

## Known material and selection

The two plain-text inputs [ZL3b-n.txt](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/voynich_20261028/data/ZL3b-n.txt) and [IT2a-n.txt](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/voynich_20261028/data/IT2a-n.txt) are archived at `4ddcea598c2ee03773de39fd784a147361d1916f`. [inventory.py](inventory.py) pins their byte digests. See the file headers and [source credits](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/NOTICE.md) for René Zandbergen, Gabriel Landini, Takeshi Takahashi and contributors. The two editions describe the same object. The transcription symbols are labels for written forms.

Use numbered P lines in Currier B and the quire, bifolio and hand metadata. Split on full stops and commas. Mark a gap or uncertain token as a break. Search within each line for three consecutive readable words with both immediate neighbors readable. Keep a triple only when it occurs once among eligible windows at that line address in each reading with matching sheet and hand metadata. The slot index may differ between readings. Pair different sheets only. Remove the type `otedy qokedy qokedy` because [study 107](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/research/2026-12-14-messages-en-double/RAPPORT.md) had already exposed an example at f78r.7 and f108r.31. The [inventory](inventory.csv) includes all 44 rows with a flag on the excluded pair. The remaining 43 pairs span 33 distinct triples, 61 lines and 17 bifolios. A line can occur in several pairs. The inventory was known in advance. The historical material is not an untouched sample.

| Known quantity in B | ZL | IT |
|---|---:|---:|
| Lines | 2,478 | 2,466 |
| Readable tokens | 22,579 | 22,797 |
| Readable within-line triples before requiring neighbors | 16,649 | 17,451 |
| Occurrences of types found twice or more | 230 | 198 |
| Types found three times or more | 12 | 10 |

We used these properties and the inventory without computing the historical left–right score. The synthesis profile contains marginal distributions and an editorial correspondence map. [prepare.py](prepare.py) aligns runs of identical tokens at the same line address with the standard library’s SequenceMatcher, automatic junk detection disabled. It retains positions and gaps and derives frequency tables from ZL. It saves no historical passage in reading order. This design borrows information from the target. Generalization beyond its chosen features remains uncertain.

## Four matched writing procedures

For each seed, [generate.py](generate.py) constructs a common background, common block positions and two editorial projections. It samples words by hand and position, sometimes from the same panel, allows immediate repetition, and chooses eligible initial prefixes using the preceding final sign and hand with smoothing. It models no need for an author to express a particular idea. Its fitted continuation table uses the two previous counting units in the 786 most frequent forms. A retouch starts by retaining a randomly chosen strict prefix, possibly empty. It regenerates the tail, reapplies the contextual prefix and enforces a changed output. A rare fallback adds an initial `o` if ten attempts fail.

Non-overlapping four-slot windows in the latent text are selected independently of the words and of whether their neighbors will be readable. A source can be reused. The schedule favors some same-sheet and same-hand destinations, with fallback to the general pool. The source need not come first in historical reading order.

| Code | Operation |
|---|---|
| `first` | At a destination, replace all four words. Retouch the source’s first word and reuse the other three. |
| `independent` | Leave the destination’s existing first word in place and reuse only the final three source words. |
| `formula` | Draw a fresh three-word entry from a separate repertoire for that group. Install it in the source and all its destinations after their existing first words. |
| `last` | Reuse the first three source words and retouch the fourth. The position and edge constraints differ from those of the positive control. |

In the two middle arms, **the preceding words are the same across the paired constructions** for a scheduled reuse. Differences in the three-word content can change which windows are observable or coincide by chance. This shared design limits their diversity. Every simulated edition must match the ordered line addresses, sheet and hand codes, lengths and readability masks of the corresponding input. Both readings of a single book derive from the same latent text.

Two [pilots](FREEZE.md) used 16 and 32 matched seeds with overlap. We recorded descriptive diagnostics only. Settings were then fixed. We used 100 new seeds for development and 200 further seeds for evaluation. Each seed produces four books. The full replay checks separation from known pilot and development seeds. No evaluation book was replaced.

## Score and required performance

1. Remove optional `qo` or `o` only under a full match to `(qo|o)?([ktl][a-z]+)`, retaining group 2. Consume units left to right with priority `cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]`.
2. Identical normalized words get similarity zero. For different forms, divide the number of shared initial units by the unit count of the shorter form.
3. For each eligible pair, subtract the similarity of the right neighbors from that of the left neighbors. Average within each triple type and then equally across types, separately per edition. Round the edition means to 12 decimal places. Use the smaller as S. [score.py](score.py) and [verifier.py](verifier.py) must agree on counts and within 10⁻¹⁰ on edition scores.
4. Use the maximum of zero and each competitor’s ascending 97th score among its 100 development books. This gave [0.035294117647](development/threshold.json). Flag a book only if S strictly exceeds that value and it supplies at least 20 pairs, 15 types and 8 sheets. An insufficient book remains in the denominator. Development alerts in table order were 100, 3, 3 and 0.
5. Demand support in at least 90% of each family, [all specified diagnostic medians in range](PROTOCOL.md), and the correct median signs in both readings for the first and last arms. Require ≥160/200 positive detections and ≤10/200 flags **in each** comparator. Failure of any condition blocks transfer. The historical branch in [decide.py](decide.py) stayed closed.

## Results and limits

| Method | ZL median | IT median | Median S | Flags | Wilson 95% for the flag rate |
|---|---:|---:|---:|---:|---:|
| First | +0.23623 | +0.21642 | +0.21367 | 200/200 | 98.12–100% |
| Independent | −0.00521 | −0.00475 | −0.00962 | **15/200** | 4.60–12.00% |
| Formula | −0.00605 | −0.00642 | −0.01106 | **14/200** | 4.22–11.41% |
| Last | −0.23624 | −0.21837 | −0.24262 | 0/200 | 0–1.88% |

Medians of the smaller scores need not equal the smaller of the medians. All 800 books had adequate support. Median directions, mask checks and the predeclared diagnostic ranges passed. See [controls.json](results/controls.json) for every value and both failure codes. Each interval uses 200 observations in its own family. The four books sharing a seed are matched. Pooling them as independent trials would misstate uncertainty. The observed counts breach the cap even though the two intervals include 5%.

| Median diagnostic | First | Independent | Formula | Last | Historical inventory |
|---|---:|---:|---:|---:|---:|
| Eligible pairs | 43 | 43 | 43 | 44 | 43 |
| Distinct types | 37.5 | 37.5 | 38 | 38 | 33 |
| Contributing lines | 78 | 77.5 | 77 | 78 | 61 |
| Bifolios | 17 | 17 | 17 | 17 | 17 |
| Repeated occurrences ZL / IT | 226 / 199 | 226 / 199 | 226 / 199 | 230 / 202 | 230 / 198 |
| Types occurring at least three times ZL / IT | 11 / 8 | 11 / 8 | 11 / 8 | 11 / 9 | 12 / 10 |

**After opening the labels**, [the descriptive comparison](results/descriptive.json) showed that every positive scored above all controls. The lowest positive was 0.080555555556 and highest comparator 0.074137931034. The independent and formula scores were identical in 77 matched sets. Both triggered in 14 sets, only independent triggered in one, and neither triggered in 185. We made no change to the cutoff or verdict. The disclosed set cannot validate a rule selected from its scores. A stronger evaluation would need independently produced, blinded material with known histories. These results do not identify a historical writing practice or establish a meaning for any word.

## Replay from the evidence

Use a stock CPython interpreter. The original masked run used 3.13.12. The full replay also passed on 3.14.6. No packages or network calls are needed for the numerical verification. Work from this directory.

```sh
python3 -I -B replay.py
python3 -B -S -m unittest discover -q
python3 -I -B replay.py --full --workers 3
```

The first command checks the file manifest, the committed artifacts and arithmetic including the independent [recount](audit_counts.py). The second runs the local test suite. The third rebuilds the profile, inventory, pilots, development records and all masked inputs and predictions, then checks the decision in a temporary directory. With the standalone ZIP, add `--data /path/to/data` for the full command. Save the original bytes of [ZL3b-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/4ddcea598c2ee03773de39fd784a147361d1916f/voynich_20261028/data/ZL3b-n.txt) and [IT2a-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/4ddcea598c2ee03773de39fd784a147361d1916f/voynich_20261028/data/IT2a-n.txt) there first. The [manifest](MANIFEST.sha256) covers the kit except itself. The repository source index records the ZIP digest. Earlier-study links in the original protocol refer to the full repository.

The [illustrated report and chart source](report_fr.py) is optional and uses ReportLab, TrueType fonts and Poppler. The chart keeps the exact horizontal score for each book. Vertical shifts only separate dots. The rendering environment affects font metrics and PDF and PNG bytes. Regenerate in a separate copy to preserve the original file hashes.
