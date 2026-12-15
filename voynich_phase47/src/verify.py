"""Independent explicit-dictionary verifier for phase47.

Real-data classifications use only A*, Fact(A), Suffix(A), Prefix(A) dynamic
programming. The frozen NFA class is loaded ONLY for exhaustive micro-toys.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]

def load(name):
    return json.loads((ROOT/name).read_text())

class DictionaryDP:
    def __init__(self,u,p,s):
        assert u and p and s and all(u|p|s)
        self.atoms=set(u)|{a+b for a in p for b in s}
        self.max_length=max(map(len,self.atoms))
        self.prefixes={''}; self.suffixes={''}; self.factors={''}
        for word in self.atoms:
            self.prefixes.update(word[:i] for i in range(1,len(word)+1))
            self.suffixes.update(word[i:] for i in range(len(word)))
            self.factors.update(word[i:j] for i in range(len(word)) for j in range(i+1,len(word)+1))
        self.alphabet=set(''.join(self.atoms))

    @lru_cache(maxsize=None)
    def closed(self,text):
        n=len(text); reached=[False]*(n+1); reached[0]=True
        for i in range(n):
            if not reached[i]: continue
            for j in range(i+1,min(n,i+self.max_length)+1):
                if text[i:j] in self.atoms: reached[j]=True
        return reached[n]

    @lru_cache(maxsize=None)
    def opened(self,text):
        if text in self.factors: return True
        n=len(text); reached=[False]*(n+1)
        # End of a potentially truncated first atom, including zero length.
        for i in range(min(n,self.max_length)+1):
            if text[:i] in self.suffixes: reached[i]=True
        for i in range(n+1):
            if not reached[i]: continue
            if n-i<=self.max_length and text[i:] in self.prefixes: return True
            for j in range(i+1,min(n,i+self.max_length)+1):
                if text[i:j] in self.atoms: reached[j]=True
        return False

def inventory():
    inv={role:set() for role in ('unigram','prefix','suffix')}
    with (ROOT/'sources/naibbe/naibbe_tables.csv').open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            role,table,letter=row['code'].split('_')
            glyph=row['glyphs']
            assert role in inv and glyph and all('a'<=c<='z' for c in glyph)
            inv[role].add(glyph)
    return inv

def independent_graph_check(inv):
    # States use (role,literal prefix), independently of integer trie creation.
    root=('root',''); graph={root:set()}
    for role,words in inv.items():
        graph[(role,'')]=set()
        for word in words:
            for i in range(len(word)+1): graph.setdefault((role,word[:i]),set())
    for role,words in inv.items():
        for word in words:
            for i in range(len(word)):
                graph[(role,word[:i])].add((role,word[:i+1]))
            graph[(role,word)].add(('suffix','') if role=='prefix' else root)
    graph[root].update([('unigram',''),('prefix','')])
    reverse={state:set() for state in graph}
    for state,neighbors in graph.items():
        for neighbor in neighbors: reverse[neighbor].add(state)
    def reach(edges):
        visited={root}; pending=[root]
        while pending:
            for neighbor in edges[pending.pop()]:
                if neighbor not in visited:
                    visited.add(neighbor); pending.append(neighbor)
        return visited
    assert reach(graph)==set(graph)==reach(reverse)
    return len(graph)

def clean_with_positions(raw):
    output=[]; positions=[]; i=0
    while i<len(raw):
        if raw.startswith('<->',i):
            output.append('.'); positions.append(i); i+=3
        elif raw[i]=='<':
            j=raw.index('>',i); i=j+1
        else:
            output.append(raw[i]); positions.append(i); i+=1
    text=''.join(output)
    left=len(text)-len(text.lstrip()); right=len(text.rstrip())
    return text[left:right],positions[left:right]

def parse(source):
    kept=[]; excluded=[]; locations={}
    for line_number,line in enumerate((ROOT/'sources'/(source+'.txt')).read_text().splitlines(),1):
        if not line.startswith('<f'): continue
        header,separator,remainder=line.partition('>')
        assert separator
        if '.' not in header or ',' not in header: continue
        locus,comma,kind=header[1:].partition(',')
        page,dot,number=locus.rpartition('.')
        if not number.isdigit() or '.' in page: continue
        if kind[0]=='!' or kind[1:2]!='P': continue
        raw=remainder.lstrip()
        clean,raw_indices=clean_with_positions(raw)
        record=dict(locus=locus,kind=kind,raw=raw,clean=clean)
        admitted=bool(clean) and all('a'<=c<='z' or c in '.,' for c in clean) and any('a'<=c<='z' for c in clean)
        if not admitted:
            excluded.append(record); continue
        tokens=[piece for piece in clean.replace(',','.').split('.') if piece]
        record.update(tokens=tokens,text=''.join(tokens))
        kept.append(record)
        letters=[index for c,index in zip(clean,raw_indices) if 'a'<=c<='z']
        assert ''.join(raw[i] for i in letters)==record['text']
        assert locus not in locations
        locations[locus]=dict(source_line=line_number,raw_character_indices=letters)
    return kept,excluded,locations

def positive_controls(dp):
    for atom in dp.atoms: assert dp.closed(atom)
    factors=dp.factors-{''}
    for factor in factors: assert dp.opened(factor)
    selected=sorted(dp.atoms)[::max(1,len(dp.atoms)//32)][:32]
    cuts=0
    for offset in range(0,len(selected),4):
        text=''.join(selected[offset:offset+4])
        assert dp.closed(text)
        for i in range(len(text)):
            for j in range(i+1,len(text)+1):
                assert dp.opened(text[i:j]); cuts+=1
    lines=[line for line in (ROOT/'sources/known_key_control.txt').read_text().splitlines() if line.strip()]
    tokens=0
    for line in lines:
        words=line.split(); tokens+=len(words)
        assert all(word in dp.atoms for word in words)
        text=''.join(words)
        assert dp.closed(text) and dp.opened(text)
    result=dict(all_atoms_closed=len(dp.atoms),distinct_atom_factors_open=len(factors),
                concatenation_cut_tests=cuts,archived_control_lines=len(lines),
                archived_control_tokens=tokens,unknown_key_recovery_test=False)
    assert result==load('results/CONTROLS.json')
    return result

def toy_controls():
    # Load the frozen class for toys only. No real CSV, corpus, controls or
    # result-producing functions from analyse.py are invoked here.
    namespace={'__name__':'phase47_toy_only','__file__':str(ROOT/'src/analyse.py')}
    exec(compile((ROOT/'src/analyse.py').read_text(),str(ROOT/'src/analyse.py'),'exec'),namespace)
    Grammar=namespace['Grammar']
    specifications=[({'ab'},{'a'},{'b'},'abc',7),
                    ({'abcd'},{'ab'},{'cd'},'abcd',6),
                    ({'a'},{'b'},{'c'},'abc',7),
                    ({'a','ab'},{'a','ab'},{'b','ba'},'abc',7),
                    ({'ab','b'},{'ba','b'},{'a','ab'},'abc',7)]
    strings=0; classifications=0
    for u,p,s,alphabet,max_length in specifications:
        dp=DictionaryDP(u,p,s); nfa=Grammar(u,p,s)
        for length in range(max_length+1):
            for sequence in product(alphabet,repeat=length):
                text=''.join(sequence)
                assert dp.closed(text)==nfa.run(text)
                assert dp.opened(text)==nfa.run(text,True)
                strings+=1; classifications+=2
        if dp.atoms=={'ab'}:
            assert dp.opened('baba') and not dp.closed('baba')
            assert not dp.opened('aa') and not dp.opened('bb')
        if dp.atoms=={'abcd'}: assert dp.opened('bc') and not dp.closed('bc')
        if dp.atoms=={'a','bc'}:
            assert dp.opened('b') and dp.opened('cb') and not dp.opened('bb')
    return dict(grammars=len(specifications),exhaustive_strings=strings,classifications=classifications,
                nfa_scope='Frozen NFA class used only for these micro-toys, never for real-data classifications.')

def certificate_check(row,certificate,dp,location):
    text=row['text']; start=certificate['start']; end=certificate['end']; factor=certificate['factor']
    assert certificate['locus']==row['locus']
    assert 0<=start<end<=len(text) and factor==text[start:end]
    assert not dp.opened(factor)
    assert dp.opened(factor[:-1]) and dp.opened(factor[1:])
    # Prefix-factor closure makes these sufficient to identify the first
    # failing prefix and the shortest failing suffix at that endpoint.
    assert not dp.opened(text[:end]) and dp.opened(text[:end-1])
    assert certificate['all_chars_in_inventory']==(set(factor)<=dp.alphabet)
    indices=location['raw_character_indices'][start:end]
    assert ''.join(row['raw'][i] for i in indices)==factor
    assert indices==sorted(indices) and len(indices)==len(set(indices))
    token_start=0; containing=None
    for i,word in enumerate(row['tokens']):
        token_end=token_start+len(word)
        if token_start<=start and end<=token_end:
            containing=dict(index=i,word=word,token_start=token_start,token_end=token_end)
        token_start=token_end
    assert token_start==len(text)
    return containing

def main():
    frozen=load('FREEZE.json')['files']
    assert len(frozen)==11
    for name,digest in frozen.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    inv=inventory(); u,p,s=[inv[k] for k in ('unigram','prefix','suffix')]
    dp=DictionaryDP(u,p,s)
    states=independent_graph_check(inv)
    toys=toy_controls(); controls=positive_controls(dp)
    summaries=[]; verification_sources=[]
    for source in ('ZL','IT'):
        kept,excluded,locations=parse(source)
        stored_lines=load('results/'+source+'_LINES.json')
        assert excluded==load('results/'+source+'_EXCLUDED.json')
        assert len(kept)==len(stored_lines)
        words={}; certificates=[]; stats=Counter(); single_examples=[]
        rejected_token_types=set(); rejected_token_occurrences=0
        for row,stored in zip(kept,stored_lines):
            closed=dp.closed(row['text']); opened=dp.opened(row['text'])
            assert not closed or opened
            result={**row,'closed_accepted':closed,'open_accepted':opened}
            stats['closed_lines']+=closed; stats['open_lines']+=opened
            for token in row['tokens']:
                if token not in words: words[token]=dict(atom=token in dp.atoms,concatenated=dp.closed(token))
                if not dp.opened(token):
                    assert not opened
                    rejected_token_types.add(token); rejected_token_occurrences+=1
            if not opened:
                certificate=stored['certificate']
                containing=certificate_check(row,certificate,dp,locations[row['locus']])
                result['certificate']=certificate; certificates.append(certificate)
                if containing is not None:
                    stats['certificates_wholly_within_one_input_token']+=1
                    if certificate['all_chars_in_inventory']:
                        stats['single_token_certificates_within_inventory_alphabet']+=1
                    if len(single_examples)<5:
                        single_examples.append(dict(locus=row['locus'],source_line=locations[row['locus']]['source_line'],
                            factor=certificate['factor'],text_start=certificate['start'],text_end=certificate['end'],
                            raw_start=locations[row['locus']]['raw_character_indices'][certificate['start']],
                            raw_end=locations[row['locus']]['raw_character_indices'][certificate['end']-1]+1,
                            containing_token=containing['word'],all_chars_in_inventory=certificate['all_chars_in_inventory']))
                else:
                    stats['certificates_crossing_input_separators']+=1
            assert result==stored,row['locus']
        assert certificates==load('results/'+source+'_CERTIFICATES.json')
        assert words==load('results/'+source+'_WORDS.json')
        sequence=[token for row in kept for token in row['tokens']]
        frequencies=Counter(c['factor'] for c in certificates)
        summary=dict(source=source,retained_lines=len(kept),excluded_lines=len(excluded),retained_tokens=len(sequence),
                     atom_tokens=sum(words[w]['atom'] for w in sequence),
                     concatenated_tokens=sum(words[w]['concatenated'] for w in sequence),
                     closed_lines=stats['closed_lines'],open_lines=stats['open_lines'],rejected_open_lines=len(certificates),
                     certificates_within_inventory_alphabet=sum(c['all_chars_in_inventory'] for c in certificates),
                     top_factors=[dict(factor=f,count=n) for f,n in sorted(frequencies.items(),key=lambda z:(-z[1],z[0]))[:20]])
        summaries.append(summary)
        verification_sources.append(dict(source=source,retained_lines_checked=len(kept),excluded_lines_checked=len(excluded),
                     distinct_token_classifications_checked=len(words),token_occurrences_checked=len(sequence),
                     certificates_checked=len(certificates),certificate_raw_source_offsets_checked=len(certificates),
                     certificates_wholly_within_one_input_token=stats['certificates_wholly_within_one_input_token'],
                     single_token_certificates_within_inventory_alphabet=stats['single_token_certificates_within_inventory_alphabet'],
                     certificates_crossing_input_separators=stats['certificates_crossing_input_separators'],
                     intrinsically_open_rejected_token_types=len(rejected_token_types),
                     intrinsically_open_rejected_token_occurrences=rejected_token_occurrences,
                     single_token_examples=single_examples))
    expected=dict(phase=47,boundary='NOT_TRANSLATION',inventory={k:len(v) for k,v in inv.items()},
                  atomic_language_size=len(dp.atoms),max_atom_length=dp.max_length,nfa_states=states,
                  nfa_all_reachable_and_coaccessible=True,sources=summaries,
                  fixed_repertoire_full_corpus_compatible=all(r['rejected_open_lines']==0 for r in summaries),
                  unknown_plaintext_key_search_run=False,new_plaintext_verified=False,decipherment_goal_achieved=False)
    assert expected==load('results/SUMMARY.json')
    report=dict(passed=True,frozen_files=len(frozen),atomic_dictionary_size=len(dp.atoms),max_atom_length=dp.max_length,
                independently_reconstructed_graph_states=states,all_graph_states_reachable_and_coaccessible=True,
                positive_controls=controls,exhaustive_toy_controls=toys,sources=verification_sources,
                real_data_classifier='Explicit dictionary A* DP; open DP uses Fact(A) union Suffix(A) A* Prefix(A). No NFA real-data classification reused.',
                certificate_scope='Every recorded factor rejected by independent DP; its immediate proper prefix and suffix accepted; first rejected prefix and source-character indices verified.',
                interpretation='Verified rejection of the fixed published glyph repertoire, including arbitrary concatenation and open edges. Not rejection of different glyph inventories, transcription corrections, historical languages or meaning.',
                decipherment_goal_achieved=False)
    (ROOT/'results/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('passed','frozen_files','atomic_dictionary_size','max_atom_length','independently_reconstructed_graph_states','positive_controls','exhaustive_toy_controls')},ensure_ascii=False))
    print(json.dumps(verification_sources,ensure_ascii=False))

if __name__=='__main__': main()
