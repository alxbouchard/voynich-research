"""Search for consensus identities in non-contiguous ordered pictures."""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import numpy as np
from extraire import STUDY, csvrows, inventory, addition
from plantes import features, write, table, leaves, mapping
from purdue import purdue


def numbered(rows,k):
    seq=table(rows,k)
    if k in ('fi','ox'):
        a,b=[csvrows(STUDY/'lectures'/(k+'-'+x+'.csv')) for x in 'ab']
        if [r['index'] for r in a]!=[r['index'] for r in b]:
            raise ValueError('two indices differ')
        ids={x['index']:x['numero'] for x,y in zip(a,b)
             if x['numero']==y['numero'] and x['numero'].isdigit()}
        return [dict(r,match=ids.get(r['order'],'')) for r in seq]
    return seq


def best(scores):
    ix=scores.argmax(axis=1)
    ties=(scores==scores[np.arange(len(ix)),ix,None]).sum(axis=1)>1
    return np.where(ties,-1,ix)


def candidates(query,ref,cache):
    scores=np.round(query@features(ref,cache).T,7)
    ab,ba=best(scores),best(scores.T)
    return [(int(i),int(i>=0 and ba[i]==j)) for j,i in enumerate(ab)]


def agreed(data,cache,q,u,v):
    query=table(data,q)
    ref1,ref2=numbered(data,u),numbered(data,v)
    desc=features(query,cache)
    a,b=candidates(desc,ref1,cache),candidates(desc,ref2,cache)
    ids=[r['match'] for r in ref2 if r['match']]
    for rows in [ref1,ref2]:
        if len({r['match'] for r in rows if r['match']})!=sum(bool(r['match']) for r in rows):
            raise ValueError('ambiguous identifier')
    shift=dict(zip(ids,ids[1:]+ids[:1]))
    truth={32:'73',73:'68',79:'78',84:'5',86:'12',95:'92'}
    result=[]
    for i,((x,back1),(y,back2)) in enumerate(zip(a,b)):
        t=query[i]
        r=ref1[x] if x>=0 else {}
        s=ref2[y] if y>=0 else {}
        first,second=r.get('match',''),s.get('match','')
        equal=bool(first and first==second)
        expected=t['match'] if q=='nap' else truth.get(int(t['order']),'') if q=='l46' else ''
        result.append(dict(book=q,subject=t['item'],page=t['label'],i=i,expected=expected,
                           j=x,left=r.get('item',''),left_id=first,mutual1=back1,
                           k=y,right=s.get('item',''),right_id=second,mutual2=back2,
                           equal=int(equal),both=int(equal and back1 and back2),
                           shifted=int(back1 and back2 and first and first==shift.get(second) or 0)))
    return result


def longest(records):
    """One example chain with fixed tie breaking, in material order of the query."""
    best_chain=[]
    paths=[]
    for l,r in enumerate(records):
        path=max((paths[j] for j in range(l) if records[j]['j']<r['j'] and records[j]['k']<r['k']),
                 default=[],key=len)+[r['subject']]
        paths.append(path)
        if len(path)>len(best_chain):
            best_chain=path
    return best_chain


def count_permutations(records,positions):
    """columns in records order. positions[p,i] is the new rank of that query."""
    if not records:
        return np.zeros(len(positions),dtype=np.int16)
    seq=sorted(range(len(records)),key=lambda i:records[i]['j'])
    z=positions[:,seq].T.copy()
    dp=np.ones(z.shape,dtype=np.int16)
    for i,x in enumerate(seq):
        for j in range(i):
            if records[seq[j]]['k']<records[x]['k']:
                dp[i]=np.maximum(dp[i],(dp[j]+1)*(z[j]<z[i]))
    return dp.max(axis=0)


def shuffled_naples(allrows,accepted):
    # Keep the order of drawings inside each page. Only shuffle whole page blocks.
    pages=defaultdict(list)
    for r in allrows:
        pages[r['page']].append(r['i'])
    blocks=list(pages.values())
    if sum(blocks,[])!=list(range(len(allrows))):
        raise ValueError('split page')
    rng=np.random.default_rng(261217)
    slot=np.empty(len(allrows),dtype=int)
    co=np.empty(len(allrows),dtype=int)
    for j,g in enumerate(blocks):
        slot[g]=j
        co[g]=np.arange(len(g))
    orders=np.vstack([rng.permutation(len(blocks)) for _ in range(9999)])
    ix=[r['i'] for r in accepted]
    return orders[:,slot[ix]]*max(map(len,blocks))+co[ix]


def exchange_yale(data,accepted):
    fronts=leaves(data,'search')
    m=mapping(fronts)
    q=table(data,'yale')
    order=[r['label'] for r in q]
    if order!=[r['label'][:-1]+side for r in fronts for side in ('r','v')]:
        raise ValueError('physical order')
    # Invert each reordering so each column follows a drawing's destination.
    ix=np.array([r['i'] for r in accepted],dtype=int)
    return 2*np.argsort(m,axis=1)[:,ix//2]+ix%2


def evaluate(data,cache,q,u,v,out):
    rows=agreed(data,cache,q,u,v)
    write(out/(q+'_'+u+'.csv'),rows)
    acc=[r for r in rows if r['both']]
    path=longest(acc)
    right=[r for r in acc if r['expected'] and r['expected']==r['left_id']]
    z=dict(query=q,refs=[u,v],images=len(rows),agreements=sum(r['equal'] for r in rows),
           reciprocal=len(acc),correct_on_known=len(right),
           wrong_on_known=sum(bool(r['expected']) and r['left_id']!=r['expected'] for r in acc),
           shift=sum(r['shifted'] for r in rows),length=len(path),example=path)
    if q!='l46':
        pos=shuffled_naples(rows,acc) if q=='nap' else exchange_yale(data,acc)
        null=count_permutations(acc,pos)
        z.update(shuffles=len(pos),at_least=int((null>=len(path)).sum()))
        correction=int(q=='nap')
        z['p']=(z['at_least']+correction)/(len(pos)+correction)
        z['ordered']=len(path)>=4 and z['p']<=.025
        if q=='nap':
            z['control']=bool(z['ordered'] and len(acc)>=8 and len(right)>=.8*len(acc)
                              and len(longest(right))>=4 and z['shift']<=1)
        elif null[0]!=len(path):
            raise ValueError('historical order changed')
    else:
        z['control']=len(right)>=3 and z['wrong_on_known']==0 and z['shift']<=1
    return z


def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('mode',choices=['controls','full'])
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    rows=inventory()+addition()+purdue()
    tests=[evaluate(rows,a.cache,'nap','m652','jac',a.output),
           evaluate(rows,a.cache,'l46','fi','ox',a.output)]
    passed=all(r['control'] for r in tests)
    if a.mode=='full' and passed:
        for u,v in [('m652','jac'),('fi','ox')]:
            tests.append(evaluate(rows,a.cache,'yale',u,v,a.output))
    with (a.output/'results.json').open('x',encoding='utf-8') as f:
        json.dump(tests,f,indent=2)
        f.write('\n')
    for r in tests:
        print({k:v for k,v in r.items() if k!='example'})
    if not passed:
        print('Controls failed. No Yale comparisons.')

if __name__=='__main__':
    run()
