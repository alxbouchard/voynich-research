"""Separate forward-DP and direct-subsequence verification; no model imports."""
from pathlib import Path
from collections import Counter,defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import hashlib,json,unicodedata as ud
ROOT=Path(__file__).resolve().parents[1]

def read(p):return json.loads(p.read_text())
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def canon(text):return ud.normalize('NFD',text.lower().translate(str.maketrans({'v':'u','j':'i','ſ':'s','æ':'ae','œ':'oe'})))
def tokenize(text,reference=False):
    chunks=[];current=''
    for c in canon(text):
        category=ud.category(c)[0]
        if category in ('L','M') or c in ('&','⁊','\uf1ac'):
            if not(reference and category=='M'):current+=c
        else:
            if current:chunks.append(current);current=''
    if current:chunks.append(current)
    return chunks
def graphemes(word):
    breaks=[i for i,c in enumerate(word) if i==0 or not ud.category(c).startswith('M')]+[len(word)]
    return [word[a:b] for a,b in zip(breaks,breaks[1:])]
def ascii_letter(s):return len(s)==1 and s in 'abcdefghijklmnopqrstuvwxyz'
def ismarked(s):return not all(ascii_letter(x) for x in graphemes(s))
def stem(unit):
    result=''
    for c in unit:
        if ascii_letter(c):result+=c;continue
        name=ud.name(c,'');v=''
        if name.startswith('COMBINING LATIN SMALL LETTER '):v=name[len('COMBINING LATIN SMALL LETTER '):]
        elif name.startswith('LATIN SMALL LETTER ') and ' WITH ' in name:v=name[len('LATIN SMALL LETTER '):].split(' WITH ')[0]
        v=canon(v)
        if ascii_letter(v):result+=v
    return result
def subseq(s,t):
    at=0
    for c in t:
        if at<len(s) and s[at]==c:at+=1
    return at==len(s)
def pairs(a,b):
    blocks=SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks();result=[];previous=None
    for block in blocks:
        if previous is not None and previous.size and block.size:
            i=previous.a+previous.size;k=previous.b+previous.size
            if block.a-i==block.b-k and 1<=block.a-i<=3:
                result.extend((i+n,k+n,a[i+n],b[k+n],'anchored') for n in range(block.a-i))
        result.extend((block.a+n,block.b+n,a[block.a+n],b[block.b+n],'equal') for n in range(block.size))
        previous=block
    return result
def forward_parse(word,clear):
    if not clear or not all(ascii_letter(c) for c in clear):return 0,None
    states={0:(1,())}
    for unit in graphemes(word):
        nxt={}
        for pos,(n,path) in states.items():
            if ascii_letter(unit):ends=[pos+1] if clear[pos:pos+1]==unit else []
            else:ends=[j for j in range(pos,min(len(clear),pos+8)+1) if subseq(stem(unit),clear[pos:j])]
            for end in ends:
                old=nxt.get(end,(0,None));count=min(2,old[0]+n)
                nxt[end]=(count,path+((unit,clear[pos:end]),) if count==1 else None)
        states=nxt
    return states.get(len(clear),(0,None))


def predict(word,model):
    if not ismarked(word):return {'status':'unchanged','candidates':[word],'accepted':word,'reason':'ordinary_letters'}
    uu=graphemes(word);values=[]
    attested=sorted(v for v,groups in model['words'].get(word,{}).items() if len(groups)>=2)
    for unit in uu:
        if ascii_letter(unit):values.append([unit])
        else:
            choices=[v for v,info in model['rules'].get(unit,{}).items() if len(info['groups'])>=2]
            if not choices:return {'status':'unmapped','candidates':attested,'accepted':None,'reason':'unmapped_sign','missing':[unit]}
            values.append(choices)
    @lru_cache(None)
    def suffix(at):
        if at==len(values):return {''}
        out=set()
        for v in values[at]:
            for rest in suffix(at+1):
                out.add(v+rest)
                if len(out)>4096:raise OverflowError
        return out
    try:possible=(suffix(0)|set(attested))-{''}
    except OverflowError:return {'status':'overflow','candidates':[],'accepted':None,'reason':'too_many_alternatives'}
    readings=sorted(possible);answer=readings[0] if len(readings)==1 else None
    return {'status':'expanded' if answer else 'abstain','candidates':readings,'accepted':answer,
            'reason':'unique_supported_expansion' if answer else 'ambiguous_or_weak_support'}


def main():
    frozen=read(ROOT/'FREEZE.json')['files']
    for rel,h in frozen.items():assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h,rel
    rows=read(ROOT/'sources/records.json');train=[r for r in rows if r['split']=='train' and r['lang'] in ['Latin','French']];test=[r for r in rows if r['split']=='test' and r['lang'] in ['Latin','French']]
    train_groups={r['group'] for r in train};test_groups={r['group'] for r in test};assert not train_groups&test_groups
    for r in rows:
        path=r['manuscript']
        if path.startswith('alto/'):g='alto_unspecified_volume'
        elif path.startswith('paramhtrs-alignement/data/'):g=path.split('/')[2]
        elif len(path.rsplit('-',1)[-1])==8 and all(c in '0123456789abcdef' for c in path.rsplit('-',1)[-1]):g=path.rsplit('-',1)[0]
        else:g=path
        assert r['group']==g
        held='/' in path or int(hashlib.sha256(('phase39:'+g).encode()).hexdigest()[:8],16)%5==0
        assert (r['split']=='test')==held
    rules=defaultdict(lambda:defaultdict(set));rc=defaultdict(Counter);words=defaultdict(lambda:defaultdict(set));ev=[];align=[]
    for r in train:
        a=tokenize(r['source']);b=tokenize(r['target'],True);pp=pairs(a,b)
        align.append({'id':r['id'],'source_tokens':len(a),'target_tokens':len(b),'aligned_tokens':len(pp)})
        for i,j,s,t,kind in pp:
            if not ismarked(s) or not all(ascii_letter(c) for c in t):continue
            n,path=forward_parse(s,t)
            if n:words[s][t].add(r['group'])
            if n!=1:continue
            changes=[[u,v] for u,v in path if not ascii_letter(u)]
            if not changes:continue
            for u,v in changes:rules[u][v].add(r['group']);rc[u][v]+=1
            ev.append({'id':r['id'],'group':r['group'],'source_index':i,'target_index':j,'source':s,'target':t,'rules':changes,'alignment':kind})
    model=read(ROOT/'development/MODEL.json')
    assert model=={'rules':{u:{v:{'groups':sorted(gs),'count':rc[u][v]} for v,gs in vv.items()} for u,vv in rules.items()},
                   'words':{s:{t:sorted(gs) for t,gs in vv.items()} for s,vv in words.items()},'fit_records':len(train),'fit_groups':len(train_groups)}
    assert ev==read(ROOT/'development/EVIDENCE.json') and align==read(ROOT/'development/ALIGNMENT.json')
    outputs=read(ROOT/'results/PREDICTIONS.json');all_types={w for r in test for w in tokenize(r['source'])};assert all_types==set(outputs)
    for w in all_types:assert predict(w,model)==outputs[w],w
    lex={w for r in train for w in tokenize(r['target'],True) if all(ascii_letter(c) for c in w)};bylen=defaultdict(list)
    for w in lex:bylen[len(w)].append(w)
    @lru_cache(None)
    def insertion_candidates(s):return {w for n in range(len(s),len(s)+3) for w in bylen[n] if subseq(s,w)}
    all_eval=[];all_counts=[];sums=defaultdict(Counter)
    for r in test:
        a=tokenize(r['source']);b=tokenize(r['target'],True);pp=pairs(a,b);paired={i:(j,t,kind) for i,j,s,t,kind in pp}
        c=Counter(tokens=len(a),target_tokens=len(b),paired_tokens=len(pp))
        for i,w in enumerate(a):
            if not ismarked(w):continue
            p=outputs[w];emitted=p['accepted'] is not None;c['marked_tokens']+=1;c['status_'+p['status']]+=1
            if emitted:c['accepted_tokens']+=1
            if i not in paired or not all(ascii_letter(x) for x in paired[i][1]):
                c['unscored_marked']+=1
                if emitted:c['unscored_accepted']+=1
                continue
            j,t,kind=paired[i];c['scored_marked']+=1;seen=w in model['words'];c['scored_seen' if seen else 'scored_unseen']+=1
            if t in p['candidates']:c['candidate_contains_truth']+=1
            hits={v for v,gs in model['words'].get(w,{}).items() if len(gs)>=2};base=next(iter(hits)) if len(hits)==1 else None
            if base is not None:c['dictionary_accepted']+=1;c['dictionary_correct' if base==t else 'dictionary_wrong']+=1
            choices=insertion_candidates(''.join(stem(u) for u in graphemes(w)))
            if choices:c['insert2_matches']+=1
            if t in choices:c['insert2_contains_truth']+=1
            if len(choices)==1:c['insert2_singleton']+=1;c['insert2_singleton_correct' if t in choices else 'insert2_singleton_wrong']+=1
            if emitted:
                correct=p['accepted']==t;c['scored_accepted']+=1;c['correct' if correct else 'wrong']+=1
                if not seen:c['accepted_unseen']+=1;c['correct_unseen' if correct else 'wrong_unseen']+=1
            all_eval.append({'id':r['id'],'group':r['group'],'lang':r['lang'],'origin':r['origin'],'source_index':i,'target_index':j,
                'source':w,'target':t,'alignment':kind,'prediction':p['accepted'],'status':p['status'],'seen_fit_word':seen,
                'candidate_count':len(p['candidates']),'truth_in_candidates':t in p['candidates'],
                'dictionary_prediction':base,'insert2_candidate_count':len(choices),'truth_in_insert2':t in choices})
        all_counts.append({'id':r['id'],'group':r['group'],'lang':r['lang'],'origin':r['origin'],**dict(c)})
        for key in ['ALL','lang:'+r['lang'],'origin:'+r['origin'],'lang_origin:'+r['lang']+':'+r['origin']]:sums[key].update(c);sums[key]['records']+=1
    assert all_eval==read(ROOT/'results/EVALUATED.json') and all_counts==read(ROOT/'results/COUNTS.json')
    summary=read(ROOT/'results/SUMMARY.json')
    for k,c in sums.items():
        expected={**dict(c),'precision_on_scored':c['correct']/c['scored_accepted'] if c['scored_accepted'] else None,
                  'coverage_on_scored':c['scored_accepted']/c['scored_marked'] if c['scored_marked'] else 0}
        assert expected==summary['stats'][k],k
    passed=all(sums['lang:'+lang]['scored_accepted']>=30 and sums['lang:'+lang]['correct']/sums['lang:'+lang]['scored_accepted']>=.95 and sums['lang:'+lang]['scored_accepted']/sums['lang:'+lang]['scored_marked']>=.2 for lang in ['Latin','French'])
    assert passed==summary['component_gate_passed']
    known={tuple(tokenize(r['source'])) for r in train}
    assert summary['test_source_duplicate_ids']==[r['id'] for r in test if tuple(tokenize(r['source'])) in known]
    assert summary['training_lexicon_types']==len(lex) and summary['predicted_source_types']==len(all_types)
    assert not summary['voynich_application_run'] and not summary['translation_validated'] and not summary['original_user_goal_achieved']
    out={'verified':True,'frozen_files':len(frozen),'training_evidence_pairs':len(ev),'training_rules':len(rules),'source_types_verified':len(all_types),
         'test_records_verified':len(test),'scored_marked_tokens_verified':len(all_eval),'component_gate_passed':passed,
         'scope':'Different parsing and lexical search implementations by same operator. Word-pair alignment definition checked, not independently philologically validated.'}
    save(ROOT/'results/verification.json',out);print(out)


if __name__=='__main__':main()
