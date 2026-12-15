"""Finite exhaustive word-equation solver. No language score, dictionary or answer lookup."""
from common import ABC,GLYPHS

def prefix_free(codes):
    return all(not a.startswith(b) and not b.startswith(a) for i,a in enumerate(codes) for b in codes[i+1:])

def decode(cipher,rule):
    inv={v:k for k,v in rule['code'].items()};words=[];errors=[];groups=[]
    for wi,raw in enumerate(cipher.split()):
        w=raw if rule['direction']==1 else raw[::-1];suffix=rule['suffix']
        if suffix:
            if not w.endswith(suffix):errors.append([wi,'suffix']);words.append('?');groups.append([]);continue
            w=w[:-len(suffix)]
        out=[];chunks=[];i=0
        while i<len(w):
            match=next((w[i:i+n] for n in [1,2,3] if w[i:i+n] in inv),None)
            if match is None:errors.append([wi,'unknown_code',i]);out.append('?');break
            out.append(inv[match]);chunks.append(match);i+=len(match)
        words.append(''.join(out));groups.append(chunks)
    return {'text':' '.join(words),'errors':errors,'groups':groups}

def solve(pairs,node_limit=2000000):
    nodes=0;solutions=[];exhausted=False
    class Limit(Exception):pass
    def tick():
        nonlocal nodes
        nodes+=1
        if nodes>node_limit:raise Limit
    def parse(plain,cipher,mapping):
        def visit(pi,ci):
            tick()
            if pi==len(plain):
                if ci==len(cipher):yield dict(mapping)
                return
            rest=plain[pi:];minimum=sum(len(mapping[c]) if c in mapping else 1 for c in rest)
            maximum=sum(len(mapping[c]) if c in mapping else 3 for c in rest)
            if not minimum<=len(cipher)-ci<=maximum:return
            c=plain[pi]
            if c in mapping:
                code=mapping[c]
                if cipher.startswith(code,ci):yield from visit(pi+1,ci+len(code))
                return
            for n in [1,2,3]:
                code=cipher[ci:ci+n]
                if len(code)!=n or any(code.startswith(old) or old.startswith(code) for old in mapping.values()):continue
                mapping[c]=code
                yield from visit(pi+1,ci+n)
                del mapping[c]
        yield from visit(0,0)
    def search(todo,mapping,direction,suffix):
        tick()
        if len(solutions)>=2:return
        if not todo:
            candidate={'direction':direction,'suffix':suffix,'code':dict(sorted(mapping.items()))}
            if candidate not in solutions:solutions.append(candidate)
            return
        # Deterministic constrained-first ordering, independent of expected answers.
        chosen=min(todo,key=lambda i:(len(set(pairs[i]['plain'])-set(mapping)),-sum(c in mapping for c in pairs[i]['plain']),len(pairs[i]['plain']),i))
        plain=pairs[chosen]['plain'];cipher=pairs[chosen]['cipher'];cipher=cipher if direction==1 else cipher[::-1]
        if suffix:cipher=cipher[:-len(suffix)]
        for m in parse(plain,cipher,dict(mapping)):
            search([i for i in todo if i!=chosen],m,direction,suffix)
            if len(solutions)>=2:return
    try:
        for direction in [1,-1]:
            strings=[p['cipher'] if direction==1 else p['cipher'][::-1] for p in pairs]
            for size in [0,1,2]:
                suffix=strings[0][-size:] if size else ''
                if any(not s.endswith(suffix) or not len(p['plain'])<=len(s)-size<=3*len(p['plain']) for p,s in zip(pairs,strings)):continue
                search(list(range(len(pairs))),{},direction,suffix)
                if len(solutions)>=2:break
            if len(solutions)>=2:break
    except Limit:exhausted=True
    status='ambiguous' if len(solutions)>=2 else 'resource_limit' if exhausted else 'unique_on_covered_letters' if solutions else 'inconsistent'
    return {'status':status,'nodes':nodes,'complete_search':not exhausted and len(solutions)<2,
            'models':solutions,'covered_letters':sorted(set(''.join(p['plain'] for p in pairs))),
            'uniqueness_scope':'Covered plaintext letters, suffix and direction; unused letters remain undetermined.'}

def complete_unlabelled(codes):
    codes=list(codes)
    for glyph in GLYPHS:
        if len(codes)==26:break
        if not any(glyph.startswith(c) or c.startswith(glyph) for c in codes):codes.append(glyph)
    return codes if len(codes)==26 else None

def no_hint(cipher):
    used=sorted(set(cipher)-{' '});codes=complete_unlabelled(used)
    if codes is None:return {'status':'abstain','reason':'No cheap countermodel constructed; no recovery claimed.'}
    rule={'direction':1,'suffix':'','code':dict(zip(ABC,codes))};other={**rule,'code':dict(rule['code'])}
    other['code']['a'],other['code']['b']=other['code']['b'],other['code']['a']
    return {'status':'ambiguous','models':[rule,other],'reason':'Two concrete prefix-code rules decode the fit differently; no plaintext information chooses between them.'}

def grouped(groups):
    structures=[]
    for direction in [1,-1]:
        words=groups if direction==1 else [[c[::-1] for c in w[::-1]] for w in groups]
        options=['']
        if words and all(w and w[-1]==words[0][-1] for w in words) and len(words[0][-1])<=2:options.append(words[0][-1])
        for suffix in options:
            bodies=[w[:-1] if suffix else w for w in words]
            if any(not w for w in bodies):continue
            used=sorted({c for w in bodies for c in w})
            if any(not 1<=len(c)<=3 for c in used) or len(used)>26 or not prefix_free(used):continue
            codes=complete_unlabelled(used)
            if codes is None:continue
            structures.append({'direction':direction,'suffix':suffix,'code':dict(zip(ABC,codes))})
    if not structures:return {'status':'inconsistent','structures':[],'models':[]}
    rule=structures[0];other={**rule,'code':dict(rule['code'])};other['code']['a'],other['code']['b']=other['code']['b'],other['code']['a']
    return {'status':'ambiguous','structures':structures,'models':[rule,other],
            'reason':'Groupings constrain units, not the plaintext labels of those units.'}
