"""Apply sealed rankings. No training or random search in this file."""
import sys
from pathlib import Path
from collections import Counter
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parent))
import layout as l
import compare as c
import learn

RECEIPT='3f8d861226fec8c8899f360358d636d7b8e46974584b0d3898d9666622a29efd'


def frozen(fit):
    l.require(l.digest(fit/'fit.json')==RECEIPT,'fit lock differs')
    receipt=l.read_json(fit/'fit.json')
    for path,h in receipt['files'].items():
        l.require(l.digest(fit/path)==h,'different '+path)
    x=l.read_json(fit/'weights.json')
    return {ed:{q:x[ed][q]['ranks'] for q in l.QQ} for ed in l.ED}


def apply(data,banks,fit,out):
    learn.check(banks)
    slots,lists,train=l.from_csv()
    spec=c.design(slots,lists,train)
    models=frozen(fit)
    flips=c.presentation(lists,learn.HISTORY_SEED)
    ix={v for pp in lists.values() for p in pp for v in p}
    excluded={slots[i].loc for t in train.values() for i in t}
    # This is the first contact of the locked classifier with the evaluation fields.
    letters=learn.read_only(data,slots,ix,excluded)
    result=c.evaluate(slots,spec,models,letters,flips,detail=True)
    cells,joint=result
    out.mkdir(exist_ok=False)
    kref={(tag,i,k):j+1 for tag,v in lists.items() for j,(i,k) in enumerate(v)}
    anchor={tag:l.read_csv(l.HERE/'plan/output'/('odd_'+tag+'.csv')) for tag in l.LISTS}
    summaries=[]
    tests=[]
    deletions=[]
    windows=[]
    extras=[]
    lookup={}
    for tag,pp in lists.items():
        for i,k in pp:
            lookup[slots[i].x]=anchor[tag][kref[tag,i,k]-1]['first']
    for ed in l.ED:
        for tag,pp in lists.items():
            j=joint[ed,tag]
            windows.append(dict(edition=ed,group=tag,macro_exact=str(j['score']),
                                macro=round(float(j['score']),9),extreme=j['ext'],
                                total=j['total'],tail=round(j['ext']/j['total'],9)))
            outcomes=[]
            for q in l.QQ:
                cell=cells[ed,tag,q]
                n=cell['n']
                summaries.append(dict(edition=ed,group=tag,source=c.OTHER[q],target=q,
                                      n=n,win=cell['w'],loss=cell['loss'],tied=cell['ties'],
                                      same=cell['same'],score=round((n+cell['net'])/(2*n),9),
                                      net=cell['net'],min_test_net=cell['min_eval'],
                                      min_train_net=cell['min_refit']))
                for which,key,m,diff in cell['deletions']:
                    if which=='test_X':
                        key=lookup[int(key)]
                    deletions.append(dict(edition=ed,group=tag,target=q,remove=which,key=key,
                                          n=m,net=diff,score=round((m+diff)/(2*m),9)))
                outcomes.extend(cell['pairs'])
            for i,k in pp:
                if slots[i].q not in l.QQ:
                    u,v=letters[ed][i],letters[ed][k]
                    flip=flips[tag,i,k]
                    agree=[c.judge(models[ed][q]['full'],u,v,flip) for q in l.QQ]
                    delta=agree[0] if agree[0]==agree[1] else 0
                    outcomes.append((i,k,u,v,flip,delta))
                    extras.append(dict(edition=ed,group=tag,pair=kref[tag,i,k],
                                       target=slots[i].q,from_M=agree[0],from_T=agree[1],
                                       joint=delta))
            for i,k,u,v,flip,delta in sorted(outcomes,key=lambda t:kref[tag,t[0],t[1]]):
                a,b=slots[i],slots[k]
                name=c.OTHER.get(a.q,'both')
                tests.append(dict(edition=ed,group=tag,pair=kref[tag,i,k],target=a.q,
                                  source=name,x=lookup[a.x],start=a.loc,start_field=a.j+2,
                                  start_sheet=a.sheet,interior=b.loc,interior_field=b.j+2,
                                  interior_sheet=b.sheet,left=v if flip else u,
                                  right=u if flip else v,start_side='R' if flip else 'L',
                                  predicted=('tie' if not delta else
                                             ('L' if (delta>0) != bool(flip) else 'R')),
                                  net=delta))
    for name,rows in [('cells',summaries),('pairs',tests),('leave_one_out',deletions),
                      ('windows',windows),('other',extras)]:
        l.save_csv(out/(name+'.csv'),rows)
    support,forms=l.heldout(slots,lists)
    weakest=min(v['score'] for v in joint.values())
    decision=dict(fit_digest=RECEIPT,minimum=str(weakest),minimum_decimal=round(float(weakest),9),
                  cutoff=learn.CUTOFF,checks=c.verdict(result,learn.CUTOFF),
                  lines=len(support),anchors=len(forms),evaluated_sites=len(ix),
                  withheld_in_both=len(set(i for p in lists['L'] for i in p)
                                       &set(i for p in lists['right'] for i in p)))
    l.save_json(out/'decision.json',decision)
    return decision


if __name__=='__main__':
    if len(sys.argv)!=5:
        raise SystemExit('python3 -I -B score.py DATA BANKS FIT NEW_FOLDER')
    print(apply(*(Path(a) for a in sys.argv[1:])))
