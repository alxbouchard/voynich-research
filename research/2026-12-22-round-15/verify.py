"""Second arithmetic implementation. No import of the rule, stats or readers code.

Verify the strict cells, exact ranking, every intervention, and full lot
probabilities by explicit enumeration of unordered groups of four books.
This is an internal software check, not independent historical validation.
"""
import csv
from fractions import Fraction
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent


def records(path):
    with (ROOT/path).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def second(r,ncopy=0):
    l,r2=r['true'],r['step']
    a=[r['window'].get(str(i)) for i in range(r['length'])]
    a[l:l+ncopy]=a[0:ncopy]
    def value(p):
        assert None not in a[p-6:p+6]+a[:6]
        usable={k for k,row in enumerate(r['counts']) if row[-1]/r['background']<.2}
        aa={k for k in usable if k in a[:6] and k in a[p:p+6]}
        bb={k for k in usable if k in a[p-6:p] and k in a[p:p+6]}
        odds=prod(Fraction(1+r['counts'][a[p+i]][i],1+r['counts'][a[p+i]][i+2])
                  for i in range(2))
        decision='S' if odds<=1 else ('N' if not aa or len(bb)>len(aa) else 'A')
        if r['background']<5:
            decision='U'
        return decision,odds*(2**(2*len(aa)))/(2**(2*len(bb))),odds,len(aa),len(bb)
    first=value(l)
    second=value(r2)
    winner=0 if first[1]<second[1] else 1 if first[1]>second[1] else .5
    opener=0 if first[2]<second[2] else 1 if first[2]>second[2] else .5
    central=min((l,r2),key=lambda i:(abs(i-r['length']/2),i))
    y=int(first[0]=='A' and winner==1)
    z=int(second[0]=='A' and winner==0)
    return dict(prediction=first[0],step_prediction=second[0],full=winner,opening=opener,
                joint_A=y,step_false=z,regular_false=y if central==l else z,
                H=first[3],L=first[4],H_step=second[3],L_step=second[4])


def enumerate_groups(groups):
    big=[k for k,v in groups.items() if len(v)>=4]
    if not big or len(groups)<5:
        return None
    # Four equal small-group votes and one mean of four votes must sum to >=4.
    rates={k:Fraction(sum(v),len(v)) for k,v in groups.items()}
    total=Fraction()
    for major in big:
        k=groups[major]
        four=Fraction(comb(sum(k),4),comb(len(k),4))
        for subset in combinations([s for s in groups if s!=major],4):
            total+=prod(rates[x] for x in subset)
            for miss in subset:
                total+=(1-rates[miss])*four*prod(rates[x] for x in subset if x!=miss)
    return total/(len(big)*comb(len(groups)-1,4))


def check():
    cards=records('data/card_hashes.csv')
    ids={t['id'] for t in cards}
    assert len(ids)==len(cards)
    readers=[]
    for k in ('R1','R2'):
        votes=records('data/'+k+'.csv')
        assert len(votes)==len(ids) and {r['id'] for r in votes}==ids
        assert all(r['reason'] and r['label'] in {'A','N','S','U'} for r in votes)
        readers.append({r['id']:r['label'] for r in votes})
    matches={}
    frozen=[json.loads(t) for t in (ROOT/'data/sample.jsonl').read_text().splitlines()]
    assert all(min(r['step'],r['true'])>=12 and
               abs(r['step']-r['true'])>=6 and
               max(r['step'],r['true'])<=r['length']-6 for r in frozen)
    for r in frozen:
        if not r['dev'] and r['background']>=5 and not r['repeated']:
            if all(t[r['case']]==r['role'] and t[r['lure']]=='S' for t in readers):
                matches.setdefault(r['match'],set()).add(r['role'])
    result={r['pair']:r for r in records('results/decisions.csv')}
    assert len(frozen)==len(result)
    for r in frozen:
        row=result[r['pair']]
        assert int(row['strict'])==(matches.get(r['match'])=={'A','N'})
        for key,calc in second(r).items():
            assert row[key]==str(calc),(key,r['pair'])
        if r['role']=='N':
            for n in (2,6):
                assert int(row['mimicked'+str(n)])==second(r,n)['joint_A']
    for band in ('strict','wide'):
        for lot in records('results/lots.csv'):
            if lot['unit']!='family' or lot['scope']!='all' or lot['set']!=band:
                continue
            cases=[r for r in result.values() if r['expected']==lot['blocks'] and
                   (int(r['strict']) if band=='strict' else r['stage']!='development')]
            field=dict(S='step_false',regular='regular_false',copy2='mimicked2',
                       copy6='mimicked6').get(lot['arm'],'joint_A')
            grouping={}
            for r in cases:
                grouping.setdefault(r['family'],[]).append(int(r[field]))
            val=enumerate_groups(grouping)
            assert Fraction(lot['exact'])==val,(lot['arm'],val,lot['exact'])
    verdict=json.loads((ROOT/'results/verdict.json').read_text())
    assert verdict['voynich_scored'] is False and verdict['decision']=='stop_external_calibration'
    print('Checked',len(frozen),'contrasts,',len(ids),'double readings and 18 exact probabilities.')


def replay():
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([sys.executable,'-B',str(ROOT/'analysis.py'),td],check=True)
        comparison=Path(td)
        for file in comparison.iterdir():
            assert file.read_bytes()==(ROOT/'results'/file.name).read_bytes(),file.name
        assert {p.name for p in comparison.iterdir()}=={p.name for p in (ROOT/'results').iterdir()}
        print('Replay identical to all saved results.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    check()
    replay()
