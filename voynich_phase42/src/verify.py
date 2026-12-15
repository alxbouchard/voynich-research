"""Independent source parser and all-pair arithmetic verification of phase42.

Does not import study.py. Verifies the published negative result, rather than
serving as a general replacement search engine. Uses integer Bezout certificates
to exclude all nontrivial modular periods in every reconstructed count case.
"""
import hashlib
import itertools
import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    return json.loads((ROOT / name).read_text())

def source_rows(name):
    loci = {}
    for line in (ROOT / 'sources' / (name + '.txt')).read_text().splitlines():
        if not line.startswith('<f49v.'):
            continue
        header, sep, content = line.partition('>')
        assert sep
        locus, loc_type = header[1:].split(',')
        number = int(locus.split('.')[1])
        assert number not in loci
        assert loc_type.endswith('L0' if number % 2 else 'P0')
        loci[number] = content.strip()
    assert sorted(loci) == list(range(1,53))
    return [dict(row=i, margin_locus=2*i-1, text_locus=2*i,
                 symbol=loci[2*i-1], raw_text=loci[2*i],
                 paragraph_start='<%>' in loci[2*i]) for i in range(1,27)]

def expand(text):
    """Scan markup explicitly; combine alternative readings as a product."""
    variants=['']; i=0
    while i < len(text):
        c=text[i]
        if c=='<':
            j=text.index('>',i)
            if text[i:j+1]=='<->': variants=[s+'.' for s in variants]
            i=j+1
        elif c=='[':
            j=text.index(']',i)
            alternatives=text[i+1:j].split(':')
            assert all(not any(k in a for k in '[]<>') for a in alternatives)
            variants=[s+a for s in variants for a in alternatives]
            i=j+1
        elif c in "{}'":
            i+=1
        else:
            variants=[s+c for s in variants]
            i+=1
    return variants

def piece_count(text, benches):
    i=0; n=0
    while i<len(text):
        c=text[i]
        if c=='@':
            j=text.index(';',i)
            assert text[i+1:j].isdigit()
            i=j+1
        elif benches and text[i:i+3] in ('ckh','cth','cph','cfh'):
            i+=3
        elif benches and text[i:i+2] in ('ch','sh'):
            i+=2
        else:
            assert c.isascii() and (c.isalpha() or c in '?*'),text
            i+=1
        n+=1
    return n

def options(text, metric):
    result=set()
    for expanded in expand(text):
        pieces=expanded.replace(',','.').split('.')
        # Every comma is between nonempty pieces in this source subset. Thus
        # its independent binary decision changes the word count by exactly1.
        assert all(pieces)
        if metric=='words':
            certain=expanded.count('.')+1
            result.update(range(certain,certain+expanded.count(',')+1))
        else:
            result.add(sum(piece_count(p,metric=='bench_units') for p in pieces))
    return sorted(result)

def measures(vector, mode, starts):
    if mode in ('row_index','local'): return list(vector)
    # Prefix sums are sliced at paragraph starts instead of incrementally reset.
    prefixes=[0]
    for value in vector: prefixes.append(prefixes[-1]+value)
    indices=[i for i,b in enumerate(starts) if b]
    values=[]
    for i in range(len(vector)):
        origin=max(j for j in indices if j<=i) if mode.startswith('paragraph') else 0
        endpoint=i if mode.endswith('before') else i+1
        values.append(prefixes[endpoint]-prefixes[origin])
    return values

def normalized(rows, fp, r_alias):
    mapping={'?':None}
    if fp: mapping['f']='p'
    if r_alias: mapping['@192;']='r'
    return [mapping.get(row['symbol'],row['symbol']) for row in rows]

def egcd(a,b):
    old_r,r=a,b; old_s,s=1,0; old_t,t=0,1
    while r:
        q=old_r//r
        old_r,r=r,old_r-q*r
        old_s,s=s,old_s-q*s
        old_t,t=t,old_t-q*t
    return old_r,old_s,old_t

def all_pair_certificate(values, symbols):
    pairs=[(i,j,abs(values[i]-values[j])) for i in range(len(values))
           for j in range(i+1,len(values)) if symbols[i] is not None and symbols[i]==symbols[j]]
    g=math.gcd(*(d for _,_,d in pairs))
    selected=[]; coefficients=[]; running=0
    for i,j,d in pairs:
        new,x,y=egcd(running,d)
        if new!=running:
            coefficients=[c*x for c in coefficients]+[y]
            selected.append((i,j,d)); running=new
        if running==1: break
    assert running==g
    assert sum(c*d for c,(_,_,d) in zip(coefficients,selected))==g
    return g,{'pairs':selected,'coefficients':coefficients},len(pairs)

def direct_period(values,symbols,m):
    residues={}
    for value,s in zip(values,symbols):
        if s is None: continue
        residue=value % m
        if s in residues and residues[s]!=residue: return False
        residues[s]=residue
    return True

def main():
    frozen=load('FREEZE.json')['files']
    for name,digest in frozen.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    rows={s:source_rows(s) for s in ('ZL','IT')}
    assert rows==load('results/ROWS.json')
    opts={s:{metric:[options(r['raw_text'],metric) for r in rs]
             for metric in ('words','eva_codes','bench_units')} for s,rs in rows.items()}
    assert opts==load('results/COUNT_OPTIONS.json')
    analyses=load('results/ANALYSIS.json'); summary=load('results/SUMMARY.json')
    case_hash=hashlib.sha256(); proof_hash=hashlib.sha256()
    families=0; cases=0; pairs_checked=0; direct_checks=0
    for source,rs in rows.items():
        starts=[r['paragraph_start'] for r in rs]
        assert [i+1 for i,b in enumerate(starts) if b]==[1,14,18]
        for metric in ('rows','words','eva_codes','bench_units'):
            modes=('row_index',) if metric=='rows' else ('local','page_before','page_after','paragraph_before','paragraph_after')
            for mode in modes:
                for fp,r_alias in itertools.product((False,True),repeat=2):
                    entry=analyses[families]; families+=1
                    assert (entry['source'],entry['metric'],entry['mode'],entry['merge_fp'],entry['merge_r_192'])==(source,metric,mode,fp,r_alias)
                    symbols=normalized(rs,fp,r_alias)
                    vectors=[tuple(range(1,27))] if metric=='rows' else itertools.product(*opts[source][metric])
                    count=0; histogram={}
                    for vector in vectors:
                        values=measures(vector,mode,starts)
                        g,certificate,npairs=all_pair_certificate(values,symbols)
                        # For this published result every case has a certified
                        # contradiction to any nonconstant modular count rule.
                        assert g==1,(source,metric,mode,vector,g)
                        pairs_checked+=npairs; cases+=1; count+=1
                        histogram[str(g)]=histogram.get(str(g),0)+1
                        fits={'modular':[],'integer':[]}
                        case=dict(source=source,metric=metric,mode=mode,fp=fp,r_alias=r_alias,
                                  vector=list(vector),gcd=g,fits=fits)
                        case_hash.update((json.dumps(case,sort_keys=True,separators=(',',':'))+'\n').encode())
                        proof_hash.update((json.dumps(certificate,sort_keys=True,separators=(',',':'))+'\n').encode())
                        if count==1:
                            assert entry['first_certificate']['counts']==values
                            for m in range(2,65):
                                assert not direct_period(values,symbols,m)
                                direct_checks+=1
                            # Check the master's compact certificate directly,
                            # without reproducing its first-occurrence algorithm.
                            running=0
                            for witness in entry['first_certificate']['witness']:
                                i,j=[n-1 for n in witness['rows']]
                                assert symbols[i]==symbols[j]==witness['symbol']
                                assert values[j]-values[i]==witness['difference']
                                running=math.gcd(running,abs(witness['difference']))
                                assert running==witness['gcd']
                            assert running==entry['first_certificate']['gcd']==1
                    assert count==entry['vectors']
                    assert histogram==entry['gcd_histogram']
                    assert entry['anchored_modular_pass']==entry['anchored_integer_pass']==0
    assert cases==summary['count_cases'] and families==summary['model_families']
    assert case_hash.hexdigest()==summary['canonical_cases_sha256']
    assert summary['cases_with_nontrivial_unanchored_period']==0
    assert summary['anchored_modular_pass']==summary['anchored_integer_pass']==0
    assert load('results/CANDIDATES.json')==[]
    geometry=load('evidence/GEOMETRY.json')
    original=Image.open(ROOT/geometry['source'])
    assert list(original.size)==geometry['size']
    pixels=0
    for name,box in geometry['native_pixel_crops'].items():
        crop=Image.open(ROOT/'evidence'/name)
        assert crop.size==(box[2]-box[0],box[3]-box[1])
        assert crop.mode==original.mode
        # Direct row slices, rather than Pillow's crop implementation.
        width,height=original.size; channels=len(original.getbands())
        raw=original.tobytes()
        expected=b''.join(raw[(y*width+box[0])*channels:(y*width+box[2])*channels] for y in range(box[1],box[3]))
        assert crop.tobytes()==expected,name
        pixels+=crop.width*crop.height
    report={'passed':True,'frozen_files':len(frozen),'source_rows_checked':52,
            'count_option_sets_checked':156,'model_families_checked':families,
            'count_cases_checked':cases,'equal_symbol_pairs_checked':pairs_checked,
            'bezout_certificates_verified':cases,'bezout_certificate_stream_sha256':proof_hash.hexdigest(),
            'direct_modular_checks':direct_checks,'canonical_cases_sha256':case_hash.hexdigest(),
            'native_crops_checked':len(geometry['native_pixel_crops']),'crop_pixels_checked':pixels,
            'independence':'Separate agent, explicit source scanner, closed-form word counts, all-pair differences and Bezout certificates. AI computational audit, not independent historical expertise.',
            'decipherment_goal_achieved':False}
    (ROOT/'results/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__': main()
