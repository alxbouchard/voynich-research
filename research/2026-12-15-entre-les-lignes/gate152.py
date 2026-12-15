"""Unmask the sixteen positive and sixteen negative photographic controls."""
from sites152 import *

def check():
    with (HOME/'lecture.csv').open(encoding='utf8') as f:notes=list(csv.DictReader(f))
    q=read('targets')
    assert len(notes)==len(q)==len(set(r['id'] for r in q))==32
    counts=Counter()
    totals=Counter()
    review=[]
    for a,b in zip(notes,q):
        assert a['tag']==b['tag']
        assert a['gap'] in ['0','1','?']
        match=int(a['located']=='1' and a['gap']==b['expected'])
        group=b['direction']+'_'+b['expected']
        counts[group]+=match
        totals[group]+=1
        review.append({**a,**b,'match':match})
    assert len(totals)==4 and min(totals.values())==max(totals.values())==8
    save('review',review)
    good=sum(counts.values())>=27 and min(counts.values())>=6
    print('QA',sum(counts.values()),dict(counts),'pass',good)
    if not good:raise SystemExit('Review failed. Stop.')
if __name__=='__main__':check()
