"""Execute disjoint work and validation banks on the masked layout only."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from collections import Counter
from math import sqrt
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import layout as l
import compare as c
import books


def rebuild(row):
    if not int(row['support']):
        return None
    cells={}
    joint={}
    for ed in l.ED:
        for tag in l.LISTS:
            stem=ed+tag[0].upper()
            for q in c.ORDER:
                key=stem+q
                cell={name:int(row[key+'_'+name]) for name in
                      ('n','w','loss','ties','same','min_eval','min_refit')}
                cell['net']=cell['w']-cell['loss']
                l.require(cell['n']==cell['w']+cell['loss']+cell['ties'] and
                          0<=cell['same']<=cell['ties'],'trial arithmetic')
                cells[ed,tag,q]=cell
            joint[ed,tag]=dict(score=c.pair_mean(cells[ed,tag,'M'],cells[ed,tag,'T']),
                               ext=int(row[stem+'_ext']),total=int(row[stem+'_total']))
    return cells,joint


def tabulate(rows,split):
    by={a:[] for a in books.ARMS}
    for r in rows:
        arm=r['arm']
        l.require(r['split']==split and int(r['trial'])==len(by[arm]) and
                  int(r['seed'])==books.seed(split,arm,len(by[arm])),'split or seed')
        by[arm].append(rebuild(r))
    l.require(all(len(v)==books.COUNT[split] for v in by.values()),'trial count')
    return by


def choose_cut(work):
    grid=[]
    for cut in c.GRID:
        counts={a:sum(c.verdict(x,cut)['called'] for x in trials) for a,trials in work.items()}
        grid.append(dict(cut=cut,comparators_max=max(counts[a] for a in books.NEGATIVE),**counts))
    admissible=[r['cut'] for r in grid if r['comparators_max']<=8]
    return dict(selected=admissible[0] if admissible else c.GRID[-1],
                qualified=bool(admissible),grid=grid)


def wilson(k,n):
    z=1.959963984540054
    p=k/n
    half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [round((p+z*z/(2*n)+sg*half)/(1+z*z/n),6) for sg in (-1,1)]


def summarize(split,bank,cut):
    info={}
    for arm,trials in bank.items():
        checks=[c.verdict(x,cut) for x in trials]
        totals={k:sum(d[k] for d in checks) for k in checks[0]}
        k=totals['called']
        totals['interval95']=wilson(k,len(trials))
        totals['n']=len(trials)
        totals['stages']={}
        for step in ('support','direction','robust','blocks','score'):
            checks=[v for v in checks if v[step]]
            totals['stages'][step]=len(checks)
        totals['primary_only']=sum(bool(x) and all(x[0][ed,'L',q]['net']>0 for ed in l.ED for q in l.QQ)
                                   and all(x[1][ed,'L']['score']>=Fraction(cut,1000) for ed in l.ED)
                                   for x in trials)
        totals['p50_mean']={}
        for tag in l.LISTS:
            vals=sorted(float(min(x[1][ed,tag]['score'] for ed in l.ED)) for x in trials if x)
            totals['p50_mean'][tag]=round((vals[len(vals)//2]+vals[(len(vals)-1)//2])/2,6) if vals else None
        info[arm]=totals
    decision=None
    if split=='fresh':
        decision={a: (info[a]['called']>=800 if a=='strong' else info[a]['called']<=50)
                  for a in ('strong',)+books.NEGATIVE}
    return dict(split=split,threshold_per_mille=cut,results=info,required=decision,
                passed=all(decision.values()) if decision else None)


def batch(args):
    split,arm,start,end=args
    global FRAME
    if FRAME is None:
        FRAME=books.Frame(*l.from_csv())
    return [books.trial_row(FRAME,split,arm,i) for i in range(start,end)]


FRAME=None


def one_split(split,out,workers):
    if split=='fresh':
        work=l.read_csv(out/'work.csv')
        table=choose_cut(tabulate(work,'work'))
        l.require(table==l.read_json(out/'cut.json'),'selection differs')
    out.mkdir(exist_ok=True,parents=True)
    dest=out/(split+'.csv')
    l.require(not dest.exists(),'use a fresh output directory')
    chunks=[(split,a,i,min(i+25,books.COUNT[split])) for a in books.ARMS
            for i in range(0,books.COUNT[split],25)]
    def stream(pieces):
        last=None
        for piece in pieces:
            if piece[0]['arm']!=last:
                last=piece[0]['arm']
                print(split,last,flush=True)
            yield from piece
    if workers==1:
        l.save_csv(dest,stream(map(batch,chunks)))
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            l.save_csv(dest,stream(ex.map(batch,chunks)))
    grid=tabulate(l.read_csv(dest),split)
    if split=='work':
        table=choose_cut(grid)
        l.save_json(out/'cut.json',table)
    summary=summarize(split,grid,table['selected'])
    l.save_json(out/(split+'.json'),summary)
    print('threshold per mille',table['selected'],'passed',summary['passed'])
    print('calls',{a:s['called'] for a,s in summary['results'].items()})


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('split',choices=['work','fresh'])
    ap.add_argument('out',type=Path)
    ap.add_argument('--workers',type=int,default=1)
    args=ap.parse_args()
    l.require(1<=args.workers<=8,'worker count')
    one_split(args.split,args.out,args.workers)
