"""A blind conditional choice task. The model receives no true gap index."""
from collections import Counter
from dataclasses import dataclass
from math import fsum, log2

from corpus import PLAIN, INI, check

NAMES = ("B", "L", "H", "D", "uniform", "no_q", "no_ys")
RIVALS = ("B","L","H")
GAP = {"q":35,"yG":300,"y":300,"s":300}
LINE = {"q":140,"d":120,"s":200,"y":600,"yG":200,
        "o":200,"bench":50,"BG":20,"other":25}


def category(w):
    if w[0] in INI:
        return "bare"
    if w.startswith(("yk","yt","ok","ot")):
        return w[0]+"G"
    if w.startswith(("ch","sh")):
        return "bench"
    if w.startswith(("ckh","cth","cph","cfh")):
        return "BG"
    if w[0] in "qydso":
        return w[0]
    return "other"


def masked_choices(words, seps, inside=False):
    """Input contains only dots & commas. Return one row per allowed blank."""
    check(set(seps) <= {".",","} and len(seps)+1==len(words), "Not masked")
    m = len(words)
    result = []
    for j in range(1,m):
        if inside and j in (1,m-1):
            continue
        if seps[j-1] == "," or (j<m-1 and seps[j]==","):
            continue
        w = words[j]
        prev = words[j-1]
        if not (PLAIN(w) and PLAIN(prev)):
            continue
        c = category(w)
        if c=="bare":
            continue
        rank = (30,85,165,145,105)[(j-1)*5//(m-1)]
        size = (65,65,80,100,100,140,140)[len(w)-1] if len(w)<=7 else 130
        left = 115 if prev[-1] in "ny" else 80 if prev[-1] in "lr" else 100
        b = rank*size*left
        # Factors in percent, retaining integer products to resolve true ties.
        l,d = LINE.get(c,100),GAP.get(c,100)
        weights = (100*b, l*b, (100+l)*b//2, d*b, 1,
                   b*(100 if c=="q" else d), b*(d if c=="q" else 100))
        result.append((j,c,weights))
    return tuple(result)


@dataclass(frozen=True)
class Trial:
    edition: str
    loc: str
    row: int
    sheet: str
    currier: str
    hand: str
    section: str
    comma: int
    m: int
    choices: tuple
    answers: tuple

    @property
    def q(self):
        return self.sheet[0]

    @property
    def indices(self):
        return tuple(e[0] for e in self.choices)

    def weights(self, code):
        index = NAMES.index(code)
        return [v[2][index] for v in self.choices]


def examples(lines, pilot=False, variant="single", audit=None):
    counts = Counter()
    for a in lines:
        if a.pilot!=pilot or not a.regular:
            continue
        counts["eligible_lines"] += 1
        n = a.edges.count("D")
        if "U" in a.edges or (n<2 if variant=="multi" else n!=1):
            counts["other_marks"] += 1
            continue
        counts["marked"] += 1
        blind = tuple("." if s=="D" else s for s in a.edges)
        choices = masked_choices(a.words, blind, inside=variant=="inside")
        answers = tuple(i+1 for i,e in enumerate(a.edges) if e=="D")
        if not set(answers).issubset(v[0] for v in choices):
            counts["unusable_answer"] += 1
            continue
        if len(choices)<=len(answers):
            counts["no_distractor"] += 1
            continue
        counts["scored"] += 1
        yield Trial(a.edition, a.loc, a.row, a.sheet, a.currier, a.hand, a.section,
                    int("," in blind), len(a.words), choices, answers)
    if audit is not None:
        audit.update(counts)


def one(t):
    check(len(t.answers)==1, "Single gap only")
    i = t.indices.index(t.answers[0])
    row = dict(locus=t.loc,source_row=t.row,sheet=t.sheet,group=t.currier,
               hand=t.hand,section=t.section,comma=t.comma,fields=t.m,
               candidates=len(t.choices),actual_after=t.answers[0],
               first_class=t.choices[i][1])
    for code in NAMES:
        w = t.weights(code)
        j = w.index(max(w))
        row[code+"_after"] = t.indices[j]
        row[code+"_prob"] = w[i]/sum(w)
        row[code+"_credit"] = (w[i]==w[j])/w.count(w[j])
    return row


def summary(rows, primary=False):
    n = len(rows)
    if not n:
        return {"lines":0}
    q = sorted({r["sheet"][0] for r in rows})
    out = {"lines":n,"quires":len(q),"sheets":len({r["sheet"] for r in rows}),
           "panels":len({r["locus"].split(".")[0] for r in rows}),
           "expected_uniform_hits":round(fsum(1/r["candidates"] for r in rows),5)}
    for c in NAMES:
        d = [log2(r["D_prob"]/r[c+"_prob"]) for r in rows]
        out[c] = dict(hits=sum(r[c+"_after"]==r["actual_after"] for r in rows),
                      fractional=round(fsum(r[c+"_credit"] for r in rows),6),
                      loss=round(-fsum(log2(r[c+"_prob"]) for r in rows)/n,9),
                      gain_D=round(fsum(d)/n,9))
        if primary and c in RIVALS:
            sub = {}
            for x in q:
                hits = [z for z,r in zip(d,rows) if r["sheet"][0]==x]
                left = n-len(hits)
                sub[x] = dict(lines=len(hits),gain=round(fsum(hits)/len(hits),9),
                              removed=round((fsum(d)-fsum(hits))/left,9) if left else None)
            out[c]["by_quire"] = sub
            out[c]["min_without_quire"] = min([a["removed"] for a in sub.values()
                                                   if a["removed"] is not None], default=None)
    if primary:
        out["pass"] = n>=200 and len(q)>=7 and out["D"]["hits"]>out["B"]["hits"] and all(
            out[c]["gain_D"]>=.02 and out[c]["min_without_quire"]>0 for c in RIVALS)
    return out


def multi(trials):
    """At known multiplicity predict the top k positions without replacement."""
    ans = Counter()
    expected=0.0
    for t in trials:
        k = len(t.answers)
        ans["lines"]+=1
        ans["gaps"]+=k
        expected+=k*k/len(t.choices)
        for code in NAMES:
            order = sorted(zip(t.indices,t.weights(code)),key=lambda z:-z[1])
            overlap = len(set(j for j,w in order[:k]) & set(t.answers))
            ans[code+"_found"]+=overlap
            ans[code+"_all"]+=int(overlap==k)
    return {**ans,"uniform_expected_found":round(expected,6)}
