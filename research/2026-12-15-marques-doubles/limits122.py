"""Necessary conditions for markers emitted immediately after dedicated bases.

Rows are word tokens, represented as bits in arbitrary-precision integers.
Each surviving occurrence of a chosen marker must be accounted for.
"""
from collections import Counter,defaultdict
from itertools import combinations


class Limits:
    def __init__(self,words):
        assert words and all(words)
        self.n=len(words)
        self.size=sum(map(len,words))
        self.starts=defaultdict(int)
        self.edges=defaultdict(int)
        self.letters=Counter()
        self.pred=defaultdict(set)
        self.occ=Counter()
        self.end=defaultdict(int)
        self.words=tuple(words)
        for j,w in enumerate(words):
            mask=1<<j
            self.starts[w[0]]|=mask
            self.end[w[-1]]|=mask
            self.letters.update(w)
            for i in range(1,len(w)):
                b,m=w[i-1:i+1]
                self.edges[b,m]|=mask
                self.pred[m].add(b)
                self.occ[b,m]+=1
        self.alpha=sorted(self.letters)
        self.non={}
        for b,m in self.occ:
            bad=self.end[b]
            for c in self.alpha:
                if c!=m:
                    bad|=self.edges.get((b,c),0)
            self.non[b,m]=bad
        self.traversal={m:sorted(self.pred[m]) for m in self.alpha}

    def force(self,markers):
        """All rows starting with a marker or containing two adjacent ones."""
        bits=0
        for m in markers:
            bits|=self.starts[m]
            for a in markers:
                bits|=self.edges.get((a,m),0)
        return bits

    def fit(self,markers,allow):
        """Exact on zero budget. On nonzero budget returns a safe ceiling.

        Mandatory edges survive because they occur on more distinct words than
        the remaining budget can remove. Unselected edges may be discarded for
        free in the relaxation. A base emitting a mark must be optional if its
        unmarked occurrences cannot all be discarded. At most three may be.
        """
        forced=self.force(markers)
        left=allow-forced.bit_count()
        if left<0:
            return None
        parents=defaultdict(list)
        required={}
        mandatory=0
        for m in markers:
            for b in self.traversal[m]:
                edge=(b,m)
                residual=self.edges[edge]&~forced
                if not residual:
                    continue
                must=residual.bit_count()>left
                optional=int((self.non[edge]&~forced).bit_count()>left)
                weight=self.occ[edge]-(self.edges[edge]&forced).bit_count()
                if must:
                    if b in required:
                        return None
                    mandatory+=optional
                    if mandatory>3 or len(required)>=9:
                        return None
                    required[b]=(m,optional,weight)
                parents[b].append((m,optional,weight))
        if not all(any(b not in required or required[b][0]==m
                       for b in self.pred[m] if (self.edges[b,m]&~forced)) for m in markers):
            return None
        optleft=3-mandatory
        reqsum=sum(x[2] for x in required.values())
        capacity=9-len(required)
        if not left:
            return reqsum,forced.bit_count(),tuple(sorted((b,v[0]) for b,v in required.items()))
        # Knapsack on the remaining bases. Free deletion relaxes the word budget.
        # Choose at most one sign per base. Some marker could go unused in this bound.
        dp={(0,0):0}
        for b,choices in parents.items():
            if b in required:
                continue
            new=dict(dp)
            for (n,o),gain in dp.items():
                if n==capacity:
                    continue
                for m,opt,w in choices:
                    if o+opt<=optleft:
                        key=(n+1,o+opt)
                        new[key]=max(new.get(key,0),gain+w)
            dp=new
        return reqsum+max(dp.values()),forced.bit_count(),tuple(sorted((b,v[0]) for b,v in required.items()))

    def exact(self):
        pool=[m for m in self.alpha if self.starts[m]==0 and not self.edges.get((m,m))]
        result={}
        for k in range(5):
            for marks in combinations(pool,k):
                score=self.fit(marks,0)
                if score is not None:
                    assert score[0]==sum(self.letters[m] for m in marks)
                    result[''.join(marks)]=(score[0],score[2])
        assert '' in result
        return result

    def bound(self,allow):
        assert 0<=allow<=self.n
        pool=[m for m in self.alpha if self.force(m).bit_count()<=allow and self.fit(m,allow) is not None]
        # Every surviving subset of a feasible set of markers must itself
        # satisfy these tests on the same retained words.
        best=0
        witness=''
        bestrow=(0,0,())
        explored=0
        for k in range(1,5):
            for marks in combinations(pool,k):
                if sum(self.letters[m] for m in marks)<=best:
                    continue
                explored+=1
                value=self.fit(marks,allow)
                if value and value[0]>best:
                    best=value[0]
                    bestrow=value
                    witness=''.join(marks)
        return dict(allow=allow,pool=len(pool),explored=explored,upper=best,
                    witness=witness,required_drops=bestrow[1],
                    mandatory=' '.join(x+y for x,y in bestrow[2]))


def maximum(solutions):
    score=max(v[0] for v in solutions.values())
    opts=[m for m,v in solutions.items() if v[0]==score]
    return score,opts
