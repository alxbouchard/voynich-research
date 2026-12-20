"""After opening, reproduce every anonymous input and audit every prediction.

The book construction is shared. The second implementation of the decision rule
in audit.py was written from the protocol before outcomes were released.
Requires only the 80 validation titles. No Voynich transcriptions.
"""
import sys
from pathlib import Path
from collections import Counter
import csv
import json
import runpy
import statistics
import hashlib
HERE=Path(__file__).resolve().parent
G,A,K,D=(runpy.run_path(str(HERE/n)) for n in ('generate.py','audit.py','keeper.py','decide.py'))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def audit_inputs(raw, target):
    D['load']()
    seed=bytes.fromhex((HERE/'opened/seed.hex').read_text().strip())
    expected={x['id']:x for x in map(json.loads,(HERE/'public/predictions.jsonl').read_text().splitlines())}
    answer={x['id']:x['truth'] for x in map(json.loads,(HERE/'opened/truth.jsonl').read_text().splitlines())}
    tally=Counter()
    for index,record in enumerate(G['records'](raw,seed.hex(),'validation')):
        code=K['pseudonym'](seed,index)
        ref=expected.pop(code)
        book=record['book']
        check(record['truth']==answer.pop(code),'Hidden assignments')
        check(hashlib.sha256(G['json_line'](book)).hexdigest()==ref['book_sha256'],'Inputs')
        tally['records']+=1
        for scope in ('full','without'):
            target_pred=ref['response'] if scope=='full' else ref['response']['without']
            truth=record['truth'] if scope=='full' else record['truth']['without']
            side=0
            for f in book[scope]:
                alternate=A['audit_fold'](f,'count')
                num=len(f['queries'])
                check(set(f)=={'queries','train'}, 'Fold keys')
                check(len(set(truth['sheets'][side:side+num]))==1,'Sheet split')
                for method in ('choice','literal'):
                    check(alternate[method]==target_pred[method][side:side+num],'Prediction mismatch')
                    tally[scope+'_'+method]+=num
                side+=num
                tally['folds']+=1
            check(side==len(truth['bits']),'Book length')
    check(not expected and not answer,'Unmatched prediction')
    check(tally==dict(records=960,folds=17280,full_choice=40320,full_literal=40320,
                     without_choice=7680,without_literal=7680),'Incomplete run')
    docs,layout,panels=G['inputs']('validation')
    paired=G['paired_positions'](layout)
    profiles=[]
    for doc in docs:
        sid=doc['source_id']
        pars=G['read_paragraphs'](G['checked'](raw/(sid+'.txt'),doc['sha256']))
        p=G['select'](pars,layout,G['rng'](seed.hex(),sid,'slots'))
        base={k:G['endpoints'](words,n) for k,(_,n,words) in p.items()}
        rev={k:G['endpoints'](G['interior_reversed'](words,n),n) for k,(_,n,words) in p.items()}
        actual_changes=sum(words!=G['interior_reversed'](words,n) for j,n,words in p.values())
        for version in ('clean','stress'):
            for omit in (True,False):
                sets=[G['masked_folds'](G['variant'](d,seed.hex(),sid,version),
                                        layout,seed.hex(),sid,'source',version,omit) for d in [base,rev]]
                check(sets[0]==sets[1],'Interior reordering changed input')
                tally['identical_masked_inputs']+=1
        tally['interiors_changed']+=actual_changes
        vocabulary=Counter(t for v in base.values() for w in v for t in w)
        nwords=[len(w) for j,n,w in p.values()]
        gaps=[abs(p[s,j,0][0]-p[s,j,1][0]) for s,j in paired]
        ratios=[max(len(p[s,j,i][2]) for i in (0,1))/min(len(p[s,j,i][2]) for i in (0,1))
                for s,j in paired]
        profiles.append(dict(source_id=sid,paragraphs=len(p),min_length=min(nwords),
                         median_length=statistics.median(nwords),max_length=max(nwords),
                         median_pair_gap=statistics.median(gaps),max_pair_gap=max(gaps),
                         median_pair_length_ratio=round(statistics.median(ratios),5),
                         total_window_tokens=sum(vocabulary.values()),distinct_types=len(vocabulary),
                         singleton_types=sum(n==1 for n in vocabulary.values()),changed=actual_changes))
    target.mkdir(parents=True, exist_ok=True)
    with (target/'profile.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(profiles[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(profiles)
    (target/'audit.json').write_text(json.dumps(dict(tally),sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(tally),sort_keys=True))


if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('Require text and output directories')
    audit_inputs(Path(sys.argv[1]),Path(sys.argv[2]))
