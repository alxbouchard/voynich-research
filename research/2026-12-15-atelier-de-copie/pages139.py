"""Strict IVTFF inputs with all four design sheets removed, plus simulated geometry."""
from __future__ import annotations
import random, os, csv, sys, json, hashlib
from dataclasses import dataclass
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache
import numpy as np

HOME=Path(__file__).resolve().parent
OUT=HOME/'resultats'
OUT.mkdir(exist_ok=True)
OLD=HOME.parent/'2026-12-12-initiales-masquees'
assert hashlib.sha256((OLD/'src/corpus.py').read_bytes()).hexdigest()=='8fa29f2d4c022b0937a698dfa29c65c58ebbd65f37de77599d957f0e60d13988'
sys.path.insert(0,str(OLD/'src'))
import corpus as iv
split=(OLD/'resultats/01-inventaire/split.json').read_bytes()
assert hashlib.sha256(split).hexdigest()=='95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12'
SPLIT={q:b for b,v in json.loads(split).items() if b in ('fit','test') for q in v}
OMIT={'A2','E3','M1','T6'}
write=iv.write_csv

def input_rows(tr):
    return iv.read_ivt(tr+'-char')[0]

def runs(tr):
    sequences=[]
    for l in input_rows(tr):
        if l.sheet in OMIT: continue
        if not sequences or not adjacent(sequences[-1][-1],l):
            sequences.append([])
        sequences[-1].append(l)
    return sequences

def adjacent(a,b):
    return (a.page==b.page and a.group==b.group and a.hand==b.hand
            and int(a.loc.split('.')[1])+1==int(b.loc.split('.')[1]))

def pieces(l,width):
    return [i for i in range(len(l.words)-width+1) if all(l.words[i:i+width])
            and not any(i<j<i+width for j in l.breaks)]

def table(tr,g):
    data=[]
    for seq in runs(tr):
        a=seq[0]
        if a.group==g:
            data.append(dict(sheet=a.sheet,page=a.page,split=SPLIT[a.sheet],lines=seq))
    return data

def inventory():
    examples=[]
    for p in ('f2r','f38v','f75r','f108v'):
        rows=[r for r in input_rows('IT') if r.page==p][:10]
        assert rows[0].sheet in OMIT
        for r in rows:
            examples.append(dict(loc=r.loc,sheet=r.sheet,sample=' '.join(w or '?' for w in r.words)))
    assert len(examples)==38 and {r['sheet'] for r in examples}==OMIT
    write(OUT/'extraits.csv',examples)
    log=[]
    for tr in ('IT','ZL'):
        for g in 'AB':
            for d in table(tr,g):
                lines=d['lines']
                log.append(dict(tr=tr,g=g,sheet=d['sheet'],fold=d['split'],page=d['page'],hand=lines[0].hand,
                                start=lines[0].loc,end=lines[-1].loc,n=len(lines),
                                words=sum(len(l.words) for l in lines),
                                invalid=sum(l.words.count(None) for l in lines),
                                gaps=sum(len(l.breaks) for l in lines)))
    write(OUT/'faces.csv',log)
    return log

class Layout:
    def __init__(self,tr,g):
        self.tr=tr
        self.g=g
        self.parts=table(tr,g)
        self.long=[]
        self.restarts=[]
        self.coords=[]
        self.windows=[]
        self.pools=[]
        self.size=0
        self.group=[]
        for d in self.parts:
            self.restarts.append(self.size)
            pools=defaultdict(list)
            start=self.size
            prev=None
            for l in d['lines']:
                n=len(l.words)
                for i,v in enumerate(l.words):
                    self.long.append(v)
                    self.coords.append((l.loc,i))
                    self.group.append((l.sheet,l.page,l.hand))
                    if v:
                        pools[0 if i==0 else 2 if i==n-1 else 1].append(self.size+i)
                for i in pieces(l,6):
                    self.windows.append((self.size+i,'inside',d['split'],d['sheet'],l.loc,i))
                if (prev is not None and l.role!='P' and len(prev.words)-3 in pieces(prev,3)
                    and 0 in pieces(l,3)):
                    self.windows.append((self.size-3,'wrap',d['split'],d['sheet'],l.loc,-3))
                self.size+=n
                prev=l
            self.pools.extend(np.array(v,dtype=np.int32) for v in pools.values())
        self.restarts.append(self.size)
        self.starts=np.array([z[0] for z in self.windows],dtype=np.int32)
        self.wrap=np.array([z[1]=='wrap' for z in self.windows])
        self.hold=np.array([z[2]=='test' for z in self.windows])
        assert all(all(self.long[z:z+6]) for z in self.starts)
        assert sorted(i for arr in self.pools for i in arr)==[i for i,x in enumerate(self.long) if x]
        self.keys=[(z[4],z[5],*self.long[z[0]:z[0]+6]) for z in self.windows]
        assert len(set(self.keys))==len(self.windows)
        buckets=defaultdict(list)
        for v in self.pools:
            buckets[len(v)].append(v)
        self.buckets=[np.stack(v) for v in buckets.values() if len(v[0])>1]
        self.order=np.concatenate([v for v in self.pools])
        self.lengths=np.array([len(v) for v in self.pools])
        self.labels=np.repeat(np.arange(len(self.pools)),self.lengths)
        self.inverse=np.arange(self.size)
        self.inverse[self.order]=np.arange(len(self.order))

    def ids(self,v):
        assert len(v)==self.size
        # 0 denotes a missing pair, never a match
        index=defaultdict(lambda:len(index)+1)
        return np.array([(index[w[:2]],index[w[-2:]],index[w]) if w and len(w)>1
                         else (0,0,index[w]) for w in v],dtype=np.int32)

    def shuffled(self,data,rng):
        # Stable random ordering within each position class. Other rows never move.
        j=np.argsort(self.labels+rng.random(len(self.order)))
        out=data.copy()
        out[self.order]=data[self.order[j]]
        return out

def choose(values,rng):
    i=rng.randrange(len(values))
    values[i],values[-1]=values[-1],values[i]
    return values.pop()

STOCKS={
    'A':('d d d ch ch sh ok qok ot k s _','aiin aiin aiin ain ol ol or y ey eey ar al'),
    'B':('ch sh k ok ok qok qok qok ot lk l _','edy edy eedy eedy ey eey eey ar al ain ol y')}

def shells(n,g,rng,k=3):
    bags=[v.split() for v in STOCKS[g]]
    active=[[None,None] for _ in range(k)]
    for i in range(n):
        slot=active[i%k]
        for j in (0,1):
            if slot[j] is None:slot[j]=choose(bags[j],rng)
        yield ''.join(slot).replace('_','')
        roll=rng.randrange(6)
        for j in (0,1):
            if roll!=j:
                bags[j].append(slot[j])
                slot[j]=None
    for j in (0,1):
        assert sorted(bags[j]+[s[j] for s in active if s[j] is not None])==sorted(STOCKS[g][j].split())

TICKETS=[v.split('|') for v in 'qok|ain qok|ar qok|eedy ch|edy sh|ey'.split()*4+
         'k|ar ot|ey ch|ey l|chedy'.split()*2+'p|chedy d|ain sh|ol ch|cthy o|l o|r s| |dy'.split()]

def windows(n,rng):
    groups=[rng.choice(TICKETS) for k in range(3)]
    for i in range(n):
        a,b=groups[i%3]
        while True:
            c,d=rng.choice(TICKETS)
            roll=rng.randrange(6)
            if roll<2: cur=[c,b]
            elif roll<4: cur=[a,d]
            elif roll==4: cur=[c,d]
            else:cur=[a,b]
            w=''.join(cur)+(c+d if roll==5 else '')
            if w:break
        groups[i%3]=cur
        yield w

def packets(n,rng):
    stock=['qok ot ch ok ok qok sh lk d pch k _'.split(),
           'eedy edy ar eedy ain y aiin eey ol edy al am'.split()]
    bags=[stock[0][3:],stock[1][2:]]
    active=[stock[0][:3],stock[1][:2]]
    for i in range(n):
        yield (active[0][0]+active[1][0]).replace('_','')
        for j in (0,1):
            x=active[j].pop(0)
            if rng.randrange(3)!=0:
                bags[j].append(x)
                x=choose(bags[j],rng)
            active[j].append(x)
    for j in (0,1):
        assert sorted(bags[j]+active[j])==sorted(stock[j])

def generate(layout,arm,seed):
    rng=random.Random(seed)
    stream=[]
    for i,j in zip(layout.restarts,layout.restarts[1:]):
        if arm=='windows': stream.extend(windows(j-i,rng))
        elif arm=='packets': stream.extend(packets(j-i,rng))
        else:
            assert arm in ('shells','two')
            stream.extend(shells(j-i,layout.g,rng,3 if arm=='shells' else 2))
    assert len(stream)==layout.size and all(stream)
    return [w if q else None for w,q in zip(stream,layout.long,strict=True)]

if __name__=='__main__':
    print(len(inventory()))
