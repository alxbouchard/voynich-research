"""Small fixed reader. Inputs are token identities only. No file or network interfaces."""
from collections import Counter
from dataclasses import dataclass

# 0 and 1 denote the two subjects. 2 and 3 denote the two candidate dates.
# A yes answer (1) means subject 0 takes date 3, no (0) means it takes date 2.
# These are option-relative slots. No natural or factual preference attaches to 0.
NA = -1


def direction(value):
    return NA if not value else int(value < 0)


def orient(answer, flip):
    return answer ^ flip if answer != NA else NA


def shape(x):
    first = []
    labels = {}
    places = [[], [], [], []]
    for p, token in enumerate(x):
        if token < 4:
            if not 0 <= token <= 3:
                raise ValueError('invalid candidate')
            places[token].append(p)
            if token not in labels:
                labels[token] = (token // 2) * 2 + int((token ^ 1) in labels)
                first.append(p)
    if len(first) != 4:
        return None
    p, q, r, s = first
    z = tuple(labels.get(w, w) for w in x)
    order = tuple(z[i] // 2 for i in first)
    geometry = (order, tuple(min(7,(j-i).bit_length()-1) for i,j in zip(first,first[1:])))
    flip = labels[0] ^ (labels[2] - 2)
    gaps = (z[q+1:r], z[r+1:s]) if order[0] == order[1] else None
    return z, flip, geometry, gaps, places


def fit(examples):
    cue, tokens, pairs, geom = Counter(),Counter(),Counter(),Counter()
    for x, answer in examples:
        z, flip, g, gaps, _ = shape(x)
        sign = 1-2*(answer ^ flip)
        if gaps:
            for slot, words in enumerate(gaps):
                for w in words:
                    if w >= 4:
                        cue[w] += sign * (1-2*slot)
        for w in x:
            tokens[w] += 1-2*answer
        for e in zip(x,x[1:]):
            pairs[e] += 1-2*answer
        geom[g] += sign
    return Reader({w:k for w,k in cue.items() if k},dict(tokens),dict(pairs),dict(geom))


def evidence(gaps, cue):
    if not gaps:
        return 0,'rank'
    a,b=gaps
    p=sum(cue.get(w,0) for w in a)
    q=sum(cue.get(w,0) for w in b)
    score=p-q
    if score:
        return direction(score),'cue'
    if any(w in cue for part in gaps for w in part):
        return NA,'conflict'
    return 0,'rank'


def proximity(places):
    def cost(i,j):
        return min(abs(u-v) for u in places[i] for v in places[j])
    return direction(cost(0,3)+cost(1,2)-cost(0,2)-cost(1,3))


@dataclass(frozen=True)
class Reader:
    cue: dict
    tokens: dict
    pairs: dict
    geometry: dict

    def predict(self, x):
        info=shape(x)
        if info is None:
            return NA,'missing'
        _,flip,_,gaps,_=info
        y,mode=evidence(gaps,self.cue)
        return orient(y,flip), mode

    def controls(self, x):
        info=shape(x)
        if info is None:
            return (NA,)*5
        z,flip,geom,_,places=info
        bag=sum(self.tokens.get(w,0) for w in x)
        neighbor=sum(self.pairs.get(e,0) for e in zip(x,x[1:]))
        layout=self.geometry.get(geom,1)
        return (direction(bag),direction(neighbor),flip,
                proximity(places),orient(direction(layout),flip))
