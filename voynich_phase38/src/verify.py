"""Independent forward-index check; imports no experimental model or runner."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
import csv,hashlib,json,random,re
ROOT=Path(__file__).resolve().parents[1]
MODES=('literal','vowels','insert2');PREFIXES=('o','qo','d','ex','ol')
def read(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')


def decode(word,key):
    # Forward chart rather than the model's recursive suffix expansion.
    chart=[set() for _ in range(len(word)+1)];chart[0].add('')
    for start in range(len(word)):
        for unit,values in key['rules'].items():
            end=start+len(unit)
            if word[start:end]!=unit:continue
            if unit in key['word_final_only'] and end!=len(word):continue
            for pre in chart[start]:
                for value in values:chart[end].add(pre+value)
    return sorted(chart[-1])


def forward_index(words):
    indexes={mode:defaultdict(set) for mode in MODES}
    for word in words:
        indexes['literal'][word].add(word)
        # Build all observations obtained by deleting only vowels from a clear word.
        vowels=[i for i,c in enumerate(word) if c in 'aeiou']
        for n in range(len(vowels)+1):
            for positions in combinations(vowels,n):
                deleted=set(positions)
                visible=''.join(c for i,c in enumerate(word) if i not in deleted)
                indexes['vowels'][visible].add(word)
        # Independently construct every zero-, one-, or two-deletion observation.
        for n in range(3):
            for positions in combinations(range(len(word)),n):
                deleted=set(positions)
                visible=''.join(c for i,c in enumerate(word) if i not in deleted)
                indexes['insert2'][visible].add(word)
    return indexes


def candidates(strings,indexes,cache):
    out={mode:set() for mode in MODES}
    for s in strings:
        if s not in cache:
            forms=[s]+[s[len(prefix):] for prefix in PREFIXES if s[:len(prefix)]==prefix and len(s)>len(prefix)]
            cache[s]={mode:set().union(*(idx.get(form,set()) for form in forms)) for mode,idx in indexes.items()}
        for mode in MODES:out[mode].update(cache[s][mode])
    return out


def main():
    frozen=read(ROOT/'FREEZE.json')['files']
    for name,h in frozen.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
    vocab=read(ROOT/'data/LEXICA.json');sources={l:set((ROOT/'sources'/f'{l}.txt').read_text().split()) for l in ['italian','latin']}
    expected={l:[] for l in sources}
    for length in range(2,15):
        groups={l:sorted(w for w in words if len(w)==length and re.fullmatch('[a-z]+',w)) for l,words in sources.items()}
        n=min(len(v) for v in groups.values());assert vocab['length_counts_each'][str(length)]==n
        for l,group in groups.items():expected[l].extend(random.Random(380100+length).sample(group,n))
    assert {l:sorted(v) for l,v in expected.items()}==vocab['words']
    cc={};records={}
    for c in ['ZL','IT']:
        rr=read(ROOT/'sources'/f'{c}_records.json');records[c]=rr
        assert len({r['id'] for r in rr})==len(rr)
        cc[c]=Counter(r['surface'] for r in rr)
    for seed in range(81,87):
        words=[]
        for line in (ROOT/'sources/timm'/f'{seed}_generated_text.txt').read_text().splitlines():
            if line and line[0]!='#':words.extend(line.split())
        cc[f'Timm_{seed}']=Counter(words[500:3500]);assert sum(cc[f'Timm_{seed}'].values())==3000
    assert {c:dict(counts) for c,counts in cc.items()}==read(ROOT/'data/CORPUS_COUNTS.json')
    key=read(ROOT/'KEY.json');actual_base=read(ROOT/'data/READINGS.json');base={}
    words=sorted(set().union(*cc.values()));assert set(words)==set(actual_base)
    for w in words:
        base[w]=decode(w,key);assert len(base[w])<=4096
        assert actual_base[w]=={'status':'parsed' if base[w] else 'unmapped','outputs':base[w]},w
    for item in read(ROOT/'development/CHECKS.json')['controls']:
        assert item['plain'] in decode(item['cipher'],key)
    all_keys=read(ROOT/'data/KEYS.json');alphabet=sorted(set(''.join(s for vv in key['rules'].values() for s in vv)))
    assert len(all_keys)==199
    for i,k in enumerate(all_keys):
        assert set(k['map'])==set(k['map'].values())==set(alphabet)
        if i==0:assert k['id']=='proposed' and all(a==b for a,b in k['map'].items());continue
        seed=(380200+i-1) if i<=99 else (380400+i-100)
        assert k['seed']==seed;rng=random.Random(seed);expected_map={}
        groups=[alphabet] if i<=99 else [[c for c in alphabet if c in 'aeiou'],[c for c in alphabet if c not in 'aeiou']]
        for group in groups:
            target=group.copy();rng.shuffle(target);expected_map.update(zip(group,target))
        assert expected_map==k['map']
    indexes={l:forward_index(v) for l,v in vocab['words'].items()}
    saved=read(ROOT/'results/SCORES.json');lookup={(r['key'],r['corpus'],r['language'],r['mode']):r for r in saved}
    assert len(saved)==len(lookup)==9552
    actual=read(ROOT/'results/PROPOSED_WORDS.json');members={w:[(c,count[w]) for c,count in cc.items() if count[w]] for w in words}
    proposed_counts={};count_keys=['matched_tokens','matched_types','singleton_tokens','singleton_types','ambiguous_tokens','ambiguous_types']
    for ki,k in enumerate(all_keys):
        table=str.maketrans(k['map']);stats=defaultdict(Counter);cache={l:{} for l in indexes}
        for w in words:
            if not base[w]:assert ki!=0 or w not in actual;continue
            strings=[s.translate(table) for s in base[w]]
            if ki==0:assert actual[w]['readings']==strings
            for lang,index in indexes.items():
                found=candidates(strings,index,cache[lang])
                for mode,hits in found.items():
                    if ki==0:
                        assert actual[w]['candidates'][lang][mode]=={'count':len(hits),'examples':sorted(hits)[:20],'examples_truncated':len(hits)>20}
                        proposed_counts[w,lang,mode]=len(hits)
                    for c,n in members[w]:
                        s=stats[c,lang,mode]
                        if hits:s['matched_tokens']+=n;s['matched_types']+=1
                        if len(hits)==1:s['singleton_tokens']+=n;s['singleton_types']+=1
                        if len(hits)>1:s['ambiguous_tokens']+=n;s['ambiguous_types']+=1
        for c in cc:
            for lang in indexes:
                for mode in MODES:
                    row=lookup[k['id'],c,lang,mode]
                    assert all(row[field]==stats[c,lang,mode][field] for field in count_keys),(k['id'],c,lang,mode)
                    assert row['tokens']==sum(cc[c].values()) and row['types']==len(cc[c])
                    assert row['token_rate']==row['matched_tokens']/row['tokens']
        if ki%25==0:print({'independently_verified_keys':ki+1},flush=True)
    summary=read(ROOT/'results/SUMMARY.json')
    for c,count in cc.items():
        assert summary['coverage'][c]=={'tokens':sum(count.values()),'types':len(count),
            'parsed_tokens':sum(n for w,n in count.items() if base[w]),'parsed_types':sum(bool(base[w]) for w in count),
            'ambiguous_literal_tokens':sum(n for w,n in count.items() if len(base[w])>1),'overflow_tokens':0}
    for r in summary['proposed_rankings']:
        row=lookup['proposed',r['corpus'],r['language'],r['mode']]
        assert all(r[k]==v for k,v in row.items())
        rivals=[q for q in saved if q['family']==r['rival_family'] and all(q[x]==r[x] for x in ['corpus','language','mode'])]
        rates=[q['token_rate'] for q in rivals]
        assert r['rivals']==99 and r['rivals_equal_or_better']==sum(q['matched_tokens']>=r['matched_tokens'] for q in rivals)
        assert r['rival_min']==min(rates) and r['rival_max']==max(rates) and r['rival_mean']==sum(rates)/99
    for r in read(ROOT/'results/GROUPS.json'):
        subset=[x for x in records[r['corpus']] if (str(x['role']) if r['groupfield']=='role' else x['meta']['L'])==r['value']]
        ns=[proposed_counts.get((x['surface'],r['language'],r['mode']),0) for x in subset]
        assert r['tokens']==len(ns) and r['matched']==sum(n>0 for n in ns) and r['singleton']==sum(n==1 for n in ns) and r['ambiguous']==sum(n>1 for n in ns)
    sample=read(ROOT/'results/F1R_UNVALIDATED.json');source=[r for r in records['ZL'] if r['page']=='f1r']
    assert len(sample)==len(source)
    for a,b in zip(sample,source):
        assert a=={**b,'audit':actual.get(b['surface'],{'status':actual_base[b['surface']]['status']})}
    with (ROOT/'RESULTATS.csv').open(newline='') as f:
        csv_rows=list(csv.DictReader(f));assert len(csv_rows)==len(saved)
        for a,b in zip(csv_rows,saved):assert all(a[k]==str(v) for k,v in b.items())
    assert summary['keys']==199 and summary['score_rows']==9552 and summary['lexicon_types_each']==7030
    assert not summary['translation_validated'] and not summary['goal_achieved']
    out={'verified':True,'frozen_files':len(frozen),'word_types_decoded_independently':len(words),
         'keys_checked':199,'score_rows_checked':9552,'lexical_rankings_checked':len(summary['proposed_rankings']),
         'known_key_roundtrips_checked':200,'f1r_records_checked':len(sample),
         'independence':'Different algorithm by same operator; no external paleographic or linguistic verification.',
         'translation_validated':False}
    save(ROOT/'results/verification.json',out);print(out,flush=True)


if __name__=='__main__':main()
