"""Independent, offline check of the circumscribed phase48 metric audit.

Does not execute or import analyse.py or the upstream pipeline. Literal mapping
data are read via AST, clauses are reconstructed separately, and arithmetic is
recomputed with Python counts/math rather than the upstream NumPy functions.
English heuristics are not generally reimplemented; the periodic case has an
explicit predicted rendering and archived strings receive consistency checks.
"""
import ast
from collections import Counter
from fractions import Fraction
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import re
import statistics

ROOT=Path(__file__).resolve().parents[1]
UP=ROOT/'sources/upstream'

def load(name):
    return json.loads((ROOT/name).read_text())

def csv_rows(path):
    with path.open(encoding='utf-8',newline='') as stream: return list(csv.DictReader(stream))

def literal_assignments(tree):
    data={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try: data[node.targets[0].id]=ast.literal_eval(node.value)
            except (ValueError,TypeError): pass
    return data

def resolve_format(node,names):
    if isinstance(node,ast.Constant): return node.value
    if isinstance(node,ast.Name): return names[node.id]
    if isinstance(node,ast.Tuple): return tuple(resolve_format(x,names) for x in node.elts)
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Mod):
        return resolve_format(node.left,names) % resolve_format(node.right,names)
    raise AssertionError(ast.dump(node))

class IndependentCore:
    def __init__(self,tree):
        self.tree=tree; self.constants=literal_assignments(tree)
        self.functions={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
        self.base=self.constants['BASE_UNITS']; self.lex=set(self.constants['MED_LEX'])
        self.once=set(self.constants['STOP_ONCE']); self.bad=set(self.constants['BAD'])
        self.order=sorted(self.base,key=len,reverse=True)
        # Read only literal regex strings; no function execution.
        self.regex={}
        for node in tree.body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
                value=node.value
                if isinstance(value,ast.Call) and isinstance(value.func,ast.Attribute) and value.func.attr=='compile':
                    self.regex[node.targets[0].id]=re.compile(ast.literal_eval(value.args[0]))

    def context(self,fid):
        f=fid.lower()
        for context in ('astral','poultice','baths','closing'):
            if f in self.constants['CTX'][context]: return context
        return 'botanical'

    def maps(self,context):
        names={'k':'coquere' if context=='poultice' else 'clavis',
               'l':'lux' if context=='astral' else 'luna'}
        returned=next(n.value for n in self.functions['make_char_map'].body if isinstance(n,ast.Return))
        chars={ast.literal_eval(k):resolve_format(v,names) for k,v in zip(returned.keys,returned.values)}
        units=dict(self.base)
        for node in self.functions['make_unit_map'].body:
            if not isinstance(node,ast.Assign) or len(node.targets)!=1: continue
            target=node.targets[0]
            if isinstance(target,ast.Subscript) and isinstance(target.value,ast.Name) and target.value.id=='um':
                units[ast.literal_eval(target.slice)]=resolve_format(node.value,names)
        return chars,units

    def tokenize(self,word,context):
        chars,units=self.maps(context); word=word.strip().lower(); out=[]; offset=0
        while offset<len(word):
            matched=next((key for key in self.order if word[offset:offset+len(key)]==key),None)
            if matched is not None:
                out.extend(units[matched].split()); offset+=len(matched)
            else:
                value=chars.get(word[offset],'')
                if value: out.append(value)
                offset+=1
        return out

    def clauses(self,text,context):
        normalized=' '.join(str(text).strip().split())
        # Captured anchor spans are retained, matching the published splitter;
        # its cue field is unused by decoding, so no cue association is assumed.
        spans=[s.strip() for s in self.regex['CLAUSE_ANCHOR'].split(normalized) if s.strip()]
        out=[]
        for span in spans:
            mapped=[t for word in span.split() for t in self.tokenize(word,context)]
            collapsed=[t for i,t in enumerate(mapped) if i==0 or mapped[i-1]!=t]
            capped=[]; already=set()
            for token in collapsed:
                if token in self.once:
                    if token in already: continue
                    already.add(token)
                capped.append(token)
            if not capped: continue
            capped.append('fac' if set(capped)&{'quando','tempus','coquere','clavis'} else 'usa')
            current=set(capped)
            if any(Fraction(len(current&set(previous)),len(current|set(previous)))>=Fraction(22,25) for previous in out): continue
            out.append(capped)
        if not out and text.strip():
            fallback=[t for word in text.split()[:6] for t in self.tokenize(word,context)]
            if fallback:
                fallback.append('fac' if set(fallback)&{'quando','tempus','coquere','clavis'} else 'usa')
                out=[fallback]
        return out

    def clean(self,text):
        s=re.sub(r'<[^>]+>',' ',str(text))
        s=re.sub(r'\[[^\]]+\]',' ',s)
        s=''.join(c if (c.isascii() and c.isalpha()) or c=='.' or c.isspace() else ' ' for c in s)
        return ' '.join(s.split()).lower()

    def valid(self,s):
        if set(s.split())&self.bad: return False
        words=[x for x in re.split(r'[.\s]+',s) if x]
        return bool(words) and sum(bool(self.regex['EVA_WORD'].fullmatch(x)) for x in words)/len(words)>=.80

    def sanitize(self,text):
        kept=[]
        for line in re.split(r'[\r\n]+',str(text)):
            cleaned=self.clean(line)
            if self.regex['SEED'].search(line or '') and cleaned and self.valid(cleaned): kept.append(cleaned)
        if kept: return ' '.join(kept)
        cleaned=self.clean(text)
        return cleaned if self.valid(cleaned) else ''

def entropy(tokens):
    counts=Counter(tokens); total=len(tokens)
    if not total: return 0.0
    return -math.fsum((n/total)*math.log2(n/total+1e-12) for n in counts.values())

def concentration(tokens):
    counts=Counter((tokens[i],tokens[i+1]) for i in range(len(tokens)-1))
    return sum(sorted(counts.values(),reverse=True)[:10])/float(max(1,len(tokens)-1))

def metrics(tokens,c,lex):
    observed=concentration(tokens)
    shuffled=list(tokens); rng=random.Random(13); baseline=[]
    for _ in range(200):
        rng.shuffle(shuffled); baseline.append(concentration(shuffled))
    mean=math.fsum(baseline)/200
    std=max(math.sqrt(math.fsum((x-mean)**2 for x in baseline)/200),1e-9)
    z=(observed-mean)/std
    return dict(unigram_entropy_bits=round(entropy(tokens),4),
                bigram_entropy_bits=round(entropy(list(zip(tokens,tokens[1:]))),4),
                type_token_ratio=round(len(set(tokens))/float(len(tokens) or 1),4),
                lexicon_alignment=round(sum(t in lex for t in tokens)/float(len(tokens) or 1),4),
                top10_bigram_conc=round(observed,4),baseline_mean_conc=round(mean,4),
                baseline_std_conc=round(std,6),z_score=round(z,3),
                p_value_one_tailed=round(.5*(1-math.erf(z/math.sqrt(2))),6),clauses_kept=c)

def validate_clauses(clauses,lex):
    for clause in clauses:
        assert clause and clause[-1] in ('fac','usa')
        assert all(t in lex for t in clause[:-1])
        assert sum(t not in lex for t in clause)==1
    tokens=[t for clause in clauses for t in clause]
    c=len(clauses); n=len(tokens)
    assert sum(t in lex for t in tokens)==n-c
    return tokens,round(1-c/n,4) if n else 0.0

def summarize(rows):
    def stat(key):
        values=[r['metrics'][key] for r in rows]
        return dict(min=min(values),max=max(values),mean=statistics.mean(values),median=statistics.median(values))
    return dict(runs=len(rows),nonempty=sum(bool(r['clauses']) for r in rows),
                sanitized_input_unchanged=sum(r['input']==r['sanitized_input'] for r in rows),
                identity_pass=sum(r['identity_holds'] for r in rows),lexicon_alignment=stat('lexicon_alignment'),z_score=stat('z_score'),
                lexicon_ge_0_91=sum(r['metrics']['lexicon_alignment']>=.91 for r in rows),
                z_ge_18_4=sum(r['metrics']['z_score']>=18.4 for r in rows),
                z_gt_30=sum(r['metrics']['z_score']>30 for r in rows))

def main():
    frozen=load('FREEZE.json')['files']
    for path,digest in frozen.items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    raw=(UP/'voynich_pipeline.py').read_bytes()
    assert [(i,b) for i,b in enumerate(raw) if b>127]==[(15090,146)]
    assert raw.splitlines()[417].lstrip().startswith(b'# Silence Transformers')
    adapted=raw[:15090]+b"'"+raw[15091:]
    execution=load('results/EXECUTION.json')
    assert execution['original_sha256']==hashlib.sha256(raw).hexdigest()
    assert execution['in_memory_sha256']==hashlib.sha256(adapted).hexdigest()
    assert execution['replaced_byte_offset_zero_based']==15090
    core=IndependentCore(ast.parse(adapted.decode('ascii')))
    spec=load('PROTOCOL.json'); controls=load('results/CONTROLS.json'); contexts=spec['controls']['contexts']
    vocabulary=[]
    for fid in contexts:
        context=core.context(fid); chars,units=core.maps(context)
        words=set(' '.join(list(chars.values())+list(units.values())).split())
        assert words<=core.lex and not {'fac','usa'}&core.lex
        vocabulary.append(dict(context=context,vocabulary=sorted(words),outside_MED_LEX=sorted(words-core.lex)))
    assert load('results/VOCABULARY.json')==dict(contexts=vocabulary,MED_LEX=sorted(core.lex))
    unit_keys=sorted(k for k in core.base if core.regex['EVA_WORD'].fullmatch(k))
    assert unit_keys==controls['unit_inventory']
    expected_inputs={}
    for family in ('uniform_eva','unit_draws'):
        for sample in range(spec['controls']['samples_per_family']):
            seed=spec['controls']['seed_base']+sample; rng=random.Random(seed); words=[]
            for _ in range(spec['controls']['words_per_sample']):
                if family=='uniform_eva':
                    length=rng.randint(*spec['controls'][family]['word_lengths'])
                    words.append(''.join(rng.choice(spec['controls'][family]['alphabet']) for _ in range(length)))
                else: words.append(rng.choice(unit_keys))
            expected_inputs[family,sample]=' '.join(words)
    expected_inputs['periodic_adversarial',0]=spec['controls']['periodic_adversarial']['cycle']*spec['controls']['periodic_adversarial']['repeats']
    assert len(expected_inputs)==spec['controls']['distinct_inputs']==41
    runs=controls['runs']; assert len(runs)==spec['controls']['total_runs']==205
    observed_keys=[]; clause_count=0; periodic=[]
    for row in runs:
        key=row['family'],row['sample']; fid=row['folio_context_input']
        observed_keys.append((*key,fid))
        assert row['input']==expected_inputs[key]
        assert row['seed']==(None if key[0]=='periodic_adversarial' else spec['controls']['seed_base']+key[1])
        clean=core.sanitize(row['input']); context=core.context(fid)
        assert clean==row['sanitized_input'] and context==row['context']
        clauses=core.clauses(clean,context)
        assert clauses==row['clauses'],(key,fid)
        tokens,identity=validate_clauses(clauses,core.lex); clause_count+=len(clauses)
        recomputed=metrics(tokens,len(clauses),core.lex)
        assert recomputed==row['metrics'],(key,fid,recomputed,row['metrics'])
        assert identity==row['predicted_lexicon_alignment']==recomputed['lexicon_alignment']
        assert row['identity_holds'] is True and len(tokens)==row['latin_token_count']
        if key[0]=='periodic_adversarial':
            chars,_=core.maps(context)
            expected_cycle=[chars[c] for c in 'qkeitlfpd']
            assert clauses==[expected_cycle*100+['fac']]
            assert len(tokens)==901 and len(clauses)==1
            expected_english={'astral':'When key light, Procedure by light with key.',
                              'poultice':'When cook moon, Procedure under moon.'}.get(context,'When key moon, Procedure under moon with key.')
            assert row['english_generated_not_translation']==[expected_english]
            periodic.append(dict(context=context,N=len(tokens),C=1,lexicon_alignment=identity,z_score=recomputed['z_score']))
    assert len(set(observed_keys))==205
    assert set(observed_keys)=={(family,sample,fid) for family,sample in expected_inputs for fid in contexts}
    published=load('results/PUBLISHED_AUDIT.json')
    decoded_list=csv_rows(UP/'output/decoded_folios.csv'); metric_list=csv_rows(UP/'output/metrics.csv'); input_list=csv_rows(UP/'input/voynich_full_transcription.csv')
    decoded={r['folio']:r for r in decoded_list}; archived_metrics={r['folio']:r for r in metric_list}; inputs={r['folio']:r for r in input_list}
    assert len(decoded)==len(decoded_list) and len(archived_metrics)==len(metric_list) and len(inputs)==len(input_list)
    assert set(decoded)==set(archived_metrics)==set(inputs)
    audit=[]
    for fid,row in decoded.items():
        tokens=row['latin'].split(); c=int(archived_metrics[fid]['clauses_kept']); n=len(tokens)
        outside=[t for t in tokens if t not in core.lex]
        assert len(outside)==c and set(outside)<= {'fac','usa'}
        formula=round(1-c/n,4) if n else 0.0
        direct=round(sum(t in core.lex for t in tokens)/(n or 1),4)
        observed=float(archived_metrics[fid]['lexicon_alignment'])
        assert observed==formula==direct
        audit.append(dict(folio=fid,N=n,C=c,published_lex=observed,formula_lex=formula,direct_lex=direct,
                          identity_holds=True,outside_lex=sorted(set(outside))))
    assert audit==published['rows'] and len(audit)==199
    replay_summary=[]
    for row in published['core_replays']:
        fid=row['folio_context_input']; clean=core.sanitize(inputs[fid]['text']); context=core.context(fid)
        assert clean==row['sanitized_input'] and context==row['context']
        clauses=core.clauses(clean,context); assert clauses==row['clauses']
        tokens,identity=validate_clauses(clauses,core.lex)
        recomputed=metrics(tokens,len(clauses),core.lex)
        assert recomputed==row['metrics']
        differences={k:dict(recomputed=v,published=archived_metrics[fid][k])
                     for k,v in recomputed.items() if float(archived_metrics[fid][k])!=v}
        latin_equal=' '.join(tokens)==decoded[fid]['latin']
        # General renderer is checked for saved-string consistency only.
        english_equal=' '.join(row['english_generated_not_translation'])==decoded[fid]['english']
        assert row['archived_metric_differences']==differences
        assert row['archived_latin_identical']==latin_equal and row['archived_english_identical']==english_equal
        replay_summary.append(dict(folio_context_input=fid,archived_latin_identical=latin_equal,
                                   archived_english_identical=english_equal,archived_metric_differences=differences))
    assert [r['folio_context_input'] for r in published['core_replays']]==spec['archived_results']['core_replay_folios']
    diagnostics=load('results/DIAGNOSTICS.json')
    names=sorted(core.lex); rename=dict(zip(names,names[1:]+names[:1]))
    assert rename==diagnostics['semantic_label_permutation']
    for result in diagnostics['permutation_results']:
        row=next(r for r in runs if r['family']==result['family'])
        tokens=[t for c in row['clauses'] for t in c]; changed=[rename.get(t,t) for t in tokens]
        after=metrics(changed,len(row['clauses']),core.lex)
        assert result['metrics_before']==row['metrics']==after==result['metrics_after']
        assert result['all_metrics_identical'] is True
        assert result['token_labels_changed']==sum(a!=b for a,b in zip(tokens,changed))
    diagnostic=diagnostics['sensitivity_identity_mapping']
    assert diagnostic['input']=='a'*100 and diagnostic['drop_ratio']==0
    selected=max(1,int(len(core.base)*diagnostic['drop_ratio']))
    assert selected==diagnostic['number_units_selected']==1
    assert diagnostic['permutation_of_single_value_is_identity'] is True
    clauses=core.clauses('a'*100,'botanical'); raw_tokens=core.tokenize('a'*100,'botanical')
    assert clauses==diagnostic['processed_clauses']==[['aqua','usa']]
    assert raw_tokens==['aqua']*100 and diagnostic['raw_token_count']==100
    base_h=entropy([t for c in clauses for t in c]); raw_h=entropy(raw_tokens)
    assert math.isclose(base_h,diagnostic['processed_entropy'],abs_tol=1e-14)
    assert math.isclose(raw_h,diagnostic['raw_entropy'],abs_tol=1e-14)
    drop=round(max(0.,(base_h-raw_h)/base_h)*100,2)
    assert drop==diagnostic['reported_drop_pct']==100.0
    summary=dict(status='NOT_TRANSLATION',upstream_commit=spec['upstream_commit'],
                 distinct_control_inputs=len(set(r['input'] for r in runs)),
                 controls={family:summarize([r for r in runs if r['family']==family])
                           for family in ('uniform_eva','unit_draws','periodic_adversarial')},
                 published_rows=len(audit),published_identity_pass=len(audit),replayed_folios=replay_summary,
                 meaning_recovered=False,translation_validated=False)
    assert summary==load('results/SUMMARY.json')
    result=dict(passed=True,frozen_files=len(frozen),upstream_code_executed=False,analysis_code_imported=False,
                code_adaptation_hashes_verified=True,context_vocabularies_checked=len(contexts),
                distinct_generated_inputs_reconstructed=len(expected_inputs),control_runs_checked=len(runs),
                clauses_reconstructed_and_identity_checked=clause_count,control_metric_rows_recomputed=len(runs),
                published_rows_lexical_identity_checked=len(audit),published_core_rows_independently_reconstructed=len(replay_summary),
                shuffle_trials_per_metric=200,semantic_renaming_cases_checked=len(diagnostics['permutation_results']),
                periodic_predictions=periodic,sensitivity_identity_mapping_drop_pct=drop,
                summary_exactly_reproduced=True,
                limits=['No independent semantic ground truth or translation verified.',
                        'Generators reconstructed exactly from fixed seeds; they are synthetic controls, not historical manuscript models.',
                        'General English renderer not independently reimplemented; periodic rendering predicted explicitly and archived replay strings checked for consistency.',
                        'BERT, full CLI, plots and general sensitivity behavior remain outside this verification.',
                        '199 published rows are source artifacts, not 199 independent manuscripts.'],
                decipherment_goal_achieved=False)
    (ROOT/'results/INDEPENDENT_VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__': main()
