# Round 11 · Where the writing resumes

**Two ASCII transcriptions show a preference tied to position.** Look at what changes when an ordinary space becomes an interruption marked by the transcriber. The dot is a regular space. The `<->` tag means that a drawing interrupts a line.

```text
f94v.11    chdy<->ykol       f95r1.9    chdy.okol
f26r.4     qokedy<->ytedy    f26v.2     qokedy.otedy
```

The entire preceding group stays the same within each pair, as does the end of the next group. These are the only two such pairs shared by both readings in the [matched y/o comparison](results/scope/exact_previous.csv). They were found after scoring. A third pair in IT keeps the same `o`. Two examples cannot establish a rewriting rule.

## What the broader counts show

BTTP1605 highlighted [the absence of initial k, t, p, f](https://github.com/alxbouchard/voynich-research/issues/23). [MarcoP had discussed the positional pattern in 2019](https://www.voynich.ninja/thread-2945.html). On ordinary continuation lines with a readable first letter after an aligned interruption, the new inventory finds 0/599 starts with those letters in ZL and 0/621 in IT. Five and six initial readings are uncertain. The four letters often occur in the second position. Paragraph opening lines have exceptions. Currier's ASCII notation gives one possible conflicting reading at f41r.4.

We asked about choices **among the remaining possibilities**. Compare the same written ending starting with `k` or `t` plus at least one more letter. Match the quire, attributed hand, section, Currier group and line-final status. Three pilot quires were set aside for development. Two readings of one book are dependent.

| Matched question | ZL 3b | IT 2a |
|---|---:|---:|
| Among `y` and `o`, how often do we see `y` after a regular space → after an interruption? | 20.0% → 47.4% | 25.7% → 44.0% |
| Among `y`, `o` and `qo`, how often do we see `qo` at line start → after an interruption? | 59.9% → 18.0% | 58.9% → 18.5% |

The rates are weighted. The first test also matches whether the previous group ends in `y`. It covers 48 and 62 matched restarts, the second 45 and 49. Each contrast keeps its direction when any one quire or ending is removed. The two questions use different subsets.

## Beyond the four avoided letters

The [exploratory test](SHORT.md) excludes **any** group containing `k`, `t`, `p` or `f`. It compares the same string beginning with `ch` or `sh` with and without a single preceding `d`, `y` or `s`, on the same folded sheet. At [f47v.11](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1257) both readings have `chdy.chy.key.chyky<->dchy.daiin.chy`. Weighted rates for the longer form rise from 2.2% to 34.5% in ZL and 4.6% to 34.0% in IT. The comparison includes 43 and 50 matched restarts. Five quires contribute positively, four are tied.

A procedure that only shields the four avoided initials while leaving all other choices unchanged falls short here. Group selection, available length and spacing decisions could also yield this difference. This [follow-up](results/short/observed.json) uses other groups on many of the same lines already examined.

## What breaks

In both readings, [two neighbouring lines](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L846-L847) give `dy<->ykar` and `oldy<->okar`. Even with the same page, the same final two letters before the gap and the same `kar` after the initial, the initial varies. No automatic substitution follows.

When one known interruption is hidden, a fixed rule places it correctly on **134/270 ZL and 139/322 IT lines**. A positional baseline gets 107 and 112 right. Yet on the 104 lines with identical candidate positions, field counts and true gap index across editions, the restart rule gets 40 right in each. An ordinary line-start model gets 43 and 42. A further [mixture diagnostic](results/three/diagnostic.json) also misses its joint threshold.

**Keep the positional preference. Leave the mechanism open.** The same distribution could arise from selecting whole groups, varying their initial forms or splitting the text differently. Nothing here establishes that `okol` and `ykol` have the same meaning or that either has been translated.

[ASCII note in French](CONSTAT.txt) · [Full report in French](README.md) · [Protocol](PROTOCOL.md) · [Methods, all failures and replay](METHODS_EN.md) · [ASCII files and credits](ORIGINS.md)
