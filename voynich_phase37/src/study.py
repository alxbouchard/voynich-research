"""Frozen inference, followed by known-answer evaluation and a manuscript gate."""
from collections import defaultdict
import hashlib
from common import ROOT, read, save, sha, load_lines, freeze
import model
import baseline36

NEGATIVE = {'changed_key', 'prefix', 'mixed_key', 'random_initial'}
NO_SINGLE_MAP = {'prefix', 'mixed_key', 'random_initial'}


def solve(algorithm, inputs, out):
    trained = algorithm.fit(algorithm.observations(load_lines(inputs/'fit.txt')))
    save(out/'fit.json', trained)
    fit_hash = sha(out/'fit.json')
    auth = algorithm.witness(trained, algorithm.observations(load_lines(inputs/'witness.txt')))
    save(out/'witness.json', auth)
    witness_hash = sha(out/'witness.json')
    predictions = algorithm.predict(auth, algorithm.observations(load_lines(inputs/'transfer.txt')))
    save(out/'predictions.json', predictions)
    assert sha(out/'fit.json') == fit_hash and sha(out/'witness.json') == witness_hash
    return trained, auth, predictions


def evaluate(case, trained, auth, pp):
    answers = ROOT/'data/answers'/case['case']
    truth = read(answers/'truth.json')
    clear = load_lines(answers/'transfer.txt')
    base = truth['base_key']
    active = truth['changed_special'] if case['family'] == 'changed_key' else truth['fit_special']
    expected_map = {v:k for k,v in active.items()}
    invalid = [{'source':s, 'target':t, 'expected': expected_map[s] if case['family'] not in NO_SINGLE_MAP else None}
               for s,t in auth['authorized_map'].items()
               if case['family'] in NO_SINGLE_MAP or expected_map[s] != t]
    errors = []
    emitted = [p for p in pp if p['normalized'] is not None]
    for p in emitted:
        i,j = map(int,p['id'].split(':')); assert j == 0
        expected = [base[c] for c in clear[i][0]]
        if p['normalized'] != expected:
            errors.append({'id':p['id'], 'actual':p['normalized'], 'expected':expected})
    eligible = auth['authorized'] and len(auth['authorized_map']) >= 3 and len(emitted) >= 100 and 4*len(emitted) >= len(pp)
    return {**case, 'candidate_pairs':len(trained['candidate_map']),
            'authorized': auth['authorized'], 'reason':auth['reason'],
            'authorized_pairs':len(auth['authorized_map']), 'initial_tokens':len(pp),
            'emitted_tokens':len(emitted), 'coverage':len(emitted)/len(pp),
            'invalid_pairs':invalid, 'wrong_tokens':len(errors), 'errors':errors,
            'success':bool(eligible and not invalid and not errors)}


def summarize(results):
    p = read(ROOT/'PROTOCOL.json')
    families = {f:{'cases':sum(r['family']==f for r in results),
                   'authorized':sum(r['family']==f and r['authorized'] for r in results),
                   'successes':sum(r['family']==f and r['success'] for r in results),
                   'emitted_tokens':sum(r['emitted_tokens'] for r in results if r['family']==f),
                   'wrong_tokens':sum(r['wrong_tokens'] for r in results if r['family']==f),
                   'invalid_pairs':sum(len(r['invalid_pairs']) for r in results if r['family']==f)}
                for f in p['families']}
    by_author = {a:sum(r['family']=='allography' and r['author']==a and r['success'] for r in results)
                 for a in p['authors']}
    checks = {'positive_10_of_12': families['allography']['successes'] >= 10,
              'positive_3_of_4_each_author':min(by_author.values())>=3,
              'identity_10_of_12':families['identity']['successes']>=10,
              'zero_errors_all_cases':not any(r['wrong_tokens'] or r['invalid_pairs'] for r in results)}
    checks.update({f+'_complete_abstention':families[f]['authorized']==0 for f in sorted(NEGATIVE)})
    return {'families':families,'positive_by_author':by_author,'gate_checks':checks,'gate_passed':all(checks.values())}


def manuscript(gate):
    if not gate:
        return {'run':False,'reason':'Complete calibration gate failed. Input bytes hashed for integrity, but no manuscript inference run.', 'translation_validated':False}
    outputs=[]
    for corpus in ['ZL','IT']:
        records=read(ROOT/'sources'/(corpus+'_records.json'))
        for units in ['atoms','eva']:
            groups=defaultdict(lambda:[[],[],[]])
            for r in records:
                if r['role'] or r['kind'].startswith('@') or '<->' in r['raw'] or '<~>' in r['raw']:continue
                if r['id'].split(':')[1]!='0' or r['folio'] in ['f85','f86']:continue
                lang,hand=r['meta']['L'],r['meta']['H']
                if lang not in ['A','B'] or hand in ['?','@']:continue
                fold=int(hashlib.sha256(r['folio'].encode()).hexdigest(),16)%3
                groups[lang,hand][fold].append({'id':r['id'],'word':r['atoms'] if units=='atoms' else list(r['surface']),
                                              'initial':r['first'],'last':r['last']})
            for (lang,hand),folds in sorted(groups.items()):
                ident=f'{corpus}_{units}_{lang}_{hand}'
                counts=[sum(r['initial'] for r in rows) for rows in folds]
                item={'id':ident,'initial_counts':counts,'translation_validated':False}
                if min(counts)<100:
                    outputs.append({**item,'run':False,'reason':'fewer_than_100_initials_in_a_fold'});continue
                m=model.fit(folds[0]); a=model.witness(m,folds[1]); pp=model.predict(a,folds[2])
                recheck=model.witness(m,folds[2])
                save(ROOT/'results/manuscript'/f'{ident}.json',{'fit':m,'witness':a,'predictions':pp,'transfer_check':recheck})
                outputs.append({**item,'run':True,'authorized_map':a['authorized_map'],
                                'emitted_tokens':sum(p['normalized'] is not None for p in pp),
                                'transfer_check_authorized_map':recheck['authorized_map']})
    return {'run':True,'groups':outputs,'historically_blind':False,'translation_validated':False,
            'scope':'Exploratory relative-unit normalization only; no phonetics or word meaning.'}


def main():
    freeze()
    assert not (ROOT/'results/SUMMARY.json').exists()
    results={'proposed':[],'baseline36':[]}
    for case in read(ROOT/'data/CASES.json'):
        solved={}
        for label,algorithm in [('proposed',model),('baseline36',baseline36)]:
            solved[label]=solve(algorithm,ROOT/'data/cases'/case['case'],ROOT/'results'/label/case['case'])
        # Both algorithms have persisted their predictions before any answer is read.
        for label,values in solved.items():
            e=evaluate(case,*values)
            save(ROOT/'results'/label/case['case']/'evaluation.json',e)
            results[label].append(e)
    summary={label:summarize(rr) for label,rr in results.items()}
    summary.update({'boundary':'NOT_TRANSLATION','translation_validated':False,
                    'manuscript':manuscript(summary['proposed']['gate_passed'])})
    save(ROOT/'results/SUMMARY.json',summary)
    print(summary)


if __name__=='__main__':main()
