# Sources and chronology

## Fixed records

The base is [718162a](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b). The [discussion on issue 42](https://github.com/alxbouchard/voynich-research/issues/42#issuecomment-7933096402) provides context about page order. No external commenter supplied the labelled validation data. No third-party repository code was used.

| Step on 22 December 2026 UTC | Record |
|---|---|
| 02:17 | [Protocol, existing colour and sheet counts](https://github.com/alxbouchard/voynich-research/commit/68de8359dbec27a8f0323b7119c010f4a9347fbe) |
| 02:21 | [Families and matching rules](https://github.com/alxbouchard/voynich-research/commit/b02a4eacac5c584c0ad1c8ce69bb0cde2f5504d0) |
| 02:26 | [Generator, readers and checks](https://github.com/alxbouchard/voynich-research/commit/a946d508c0cb266716b17874758672a558b82411) |
| 02:26 | [Development scores and cutoff before the held-out run](https://github.com/alxbouchard/voynich-research/commit/4d4b53a0dc9fc5e879a3029eff82b9874f17ada4) |
| 02:29 | [Held-out results, parser and contextual labels before measuring the plates](https://github.com/alxbouchard/voynich-research/commit/428dba69a3a995ebdaa43457c3fe1d70e2e58dee) |
| 02:36 | [Corrected Step inventory, pixel results and matches before predictions](https://github.com/alxbouchard/voynich-research/commit/842373d13f23b4602b0a667c5e065fa618727728) |
| 02:44 | [Printed choices, refits and post-result shuffle audit](https://github.com/alxbouchard/voynich-research/commit/3fa64bf3e24e6e664da7bb8da1ea95058f703685) |

Times are commit times expressed in UTC. The local date was 21 December in Eastern time. The protocol and development cutoff were published before the reserved simulation. The record of contextual coding and the match list were committed locally before their respective next measurements. These records document sequencing by the analyst. They do not constitute third-party registration or an independent lockbox. The development and reserved generators were already known.

## Printed controls

The thirteen Project Gutenberg HTML bundles were obtained on 22 December 2026 UTC. [Archive register](controls/archives.json) gives HTTPS URLs, exact lengths, entry counts and SHA-256 values for each ZIP and HTML member. The bundled illustrations and the extracted text are not redistributed here. The [image register](results/images.csv) stores per-file hashes and measurements. The [prose register](results/prose.csv) gives the plate, image path within the ZIP, token count, normalized token digest and number of literal mentions. A different scan, colour conversion or edition can change a result.

| Work and author | Project Gutenberg edition | Role |
|---|---|---|
| Chester A. Reed, *Flower Guide. Wild Flowers East of the Rockies* | [45676](https://www.gutenberg.org/ebooks/45676) | Preparation, numbered pages 17–208 |
| William Curtis, *The Botanical Magazine* | [I](https://www.gutenberg.org/ebooks/17198), [II](https://www.gutenberg.org/ebooks/17531), [III](https://www.gutenberg.org/ebooks/17672), [IV](https://www.gutenberg.org/ebooks/17979), [V](https://www.gutenberg.org/ebooks/19123), [VI](https://www.gutenberg.org/ebooks/21843), [VII](https://www.gutenberg.org/ebooks/23579), [VIII](https://www.gutenberg.org/ebooks/24670), [IX](https://www.gutenberg.org/ebooks/38382) | One transfer series. The first nine volumes form a single plate sequence |
| Edward Step, *Wayside and Woodland Blossoms* | [59035](https://www.gutenberg.org/ebooks/59035) | Transfer by exact single-species links |
| Edith S. Clements, *Flowers of Mountain and Plain* | [47339](https://www.gutenberg.org/ebooks/47339) | Collective plates, too few distinct images |
| Stewardson Brown, *Alpine Flora of the Canadian Rocky Mountains* | [76618](https://www.gutenberg.org/ebooks/76618) | Too few usable colour images |

Consult the original editions for credits and conditions. All synthetic examples and background rules were written for this experiment. The term “book” in the simulated data denotes a set of 42 artificial pages. No simulation counts as an additional historical publication.

## Earlier material and feasibility

The [original proposal](docs/PROPOSITION.md) is retained as written before calibration. Its future tense describes that earlier stage. The first sentence of the [protocol](PROTOCOL.md) records the base. The image cutoffs and pixel masks derive from the [December 9 study](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-09-mots-et-couleurs/couleurs.py). The [inventory code](docs/inventaire.py) checks four pinned project inputs, cited in the proposal. The IVTFF records supply metadata and the existence of prose lines only. Earlier colour totals and photograph identifiers are joined to this metadata. No prediction uses the manuscript.

The [feasibility ledger](docs/effectifs.json) and [exchange counts](docs/repartitions.json) are included for inspection. The recorded numbers of allowed exchanges are 32, 4 and 1, depending on how much physical context is held fixed. They concern potential designs. They are not significance tests on observed textual predictions. The stronger question has one eligible two-colour candidate, with no independent organ-level labels.
