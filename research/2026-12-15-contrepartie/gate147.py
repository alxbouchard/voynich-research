"""Audit locked observations before any label comparisons."""
from sites147 import *
def review():
    lines={r['loc']:int(r['end']) for r in previous('lines')}
    with (HERE/'controls.csv').open(encoding='utf8') as f:ctrl=list(csv.DictReader(f))
    audit=[]
    for test,a in zip(read('checkpoints'),ctrl,strict=True):
        assert a['tag']==test['tag']
        dx=int(test['x'])-lines[test['word_id'].rsplit('.w',1)[0]]
        s=side(dx,0)
        ok=int(a['located']=='1' and s==int(a['read_side']))
        strict=int(ok and a['tag'] not in ('g02','g22'))
        audit.append(dict(tag=a['tag'],word_id=test['word_id'],dx=dx,side=s,answer=a['read_side'],
                          located=a['located'],agree=ok,discount_two=strict))
    assert len({a['tag'] for a in audit})==24
    assert Counter(a['side'] for a in audit)=={-1:12,1:12}
    return audit

def gate():
    audit=review()
    scores=Counter(r['side'] for r in audit if r['agree'])
    return sum(scores.values())>=21 and min(scores[-1],scores[1])>=10
if __name__=='__main__':
    rows=review()
    save('review',rows)
    print(Counter((r['side'],r['agree']) for r in rows))
    print([t for t in rows if not t['agree']])
    print('Review:',gate())
