"""Calibrate a hidden-row lookup and a title-to-body retrieval, before the crossover."""
from model137 import (checked, inverse, form, inventory, drawer, OUT, assess, iv,
                      test_math, conventional)
from collections import Counter
from random import Random
import json
import csv
import sys


def latin():
    books=[json.loads(s) for s in checked('historique/corpus.jsonl').splitlines()]
    first=list(csv.DictReader(checked('historique/premieres_formes.tsv').splitlines(),delimiter='\t'))
    key={}
    ranks=[]
    assert len(books)==len(first)==40
    for i,(b,f) in enumerate(zip(books,first),1):
        assert i==b['position']==int(f['position'])
        name=f['forme_relevee']
        rank=b['tokens'].index(name)+1
        ranks.append(dict(position=i, first=rank, length=len(b['tokens']), exact=int(name==b['label'])))
        for token in (name,b['label']):
            assert key.setdefault(token,i)==i
    assert max(r['first'] for r in ranks)==11
    iv.write_csv(OUT/'notices.csv',ranks)
    return books,key


def recover(dist, joint):
    best={w:max(v,key=v.get) for w,v in joint.items()}
    draws=list(map(drawer, dist))
    rs=[]
    for trial in range(50):
        seed=1371000+trial
        rng=Random(seed)
        hits=Counter()
        for j in range(2000):
            args=[f(rng) for f in draws]
            w=form(*args)
            hits['same'] += (best[w]==args[0])
            hits['strict'] += (conventional(w)==args[0])
            hits['decidable'] += (len(joint[w])==1)
            hits['unrelated'] += (best[w]==draws[0](rng))
        rs.append(dict(seed=seed, n=2000, **hits))
    iv.write_csv(OUT/'cycles.csv',rs)
    print({k:sum(r[k] for r in rs) for k in rs[0] if k!='seed'})


def one(books, names, rng, style, dist, draws, joint, weakened):
    # 18 randomly selected botanical entries. Code the name every time either
    # attested spelling occurs. In the half condition, detach nine entire names.
    order = rng.sample(range(40),18)
    blind = set(rng.sample(order,9)) if weakened else set()
    props = dist[0]
    if style=='uniform':
        chosen = rng.sample(sorted(props),18)
    else:
        chosen = []
        while len(chosen)<18:
            z=draws[0](rng)
            if z not in chosen:
                chosen.append(z)
    used = {x+1:row for x,row in zip(order,chosen) if x not in blind}
    def emit(r):
        return form(r,*(f(rng) for f in draws[1:]))
    def decoded(word):
        return frozenset(joint[word])
    noise={}
    def noisy(word):
        if word not in noise:
            noise[word]=draws[0](rng)
        return noise[word]
    labels=[]
    full=[]
    texts=[]
    for x,row in zip(order,chosen):
        label=emit(row)
        labels.append(decoded(label))
        full.append(label)
        text=set()
        for token in books[x]['tokens']:
            name_id=names.get(token)
            key=used[name_id] if name_id in used else noisy(token)
            text.add(emit(key))
        texts.append(text)
    bodies=[frozenset().union(*(decoded(w) for w in page)) for page in texts]
    result=[]
    for exact in (False,True):
        if exact:
            titles=[{s} for s in full]
            docs=texts
        else:
            titles,docs=labels,bodies
        real=[]
        fake=[]
        for lo,hi in [(0,4),(4,8),(8,18)]:
            pages=docs[lo:hi]
            d=[{i for i,s in enumerate(pages) if not c.isdisjoint(s)} for c in titles[lo:hi]]
            real.append(d)
            if not exact:
                ix=rng.sample(range(hi-lo),hi-lo)
                fake.append([d[j] for j in ix])
        for flag, table in [('true',real)]+([] if exact else [('shuffled',fake)]):
            result.append(dict(law=style, linked=18-len(blind), label=flag, method='literal' if exact else 'row',
                               present=sum(i in row for g in table for i,row in enumerate(g)),
                               **assess(table)))
    if not weakened:
        assert result[0]['present']==18
    return ' '.join(str(x+1) for x in order),result


def run():
    tested=test_math()
    print('exact boards',tested)
    dist,joint=inverse()
    inventory(dist,joint)
    recover(dist,joint)
    books,names=latin()
    draws=list(map(drawer,dist))
    rows=[]
    summaries=[]
    for i,style in enumerate(('uniform','weighted')):
        for weak in (False,True):
            block=[]
            for rep in range(200):
                seed=1372000+400*i+200*weak+rep
                order,ds=one(books,names,Random(seed),style,dist,draws,joint,weak)
                block.extend(dict(seed=seed,order=order,**r) for r in ds)
            rows.extend(block)
            for lab,method in [('true','row'),('shuffled','row'),('true','literal')]:
                q=[r for r in block if r['label']==lab and r['method']==method]
                summary=dict(law=style, linked=q[0]['linked'], label=lab, method=method, repeats=len(q),
                             detected=sum(r['passed'] for r in q),
                             **{k:sum(r[k] for r in q)/len(q) for k in ['present','correct','guesses']})
                print(summary,flush=True)
                summaries.append(summary)
    iv.write_csv(OUT/'controle.csv',rows)
    iv.write_csv(OUT/'calibration.csv',summaries)


if __name__=='__main__':
    run()
