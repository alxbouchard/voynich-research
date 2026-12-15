"""Prepare bounded, explicit controls. Never launches key recovery."""
from collections import Counter
import csv, gzip, hashlib, json, random, re, subprocess
from pathlib import Path
from build import ROOT, BUILD, JAVA

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def normalized(words,language):
    table=str.maketrans({'u':'v','w':'v','j':'i','y':'i','z':'s',**({'k':'c'} if language=='latin' else {})})
    return ''.join(re.sub(r'(.)\1+',r'\1',w.translate(table)) for w in words)

def main():
    repo=ROOT.parent
    idx=json.loads((repo/'artifacts/file_index.json').read_text())
    entry=next(e for e in idx if e['path']=='voynich_phase10/data/source_inputs.json')
    raw=gzip.decompress((repo/entry['stored_path']).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==entry['sha256']
    rows={x['case']:x for x in json.loads(raw)}
    cases=[]; provenance={'inherited_source_record':entry,'targets':{}}
    for li,(lang,case) in enumerate([('latin','Latin_Pliny'),('italian','Italian_Paradiso')]):
        words=[w for line in rows[case]['lines'] for w in line['words'] if w]
        src=ROOT/'sources'/f'{lang}_target_words.txt'
        src.write_text(' '.join(words)+'\n')
        normalized_text=normalized(words,lang)
        provenance['targets'][lang]={'phase10_case':case,'source_words_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'words':len(words),'normalized_characters':len(normalized_text),'analyst_prior_exposure':True}
        cmd=[str(JAVA/'java'),'-Xmx1g','-cp',str(BUILD/'classes')+':'+str(ROOT/'sources/upstream/src/main/resources'),'org.cryptool.ctts.cryptanalysis.AuditHarness','reference',lang.upper(),str(ROOT/'data')]
        subprocess.run(cmd,check=True)
        ref=(ROOT/'data'/f'{lang}_reference.txt').read_text()
        with (ROOT/'data'/f'{lang}_reference.tsv').open() as fh: metadata=list(csv.DictReader(fh,delimiter='\t'))
        alphabet=[x['letter'] for x in metadata]
        assert set(normalized_text)<=set(alphabet),(lang,sorted(set(normalized_text)-set(alphabet)))
        ref80={ref[i:i+80] for i in range(len(ref)-79)}
        for ci,(maxh,n) in enumerate([(1,1000),(1,3000),(3,1000),(3,3000)]):
            start=ci*(len(normalized_text)//4)+100
            fit=normalized_text[start:start+n]; transfer_start=start+n+250
            transfer=normalized_text[transfer_start:transfer_start+1000]
            assert len(fit)==n and len(transfer)==1000
            assert transfer_start+1000 <= (ci+1)*(len(normalized_text)//4)
            overlap={label:sum(txt[i:i+80] in ref80 for i in range(len(txt)-79)) for label,txt in [('fit',fit),('transfer',transfer)]}
            assert not any(overlap.values()),(lang,ci,overlap)
            caps={r['letter']:int(r['capacity'+str(maxh)]) for r in metadata}
            seed=49000+li*100+ci
            rnd=random.Random(seed)
            symbols=[f'c{i:03d}' for i in range(sum(caps.values()))];rnd.shuffle(symbols)
            key={}; byletter={}; j=0
            for letter in alphabet:
                byletter[letter]=symbols[j:j+caps[letter]]
                for symbol in byletter[letter]: key[symbol]=letter
                j+=caps[letter]
            fit_cipher=[rnd.choice(byletter[c]) for c in fit]
            transfer_cipher=[rnd.choice(byletter[c]) for c in transfer]
            name=f'{lang}_h{maxh}_n{n}'
            directory=ROOT/'data/controls'/name;directory.mkdir(parents=True,exist_ok=True)
            for label,tokens in [('fit',fit_cipher),('transfer',transfer_cipher)]:
                (directory/f'{label}.txt').write_text(' '.join(tokens)+'\n')
            truth={'key':key,'fit':fit,'transfer':transfer,'fit_start':start,'transfer_start':transfer_start,'capacity_per_letter':caps,'seed':seed}
            save(directory/'truth.json',truth)
            cases.append({'id':name,'language':lang,'max_homophones':maxh,'fit_length':n,'transfer_length':1000,'generation_seed':seed,'solver_seed':59000+li*100+ci,'reference_overlap_80grams':overlap,'fit_types':len(set(fit_cipher)),'test_unseen_types':sorted(set(transfer_cipher)-set(fit_cipher))})
    save(ROOT/'sources/TARGET_PROVENANCE.json',provenance)
    save(ROOT/'data/CASES.json',cases)
    print('Prepared',len(cases),'controls; no optimizer run')

if __name__=='__main__': main()
