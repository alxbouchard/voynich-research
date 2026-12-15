"""Dependency tests of a pinned published key claim. NOT_TRANSLATION."""
import ast
import contextlib
import copy
import csv
from fractions import Fraction
import importlib.util
import io
import json
from pathlib import Path
import re
import tempfile

ROOT=Path(__file__).resolve().parents[1]
UP=ROOT/'sources/upstream'

def load(name):
    spec=importlib.util.spec_from_file_location('audit_'+name.replace('.','_'),UP/'scripts'/name)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def run(mod):
    with tempfile.TemporaryDirectory(prefix='voynich43-module-') as tmp:
        mod.RESULTS_PATH=Path(tmp)/'result.json'
        with contextlib.redirect_stdout(io.StringIO()): result=mod.run()
        assert json.loads(mod.RESULTS_PATH.read_text())==result
    return result

def literals(name):
    result={}
    for node in ast.parse((UP/'scripts'/name).read_text()).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try: result[node.targets[0].id]=ast.literal_eval(node.value)
            except (ValueError,TypeError): pass
    return result

def main():
    wheel=load('1_cipher.py');syll=load('2_syllabary.py')
    original_wheel=run(wheel);original_syll=run(syll)
    constants=literals('1_cipher.py');disk=constants['DISK_POS'];cribs=constants['CRIBS']
    independent={str(r):sum((disk[c]+r)%17==p for c,p,_,_ in cribs)/len(cribs) for r in range(17)}
    assert independent==original_wheel['rates_by_R']
    offsets=[(p-disk[c])%17 for c,p,_,_ in cribs]
    constructed=[]
    for target in range(17):
        wheel.CRIBS=[(c,(disk[c]+target)%17,phon,basis) for c,_,phon,basis in cribs]
        rates,_=wheel.run_crib_test()
        assert rates[target]==1 and all(v==0 for r,v in rates.items() if r!=target)
        constructed.append({'imposed_rotation':target,'peak_rotation':max(rates,key=rates.get),
                            'perfect_rotations':sum(v==1 for v in rates.values())})
    wheel.CRIBS=[(c,p,'AUDIT_UNSUPPORTED_'+str(i),'AUDIT_NO_EXTERNAL_GROUNDING') for i,(c,p,_,_) in enumerate(cribs)]
    wheel.OUTER={i:'AUDIT_ARBITRARY_'+str(i) for i in range(17)}
    wheel_mutated=run(wheel)
    assert wheel_mutated['rates_by_R']==original_wheel['rates_by_R'] and wheel_mutated['PASS']==original_wheel['PASS']
    # Module2 declares lexical truth in input flags. Mutations are in memory only.
    altered=copy.deepcopy(syll.ANCHOR_TESTS)
    for i,test in enumerate(altered):
        test['proposed_phoneme']='AUDIT_UNSUPPORTED_'+str(i)
        test['proposed_word']='AUDIT_WORD_'+str(i)
        test['proposed_meaning']='AUDIT_NO_MEANING'
        for alternative in test['alternatives_tested']: alternative['known_term']=True
    syll.ANCHOR_TESTS=altered
    syll_mutated=run(syll)
    assert syll_mutated['PASS']==original_syll['PASS']
    syll.ANCHOR_TESTS[0]['criterion_4_pass']=False
    syll_false_flag=run(syll)
    assert not syll_false_flag['PASS']
    rows={}
    for source in ['ZL','IT']:
        selected=[]
        for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
            if re.match(r'<(?:f2v\.1,|f3r\.1,|f29v\.)',line):
                if line.startswith('<f29v.') and 'kooiin' not in line: continue
                selected.append(line)
        rows[source]=selected
    tree=json.loads((UP/'TREE.json').read_text())
    assert tree['truncated'] is False
    paths=[r['path'] for r in tree['tree']]
    absent=not any(Path(path).name=='decode_paper_v1.py' for path in paths)
    db=json.loads((UP/'data/botanical_dataset.json').read_text())
    with (UP/'experiments/results/supplementary_S2_f108r_full_decode.tsv').open(newline='') as f:
        reader=csv.DictReader(f,delimiter='\t');table=list(reader);columns=reader.fieldnames
    # Execute only the inspected pure function and its two literal tables.
    verifier_ast=ast.parse((UP/'scripts/verify_f2v_kooiin_prereg.py').read_text())
    kept=[]
    for node in verifier_ast.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ['EVA_TO_PHONEME_R14','VOWEL_CLUSTERS'] for t in node.targets): kept.append(node)
        if isinstance(node,ast.FunctionDef) and node.name=='apply_r14': kept.append(node)
    namespace={}
    exec(compile(ast.Module(body=kept,type_ignores=[]),'provided_pure_function','exec'),namespace)
    simplified=namespace['apply_r14']('kooiin')
    # Exact probabilities only under a hypothetical iid uniform null.
    probabilities={'one_prespecified_rotation':str(Fraction(1,17**9)),
                   'any_common_rotation_after_search':str(Fraction(1,17**8)),
                   'independence_of_historical_cribs_established_here':False}
    out={'boundary':'NOT_TRANSLATION','upstream_commit':'60536d3d425b1e1d9d25a0d9bff2cd145be7205b',
         'original_wheel':original_wheel,'original_syllabary':original_syll,
         'independent_rates':independent,'supplied_offsets':offsets,'constructed_rotation_checks':constructed,
         'wheel_arbitrary_phonemes_result':wheel_mutated,
         'syllabary_arbitrary_terms_known_alternatives_result':syll_mutated,
         'syllabary_one_false_input_flag_result':syll_false_flag,
         'selected_raw_source_lines':rows,'pinned_tree_entries':len(paths),'named_decoder_absent_from_pinned_tree':absent,
         'public_botanical_file':{'records':len(db['plants']),'f2v':db['plants']['f2v'],
                                  'record_fields':sorted({k for v in db['plants'].values() for k in v})},
         'cached_f108r_table':{'rows':len(table),'columns':columns,'program_reexecuted':False},
         'provided_simplified_function_kooiin':simplified,
         'author_claimed_full_phonemic_output':'aanar',
         'full_decoder_reproduced':False,
         'probabilities_under_hypothetical_iid_null':probabilities,
         'new_plaintext_verified':False,'decipherment_goal_achieved':False}
    (ROOT/'results/AUDIT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'offsets':offsets,'rotation_controls':len(constructed),
          'original_wheel_PASS':original_wheel['PASS'],'arbitrary_phonemes_PASS':wheel_mutated['PASS'],
          'original_syllabary_PASS':original_syll['PASS'],'arbitrary_terms_PASS':syll_mutated['PASS'],
          'false_input_flag_PASS':syll_false_flag['PASS'],'decoder_absent':absent}))

if __name__=='__main__':main()
