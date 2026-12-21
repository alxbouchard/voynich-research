# ASCII sources and credit

21 December 2026 UTC | [Report](README.md) | [Procedure](METHODS_EN.md) | [Original inventory](plan/METHODE.txt)

The only manuscript inputs are two existing ASCII transliterations of Yale University, Beinecke Rare Book and Manuscript Library, MS 408. Both come from the [same project revision](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data). No image, OCR output, external book, translation or external training set entered the analysis. The computer-generated trials emit ASCII initials on the existing masked frame. No phonetic value is assumed.

| File and credit | Version per header | SHA-256 of original bytes |
|---|---|---|
| [ZL3b-n.txt](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt), Rene Zandbergen and Gabriel Landini with EVMT contributors | Eva-, 3b, 13 May 2025 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| [IT2a-n.txt](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt), Takeshi Takahashi, LSI extraction | EvaT, 2a, modified 25 June 2025 | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

Keep original credit, terms and notices. See the [repository notice](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/NOTICE.md) and [upstream transcription catalogue](https://www.voynich.nu/transcr.html) for attribution. No additional licence is claimed on either original. The audit kit includes code, derived observations, addresses and short examples. It does not include the two complete transcriptions. No program retrieves anything from the web.

## Addressing

The [project copy of the IVTFF specification](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IVTFF_format.txt#L888-L925) records separators and interruption markers. A dot is an ordinary space and a comma is a doubtful one. The main frame excludes lines with `<->` or `<~>`. No claim is made that the underlying script uses these exact units. Source annotations Q, B, H, I and L identify quire, sheet in quire, attributed hand, section and Currier class. The study takes them as supplied. Q and B together identify a sheet. M and T designate quires, distinct from the Currier classification. In the primary test both M and T are Currier B.

`f77r.28/4` denotes field four on locus 28 of panel f77r. The location is counted within the transcription record. The example is in [ZL lines 4287 and 4290](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L4287-L4290) and [IT lines 2777 and 2780](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L2777-L2780). Pair IDs L008, L090, L098 and R064 refer to data rows counted from one in each list, excluding the header.

## Project history

The project [Round 11 reader](https://github.com/alxbouchard/voynich-research/blob/7fa18728841cf8ddead9d4ec5b7415141f32400a/research/2026-12-20-round-11/corpus.py) is preserved byte for byte as [reader/corpus.py](reader/corpus.py), SHA-256 `353046973e8fe95c222bd40c01222da965f68ae86aa9827cdc35d567d2ae254c`. The original [plan](plan/PLAN.txt), [masked lists](plan/output/odd_L.csv) and scripts remain as supplied in the proposal, including the original plan's path assumptions and its historical statement that testing had not yet begun. [replay.py](replay.py) assembles that path in a temporary directory, so it does not require a checkout of Round 11.

The base is main at `718162ac949b85c81b750e18c725ccce730adf2b`. The Round 12 branch contains time-ordered local commits. These document our internal sequence of decisions. They are not a third-party preregistration or an independent test of untouched historical data.
