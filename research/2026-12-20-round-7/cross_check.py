"""Cross-check results with separate counting rules. Does not import either analysis."""
import re, csv, json, hashlib, sys, math, statistics, argparse
from collections import Counter,defaultdict
from pathlib import Path
from itertools import product
from statistics import median,mean
if not __debug__:raise ValueError('Assertions must be enabled')
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(path,r):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(r)
def same(a,b):assert math.isclose(float(a),float(b),abs_tol=6e-10),(a,b)
def panels(d,b,c):
    # Every first-arm observation is compared with every second-arm
    # observation in its stratum. Pair weight = 1/(a+b).
    chosen={x['id']:x for x in rows(d/'common-loci.csv')if x['used']=='1'}
    recorded=rows(b/'effects.csv')
    verdict=json.loads((b/'decisions.json').read_bytes())
    index=rows(b/'cells.csv')
    out=[];summary={};guide=[]
    for e,name in (('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')):
        groups={'I':defaultdict(lambda:[[],[]]),'E':defaultdict(lambda:[[],[]])}
        parsed=set()
        for s in (d/name).read_bytes().decode('latin1').splitlines():
            if not s.startswith('<f') or ',' not in s:continue
            n=s[1:].partition(',')[0]
            if n not in chosen:continue
            a=chosen[n]
            p=a['panel']
            t=s.partition('>')[2].strip()
            t=re.sub('<!.*?>','',t).replace('!','')
            t=re.sub('<[^>]*>','',t)
            t=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',t).replace('{','').replace('}','')
            w=re.split('[,. ]',t.strip())
            assert n not in parsed and len(w)==int(a[e+'_n']) and all(re.fullmatch('[a-z]+',v) for v in w),n
            parsed.add(n)
            groups['E'][p,''][int(a['role']=='closure')].append(int(w[-1][-1]in 'mg'))
            for j in range(1,len(w)-1):
                z=w[j]
                l=w[j-1][-1]
                skip=2 if z.startswith('qo')else int(z.startswith('o'))
                if l not in ('l','n') or len(z)<2+skip or z[skip]not in ('k','t','l'):continue
                core=z[skip:]
                groups['I'][p,core][int(l=='l')].append(int(skip>0))
                if p=='f107r' and core=='kaiin':guide.append(dict(edition=e,id=n,index_1based=j+1,left=w[j-1],right=w[j],prefix=z[:skip],core=core))
        assert set(chosen)==parsed
        for v,g in groups.items():
            old={(r['panel'],r['core']):r for r in index if r['source']==e and r['contrast']==v}
            assert set(g)==set(old)
            sheet=defaultdict(lambda:[0.,0.,0,0])
            for k,(a,b1) in g.items():
                r=old[k]
                assert [len(a),sum(a),len(b1),sum(b1)]==[int(r[y]) for y in 'aubv']
                if not(a and b1):continue
                S=sheet[r['sheet']]
                diff=[x-y for x,y in product(a,b1)]
                S[0]+=sum(diff)/(len(a)+len(b1))
                S[1]+=len(diff)/(len(a)+len(b1))
                S[2]+=len(a)
                S[3]+=len(b1)
            ratio=lambda sel:sum(v[0]for k,v in sheet.items()if k in sel)/sum(v[1]for k,v in sheet.items()if k in sel)
            for k,(num,den,aa,bb) in sorted(sheet.items()):
                out.append(dict(edition=e,contrast=v,sheet=k,n1=aa,n2=bb,weight=den,delta=num/den))
            allrows=[r for r in recorded if r['contrast']==v and r['source']==e]
            assert len(allrows)==1
            same(ratio(sheet),allrows[0]['gap'])
            same(ratio(sheet),verdict[v][e])
            for r in rows(b/'sensitivity.csv'):
                if r['source']!=e or r['contrast']!=v:continue
                ss=r['sample']
                if ss.startswith('drop_sheet'):keep={k for k in sheet if k!=ss[11:]}
                elif ss.startswith('drop_quire'):keep={k for k in sheet if k[0]!=ss[-1]}
                elif ss in ('odd','even'):keep={k for k in sheet if int(k[1:])%2==int(ss=='odd')}
                else:
                    assert ss=='full'
                    keep=set(sheet)
                same(ratio(keep),r['gap'])
                assert int(r['sheets'])==len(keep)
            summary[e+v]=dict(positive=sum(n[0]>0 for n in sheet.values()),sheets=len(sheet),gap=ratio(sheet))
    save(c/'by_sheet.csv',out)
    save(c/'folio107.csv',guide)
    for k in ('I','E'):
        subset=[r for r in recorded if r['contrast']==k and r['source']=='v4']
        assert len(subset)==len({r['sha256']for r in subset})==100
        supp=[r for r in subset if int(r['a'])>=100 and int(r['b'])>=100 and int(r['sheets'])>=5]
        same(max(float(x['gap'])for x in supp),verdict[k]['max_supported'])
        assert verdict[k]['supported']==len(supp)
    return summary
def phys(d,c):
    obs=rows(d/'observations.csv')
    pages=rows(d/'pages.csv')
    xy={r['word_id']:r for r in rows(d/'crossbar.csv')}
    old={(r['loc'],r['glyph']):r for r in rows(d/'crossbar_pairs.csv')if r['measure']=='px'}
    assert len(obs)==len({r['word_id']for r in obs})==949 and {r['page']for r in obs}=={r['page']for r in pages}
    assert len({r['loc']for r in obs})==184 and len(pages)==21
    g=defaultdict(lambda:[[],[]])
    counts=Counter()
    for r in obs:
        s=int(r['side'])
        if s==0:continue
        counts[s]+=1
        if r['glyph']in ('f','p'):
            counts[str(s)]+=1
            continue
        u=xy[r['word_id']]['px']
        if u:g[r['loc'],r['glyph']][int(s>0)].append(float(u))
    check=[]
    for k,(a,b) in sorted(g.items()):
        if not a or not b:continue
        r=old[k]
        assert len(a)==int(r['n_below']) and len(b)==int(r['n_clear'])
        for nm,v in [('below',a),('clear',b)]:same(median(v),r[nm])
        check.append(dict(loc=k[0],glyph=k[1],below=median(a),clear=median(b),higher=int(median(a)<median(b))))
    assert len(check)==len(old)==110
    save(c/'matched_heights.csv',check)
    tab=rows(d/'sensitivity_pages.csv')
    signs={}
    for t in ['choice','height']:
        q=[x for x in tab if x['series']=='all'and x['test']==t]
        assert len(q)==21
        signs[t]=sum(float(x['value'])>0 for x in q)
    vb={g:[sum(r['higher'] for r in check if r['glyph']==g),sum(r['glyph']==g for r in check)] for g in 'kt'}
    return dict(above_below=[counts['-1'],counts[-1]],above_clear=[counts['1'],counts[1]],buffer=len(obs)-counts[1]-counts[-1],by_glyph=vb,page_contribution=signs,example=next(r for r in check if r['loc']=='f107r.4' and r['glyph']=='k'))
def ranking(d,a,c):
    doc={r['document']:r for r in rows(a/'documents.csv')}
    X=rows(d/'metrics_paperv1.csv')
    M={r['text']:{k:float(v)for k,v in r.items() if k!='text'}for r in X}
    W={r['document']:{k:float(v)for k,v in r.items() if k!='document'}for r in rows(a/'blocks160.csv')}
    outcomes=json.loads((a/'decisions.json').read_bytes())
    report=[]
    count=0
    for task,z in outcomes.items():
        assert z['scored_targets']==0 and not z['eligible_for_transfer']
        for view in ('published','subset','raw160'):
            r=rows(a/(task+'-'+view+'-control.csv'))
            v=z[view]
            data=W if view=='raw160' else M
            train={q['document']:q['actual']for q in r if q['role']=='reference'}
            assert not any(doc[q]['role']!='reference' for q in train)
            assert not any(doc[q['document']]['kind']=='V' for q in r)
            bylabel=defaultdict(list)
            for q in r:
                target=q['document']
                res=[s for s in train if doc[s]['block']!=doc[target]['block'] and doc[s]['source']!=doc[target]['source']]
                matrix={}
                for fam,cols in v['columns'].items():
                    D=[]
                    for col in cols:
                        values=[data[s][col]for s in res]
                        hist=Counter(values)
                        scores={}
                        b=0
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
                count+=1
            same(mean([mean(s)for s in bylabel.values()]),v['balanced'])
            report.append(dict(task=task,view=view,known=len(train),probes=len(r)-len(train),rechecked=len(r)))
    save(c/'classifier_checks.csv',report)
    return count
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('inputs',type=Path)
    cli.add_argument('results',type=Path)
    cfg=cli.parse_args()
    d,R=cfg.inputs,cfg.results
    C=R/'C'
    C.mkdir(exist_ok=True)
    check=dict(line=panels(d,R/'B',C),physical=phys(d,C),rank_rechecked=ranking(d,R/'A',C))
    print(json.dumps(check,ensure_ascii=False))
    (C/'audit.json').write_text(json.dumps(check,indent=2)+'\n',encoding='utf-8')
