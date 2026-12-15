"""Whole-line randomizations and exact first moments, with extremal rows held fixed."""
from __future__ import annotations
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
from math import comb
from types import SimpleNamespace
import numpy as np

from lines155 import hit, score

DRAWS = 19999
WEIGHTS = (1.0, 0.5, 1.25, 2.0)
SYNTH = 1000


def make_groups(runs, mode):
    out = defaultdict(list)
    for j, g in enumerate(runs):
        assert len(g) >= 4
        assert all((x.page,x.hand,x.par) == (g[0].page,g[0].hand,g[0].par) for x in g)
        key = (g[0].page,g[0].hand) if mode == "page" else j
        assert mode in ("page","paragraph")
        out[key].append(g)
    return list(out.values())


class Table:
    """A collection of runs sharing the same pool of mobile interior lines."""
    def __init__(self, group):
        inside = [x for g in group for x in g[1:-1]]
        self.m = m = len(inside)
        self.ext = len(group)
        assert m >= 2
        assert len({x.loc for g in group for x in g}) == m + 2*self.ext
        flat = inside + [g[0] for g in group] + [g[-1] for g in group]
        self.matrix = np.array([[hit(a.last,b.first) for b in flat] for a in flat],dtype=np.int16)
        pos = 0
        edges = []
        for j,g in enumerate(group):
            next_pos = pos + len(g)-2
            route = [m+j] + list(range(pos,next_pos)) + [m+self.ext+j]
            edges.extend(zip(route,route[1:]))
            pos = next_pos
        self.i,self.j = np.asarray(edges,dtype=np.int32).T
        assert pos == m and len(edges) == m+self.ext
        assert (self.i<m).sum() == (self.j<m).sum() == m
        # Each edge involving a fixed row draws a single interior row.
        # Each interior-to-interior edge draws an ordered pair of distinct rows.
        internal = self.matrix[:m,:m]
        two = int(internal.sum()-np.trace(internal))
        one = int(self.matrix[m:m+self.ext,:m].sum() + self.matrix[:m,m+self.ext:].sum())
        self.mu = Fraction(one,m)+Fraction(two*(m-self.ext),m*(m-1))

    def values(self, perms):
        # Each row is a different ordering of indices, not of individual words.
        idx = np.broadcast_to(np.arange(len(self.matrix),dtype=np.int32),
                               (len(perms),len(self.matrix))).copy()
        idx[:,:self.m] = perms
        return self.matrix[idx[:,self.i],idx[:,self.j]].sum(axis=1,dtype=np.int32)

    def draw(self,rng,n):
        original = np.broadcast_to(np.arange(self.m,dtype=np.int32),(n,self.m))
        return self.values(rng.permuted(original,axis=1))


def series(runs,mode,seed):
    rng = np.random.default_rng(seed)
    sims = np.zeros(DRAWS,dtype=np.int32)
    expect = Fraction(0)
    for group in make_groups(runs,mode):
        t = Table(group)
        sims += t.draw(rng,DRAWS)
        expect += t.mu
    return sims,expect


def one_sided(sims,observed):
    above = int((sims >= observed).sum())
    return above,(above+1)/(len(sims)+1)


def classify(g):
    assert len(g)==4
    return int(np.sign(score(g)-score([g[0],g[2],g[1],g[3]])))


def binom(wins,losses):
    n=wins+losses
    return float(Fraction(sum(comb(n,i) for i in range(wins,n+1)),2**n))


def artificial(name,n,offset=0,unique=True):
    def code(i):
        return chr(97+i//26)+chr(97+i%26) if unique else "zz"
    return [SimpleNamespace(first="r"+code(offset+i),last="s"+code(offset+i+1),
          loc=name+"."+str(i),page="p",par=name,hand="1") for i in range(n)]


def exhaustive():
    # Small constructions with known winners. All 24 x 2 labelings for n=4.
    a=artificial("a",4)
    b=artificial("b",4,unique=False)
    assert score(a)==3 and classify(a)==1
    assert classify([a[0],a[2],a[1],a[3]])==-1
    assert score(b)==3 and classify(b)==0
    assert hit("abc","abc")==0 and hit("ab","zab")==0 and hit("zab","xab")==1
    assert binom(0,0)==1 and binom(5,0)==1/32 and binom(0,5)==1
    count=orders=0
    rng=np.random.default_rng(155001)
    for n in range(4,10):
        a=artificial("a",n)
        assert score(a)==n-1
        assert sum(score([a[0],*g,a[-1]])==n-1 for g in permutations(a[1:-1]))==1
    for lens in [(4,),(5,),(6,),(7,),(8,),(4,4),(4,5),(4,4,4)]:
        for z in range(12):
            group=[artificial(str(j),n,offset=3*j,unique=z!=1) for j,n in enumerate(lens)]
            if z>1:
                choices=["","x","ab","abc","dbc","orr","irr","qor","sho","sho"]
                for g in group:
                    for x in g:
                        x.first,x.last = rng.choice(choices,2)
            t=Table(group)
            mobile = [x for g in group for x in g[1:-1]]
            pp = list(permutations(range(len(mobile))))
            vals=[]
            for p in pp:
                it=iter(mobile[i] for i in p)
                total=0
                for g in group:
                    tmp = [g[0]]+[next(it) for i in range(len(g)-2)]+[g[-1]]
                    total += score(tmp)
                vals.append(total)
            assert np.array_equal(t.values(np.asarray(pp)),np.array(vals))
            assert Fraction(sum(vals),len(vals))==t.mu
            count+=1
            orders+=len(vals)
    return dict(tables=count,exact_orders=orders,known_paths=6,correct=1,reversed=1,tied=1)


def calibrate(runs,seed):
    # The observed order does not enter either the reference or the injected trials.
    sims,mu=series(runs,"paragraph",seed)
    sorted_scores=np.sort(sims)
    rng=np.random.default_rng(seed+901)
    trials = np.zeros((len(WEIGHTS),SYNTH),dtype=np.int32)
    for g in runs:
        t=Table([g])
        values=t.draw(rng,512)
        for i,w in enumerate(WEIGHTS):
            probs=np.power(w,values.astype(float))
            trials[i] += rng.choice(values,size=SYNTH,p=probs/probs.sum())
    tails=DRAWS-np.searchsorted(sorted_scores,trials,side="left")
    found=((1+tails)/(DRAWS+1) <= 0.025).sum(axis=1)
    crit=int(sorted_scores[DRAWS-500])+1
    assert np.array_equal(found,(trials>=crit).sum(axis=1))
    passed=bool(found[0]<=50 and found[1]<=50 and found[3]>=800)
    stats=[]
    for i,w in enumerate(WEIGHTS):
        stats.append(dict(weight=w,replicates=SYNTH,reference_orders=DRAWS,expected=round(float(mu),6),
                   mean=round(float(trials[i].mean()),6),mean_gain=round(float(trials[i].mean())-float(mu),6),
                   minimum_to_pass=crit,detected=int(found[i]),joint_control_pass=int(passed)))
    return stats
