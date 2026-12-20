"""Offline evaluation of sealed predictions. No historical words or control books needed."""
from pathlib import Path
import csv
import hashlib
import json
import math
import runpy
import statistics
import sys
from fractions import Fraction
from collections import Counter

HERE = Path(__file__).resolve().parent
G,M,A,K=(runpy.run_path(str(HERE/name)) for name in ('generate.py','metrics.py','audit.py','keeper.py'))
VERSIONS=G['VERSIONS']
ARMS=G['ARMS']
PRED='3e949a0a62a004d8f84a591e943f7a1d5fd9cbb178e0ede25de0f2234093c861'
FREEZE='ed94823d30682df1892b0861d324d525f78f3de4880d254f45a6b6c298733e73'


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def load():
    frozen=G['checked'](HERE/'FREEZE.sha256',FREEZE)
    for line in frozen.decode().splitlines():
        digest,name=line.split(maxsplit=1)
        G['checked'](HERE/name,digest)
    seed=bytes.fromhex((HERE/'opened/seed.hex').read_text().strip())
    check(hashlib.sha256(seed).hexdigest()==(HERE/'commitment.sha256').read_text().strip(),'seed')
    labels=(HERE/'opened/truth.jsonl').read_bytes()
    manifest=K['validate'](HERE/'public',seed,labels,PRED)
    check(manifest['count']==960,'count')
    for fn,k in [('score','scorer'),('generate','generator'),('keeper','keeper')]:
        G['checked'](HERE/(fn+'.py'),manifest[k+'_sha256'])
    data={}
    group={z['source_id']:z['group'] for z in G['inputs']('validation')[0]}
    raw=(HERE/'public/predictions.jsonl').read_bytes()
    for i,j in zip(raw.splitlines(),labels.splitlines(),strict=True):
        a,b=json.loads(i),json.loads(j)
        t=b['truth']
        check(a['id']==b['id'],'mismatch')
        sid,arm,v=t['source_id'],t['family'],t['version']
        check((sid,arm,v) not in data and sid in group and arm in ARMS and v in VERSIONS,'identification')
        measures={}
        for scope in ('full','without'):
            x=a['response'];y=t
            if scope=='without':
                x=x['without'];y=y['without']
            for label in ('choice','literal'):
                measures[scope,label]=M['evaluate'](x[label],y,scope=='without')
        data[sid,arm,v]=a['id'],measures
    return data,group


def calculate(out):
    out.mkdir(parents=True, exist_ok=True)
    data,group=load()
    audit=A['audit'](HERE)
    detail,totals,flags,by_group=[],[],[],[]
    for sid,arm,v in sorted(data):
        pseud,stats=data[sid,arm,v]
        for (scope,method),s in stats.items():
            detail.append(dict(source_id=sid,group=group[sid],family=arm,version=v,
                               layout=scope,method=method,id=pseud,**s))
            if scope=='full':
                book=next(x for x in audit['families'][arm]['titles'] if x['source_id']==sid)
                alt=book[v][method]
                check((s['correct'],s['wrong'],s['ties'],s['score'],s['tail'],s['alert'])==(
                     alt['correct'],alt['wrong'],alt['abstain'],Fraction(alt['score_num'],audit['score_den']),
                     Fraction(*alt['tail']),int(alt['alert'])),'Independent decision differs')
    for arm in ARMS:
        for scope in ('full','without'):
            for method in ('choice','literal'):
                rows={v:[data[k,arm,v][1][scope,method] for k in sorted(group)] for v in VERSIONS}
                for version, entries in rows.items():
                    counts={k:sum(item[k] for item in entries) for k in ('correct','wrong','ties','alert')}
                    vals=[item['score'] for item in entries]
                    tot=sum(counts[k] for k in ('correct','wrong','ties'))
                    check(tot==80*(8 if scope=='without' else 42),'Counts')
                    totals.append(dict(family=arm,layout=scope,method=method,version=version,
                        **counts,score=M['mean'](vals),title_sd=statistics.stdev(vals),
                        decided=sum(q['sheets_decided']>=4 for q in entries)))
                joint=[int(x['alert'] and y['alert']) for x,y in zip(*rows.values())]
                num=sum(joint)
                limits=M['cp'](num,80)
                flags.append(dict(family=arm,layout=scope,method=method,
                                  joint=num,n=80,rate=num/80,**limits))
                if scope=='full' and method=='choice':
                    target=audit['families'][arm]['choice']['joint']
                    check(num==target['detections'],'Independent alert differs')
                    for x,y in zip(limits.values(),target['two_sided_95']+[target['lower_95'],target['upper_95']]):
                        check(abs(x-y)<1e-12,'Interval mismatch')
                    for grp in ('cookery','botany'):
                        keep=[i for i,k in enumerate(sorted(group)) if group[k]==grp]
                        by_group.append(dict(family=arm,group=grp,n=len(keep),
                            joint=sum(joint[i] for i in keep),
                            mean_clean=M['mean'](rows['clean'][i]['score'] for i in keep),
                            mean_stress=M['mean'](rows['stress'][i]['score'] for i in keep)))
    deltas=[]
    for sid in sorted(group):
        def avg(method):
            return M['mean'](data[sid,'source',v][1]['full',method]['score'] for v in VERSIONS)
        deltas.append(avg('choice')-avg('literal'))
    diff=M['mean'](deltas);e=statistics.stdev(deltas)/math.sqrt(len(deltas))
    check(abs(float(diff)-audit['families']['source']['gain']['mean'])<1e-12,'Mean gap')
    check(abs(e-audit['families']['source']['gain']['standard_error'])<1e-12,'SE gap')
    primary={r['family']:r for r in flags if r['layout']=='full' and r['method']=='choice'}
    checks={'source.count':primary['source']['joint']>=64,
            'source.lower_limit':primary['source']['lo1']>=.8,
            'source.gain':diff>0,'planted.count':primary['planted']['joint']>=76}
    for arm in ARMS[1:-1]:
        checks[arm+'.count']=primary[arm]['joint']<=4
        checks[arm+'.upper_limit']=primary[arm]['hi1']<=.05
    failures=sorted(k for k,v in checks.items() if not v)
    check(failures==sorted(audit['failures']),'Failure list')
    summary=dict(books=80,records=len(data),independent_reimplementation='internal',
                 joint={name:row['joint'] for name,row in primary.items()},
                 difference_vs_literal={'mean':float(diff),'title_se':e,
                     'wins':sum(d>0 for d in deltas),'ties':deltas.count(0),'losses':sum(d<0 for d in deltas)},
                 tests=checks,failed=failures,numeric_passed=not failures,
                 next_step='stop_at_controls' if failures else 'review_mechanical_checks',
                 manuscript_scored=False)
    M['table'](out/'per_reading.csv',detail)
    M['table'](out/'totals.csv',totals)
    M['table'](out/'joint.csv',flags)
    M['table'](out/'genres.csv',by_group)
    (out/'decision.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
    print(json.dumps(summary,sort_keys=True))


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Output directory required')
    calculate(Path(sys.argv[1]))
