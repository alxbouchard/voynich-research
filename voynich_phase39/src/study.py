from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
import hashlib,json
from model import anchored_pairs,expand,marked,regular,tokens,units,visible
ROOT=Path(__file__).resolve().parents[1]


def save(path,obj):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def read(path):return json.loads(path.read_text())


def lexical_index(rows):
    words={w for r in rows for w in tokens(r['target'],True) if all('a'<=c<='z' for c in w)}
    idx=defaultdict(set)
    for w in words:
        for n in range(3):
            for positions in combinations(range(len(w)),n):
                deleted=set(positions);idx[''.join(c for i,c in enumerate(w) if i not in deleted)].add(w)
    return words,idx


def main():
    assert not (ROOT/'results/SUMMARY.json').exists(),'Refuse to overwrite existing study'
    for rel,h in read(ROOT/'FREEZE.json')['files'].items():assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h,rel
    rows=read(ROOT/'sources/records.json');fitrows=[r for r in rows if r['split']=='train' and r['lang'] in ['Latin','French']]
    test=[r for r in rows if r['split']=='test' and r['lang'] in ['Latin','French']]
    assert not ({r['group'] for r in fitrows}&{r['group'] for r in test})
    training_source_sequences={tuple(tokens(r['source'])) for r in fitrows}
    duplicate_ids=[r['id'] for r in test if tuple(tokens(r['source'])) in training_source_sequences]
    model=read(ROOT/'development/MODEL.json')
    words,index=lexical_index(fitrows)
    observed=sorted({w for r in test for w in tokens(r['source'])})
    # Predictions are constructed before reading any held-out target in evaluation.
    predictions={w:expand(w,model) for w in observed}
    save(ROOT/'results/PREDICTIONS.json',predictions)
    evaluated=[];stats=defaultdict(Counter);source_counts=[]
    for r in test:
        a,b,pairs=anchored_pairs(r['source'],r['target']);pairmap={i:(j,src,tgt,kind) for i,j,src,tgt,kind in pairs}
        groups=['ALL','lang:'+r['lang'],'origin:'+r['origin'],'lang_origin:'+r['lang']+':'+r['origin']]
        counter=Counter(tokens=len(a),target_tokens=len(b),paired_tokens=len(pairs))
        for i,w in enumerate(a):
            if not marked(w):continue
            counter['marked_tokens']+=1;pred=predictions[w]
            counter['status_'+pred['status']]+=1
            accepted=pred['accepted']
            if accepted is not None:counter['accepted_tokens']+=1
            pair=pairmap.get(i)
            if pair is None or not all('a'<=c<='z' for c in pair[2]):
                counter['unscored_marked']+=1
                if accepted is not None:counter['unscored_accepted']+=1
                continue
            j,src,truth,kind=pair;counter['scored_marked']+=1
            known=w in model['words'];counter['scored_seen' if known else 'scored_unseen']+=1
            if truth in pred['candidates']:counter['candidate_contains_truth']+=1
            whole={v for v,gs in model['words'].get(w,{}).items() if len(gs)>=2}
            baseline=next(iter(whole)) if len(whole)==1 else None
            if baseline is not None:
                counter['dictionary_accepted']+=1;counter['dictionary_correct' if baseline==truth else 'dictionary_wrong']+=1
            # Deliberately erase abbreviation marks; two-insertion lexical baseline.
            skeleton=''.join(visible(u) for u in units(w));lex=index.get(skeleton,set())
            if lex:counter['insert2_matches']+=1
            if truth in lex:counter['insert2_contains_truth']+=1
            if len(lex)==1:
                counter['insert2_singleton']+=1;counter['insert2_singleton_correct' if truth in lex else 'insert2_singleton_wrong']+=1
            if accepted is not None:
                correct=accepted==truth;counter['scored_accepted']+=1
                counter['correct' if correct else 'wrong']+=1
                if not known:counter['accepted_unseen']+=1;counter['correct_unseen' if correct else 'wrong_unseen']+=1
            evaluated.append({'id':r['id'],'group':r['group'],'lang':r['lang'],'origin':r['origin'],
                'source_index':i,'target_index':j,'source':w,'target':truth,'alignment':kind,
                'prediction':accepted,'status':pred['status'],'seen_fit_word':known,
                'candidate_count':len(pred['candidates']),'truth_in_candidates':truth in pred['candidates'],
                'dictionary_prediction':baseline,'insert2_candidate_count':len(lex),'truth_in_insert2':truth in lex})
        source_counts.append({'id':r['id'],'group':r['group'],'lang':r['lang'],'origin':r['origin'],**dict(counter)})
        for group in groups:stats[group].update(counter);stats[group]['records']+=1
    summary_stats={}
    for group,c in sorted(stats.items()):
        summary_stats[group]={**dict(c),'precision_on_scored':c['correct']/c['scored_accepted'] if c['scored_accepted'] else None,
                              'coverage_on_scored':c['scored_accepted']/c['scored_marked'] if c['scored_marked'] else 0}
    passed=all(summary_stats['lang:'+l]['scored_accepted']>=30
               and (summary_stats['lang:'+l]['precision_on_scored'] or 0)>=.95
               and summary_stats['lang:'+l]['coverage_on_scored']>=.20 for l in ['Latin','French'])
    summary={'boundary':'NOT_TRANSLATION','training_records':len(fitrows),'test_records':len(test),
             'training_groups':len({r['group'] for r in fitrows}),'test_groups':len({r['group'] for r in test}),
             'training_lexicon_types':len(words),'predicted_source_types':len(observed),'stats':summary_stats,
             'test_source_duplicate_ids':duplicate_ids,
             'component_gate_passed':passed,'gate_scope':'Inferred anchored word pairs only, not whole-document transcription or unknown-key decipherment.',
             'unscored_predictions_block_full_validation':bool(stats['ALL']['unscored_accepted']),
             'voynich_application_run':False,'translation_validated':False,'original_user_goal_achieved':False}
    save(ROOT/'results/EVALUATED.json',evaluated);save(ROOT/'results/COUNTS.json',source_counts)
    save(ROOT/'results/SUMMARY.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
