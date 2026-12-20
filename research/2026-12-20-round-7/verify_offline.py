"""Offline audit with the Python standard library. Computes from analysis tables.
Use full_replay.py for re-generating data from the cited, pinned files."""
from pathlib import Path
from collections import defaultdict,Counter
import math,csv,hashlib,sys,json,gzip
from statistics import mean,median
if not __debug__:raise ValueError('Please run with assertions enabled.')
if Path.cwd().resolve()!=Path(__file__).resolve().parent:raise ValueError('Use the archive folder as working directory.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checkmanifest():
    manifest=Path('MANIFEST.sha256')
    for line in manifest.read_text(encoding='utf8').splitlines():
        h,k=line.split('  ',1)
        f=Path(k)
        assert f.resolve().is_relative_to(Path.cwd().resolve()) and not f.is_symlink()
        assert sha(f)==h,(f,'unexpected sha256')
def rows(p):
    with Path(p).open(encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def js(p):return json.loads(Path(p).read_bytes())
def same(x,y):assert math.isclose(float(x),float(y),abs_tol=1e-8),(x,y)
def recompute_rank():
    # Use only relative order, with exact ties. Exclude all five manuscript rows.
    doc={r['document']:r for r in rows('results/A/documents.csv')}
    X={r['text']:{k:int(v)for k,v in r.items() if k!='text'}for r in rows('data/control_order.csv')}
    Y={r['document']:{k:float(v)for k,v in r.items() if k!='document'}for r in rows('results/A/blocks160.csv')}
    assert len(X)==112 and all(doc[k]['kind']!='V'for k in set(X)|set(Y))
    outcomes=js('results/A/decisions.json')
    nr=0
    for task,z in outcomes.items():
        assert z['scored_targets']==0 and not z['eligible_for_transfer']
        for view in ('published','subset','raw160'):
            r=rows('results/A/'+task+'-'+view+'-control.csv')
            v=z[view];data=Y if view=='raw160' else X
            train={q['document']:q['actual']for q in r if q['role']=='reference'}
            assert not any(doc[q]['role']!='reference' for q in train)
            bylabel=defaultdict(list)
            for q in r:
                target=q['document']
                res=[s for s in train if doc[s]['block']!=doc[target]['block'] and doc[s]['source']!=doc[target]['source']]
                assert target not in res and len(res)==int(q['train_1'])+int(q['train_0'])
                matrix={}
                for fam,cols in v['columns'].items():
                    D=[]
                    for col in cols:
                        values=[data[s][col]for s in res]
                        hist=Counter(values);scores={};b=0
                        for val in sorted(set(values)|{data[target][col]}):
                            scores[val]=(b+hist[val]*.5)/len(res)
                            b+=hist[val]
                        y=scores[data[target][col]]
                        centers=[median(scores[u]for s,u in zip(res,values)if train[s]==l) for l in v['labels']]
                        D.append(abs(centers[0]-y)-abs(centers[1]-y))
                    matrix[fam]=mean(D)
                margin=mean(matrix.values())
                same(margin,q['margin_0_minus_1'])
                for fam in matrix:same(mean(v for k,v in matrix.items() if k!=fam),q['without_'+fam])
                inferred='tie' if abs(margin)<1e-12 else v['labels'][int(margin>0)]
                assert q['prediction']==inferred
                if q['role']=='reference':
                    bylabel[q['actual']].append(.5 if inferred=='tie' else int(inferred==q['actual']))
                nr+=1
            same(mean([mean(s)for s in bylabel.values()]),v['balanced'])
            for key,values in bylabel.items():
                same(mean(values),v['counts'][key]['recall'])
                assert len(values)==v['counts'][key]['n']
    assert nr==536
    print('A  |',nr,'decision margins and all family deletions verified. Both transfer gates remain closed.')
def calc(x):
    valid=[r for r in x if int(r['a'])*int(r['b'])>0]
    w=lambda r: 1/(1/int(r['a'])+1/int(r['b']))
    sw=sum(map(w,valid))
    dif=sum((int(r['u'])/int(r['a'])-int(r['v'])/int(r['b']))*w(r) for r in valid)/sw
    sizes=[sum(int(r[k])for r in valid) for k in 'aubv']
    return dif,*sizes,len({r['sheet']for r in valid}),len(valid)
def recompute_lines():
    g=defaultdict(list)
    for row in rows('results/B/cells.csv'):g[row['source'],row['contrast']].append(row)
    with gzip.open('results/B/model_cells.csv.gz','rt',encoding='ascii')as f:
        for row in csv.DictReader(f):g[row['seed'],row['contrast']].append(row)
    n=0
    for name in ['effects','sensitivity']:
        for row in rows('results/B/'+name+'.csv'):
            w=g[row['seed']or row['source'],row['contrast']]
            s=row.get('sample','full')
            if s in ('odd','even'):w=[r for r in w if int(r['sheet'][1:])%2==int(s=='odd')]
            elif s.startswith('drop_sheet_'):w=[r for r in w if r['sheet']!=s.split('_')[-1]]
            elif s.startswith('drop_quire_'):w=[r for r in w if r['sheet'][0]!=s.split('_')[-1]]
            else:assert s=='full'
            gap,a,u,b,v,ns,k=calc(w)
            same(gap,row['gap'])
            assert [a,u,b,v,ns,k]==[int(row[f]) for f in ['a','u','b','v','sheets','strata']]
            assert str(ns>=5 and min(a,b)>=100)==row['adequate']
            n+=1
    report=js('results/B/decisions.json')
    for c in ('I','E'):
        sims=[r for r in rows('results/B/effects.csv')if r['source']=='v4' and r['contrast']==c and r['adequate']=='True']
        assert len(sims)==report[c]['supported']
        same(max(float(r['gap'])for r in sims),report[c]['max_supported'])
        for e in ('ZL','IT'):
            by=defaultdict(list)
            for r in g[e,c]:by[r['sheet']].append(r)
            signs=[calc(xx)[0]for xx in by.values() if any(int(z['a'])*int(z['b'])for z in xx)]
            info=js('results/C/audit.json')['line'][e+c]
            assert len(signs)==info['sheets'] and sum(v>0 for v in signs)==info['positive']
    assert report['E']['all_pass'] and not report['I']['all_pass']
    print('B  |',n,'comparisons including 100 model books. Only E meets all conditions.')
def checkindex():
    entries=js('results/D/index.json')
    rec=js('data/receipt.json')
    labels=Counter(x['type']for x in entries)
    assert labels=={'Étude':161,'Phase':51,'Complément':5,'GitHub':46}
    assert len(set(z['sha256']for z in entries if z['type']!='GitHub'))==215
    resp={y['id']:y for q in rec['issues']for y in q['comments']}
    assert len(resp)==63
    for x in entries:
        if x['type']=='GitHub':
            r=resp[int(x['key'])]
            assert r['url']==x['url'] and r['body_sha256']==x['sha256']
    p=js('results/C/audit.json')['physical']
    for g in ('k','t'):
        vals=[float(r['clear'])>float(r['below'])for r in rows('results/C/matched_heights.csv')if r['glyph']==g]
        assert [sum(vals),len(vals)]==p['by_glyph'][g]
    print('C/D | 110 crossbar comparisons, 215 report records and 46 issue summaries linked.')
if __name__=='__main__':
    checkmanifest()
    recompute_rank()
    recompute_lines()
    checkindex()
