"""Word-identity scorer. No imports of local helpers, no state across calls."""
import json
import sys
from collections import Counter

PRIMARY = 'joint'  # fixed by development/choice.json


def features(train):
    first, last, both = Counter(), Counter(), Counter()
    for a,b in train:
        x,y = set(a),set(b)
        first.update(x)
        last.update(y)
        both.update((i,j) for i in x for j in y if i!=j)
    return len(train),first,last,both


def direction(margin):
    return 0 if margin>0 else 1 if margin<0 else -1


def choose(model, query, weight):
    n,first,last,both = model
    a,b,x,y = map(set,query)
    if weight=='literal':
        return direction(len(a&x)+len(b&y)-len(a&y)-len(b&x))
    common=(a|b)&(x|y)
    a,b,x,y=(u-common for u in (a,b,x,y))

    def total(starts, ends):
        value=0
        for u in starts:
            for v in ends:
                if weight=='joint':
                    value+=both[u,v]
                elif weight=='adjusted':
                    value+=1_000_000*(n*both[u,v]-first[u]*last[v])//((first[u]+4)*(last[v]+4))
                else:
                    raise ValueError('Weight')
        return value
    return direction(total(a,x)+total(b,y)-total(a,y)-total(b,x))


def section(folds, weight, expected):
    choice,literal=[],[]
    for fold in folds:
        if set(fold)!={'train','queries'}:
            raise ValueError('Fold fields')
        model=features(fold['train'])
        for query in fold['queries']:
            if len(query)!=4 or any(len(w)!=3 for w in query):
                raise ValueError('Query shape')
            choice.append(choose(model,query,weight))
            literal.append(choose(model,query,'literal'))
    if len(choice)!=expected:
        raise ValueError('Trial count')
    return dict(choice=choice,literal=literal)


def score(book,weight):
    if set(book)!={'full','without'} or weight not in ('joint','adjusted'):
        raise ValueError('Interface')
    return dict(**section(book['full'],weight,42),without=section(book['without'],weight,8))


if __name__=='__main__':
    for line in sys.stdin.buffer:
        print(json.dumps(score(json.loads(line),PRIMARY),sort_keys=True,separators=(',',':')))
