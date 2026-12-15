"""Verify all input-to-image relations, certificates, short conflicts and held fits."""
from check153 import *
from time import monotonic

def audit():
    rows=read('ceilings')
    preds=read('predictions')
    assert len(rows)==len(preds)==len(MODES)
    checked_results=[]
    for mode,r,p in zip(MODES,rows,preds,strict=True):
        tic=monotonic()
        for name,value in metadata(mode).items():assert r[name]==p[name]==value
        labels,blocks=prepare(mode,ROWS)
        actual=create(labels,blocks,mode[1],ROWS)
        b=verify_independent(labels,blocks,mode[1],actual)
        core=tuple(int(j)-1 for j in r['contradiction'].split())
        assert core and alternate_max(smaller(b,core))==len(core)-1
        w=dict(pair.split('=') for pair in r['example_table'].split())
        result=successes(labels,blocks,mode[1],w)
        assert result=={int(i)-1 for i in r['example_ranks'].split()}
        assert len(result)==int(r['capacity'])
        # Any explanation of n+1 or more also covers a subset of n+1 ranks.
        # Check this upper bound by exact elimination, with no call to the clique routine.
        allowed=alternate_max(b)
        assert allowed==int(r['capacity'])
        train=alternate_max(smaller(b,OTHER))
        assert int(p['possible'])==0 and train<8
        checked_results.append(dict(**metadata(mode),all_ten=allowed,training_eight=train,
            conflict_capacity=len(core)-1,verified_output=len(result),checked_partial_maps=sum(map(len,b.values()))))
        print(mode,allowed,train,round(monotonic()-tic,2),flush=True)
    write('verification',checked_results)
if __name__=='__main__':audit()
