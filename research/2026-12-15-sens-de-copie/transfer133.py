"""Assess the direct implant on each edition's geometry. No tuning on the text."""
from score133 import *
from itertools import groupby
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import csv, zipfile, unicodedata, io
from statistics import median

def humans():
    data={k:(HOME/k).read_bytes() for k in PINS["sha256"]}
    for k,b in data.items():
        assert sha(b)==PINS["sha256"][k]
    label={d["text"]+".txt":d["group"] for d in csv.DictReader(io.StringIO(
          data["metadata.csv"].decode())) if d["text"].startswith("Gibberish")}
    results=[]
    missing=set(label)
    for subset in ("gibberish_transcriptions","meaningful"):
        z=zipfile.ZipFile(io.BytesIO(data[subset+".zip"]))
        names=sorted(p for p in z.namelist() if p.endswith(".txt") and p!="meaningful_sources.txt")
        actual=subset=="gibberish_transcriptions"
        assert len(names)==(38 if actual else 71)
        for p in names:
            if actual:
                missing.discard(p)
                if label[p]=="Experimenter":
                    continue
            lines=unicodedata.normalize("NFC",z.read(p).decode("utf-8-sig").lower()).splitlines()
            doc=[line.split() for line in lines if line.strip()]
            seq=sum(doc,[])[:200] if actual else [w for x in doc[:201] for w in x][:200]
            orig=[]
            remaining=len(seq)
            for line in doc:
                if not remaining: break
                orig.append(Row(tuple(line[:remaining])))
                remaining-=len(orig[-1].words)
            nine=[Row(tuple(seq[i:i+9])) for i in range(0,len(seq),9)]
            for layout,rows in [("original",orig),("nine",nine)]:
                r=page(rows)
                results.append(dict(document=p,group=label[p] if actual else "texts",
                     panel="invented" if actual else "texts",layout=layout,words=len(seq),lines=len(rows),
                     tests=r[0],excluded=r[-1],D=round(delta(r),8),
                     rate=round(1000*delta(r)/r[0],7) if r[0] else ""))
    assert len(missing)==7
    iv.write_csv(OUT/"humans.csv",results)
    ans={}
    for layout in ("original","nine"):
        for panel in ("invented","texts"):
            rs=[r for r in results if r["layout"]==layout and r["panel"]==panel]
            ok=[r for r in rs if r["tests"]]
            n=sum(r["tests"] for r in rs)
            ans[f"{layout}-{panel}"]=dict(docs=len(rs),usable=len(ok),tests=n,words=sum(r['words'] for r in rs),
                      positive=sum(r["D"]>0 for r in ok),zero=sum(r["D"]==0 for r in ok),
                      negative=sum(r["D"]<0 for r in ok),median=median(r["rate"] for r in ok),
                      rate=round(1000*fsum(r["D"] for r in ok)/n,6))
    iv.dump(OUT/"samples.json",dict(missing=sorted(missing),summary=ans))
    print(ans,flush=True)
def books(tr):
    lines=iv.read_ivt(tr+'-char')[0]
    return [(k,[Row(l.words,l.breaks) for l in g]) for k,g in
            groupby(lines,key=lambda x:(x.group,x.sheet,x.page,x.hand))]
def redraw(lines,seed):
    rng=random.Random(seed)
    cells=defaultdict(list)
    out=[list(x.words) for x in lines]
    for i,seq in enumerate(out):
        for j,t in enumerate(seq):
            if t:
                cells[0 if j==0 else (2 if j==len(seq)-1 else 1)].append((i,j))
    for positions in cells.values():
        pile=[out[i][j] for i,j in positions]
        rng.shuffle(pile)
        for i,j in positions:
            out[i][j]=pile.pop()
    return [Row(tuple(s),r.breaks) for s,r in zip(out,lines)]
def join(values):
    return {k:total(x) for k,x in values.items()}
def real(tr):
    rows=[]
    drops=[]
    results=[]
    vals=defaultdict(lambda:defaultdict(list))
    for (group,sheet,face,hand),lines in books(tr):
        x=page(lines)
        vals[group][sheet].append(x)
        rows.append(dict(tr=tr,group=group,sheet=sheet,page=face,hand=hand,lines=len(lines),
            words=sum(sum(bool(t) for t in l.words) for l in lines),tests=x[0],skips=x[-1],
            above=round(x[1],7),above_control=round(x[2],7),below=round(x[3],7),below_control=round(x[4],7),
            D=round(delta(x),7)))
    a,b=[join(vals[g]) for g in "AB"]
    for group,dat in zip("AB",(a,b)):
        results.append(dict(tr=tr,group=group,**summary(dat)))
    for sheet in sorted(a.keys()|b.keys()):
        aa,bb=[summary({k:v for k,v in d.items() if k!=sheet})["net1000"] for d in (a,b)]
        drops.append(dict(tr=tr,omit=sheet,A=aa,B=bb,BminusA=round(bb-aa,8)))
    return rows,drops,results
def simulated(task):
    tr,seed=task
    vals=defaultdict(lambda:defaultdict(list))
    changes=Counter()
    for i,((group,sheet,face,hand),lines) in enumerate(books(tr)):
        rng=seed*1000+i
        mix=redraw(lines,rng)
        vals[group,"shuffled"][sheet].append(page(mix))
        for label,base in [("shuffled_added",mix),("as_written_added",lines)]:
            out,edits=implant(base,1000000000+rng,"adjacent")
            changes[group,label]+=edits
            vals[group,label][sheet].append(page(out))
    return [dict(tr=tr,group=group,arm=arm,seed=seed,edits=changes[group,arm],**summary(join(data)))
            for (group,arm),data in vals.items()]
def execute():
    humans()
    gates=json.loads((OUT/"gates.json").read_text())
    assert gates["injection"] and not gates["timm"]
    with ProcessPoolExecutor(max_workers=3) as pool:
        tests=[r for part in pool.map(simulated,[(tr,s) for s in range(133101,133151)
                                                   for tr in ("IT","ZL")]) for r in part]
    iv.write_csv(OUT/"geometry.csv",tests)
    pages,drops,obs=[sum(data,[]) for data in zip(real("IT"),real("ZL"))]
    iv.write_csv(OUT/"pages.csv",pages)
    iv.write_csv(OUT/"drops.csv",drops)
    iv.write_csv(OUT/"observed.csv",obs)
    out=[]
    for row in obs:
        tr,group=row['tr'],row['group']
        for label in ("shuffled","shuffled_added","as_written_added"):
            group_rows=[z for z in tests if (z["tr"],z["group"],z["arm"])==(tr,group,label)]
            rates=[z["net1000"] for z in group_rows]
            assert len(rates)==50
            out.append(dict(tr=tr,group=group,arm=label,detections=sum(z["detect"] for z in group_rows),
                reverse=sum(z["reverse"] for z in group_rows),
                min_edits=min(z["edits"] for z in group_rows),max_edits=max(z["edits"] for z in group_rows),
                net1000_min=min(rates),net1000_median=median(rates),net1000_max=max(rates),
                le_observed=sum(r<=row["net1000"] for r in rates)))
    iv.write_csv(OUT/"sensitivity.csv",out)
    print(obs)
if __name__=="__main__":
    execute()
