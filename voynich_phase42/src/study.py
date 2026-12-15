"""Finite counting hypotheses for f49v. No plaintext inference."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]

def write(name, obj):
    (ROOT / 'results' / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

def extract(source):
    records = {}
    for raw in (ROOT / 'sources' / (source + '.txt')).read_text().splitlines():
        m = re.fullmatch(r'<f49v\.(\d+),[^>]+>\s+(.+)', raw)
        if m:
            records[int(m[1])] = m[2]
    assert sorted(records) == list(range(1, 53))
    return [{'row':i+1, 'margin_locus':2*i+1, 'text_locus':2*i+2,
             'symbol':records[2*i+1], 'raw_text':records[2*i+2],
             'paragraph_start':'<%>' in records[2*i+2]} for i in range(26)]

def readings(raw):
    # Page markup, drawing gap -> word separator, ligature markup -> contents.
    raw = raw.replace('<->', '.')
    raw = re.sub(r'<[^>]*>', '', raw).replace('{','').replace('}','').replace("'",'')
    m = re.search(r'\[([^\[\]]+)\]', raw)
    if m:
        return [r for option in m[1].split(':') for r in readings(raw[:m.start()]+option+raw[m.end():])]
    assert not re.search(r'[\[\]{}<>]',raw)
    return [raw]

def count_options(raw, metric):
    values=set()
    for s in readings(raw):
        if metric == 'words':
            # Each comma independently either joins or separates adjacent pieces.
            parts=s.split(',')
            for choices in itertools.product(('', '.'), repeat=len(parts)-1):
                joined=parts[0]+''.join(sep+piece for sep,piece in zip(choices,parts[1:]))
                values.add(len([w for w in joined.split('.') if w]))
        else:
            pattern = r'@\d+;|c[ktpf]h|ch|sh|[a-zA-Z?*]' if metric=='bench_units' else r'@\d+;|[a-zA-Z?*]'
            tokens=[]
            # Never manufacture a ligature across a recorded space.
            for piece in re.split(r'[.,]',s):
                part=re.findall(pattern,piece)
                assert ''.join(part)==piece,(piece,part)
                tokens.extend(part)
            values.add(len(tokens))
    return sorted(values)

def counts(vector, mode, starts):
    if mode == 'local': return list(vector)
    result=[]; total=0
    for i,n in enumerate(vector):
        if mode.startswith('paragraph') and starts[i]: total=0
        if mode.endswith('before'): result.append(total)
        total += n
        if mode.endswith('after'): result.append(total)
    return result

def labels(rows, fp, r_alias):
    out=[]
    for row in rows:
        s=row['symbol']
        if s=='?': s=None  # Every unknown is unconstrained, not equal to other unknowns.
        if fp and s=='f': s='p'
        if r_alias and s=='@192;': s='r'
        out.append(s)
    return out

def repetition_gcd(values, symbols):
    first={}; g=0; witnesses=[]
    for i,(n,s) in enumerate(zip(values,symbols)):
        if s is None: continue
        if s not in first: first[s]=(i,n)
        else:
            j,old=first[s]; d=n-old
            new=math.gcd(g,abs(d))
            if new!=g: witnesses.append({'rows':[j+1,i+1],'symbol':s,'difference':d,'gcd':new})
            g=new
    return g,witnesses

def anchor_fits(values, g):
    # Conditional assumption: adjacent numerals 1..5 give the values of rows2..6.
    # Numeric affine count a*n+b, with reversible step modulo m.
    fits=[]
    for m in range(6,65):
        if g % m: continue
        for a in range(1,m):
            if math.gcd(a,m)!=1: continue
            b=(1-a*values[1])%m
            if all((a*values[i]+b)%m==i for i in range(1,6)):
                fits.append({'m':m,'a':a,'b':b})
    literal=[]
    if g==0:
        # Any nonzero rational a is forced by adjacent target difference1.
        d=values[2]-values[1]
        if d:
            a=Fraction(1,d); b=1-a*values[1]
            if all(a*values[i]+b==i for i in range(1,6)): literal=[{'a':str(a),'b':str(b)}]
    return {'modular':fits,'integer':literal}

def run():
    rows_by_source={s:extract(s) for s in ['ZL','IT']}
    write('ROWS.json',rows_by_source)
    options={s:{metric:[count_options(r['raw_text'],metric) for r in rows]
                for metric in ['words','eva_codes','bench_units']} for s,rows in rows_by_source.items()}
    write('COUNT_OPTIONS.json',options)
    summary=[]; case_hash=hashlib.sha256(); cases=0; examples=[]
    # Every admissible per-row count is enumerated, not just two global extremes.
    for source,rows in rows_by_source.items():
        starts=[r['paragraph_start'] for r in rows]
        assert [i+1 for i,v in enumerate(starts) if v]==[1,14,18]
        for metric in ['rows','words','eva_codes','bench_units']:
            modes=['row_index'] if metric=='rows' else ['local','page_before','page_after','paragraph_before','paragraph_after']
            for mode in modes:
                for fp,r_alias in itertools.product([False,True],repeat=2):
                    syms=labels(rows,fp,r_alias); hist={}; mod_pass=0; int_pass=0; count=0; first_certificate=None
                    vectors=[tuple(range(1,27))] if metric=='rows' else itertools.product(*options[source][metric])
                    for vector in vectors:
                        vals=list(vector) if metric=='rows' else counts(vector,mode,starts)
                        g,witness=repetition_gcd(vals,syms)
                        fits=anchor_fits(vals,g)
                        count+=1; cases+=1; hist[str(g)]=hist.get(str(g),0)+1
                        mod_pass+=bool(fits['modular']); int_pass+=bool(fits['integer'])
                        case={'source':source,'metric':metric,'mode':mode,'fp':fp,'r_alias':r_alias,
                              'vector':list(vector),'gcd':g,'fits':fits}
                        case_hash.update((json.dumps(case,sort_keys=True,separators=(',',':'))+'\n').encode())
                        if first_certificate is None: first_certificate={'counts':vals,'witness':witness,'gcd':g}
                        if fits['modular'] or fits['integer']:
                            examples.append(case)
                    summary.append({'source':source,'metric':metric,'mode':mode,'merge_fp':fp,'merge_r_192':r_alias,
                                    'vectors':count,'gcd_histogram':hist,'anchored_modular_pass':mod_pass,
                                    'anchored_integer_pass':int_pass,'first_certificate':first_certificate})
    write('ANALYSIS.json',summary)
    write('CANDIDATES.json',examples)
    write('SUMMARY.json',{'boundary':'NOT_TRANSLATION','physical_rows':26,'sources':2,'model_families':len(summary),
          'count_cases':cases,'canonical_cases_sha256':case_hash.hexdigest(),
          'cases_with_nontrivial_unanchored_period':sum(v for a in summary for g,v in a['gcd_histogram'].items() if int(g)!=1),
          'anchored_modular_pass':sum(a['anchored_modular_pass'] for a in summary),
          'anchored_integer_pass':sum(a['anchored_integer_pass'] for a in summary),
          'decipherment_goal_achieved':False})

if __name__=='__main__': run()
