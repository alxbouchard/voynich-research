"""A row is a disjunction of partial dictionaries. All rows must choose consistent entries."""
from data153 import *
from functools import lru_cache

def cover(parts,word,key,width):
    """Infer every map that converts the input units to this output in full."""
    if not len(parts)<=len(word)<=width*len(parts):return
    if not parts:
        if not word:yield tuple(sorted(key.items()))
        return
    sym=parts[0]
    if sym in key:
        v=key[sym]
        if word.startswith(v):yield from cover(parts[1:],word[len(v):],key,width)
    else:
        for span in range(1,width+1):
            if span<=len(word):
                key[sym]=word[:span]
                yield from cover(parts[1:],word[span:],key,width)
                del key[sym]

def alternatives(labels,strings,model):
    offers={}
    for src in labels:
        if model=='stream':
            pieces={s[p:p+len(src)] for s in strings for p in range(len(s)-len(src)+1)}
        else:pieces=set(strings)
        for dst in sorted(pieces):
            for constraints in cover(src,dst,{},1 if model=='stream' else 2):
                offers.setdefault(constraints,(src,dst))
    return offers

def create(labels,targets,model,idx):
    return {i:alternatives(labels[i],targets[i],model) for i in idx}

def apply(s,table):
    return ''.join(table[ch] for ch in s) if set(s)<=table.keys() else None

def holds(s,arr,m):
    if s is None:return False
    return any(s in a for a in arr) if m=='stream' else s in arr

def agrees(values,key):
    return all(key.get(x,y)==y for x,y in values)

def satisfied(rows,key):
    return {i for i,v in rows.items() if any(all(key.get(x)==y for x,y in a) for a in v)}

def successes(labels,strings,m,key):
    return {i for i,v in strings.items() if any(holds(apply(a,key),v,m) for a in labels[i])}

def conflicts(rows):
    keys=[]
    masks={}
    touched=defaultdict(int)
    values=defaultdict(int)
    for i,v in rows.items():
        masks[i]=0
        for a in sorted(v):
            p=1<<len(keys)
            masks[i]|=p
            keys.append(a)
            for x,y in a:
                touched[x]|=p
                values[x,y]|=p
    all_bits=(1<<len(keys))-1
    ok=[]
    for a in keys:
        bad=0
        for x,y in a:bad|=touched[x]^values[x,y]
        ok.append(all_bits^bad)
    return keys,ok,masks

def bits(v):
    while v:
        first=v&-v
        yield first.bit_length()-1
        v^=first

class Graph:
    """Exact maximum multipartite clique. At most one vertex per represented rank."""
    def __init__(self,rows):
        self.keys,self.ok,self.masks=conflicts(rows)
        self.all=(1<<len(self.keys))-1
        self.rows=rows
    def key(self,choice):
        d={}
        for _,j in choice:
            assert agrees(self.keys[j],d)
            d.update(self.keys[j])
        return d
    def find(self,required,idx=None,different=None):
        # Missing variables in a completed selection are genuinely free.
        items=tuple(sorted(self.rows if idx is None else idx))
        if required<0 or required>len(items):return None
        def go(remaining,which,must,prefix):
            if must==0:
                if different is None or apply(different[0],self.key(prefix))!=different[1]:return prefix
                return
            sizes=[((self.masks[i]&which).bit_count(),i) for i in remaining]
            sizes.sort()
            if sum(n!=0 for n,i in sizes)<must:return
            if different is not None:
                out=apply(different[0],self.key(prefix))
                if out==different[1]:return
            # Each selected row is the first non-skipped row in order of its current size.
            left=[i for n,i in sizes if n]
            while len(left)>=must:
                i=left.pop(0)
                candidates=self.masks[i]&which
                for j in bits(candidates):
                    nxt=which&self.ok[j]
                    if must>1 and sum(bool(nxt&self.masks[r]) for r in left)<must-1:continue
                    done=go(left,nxt,must-1,prefix+((i,j),))
                    if done is not None:return done
        return go(items,self.all,required,())
    def best(self):
        for n in range(len(self.rows),-1,-1):
            solution=self.find(n)
            if solution is not None:
                key=self.key(solution)
                assert len(satisfied(self.rows,key))==n
                return n,solution,key
        raise AssertionError

def predict(labels,graph,training=OTHER,hidden=HOLD):
    fit=graph.find(len(training),training)
    if fit is None:return None,{}
    first=graph.key(fit)
    pred={}
    for j in hidden:
        for side,s in enumerate(labels[j]):
            y=apply(s,first)
            if y is not None and graph.find(len(training),training,(s,y)) is None:
                pred[j,side]=y
    return first,pred

def print_key(key):
    return ' '.join(x+'='+y for x,y in sorted(key.items()))

def candidates(pair,sequences,model,key):
    for side,v in enumerate(pair):
        y=apply(v,key)
        if holds(y,sequences,model):yield side+1,v,y
