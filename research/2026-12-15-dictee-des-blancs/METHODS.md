# Study 140 · Can each written space be inside a fixed indivisible template?

The [design](PROTOCOLE.md) preceded calibration (commits `96d50a5` and `d92cd96`). The free dictation in the design is a new construction. Its original ten entries only motivate the capacity threshold. The actual feasibility problem allows *every* dictionary of pairs of nonempty strings that straddle a gap. Framing material of any positive length at the outer ends of each independent segment is free. A segment with n words has n−1 template uses. Printed characters are the indivisible units here. This deliberately allows a cut even inside a possible multigraph. The result is conditional on the spacings and character strings being copied without change.

## Reproduce offline

With Python 3.14.6 and assertions enabled, the following checks re-read the input files, regenerate the tiny instances and positive controls, and validate lower and constructive upper bounds. They do not require any numerical packages. Run from this directory.

```sh
python3 -B preuve140.py
python3 -B pages140.py
python3 -B audit140.py
python3 -B verify140.py
```

The last command checks file integrity only. To search for witnesses anew, work in a disposable extraction of the repository with NumPy 2.4.6 and highspy 1.16.1. This overwrites generated evidence. The pooled search can take a long time. Process the ten scopes in separate invocations if desired. The extra branching pass is conditional on the initially open gaps. Solver releases and floating point pivots may change the bytes of a valid certificate. Revalidate the actual witnesses, and use a clean output directory if the set of open cases changes.

```sh
python3 -B tarif140.py
python3 -B application140.py pages
python3 -B application140.py pools full-all full-A full-B full-fit full-test repeat-all repeat-A repeat-B repeat-fit repeat-test
python3 -B application140.py check
python3 -B resserrer140.py 1000 full-f114v full-f80r
python3 -B noeuds140.py 400
python3 -B audit140.py --write
python3 -B audit140.py
```

The initial local and grouped results remain in `par_face.csv` and `bornes.csv`. Read the **final** per-face optima in [faces_controlees.csv](resultats/faces_controlees.csv). The pooled intervals in `bornes.csv` remain bounds. All compressed witnesses are JSON compressed with gzip.

## Inputs

[IT and ZL](../../voynich_20261028/data) are parsed by the [pinned parser](../2026-12-12-initiales-masquees/src/corpus.py) with strict character readings. Intersect complete P0 rows within groups A and B and hands 1–5. Match entire tuples of words, interruption positions, group, hand and bifolio. Markers for different kinds of illustration break are not distinguished. Exclude the four design bifolia A2, E3, M1, T6. The retained set contains 421 A and 516 B rows, 6,816 fields, 141 interruption offsets and 78 one-character fields. Split around each of those fields and at illustration gaps. Keep runs with at least two words. The secondary mask also splits around types confined to a single numbered folio in the aligned sample, pooling both sides of a leaf. Recurrence is computed before splitting into old fit and test partitions, so these strata are descriptive. Neither is fresh. See [segments](resultats/segments.csv) and the [old bifolio map](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json). Both editions describe the same manuscript.

## Why the certificate works

For each word w, choose a cut k with 0 < k < len(w). Each pair of successive cuts gives the template `x[i:] + " " + y[:j]`. A path through the complete layered graph of cuts gives a realizable segmentation. For a candidate family of paths the number of **different** templates used is an upper bound. For a lower bound, charge nonnegative integer prices to arcs, keeping total credits for each distinct template across *all* its possible uses at most 10,000,000. Any actual path family must cost at most one unit per distinct used template. Compute the sum of per-segment shortest path costs. Its ceiling in whole units is a lower bound for every dictionary. The complementary counting argument gives at least max(0, lower−10) out-of-list uses even when ten arbitrary templates are allowed. This bounds uses of other templates in the same paths. It is not edit distance.

[Candidate generator](tarif140.py) uses linear potentials and arc prices, a per-label budget, and an objective summing segment terminal potentials. Labels with a single possible arc may be priced at the whole unit. The solver uses one thread and seed 140. Prices are rounded, capped within remaining budgets and verified from zero by integer dynamic programming. For upper witnesses, inverse occurrence costs and iterative row replacement give explicit paths. For initially open local intervals a mixed integer flow model with a 12-node search budget suggests template sets. A node limit is never evidence of impossibility.

### Post hoc refinements

For the two largest initial upper bounds among open faces (f114v and f80r), a second 1,000-node attempt saved smaller constructions. A [binary tree](noeuds140.py) then splits each of the 24 still open original cases on a possible template's membership in a dictionary. In the inside branch pay one unit upfront for that template, then allow all of its arcs for free. In the outside branch omit them. Keep the same budgets on other templates, charging one unit for each allowed original singleton. The minimum of the two lower bounds is valid at the parent. The numerical search can stop anywhere. The independent verifier deletes forbidden arcs explicitly, treating an unreachable remainder as worth at least 10,000 units, well above any possible finite requirement in these problems. It reconstructs all original inputs, checks every leaf by a **backward** integer recurrence and concatenates every explicit construction to reproduce the given words. It also checks the earlier forward certificates. All 332 per-face intervals close with 375 terminal scenarios for the additional proofs. [Terminal cases](resultats/cas.csv) · [Branch certificates](resultats/arbres) · [Initial certificates](resultats/preuves). The f107r.36 and f114v.1–2 examples were selected after measurement. They are transcription checks.

## Calibration

The [existing Latin control](../../voynich_20261028/controls/input/nathist_book16.txt) provides 8,968 lowercase ASCII runs containing at least one of the five specified vowels. Discard the first such run, take twelve non-overlapping blocks of 500, assign first vowel and presence of final s. Run the original table once per block and separately shuffle its halves and assignments within each block using seed 140001 + block. These are 13 distinct unordered dictionaries across 24 trials. The search sees only the written strings from the first 300 calls per trial, in 30 rows. The true active inventory is hidden from the search. Reachability in both directions enumerates template alternatives along complete paths on each of the 20 remaining rows using the reconstructed table. The recovered object is a written template, conditional on that dictionary. The experiment does not establish uniqueness among all optimal dictionaries, recover semantic assignments from unlabeled text or invert a lossy code to Latin. The held-out calls in the two arms reuse the same source material. Controls with the nine interior groups shuffled per training row retain framing and group counts. They have minimum lower bound 59. In the tiny controls all cuts are enumerated separately. The [gates](resultats/portes.json) passed before applying the rejection criterion.
