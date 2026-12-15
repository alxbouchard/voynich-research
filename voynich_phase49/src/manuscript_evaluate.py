"""Describe fixed-key transfer; score compatibility is never a translation."""
from collections import Counter
import json,math,hashlib
from pathlib import Path
from build import ROOT

def value(text,counts,dim):
    known=text.replace('?','');freq=Counter(known);windows=Counter(text[i:i+5] for i in range(len(text)-4) if '?' not in text[i:i+5])
    n=sum(windows.values())
    if not known or not n:return {'score':0.,'coverage':len(known)/len(text),'valid_windows':n}
    concentration=dim*sum((v/len(known))**2 for v in freq.values())
    result=1e7*sum(v*math.log1p(counts.get(k,0)) for k,v in windows.items())/(n*concentration)
    return {'score':result,'coverage':len(known)/len(text),'valid_windows':n}

def main():
    cases=json.loads((ROOT/'data/MANUSCRIPT_CASES.json').read_text())
    spec=json.loads((ROOT/'MANUSCRIPT_PROTOCOL.json').read_text())
    selected={s['sample']:s for s in json.loads((ROOT/'data/MANUSCRIPT_SELECTION.json').read_text())['samples']}
    run=json.loads((ROOT/'results/manuscript_solver/RUN.json').read_text())
    assert len(run['outputs'])==len(cases)
    for r in run['outputs']:
        assert hashlib.sha256((ROOT/'results/manuscript_solver'/(r['id']+'.json')).read_bytes()).hexdigest()==r['sha256']
    refs={}
    for lang in ['latin','italian']:
        text=(ROOT/'data'/f'{lang}_reference.txt').read_text();refs[lang]=(Counter(text[i:i+5] for i in range(len(text)-4)),len(set(text)))
    rows=[]
    for c in cases:
        fitted=json.loads((ROOT/'results/manuscript_solver'/(c['id']+'.json')).read_text());key=fitted['key']
        row={'id':c['id'],'sample':c['sample'],'family':c['family'],'language':c['language'],'key':key,'score_calls':fitted['score_calls']}
        row['unit_key_NOT_VALIDATED']={selected[c['sample']]['symbol_to_unit'][k]:v for k,v in key.items()}
        for part in ['fit','transfer','transfer_IT']:
            path=ROOT/c['input_directory']/(part+'.txt')
            if not path.exists():continue
            tokens=path.read_text().split();decoded=''.join(key.get(t,'?') for t in tokens)
            row[part]={'decoded_NOT_TRANSLATION':decoded,**value(decoded,*refs[c['language']]),'units':len(tokens)}
        assert math.isclose(row['fit']['score'],fitted['score'],rel_tol=1e-10,abs_tol=1e-5)
        rows.append(row)
    indexed={(r['sample'],r['family'],r['language']):r for r in rows}
    comparisons=[]
    for r in rows:
        if r['family']!='manuscript':continue
        null=indexed[(r['sample'],'markov2',r['language'])]
        floor=spec['exploratory_score_floor'][r['language']]
        passed=r['transfer']['coverage']>=.95 and r['transfer']['score']>=floor and r['transfer']['score']>null['transfer']['score']
        comparisons.append({'sample':r['sample'],'language':r['language'],'manuscript_transfer_score':r['transfer']['score'],
                            'generated_transfer_score':null['transfer']['score'],'calibration_floor':floor,
                            'transfer_coverage':r['transfer']['coverage'],'passes_exploratory_screen':passed,
                            'IT_score':r.get('transfer_IT',{}).get('score'),'IT_coverage':r.get('transfer_IT',{}).get('coverage')})
    (ROOT/'results/MANUSCRIPT_OUTPUTS.json').write_text(json.dumps({'status':'NOT_TRANSLATION','rows':rows},indent=2)+'\n')
    summary={'status':'NOT_TRANSLATION','fits':len(rows),'comparisons':comparisons,
             'screen_pass_count':sum(r['passes_exploratory_screen'] for r in comparisons),'translation_validated':False,
             'scope':'Descriptive compatibility with two fixed reference corpora; one generated draw per selection, no statistical significance or meaning test.'}
    (ROOT/'results/MANUSCRIPT_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
