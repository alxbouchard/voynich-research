"""Independent checker: imports neither inference, generator nor study code."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, hashlib, json, random, re, string, unicodedata

ROOT=Path(__file__).resolve().parents[1]
ABC=string.ascii_lowercase
def read(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):return [s.split() for s in p.read_text().splitlines()]


def normalize(author):
    raw=(ROOT/'sources'/f'{author}.txt').read_text(encoding='utf-8-sig')
    lo=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*',raw,re.I).end()
    hi=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',raw,re.I).start()
    words=[];w=''
    for ch in unicodedata.normalize('NFKD',raw[lo:hi].lower()):
        if unicodedata.combining(ch):continue
        if ch in ABC:w+=ch
        elif w:words.append(w);w=''
    if w:words.append(w)
    return words


def wrap(tokens,mode):
    if mode=='eight_words':return [tokens[k:k+8] for k in range(0,len(tokens),8)]
    out=[];row=[];length=0
    for w in tokens:
        need=len(w)+(1 if row else 0)
        if row and length+need>42:out.append(row);row=[];length=0;need=len(w)
        row.append(w);length+=need
    if row:out.append(row)
    return out


def perm(rng,forbid=None):
    while True:
        items=list(ABC);rng.shuffle(items)
        d=dict(zip(ABC,items))
        if forbid is None or all(d[x]!=forbid[x] for x in ABC):return d


def reconstruct(case,source):
    rng=random.Random(case['seed'])
    base=perm(rng);special=perm(rng,dict(zip(ABC,ABC)));other=perm(rng,special)
    if case['family']=='identity':special=dict(zip(ABC,ABC))
    truth=read(ROOT/'data/answers'/case['case']/'truth.json')
    assert truth['base_key']==base and truth['fit_special']==special and truth['changed_special']==other
    assert truth['marker']==base['x']
    start=[36000,54000][case['block']]
    pieces={s:source[start+lo:start+hi] for s,lo,hi in [('fit',0,8000),('witness',8200,11200),('transfer',11400,15400)]}
    if case['family']=='nonce':
        vocabulary=sorted({''.join(rng.choices(ABC,k=rng.randint(3,8))) for _ in range(450)})[:400]
        pieces={s:rng.choices(vocabulary,k=len(w)) for s,w in pieces.items()}
    checked=0
    for stage,tokens in pieces.items():
        clear=wrap(tokens,case['layout'])
        assert clear==lines(ROOT/'data/answers'/case['case']/(stage+'.txt'))
        cipher=lines(ROOT/'data/cases'/case['case']/(stage+'.txt'))
        assert len(clear)==len(cipher)
        for row,actual in zip(clear,cipher):
            expected=[]
            for w in row:expected.append(''.join(base[x] for x in w))
            c=expected[0][0]
            family=case['family']
            if family=='prefix':expected[0]=base['x']+expected[0]
            elif family=='random_initial':expected[0]=rng.choice(ABC)+expected[0][1:]
            else:
                key=other if family=='changed_key' and stage!='fit' else special
                if family=='mixed_key':key=other if rng.random()<.25 else special
                expected[0]=key[c]+expected[0][1:]
            assert expected==actual,(case['case'],stage)
            checked+=len(row)
    return checked


def counters(ll):
    first=Counter(row[0] for row in ll)
    interior=Counter(w for row in ll for w in row[1:-1])
    tails=defaultdict(lambda:[{},{}])
    for role,counts in enumerate([first,interior]):
        for w,n in counts.items():
            if 3<=len(w)<=12:tails[w[1:]][role][w[0]]=n
    return tails,first


def anchors(tails,minimum):
    out=[]
    for tail,roles in sorted(tails.items()):
        if any(len(role)!=1 for role in roles):continue
        (s,ns),=roles[0].items();(t,nt),=roles[1].items()
        if ns>=minimum and nt>=minimum:out.append({'tail':list(tail),'source':s,'target':t,'n_initial':ns,'n_interior':nt})
    return out


def votes(aa):
    pairs=Counter((a['source'],a['target']) for a in aa)
    return {s:{t:pairs[s,t] for t in sorted({b for a,b in pairs if a==s})}
            for s in sorted({a for a,b in pairs})}


def majority(vv):
    eligible={}
    for s,row in vv.items():
        for t,n in row.items():
            if n>=3 and 5*n>=4*sum(row.values()):eligible[s]=t
    return {s:t for s,t in eligible.items() if list(eligible.values()).count(t)==1}


def splits(tails):
    out=defaultdict(list)
    for tail,(left,right) in sorted(tails.items()):
        if len(right)!=1 or next(iter(right.values()))<2:continue
        selected=sorted(s for s,n in left.items() if n>=2)
        for i in range(len(selected)):
            for j in range(i+1,len(selected)):
                out[selected[i],selected[j]].append({'tail':list(tail),'interior':next(iter(right))})
    return [{'sources':list(k),'tails':v} for k,v in sorted(out.items()) if len(v)>=3]


def check_inference(case,label):
    inp=ROOT/'data/cases'/case['case']; out=ROOT/'results'/label/case['case']
    ft,fc=counters(lines(inp/'fit.txt')); wt,wc=counters(lines(inp/'witness.txt'))
    fa=anchors(ft,2); wa=anchors(wt,1);fv=votes(fa);wv=votes(wa)
    if label=='proposed':
        candidate=majority(fv); independent=majority(wv)
        supported={s:t for s,t in candidate.items() if independent.get(s)==t}
        conflict={s:{'fit':t,'witness':independent[s]} for s,t in candidate.items() if s in independent and t!=independent[s]}
        fs,ws=splits(ft),splits(wt)
        reason='repeated_split_sources' if fs or ws else 'independent_conflict' if conflict else None
        expected_fit={'anchors':fa,'votes':fv,'candidate_map':candidate,'split_source_evidence':fs}
    else:
        proposed={s:next(iter(row)) for s,row in fv.items() if len(row)==1 and sum(row.values())>=3}
        candidate={s:t for s,t in proposed.items() if list(proposed.values()).count(t)==1}
        supported={s:t for s,t in candidate.items() if wv.get(s,{}).get(t,0)>=2}
        bad=[a for a in wa if a['source'] in candidate and candidate[a['source']]!=a['target']]
        reason='contradiction' if bad else None
        expected_fit={'anchors':fa,'candidate_map':candidate,
                      'ambiguous_sources':{s:sorted(row) for s,row in fv.items() if len(row)>1},
                      'insufficient_sources':sorted(s for s,row in fv.items() if len(row)==1 and sum(row.values())<3),
                      'noninjective_sources':sorted(s for s,t in proposed.items() if list(proposed.values()).count(t)>1)}
    n=sum(wc.values());covered=sum(v for w,v in wc.items() if w[0] in supported)
    enough=len(supported)>=3 and n>0 and 4*covered>=n
    if reason is None:reason='supported_partial_normalization' if enough else 'insufficient_support_or_coverage'
    allowed=reason=='supported_partial_normalization'; authorized=supported if allowed else {}
    assert read(out/'fit.json')==expected_fit,(case['case'],label,'fit')
    actual=read(out/'witness.json')
    assert actual['witness_anchors']==wa and actual['supported_map']==supported
    assert actual['authorized']==allowed and actual['authorized_map']==authorized
    assert actual['reason']==reason and actual['initial_tokens']==n and actual['covered_initial_tokens']==covered
    if label=='proposed':
        assert actual['votes']==wv and actual['independent_map']==independent
        assert actual['conflicts']==conflict and actual['split_source_evidence']==ws
    else:assert actual['contradictions']==bad
    ll=lines(inp/'transfer.txt'); predictions=read(out/'predictions.json'); assert len(ll)==len(predictions)
    truth=read(ROOT/'data/answers'/case['case']/'truth.json'); clear=lines(ROOT/'data/answers'/case['case']/'transfer.txt')
    errors=[];emitted=0
    for i,(line,p) in enumerate(zip(ll,predictions)):
        word=line[0];expected=[authorized[word[0]],*word[1:]] if word[0] in authorized else None
        assert p=={'id':f'{i}:0','input':list(word),'normalized':expected}
        if expected is not None:
            emitted+=1;correct=[truth['base_key'][ch] for ch in clear[i][0]]
            if expected!=correct:errors.append({'id':f'{i}:0','actual':expected,'expected':correct})
    ev=read(out/'evaluation.json'); inverse={v:k for k,v in (truth['changed_special'] if case['family']=='changed_key' else truth['fit_special']).items()}
    invalid=[{'source':s,'target':t,'expected':None if case['family'] in {'prefix','mixed_key','random_initial'} else inverse[s]}
             for s,t in authorized.items() if case['family'] in {'prefix','mixed_key','random_initial'} or inverse[s]!=t]
    success=allowed and len(authorized)>=3 and emitted>=100 and 4*emitted>=len(ll) and not errors and not invalid
    expected_ev={**case,'candidate_pairs':len(candidate),'authorized':allowed,'reason':reason,
                 'authorized_pairs':len(authorized),'initial_tokens':len(ll),'emitted_tokens':emitted,
                 'coverage':emitted/len(ll),'invalid_pairs':invalid,'wrong_tokens':len(errors),'errors':errors,'success':bool(success)}
    assert ev==expected_ev,(case['case'],label,'evaluation')
    return ev


def main():
    for path,h in read(ROOT/'FREEZE.json')['files'].items():assert digest(ROOT/path)==h,path
    protocol=read(ROOT/'PROTOCOL.json'); cases=read(ROOT/'data/CASES.json')
    assert len(cases)==84 and len({c['case'] for c in cases})==84
    books={a:normalize(a) for a in protocol['authors']}; ranges=read(ROOT/'data/SOURCE_RANGES.json')
    assert len(ranges)==6
    for r in ranges:
        start=[36000,54000][r['block']]
        assert r['source_word_count']==len(books[r['author']])
        assert r['intervals']=={s:[start+lo,start+hi] for s,lo,hi in [('fit',0,8000),('witness',8200,11200),('transfer',11400,15400)]}
    for author in books:
        intervals=sorted(v for r in ranges if r['author']==author for v in r['intervals'].values())
        assert intervals[0][0]>=35400 and all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:]))
    checked=0; rows=[]
    for c in cases:
        condition=4*protocol['authors'].index(c['author'])+2*c['block']+protocol['layouts'].index(c['layout'])
        assert c['seed']==370000+100*condition+protocol['families'].index(c['family'])
        assert c['case']==f'c{condition:02d}_{c["family"]}'
        checked+=reconstruct(c,books[c['author']])
        for label in ['proposed','baseline36']:rows.append({'algorithm':label,**check_inference(c,label)})
    summary=read(ROOT/'results/SUMMARY.json')
    for label in ['proposed','baseline36']:
        rr=[r for r in rows if r['algorithm']==label]; ss=summary[label]
        for family in protocol['families']:
            subset=[r for r in rr if r['family']==family]
            assert ss['families'][family]=={'cases':len(subset),'authorized':sum(r['authorized'] for r in subset),
                'successes':sum(r['success'] for r in subset),'emitted_tokens':sum(r['emitted_tokens'] for r in subset),
                'wrong_tokens':sum(r['wrong_tokens'] for r in subset),'invalid_pairs':sum(len(r['invalid_pairs']) for r in subset)}
        authors={a:sum(r['family']=='allography' and r['author']==a and r['success'] for r in rr) for a in protocol['authors']}
        assert authors==ss['positive_by_author']
        checks={'positive_10_of_12':ss['families']['allography']['successes']>=10,
                'positive_3_of_4_each_author':min(authors.values())>=3,
                'identity_10_of_12':ss['families']['identity']['successes']>=10,
                'zero_errors_all_cases':not any(r['wrong_tokens'] or r['invalid_pairs'] for r in rr)}
        checks.update({f+'_complete_abstention':ss['families'][f]['authorized']==0 for f in ['changed_key','mixed_key','prefix','random_initial']})
        assert checks==ss['gate_checks'] and all(checks.values())==ss['gate_passed']
    assert not summary['proposed']['gate_passed'] and not summary['manuscript']['run']
    assert not (ROOT/'results/manuscript').exists()
    fields=['algorithm','case','family','author','block','layout','candidate_pairs','authorized','reason','authorized_pairs','initial_tokens','emitted_tokens','coverage','wrong_tokens','success']
    with (ROOT/'RESULTATS.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n');writer.writeheader();writer.writerows(rows)
    evidence=[]
    for r in rows:
        if not r['wrong_tokens']:continue
        truth=read(ROOT/'data/answers'/r['case']/'truth.json'); inverse={v:k for k,v in truth['base_key'].items()}
        clear=lines(ROOT/'data/answers'/r['case']/'transfer.txt')
        evidence.append({'algorithm':r['algorithm'],'case':r['case'],
            'scope':'Post-hoc explanation using known answers; never fed back into frozen rules.',
            'errors':[{'id':e['id'],'correct_plaintext':clear[int(e['id'].split(':')[0])][0],
                       'wrong_output_back_in_plaintext_for_explanation_only':''.join(inverse[ch] for ch in e['actual'])} for e in r['errors']]})
    save(ROOT/'results/DIAGNOSTIC_POSTHOC.json',evidence)
    result={'verified':True,'frozen_files':len(read(ROOT/'FREEZE.json')['files']),
            'cases':len(cases),'algorithm_evaluations':len(rows),'cipher_word_occurrences_reconstructed':checked,
            'initial_predictions_checked':sum(r['initial_tokens'] for r in rows),
            'emitted_predictions_checked':sum(r['emitted_tokens'] for r in rows),
            'manuscript_inference_run':False,'translation_validated':False,
            'scope':'Separate implementation by the same operator, not external independent expertise.'}
    save(ROOT/'results/verification.json',result);print(result)


if __name__=='__main__':main()
