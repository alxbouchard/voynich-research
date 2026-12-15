"""Score the two immutable records of the masked visual comparison."""
from panel130 import *
def main():
    info=json.loads((HERE/'lectures130.json').read_text())
    rows=list(csv.DictReader((OUT/'panel.csv').read_text().splitlines()))
    assert len(rows)==45
    calls=[]
    for j in (1,2):
        s=''.join(info['reader'+str(j)])
        assert len(s)==len(rows) and set(s)<=set('RZC?')
        assert set(int(r['id'+str(j)]) for r in rows)==set(range(1,46))
        calls.append(s)
    results=[]
    for r in rows:
        a,b=[s[int(r['id'+str(j)])-1] for j,s in enumerate(calls,1)]
        group=r['task']+('/'+r['center'] if r['task']=='reference' else '')
        ref={'s':'Z','r':'R'}[r['center']]
        results.append(dict(group=group,loc=r['loc'],first=r['id1'],second=r['id2'],convention=ref,
                            a=a,b=b,correct1=int(a==ref),correct2=int(b==ref),agree=int(a==b)))
    put('calls.csv',results)
    score=[]
    for group,k in [('reference/r',15),('reference/s',15),('wheel',5),('transfer',2),('target',None)]:
        rr=[r for r in results if r['group']==group]
        n1,n2,agree=[sum(r[p] for r in rr) for p in ('correct1','correct2','agree')]
        score.append(dict(group=group,n=len(rr),needed=k,correct1=n1,correct2=n2,agreement=agree,
                          pass_both=int(min(n1,n2)>=k) if k else ''))
    ok=all(a['pass_both'] for a in score[:-1])
    rr=next(r for r in results if r['group']=='target')
    support='abstain'
    if ok and rr['a']==rr['b'] and rr['a'] in 'RZ':
        support=rr['a']
    put('graphic.csv',score)
    out=dict(screen=ok,graphic_decision=support,target=[rr['a'],rr['b']],
             agreement=sum(r['agree'] for r in results),n=len(results))
    print(out)
    (OUT/'visual.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
