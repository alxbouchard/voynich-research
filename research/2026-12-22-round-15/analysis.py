"""Audit the locked internal pilot with the Python standard library."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
from statistics import mean
from inputs import HERE, save, table
from rule import BASELINES, aslog, compare, fit_checks, point

MODES=(('A','A'),('N','N'),('S','A'),('S','N'),('regular','A'),
       ('regular','N'),('copy2','N'),('copy6','N'),('informed','A'))
SEED=151522
B=5000


def ratio(a,b):
    return round(a/b,8) if b else ''


def data():
    return [json.loads(line) for line in (HERE/'data/sample.jsonl').read_text().splitlines()]


def grade(readings, r):
    if r['dev']:
        return 'development'
    if r['repeated']:
        return 'possible_text_reuse'
    if r['background']<5:
        return 'no_background'
    if not all(a[r['case']]==r['role'] for a in readings):
        return 'subject_or_boundary'
    if not all(a[r['lure']]=='S' for a in readings):
        return 'step_uncertain'
    return 'confirmed_block'


def grade_all(records):
    readers=[{e['id']:e['label'] for e in table(HERE/'data'/f'R{i}.csv')} for i in (1,2)]
    ids={r[k] for r in records if not r['dev'] for k in ('case','lure')}
    if (set(readers[0])!=set(readers[1]) or ids!=set(readers[0])
        or len(ids)!=2*sum(1-r['dev'] for r in records)):
        raise ValueError('Missing or duplicated cards')
    for r in records:
        r['stage']=grade(readers,r)
    sizes=Counter(r['match'] for r in records if r['stage']=='confirmed_block')
    for r in records:
        r['paired']=int(sizes[r['match']]==2)
    return readers


def details(records, readers):
    for r in records:
        f,g,m=compare(r)
        yield dict(pair=r['pair'],match=r['match'],group=r['group'],source=r['source'],
                   family=r['family'],expected=r['role'],stage=r['stage'],strict=r['paired'],
                   case=r['case'],votes=''.join(a.get(r['case'],'-') for a in readers),
                   lure=r['lure'],lure_votes=''.join(a.get(r['lure'],'-') for a in readers),
                   prediction=f['pred'],step_prediction=g['pred'],
                   left_length=r['true'],right_length=r['length']-r['true'],
                   step_at=r['step'],background=r['background'],median_length=r['typical'],
                   O=aslog(f['opening']),H=f['topic'],L=f['near'],raw_overlap=f['raw'],
                   O_step=aslog(g['opening']),H_step=g['topic'],L_step=g['near'],
                   overall_score=aslog(f['full']),step_score=aslog(g['full']),
                   joint_A=point(r,r['role']),step_false=point(r,'S'),
                   regular_false=point(r,'regular'),
                   mimicked2=point(r,'copy2') if r['role']=='N' else '',
                   mimicked6=point(r,'copy6') if r['role']=='N' else '',**m)


def groupby(records,key):
    d=defaultdict(list)
    for r in records:
        d[r[key]].append(r)
    return {k:d[k] for k in sorted(d)}


def panel(info):
    result={}
    for name,keep in [
        ('strict',lambda x:x['strict']),
        ('approved',lambda x:x['stage']=='confirmed_block'),
        ('wide',lambda x:x['stage']!='development'),
        ('dev',lambda x:x['stage']=='development')]:
        take=[x for x in info if keep(x)]
        result[(name,'all')]=take
        for g,v in groupby(take,'group').items():
            result[(name,g)]=v
        for g,v in groupby(take,'source').items():
            result[(name,g)]=v
    return result


def confusion(name,unit,rows):
    for role in 'ANS':
        subset=[r for r in rows if r['expected']==role or role=='S']
        if not subset:
            continue
        ct=Counter(r['step_prediction' if role=='S' else 'prediction'] for r in subset)
        yield dict(set=name,unit=unit,role=role,n=len(subset),
                   books=len(groupby(subset,'source')),families=len(groupby(subset,'family')),
                   **{k:ct[k] for k in 'ANSU'},accuracy=ratio(ct[role],len(subset)),
                   calls_A=sum(r['step_false' if role=='S' else 'joint_A'] for r in subset))


def rank_details(name,unit,rows):
    for k in ('full',*BASELINES):
        ct=Counter(r[k] for r in rows)
        failures=[r for r in rows if r[k]==0]
        gains=[r['full']-r[k] for r in rows]
        families=groupby(rows,'family')
        leave=[mean(r['full']-r[k] for r in rows if r['family']!=group)
               for group in families if len(families)>1]
        yield dict(set=name,unit=unit,rule=k,n=len(rows),win=ct[1],tie=ct[.5],loss=ct[0],
                   score=ratio(ct[1]+ct[.5]/2,len(rows)),full_minus=ratio(sum(gains),len(gains)),
                   full_better=sum(x>0 for x in gains),full_worse=sum(x<0 for x in gains),
                   strict_losses_recovered=sum(r['full']==1 for r in failures),
                   recovered_families=len({r['family'] for r in failures if r['full']==1}),
                   min_delta_leave_1=round(min(leave),8) if leave else '',
                   max_delta_leave_1=round(max(leave),8) if leave else '')


def bootstrap(rows,field):
    fams=groupby(rows,'family')
    units=[(sum(x[field] for x in f),len(f)) for f in fams.values()]
    n=len(units)
    if n<2:
        return '',''
    rng=random.Random(SEED)
    def one():
        chosen=rng.choices(units,k=n)
        return sum(x for x,_ in chosen)/sum(y for _,y in chosen)
    values=sorted(one() for _ in range(B))
    return round(values[124],8),round(values[4874],8)


def bootstrap_rows(rows):
    for role in 'AN*':
        take=[r for r in rows if r['expected']==role or role=='*']
        for key in ('full','opening','joint_A','rare_topic','gain'):
            if key in ('rare_topic','joint_A') and role=='*':
                continue
            q=[dict(r,rare_topic=int(r['H']>0),gain=r['full']-r['opening']) for r in take]
            lo,hi=bootstrap(q,key)
            families=groupby(take,'family')
            yield dict(role=role,metric=key,n=len(take),families=len(families),
                       value=ratio(sum(x[key] for x in q),len(q)),
                       equal_family_weight=round(mean(mean(x[key] for x in subset)
                                                for subset in groupby(q,'family').values()),8),
                       low95_descriptive=lo,high95_descriptive=hi)


def exact(lists):
    # Draw a large group uniformly, then four small groups uniformly without
    # replacement. The threshold is reached with four successes in the small
    # groups, or with three and a perfect four in the large group.
    big=[k for k,l in lists.items() if len(l)>=4]
    if len(lists)<5 or not big:
        return None
    probabilities={k:Fraction(sum(v),len(v)) for k,v in lists.items()}
    total=Fraction()
    for key in big:
        p4=Fraction(comb(sum(lists[key]),4),comb(len(lists[key]),4))
        # coeff[j][i] sums the mass of i successes over j-element subsets.
        coeff=[[Fraction() for i in range(5)] for j in range(5)]
        coeff[0][0]=Fraction(1)
        for group,p in probabilities.items():
            if group==key:
                continue
            for j in range(3,-1,-1):
                for i in range(j+1):
                    coeff[j+1][i]+=coeff[j][i]*(1-p)
                    coeff[j+1][i+1]+=coeff[j][i]*p
        total+=(coeff[4][4]+p4*coeff[4][3])/comb(len(lists)-1,4)
    return total/len(big)


def simulated(lists):
    big=[k for k,l in lists.items() if len(l)>=4]
    if len(lists)<5 or not big:
        return None
    rng=random.Random(SEED)
    good=0
    for _ in range(B):
        take=rng.choice(big)
        small=rng.sample([k for k in lists if k!=take],4)
        value=sum(rng.sample(lists[take],4))+4*sum(rng.choice(lists[g]) for g in small)
        good+=int(value>=16)
    return good


def sensitivity(rows, name, ledger):
    for group_key in ('source','family'):
        for scope in ('all','G','C','F'):
            scope_rows=[r for r in rows if scope=='all' or r['group']==scope]
            for arm,role in MODES:
                candidates=[r for r in scope_rows if r['expected']==role]
                field=dict(A='joint_A',N='joint_A',S='step_false',regular='regular_false',
                           copy2='mimicked2',copy6='mimicked6',informed='joint_A')[arm]
                lists={k:[r[field] for r in v] for k,v in groupby(candidates,group_key).items()}
                prob=exact(lists)
                trials=simulated(lists)
                looval=[]
                if prob is not None:
                    for k in lists:
                        z=exact({a:l for a,l in lists.items() if k!=a})
                        if z is not None:
                            looval.append(z)
                            if group_key=='family' and scope=='all':
                                ledger.append(dict(set=name,arm=arm,blocks=role,
                                                   excluded=k,probability=round(float(z),9)))
                maximum=min(len(lists)//5,sum(len(x)>=4 for x in lists.values()))
                tail=.05**(1/maximum) if maximum else None
                yield dict(set=name,unit=group_key,scope=scope,arm=arm,blocks=role,
                           cases=len(candidates),calls=sum(r[field] for r in candidates),
                           groups=len(lists),size4_groups=sum(len(x)>=4 for x in lists.values()),
                           max_disjoint=maximum,optimistic_detect_lower95=round(tail,8) if maximum else '',
                           optimistic_false_upper95=round(1-tail,8) if maximum else '',
                           draws=B if prob is not None else 0,
                           positives=trials if trials is not None else '',
                           proportion=ratio(trials,B) if trials is not None else '',
                           exact=str(prob) if prob is not None else '',
                           probability=round(float(prob),9) if prob is not None else '',
                           min_loo=round(float(min(looval)),9) if looval else '',
                           max_loo=round(float(max(looval)),9) if looval else '')


def run(dest):
    dest.mkdir(parents=True,exist_ok=True)
    fit_checks()
    records=data()
    readers=grade_all(records)
    info=list(details(records,readers))
    save(dest/'decisions.csv',info)
    p=panel(info)
    save(dest/'confusion.csv',(row for args,v in p.items() for row in confusion(*args,v)))
    save(dest/'localization.csv',(row for args,v in p.items() for row in rank_details(*args,v)))
    save(dest/'intervals.csv',bootstrap_rows(p[('strict','all')]))
    ledger=[]
    save(dest/'lots.csv',(r for name in ('strict','wide')
                          for r in sensitivity(p[(name,'all')],name,ledger)))
    save(dest/'omit_family.csv',ledger)
    extra=[json.loads(line) for line in (HERE/'data/add2994_all.jsonl').read_text().splitlines()]
    for r in extra:
        r['paired']=0
        r['stage']='descriptive_only'
    save(dest/'add2994_all.csv', details(extra,readers))
    cross=[]
    for group in ('all','G','C','F'):
        rows=[r for r in info if r['stage']!='development' and (group=='all' or r['group']==group)]
        for role in 'ANS':
            votes=Counter(r['votes' if role!='S' else 'lure_votes'] for r in rows
                          if r['expected']==role or role=='S')
            for key,number in sorted(votes.items()):
                cross.append(dict(group=group,preselection=role,R1=key[0],R2=key[1],count=number))
    save(dest/'readers.csv',cross)
    whole=p[('strict','all')]
    core=[r for r in table(dest/'lots.csv') if r['set']=='strict' and
          r['unit']=='family' and r['scope']=='all']
    detection=next(r for r in core if r['arm']=='A')
    flags=[r for r in core if r['arm'] not in ('A','informed')]
    approved=dict(
        detection_at_least_80=bool(detection['probability'] and float(detection['probability'])>=.8),
        every_false_rate_at_most_05=all(r['probability'] and float(r['probability'])<=.05 for r in flags),
        independent_lots_sufficient=bool(detection['optimistic_false_upper95'] and
                                          float(detection['optimistic_false_upper95'])<=.05),
        actual_double_marker_geometry=False,
        external_expert_validation=False)
    if all(approved.values()):
        raise ValueError('A changed external experiment requires its own review')
    verdict=dict(decision='stop_external_calibration',voynich_scored=False,
                 checks=approved,
                 strict=dict(sources=len(groupby(whole,'source')),blocks=len(whole),
                     localized=sum(r['full']==1 for r in whole),
                     ties=sum(r['full']==.5 for r in whole),
                     label_A=sum(r['expected']=='A' for r in whole),
                     found_A=sum(r['joint_A'] for r in whole if r['expected']=='A'),
                     false_N=sum(r['joint_A'] for r in whole if r['expected']=='N')),
                 exact_sensitivity={r['arm']+'_'+r['blocks']:r['exact'] for r in core})
    (dest/'verdict.json').write_text(json.dumps(verdict,indent=2,sort_keys=True)+'\n', encoding='utf-8')
    print('Strict historical controls only:',len(whole),'boundaries in',
          len(groupby(whole,'source')),'works')
    for r in confusion('strict','all',whole):
        print(r['role'],r['n'],[r[k] for k in 'ANSU'])


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    run(parser.parse_args().output)
