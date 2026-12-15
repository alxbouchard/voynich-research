"""Development only: phase36 data are already exposed, never fresh validation."""
from pathlib import Path
import sys, json
from collections import defaultdict
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from model import observations, fit, witness, predict

old = ROOT.parent/'voynich_phase36'
summary = defaultdict(lambda: {'cases': 0, 'authorized': 0, 'success': 0,
                                'wrong_tokens': 0, 'wrong_pairs': 0})
records=[]
for case in json.loads((old/'data/CASES.json').read_text()):
    cid=case['case']
    inputs=old/'data/cases'/cid
    rows={s: observations([l.split() for l in (inputs/(s+'.txt')).read_text().splitlines()])
          for s in ['fit','witness','transfer']}
    m=fit(rows['fit']); a=witness(m,rows['witness']); pp=predict(a,rows['transfer'])
    truth=json.loads((old/'data/answers'/cid/'truth.json').read_text())
    clear=[l.split() for l in (old/'data/answers'/cid/'transfer.txt').read_text().splitlines()]
    active=truth['changed_special'] if case['family']=='changed_key' else truth['fit_special']
    inverse={v:k for k,v in active.items()}
    wrong_pairs=sum(t!=inverse[s] or case['family']=='prefix' for s,t in a['authorized_map'].items())
    emitted=[p for p in pp if p['normalized'] is not None]
    errors=sum(p['normalized']!=[truth['base_key'][c] for c in clear[int(p['id'].split(':')[0])][0]] for p in emitted)
    success=a['authorized'] and len(emitted)>=100 and len(emitted)*4>=len(pp) and not errors and not wrong_pairs
    r={**case,'authorized':a['authorized'],'success':success,'emitted':len(emitted),
       'wrong_tokens':errors,'wrong_pairs':wrong_pairs,'reason':a['reason']}
    records.append(r)
    s=summary[case['family']]; s['cases']+=1
    for k in ['authorized','success','wrong_tokens','wrong_pairs']: s[k]+=r[k]
output={'scope':'DEVELOPMENT_ONLY_ALREADY_EXPOSED','families':dict(summary),'cases':records}
(ROOT/'development/OLD_CASES.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(dict(summary),indent=2))
