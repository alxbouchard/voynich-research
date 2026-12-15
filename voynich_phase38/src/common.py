from pathlib import Path
from collections import Counter
import hashlib,json,random,re
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def freeze():
    for p,h in read(ROOT/'FREEZE.json')['files'].items():assert sha(ROOT/p)==h,p


def lexica():
    original={lang:set((ROOT/'sources'/f'{lang}.txt').read_text().split()) for lang in ['italian','latin']}
    selected={lang:[] for lang in original};counts={}
    for length in range(2,15):
        groups={lang:sorted(w for w in words if len(w)==length and re.fullmatch('[a-z]+',w)) for lang,words in original.items()}
        n=min(map(len,groups.values()));counts[length]=n
        for lang,group in groups.items():
            selected[lang].extend(random.Random(380100+length).sample(group,n))
    return {lang:sorted(words) for lang,words in selected.items()},counts


def corpora():
    result={};records={}
    for corpus in ['ZL','IT']:
        records[corpus]=read(ROOT/'sources'/f'{corpus}_records.json')
        result[corpus]=Counter(r['surface'] for r in records[corpus])
    for seed in range(81,87):
        lines=[line for line in (ROOT/'sources/timm'/f'{seed}_generated_text.txt').read_text().splitlines() if line and not line.startswith('#')]
        words=' '.join(lines).split()[500:3500]
        assert len(words)==3000 and all(re.fullmatch('[a-z]+',w) for w in words)
        result[f'Timm_{seed}']=Counter(words)
    return result,records


def permutations(key):
    alphabet=sorted(set(''.join(s for out in key['rules'].values() for s in out)))
    output=[{'id':'proposed','family':'proposed','map':dict(zip(alphabet,alphabet))}]
    for family,seed0 in [('unrestricted',380200),('vowel_class',380400)]:
        for i in range(99):
            rng=random.Random(seed0+i);mapping={}
            groups=[alphabet] if family=='unrestricted' else [[c for c in alphabet if c in 'aeiou'],[c for c in alphabet if c not in 'aeiou']]
            for group in groups:
                target=group.copy();rng.shuffle(target);mapping.update(zip(group,target))
            output.append({'id':f'{family}_{i:02d}','family':family,'seed':seed0+i,'map':dict(sorted(mapping.items()))})
    return output
