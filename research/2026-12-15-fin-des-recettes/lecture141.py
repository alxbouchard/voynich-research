"""Replication and diagnostics. No inferential marker test after a failed gate."""
from recettes141 import *
from collections import defaultdict
from operator import itemgetter
from functools import lru_cache


def endings():
    pq,store=setting()
    result=[]
    for idx,p in enumerate(pq,1):
        end=p[-1]
        lno=store['IT'][end][1]
        zno=store['ZL'][end][1]
        sheet,h=store['IT'][end][2:]
        for mode in ('strict','join','split'):
            tr={x:words(p,x,mode,store) for x in store}
            for x in ('IT','ZL','both'):
                vals=[]
                for field in ('last','penultimate','previous_line','third_line','same_line','cross_gap'):
                    def select(v):
                        block=tr[v]
                        if field=='last':return block[-1][-1]
                        if field=='penultimate':return (block[-2]+block[-1])[-2]
                        if field=='previous_line':return block[-2][-1]
                        if field=='third_line':return block[-3][-1] if len(p)>2 else None
                        if field=='same_line':return int(len(block[-1])>=2)
                        if field=='cross_gap':
                            b=iv.split_fields(store[v][end][0],v+'-char',mode)[1]
                            return int(len(block[-1])-1 in b)
                    vals.append(certain(select('IT'),select('ZL'),x))
                result.append(dict(id=idx,loc=end.split(',')[0],prev=p[-2].split(',')[0],start=p[0].split(',')[0],
                                   face=end.split('.')[0],sheet=sheet,hand=h,IT=lno,ZL=zno,
                                   mode=mode,version=x,**dict(zip(['last','penultimate','previous_line',
                                                                 'third_line','same_line','cross_gap'],vals))))
    return result


def series(result):
    for policy in ('strict','join','split'):
        for x in ('IT','ZL','both'):
            yield policy,x,[v for v in result if (v['mode'],v['version'])==(policy,x)]


def stats(result):
    for mode,x,rows in series(result):
        for k in ('word','end1','end2','end3','end4','pair','within'):
            def item(r):
                w=r['last']
                if k=='word' or not w:return w
                if k.startswith('end'):
                    n=int(k[-1])
                    return w[-n:] if len(w)>=n else None
                if not r['penultimate']:return None
                if k=='within' and (r['same_line']!=1 or r['cross_gap']!=0):return None
                return r['penultimate']+' '+w
            c=Counter(item(r) for r in rows if item(r))
            largest=max(c.values())
            yield dict(mode=mode,version=x,unit=k,total=len(rows),usable=sum(c.values()),types=len(c),
                       maximum=largest,ties=sum(n==largest for n in c.values()),
                       leaders=' | '.join(sorted(w for w in c if c[w]==largest)) if largest>1 else '',
                       repeats=sum(n>1 for n in c.values()),collisions=sum(comb(n,2) for n in c.values()))


def pool(data,blocked):
    boxes=defaultdict(list)
    for v in data:
        if v['last'] and v['penultimate']:
            boxes[v['face'] if blocked else '*'].append((v['penultimate'],v['last']))
    return list(boxes.values())


def chance(boxes):
    # For each pair of positions with the same first form, probability of equal second forms.
    distribution=[Counter(b for a,b in g) for g in boxes]
    total=Fraction(0)
    for j,g in enumerate(boxes):
        counts=distribution[j]
        same_left=sum(comb(a,2) for a in Counter(x for x,y in g).values())
        if same_left:
            total+=same_left*Fraction(sum(comb(a,2) for a in counts.values()),comb(len(g),2))
        for k in range(j):
            same_left=sum(a==c for a,b in g for c,d in boxes[k])
            acc=sum(distribution[k][v]*n for v,n in counts.items())
            total+=same_left*Fraction(acc,len(g)*len(boxes[k]))
    return total


def brute(boxes):
    n=t=0
    for shift in product(*(permutations([r for l,r in b]) for b in boxes)):
        both=Counter((l,v) for b,cols in zip(boxes,shift) for (l,r),v in zip(b,cols))
        t+=sum(comb(n,2) for n in both.values())
        n+=1
    return Fraction(t,n)


def toys():
    rng=random.Random(141010)
    for trial in range(200):
        raw=[dict(face=j//3,last=rng.choice('adk'),penultimate=rng.choice('hnq')) for j in range(1+trial%6)]
        for blocked in (0,1):
            b=pool(raw,blocked)
            exact=brute(b)
            assert exact==chance(b)
            yield dict(case=trial,by_face=blocked,n=len(raw),mean=str(exact))


def simulate(x,boxes,block,B=20000):
    rng=random.Random(141041)
    # Only positions whose penultimate word recurs can contribute a collision.
    left=[a for g in boxes for a,b in g]
    right=[b for g in boxes for a,b in g]
    bins=defaultdict(list)
    for i,w in enumerate(left):bins[w].append(i)
    matches=[ij for ids in bins.values() for ij in combinations(ids,2)]
    real=sum(right[i]==right[j] for i,j in matches)
    bygroup=[[b for a,b in g] for g in boxes]
    c=Counter()
    for _ in range(B):
        for values in bygroup:rng.shuffle(values)
        cols=[w for g in bygroup for w in g]
        c[sum(cols[i]==cols[j] for i,j in matches)]+=1
    exp=chance(boxes)
    return dict(version=x,by_face=int(block),n=len(left),observed=real,draws=B,mean_exact=round(float(exp),7),
                mean_mc=sum(a*n for a,n in c.items())/B,zero=c[0],zero_share=c[0]/B,
                histogram=' '.join(f'{a}={c[a]}' for a in sorted(c)))


def run():
    assert read('etalonnage')==[{k:str(v) for k,v in row.items()} for row in gate(read('implantations'))]
    out=endings()
    write('positions',out)
    write('decomptes',stats(out))
    write('jouets',toys())
    draws=[]
    for mode,x,rows in series(out):
        if mode!='strict':continue
        for block in (True,False):
            res=simulate(x,pool(rows,block),block)
            draws.append(res)
            print(x,block,res['n'],res['mean_exact'],res['zero_share'],flush=True)
    write('redistributions',draws)
    for x,pairs in samples().items():
        tag=choose([p for p in pairs if G[p[1]]=='fit'])
        print(x,tag,'fixed')
        yield dict(version=x,kind=tag[0],form=tag[1])


def evaluate():
    frozen=read('choix')
    logs=[]
    for x,pairs in samples().items():
        [entry]=[t for t in frozen if t['version']==x]
        learned=entry['kind'],entry['form']
        assert learned==choose([p for p in pairs if G[p[1]]=='fit'])
        for mode,key in [('provided',('word','chedy')),('fitted',learned)]:
            for which in ['all','fit','test','T1','T5']:
                q=[p for p in pairs if which in ('all',G[p[1]],p[1])]
                outcome=score(q,key)
                good=passed(pairs,key) if which=='test' else ''
                logs.append(dict(version=x,method=mode,kind=key[0],form=key[1],fold=which,**outcome,
                                 descriptive_rule=good))
    write('contrastes',logs)


if __name__=='__main__':
    if sys.argv[1]=='fit':write('choix',list(run()))
    elif sys.argv[1]=='test':evaluate()
    else:raise ValueError
