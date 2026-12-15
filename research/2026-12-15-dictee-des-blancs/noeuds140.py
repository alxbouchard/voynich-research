"""Post hoc tightening of the construction sizes. A tree covers both cases for each pivot."""
from resserrer140 import *
def price(rows,occ,yes,no):
    lp=Problem()
    buckets=defaultdict(list)
    assigned=[[] for row in rows]
    for r,row in enumerate(rows):
        previous=None
        for t,(a,b) in enumerate(zip(row,row[1:])):
            if t==len(row)-2:
                z=lp.variable(1)
                current={j:z for j in range(1,len(b))}
            else:
                current={j:lp.variable() for j in range(1,len(b))}
            for i,j,s in edges(a,b):
                terms=[(current[j],1)]
                if previous is not None:terms.append((previous[i],-1))
                if s in no:lp.add(terms,10000)
                elif s in yes:lp.add(terms,0)
                elif occ[s]==1:lp.add(terms,1)
                else:
                    k=lp.variable()
                    buckets[s].append((r,t,i,j,k))
                    lp.add(terms+[(k,-1)],0)
            previous=current
    idx={}
    for s in sorted(buckets):
        idx[s]=len(lp.starts)
        lp.add(((v[-1],1) for v in buckets[s]),1)
    h=lp.solve()
    result=h.getSolution()
    values=result.col_value
    uses={s:result.row_dual[ix] for s,ix in idx.items()}
    for s in sorted(buckets):
        left=UNIT
        for r,t,i,j,k in buckets[s]:
            q=min(max(0,round(values[k]*UNIT)),left)
            if q:assigned[r].append([t,i,j,q])
            left-=q
    for x in assigned:x.sort()
    return assigned,uses


def prove(group,obj,limit):
    occ=counts(group)
    c,u=bounds(group,obj)
    top=len(u)
    best=obj['cuts']
    nodes=0
    def go(yes,no):
        nonlocal top,best,nodes
        if nodes>=limit: return 0,None
        nodes+=1
        if nodes%100==0:print('node',nodes,top,flush=True)
        prices,uses=price(group,occ,yes,no)
        total=UNIT*len(yes)
        for row,p in zip(group,prices):
            book={(t,i,j):w for t,i,j,w in p}
            def charge(t,i,j,s):
                if s in no:return 10000*UNIT
                if s in yes:return 0
                return UNIT if occ[s]==1 else book.get((t,i,j),0)
            total+=walk(row,charge)[0]
        floor=(total+UNIT-1)//UNIT
        if floor<top:
            chosen={s for s in uses if uses[s]>.5}|yes
            def accept(t,i,j,s):
                return 10000 if s in no else int(s not in chosen)
            candidate=tidy(group,[list(walk(row,accept)[1]) for row in group],4)
            v=len({s for r,cs in zip(group,candidate) for s in labels(r,cs)})
            if v<top:
                top,best=v,candidate
        if floor>=top or top<=c['lower']:return floor,{'tax':prices}
        keys=[s for s in uses if 1e-5<uses[s]<1-1e-5]
        if not keys:return floor,{'tax':prices}
        pivot=max(keys,key=lambda s:(min(uses[s],1-uses[s])*occ[s]**.5,s))
        left,a=go(yes|{pivot},no)
        if left<top or top<=floor:return floor,{'tax':prices}
        right,b=go(yes,no|{pivot})
        if right<=floor or top<=floor:return floor,{'tax':prices}
        return min(left,right),dict(pivot=pivot,inside=a,outside=b)
    if c['exact']:return c['lower'],top,0,dict(cuts=best)
    lo,tree=go(set(),set())
    info=dict(cuts=best)
    if lo>c['lower']:info['proof']=tree
    return max(lo,c['lower']),top,nodes,info


def polish(tags,lim):
    face=restore('preuves/faces')
    for tag,g in scopes(dissect(rows())):
        if tag not in face or (tags and tag not in tags):continue
        rec=face[tag]
        a=texts(g)
        c,used=bounds(a,rec)
        if c['exact']:continue
        t0=time.monotonic()
        if tag in ('full-f114v','full-f80r') and (OUT/'optima'/(tag+'.json.gz')).exists():
            rec=dict(rec,cuts=restore('optima/'+tag))
        lower,top,nodes,record=prove(a,rec,lim)
        print(tag,c['lower'],c['upper'],lower,top,nodes,round(time.monotonic()-t0,2),flush=True)
        save(record,'arbres/'+tag)
if __name__=='__main__':polish(sys.argv[2:],int(sys.argv[1]))
