"""Independent dependency verification. No audit.py or upstream imports.

Reconstructs arithmetic from AST literals, inspects decision expressions, and
checks counterfactual output fields. Does not validate linguistic meanings.
"""
import ast
import csv
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / 'sources/upstream'

def read(path):
    return json.loads(path.read_text())

def parse(name):
    tree=ast.parse((UP/'scripts'/name).read_text())
    constants={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try: constants[node.targets[0].id]=ast.literal_eval(node.value)
            except (ValueError,TypeError): pass
    return tree,constants

def assigned(tree,name):
    return [n.value for n in ast.walk(tree) if isinstance(n,ast.Assign)
            and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]

def expression(node):
    return ast.unparse(node)

def result_gate(tree):
    result=assigned(tree,'result')
    assert len(result)==1 and isinstance(result[0],ast.Dict)
    return next(v for k,v in zip(result[0].keys,result[0].values) if isinstance(k,ast.Constant) and k.value=='PASS')

def simplified_token(token,mapping,clusters):
    # Independently express longest prefix selection over the literal maps.
    text=token.lower().strip()
    ending=text.endswith('iin') and len(text)>3
    if ending: text=text[:-3]
    out=[]
    while text:
        choices=[(s,v,0) for s,v in mapping.items() if len(s) in (2,3) and text.startswith(s)]
        choices += [(s,v,1) for s,v in clusters.items() if text.startswith(s)]
        if choices:
            s,v,_=sorted(choices,key=lambda t:(-len(t[0]),t[2]))[0]
            out.append(v);text=text[len(s):]
        else:
            out.append(mapping.get(text[0],'?'));text=text[1:]
    return ''.join(out)+('-in' if ending else '')

def main():
    audit=read(ROOT/'results/AUDIT.json')
    frozen=read(ROOT/'FREEZE.json')['files']
    assert len(frozen)==16
    for name,digest in frozen.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    provenance=read(UP/'PROVENANCE.json');tree=read(UP/'TREE.json')
    assert provenance['commit']==audit['upstream_commit']=='60536d3d425b1e1d9d25a0d9bff2cd145be7205b'
    assert tree['truncated'] is False
    tree_records={entry['path']:entry for entry in tree['tree']}
    checked=0
    for record in provenance['records']:
        if record['status']!='downloaded': continue
        raw=(UP/record['path']).read_bytes()
        git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        assert git_sha==record['expected_git_blob']==tree_records[record['path']]['sha']
        assert len(raw)==record['bytes']==tree_records[record['path']]['size']
        assert hashlib.sha256(raw).hexdigest()==record['sha256']
        checked+=1
    assert len(tree_records)==audit['pinned_tree_entries']==61
    absent=all(Path(p).name!='decode_paper_v1.py' for p in tree_records)
    assert absent and audit['named_decoder_absent_from_pinned_tree']

    wheel_tree,wheel=parse('1_cipher.py')
    syll_tree,syll=parse('2_syllabary.py')
    # Inspect actual score dependencies, not the explanatory comments.
    assert expression(assigned(wheel_tree,'ok')[0])=='actual_outer == expected_outer_pos'
    assert expression(assigned(wheel_tree,'actual_outer')[0])=='(disk + R) % 17'
    assert expression(assigned(wheel_tree,'disk')[0])=='DISK_POS[eva_char]'
    assert expression(assigned(wheel_tree,'pass_flag')[0])=='peak_r == 14 and peak_rate == 1.0 and (p < 0.0001)'
    assert expression(result_gate(wheel_tree))=='pass_flag'
    assert [expression(x) for x in assigned(syll_tree,'all_pass')]==['True',"all_pass and test['criterion_4_pass']"]
    assert expression(result_gate(syll_tree))=='all_pass and t1_count >= 18'
    disk=wheel['DISK_POS'];cribs=wheel['CRIBS']
    assert len(cribs)==9 and sorted(disk.values())==list(range(17))
    offsets=[(position-disk[char])%17 for char,position,_,_ in cribs]
    assert offsets==audit['supplied_offsets']==[14]*9
    # Derive counts by the rotation implied by each crib, not (disk+R)==pos.
    counts={r:offsets.count(r) for r in range(17)}
    rates={str(r):counts[r]/9 for r in range(17)}
    assert rates==audit['independent_rates']==audit['original_wheel']['rates_by_R']
    original=audit['original_wheel']
    assert original['peak_R']==14 and original['peak_match_rate']==1
    assert original['baseline_mean']==0 and original['n_cribs']==9 and original['n_rotations']==17
    assert original['PASS'] is True
    fixed=Fraction(1,17**9);searched=Fraction(1,17**8)
    assert math.isclose(original['permutation_p_value'],float(fixed),rel_tol=1e-15)
    assert audit['probabilities_under_hypothetical_iid_null']=={
        'one_prespecified_rotation':str(fixed),'any_common_rotation_after_search':str(searched),
        'independence_of_historical_cribs_established_here':False}
    assert searched==17*fixed
    assert audit['wheel_arbitrary_phonemes_result']==original
    constructed=audit['constructed_rotation_checks']
    assert len(constructed)==17
    comparisons=0
    for target,record in enumerate(constructed):
        goals={c:(disk[c]+target)%17 for c,_,_,_ in cribs}
        actual=[]
        for r in range(17):
            # Equivalent modular subtraction, independent of tested routine.
            actual.append(sum((goals[c]-disk[c]-r)%17==0 for c,_,_,_ in cribs))
            comparisons+=len(cribs)
        assert actual.count(9)==1 and actual[target]==9 and sum(actual)==9
        assert record=={'imposed_rotation':target,'peak_rotation':actual.index(max(actual)),'perfect_rotations':1}

    anchors=syll['ANCHOR_TESTS'];entries=syll['SYLLABARY']
    assert len(anchors)==4
    orig_syll=audit['original_syllabary']
    tier_counts={'T1_confirmed':sum(row[2]=='T1' for row in entries),
                 'T2_strong':sum('T2' in row[2] for row in entries),
                 'marginal':sum('MARGINAL' in row[2] for row in entries)}
    assert tier_counts=={'T1_confirmed':19,'T2_strong':1,'marginal':5}
    for k,v in tier_counts.items(): assert orig_syll[k]==v
    expected=[{'token':a['token'],'N':a['N'],'phoneme':a['proposed_phoneme'],
               'criterion_4_pass':a['criterion_4_pass']} for a in anchors]
    assert expected==orig_syll['anchor_tests']
    assert all(a['criterion_4_pass'] for a in anchors)
    assert orig_syll['all_anchors_pass'] is True and orig_syll['PASS'] is True
    for key in ('syllabary_arbitrary_terms_known_alternatives_result','syllabary_one_false_input_flag_result'):
        result=audit[key];false_case='false_input' in key
        for k in ('T1_confirmed','T2_strong','marginal','effective_units','corpus_coverage_pct'):
            assert result[k]==orig_syll[k]
        for i,(anchor,actual) in enumerate(zip(anchors,result['anchor_tests'])):
            assert actual=={'token':anchor['token'],'N':anchor['N'],
                            'phoneme':'AUDIT_UNSUPPORTED_'+str(i),
                            'criterion_4_pass':not(false_case and i==0)}
        assert result['all_anchors_pass']==(not false_case)
        assert result['PASS']==(not false_case)
    assert orig_syll['corpus_coverage_pct']==97.0 and orig_syll['effective_units']==23

    for source in ('ZL','IT'):
        chosen=[]
        for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
            if not line.startswith('<f'):continue
            locus=line[1:].partition(',')[0]
            if locus in ('f2v.1','f3r.1') or (locus.startswith('f29v.') and 'kooiin' in line):chosen.append(line)
        assert chosen==audit['selected_raw_source_lines'][source] and len(chosen)==3
        assert 'kooiin' in chosen[0] and 'tsheos' in chosen[1] and 'kooiin' in chosen[2]
    plants=read(UP/'data/botanical_dataset.json')['plants']
    assert len(plants)==audit['public_botanical_file']['records']==109
    assert plants['f2v']==audit['public_botanical_file']['f2v']
    assert 'Nelumbo nucifera' in plants['f2v']['identification']
    assert sorted(set().union(*(p.keys() for p in plants.values())))==audit['public_botanical_file']['record_fields']
    with (UP/'experiments/results/supplementary_S2_f108r_full_decode.tsv').open(newline='') as f:
        table=list(csv.reader(f,delimiter='\t'))
    assert len(table)-1==audit['cached_f108r_table']['rows']==494
    assert table[0]==audit['cached_f108r_table']['columns']
    assert all(len(row)==len(table[0]) for row in table)
    assert audit['cached_f108r_table']['program_reexecuted'] is False
    _,simple=parse('verify_f2v_kooiin_prereg.py')
    output=simplified_token('kooiin',simple['EVA_TO_PHONEME_R14'],simple['VOWEL_CLUSTERS'])
    assert output==audit['provided_simplified_function_kooiin']=='kaa-in'
    prereg=(UP/'pre_registrations/pre_reg_f2v_kooiin_pomegranate_2026-07-25.md').read_text()
    assert 'aanar' in prereg and 'decode_paper_v1.py' in prereg
    assert audit['author_claimed_full_phonemic_output']=='aanar'
    for flag in ('full_decoder_reproduced','new_plaintext_verified','decipherment_goal_achieved'):
        assert audit[flag] is False

    report={'passed':True,'frozen_files_verified':len(frozen),'upstream_blobs_verified':checked,
            'pinned_tree_entries':len(tree_records),'source_rotation_comparisons':17*9,
            'constructed_target_sets':len(constructed),'constructed_rotation_comparisons':comparisons,
            'anchor_records_checked':len(anchors),'counterfactual_result_objects_checked':3,
            'source_lines_checked':6,'botanical_records':len(plants),'cached_table_rows':len(table)-1,
            'probability_fixed_rotation_exact':str(fixed),'probability_any_rotation_exact':str(searched),
            'simplified_kooiin_output':output,'full_decoder_reproduced':False,
            'independence':'Separate agent; AST literals and direct decision-expression inspection; no audit.py or upstream module imports. Counterfactual result fields checked against score dependencies, not semantic validation.',
            'new_plaintext_verified':False,'decipherment_goal_achieved':False}
    (ROOT/'results/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
