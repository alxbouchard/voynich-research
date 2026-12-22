"""Run only the committed non-manuscript tests. Records are independent of file paths."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import io
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
import tempfile
import time
from reader import Row,measure,passed,interval,TOL

HERE=Path(__file__).resolve().parent
FAMILIES="R_direct R_varied R_distant P_explicit P_lexical N_copy N_formulas N_position N_palette N_uses M_palette M_twin".split()
METRICS="C U B L S G min_delete moved lost".split()
POS={0,1,3}
NEG=set(range(5,10))
def check(b,msg):
    if not b:
        raise ValueError(msg)

def js(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf8')
def save(p,rows):
    with p.open('w',encoding='utf8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def logical(s):
    return {k:float(s[k]) for k in METRICS}
def read_scores(p):
    with p.open(encoding='utf8') as h:
        return list(csv.DictReader(h))

def build(path):
    args=["c++","-std=c++17","-O3","-ffp-contract=off",str(HERE/"engine.cpp"),"-o",str(path)]
    subprocess.run(args,check=True)
    subprocess.run([str(path),"verify"],check=True)
def collect(engine,mode,f,num):
    arg=[str(engine),mode,str(f),str(num)]
    return list(csv.DictReader(io.StringIO(subprocess.check_output(arg,text=True))))

def audit(engine,f,book,split,ref):
    raw=collect(engine,"audit-dev" if split=="development" else "audit-test",f,book)
    row=[];pairs=[]
    for rep in range(-1,16):
        data=[x for x in raw if int(x["rep"])==rep]
        assert len(data)==42
        pair=[]
        for ix in range(0,len(data),2):
            a,b=data[ix:ix+2]
            assert int(a["side"])==0 and int(b["side"])==1 and a["row"]==b["row"]
            words=tuple(tuple(t['words'].split()) for t in (a,b))
            widths=tuple(tuple(map(int,t["widths"].split())) for t in (a,b))
            if rep==-1:
                row.append(Row(int(a["block"]),int(a["sheet"]),float(a["weight"]),int(a["answer"]),words,
                               (int(a["position"]),int(b["position"])),widths))
            else:
                origin=row[ix//2]
                assert origin.widths==widths
                for s,t in zip(origin.pages,words):
                    assert all(s[j]==t[j] for j in range(64) if j%8 in (0,7))
                pair.append(words)
        if rep>=0:
            pairs.append(pair)
    calc,_=measure(row,pairs,42)
    peak=max(abs(calc[k]-ref[k]) for k in METRICS)
    check(peak<TOL,f"Python mismatch {f}/{book} {calc} {ref}")
    return dict(family=FAMILIES[f],book=book,metrics=len(METRICS),within_tolerance=True)

def validate_rows(rows,split):
    n=200 if split=="development" else 1000
    check(len(rows)==12*n,"book count")
    for i,r in enumerate(rows):
        f,k=divmod(i,n)
        seed=(130100000 if n==200 else 130900000)+10000*(0 if f==11 else f)+k
        check((r["family"],int(r["book"]),int(r["seed"]))==(FAMILIES[f],k,seed),"record")
        d=logical(r)
        check(all(math.isfinite(v) and -1<=v<=1 for v in d.values()),"range")
        check(abs(d["G"]-d["C"]+max(.5,d["U"],d["L"],d["S"]))<TOL,"gain")
        if f==2:check(d["U"]==d["B"]==d["C"]==.5,"same bigrams")
        if f==11:check(logical(rows[k])==d,"mechanical twin")

def calibrate(rows):
    validate_rows(rows,'development')
    q={}
    for f in sorted(NEG):
        gain=sorted(float(x["G"]) for x in rows if x['family']==FAMILIES[f])
        q[FAMILIES[f]]=gain[194]
    return dict(rank=195,total=200,centiles=q,strict_threshold=max(q.values()),minimum_gain=.10,
                minimum_ordered=.70,minimum_postdelete_gain_exclusive=0,seed_root=130100000)

def report(rows,t):
    result=[]
    for f,name in enumerate(FAMILIES):
        data=[logical(x) for x in rows if x['family']==name]
        k=sum(passed(x,t) for x in data)
        n=len(data); ci=interval(k,n)
        role="positive" if f in POS else "negative" if f in NEG else "diagnostic"
        verdict="descriptive"
        if role=="positive":verdict="pass" if k/n>=.8 and ci['lower95_one']>=.8 else "fail"
        if role=="negative":verdict="pass" if k/n<=.05 and ci['upper95_one']<=.05 else "fail"
        result.append(dict(family=name,role=role,detected=k,lots=n,rate=k/n,**ci,
                           **{m:round(mean(x[m] for x in data),9) for m in METRICS},
                           meet_C=sum(x["C"]>=.70-TOL for x in data),
                           meet_G=sum(x["G"]>=.10-TOL and x["G"]>t+TOL for x in data),
                           meet_delete=sum(x["min_delete"]>TOL for x in data),
                           verdict=verdict))
    return result

def run(out,split,jobs):
    start=time.monotonic();out.mkdir(exist_ok=True,parents=True)
    n=200 if split=="development" else 1000
    if split=='reserved':
        q=json.loads((out/'threshold.json').read_text())
        check(q==calibrate(read_scores(out/'development.csv')),"threshold changed")
        if (HERE/'results'/'threshold.json').exists():
            check(q==json.loads((HERE/'results'/'threshold.json').read_text()),'frozen threshold mismatch')
    with tempfile.TemporaryDirectory() as folder:
        engine=Path(folder)/'engine'
        build(engine)
        with ThreadPoolExecutor(max_workers=jobs) as executor:
            table=list(executor.map(lambda i:collect(engine,split,i,n),range(12)))
        rows=sum(table,[])
        validate_rows(rows,split)
        cross=[audit(engine,f,n-1,split,logical(table[f][-1])) for f in range(12)]
    if split=='development':
        q=calibrate(rows)
        js(out/'threshold.json',q)
    save(out/(split+'.csv'),rows)
    save(out/(split+'_audit.csv'),cross)
    results=report(rows,q["strict_threshold"])
    save(out/(split+'_summary.csv'),results)
    print('split, threshold, sec',split,q["strict_threshold"],round(time.monotonic()-start,1))
    for it in results:print(it['family'],it['detected'],it['lots'],it['verdict'])
    print('Independent implementation rechecks',len(cross))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('split',choices=['development','reserved'])
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--jobs',type=int,default=3,choices=range(1,9))
    a=p.parse_args()
    run(a.out,a.split,a.jobs)
