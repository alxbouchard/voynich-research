"""Pure-Python integer certificates for dictionaries with a required internal gap."""
from __future__ import annotations
from pathlib import Path
import csv, hashlib, sys, json, random, re, gzip
from collections import defaultdict, Counter
from itertools import product
from functools import lru_cache

BASE=Path(__file__).resolve().parent
OUT=BASE/'resultats'
ROOT=BASE.parents[1]
UNIT=10**7
TEN=10
TABLE=('kain ch','kain chckh','ol lk','ey d','aiin o','y ok','edy qo','eedy l','kar sh','tar s')
if not __debug__: raise RuntimeError("Assertions required")


def dig(data):return hashlib.sha256(data).hexdigest()


def write(path,rows,head=None):
    data=list(rows)
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,head if head else list(data[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def read(path):
    with path.open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))


def serialize(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')+b'\n'


def save(obj,name):
    filename=OUT/(name+'.json.gz')
    filename.parent.mkdir(exist_ok=True,parents=True)
    with filename.open('wb') as f:
        with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6) as h:
            h.write(serialize(obj))


def restore(name):
    with gzip.open(OUT/(name+'.json.gz'),'rb') as f:return json.load(f)


@lru_cache(maxsize=50000)
def edges(u,v):
    return tuple((i,j,u[i:]+' '+v[:j]) for i in range(1,len(u)) for j in range(1,len(v)))


def complexity(rows):
    return sum(len(l)-1 for l in rows)


def labels(row,cuts):
    assert len(row)==len(cuts) and all(isinstance(i,int) and 0<i<len(w) for i,w in zip(cuts,row))
    return [u[i:]+' '+v[:j] for u,v,i,j in zip(row,row[1:],cuts,cuts[1:])]


def walk(row,weight):
    # Min cost with one compatible interior cut at each vertex. A free start and finish.
    best={i:(0,()) for i in range(1,len(row[0]))}
    for t,(u,v) in enumerate(zip(row,row[1:])):
        nxt={}
        for i,j,s in edges(u,v):
            cost,path=best[i]
            prop=(cost+weight(t,i,j,s),path+(i,))
            if j not in nxt or prop<nxt[j]:nxt[j]=prop
        best=nxt
    return min((c,p+(k,)) for k,(c,p) in best.items())


def options(row,alphabet):
    # Forward and backward reachability identify all labels on complete paths.
    layers=[[(i,j,s) for i,j,s in edges(x,y) if s in alphabet] for x,y in zip(row,row[1:])]
    start=set(range(1,len(row[0])))
    fw=[start]
    for layer in layers:fw.append({j for i,j,s in layer if i in fw[-1]})
    bw=[set(range(1,len(row[-1])))]
    for layer in reversed(layers):bw.append({i for i,j,s in layer if j in bw[-1]})
    bw.reverse()
    return [{s for i,j,s in layer if i in fw[t] and j in bw[t+1]} for t,layer in enumerate(layers)]


def bounds(rows,witness):
    # Rebuild transitions and shortest paths directly. No floating point or solver.
    assert rows and all(len(a)>=2 and min(map(len,a))>=2 for a in rows)
    assert witness['input']==dig(serialize(rows))
    used=Counter()
    lower=0
    assert len(witness['prices'])==len(rows)
    for row,info in zip(rows,witness['prices']):
        price={}
        for t,i,j,w in info:
            assert all(type(x)==int for x in (t,i,j,w))
            assert 0<=t<len(row)-1 and 0<i<len(row[t]) and 0<j<len(row[t+1]) and 0<w<=UNIT
            assert (t,i,j) not in price
            price[t,i,j]=w
            s=row[t][i:]+' '+row[t+1][:j]
            used[s]+=w
            assert used[s]<=UNIT
        dp=[0]*(len(row[0])-1)
        for t,x in enumerate(row[1:]):
            dp=[min(prev+price.get((t,i,j),0) for i,prev in enumerate(dp,1))
                for j in range(1,len(x))]
        lower+=min(dp)
    lo=(lower+UNIT-1)//UNIT
    cuts=witness['cuts']
    assert len(cuts)==len(rows)
    active=Counter(s for row,c in zip(rows,cuts) for s in labels(row,c))
    assert lo<=len(active)
    return dict(segments=len(rows),spaces=complexity(rows),priced=lower,lower=lo,upper=len(active),
                exact=int(lo==len(active)),beyond10=max(0,lo-TEN),reject=int(lo>TEN)),set(active)


def exhaust(rows):
    paths=[{frozenset(labels(row,c)) for c in product(*(range(1,len(w)) for w in row))} for row in rows]
    return min(len(frozenset().union(*p)) for p in product(*paths))


def control_words():
    raw=(ROOT/'voynich_20261028/controls/input/nathist_book16.txt').read_bytes()
    assert dig(raw)=='7d105774267c4b474777b53b8aa693aea3b4f35b722f9fb1de702db77d1d1fe7'
    words=[w for w in re.findall('[a-z]+',raw.decode('utf8').lower()) if set(w)&set('aeiou')]
    assert len(words)==8968
    return words[1:6001]


def call(w):
    return 2*'aeiou'.index(next(c for c in w if c in 'aeiou'))+int(w.endswith('s'))


def tables(b):
    rng=random.Random(140001+b)
    left,right=map(list,zip(*(x.split() for x in TABLE)))
    rng.shuffle(left)
    rng.shuffle(right)
    temp=[' '.join(z) for z in zip(left,right)]
    rng.shuffle(temp)
    assert len(set(temp))==len(temp)==10
    return dict(shown=TABLE,secret=tuple(temp))


def dictated(b,table):
    seq=[call(w) for w in control_words()[500*b:500*b+500]]
    paths=[[table[i] for i in seq[j:j+10]] for j in range(0,500,10)]
    lines=[('qo'+''.join(path)+'y').split() for path in paths]
    assert all(len(l)==11 for l in lines)
    for path,l in zip(paths,lines):
        assert all(s in opt for s,opt in zip(path,options(l,set(table))))
    return lines,paths


def known(b,arm):
    table=tables(b)[arm]
    lines,paths=dictated(b,table)
    rng=random.Random(141001+b)
    neg=[]
    for line in lines[:30]:
        tmp=line[1:-1]
        rng.shuffle(tmp)
        neg.append([line[0]]+tmp+[line[-1]])
    return lines[:30],neg,lines[30:],paths


def evaluate(used,held,paths):
    correct=alternatives=wrong=lost=0
    true_set={s for p in paths[:30] for s in p}
    for row,path in zip(held,paths[30:],strict=True):
        for possibilities,target in zip(options(row,used),path,strict=True):
            if possibilities=={target}:correct+=1
            elif not possibilities:lost+=1
            elif target not in possibilities:wrong+=1
            else:alternatives+=1
    assert correct+alternatives+wrong+lost==200
    return dict(active=len(true_set),identical=int(used==true_set),right=correct,
                ambiguous=alternatives,wrong=wrong,no_path=lost,recovered=int(used==true_set and correct>=190))


def small_cases():
    for j in range(320):
        rng=random.Random(140100+j)
        yield j,[[''.join(rng.choices('abd',k=rng.randint(2,4)))
                  for _ in range(rng.randint(2,4))] for _ in range(1+j%2)]


def verify_controls():
    examples=restore('preuves/miniatures')
    test=[]
    for j,rows in small_cases():
        counts,_=bounds(rows,examples[j])
        opt=exhaust(rows)
        assert counts['lower']<=opt<=counts['upper']
        test.append(dict(case=j,**counts,optimum=opt))
    raw=restore('preuves/dictees')
    logs=[]
    for b in range(12):
        for arm in tables(b):
            intact,neg,held,paths=known(b,arm)
            c,used=bounds(intact,raw[f'{b}-{arm}'])
            d,_=bounds(neg,raw[f'{b}-{arm}-negative'])
            logs.append(dict(section=b,arm=arm,**c,**evaluate(used,held,paths),
                            neg_lower=d['lower'],neg_upper=d['upper'],neg_reject=d['reject']))
    ok=not any(x['reject'] for x in logs) and sum(x['neg_reject'] for x in logs)>=22
    outcomes=dict(small=len(test),small_exact=sum(x['exact'] for x in test),controls=len(logs),
                  false=sum(x['reject'] for x in logs),negative_hits=sum(x['neg_reject'] for x in logs),
                  recovered=sum(x['recovered'] for x in logs),allow_rejection=ok,
                  allow_recovery=sum(x['recovered'] for x in logs)>=22 and ok)
    return test,logs,outcomes


if __name__=='__main__':
    test,logs,outcomes=verify_controls()
    print(outcomes)
