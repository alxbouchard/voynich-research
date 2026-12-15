"""Profile tests. See METHODS.md for credit to Hauer & Kondrak (2016)."""
import os,sys,math,re,tarfile,hashlib,random,tempfile,subprocess
from collections import Counter,defaultdict
from pathlib import Path
from functools import cache
from dataclasses import dataclass
from itertools import chain
import numpy as np
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
sys.path.insert(0,str(HERE.parent/'2026-12-15-lettres-repetees'))
import authors124 as rk
from authors124 import UDHR,h,iv,convert,PAGES,fp
SEED=1252016
PIN='df1f1819b47b21d287d80a6c272994bc14e52cbdabd9fed927c1122e2feeb25e'
PERL_HASH={'ProbDist.pm':'3920e41ff979f1e8ba1b5a3e32e14c428c92a581b1b930ec10de539e845c00c0',
           'langid_probdist.pl':'9bca13a7aadbdf5f0e5fcd133f70afce907d7d1b91ecd76faa5ca558e516c244'}
# Measured regex membership of the published Perl filter, including U+2010.
DROP={i:None for i in [33,34,35,38,39,40,41,42,44,45,46,*range(48,61),62,63,91,92,93,94,8208]}
LENS=(3,4,5,6)
SEVEN=('heb','mly_arab','arb','amh','mxi','ita','lad')


@cache
def archive():
    path=UDHR/'udhr-unicode.tar'
    assert rk.digest_bytes(path)==PIN
    texts={}
    with tarfile.open(path,mode='r:') as t:
        for entry in t:
            if entry.isdir():
                continue
            m=re.fullmatch(r'udhr-([a-zA-Z0-9_]+)\.txt',entry.name)
            assert m and entry.isfile() and m[1] not in texts and entry.size<100000
            texts[m[1]]=t.extractfile(entry).read().decode()
    assert len(texts)==388
    return dict(sorted(texts.items()))


def selected():
    texts={k:s for k,s in archive().items() if len(s.split())>=50}
    assert len(texts)==380
    return texts


def processed(s,filter=True):
    # Perl lc is a character-wise mapping here. In particular avoid a Python
    # context-sensitive final sigma that would depend on token position.
    return ''.join(map(str.lower,s)).translate(DROP) if filter else s


def split(s,filter=True,limit=50):
    out=[]
    for line in processed(s,filter).split('\n'):
        # split /\s+/ drops final empty fields but keeps one leading empty.
        parts=re.split(r'\s+',line.rstrip())
        if parts!=['']:
            out.extend(w for w in parts if len(w)<=limit)
    return out


def wordpattern(w):
    return tuple(sorted(Counter(w).values(),reverse=True))


@dataclass
class Info:
    name:str
    n:int
    nchar:int
    patterns:Counter
    lengths:Counter
    ordered:tuple
    fingerprint:str


def info(name,words,signs=None):
    seq=''.join(words) if signs is None else signs
    return Info(name,len(words),len(seq),Counter(map(wordpattern,words)),
                Counter(map(len,words)),tuple(sorted(Counter(seq).values(),reverse=True)),fp(words))


def info_text(name,s,filter=True):
    return info(name,split(s,filter),re.sub(r'\s','',processed(s,filter)))


@cache
def refset(mode='full'):
    assert mode in ('full','tra','eth','raw')
    def reference(k,s):
        if mode=='tra':
            ws=split(s)
            return info(k,ws[:66*len(ws)//100])
        if mode=='eth':
            s=s.replace('፡',' ')
        return info_text(k,s,mode!='raw')
    return [reference(k,s) for k,s in selected().items()]


def neglog(b):
    # Non-overlap produces infinity, no pseudocounts.
    r=np.full_like(b,np.inf,dtype=float)
    np.log(np.clip(b,0,1),where=b>0,out=r)
    r[b>0]*=-1
    return r


def matrices(test,refs):
    allrows=test+refs
    symbols=sorted(set(chain.from_iterable(r.patterns for r in allrows)))
    lengths=sorted(set(chain.from_iterable(r.lengths for r in allrows)))
    maxs=max(len(r.ordered) for r in allrows)
    def table(rows):
        n=np.array([r.n for r in rows],float)[:,None]
        m=np.array([r.nchar for r in rows],float)[:,None]
        assert np.min(n)>0 and np.min(m)>0
        a=np.array([[r.patterns[s] for s in symbols] for r in rows],float)
        l=np.array([[r.lengths[k] for k in lengths] for r in rows],float)
        o=np.array([r.ordered+(0,)*(maxs-len(r.ordered)) for r in rows],float)
        cc=[]
        for k in LENS:
            arr=a[:,[i for i,s in enumerate(symbols) if sum(s)==k]]
            tot=arr.sum(axis=1,keepdims=True)
            cc.append((np.sqrt(arr/np.maximum(tot,1)),tot))
        return np.sqrt(a/n),np.sqrt(l/n),np.sqrt(o/m),cc
    a,b,c,d=table(test)
    x,y,z,u=table(refs)
    pat=a@x.T
    leng=b@y.T
    assert np.all(pat<=leng+1e-12) and np.max(leng)<1+1e-12
    bc=np.zeros_like(pat)
    allowed=np.ones(pat.shape,dtype=bool)
    for (v,nv),(w,nw) in zip(d,u):
        bc+=v@w.T/len(LENS)
        allowed&=(nv>=10)&(nw.T>=20)
    ratio=np.divide(pat,leng,where=leng>0,out=np.zeros_like(pat))
    D={'pattern':neglog(pat),'length':neglog(leng),'within':neglog(ratio),
       'equal':np.where(allowed,neglog(bc),np.nan),'unigram':neglog(c@z.T)}
    assert np.allclose(D['length']+D['within'],D['pattern'],atol=2e-12)
    return D


def ranks(arr):
    # Rank by competition at 12 decimal places. No lexicographic tie-breaking.
    arr=arr.round(12)
    vals=sorted(arr[~np.isnan(arr)])
    rank={x:i+1 for i,x in reversed(list(enumerate(vals)))}
    vals=[rank.get(x,0) for x in arr]
    return np.array(vals)


def summary(dist,names,id):
    r=ranks(dist)
    i=names.index(id)
    top=[names[j] for j in np.where(r==1)[0]]
    return dict(n=int(sum(r>0)),top=' '.join(top),rank=int(r[i]) or '',
                unique=int(bool(r[i]==1 and len(top)==1)),distance=show(dist[i]))


def show(x):
    return '' if math.isnan(x) else ('inf' if math.isinf(x) else round(float(x),10))


def description(r):
    return dict(n=r.n,signs=r.nchar,alphabet=len(r.ordered),empty=r.lengths[0],
                **{'len'+str(k):r.lengths[k] for k in LENS},sha256=r.fingerprint)
