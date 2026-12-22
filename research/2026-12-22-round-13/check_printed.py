"""Post-result cross-check of the printed predictions. Same inputs and shuffles.

For frequency profiles use exact integer cross-products instead of subtracting
normalized counts. Reconstruct the total margin for each allowed training set.
No new predictor or parameter is chosen here.
"""
from collections import Counter
from fractions import Fraction
from itertools import pairwise
import json
import math
from allocation import allocate,inventory,BOOKS
from printed import make
from validate import read_scores,check
from audit import same

def vector(r,kind,total):
    if kind=='L':
        def fields(p,w):
            return (Fraction(p,total),Fraction(len(w),64),Fraction(sum(w),8*len(w)),
                    Fraction((len(w)+7)//8,8))
        left,right=(fields(p,w) for p,w in zip(r.positions,r.widths))
        v=[i-j for i,j in zip(left,right)]
        common=math.lcm(*(x.denominator for x in v))
        d={k:int(x*common) for k,x in enumerate(v)}
    else:
        left,right=r
        if kind=='B':left,right=pairwise(left),pairwise(right)
        x,y=Counter(left),Counter(right)
        nx,ny=sum(x.values()),sum(y.values())
        d={k:x[k]*ny-y[k]*nx for k in set(x)|set(y)}
    return d,sum(x*x for x in d.values())

def later(x,y):
    a,xx=x
    b,yy=y
    if not xx or not yy:return 0.
    if len(b)<len(a):a,b=b,a
    return sum(v*b.get(k,0) for k,v in a.items())/math.sqrt(xx*yy)

def similarity(seq,kind,total):
    features=[vector(x,kind,total) for x in seq]
    return [[later(x,y) for y in features] for x in features]

def verify(out,private):
    choices=read_scores(out/'printed_choices.csv')
    refits=read_scores(out/'printed_refits.csv')
    labels={r['key']:r for r in inventory(out)}
    allocated,_,_=allocate(out)
    words=json.loads((private/'words.json').read_text())
    n=0;h=0
    for book in BOOKS:
        pairs=[x for x in allocated if x['book']==book and x['selected']]
        rows,alt,explicit,total=make(book,pairs,labels,words)
        raw=[x.pages for x in rows]
        matrices=[similarity(raw,'U',total),similarity(rows,'L',total),similarity(raw,'B',total)]
        matrices.extend(similarity(each,'B',total) for each in alt)
        for tag,ids in [('main',list(range(len(rows)))),('literal',explicit)]:
            blocks=sorted({rows[i].block for i in ids})
            for omit in [None]+blocks:
                keep=[i for i in ids if rows[i].block!=omit]
                votes=[]
                for i in keep:
                    allowed=[j for j in keep if rows[j].block!=rows[i].block]
                    check(allowed,'empty fold')
                    u,l,b,*z=[math.fsum(rows[j].truth*rows[j].weight*m[i][j] for j in allowed)
                              for m in matrices]
                    def vote(a):
                        if abs(a)<=1e-10:return .5
                        return float((a>0)==(rows[i].truth>0))
                    scores=dict(C=vote(u+b),U=vote(u),L=vote(l),B=vote(b),
                                S=sum(vote(u+x) for x in z)/16)
                    votes.append(scores)
                    if omit is None:
                        c,=[x for x in choices if x['book']==book and x['sample']==tag
                            and int(x['rank'])==i+1]
                        for k,v in scores.items():same(c[k],v)
                        same(c['left_margin'],u+b)
                        n+=1
                if omit is not None:
                    ref,=[x for x in refits if x['book']==book and x['sample']==tag and int(x['omit'])==omit]
                    for k in votes[0]:
                        same(ref[k],sum(x[k]*rows[j].weight for x,j in zip(votes,keep))/
                             sum(rows[j].weight for j in keep))
                    h+=1
    check(n==len(choices) and h==len(refits),'missing entry')
    print('Integer-profile cross-check:',n,'credited rows including selected subsets,',h,'refits')
