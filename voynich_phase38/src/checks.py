"""Development mechanical checks, not fresh decipherment validation."""
from common import ROOT,read,save,lexica
from model import readings,Lexicon,subsequence


def main():
    key=read(ROOT/'KEY.json')
    assert set(readings('cholar',key)['outputs'])=={'polar','folar','poln','foln'}
    assert set(readings('ee',key)['outputs'])=={'v','uu'}
    assert set(readings('ar',key)['outputs'])=={'n','ar'}
    assert readings('i',key)['status']=='unmapped'
    assert readings('ma',key)['status']=='unmapped'
    assert readings('ch'*14,key,cap=32)['status']=='overflow'
    toy=Lexicon(['pare','fiore','faro','mare','corvo','polo'])
    assert toy.lookup('pre')['insert2']=={'pare'}
    assert toy.lookup('pr')['vowels']=={'pare'}
    assert toy.lookup('oexfiore')['literal']==set() # No recursive prefix stripping.
    assert toy.lookup('ofiore')['literal']=={'fiore'}
    assert not subsequence('rf','faro')
    vocab,_=lexica();inverse={}
    for unit,values in key['rules'].items():
        if unit not in key['word_final_only']:
            for v in values:
                if len(v)==1 and v not in inverse:inverse[v]=unit
    controls=[]
    for lang,words in vocab.items():
        chosen=[w for w in words if len(w)>=3 and set(w)<=set(inverse)][:100]
        assert len(chosen)==100
        for w in chosen:
            cipher=''.join(inverse[c] for c in w);rr=readings(cipher,key)
            assert w in rr['outputs'],(w,cipher,rr)
            controls.append({'language':lang,'plain':w,'cipher':cipher,'reading_count':len(rr['outputs'])})
    save(ROOT/'development/CHECKS.json',{'scope':'Known-key software checks on available dictionary words, no semantic validation.','controls':controls,'passed':True})
    print({'mechanical_checks_passed':True,'known_key_roundtrips':len(controls)})


if __name__=='__main__':main()
