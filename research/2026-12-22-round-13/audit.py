"""Read published control tables. No simulation, no network, no external package."""
from argparse import ArgumentParser
from collections import Counter
import csv
from decimal import Decimal, localcontext
from functools import lru_cache
import hashlib
from itertools import pairwise
import json
import math
from pathlib import Path
from statistics import fmean

ROOT=Path(__file__).resolve().parent
NAMES='R_direct R_varied R_distant P_explicit P_lexical N_copy N_formulas N_position N_palette N_uses M_palette M_twin'.split()
TERMS='C U B L S'.split()
def test(x,msg):
    if not x:raise ValueError(msg)
def same(a,b):
    test(abs(float(a)-float(b))<1e-8,f'{a} vs {b}')
def read(path):
    with path.open(encoding='utf-8') as f:return list(csv.DictReader(f))
def table(path,field):
    rows=read(path)
    d={x[field]:x for x in rows}
    test(len(d)==len(rows),f'duplicate {field} in {path}')
    return d
def check_manifest(folder=ROOT):
    lines=(folder/'MANIFEST.sha256').read_text().splitlines()
    seen=set()
    for line in lines:
        digest,name=line.split('  ',1)
        p=folder/name
        test(p.resolve().is_relative_to(folder.resolve()) and not p.is_symlink(),'manifest path')
        test(name not in seen and hashlib.sha256(p.read_bytes()).hexdigest()==digest,name)
        seen.add(name)
    actual={p.relative_to(folder).as_posix() for p in folder.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.name not in ('MANIFEST.sha256','.DS_Store')}
    test(actual==seen,'manifest inventory '+str(actual^seen))
    print('Manifest verified:',len(seen),'files')

@lru_cache(None)
def bin_tail(k,n,p):
    # Direct decimal recurrence from the zero-success term. Independent of the
    # log-gamma inversion in reader.py. Calculate P(X <= k).
    with localcontext() as ctx:
        ctx.prec=45
        p=Decimal(p)
        if p==1:return float(k>=n)
        q=1-p
        t=q**n
        s=t
        for i in range(1,k+1):
            t=t*(n+1-i)*p/(i*q)
            s+=t
        return float(s)
def bounds(row,n,k):
    for a,lo,hi in [(.05,'lower95_one','upper95_one'),(.025,'lo95','hi95')]:
        if k:same(bin_tail(k-1,n,row[lo]),1-a)
        else:same(row[lo],0)
        if k<n:same(bin_tail(k,n,row[hi]),a)
        else:same(row[hi],1)
def gain(d):
    return float(d['C'])-max(.5,*[float(d[k]) for k in ('U','L','S')])

def synthetic(out):
    threshold=json.loads((out/'threshold.json').read_text())
    sampled=set()
    for split,n,seed in [('development',200,130100000),('reserved',1000,130900000)]:
        expected=table(out/(split+'_summary.csv'),'family')
        test(list(expected)==NAMES,'order')
        bank=read(out/(split+'.csv'))
        test(len(bank)==n*12,'bank length')
        test(len({r['seed'] for r in bank})==11*n,'independent draws')
        threshold_checks={}
        for h,name in enumerate(NAMES):
            items=[r for r in bank if r['family']==name];ref=expected[name]
            test(len(items)==n==int(ref['lots']),'group size')
            signals=0
            for i,r in enumerate(items):
                test((int(r['book']),int(r['seed']))==(i,seed+10000*(h%11)+i),'seed table')
                if h<11:
                    test(r['seed'] not in sampled,'seed overlap')
                    sampled.add(r['seed'])
                else:
                    test({k:v for k,v in r.items() if k!='family'}==
                         {k:v for k,v in bank[i].items() if k!='family'},'twin difference')
                same(gain(r),r['G'])
                if name=='R_distant':test(all(float(r[k])==.5 for k in ('C','U','B')),'equal profile')
                # Each unit has weight 1, ties have half credit. The lowest
                # possible increment in a gain includes the 16 shuffles.
                g=round(gain(r)*1152)
                same(g/1152,r['G'])
                cc=round(float(r['C'])*72)
                same(cc/72,r['C'])
                signals+=int(10*cc>=7*72 and 10*g>=1152 and g>54 and float(r['min_delete'])>1e-10)
            if split=='development' and 5<=h<=9:
                threshold_checks[name]=sorted(gain(r) for r in items)[194]
                same(threshold['centiles'][name],threshold_checks[name])
            test(int(ref['detected'])==signals,'count '+name)
            same(ref['rate'],signals/n)
            bounds(ref,n,signals)
            for key in TERMS+['G','moved','lost','min_delete']:
                same(fmean(float(r[key]) for r in items),ref[key])
            verdict='descriptive'
            if h in (0,1,3):verdict='pass' if float(ref['lower95_one'])>=.8 else 'fail'
            if 5<=h<=9:verdict='pass' if float(ref['upper95_one'])<=.05 else 'fail'
            test(ref['verdict']==verdict,'verdict')
        if split=='development':
            same(max(threshold_checks.values()),threshold['strict_threshold'])
            same(threshold['strict_threshold'],54/1152)
        else:
            test({n for n,v in expected.items() if v['verdict']=='fail'}==
                 {'P_explicit','R_varied'},'unexpected decision')
        checks=table(out/(split+'_audit.csv'),'family')
        test(list(checks)==NAMES and all(r['within_tolerance']=='True' and
             int(r['metrics'])==9 and int(r['book'])==n-1 for r in checks.values()),'audit coverage')
    rows=read(out/'retention.csv')
    for name in ('P_explicit','P_lexical','R_direct','R_varied'):
        selected=[r for r in rows if r['family']==name]
        test(sum(int(r['comparisons']) for r in selected)==1000*42*16,'shuffle count')
        if name=='P_explicit':
            test(sum(int(r['original_pair_same_slots']) for r in selected)==560120,'retention')
    return len(sampled)

def printed(out):
    prose=table(out/'prose.csv','key')
    pictures=table(out/'images.csv','key')
    decisions=table(out/'eligibility.csv','key')
    context=table(ROOT/'controls/mention_context.csv','key')
    test(prose.keys()==pictures.keys()==decisions.keys() and len(prose)==822,'entries')
    for k,x in pictures.items():
        test((int(x['blue']),int(x['red']),int(x['colour_ok']))==(
             int(int(x['blue_pixels'])*10000>=3*int(x['counted'])),
             int(int(x['red_pixels'])*1000>=int(x['counted'])),
             int(int(x['colour_pixels'])*1000>=int(x['width'])*int(x['height']))),'colour rule')
        test((k in context)==(int(prose[k]['literal_blue'])>0),'mention statuses')
    valid={k for k,x in prose.items() if not x['reason'] and int(x['words'])>=32
           and int(pictures[k]['colour_ok'])}
    test(len(valid)==615 and len(context)==52 and set(context)<=valid,'valid controls')
    test(sum(int(pictures[k]['blue']) for k in valid)==76,'blue controls')
    flower=[k for k,x in context.items() if x['context']=='flower']
    test(len(flower)==25 and sum(int(pictures[k]['blue']) for k in flower)==15,'context')
    test(sum(int(pictures[k]['blue']) for k in context)==23,'literal blue')
    match=read(out/'matching.csv')
    test(len(match)==76,'matched')
    chosen=set()
    ids={}
    for r in match:
        a,b=r['first'],r['second']
        test({a,b}<=valid and not ({a,b}&chosen),'page reuse')
        chosen.update([a,b])
        test(prose[a]['volume']==prose[b]['volume'] and prose[a]['book']==prose[b]['book']==r['book'],'book')
        test(pictures[a]['red']==pictures[b]['red'] and
             int(pictures[a]['blue'])-int(pictures[b]['blue'])==int(r['truth']),'label')
        test(int(r['selected'])==(int(r['rank'])<=21),'lot end')
        if r['selected']=='1':
            ids[r['book'],r['rank']]=r
            test(decisions[a]['status']==decisions[b]['status']=='selected','retention')
    test(len(ids)==57,'choices')
    scored=read(out/'printed_choices.csv')
    for row in read(out/'printed_summary.csv'):
        book,tag=row['book'],row['sample']
        subset=[r for r in scored if r['book']==book and r['sample']==tag]
        blocks={r['block'] for r in subset}
        test(len(subset)==int(row['rows']) and len(blocks)==int(row['blocks']),'printed size')
        for r in subset:
            m=ids[book,r['rank']]
            test(all(m[k]==r[k] for k in ('first','second','block','unit','weight','truth')),'assignment')
            if tag=='literal':
                test(all((k in context)==bool(int(pictures[k]['blue'])) for k in [m['first'],m['second']]),'explicit')
            x=float(r['left_margin'])*int(r['truth'])
            same(float(r['C']),.5 if abs(x)<=1e-10 else float(x>0))
        def calc(items):
            w=sum(float(r['weight']) for r in items)
            return {k:sum(float(r['weight'])*float(r[k]) for r in items)/w for k in TERMS}
        for k,v in calc(subset).items():same(row[k],v)
        same(gain(row),row['G'])
        same(min(gain(calc([r for r in subset if r['block']!=g])) for g in blocks),row['min_delete'])
        for a,b in [('moved','n'),('lost','nb')]:
            same(row[a],sum(int(r[a]) for r in subset)/sum(int(r[b]) for r in subset))
        x=[r for r in read(out/'printed_refits.csv') if r['book']==book and r['sample']==tag]
        test({r['omit'] for r in x}==blocks,'refits')
        for r in x:same(gain(r),r['G'])
    print('Printed controls: 615 eligible records, 57 selected pairs, all scores re-aggregated.')

def counterexample():
    for x,y in [('leaf is blue here root is pink here','leaf is pink here root is blue here'),
                ('la feuille est bleue ici la racine est rose ici','la feuille est rose ici la racine est bleue ici')]:
        a,b=x.split(),y.split()
        test(a!=b and Counter(a)==Counter(b) and Counter(pairwise(a))==Counter(pairwise(b)),'counterexample')
        test(a[0]==b[0] and a[-1]==b[-1],'boundary')
    print('Opposite descriptions have identical word and adjacent-pair counts (EN and FR).')

def run(out):
    counterexample()
    print('Synthetic controls:',synthetic(out),'distinct book seeds. Counts and intervals checked.')
    printed(out)
    decision=json.loads((ROOT/'decision.json').read_text())
    test(decision['decision']=='stop_calibration' and decision['manuscript_text_scored'] is False,'scope')
    test(decision['manuscript_information_content']=='undetermined','overclaim')
    summary=table(out/'reserved_summary.csv','family')
    for key,role in [('required_positive_detections','positive'),('negative_detections','negative')]:
        test(decision[key]=={k:int(v['detected']) for k,v in summary.items() if v['role']==role},'detection table')
    test(set(decision['failed_required_controls'])=={k for k,r in summary.items() if r['verdict']=='fail'},'failed controls')
    test(int(summary['M_palette']['detected'])==decision['picture_conditioned_stencil_detections'],'stencil')
    test(all(int(x['lots'])==decision['reserved_sets_per_family'] for x in summary.values()),'lots')
    data=[x for x in read(out/'printed_summary.csv') if x['sample']=='main']
    test(len(data)==decision['printed_series'] and sum(int(r['rows']) for r in data)==decision['printed_main_pairs'],'printed')
    print('Decision: calibration failed. No manuscript prediction.')
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'results')
    p.add_argument('--manifest',action='store_true')
    args=p.parse_args()
    if args.manifest:check_manifest()
    run(args.out)
