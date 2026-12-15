# Study 139 · A writer's short memory and the reuse of consecutive blanks

## Scope

These are mechanism checks. A fit would be compatible with many stories, including meaningful and meaningless ones. The rules were invented by separate AI contexts supplied only with the [same examples](resultats/extraits.csv) for this task. The first three had free choice of equipment. The fourth was asked to work with pen, ink and parchment only. No individual votes or statistical evidence for medieval practice should be inferred from the proposals. The evaluator selected the statistics. The design and stimuli were not independent of previous work on the book.

The [plan](PROTOCOLE.md) and [recipe definitions](GESTES.md) are at `3423557`. Score calibration and operational clarifications are at `3af3972`. The second test's implementation and marked examples are at `fae65ff`. In this second calibration one arm used the actual page background, so its no-change score is already observable there. This is local sequencing, not a third-party registration.

## Offline inputs and scoring

Only repository files are used. [pages139.py](pages139.py) verifies the previous [strict reader](../2026-12-12-initiales-masquees/src/corpus.py), the [partition](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json), and through the reader the original [IT](../../voynich_20261028/data/IT2a-n.txt) and [ZL](../../voynich_20261028/data/ZL3b-n.txt) files. The labels are strings of EVA characters. P0, known scribal hand and Currier group are required. Invalid fields remain as one masked slot each. Gaps do not count as words. Adjacent line numbers, face, hand and variety define runs. The first ten P0 lines at most from each of f2r, f38v, f75r, f108v formed the example file. All lines on those physical bifolia were excluded. There are 106 remaining faces in A and 73 in B. Consult [runs](resultats/faces.csv), including missing counts. Numerical thresholds were chosen by the experimenter before observing these contrasts. No further threshold search.

### Delayed fragments

For consecutive six-field windows index the positions 0 to 5. A boundary window requires the last three and first three fields of consecutive lines in a paragraph. No gap or invalid field within either part. Same-line windows have six clear fields and no interior gap. Compare 1:3 and 2:4 for lag two, 1:4 and 2:5 for lag three, 0:4 and 1:5 for lag four. The full version adds 0:3. Identity at the start requires two characters in both strings. Shorter words score zero and remain in the denominator. Subtract half the sum of the rates for lags two and four from the rate for lag three. For the two-packet proposal the end check is lag two minus lag three. For each dataset all word strings and positions are generated anew with the true run lengths before reapplying the masks. A single RNG sequence continues across runs. Each run starts with fresh state. Keep returned stock items distinct even when their lettering agrees. The two-shell comparator uses the same bags and die. The two blank components of the window method can meet on a replacement and would produce no visible token, so repeat that proposal before committing.

The paired negative comparison randomly orders visible whole words separately within each run and edge class (initial, final or interior, initial wins for singletons). 100 seeds per arm. For observed contrasts, each of 999 shuffles uses the same groups. The empirical upper tail includes the observed value in numerator and denominator. No claim of independence across windows. [Raw margins](resultats/enumeration_retards.csv) are recomputed by scalar loops over pairs. [Common windows](resultats/retards.csv) match all six strings, the same locus and start, with a common index −3 anchored on the end for line wraps. They are diagnostics and may reflect selection. The two manuscripts of a simulated pair share design information. A lag statistic identifies a family feature. It cannot attribute particular equipment to a historical scribe.

### Reassembly across a line

The synthetic operation on a five-word input returns four two-piece outputs. For the positive direction it takes the prefix of the next word and suffix of the previous word. For the opposite direction, the prefix of the previous word and suffix of the next. A single internal cut supplies both pieces. For one character, the same character is available twice by convention. Synthetic cutting is before the first noninitial member of `aeiy`, defaulting to the last character. Scan a pair by trying all four-word windows of the lower line and all three-word windows of the upper. Transparent starts and ends of a three-word span suffice for scanning, even if the outer donors are unobservable. A detected run therefore requires only three recoveries. All inter-word breaks in a window must be clear. Farther skipping is not permitted.

For four words a, b, c, d in the lower window, define ordered cuts (p,q) with two nonempty pieces per word. To match upper words u, v, w, require `p(a)+q(b)=u`, `p(b)+q(c)=v` and `p(c)+q(d)=w` with the same cuts throughout. A singleton upper letter x counts as xx. Exchange p's and q's donor sides for the reverse operation. [blancs139.py](blancs139.py) keeps the compatible current cuts one step at a time. It checks against an exhaustive product on 5,000 manufactured inputs and their variations. [verification139.py](verification139.py) first checks all six obligatory border characters, then enumerates the full product of lower cuts for each surviving pair. It does not call the first solver. Both approaches share the input transcriptions. The output [detail file](resultats/raccords_details.csv) is intentionally header-only with zero accepted matches. [bords_possibles.csv](resultats/bords_possibles.csv) is a post-outcome diagnostic giving the counts for three isolated joins before enforcing cut consistency.

In consecutive nonoverlapping pairs taken from each paragraph's first line, first require a clear five and four above and below. In the positive trials, independently select with probability 0.1 and then draw uniformly from the available windows. The comparison uses the same sites with reversed assembly, a permuted background and a control leaving the cells unchanged. Check the marked site directly and through the automatic scan. The count of line pairs with a forward run minus that with a reverse run is divided by all eligible pairs. This frequency is not a count of independent events. The extended inventory adds all clear adjacent pairs satisfying three and four. No inference is attempted where either transcription lacks the requisite clear spans.

## Replay

Python 3.14.6 and NumPy 2.4.6 on the original machine. Run in this directory. The interpreter must have assertions enabled. There is no network step.

```sh
set -e
python3 -B pages139.py
python3 -B memoire139.py control
python3 -B memoire139.py read
python3 -B blancs139.py control
python3 -B blancs139.py read
python3 -B verification139.py
python3 -B verify139.py
```

All 18 [result files](RESULTATS.csv) were regenerated in a second working tree and compared byte for byte. A different RNG library, parsing or representation of floating-point results can change the digests. [Raw calibration](resultats/fabrication.csv) uses matched seeds 139001–139100. [Marked reassembly](resultats/raccords_controle.csv) uses 139201–139300. The no-change rows with `mix=0` share the observed lines across seeds. They are not additional observations.
