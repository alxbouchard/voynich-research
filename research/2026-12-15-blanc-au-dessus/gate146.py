"""Compare locked visual judgement with the earlier geographical map."""
from sites146 import *
def review():
    key={r['loc']:int(r['end']) for r in read('lines')}
    with (HERE/'controls.csv').open(encoding='utf8') as f:ctrl=list(csv.DictReader(f))
    audit=[]
    for test,a in zip(read('checkpoints'),ctrl,strict=True):
        assert a['tag']==test['tag']
        dx=float(test['x'])-key[test['loc']]
        s=side(dx,0)
        ok=int(a['located']=='1' and s==int(a['read_side']))
        audit.append(dict(tag=a['tag'],word_id=test['word_id'],dx=dx,side=s,answer=a['read_side'],located=a['located'],agree=ok))
    assert len({a['tag'] for a in audit})==32
    assert Counter(a['side'] for a in audit)=={-1:16,1:16}
    return audit

def gate():
    audit=review()
    scores=Counter(r['side'] for r in audit if r['agree'])
    return sum(scores.values())>=29 and min(scores[-1],scores[1])>=14
if __name__=='__main__':
    rows=review()
    save('review',rows)
    print(Counter((r['side'],r['agree']) for r in rows))
    print([t for t in rows if not t['agree']])
    print('Review:',gate())
