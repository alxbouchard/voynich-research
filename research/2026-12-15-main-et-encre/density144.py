"""Photometric comparison only. Never compute a style score for T2."""
from pages144 import *
from statistics import mean,median
from random import Random
import sys

def fielddata(which):
    parts=defaultdict(list)
    for q in read(which+'_boxes'):
        if q['contrast']!='':
            parts[q['page']].append(q)
    return parts

def triples(rows,field='contrast',context=False):
    out=defaultdict(lambda:[[],[],[]])
    for t in rows:
        line=int(t['rank'])
        if line>30: continue
        key=(t['case'],t['prev'],t['following']) if context else (t['case'],)
        out[key][int(line>12)+int(line>18)].append(int(t[field]))
    return out

def compress(trios,context):
    grouped=defaultdict(list)
    for k,trio in trios.items():
        if min(map(len,trio))>=(1 if context else 2):
            grouped[k[0]].append(tuple(median(col) for col in trio))
    return {g:tuple(map(mean,zip(*v))) for g,v in sorted(grouped.items())}
def choose(grouped):
    if len(grouped)<6:return dict(classes=len(grouped),G='',M='',D='',diff='',boundary='short')
    a,b,c=map(mean,zip(*grouped.values()))
    x,y=abs(a-b),abs(c-b)
    label=('12' if x>y else '18') if abs(a-c)>=12 and abs(x-y)>=6 else 'none'
    return dict(classes=len(grouped),G=round(a,4),M=round(b,4),D=round(c,4),
                diff=round(a-c,4),boundary=label)
def calibrate():
    data=fielddata('cross')
    pages=[t['page'] for t in read('cross_pages') if int(t['lines'])>=30]
    assert len(pages)==35 and TARGET not in data
    rng=Random(144008)
    out=[]
    for p in pages:
        src=triples(data[p])
        for it in range(20):
            draw={}
            for k,(a,b,c) in src.items():
                values=a+b+c
                rng.shuffle(values)
                draw[k]=(values[:len(a)],values[len(a):len(a)+len(b)],values[len(a)+len(b):])
            for truth in ('none','12','18'):
                scale=3 if truth=='none' else 1 if truth=='12' else 2
                changed={k:[[w if j<scale else w/2 for w in group] for j,group in enumerate(v)]
                         for k,v in draw.items()}
                values=choose(compress(changed,False))
                out.append(dict(page=p,draw=it+1,truth=truth,**values))
    write('contrast_check',out)
    sums=[]
    for name in ['none','12','18']:
        q=[t for t in out if t['truth']==name and t['boundary']!='short']
        n=sum(t['boundary']==name for t in q)
        sums.append(dict(truth=name,total=len(pages)*20,usable=len(q),correct=n,
                         rate=round(n/len(q),6),passed=int(n>=.90*len(q) and len(q)>0)))
    write('contrast_total',sums)
    print(sums)

def observe():
    assert all(t['passed']=='1' for t in read('contrast_total')) and len(read('contrast_total'))==3
    assert len(read('auteurs'))==44 and all(t['contrast_cut']=='18' for t in read('auteurs'))
    assert len([t for t in read('cross_totals') if t['passed']=='0'])==4
    extract('target')
    sheets,meta_lines=meta()
    summary=[]
    details=[]
    series=[]
    linewise=[]
    for batch in ('cross','target'):
        for p,rows in fielddata(batch).items():
            if len(meta_lines[p])<30:continue
            key=dict(page=p,sheet=sheets[p][0])
            for field in (['contrast'] if batch=='cross' else ['contrast','light','dark']):
                for cf in [False,True]:
                    raw=triples(rows,field,cf)
                    d=compress(raw,cf)
                    desc=dict(**key,field=field,same_neighbors=int(cf))
                    values=choose(d)
                    if field!='contrast':values['boundary']=''
                    summary.append(dict(**desc,**values))
                    for char,vec in d.items():
                        group=[t for k,t in raw.items() if k[0]==char and min(map(len,t))>=(1 if cf else 2)]
                        ns=[sum(len(v[i]) for v in group) for i in range(3)]
                        details.append(dict(**desc,case=char,groups=len(group),n_G=ns[0],n_M=ns[1],n_D=ns[2],
                                            **{c:round(x,4) for c,x in zip('GMD',vec)}))
            if batch=='target':
                for k in range(1,len(meta_lines[p])+1,6):
                    r=[t for t in rows if k<=int(t['rank'])<=k+5]
                    for fld in ('contrast','light','dark'):
                        classes=defaultdict(list)
                        for t in r:classes[t['case']].append(int(t[fld]))
                        med=[median(v) for v in classes.values() if len(v)>=2]
                        series.append(dict(**key,field=fld,low=k,high=min(k+5,len(meta_lines[p])),
                                           n=len(r),classes=len(med),value=round(mean(med),4) if med else ''))
                for loc,(j,n,start) in meta_lines[p].items():
                    sub=[t for t in rows if int(t['rank'])==j]
                    vals=[int(t['contrast']) for t in sub]
                    y=[(int(t['y0'])+int(t['y1']))/2 for t in sub]
                    linewise.append(dict(**key,loc=loc,rank=j,line=n,start=int(start),
                                         boxes=len(vals),y=median(y) if y else '',median=median(vals) if y else ''))
    write('density',summary)
    write('by_sign',details)
    write('six_lines',series)
    write('line',linewise)
    print(*(r for r in summary if r['page']==TARGET),sep='\n')
if __name__=='__main__':
    {'calibrate':calibrate,'observe':observe}[sys.argv[1]]()
