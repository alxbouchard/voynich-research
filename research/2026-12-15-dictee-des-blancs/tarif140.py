"""Find candidate certificates. Integer verification in preuve140 is authoritative."""
from preuve140 import *
import highspy as hp
import math
import numpy as np

OK=hp.HighsStatus.kOk
INF=hp.kHighsInf


class Problem:
    def __init__(self):
        self.cost=[]
        self.upper=[]
        self.columns=[]
        self.starts=[]
        self.bottom=[]
        self.top=[]
        self.elements=[]
        self.ints=[]

    def variable(self,obj=0,ub=INF,binary=False):
        k=len(self.cost)
        self.cost.append(obj)
        self.upper.append(ub)
        if binary:self.ints.append(k)
        return k

    def add(self,entries,ub,lb=-INF):
        self.starts.append(len(self.columns))
        self.bottom.append(lb)
        self.top.append(ub)
        for a,c in entries:
            self.columns.append(a)
            self.elements.append(c)

    def solve(self,mode='dual',nodes=1,goal=0):
        h=hp.Highs()
        for k,v in [('output_flag',False),('threads',1),('parallel','off'),('random_seed',140)]:
            assert h.setOptionValue(k,v)==OK
        if mode=='dual':
            assert h.setOptionValue('solver','simplex')==OK
            h.setMaximize()
        else:
            for k,v in [('mip_max_nodes',nodes),('mip_rel_gap',0.),('mip_abs_gap',0.),
                        ('objective_target',float(goal)+1e-5)]:
                assert h.setOptionValue(k,v)==OK
        n=len(self.cost)
        assert h.addCols(n,self.cost,[0.]*n,self.upper,0,[],[],[])==OK
        assert h.addRows(len(self.top),self.bottom,self.top,len(self.elements),
                         self.starts,self.columns,self.elements)==OK
        if self.ints:
            assert h.changeColsIntegrality(len(self.ints),self.ints,[1]*len(self.ints))==OK
        out=h.run()
        if mode=='dual':assert out==OK and h.getModelStatus()==hp.HighsModelStatus.kOptimal
        return h


def counts(rows):
    return Counter(s for row in rows for a,b in zip(row,row[1:]) for i,j,s in edges(a,b))


def license(rows,occ):
    # Prices on singleton labels can be fixed to one piece.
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
                if occ[s]==1:
                    assigned[r].append([t,i,j,UNIT])
                    lp.add(terms,1)
                else:
                    k=lp.variable()
                    buckets[s].append((r,t,i,j,k))
                    lp.add(terms+[(k,-1)],0)
            previous=current
    for s in sorted(buckets):
        lp.add(((v[-1],1) for v in buckets[s]),1)
    h=lp.solve()
    values=h.getSolution().col_value
    for s in sorted(buckets):
        left=UNIT
        for r,t,i,j,k in buckets[s]:
            q=min(max(0,round(values[k]*UNIT)),left)
            if q:assigned[r].append([t,i,j,q])
            left-=q
    for x in assigned:x.sort()
    return assigned


def make_flow(rows,occ,lower,nodes):
    lp=Problem()
    table={s:lp.variable(obj=1,ub=1,binary=True) for s,v in sorted(occ.items()) if v>1}
    if not table:return set()
    for row in rows:
        last=None
        for t,(a,b) in enumerate(zip(row,row[1:])):
            on_left=defaultdict(list)
            on_right=defaultdict(list)
            for i,j,s in edges(a,b):
                k=lp.variable(int(occ[s]==1),ub=1)
                if s in table:lp.add([(k,1),(table[s],-1)],0)
                on_left[i].append((k,1))
                on_right[j].append((k,-1))
            if t==0:
                lp.add([q for sub in on_left.values() for q in sub],1,1)
            else:
                for i in sorted(last):
                    lp.add(last[i]+on_left[i],0,0)
            last=on_right
    h=lp.solve('integer',nodes,lower)
    v=h.getSolution()
    if not v.value_valid:return set()
    values=v.col_value
    return {s for s,i in table.items() if values[i]>.5}


def initial(rows,occ,selected=None):
    if selected is None:
        def price(t,i,j,s): return (10**5)//occ[s]
    else:
        def price(t,i,j,s): return 0 if s in selected else 1
    return [list(walk(row,price)[1]) for row in rows]


def tidy(rows,cuts,maxpasses):
    bag=Counter(s for r,c in zip(rows,cuts) for s in labels(r,c))
    for rep in range(maxpasses):
        changes=0
        for i in (range(len(rows)) if rep%2==0 else reversed(range(len(rows)))):
            row=rows[i]
            before=labels(row,cuts[i])
            bag.subtract(before)
            pay=lambda t,j,k,s:int(bag[s]==0)
            _,c=walk(row,pay)
            after=labels(row,c)
            def delta(v):return len({s for s in v if bag[s]==0})
            if delta(after)<delta(before):
                cuts[i]=list(c)
                bag.update(after)
                changes+=1
            else:bag.update(before)
        if not changes:break
    return cuts


def witness(rows,nodes=0):
    occ=counts(rows)
    wc=dict(input=dig(serialize(rows)),prices=license(rows,occ),cuts=tidy(rows,initial(rows,occ),6))
    c,u=bounds(rows,wc)
    if nodes and c['lower']<c['upper']:
        cand=make_flow(rows,occ,c['lower'],nodes)
        alternative=tidy(rows,initial(rows,occ,cand),6)
        other={s for r,p in zip(rows,alternative) for s in labels(r,p)}
        if len(other)<len(u):wc['cuts']=alternative
    return wc


def controls():
    cards=[]
    for j,rows in small_cases():
        cards.append(witness(rows,100))
    save(cards,'preuves/miniatures')
    trial={}
    for b in range(12):
        for arm in tables(b):
            intact,negative,held,paths=known(b,arm)
            for suffix,data,nodes in [('',intact,300),('-negative',negative,0)]:
                wr=witness(data,nodes)
                c,u=bounds(data,wr)
                trial[f'{b}-{arm}{suffix}']=wr
                print(b,arm,suffix,c['lower'],c['upper'],
                      evaluate(u,held,paths)['right'] if not suffix else '',flush=True)
    save(trial,'preuves/dictees')
    t,d,summary=verify_controls()
    print(summary)
    write(OUT/'miniatures.csv',t)
    write(OUT/'dictees.csv',d)
    (OUT/'portes.json').write_bytes(serialize(summary))


if __name__=='__main__':controls()
