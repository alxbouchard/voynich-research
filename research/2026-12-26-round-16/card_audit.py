"""After unmasking. Optional local comparison with the frozen public pilot.
No code from other repositories. First pass only, medians in native card pixels.
"""
import csv, hashlib, json, math, statistics, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUR="43c21d50f6781242c78679dd58b21428c5061f947fa1d0a668700e3f51135fe5"
THEIR="520b9856ce764c2bf4a1690ebd6a07a79e1cddbd187ff96dbbe62f15a395f0e5"
def xy(s):
    if s in ('NA','-'):return None
    point=tuple(int(v) for v in s.split(','))
    assert len(point)==2 and min(point)>=0 and max(point)<=200
    return point

def compare(files):
    for here,digest in zip(files,[OUR,THEIR],strict=True):
        if hashlib.sha256(here.read_bytes()).hexdigest()!=digest:
            raise ValueError("different annotation file")
    with files[0].open(encoding='utf8',newline='') as fd:
        a={int(r['card']):r for r in csv.DictReader(fd)}
    b={}
    for row in files[1].read_text(encoding='utf8').splitlines():
        n,quality,*z=row.split()
        b[int(n)]=[xy(v) for v in (z+['-']*3)[:3]]+[list(map(xy,z[3:]))]
    assert sorted(a)==sorted(b)==list(range(1,52))
    def summary(lst):
        return dict(n=len(lst),median=round(statistics.median(lst),2) if lst else None,
                    within5=sum(t<=5 for t in lst),within10=sum(t<=10 for t in lst))
    output={}
    for mode in ['all_available','our_A_B']:
        values={k:[] for k in ('shoulder','hand','mark','projected_length_difference',
                               'traced_both_endpoints_max_error')}
        count=0
        for n,u in a.items():
            if mode=='our_A_B' and u['quality'] not in ['A','B']:continue
            count+=1
            v=b[n]
            p=[xy(u[k]) for k in ('shoulder','hand','mark')]
            for j,k in enumerate(('shoulder','hand','mark')):
                if p[j] and v[j]:values[k].append(math.dist(p[j],v[j]))
            if all(p[:2]+v[:2]):
                values['projected_length_difference'].append(abs(math.dist(*p[:2])-math.dist(*v[:2])))
            if len(v[-1])>=2 and u['vertices']!='NA' and '|' not in u['vertices']:
                g=[xy(z) for z in u['vertices'].split()]
                assert len(g)>=2
                err=min(max(math.dist(h[0],v[-1][0]),math.dist(h[-1],v[-1][-1])) for h in (g,g[::-1]))
                values['traced_both_endpoints_max_error'].append(err)
        output[mode]=dict(cards=count,**{k:summary(v) for k,v in values.items()})
    return output

if __name__=='__main__':
    metrics=compare([HERE/'R16-releve-51.csv',Path(sys.argv[1])])
    print(json.dumps(metrics,indent=2))
