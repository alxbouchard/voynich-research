"""Diagnostic after scoring. Never overwrite a primary call."""
from score131 import *
from boxes131 import iou
def contains(u,r):
    x,y,a,b=u
    j,k,p,q=r
    return j*2<=x+a<p*2 and k*2<=y+b<q*2
def check():
    ref,_=readref()
    calls={r['oid']:r for r in csv.DictReader((OUT/'cases.csv').open()) if r['subset']=='transfer' and r['pair']=='unmapped'}
    assert len(calls)==94
    results=[]
    for line in (OUT/'predictions.jsonl').read_text().splitlines():
        q=json.loads(line)
        if q['oid'] not in calls:continue
        info=calls[q['oid']]
        t=ref[info['page']]
        a,b=[x['box'] for x in q['pair']]
        e=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
        hit,score=match(e,t)
        reason='no_common_box'
        if hit and contains(a,hit[0]) and contains(b,hit[0]):
            reason='inside_one' if all(match(v,t)[1]<.55 for v in (a,b)) else 'inside_one_one_hit'
        else: hit=None
        missing=[v for v in (a,b) if not match(v,t)[0]]
        possible=sum(any(contains(v,r[0]) for r in t) for v in missing)
        results.append(dict(page=info['page'],oid=info['oid'],sheet=info['sheet'],diagnostic=reason,
                            unmapped=len(missing),centers_in_map=possible,
                            loc=hit[1] if hit else '',agreed=hit[2] if hit else '',
                            hull=' '.join(map(str,e)),best_iou=round(score,5)))
    iv.write_csv(OUT/'unmapped.csv',results)
    print(Counter(r['diagnostic'] for r in results),Counter((r['unmapped'],r['centers_in_map']) for r in results))
if __name__=='__main__':check()
