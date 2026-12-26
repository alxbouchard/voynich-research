"""Offline matching. Pass 'controls', then 'select', then 'test' to a new output directory."""
import argparse
import csv
import itertools
from collections import Counter, defaultdict
from pathlib import Path
import json
import numpy as np
from extraire import STUDY, csvrows, inventory

KEYS = ['fi','penn','rectos']


def write(path, rows, fields=None):
    with path.open('x',encoding='utf-8',newline='') as f:
        out = csv.DictWriter(f,fields or list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def center(x):
    z = x - np.mean(x,axis=0,keepdims=True)
    return z / np.maximum(1e-14,np.linalg.norm(z,axis=1,keepdims=True))


def features(rows, folder):
    x = np.stack([np.load(folder/(r['item']+'.npy'),allow_pickle=False) for r in rows])
    if x.shape != (len(rows),384) or not np.isfinite(x).all():
        raise ValueError('invalid cache')
    return center(x.astype('float64'))


def ranks(query, gallery):
    scores = np.round(query @ gallery.T,7)
    return 1+np.argsort(np.argsort(-scores,axis=1,kind='stable'),axis=1,kind='stable')


def table(rows, key):
    book = 'l419' if key in ('penn','rectos') else key
    return [r for r in rows if r['book']==book and (key!='rectos' or r['label'].endswith('r'))]


def starts(rows,key):
    step = 2 if key=='rectos' else 1
    n = [int(r['order']) for r in rows]
    return np.array([i for i in range(len(n)-3) if n[i+3]-n[i]==3*step
                     and (key!='ox' or n[i+3]<=163)],dtype=int)


def choice(rk, window, a,b):
    score = rk[a,window]*rk[b,window+2]
    j = int(score.argmin())
    return float(score[j])/rk.shape[1]**2,int(window[j])


def four(v, h, x, y, u, w, j):
    return [int(v[x,j]),int(h[u,j+1]),int(v[y,j+2]),int(h[w,j+3])]


def eligible(r,n):
    return int(10*max(r)<=n)


def checks(allrows, cache):
    pairs = csvrows(STUDY/'resultats-complets/transfer.csv')
    if len(pairs)!=15:
        raise ValueError('expected fifteen distinct comparison sequences')
    out = []
    for key, target, a, b in [('ox','fi','expected','query'),('fi','ox','query','expected')]:
        query = table(allrows,key)
        points = [r['item'] for r in query]
        idx = [points.index(r[a]) for r in pairs]
        if len({i+j for i in idx for j in range(4)})!=60 or not set(idx)<=set(starts(query,key)):
            raise ValueError('overlap or gap in queries')
        v = features([query[i+j] for i in idx for j in (0,2)],cache)
        h = features([query[i+j] for i in idx for j in (1,3)],cache)
        keys = [target,'penn','rectos']
        galleries = {k:table(allrows,k) for k in keys}
        f = {k:features(galleries[k],cache) for k in keys}
        rv = {k:ranks(v,f[k]) for k in keys}
        rh = {k:ranks(h,f[k]) for k in keys}
        windows = {k:starts(galleries[k],k) for k in keys}
        for i,row in enumerate(pairs):
            x = 2*i
            _,k,j = min((s,k,j) for k in keys
                       for s,j in [choice(rv[k],windows[k],x,x+1)])
            hit = galleries[k][j]['item']
            n = len(galleries[k])
            true = four(rv[k],rh[k],x,x+1,x,x+1,j)
            other = (x+2) % (2*len(pairs))
            fake = four(rv[k],rh[k],x,x+1,other,other+1,j)
            out.append(dict(direction=key+'-'+target,query=row[a],expected=row[b],
                            selected=hit,series=k,n=n,ranks=' '.join(map(str,true)),
                            correct=int(hit==row[b]),qualified=int(hit==row[b] and eligible(true,n)),
                            shift=pairs[other//2][a],shift_ranks=' '.join(map(str,fake)),
                            shifted_pass=eligible(fake,n)))
    return out


def gate(rows):
    for k in ('fi-ox','ox-fi'):
        g=[r for r in rows if r['direction']==k]
        a,b=sum(r['qualified'] for r in g),sum(r['shifted_pass'] for r in g)
        print(k,a,b,flush=True)
        if len(g)!=15 or a<8 or b>1:
            raise ValueError('STOP: positive or negative control failed')


def leaves(allrows,stage):
    r=[x for x in allrows if x['book']=='yale' and x['status']==stage]
    if len(r)!=52 or set(Counter(x['match'] for x in r).values())!={2}:
        raise ValueError('sheets')
    return r


def queries(rows):
    z=defaultdict(list)
    for i,r in enumerate(rows):
        z[r['match']].append(i)
    for a,b in z.values():
        yield 'sheet',a,b
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if a['match'][0]==b['match'][0] and int(b['label'][:-1])-int(a['label'][:-1])==1:
            yield 'bound',i,i+1


def selection(rows,cache):
    r = leaves(rows,'search')
    v = features(r,cache)
    out = []
    for key in KEYS:
        items = table(rows,key)
        windows = starts(items,key)
        rk = ranks(v,features(items,cache))
        for order,a,b in queries(r):
            _,j = choice(rk,windows,a,b)
            out.append(dict(gallery=key,order=order,a=a,b=b,rectos=r[a]['label']+' '+r[b]['label'],
                            sheets=r[a]['match']+' '+r[b]['match'],n=len(items),windows=len(windows),
                            j=j,proposed=' '.join(t['item'] for t in items[j:j+4]),
                            rank1=int(rk[a,j]),rank3=int(rk[b,j+2]),
                            visible=eligible([rk[a,j],rk[b,j+2]],len(items))))
    return out


def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('stage',choices=['controls','select','test'])
    a=p.parse_args()
    out=a.output
    out.mkdir(exist_ok=True,parents=True)
    data=inventory()
    controls=checks(data,a.cache)
    if a.stage=='controls':
        write(out/'controles.csv',controls)
    gate(controls)
    if a.stage=='controls':
        return
    locked=selection(data,a.cache)
    if a.stage=='select':
        write(out/'choix.csv',locked)
        print('selections',len(locked),Counter(x['gallery'] for x in locked if x['visible']))
        return
    if [{k:str(v) for k,v in row.items()} for row in locked]!=csvrows(out/'choix.csv'):
        raise ValueError("selection changed")
    test(data,a.cache,out,locked)
