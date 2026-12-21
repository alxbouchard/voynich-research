"""Count masked two-group opportunities, not outcomes. Use R11 project ASCII only."""
import sys
import hashlib
from collections import Counter,defaultdict
from pathlib import Path
import json
from dataclasses import dataclass
from importlib import util
from dataclasses import replace

@dataclass(frozen=True)
class Join:
    role:str
    loc:str
    j:int
    sheet:str
    hand:str
    currier:str
    section:str
    first:str
    @property
    def q(self): return self.sheet[0]
    @property
    def page(self): return self.loc.split('.')[0]
    def key(self):
        return self.q, self.hand, self.currier, self.section, self.first
    def idx(self):
        return self.loc,self.j,self.role

def load(folder):
    f=folder / 'research/2026-12-20-round-11/corpus.py'
    if hashlib.sha256(f.read_bytes()).hexdigest()!='353046973e8fe95c222bd40c01222da965f68ae86aa9827cdc35d567d2ae254c':
        raise RuntimeError('R11 source version')
    spec=util.spec_from_file_location('corpus',f)
    lib=util.module_from_spec(spec)
    sys.modules['corpus']=lib
    spec.loader.exec_module(lib)
    return lib

def candidates(a):
    if not a.regular or a.currier not in ('A','B') or a.hand not in '12345' or a.section not in 'ABCHPSTZ':
        return
    # Strictly inner second group. Do not inspect target spelling, size or outcome.
    for j in range(0,len(a.words)-2):
        if a.edges[j:j+2] != ('.','.') or not a.readable(j) or not a.readable(j+1): continue
        if 'D' not in a.edges and 'U' not in a.edges:
            if j==0: role='L'
            elif j>=2 and a.edges[j-2:j]==('.','.'): role='M'
            else: continue
        elif j>0 and a.edges[j-1]=='D' and a.edges.count('D')==1 and 'U' not in a.edges:
            role='D'
        else: continue
        yield Join(role,a.loc,j,a.sheet,a.hand,a.currier,a.section,a.words[j])

def matched(joins,role='D',level='q',pos=False):
    ctr=defaultdict(list)
    for x in joins:
        if x.role=='M':ctr[x.key()].append(x)
    pairs=[]
    for a in joins:
        if a.role!=role: continue
        for b in ctr[a.key()]:
            if a.loc==b.loc:continue
            if level=='sheet' and a.sheet!=b.sheet:continue
            if level=='page' and a.page!=b.page:continue
            if pos and a.j!=b.j:continue
            pairs.append((a,b))
    return pairs

def count(joins,role,level,pos):
    pairs=matched(joins,role,level,pos)
    prior={a for a,b in pairs}
    return [len(prior),len({a.q for a in prior}),len({a.sheet for a in prior}),len({a.hand for a in prior}), len({a.first for a in prior})]

def basic(folder,mask=False):
    byid = {}
    lib=load(folder)
    results={}
    for name in ('ZL','IT'):
        folder_in=folder/'voynich_20261028/data'
        if not lib.source(folder_in,name).isascii(): raise ValueError('Non-ASCII')
        seq=lib.records(folder_in,name)
        if mask:
            seq=[replace(a,words=tuple('w' if (j%2 and lib.PLAIN(w)) else w
                                       for j,w in enumerate(a.words))) for a in seq]
        byid[name]={a.loc: a.edges for a in seq}
        results[name]=[w for a in seq for w in candidates(a)]
    return results,byid

def allocate(joins,role,edges,used=None,match_right=False):
    """Match total or remaining groups. Fewest options first, no repeated line."""
    used=set() if used is None else set(used)
    def width(a):
        return len(edges[a.loc])-(a.j if match_right else 0)
    pairs=[(a,b) for a,b in matched(joins,role) if width(a)==width(b)]
    choices=Counter(a.loc for a,b in pairs)
    def order(pair):
        a,b=pair
        return (choices[a.loc],a.page!=b.page,a.sheet!=b.sheet,a.loc,b.loc,b.j)
    keep=[]
    for a,b in sorted(pairs,key=order):
        if a.loc in used or b.loc in used: continue
        used.update([a.loc,b.loc])
        keep.append((a,b))
    return keep

def summary(pairs):
    assert len(set(x.loc for p in pairs for x in p))==len(pairs)*2
    return dict(pairs=len(pairs),anchors=len({a.first for a,b in pairs}),
                quires=dict(sorted(Counter(a.q for a,b in pairs).items())),
                hands=dict(sorted(Counter(a.hand for a,b in pairs).items())),
                currier=dict(sorted(Counter(a.currier for a,b in pairs).items())),
                sheets=len({a.sheet for a,b in pairs}),
                same_page=sum(a.page==b.page for a,b in pairs),
                same_sheet=sum(a.sheet==b.sheet for a,b in pairs))

def ideal(n):
    """Design illustration only. Independent pairs and no ties, one-sided 5%."""
    from math import comb
    def tail(p,k):
        return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
    k=next(i for i in range(n+2) if tail(0.5,i)<=0.05)
    return dict(n=n,critical=k,p0=round(tail(0.5,k),6),p65=round(tail(0.65,k),6),
                p70=round(tail(0.70,k),6))

def run(folder):
    r,edge_sets=basic(folder)
    out={}
    for key,entries in r.items():
        out[key]={role:dict(eligible=sum(x.role==role for x in entries),
              any_match=count(entries,role,'q',False)[0],
              same_index=count(entries,role,'q',True)[0] if role=='D' else None)
              for role in ('L','D')}
    strict=sorted([a for a in set(r['IT']).intersection(r['ZL'])
                   if edge_sets['ZL'][a.loc]==edge_sets['IT'][a.loc]],key=lambda a: a.idx())
    out["common_endpoints"]={role:count(strict,role,'q',False)[0] for role in ('L','D')}
    out['common_D_same_index']=count(strict,'D','q',True)[0]
    edges=edge_sets['ZL']
    sets={}
    for scope in ('all','odd'):
        # In odd: L uses odd anchors only. At D the anchor is set by the markup.
        # Odd control anchors prevent reusing target spellings as possible matching keys.
        eligible=[a for a in strict if scope=='all' or a.role!='M' or a.j%2==0]
        sets[scope]={}
        L=allocate(eligible,'L',edges)
        D=allocate(eligible,'D',edges)
        newD=allocate(eligible,'D',edges,{x.loc for pair in L for x in pair})
        sets[scope]={'L':L,'D':D,'D_after_L':newD}
        out[scope]={key:summary(pairs) for key,pairs in sets[scope].items()}
    # Hard mask readable even fields before re-running the L test matching.
    masked,edited=basic(folder,mask=True)
    assert edited==edge_sets
    same=sorted([a for a in set(masked['IT']).intersection(masked['ZL'])
                 if a.j%2==0 and a.role in ('M','L') and edge_sets['ZL'][a.loc]==edge_sets['IT'][a.loc]],
                 key=lambda a:a.idx())
    if allocate(same,'L',edges)!=sets['odd']['L']:
        raise ValueError('Masked matching changed')
    assert same==[a for a in strict if a.j%2==0 and a.role in ('M','L')]
    other=allocate(same,'L',edges,match_right=True)
    sets['odd']['right']=other
    out['odd']['right']=summary(other)
    out['mask_even_check']=True
    pairs=sets['odd']['L']+other
    assert all(a.j == 0 and b.j%2==0 and b.j>=2 for a,b in pairs)
    reserved={v.loc for p in pairs for v in p}
    known={a.first for a,b in pairs}
    pool=[a for a in same if a.loc not in reserved and a.first not in known]
    out['separate_training_counts']={q:dict(Counter(a.role for a in pool if a.q==q)) for q in 'MT'}
    out['reused_lines_in_right']=len({x.loc for p in other for x in p} &
                                     {x.loc for p in sets['odd']['L'] for x in p})
    out['reserved_lines']=len(reserved)
    out['reserved_anchors']=len(known)
    out['training_lines']={q:len({a.loc for a in pool if a.q==q}) for q in 'MT'}
    out['per_quire']={q:dict(sorted(Counter(a.hand for a,b in sets['odd']['L'] if a.q==q).items())) for q in 'MT'}
    nums=[39,56]+[len(p) for s in sets.values() for p in s.values()]
    out['ideal_only']=[ideal(n) for n in sorted(set(nums))]
    return out,sets,edges

if __name__=='__main__':
    import csv
    if len(sys.argv)!=3: raise SystemExit('python3 -I -B inventaire.py ROOT NEW_OUTPUT_DIR')
    base=Path(sys.argv[2])
    if base.exists(): raise SystemExit('Choose an unused output directory.')
    out,sets,edges=run(Path(sys.argv[1]))
    base.mkdir(parents=True,exist_ok=False)
    (base/'effectifs.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='ascii')
    for name,pairs in sets.items():
        for key,arr in pairs.items():
            if name != 'odd' or key not in ('L','right'):
                continue
            with (base/(name+'_'+key+'.csv')).open('w',encoding='ascii',newline='') as f:
                w=csv.writer(f,lineterminator='\n')
                w.writerow('site,anchor_group,control,control_anchor_group,first,site_fields,control_fields,quire,hand,section,currier,site_sheet,control_sheet'.split(','))
                for a,b in arr:
                    w.writerow((a.loc,a.j+1,b.loc,b.j+1,a.first,len(edges[a.loc])+1,len(edges[b.loc])+1,a.q,a.hand,
                                 a.section,a.currier,a.sheet,b.sheet))
    print('Inventory only. No classification of successor forms.')
