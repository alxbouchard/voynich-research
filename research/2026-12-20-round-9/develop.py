"""Choose a predeclared association score. Uses development titles only."""
import json
import runpy
import sys
from pathlib import Path
from fractions import Fraction
HERE = Path(__file__).resolve().parent
G,S,M,A = (runpy.run_path(str(HERE/(name+'.py'))) for name in ('generate','score','metrics','audit'))


def prefix(selected, layout, seed, sid, arm, version):
    masked = {slot: tuple(tuple(w[:2] if len(w)>=2 else '' for w in win) for win in values)
              for slot,values in selected.items()}
    # The 2-letter overlap may compare surface spelling on development sources only.
    # 1-character words excluded. Stress spelling is modelled by a suffix.
    order = [s for s,n in sorted(layout.items()) if any(a==2 for a,b in n)]
    G['rng'](seed,sid,'fold order',False).shuffle(order)
    result = []
    for sheet in order:
        rand=G['rng'](seed,sid,sheet,'coins')
        valid=[j for j,(n,_) in enumerate(layout[sheet]) if n==2]
        rand.shuffle(valid)
        for j in valid:
            i,k=rand.getrandbits(1),rand.getrandbits(1)
            a,b,x,y=(set(masked[sheet,j,t][side])-{''} for t,side in ((i,0),(1-i,0),(k,1),(1-k,1)))
            result.append(S['direction'](len(a&x)+len(b&y)-len(a&y)-len(b&x)))
    return result


def design(root, out):
    out.mkdir(parents=True, exist_ok=True)
    seed=G['DEV_SEED']
    docs, layout, panels=G['inputs']('development')
    rows=[]
    for doc in docs:
        sid=doc['source_id']
        parsed=G['read_paragraphs'](G['checked'](root/(sid+'.txt'),doc['sha256']))
        chosen=G['select'](parsed,layout,G['rng'](seed,sid,'slots'))
        for arm,material in G['conditions'](chosen,layout,panels,seed,sid):
            for version in G['VERSIONS']:
                data=G['variant'](material,seed,sid,version)
                folds,key=G['masked_folds'](data,layout,seed,sid,arm,version)
                result={'prefix':prefix(data,layout,seed,sid,arm,version)}
                for weight in ('joint','adjusted'):
                    test=S['section'](folds,weight,42)
                    alt=[A['audit_fold'](f,'count' if weight=='joint' else 'weighted') for f in folds]
                    assert all(test[u]==[d for x in alt for d in x[u]] for u in test)
                    result[weight]=test['choice']
                    result['literal']=test['literal']
                for method, preds in result.items():
                    z=M['evaluate'](preds,key)
                    rows.append(dict(source_id=sid,family=arm,version=version,method=method,**z))
    assert len(rows)==384
    M['table'](out/'per_title.csv',rows)
    summary={}
    for weight in ('joint','adjusted','literal','prefix'):
        rates={arm:M['mean'](r['score'] for r in rows if r['family']==arm and r['method']==weight)
               for arm in G['ARMS']}
        rivals=[rates[t] for t in G['ARMS'][1:-1]]
        rates['margin']=rates['source']-max(rivals)
        summary[weight]=rates
    choice='adjusted' if summary['adjusted']['margin']>summary['joint']['margin'] else 'joint'
    reported={method:{arm:str(value) for arm,value in d.items()} for method,d in summary.items()}
    result={'primary':choice,'exact':reported,'development_seed':seed}
    (out/'choice.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    for method,rates in summary.items():
        print(method,', '.join(f'{k} {float(v):.5f}' for k,v in rates.items()))
    print('Choice',choice)


if __name__=='__main__':
    design(Path(sys.argv[1]),Path(sys.argv[2]))
