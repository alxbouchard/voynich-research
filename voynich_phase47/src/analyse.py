"""Key-independent Naibbe support, including arbitrary spaces and open edges.

Uses only glyph forms from Greshko (2025), DOI10.1080/01611194.2025.2566408.
No plaintext letter values or language model enter the classifier.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import csv
import json
import re

ROOT=Path(__file__).resolve().parents[1]

def dump(name,data):
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results'/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def inventory():
    rows=list(csv.DictReader((ROOT/'sources/naibbe/naibbe_tables.csv').open(encoding='utf-8-sig')))
    result={role:{r['glyphs'] for r in rows if r['code'].startswith(role+'_')} for role in ['unigram','prefix','suffix']}
    assert all(re.fullmatch('[a-z]+',x) for ss in result.values() for x in ss)
    return result

class Grammar:
    def __init__(self,u,p,s):
        self.edges=[{}];self.eps=[set()]
        def node():
            self.edges.append({});self.eps.append(set());return len(self.edges)-1
        def trie(words):
            root=node();ends=[]
            for word in sorted(words):
                at=root
                for c in word:
                    if c not in self.edges[at]:self.edges[at][c]=node()
                    at=self.edges[at][c]
                ends.append(at)
            return root,ends
        ur,ue=trie(u);pr,pe=trie(p);sr,se=trie(s)
        self.eps[0].update([ur,pr])
        for n in ue+se:self.eps[n].add(0)
        for n in pe:self.eps[n].add(sr)
        def reach(start,graph):
            seen=set(start);todo=list(start)
            while todo:
                for n in graph[todo.pop()]:
                    if n not in seen:seen.add(n);todo.append(n)
            return seen
        graph=[set(row.values())|ee for row,ee in zip(self.edges,self.eps)]
        reverse=[set() for _ in graph]
        for n,neighbors in enumerate(graph):
            for j in neighbors:reverse[j].add(n)
        allstates=set(range(len(graph)))
        assert reach([0],graph)==allstates and reach([0],reverse)==allstates
        self.closure=[frozenset(reach([i],self.eps)) for i in range(len(graph))]
        self.start=self.closure[0];self.open_start=frozenset(allstates)
        self.alphabet=set(c for row in self.edges for c in row)

    @lru_cache(maxsize=None)
    def step(self,states,c):
        out=set()
        for n in states:
            dest=self.edges[n].get(c)
            if dest is not None:out.update(self.closure[dest])
        return frozenset(out)

    def run(self,text,opened=False):
        states=self.open_start if opened else self.start
        for c in text:
            states=self.step(states,c)
            if not states:return False
        return bool(states) if opened else 0 in states

    def certificate(self,text):
        states=self.open_start;end=None
        for j,c in enumerate(text):
            states=self.step(states,c)
            if not states:end=j+1;break
        assert end is not None
        start=0
        while start+1<end and not self.run(text[start+1:end],True):start+=1
        factor=text[start:end]
        assert not self.run(factor,True)
        assert self.run(factor[1:],True) and self.run(factor[:-1],True)
        return {'start':start,'end':end,'factor':factor,'all_chars_in_inventory':set(factor)<=self.alphabet}

def parse(source):
    kept=[];excluded=[]
    for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
        m=re.match(r'^<(f[^.>]+)\.(\d+),([^>]+)>\s*(.*)$',line)
        if not m:continue
        page,number,kind,raw=m.groups()
        if kind[0]=='!' or kind[1:2]!='P':continue
        clean=re.sub(r'<[^>]*>','',raw.replace('<->','.')).strip()
        record={'locus':page+'.'+number,'kind':kind,'raw':raw,'clean':clean}
        if not re.fullmatch('[a-z.,]+',clean) or not re.search('[a-z]',clean):
            excluded.append(record);continue
        record['tokens']=[s for s in re.split('[.,]',clean) if s]
        record['text']=''.join(record['tokens']);kept.append(record)
    return kept,excluded

def controls(grammar,atoms):
    for a in atoms:assert grammar.run(a)
    factors={a[i:j] for a in atoms for i in range(len(a)) for j in range(i+1,len(a)+1)}
    for f in factors:assert grammar.run(f,True)
    selected=sorted(atoms)[::max(1,len(atoms)//32)][:32]
    cut_tests=0
    for offset in range(0,len(selected),4):
        text=''.join(selected[offset:offset+4]);assert grammar.run(text)
        for i in range(len(text)):
            for j in range(i+1,len(text)+1):assert grammar.run(text[i:j],True);cut_tests+=1
    lines=[x for x in (ROOT/'sources/known_key_control.txt').read_text().splitlines() if x.strip()]
    for line in lines:
        tokens=line.split();assert all(t in atoms for t in tokens)
        text=''.join(tokens);assert grammar.run(text) and grammar.run(text,True)
    return {'all_atoms_closed':len(atoms),'distinct_atom_factors_open':len(factors),
            'concatenation_cut_tests':cut_tests,'archived_control_lines':len(lines),
            'archived_control_tokens':sum(len(l.split()) for l in lines),
            'unknown_key_recovery_test':False}

def main():
    inv=inventory();u,p,s=[inv[k] for k in ['unigram','prefix','suffix']]
    atoms=u|{a+b for a in p for b in s};grammar=Grammar(u,p,s)
    checks=controls(grammar,atoms)
    summary=[]
    for source in ['ZL','IT']:
        kept,excluded=parse(source);lines=[];word_cache={};certs=[]
        for row in kept:
            for token in row['tokens']:
                if token not in word_cache:word_cache[token]={'atom':token in atoms,'concatenated':grammar.run(token)}
            text=row['text'];closed=grammar.run(text);opened=grammar.run(text,True)
            assert not closed or opened
            result={**row,'closed_accepted':closed,'open_accepted':opened}
            if not opened:
                c={'locus':row['locus'],**grammar.certificate(text)};certs.append(c);result['certificate']=c
            lines.append(result)
        words=[w for row in kept for w in row['tokens']]
        total=len(words);factors=Counter(c['factor'] for c in certs)
        stat={'source':source,'retained_lines':len(kept),'excluded_lines':len(excluded),'retained_tokens':total,
              'atom_tokens':sum(word_cache[w]['atom'] for w in words),
              'concatenated_tokens':sum(word_cache[w]['concatenated'] for w in words),
              'closed_lines':sum(r['closed_accepted'] for r in lines),
              'open_lines':sum(r['open_accepted'] for r in lines),'rejected_open_lines':len(certs),
              'certificates_within_inventory_alphabet':sum(c['all_chars_in_inventory'] for c in certs),
              'top_factors':[{'factor':f,'count':n} for f,n in sorted(factors.items(),key=lambda x:(-x[1],x[0]))[:20]]}
        summary.append(stat)
        dump(source+'_LINES.json',lines);dump(source+'_EXCLUDED.json',excluded)
        dump(source+'_WORDS.json',word_cache);dump(source+'_CERTIFICATES.json',certs)
    dump('CONTROLS.json',checks)
    result={'phase':47,'boundary':'NOT_TRANSLATION','inventory':{k:len(v) for k,v in inv.items()},
            'atomic_language_size':len(atoms),'max_atom_length':max(map(len,atoms)),
            'nfa_states':len(grammar.edges),'nfa_all_reachable_and_coaccessible':True,
            'sources':summary,'fixed_repertoire_full_corpus_compatible':all(r['rejected_open_lines']==0 for r in summary),
            'unknown_plaintext_key_search_run':False,'new_plaintext_verified':False,'decipherment_goal_achieved':False}
    dump('SUMMARY.json',result)
    print(json.dumps(result))

if __name__=='__main__':main()
