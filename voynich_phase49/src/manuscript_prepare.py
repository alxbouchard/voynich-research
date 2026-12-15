"""Freeze a conditional manuscript comparison after calibration; no key search."""
from collections import Counter,defaultdict
import hashlib,json,random,re,shutil
from pathlib import Path
from build import ROOT

def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def records(path):
    meta={}; rows=[]; excluded=[]
    for line in path.read_text().splitlines():
        h=re.match(r'^<(f[^.>]+)>\s*(.*)',line)
        if h:meta=dict(re.findall(r'\$([A-Z])=([^\s>]+)',h[2]));continue
        m=re.match(r'^<(f[^.>]+)\.(\d+),([^>]+)>\s*(.*)',line)
        if not m:continue
        page,number,kind,raw=m.groups()
        if not re.match(r'^f\d+[rv]\d*$',page):continue
        if kind[1:2]!='P' or kind.startswith('!'):continue
        locus=page+'.'+number
        clean=re.sub(r'<[^>]*>','',raw).strip()
        if '<->' in raw or '<~>' in raw or not re.fullmatch('[a-z.,]+',clean):
            excluded.append(locus);continue
        words=[w for w in re.split('[.,]',clean) if w]
        if not words:continue
        number_folio=re.match(r'f(\d+)',page)[1]
        fold=int(hashlib.sha256(number_folio.encode()).hexdigest(),16)%3
        rows.append({'locus':locus,'page':page,'physical_folio':number_folio,'fold':fold,'meta':dict(meta),'words':words})
    return rows,excluded

def units(words,kind):
    if kind=='eva':return list(''.join(words))
    return [x for w in words for x in re.findall(r'cth|ckh|cph|cfh|ch|sh|[a-z]',w)]

def select(rows,kind,limit):
    chosen=[];seq=[]
    for row in rows:
        chosen.append(row);seq.extend(units(row['words'],kind))
        if len(seq)>=limit:break
    assert len(seq)>=limit
    return chosen,seq # whole lines retained, not clipped into unequal transcriptions

def generate(seq,n,seed):
    trans=defaultdict(Counter)
    for a,b,c in zip(seq,seq[1:],seq[2:]):trans[(a,b)][c]+=1
    starts=sorted(trans); weights=[sum(trans[s].values()) for s in starts]
    rnd=random.Random(seed);output=list(rnd.choices(starts,weights=weights,k=1)[0])
    while len(output)<n:
        state=tuple(output[-2:])
        if state not in trans:
            output.extend(rnd.choices(starts,weights=weights,k=1)[0]);continue
        opts=sorted(trans[state]);output.append(rnd.choices(opts,weights=[trans[state][s] for s in opts],k=1)[0])
    return output[:n]

def main():
    assert json.loads((ROOT/'results/SUMMARY.json').read_text())['gate_passed']
    for s in ['ZL','IT']:shutil.copyfile(ROOT.parent/'voynich_phase47/sources'/f'{s}.txt',ROOT/'sources'/f'{s}.txt')
    zl,ze=records(ROOT/'sources/ZL.txt'); it,ie=records(ROOT/'sources/IT.txt');itdict={r['locus']:r for r in it}
    cases=[];samples=[]
    for gi,(currier,hand) in enumerate([('A','1'),('B','2')]):
        group=[r for r in zl if r['meta'].get('L')==currier and r['meta'].get('H')==hand]
        for ui,kind in enumerate(['eva','atoms']):
            fitrows,fit=select([r for r in group if r['fold']!=0],kind,3000)
            testrows,test=select([r for r in group if r['fold']==0],kind,1000)
            assert not ({r['physical_folio'] for r in fitrows}&{r['physical_folio'] for r in testrows})
            itrows=[itdict[r['locus']] for r in testrows if r['locus'] in itdict]
            ittest=[x for r in itrows for x in units(r['words'],kind)]
            sample=f'{currier}{hand}_{kind}'
            alphabet=sorted(set(fit+test+ittest));symbols={v:f'c{i:03d}' for i,v in enumerate(alphabet)}
            for family in ['manuscript','markov2']:
                fs=fit if family=='manuscript' else generate(fit,len(fit),69000+gi*100+ui)
                ts=test if family=='manuscript' else generate(fit,len(test),79000+gi*100+ui)
                directory=ROOT/'data/manuscript'/f'{sample}_{family}';directory.mkdir(parents=True,exist_ok=True)
                for name,seq in [('fit',fs),('transfer',ts)]:
                    (directory/(name+'.txt')).write_text(' '.join(symbols[x] for x in seq)+'\n')
                if family=='manuscript':
                    (directory/'transfer_IT.txt').write_text(' '.join(symbols[x] for x in ittest)+'\n')
                for li,lang in enumerate(['latin','italian']):
                    cases.append({'id':f'{sample}_{family}_{lang}','sample':sample,'family':family,'language':lang,
                                  'max_homophones':3,'solver_seed':89000+gi*100+ui*10+li,
                                  'input_directory':str(directory.relative_to(ROOT)),
                                  'fit_length':len(fs),'transfer_length':len(ts),'fit_types':len(set(fs)),
                                  'transfer_unseen':sorted(set(ts)-set(fs))})
            samples.append({'sample':sample,'currier':currier,'hand':hand,'units':kind,'symbol_to_unit':{v:k for k,v in symbols.items()},
                            'fit_loci':[r['locus'] for r in fitrows],'transfer_loci':[r['locus'] for r in testrows],
                            'transfer_IT_loci':[r['locus'] for r in itrows],
                            'transfer_IT_missing_or_uncertain':[r['locus'] for r in testrows if r['locus'] not in itdict],
                            'fit_physical_folios':sorted({r['physical_folio'] for r in fitrows}),
                            'transfer_physical_folios':sorted({r['physical_folio'] for r in testrows}),
                            'fit_units':len(fit),'transfer_units':len(test),'transfer_IT_units':len(ittest)})
    save(ROOT/'data/MANUSCRIPT_CASES.json',cases)
    save(ROOT/'data/MANUSCRIPT_SELECTION.json',{'samples':samples,'ZL_excluded_loci':ze,'IT_excluded_loci':ie,'selection_not_historically_blind':True})
    print('Prepared',len(cases),'fits from',len(samples),'selections; no manuscript optimization')

if __name__=='__main__':main()
