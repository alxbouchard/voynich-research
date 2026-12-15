# Study 138 · Separating the drawings of leaves and flower heads

## Evidence and selection

The question concerns two jointly visible shapes. It does not assign plant names. A positive on historical copies is a sensitivity check in that collection. It cannot establish sensitivity in a different style. Failure of the transfer gate precludes conclusions about how the Voynich was drawn. The [protocol](PROTOCOLE.md) records pilot exclusions and all numerical gates. The local history has the plan at `5a5b76a`, the first scoring program at `5f6ab4a`, the historical votes at `6513606`, the transfer selection and code at `c150fa2` and the Voynich votes at `93db7e8`. These are internal sequencing records. They are not an external preregistration.

* [Purdue Herbal Images](https://tulip.hort.purdue.edu/herbalimages/index.php) provides the sets, scholarly attributions and reproductions. Reference records and their digests are in [study 90](../2026-12-14-manuscrits-apparentes/catalogues/). Use the three HTML bodies named `jac`, `nap` and `m652` in `HIST` exactly as pinned in [documents.csv](../2026-12-14-manuscrits-apparentes/catalogues/documents.csv). Put the 192 [external images](resultats/sources.csv) in `$HIST/sources/<item>.jpg`, where item is the short ID in that file. JAC is the Juliana Anicia Codex in Vienna, NAP the Codex Neapolitanus and M652 the Morgan manuscript. The second set uses 92 NAP and 4 M652 drawings. For example the [Vienna](https://tulip.hort.purdue.edu/herbalimages/results.php?manuscript=JAC) and [Naples](https://tulip.hort.purdue.edu/herbalimages/results.php?manuscript=NAP) entries for 142 use the form `ippomarathon`. Only assignments at family level enter selection. A is the named family, C the comparison plants. Missing family fields outside JAC do not contradict an assignment. A question mark in a family field makes it missing unless the family string names Apiaceae or Umbelliferae. The sample is deliberately enriched. Individual species labels may be disputed.
* [Yale, Beinecke Library, MS 408](https://collections.library.yale.edu/catalog/2002046). Download originals according to [yale.csv](resultats/yale.csv) into `$YALE/<oid>.jpg`. The [inventory of study 131](../2026-12-15-encre-seule/inventory.csv) supplies digests. Ignore its earlier study-specific subset column here. The 120 **pages** reproduce the sample in [study 132](../2026-12-15-racines-et-table/resultats/pages.csv). `choice=1` marks the 62 **leaves** retained for primary analysis. Sheet, assigned textual hand and Currier variety come from that study. Neither the illustrator nor their identity with a textual hand is established.
* The [Allen reference](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) derived from Ryan Allen, *Voynich glyph map*, ryanallen.com/voynich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credits nablator, christopear, Shlomo1, EMZS and powder9 for volunteer tracing. The program selects its ink boxes per page and adds four native pixels on each side. The mask is gray. Coverage of text is imperfect and boxes can cover parts of drawings. No transcription was supplied to the raters. No images are republished here.

## Human-readable rules and recorded responses

Two separate AI contexts per region per experiment, with no shared task history, saw sheets of twelve numbered tiles in different orders. One job received only one region. The same underlying model can make correlated mistakes. Raters were asked to read all sheets in order and give twelve codes and one or two geometric notes per sheet, to avoid identifying the source or inferring features from a supposed family, and to use no other files. Only their categorical votes enter the analysis. The [historic](lectures.json) and [Voynich](votes.json) votes record the decisions in order. Replaying a fresh visual reading will not necessarily give the same results.

* D requires at least two levels of fine leaf division or repeatedly forked filaments. S includes whole blades and single divisions. Multiple stems bearing simple leaves do not count as D.
* U requires at least three distinct rays sharing a small origin and terminating in separate knobs, cups, flowers, stars or further clusters. Petals on one flower, a leaf rosette, ranked fruits or successive forks do not suffice. N requires a legible reproductive ending lacking this pattern.
* X is missing and ? undecided. Neither can vote for absence. Both explicit codes must match. Each trial uses separate SHA-256 orderings and half-open vertical intervals. The JPEG grid program uses a box average on shrinkage. Historical tiles span 0–39% and 39–83% of the available picture. Yale tiles use the same fractions after trimming 5% from each end vertically. Text, leaf and stalk fragments can remain in the other region. Tile indices in [historical](resultats/lectures.csv) and [Yale](resultats/yale_lectures.csv) rows are sheet and position, both one-based.

## Fixed-margin test

Within a stratum let n denote pairs, d positive leaves, u positive tips and t joint positives. Sum t over informative strata, keeping d and u fixed. The weight of each possible t is `choose(u,t) choose(n−u,d−t)`. Multiply these polynomials across strata and sum the observed and higher coefficients. The standardized risk difference is `sum(t−du/n) / sum(d(n−d)/n)`. The code verifies this distribution against direct enumeration through n=9. The null is conditional exchangeability. It may fail for books with related exemplars. The second copy is a robustness check. The two probabilities do not combine as independent tests.

In [famille.csv](resultats/famille.csv) D means assigned to family A and U means positive for that row's geometry. This reuses the table layout. In the [Voynich calculations](resultats/yale_contrastes.csv), n counts all complete cases. The four cells describe only strata with variation between leaf classes. If there is no such stratum the reported effect is blank and the trivial distribution has tail one. **No inferential comparison exists in the primary sample.** The [full tables](resultats/yale_strates.csv) include missing values. Lack of overlap prevents a stability claim from [omitting sheets](resultats/yale_retraits.csv).

## Replay

Use Python 3.14.6 and lxml 6.1.1. Set `HIST` and `YALE` as described above, and `ARB` to a writable scratch directory. Run from this folder. The historical and Yale code paths verify the raw image hashes, even when the sheets are not rerendered. If the source server changes a file, obtain the pinned snapshot before continuing. Computation with the recorded votes only needs the values that are already checked in for `sujets.csv` and `yale.csv`. In that case the two card-making commands can be omitted.

```sh
python3 -B cartes138.py
python3 -B eprouver138.py control
python3 -B eprouver138.py read
python3 -B yale138.py cards
python3 -B yale138.py read
python3 -B verify138.py
```

Optional rendering after generating both lists, with libjpeg-turbo and a C++17 compiler. Set J to the local prefix. The historical arm names and the Yale arm names are disjoint.

```sh
clang++ -O2 -std=c++17 -I"$J/include" -L"$J/lib" grille138.cpp -ljpeg -o "$ARB/grille"
for a in jade lin; do "$ARB/grille" "$ARB/$a" middle < "$ARB/$a.txt"; done
for a in sable ble; do "$ARB/grille" "$ARB/$a" top < "$ARB/$a.txt"; done
for a in ambre or; do "$ARB/grille" "$ARB/$a" middle yale < "$ARB/$a.txt"; done
for a in ciel marine; do "$ARB/grille" "$ARB/$a" top yale < "$ARB/$a.txt"; done
```

The clean replay reproduced all 14 [result files](RESULTATS.csv) and the same 88 contact sheets byte for byte on the original machine. It checks the implementation and preservation of the responses. It does not replicate the rating decisions independently.
