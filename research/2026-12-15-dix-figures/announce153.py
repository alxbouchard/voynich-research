"""Seal the conditional predictions before solving the full systems."""
from relations153 import *

def gate():
    checks=read('calculation_checks')
    assert len(checks)==2 and all((r['forced_when_unique'],r['forced_when_ambiguous'],r['exhaustive_toys'])==('4','0','80') for r in checks)
    runs=[r for r in read('simulations') if r['case']=='embedded']
    assert len(runs)==4 and all(r['ten']==r['n']=='100' for r in runs)

def announcements():
    gate()
    predictions=[]
    for mode in MODES:
        labels,blocks=prepare(mode,OTHER)
        assert set(blocks)==set(OTHER)
        rows=create(labels,blocks,mode[1],OTHER)
        first,got=predict(labels,Graph(rows))
        item=dict(**metadata(mode),possible=int(first is not None),n_forced=len(got))
        for rank in HOLD:
            for side in (0,1):item['rank%d_%s'%(rank+1,['top','bottom'][side])]=got.get((rank,side),'')
        item['example_on_eight']=print_key(first) if first else ''
        predictions.append(item)
    return predictions
if __name__=='__main__':
    results=announcements()
    write('predictions',results)
    print('number',Counter((r['model'],r['possible'],r['n_forced']) for r in results))
