"""Independent phase46 arithmetic, source and image verification.

No import of analyse.py. Scanner, full edit matrix and order-statistic
rarefaction reuse the independent methods established in phase45.
"""
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]

def load(name):
    return json.loads((ROOT/name).read_text())

def strip_angles(text):
    text=text.replace('<->','.')
    output=[]; inside=False
    for c in text:
        if c=='<':
            assert not inside
            inside=True
        elif c=='>':
            assert inside
            inside=False
        elif not inside:
            output.append(c)
    assert not inside
    return ''.join(output).strip()

def read_source(source):
    metadata={}; records=[]
    for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
        if not line.startswith('<f'): continue
        header,separator,text=line.partition('>')
        assert separator
        header=header[1:]
        if '.' not in header:
            if text.strip().startswith('<!'):
                fields={}
                for item in text.strip()[2:].partition('>')[0].split():
                    if item.startswith('$'):
                        key,equal,value=item[1:].partition('=')
                        assert equal
                        fields[key]=value
                metadata[header]=fields
            continue
        locus,comma,kind=header.partition(',')
        assert comma
        page,number=locus.rsplit('.',1)
        assert number.isdigit()
        records.append((page,locus,kind,strip_angles(text)))
    return metadata,records

def reconstruct_groups(metadata,groups):
    reconstructed={}
    for target in groups:
        criteria={key:metadata[target][key] for key in ('Q','I','L','H')}
        pages=[p for p,m in metadata.items() if all(m.get(k)==v for k,v in criteria.items())]
        assert criteria==groups[target]['metadata']
        assert set(pages)==set(groups[target]['pages'])
        assert len(pages)==len(set(pages))==len(groups[target]['pages'])
        assert target in pages
        reconstructed[target]=dict(metadata=criteria,pages=pages)
    return reconstructed

def parse_records(records,mode,wanted):
    pages={p:dict(tokens=[],excluded=[]) for p in sorted(wanted)}
    labels={}
    for page,locus,kind,clean in records:
        if kind[0]!='!' and kind[1:2]=='L': labels[locus]=clean
        if page not in pages or kind[0]=='!' or kind[1:2]!='P': continue
        for index,word in enumerate(clean.replace(',','.' if mode=='split' else '').split('.')):
            admitted=bool(word) and all('a'<=c<='z' for c in word)
            pages[page]['tokens' if admitted else 'excluded'].append(dict(locus=locus,index=index,word=word))
    assert all(page['tokens'] for page in pages.values())
    return pages,labels

def edit(a,b):
    matrix=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1): matrix[i][0]=i
    for j in range(len(b)+1): matrix[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            matrix[i][j]=min(matrix[i-1][j]+1,matrix[i][j-1]+1,
                             matrix[i-1][j-1]+int(a[i-1]!=b[j-1]))
    return matrix[-1][-1]

def expected_minimum(distances,k):
    distances=sorted(distances); n=len(distances)
    assert 1<=k<=n
    denominator=comb(n,k)
    return sum((d*Fraction(comb(n-i-1,k-1),denominator)
                for i,d in enumerate(distances[:n-k+1])),Fraction(0))

def presence(n,c,k):
    assert 0<=c<=n and 1<=k<=n
    absent=Fraction(1)
    for j in range(k):
        if j>=n-c: return Fraction(1)
        absent*=Fraction(n-c-j,n-j)
    return 1-absent

def midrank(values,observed,larger_favorable):
    # Average of the tied sorted positions, with half-slot convention.
    ordered=sorted(values,reverse=not larger_favorable)
    tied=[i for i,v in enumerate(ordered) if v==observed]
    assert tied
    return Fraction(tied[0]+tied[-1]+1,2*len(ordered))

def aggregate(rows,strict):
    eligible=[r for r in rows if r['group_size']>1 and (not strict or r['strict_agreement'])]
    output=[]
    for target in sorted({r['target'] for r in eligible}):
        members=[r for r in eligible if r['target']==target]
        output.append(dict(target=target,fragments=[r['fragment'] for r in members],
            exact_rank=str(sum((Fraction(r['exact_rank']) for r in members),Fraction(0))/len(members)),
            approximate_rank=str(sum((Fraction(r['approximate_rank']) for r in members),Fraction(0))/len(members))))
    means={key:str(sum((Fraction(r[key]) for r in output),Fraction(0))/len(output))
           for key in ('exact_rank','approximate_rank')}
    directions=dict(above=0,equal=0,below=0)
    for target in output:
        value=Fraction(target['approximate_rank'])
        directions['above' if value>Fraction(1,2) else 'below' if value<Fraction(1,2) else 'equal']+=1
    return dict(targets=output,n_targets=len(output),mean=means,approximate_target_directions=directions)

def controls():
    assert edit('','abc')==3 and edit('kitten','sitting')==3
    assert edit('abc','abc')==0 and edit('ab','ba')==2
    assert strip_angles('<%>ab<->cd<!x>')=='ab.cd'
    for larger in (False,True):
        assert midrank([Fraction(3,7)]*5,Fraction(3,7),larger)==Fraction(1,2)
        assert midrank([Fraction(3,7)],Fraction(3,7),larger)==Fraction(1,2)
    assert midrank([0,0,1],1,True)==Fraction(5,6)
    assert midrank([0,0,1],0,True)==Fraction(1,3)
    assert midrank([0,1,1],0,False)==Fraction(5,6)
    # Equal page lengths; the second page receives a known exact link.
    label='abc'; pages=[['zzz','yyy','xxx'],['zzz','abc','xxx'],['yyy','xxx','zzz']]
    exact=[]; approximate=[]
    for words in pages:
        ds=[Fraction(edit(label,w),max(len(label),len(w))) for w in words]
        exact.append(presence(len(words),words.count(label),2))
        approximate.append(expected_minimum(ds,2))
        assert expected_minimum(ds,2)==expected_minimum(list(reversed(ds)),2)
    assert midrank(exact,exact[1],True)==Fraction(5,6)
    assert midrank(approximate,approximate[1],False)==Fraction(5,6)
    arrays=[[Fraction(0),Fraction(1,2),Fraction(1,2),Fraction(1)],
            [Fraction(0),Fraction(0),Fraction(2,3)],
            [Fraction(1,3),Fraction(2,3)],[Fraction(0),Fraction(0)],[Fraction(1)]]
    cases=0; subsets=0
    for distances in arrays:
        n=len(distances)
        for k in range(1,n+1):
            chosen=list(combinations(range(n),k)); subsets+=len(chosen)
            expected=sum((min(distances[i] for i in ix) for ix in chosen),Fraction(0))/len(chosen)
            exact=Fraction(sum(any(distances[i]==0 for i in ix) for ix in chosen),len(chosen))
            assert expected_minimum(distances,k)==expected
            assert presence(n,distances.count(Fraction(0)),k)==exact
            cases+=1
    return dict(formula_cases=cases,subsets_enumerated=subsets,tie_and_singleton_rank_checks=4,
                ordered_rank_checks=3,injected_link_checks=2,word_order_control_pages=3)

def main():
    toy=controls()
    frozen=load('FREEZE.json')['files']
    assert len(frozen)==21
    for name,digest in frozen.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    protocol=load('PROTOCOL.json'); pairs=load('PAIRS.json')['pairs']; groups=load('GROUPS.json')
    assert len(pairs)==9 and len(groups)==8
    wanted={p for g in groups.values() for p in g['pages']}
    assert len(wanted)==60
    sources={}; group_verifications=0
    for source in ('ZL','IT'):
        metadata,records=read_source(source)
        reconstructed=reconstruct_groups(metadata,groups)
        assert {p for g in reconstructed.values() for p in g['pages']}==wanted
        group_verifications+=len(reconstructed)
        sources[source]=(metadata,records)
    old_parsed=load('results/PARSED.json'); scores=[]; targets=[]; summaries=[]
    matrices=0; invariant_cases=0; slots=0; source_labels=0
    for config in protocol['configurations']:
        source,mode=config.split('/')
        pages,labels=parse_records(sources[source][1],mode,wanted)
        assert pages==old_parsed[config],config
        slots+=sum(len(p['tokens']) for p in pages.values())
        rows=[]
        for pair in pairs:
            label=pair['labels'][source]
            assert labels[pair['locus']]==label
            assert pair['strict_agreement']==(pair['labels']['ZL']==pair['labels']['IT'])
            source_labels+=1
            group=groups[pair['target']]['pages']
            k=min(len(pages[p]['tokens']) for p in group)
            table=[]
            for page in group:
                records=pages[page]['tokens']; n=len(records)
                distances=[]
                for record in records:
                    w=record['word']
                    distances.append(Fraction(edit(label,w),max(len(label),len(w))))
                    matrices+=1
                hits=[r for r in records if r['word']==label]
                expected=expected_minimum(distances,k); exact=presence(n,len(hits),k)
                minimum=min(distances)
                assert expected==expected_minimum(list(reversed(distances)),k)
                assert exact==presence(n,sum(r['word']==label for r in reversed(records)),k)
                invariant_cases+=1
                score=dict(configuration=config,fragment=pair['fragment'],label=label,target=pair['target'],
                           page=page,N=n,K=k,excluded_count=len(pages[page]['excluded']),
                           exact_count=len(hits),exact_hits=hits,rarefied_presence=str(exact),
                           expected_minimum=str(expected),minimum_distance=str(minimum),
                           nearest=[r for r,d in zip(records,distances) if d==minimum])
                table.append(score)
            scores.extend(table)
            observation=next(s for s in table if s['page']==pair['target'])
            er=midrank([Fraction(s['rarefied_presence']) for s in table],Fraction(observation['rarefied_presence']),True)
            ar=midrank([Fraction(s['expected_minimum']) for s in table],Fraction(observation['expected_minimum']),False)
            row=dict(configuration=config,fragment=pair['fragment'],label=label,target=pair['target'],
                     strict_agreement=pair['strict_agreement'],group_size=len(group),K=k,N=observation['N'],
                     exact_count=observation['exact_count'],exact_hits=observation['exact_hits'],
                     minimum_distance=observation['minimum_distance'],nearest=observation['nearest'],
                     exact_rank=str(er),approximate_rank=str(ar))
            rows.append(row); targets.append(row)
        all_labels=aggregate(rows,False); strict=aggregate(rows,True)
        assert all_labels['n_targets']==8 and strict['n_targets']==7
        assert next(r for r in all_labels['targets'] if r['target']=='f96v')['fragments']==[94,116]
        assert 'f37r' not in {r['target'] for r in strict['targets']}
        summaries.append(dict(configuration=config,unique_pages=len(pages),
                              retained_tokens=sum(len(p['tokens']) for p in pages.values()),
                              excluded_tokens=sum(len(p['excluded']) for p in pages.values()),
                              exact_target_fragments=[r['fragment'] for r in rows if r['exact_count']],
                              all_labels=all_labels,strict_agreement=strict))
    assert scores==load('results/SCORES.json') and len(scores)==288
    assert targets==load('results/TARGETS.json') and len(targets)==36
    maintained=all(Fraction(s['all_labels']['mean']['approximate_rank'])>Fraction(1,2) for s in summaries)
    expected_summary=dict(phase=46,boundary='NOT_TRANSLATION',configurations=summaries,
                          approximate_direction_maintained=maintained,direction_is_significance_test=False,
                          new_plaintext_verified=False,decipherment_goal_achieved=False)
    assert expected_summary==load('results/SUMMARY.json')
    images=load('sources/IMAGE_INDEX.json'); image_objects={}
    for record in images:
        oid=record['url'].split('/iiif/2/')[1].split('/')[0]
        path=ROOT/'sources/images'/(oid+'.jpg'); data=path.read_bytes()
        assert len(data)==record['size_bytes']
        assert hashlib.sha256(data).hexdigest()==record['sha256']
        im=Image.open(path)
        assert im.size==(record['width'],record['height'])==(record['expected_width'],record['expected_height'])
        image_objects[str(path.relative_to(ROOT))]=im
    assert len(images)==6
    geometry=load('evidence/CROP_GEOMETRY.json'); crop_pixels=0
    assert 'evidence/CROP_GEOMETRY.json' not in frozen
    assert geometry['native_pixels'] is True
    for crop_record in geometry['crops']:
        assert crop_record['card'] not in frozen
        original=image_objects[crop_record['source']]
        crop=Image.open(ROOT/crop_record['card'])
        x1,y1,x2,y2=crop_record['box']; width,height=original.size
        assert 0<=x1<x2<=width and 0<=y1<y2<=height
        assert crop.size==(x2-x1,y2-y1) and crop.mode==original.mode
        channels=len(original.getbands()); raw=original.tobytes()
        expected=b''.join(raw[(y*width+x1)*channels:(y*width+x2)*channels] for y in range(y1,y2))
        assert crop.tobytes()==expected,crop_record['card']
        crop_pixels+=(x2-x1)*(y2-y1)
    assert crop_pixels==geometry['pixels_checked']
    reference=load('sources/INTERLINEAR_REFERENCE.json')
    assert '406' in reference['access'] and 'not archived' in reference['access']
    report=dict(passed=True,frozen_files=len(frozen),metadata_groups_reconstructed=group_verifications,
                distinct_union_pages=len(wanted),parsed_page_configurations=4*len(wanted),
                retained_token_slots_checked=slots,label_checks_in_configurations=source_labels,
                score_rows_checked=len(scores),target_rows_checked=len(targets),full_edit_matrices=matrices,
                word_order_invariance_cases=invariant_cases,target_aggregations_checked=8,
                formula_and_rank_controls=toy,image_metadata_and_full_hashes_checked=len(images),
                supplemental_crops_checked=len(geometry['crops']),crop_pixels_checked=crop_pixels,
                crop_scope='Eight post-scoring archival crops verified against frozen full images by native row slices. Geometry and crop files are supplemental, not among the21 frozen inputs. Pixel identity does not independently verify their inspection date.',
                interlinear_reference_scope='JSON note of web-extracted text; HTTP406 prevented archiving the complete original file. Not a byte-level original-source archive.',
                approximate_direction_maintained=maintained,
                all_label_mean_approximate_ranks={s['configuration']:s['all_labels']['mean']['approximate_rank'] for s in summaries},
                strict_mean_approximate_ranks={s['configuration']:s['strict_agreement']['mean']['approximate_rank'] for s in summaries},
                independence='Separate agent; explicit source scanner, full edit matrices, order-statistic rarefaction, sorted-position midranks and exhaustive tiny subsets. Technical audit, not independent botanical or linguistic confirmation.',
                decipherment_goal_achieved=False)
    (ROOT/'results/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__': main()
