"""Post-search evaluation: all eight fitted keys must already be frozen on disk."""
from collections import Counter
import hashlib, json, math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load(path): return json.loads(path.read_text())
def save(path,value): path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def score(text,counts,dim):
    n=len(text); freq=Counter(text)
    assert '?' not in text and n>=5
    ic=dim*sum((c/n)**2 for c in freq.values())
    return 1e7*sum(math.log1p(counts.get(text[i:i+5],0)) for i in range(n-4))/((n-4)*ic)

def compare(output,truth):
    assert len(output)==len(truth)
    errors=[{'index':i,'expected':b,'recovered':a} for i,(a,b) in enumerate(zip(output,truth)) if a!=b]
    return {'characters':len(truth),'correct':len(truth)-len(errors),'accuracy':1-len(errors)/len(truth),'errors':errors}

def main():
    cases=load(ROOT/'data/CASES.json');run=load(ROOT/'results/solver/RUN.json')
    assert sorted(x['id'] for x in run['outputs'])==sorted(x['id'] for x in cases)
    for row in run['outputs']:
        assert hashlib.sha256((ROOT/'results/solver'/(row['id']+'.json')).read_bytes()).hexdigest()==row['output_sha256']
    counts={}; dims={}
    for lang in ['latin','italian']:
        ref=(ROOT/'data'/f'{lang}_reference.txt').read_text()
        counts[lang]=Counter(ref[i:i+5] for i in range(len(ref)-4));dims[lang]=len(set(ref))
    results=[]
    for c in cases:
        directory=ROOT/'data/controls'/c['id']
        truth=load(directory/'truth.json');result=load(ROOT/'results/solver'/(c['id']+'.json'))
        tokens={s:(directory/(s+'.txt')).read_text().split() for s in ['fit','transfer']}
        candidate={s:''.join(result['key'].get(t,'?') for t in ts) for s,ts in tokens.items()}
        assert candidate['fit']==result['fit_decoded']
        for s,ts in tokens.items(): assert ''.join(truth['key'][t] for t in ts)==truth[s]
        row={'id':c['id'],'language':c['language'],'max_homophones':c['max_homophones'],
             'fit':compare(candidate['fit'],truth['fit']), 'transfer':compare(candidate['transfer'],truth['transfer']),
             'decoded_transfer':candidate['transfer'], 'score_calls':result['score_calls'],
             'key_types_observed':len(result['key']),
             'key_types_correct':sum(p==truth['key'][s] for s,p in result['key'].items()),
             'key_errors':{s:{'expected':truth['key'][s],'recovered':p} for s,p in result['key'].items() if p!=truth['key'][s]}}
        candidate_score=score(candidate['fit'],counts[c['language']],dims[c['language']])
        true_score=score(truth['fit'],counts[c['language']],dims[c['language']])
        assert math.isclose(candidate_score,result['score'],rel_tol=1e-10,abs_tol=1e-5)
        row.update(candidate_score_python=candidate_score,true_key_score_python=true_score,
                   candidate_score_java=result['score'],
                   true_key_scores_higher=true_score>candidate_score+1e-5)
        row['passed']=row['fit']['accuracy']>=.95 and row['transfer']['accuracy']>=.95
        results.append(row)
    summary={'status':'NOT_TRANSLATION','cases':len(results),'passed':sum(r['passed'] for r in results),
             'gate_passed':all(r['passed'] for r in results),
             'fit_correct':sum(r['fit']['correct'] for r in results),'fit_characters':sum(r['fit']['characters'] for r in results),
             'transfer_correct':sum(r['transfer']['correct'] for r in results),'transfer_characters':sum(r['transfer']['characters'] for r in results),
             'manuscript_run':False,'translation_validated':False,
             'rows':[{k:r[k] for k in ['id','passed','key_types_observed','key_types_correct','true_key_scores_higher','candidate_score_python','true_key_score_python']}|{'fit_accuracy':r['fit']['accuracy'],'transfer_accuracy':r['transfer']['accuracy']} for r in results]}
    save(ROOT/'results/EVALUATION.json',{'scope':'All solver outputs completed before truth-based evaluation; no key chosen on accuracy.','rows':results})
    save(ROOT/'results/SUMMARY.json',summary)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
