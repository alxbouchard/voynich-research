"""Positive controls and false alarms. No manuscript input in this file."""
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import os, re, subprocess, zipfile, io
from shapes144 import *

SHA='1e02bea023613c2b11c9492f6f34caf975420455934f3527d270cee9a1f03b64'
def parse(archive,subset,total,n):
    data=archive.read('pendigits-orig.'+subset+'.Z')
    raw=subprocess.run(['gzip','-cd'],input=data,check=True,stdout=subprocess.PIPE).stdout.decode('ascii')
    group=defaultdict(lambda:defaultdict(list))
    ids=set()
    counts=Counter()
    for part in raw.split('.SEGMENT DIGIT')[1:]:
        header,meta,body=part.split('\n',2)
        digit=header.split('"')[1]
        tag,d,w,i=meta.split()
        w,i=int(w),int(i)
        assert tag=='.COMMENT' and d==digit and 1<=w<=n and 1<=i<=250 and (w,i) not in ids
        ids.add((w,i))
        lines=[]
        for stroke in body.split('.PEN_DOWN')[1:]:
            coords=stroke.split('.PEN_UP')[0]
            line=np.array([list(map(int,v.split())) for v in coords.splitlines() if v.strip()],np.float64)
            assert line.ndim==2 and line.shape[1]==2
            lines.append(line)
        group[w][d].append((i,lines))
        counts[w]+=1
    assert len(ids)==total and len(group)==n and min(counts.values())>=247
    for w,g in group.items():
        assert len(g)==10 and min(map(len,g.values()))>=23
        for rows in g.values(): rows.sort(key=lambda pair:pair[0])
    return group

def stamp(segments):
    allp=np.concatenate(segments)
    lo=allp.min(axis=0)
    span=allp.max(axis=0)-lo
    scale=43./max(span.max(),1.)
    base=np.zeros((52,52),np.uint8)
    for s in segments:
        q=np.rint((s-lo)*scale+4).astype(np.int32)
        q[:,1]=51-q[:,1]
        cv2.polylines(base,[q],False,180,4,lineType=cv2.LINE_AA)
        for pt in (q[0],q[-1]):cv2.circle(base,tuple(pt),2,180,-1,cv2.LINE_AA)
    yy,xx=np.nonzero(base)
    return base[yy.min():yy.max()+1,xx.min():xx.max()+1]

def experiment(q,part):
    # Each contributor has 8 enrollment samples and five fresh triples per digit.
    known={}
    blocks={}
    check=[]
    for w,letters in sorted(q.items()):
        ref=defaultdict(list)
        groups=[defaultdict(list) for i in range(5)]
        same=[]
        for key,data in sorted(letters.items()):
            for j,(number,paths) in enumerate(data[:23]):
                a=stamp(paths)
                dark=222-a
                pale=222-(a//2)
                u,v=shape(dark),shape(pale)
                if u is None or v is None: continue
                if j<8:ref[key].append(u)
                else:
                    k=(j-8)//3
                    groups[k][key].append(u if k<3 else v)
                    same.append((k,contrast(dark),contrast(pale),float(np.linalg.norm(u-v))))
        known[w]=reference([ref])
        def join(*idx):
            return {k:sum((groups[i][k] for i in idx),[]) for k in letters}
        blocks[w]=[join(0,1),join(2),join(3,4)]
        cnt=[sum(map(len,b.values())) for b in blocks[w]]
        assert all(u>=v+12 for k,u,v,res in same)
        # Compare the two possible density boundaries with a known change after group 3.
        means=np.array([np.mean([u if k<3 else v for k,u,v,res in same if k==i]) for i in range(5)])
        point=min((float(np.sum((means[:s]-means[:s].mean())**2)
                         +np.sum((means[s:]-means[s:].mean())**2)),s) for s in [2,3])[1]
        assert point==3
        check.append(dict(file=part,writer=w,original=sum(map(len,letters.values())),
                      reference=sum(map(len,ref.values())),g=cnt[0],m=cnt[1],d=cnt[2],
                      max_photometric_change=round(max(r for _,_,_,r in same),6),
                      true_cut=18,contrast_cut=point*6))
    records=[]
    for a,b in permutations(sorted(q),2):
        ax=axis(known[a],known[b])
        ga,ma,da=(projected(t,ax) for t in blocks[a])
        gb,mb,db=(projected(t,ax) for t in blocks[b])
        for true,samples in [('12',(ga,mb,db)),('18',(ga,ma,db)),('same_a',(ga,ma,da)),('same_b',(gb,mb,db))]:
            result=judge(*samples)
            hit=int(result['forward']==true if true.isdigit() else not result['alert'] and result['classes']>=6)
            records.append(dict(file=part,first=a,second=b,condition=true,**result,hit=hit))
    return records,check

def totals(rows):
    for part in ('tra','tes'):
        for name in ('12','18','same'):
            a=[t for t in rows if t['file']==part and t['condition'].startswith(name)]
            passed=sum(t['hit'] for t in a)
            bound=.85 if name!='same' else .90
            yield dict(file=part,condition=name,n=len(a),correct=passed,
                       abstain=sum(t['forward']=='none' and t['reverse']=='none' for t in a),
                       wrong_direction=sum(t['reverse'].isdigit() for t in a),
                       short=sum(t['forward']=='short' for t in a),
                       accuracy=round(passed/len(a),6),required=bound,passed=int(passed>=len(a)*bound))
def main():
    invariance()
    details=[]
    checks=[]
    with zipfile.ZipFile(io.BytesIO(checked(Path(os.environ['PENDIGITS']),SHA))) as archive:
        for k,N,n in [('tra',7494,30),('tes',3498,14)]:
            d,c=experiment(parse(archive,k,N,n),k)
            details.extend(d)
            checks.extend(c)
    write('calibration',details)
    write('auteurs',checks)
    result=list(totals(details))
    write('chiffres',result)
    print(*result,sep='\n')
if __name__=='__main__':main()
