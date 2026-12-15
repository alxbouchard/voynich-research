"""Independent verification of phase45's fixed descriptive recurrence test.

No import from analyse.py: explicit source scanning, full edit-distance matrix,
and order-statistic rarefaction weights replace the original implementations.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import comb
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    return json.loads((ROOT/name).read_text())

def strip_angles(text):
    text=text.replace('<->','.')
    result=[]; within=False
    for c in text:
        if c=='<':
            assert not within
            within=True
        elif c=='>':
            assert within
            within=False
        elif not within:
            result.append(c)
    assert not within
    return ''.join(result).strip()

def parse_source(source,mode,protocol):
    metadata={}; pages={}; labels={}
    for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
        if not line.startswith('<f'): continue
        header,sep,text=line.partition('>')
        assert sep
        header=header[1:]
        if '.' not in header:
            if text.strip().startswith('<!'):
                fields={}
                comment=text.strip()[2:].partition('>')[0]
                for part in comment.split():
                    if part.startswith('$'):
                        key,equal,value=part[1:].partition('=')
                        assert equal
                        fields[key]=value
                metadata[header]=fields
            continue
        locus,comma,kind=header.partition(',')
        assert comma
        page,number=locus.rsplit('.',1)
        assert number.isdigit()
        clean=strip_angles(text)
        if kind[0]!='!' and kind[1:2]=='L': labels[locus]=clean
        if kind[0]=='!' or kind[1:2]!='P': continue
        if not all(metadata[page].get(k)==v for k,v in protocol['metadata_filter'].items()): continue
        record=pages.setdefault(page,dict(metadata=metadata[page],tokens=[],excluded=[]))
        pieces=clean.replace(',','.' if mode=='split' else '').split('.')
        for index,word in enumerate(pieces):
            admitted=bool(word) and all('a'<=c<='z' for c in word)
            record['tokens' if admitted else 'excluded'].append(dict(locus=locus,index=index,word=word))
    assert set(pages)==set(protocol['expected_pages'])
    return {p:pages[p] for p in protocol['expected_pages']},labels

def edit_matrix(a,b):
    table=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1): table[i][0]=i
    for j in range(len(b)+1): table[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            table[i][j]=min(table[i-1][j]+1,table[i][j-1]+1,
                            table[i-1][j-1]+int(a[i-1]!=b[j-1]))
    return table[-1][-1]

def rarefied_minimum(distances,k):
    ordered=sorted(distances); n=len(ordered)
    assert 1<=k<=n
    denominator=comb(n,k)
    # A K-subset's first selected index is i in C(N-i-1,K-1) ways.
    return sum((d*Fraction(comb(n-i-1,k-1),denominator)
                for i,d in enumerate(ordered[:n-k+1])),Fraction(0))

def presence(n,c,k):
    assert 0<=c<=n and 1<=k<=n
    no_hit=Fraction(1)
    for j in range(k):
        if j>=n-c: return Fraction(1)
        no_hit*=Fraction(n-c-j,n-j)
    return 1-no_hit

def toy_checks():
    assert edit_matrix('','abc')==3
    assert edit_matrix('kitten','sitting')==3
    assert edit_matrix('a','a')==0
    assert edit_matrix('ab','ba')==2
    assert strip_angles('<%>ab<->cd<!note>')=='ab.cd'
    # Include ties, repeated exact hits, no hits, all hits, and K=N.
    arrays=[[Fraction(0),Fraction(1,2),Fraction(1,2),Fraction(1)],
            [Fraction(0),Fraction(0),Fraction(2,3)],
            [Fraction(1,3),Fraction(2,3)],
            [Fraction(0),Fraction(0)], [Fraction(1)]]
    tests=0; subsets=0
    for distances in arrays:
        n=len(distances)
        for k in range(1,n+1):
            selections=list(combinations(range(n),k)); subsets+=len(selections)
            expected=sum((min(distances[i] for i in ix) for ix in selections),Fraction(0))/len(selections)
            exact=Fraction(sum(any(distances[i]==0 for i in ix) for ix in selections),len(selections))
            assert expected==rarefied_minimum(distances,k)
            assert exact==presence(n,distances.count(Fraction(0)),k)
            tests+=1
    return {'distance_assertions':4,'formula_cases':tests,'subsets_enumerated':subsets}

def main():
    controls=toy_checks()
    frozen=load('FREEZE.json')['files']
    for name,digest in frozen.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    assert len(frozen)==19
    protocol=load('PROTOCOL.json'); pairfile=load('PAIRS.json'); pairs=pairfile['pairs']
    original_parsed=load('results/PARSED.json')
    original_scores=load('results/SCORES.json')
    original_assignments=load('results/ASSIGNMENTS.json')
    original_summary=load('results/SUMMARY.json')
    scores=[]; summaries=[]; assignment_result={}; distance_calls=0; token_slots=0
    unique_assignment_counts={}; duplicate_multiplicities={}; distinct_reference_counts={}
    for source in protocol['sources']:
        for mode in ('split','join'):
            config=source+'/'+mode
            pages,labels=parse_source(source,mode,protocol)
            assert pages==original_parsed[config],config
            k=min(len(v['tokens']) for v in pages.values())
            token_slots+=sum(len(v['tokens']) for v in pages.values())
            lookup={}
            for pair in pairs:
                assert labels[pair['locus']]==pair['label']
                label=pair['label']
                for page,content in pages.items():
                    records=content['tokens']; n=len(records)
                    distances=[]
                    for record in records:
                        word=record['word']
                        distances.append(Fraction(edit_matrix(label,word),max(len(label),len(word))))
                        distance_calls+=1
                    exact=[r for r in records if r['word']==label]
                    rare=presence(n,len(exact),k)
                    expected=rarefied_minimum(distances,k)
                    smallest=min(distances)
                    score=dict(configuration=config,label=label,page=page,target=pair['target'],N=n,K=k,
                               excluded_tokens=len(content['excluded']),exact_count=len(exact),exact_hits=exact,
                               rarefied_presence=str(rare),expected_minimum=str(expected),
                               expected_minimum_decimal=float(expected),minimum_distance=str(smallest),
                               nearest=[r for r,d in zip(records,distances) if d==smallest])
                    scores.append(score); lookup[label,page]=score
            # Independently derive each target's block/member from its folio.
            target_slots=[]
            for pair in pairs:
                target=pair['target']; folio=int(target[1:-1]); side=target[-1]
                matches=[(b,m,side) for b,block in enumerate(protocol['bifolios'])
                         for m,f in enumerate(block) if f==folio]
                assert len(matches)==1 and list(matches[0])==pair['target_slot']
                target_slots.append(matches[0])
            assignments=[]
            for perm in permutations(range(len(protocol['bifolios']))):
                selected=[]
                for pair,(block,member,side) in zip(pairs,target_slots):
                    page='f'+str(protocol['bifolios'][perm[block]][member])+side
                    selected.append(lookup[pair['label'],page])
                assignments.append(dict(permutation=list(perm),pages=[r['page'] for r in selected],
                                        primary=str(sum((Fraction(r['rarefied_presence']) for r in selected),Fraction(0))/len(pairs)),
                                        secondary=str(sum((Fraction(r['expected_minimum']) for r in selected),Fraction(0))/len(pairs))))
            assert assignments==original_assignments[config]
            assignment_result[config]=assignments
            real=next(a for a in assignments if a['pages']==[p['target'] for p in pairs])
            assert real['permutation']==[0,1,2,3]
            targets=[lookup[p['label'],p['target']] for p in pairs]
            summary=dict(configuration=config,K=k,pages=len(pages),
                         retained_tokens=sum(len(v['tokens']) for v in pages.values()),
                         discarded_tokens=sum(len(v['excluded']) for v in pages.values()),
                         target_exact_counts=[s['exact_count'] for s in targets],
                         target_minimum_distances=[s['minimum_distance'] for s in targets],
                         target_nearest_words=[sorted(set(r['word'] for r in s['nearest'])) for s in targets],
                         observed=real,reference_assignments=len(assignments),
                         primary_reference_at_least=sum(Fraction(a['primary'])>=Fraction(real['primary']) for a in assignments),
                         secondary_reference_at_most=sum(Fraction(a['secondary'])<=Fraction(real['secondary']) for a in assignments),
                         reference_is_calibrated_p_value=False)
            summaries.append(summary)
            frequencies=Counter(tuple(a['pages']) for a in assignments)
            unique_assignment_counts[config]=len(frequencies)
            duplicate_multiplicities[config]=sorted(set(frequencies.values()))
            assert len(frequencies)==12 and set(frequencies.values())=={2}
            unique={tuple(a['pages']):a for a in assignments}
            distinct_reference_counts[config]=dict(total=len(unique),
                primary_at_least=sum(Fraction(a['primary'])>=Fraction(real['primary']) for a in unique.values()),
                secondary_at_most=sum(Fraction(a['secondary'])<=Fraction(real['secondary']) for a in unique.values()))
    assert scores==original_scores
    assert len(scores)==192
    assert sum(map(len,assignment_result.values()))==96
    expected_summary=dict(phase=45,boundary='NOT_TRANSLATION',configurations=summaries,
                          new_plaintext_verified=False,decipherment_goal_achieved=False)
    assert expected_summary==original_summary
    metadata=load('sources/IMAGE_INDEX.json'); image_objects={}
    for record in metadata:
        oid=record['url'].split('/iiif/2/')[1].split('/')[0]
        path=ROOT/'sources/images'/(oid+'.jpg'); content=path.read_bytes()
        assert len(content)==record['size_bytes']
        assert hashlib.sha256(content).hexdigest()==record['sha256']
        im=Image.open(path)
        assert im.size==(record['width'],record['height'])==(record['expected_width'],record['expected_height'])
        image_objects[str(path.relative_to(ROOT))]=im
    geometry=load('evidence/GEOMETRY.json'); pixels=0
    for record in geometry['crops']:
        original=image_objects[record['source']]; crop=Image.open(ROOT/'evidence'/record['card'])
        x1,y1,x2,y2=record['box']; width,height=original.size
        assert 0<=x1<x2<=width and 0<=y1<y2<=height
        assert crop.size==(x2-x1,y2-y1) and crop.mode==original.mode
        raw=original.tobytes(); channels=len(original.getbands())
        expected=b''.join(raw[(y*width+x1)*channels:(y*width+x2)*channels] for y in range(y1,y2))
        assert crop.tobytes()==expected
        pixels+=(x2-x1)*(y2-y1)
    report=dict(passed=True,frozen_files=len(frozen),source_configurations=4,
                parsed_page_configurations=64,retained_token_slots_checked=token_slots,
                score_rows_checked=len(scores),full_edit_matrices=distance_calls,
                assignment_rows_checked=96,formula_controls=controls,
                image_metadata_checked=len(metadata),native_crops_checked=len(geometry['crops']),
                native_crop_pixels_checked=pixels,
                distinct_assignment_counts=unique_assignment_counts,
                assignment_multiplicities=duplicate_multiplicities,
                distinct_reference_counts=distinct_reference_counts,
                duplicated_rank_note='Each of24 permutations represents one of12 distinct assignments twice because two unused blocks can swap. Secondary rank2/24 equals1/12, not two independent favorable assignments.',
                freeze_scope='The19 frozen files are protocol, pair mapping, sources and images; analyse.py is not included in FREEZE.json.',
                independence='Separate agent, explicit source scanner, full edit matrix, order-statistic rarefaction, exhaustive small subsets and native pixel row slices; technical verification, not independent botanical or historical confirmation.',
                decipherment_goal_achieved=False)
    (ROOT/'results/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__': main()
