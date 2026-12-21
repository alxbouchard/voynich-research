# Sources, versions and credit

**21 December 2026 UTC** | [Results](README.md) | [Methods](METHODS_EN.md)

All manuscript observations are from two ASCII transcriptions of Yale University, Beinecke Rare Book and Manuscript Library, MS 408. The two readings concern one object. We used the project at [718162a](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b) and did not acquire or inspect any image, new OCR output or additional manuscript.

## Local inputs

| Input | SHA-256 of the exact file |
|---|---|
| [ZL3b-n.txt](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt) | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| [IT2a-n.txt](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| [Round 7 shared loci](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-7/data/common-loci.csv) | `2963425e690144b47e7c3c2b775ceb6d0d27c76c5e224b1363da3701ec5146b4` |
| [Round 7 B cells](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-7/results/B/cells.csv) | `6e846841e98ad9a918d7552b519de8868adb1c731780c45a5f4a8fa81838fab5` |
| [Round 7 B effects](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-7/results/B/effects.csv) | `29921953bceca408d954ee212f6e40b16fe1059810c175f8b70cd828ea5b63a6` |

ZL refers to Rene Zandbergen and Gabriel Landini with EVMT contributors, Eva-, version 3b, 13 May 2025. IT refers to Takeshi Takahashi, LSI extraction, EvaT 2a, modified 25 June 2025. The [transcription catalogue](https://www.voynich.nu/transcr.html) and [project notice](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/NOTICE.md) provide attribution context. Keep the original terms. We claim no additional licence on the source transcriptions or external software. This kit contains derived counts and short examples with addresses. The full texts are omitted.

The [original matched test](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-7/METHODS_EN.md#L76) describes the earlier observation and the 100-per-side requirement for its generator comparison. The current study adds the split, conditional test and coverage audit as a new supplement. It changes no prior result. The separate [R12 study](https://github.com/alxbouchard/voynich-research/pull/37) asks about the second group on a line.

### Where to look

| Locus | Two published text rows | Purpose |
|---|---|---|
| f116r.15 | [ZL 8454](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L8454), [IT 5409](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L5409) | `daiin.okeedy` and `al.keedy` |
| f80v.27 | [ZL 4697](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L4697), [IT 3096](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L3096) | Reverse order |
| f55r.12 | [ZL 2407](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L2407), [IT 1501](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1501) | Both alternatives have o |
| f111v.48 | [ZL 7788](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L7788), [IT 5014](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L5014) | Matched counterexample |
| f50v.6 | [ZL 2218](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L2218), [IT 1375](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1375) | Unmatched example |

## External numerical reference

The [follow-up on issue 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7887906534) transmits the four rounded values and a question about a model by Valery35. We credit the reader cited there. We did not authenticate the social-media post or open other links quoted by readers. [The earlier numerical audit](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746) gives the raw 501 counts.

Valery Hronusov / Valery35, [voynich-structure-research, experiments 501-503](https://github.com/Valery35/voynich-structure-research/tree/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503), frozen at `08ec5582907584e69182be08ebf238582b5ca529`. We used method descriptions and numeric facts in read-only mode. No external program was imported, run or bundled. The model, its modifications and the published seeds predate this note. We checked selected metrics rather than reconstructing the full external repository.

| Pinned method or data | Git blob ID at this revision |
|---|---|
| [phase501/data.py](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase501/data.py) | `010168e05128ed5fc3d79d72412bb0d53d3c7719` |
| [phase501/run.py](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase501/run.py) | `3b89f52914af23e62eb2ae061517f37eeb1ba6cd` |
| [phase501/inputs.sha256](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase501/inputs.sha256) | `8efdc9c40c0ebe558efab716f7b080e1fccaf5ed` |
| [phase501/model.sha256](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase501/model.sha256) | `a255fbd35017a2fafeb65817c9ff5b1a34396cac` |
| [phase501/observed.csv](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase501/observed.csv) | `d826eeaa6f3f7f3da8c77cdaacdc7fcc3e1aedec` |
| [phase502/blocks.py](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py) | `bb88f259b8678474f30ab3dce181e165155b0adc` |
| [phase502/scan.py](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/scan.py) | `daa06fe4d7931daf5d2ad3cf446b9d9b2530d7bf` |
| [phase502/observed.csv](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/observed.csv) | `fddca03ab8fc0749805739bd01b3245a2e9b847e` |
| [phase502/checks.csv](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/checks.csv) | `ec94f57f9d5959ddc9099795bcfdaec5845c1993` |
| [phase502/runs.csv](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/runs.csv) | `93b305b3ec66f83da4b99426aaa2294b39daca69` |

[references.csv](references.csv) records the B subset needed to check 2 real profiles plus 36 simulations, SHA-256 `6b260cae72a21876b4eba96cc96d4c39bf50bf231b41794c41ca9a5c182dc469`. For 501 observed and 502 checks, use group B and the numeric fields eligible, n_l, n, l, doubles and singleton_tokens. Join totals for B and length 3 from 502 observed and runs. Retain local, page, sheet, hand and changed alongside total and repeat. Use version for the two observed rows, mode, size, per1000 and seed for the simulations. Simulation blocks come from the 502 checks. Real settings use zero as a placeholder. The 502 modes are orig 0 0, end 0 0 and group 4 10 for seeds 501 to 512. No other rows are needed.

The model builds on the project's [V6 materials](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-19-fabrication/fabriquer4.py). The source hash table at the fixed third-party revision matches [fabriquer.py](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-19-fabrication/fabriquer.py), [fabriquer3.py](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-19-fabrication/fabriquer3.py) and [fabriquer4.py](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-19-fabrication/fabriquer4.py). The local [V6 A settings](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-19-fabrication/REGLAGES6_A.json) hash to `6087cf0e6d199e0e5ab4d0689871f7ab8cd8b5ac5c35acba381af9e74da49b83`. Adding a final LF gives `47396f4b026ab0a2a926fe4dd487a028c7a3d10f451bfaa6a9308856ef238a3c` in the external table. V6 A is intentional even for B. The local implementation records these parameters as constants. It does not run the historical scripts.

## Sequence of decisions

[Initial procedure](https://github.com/alxbouchard/voynich-research/commit/ae5c762e50984e21edd26718aae8f58b11643e50) / [Control gate](https://github.com/alxbouchard/voynich-research/commit/e1f2bcff9a9e1f2794d32119c53d3c33dc9628be) / [Manuscript table](https://github.com/alxbouchard/voynich-research/commit/1bf031a7a040608c09afc43e0eac0ba363f7c370) / [Model check plan](https://github.com/alxbouchard/voynich-research/commit/27c9c29997c7ba27b02e38b9a260510f11348f19) / [Model replay](https://github.com/alxbouchard/voynich-research/commit/6ba9d5af69f7c851f990171a4bb386121c98e05b) / [Retrospective balancing](https://github.com/alxbouchard/voynich-research/commit/e15642225fd18c3647ac89911a4bb9d7f625a30f) / [Retrospective inventory accounting](https://github.com/alxbouchard/voynich-research/commit/84aa0b801298ac5fa046a8442ada3ac69cdb9470).

This sequence records local decisions before publication. It is neither an external registration nor an independent historical reserve. The quantitative results and limitations are preserved even where the planned criterion failed.
