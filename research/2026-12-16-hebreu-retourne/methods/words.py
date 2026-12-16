"""Exhaustive dictionary consistency test. No word frequencies or glosses used as a decoder."""
from terminal import *
from functools import lru_cache
from itertools import combinations
ATOM=dict(zip('shy','הבט'))
RNG_SEED=2026121671
BUDGET=500000
def bind(mapping,x,y,one_to_one):
    if len(x)!=len(y):return None
    new=dict(mapping)
    for c,d in zip(x,y):
        if c in new:
            if new[c]!=d:return None
        else:
            if one_to_one and d in new.values():return None
            new[c]=d
    return new
def positions(z):
    while z:
        bit=z&-z;yield bit.bit_length()-1;z-=bit
class Vocab:
    def __init__(self,words):
        self.words=words
        self.bylen=defaultdict(list)
        for w in sorted(words):self.bylen[len(w)].append(w)
    @lru_cache(None)
    def position(self,n,i,c):
        vs=self.bylen[n]
        bitmap=bytearray((len(vs)+7)//8)
        for j,w in enumerate(vs):
            if w[i]==c:bitmap[j>>3]|=1<<(j&7)
        return int.from_bytes(bitmap,'little')
    @lru_cache(None)
    def equal(self,n,i,k):
        vs=self.bylen[n]
        bitmap=bytearray((len(vs)+7)//8)
        for j,w in enumerate(vs):
            if w[i]==w[k]:bitmap[j>>3]|=1<<(j&7)
        return int.from_bytes(bitmap,'little')
    @lru_cache(None)
    def shape(self,pat,strict):
        n=len(pat);z=(1<<len(self.bylen[n]))-1
        for i,k in combinations(range(n),2):
            if pat[i]==pat[k]:z&=self.equal(n,i,k)
            elif strict:z&=~self.equal(n,i,k)
        return z
    def matches(self,pat,cur,strict):
        n=len(pat);z=self.shape(pat,strict)
        for i,c in enumerate(pat):
            if c in cur:z&=self.position(n,i,cur[c])
            elif strict and i==pat.index(c):
                for val in cur.values():z&=~self.position(n,i,val)
            if not z:break
        return z
    def search(self,phrase,key,strict,limit=BUDGET):
        steps=0;witnesses=0
        def recursion(todo,cur):
            nonlocal steps,witnesses
            if not todo:
                assert all(''.join(cur[i] for i in pat) in self.words for pat in phrase)
                witnesses+=1
                return
            best=None
            for i,pat in enumerate(todo):
                z=self.matches(pat,cur,strict)
                if not z:return
                if best is None or z.bit_count()<best[0]:
                    best=z.bit_count(),i,z
            _,i,z=best
            pat=todo[i]
            for j in positions(z):
                if witnesses>=2 or steps>=limit:return
                steps+=1
                nxt=bind(cur,pat,self.bylen[len(pat)][j],strict)
                assert nxt is not None
                recursion(todo[:i]+todo[i+1:],nxt)
        recursion(list(phrase),key)
        state=('multiple' if witnesses>=2 else 'limit' if steps>=limit else 'one' if witnesses else 'impossible')
        return dict(state=state,found=witnesses,steps=steps)
    def allows(self,cipher,plain,key,strict):
        for x,w in zip(cipher,plain,strict=True):
            if w not in self.words:return False
            j=self.bylen[len(w)].index(w)
            if not (self.matches(x,key,strict)>>j)&1:return False
            key=bind(key,x,w,strict)
            if key is None:return False
        return True
def counted(V,phrase,anchor,strict):
    p,mid,z=phrase
    assert not (set(p)&set(z))-set(anchor) and set(mid)<=set(anchor)
    def masks(t):
        c=Counter()
        for i in positions(V.matches(t,anchor,strict)):
            w=V.bylen[len(t)][i]
            k=bind(anchor,t,w,strict)
            assert k is not None
            c[sum(1<<HEBREW.index(d) for d in set(k.values())-set(anchor.values()))]+=1
        return c
    a,b=masks(p),masks(z)
    m=''.join(anchor[c] for c in mid)
    assert m in V.words
    n=sum(i*j for x,i in a.items() for y,j in b.items() if not strict or not (x&y))
    return dict(first=sum(a.values()),last=sum(b.values()),completions=n)
def code(rng):
    return dict(zip(HEBREW,rng.sample(list('abcdefghijklmnopqrstuvwxyz'),len(HEBREW))))
def encode(phrase,key):
    return [''.join(key[c] for c in w) for w in phrase]
def check_control(V,new):
    rng=random.Random(RNG_SEED)
    checks=[];real=[fold(w) for w in authentic()]
    for label,data in [('genesis',real),*new]:
        for start in range(0,min(20*7,len(data)-6) if label!='genesis' else 1,7):
            raw=list(map(fold,data[start:start+7]))
            enc=code(rng)
            anchor={enc[c]:c for c in 'הבט'}
            for tested,plain in ([('attested',raw)] if label=='genesis' else [('natural',raw),('injected',raw[:5]+['הבט']+raw[6:])]):
                cipher=encode(plain,enc)
                witness=V.allows(cipher,plain,anchor,True)
                trace=V.search(cipher,anchor,True)
                # A contradiction in the forced spelling of a repeated encrypted form.
                s=encode(['הבט'],enc)[0]
                bad=bind(bind({},s,'הבט',True),s,'בטה',True)
                conflict=(bad is None and not V.allows([s,s],['הבט','בטה'],anchor,True))
                checks.append(dict(source=label,offset=start,kind=tested,gold=int(witness),
                        reject_conflict=int(conflict),**trace))
    table("K_controls",checks)
    good=all(x['gold'] and x['reject_conflict'] and x['found']>0 for x in checks)
    cal={test:dict(n=len(vals),gold=sum(t['gold'] for t in vals),states=Counter(t['state'] for t in vals),max_steps=max(t['steps'] for t in vals)) for test in ['natural','injected','attested'] if (vals:=[x for x in checks if x['kind']==test])}
    obj=dict(passed=good,rejected_contradiction=sum(x['reject_conflict'] for x in checks),checks=cal,seed=RNG_SEED)
    save("K_gate",obj);print(obj,flush=True)
    return good
def main():
    new=list(works())
    f=old/'reference.words'
    assert sha(f.read_bytes())=='7842958058002eedd5fa44bf8f7cc4fd5857258eaba16efed6b0f1dbdb16e4c0'
    ref=[s for s in f.read_text().splitlines() if s]  # blank article breaks are not words
    lex=set(map(fold,ref))
    anchor_counts=dict(S127=len([w for w in ref if w=='הבט']),S127_words=len(ref),
                new=sum(q.count('הבט') for _,q in new),new_words=sum(len(q) for _,q in new))
    for _,ws in new:lex.update(map(fold,ws))
    assert set(''.join(lex))==set(HEBREW)
    V=Vocab(lex)
    print('lexicon',len(lex),anchor_counts,flush=True)
    if not check_control(V,new):return
    a,b,_=confirmed()
    results=dict(types=len(lex),token_counts=anchor_counts,cap=BUDGET,readings={})
    for name,edition in [('ZL',a),('IT',b)]:
        phrase=edition['f88r.11']['words']
        assert phrase[-3:]==['ykeor','shy','sam'] and len(phrase)==7
        for kind,bij in [('one_to_one',True),('allow_many_to_one',False)]:
            row=dict(individual={p:V.matches(p,ATOM,bij).bit_count() for p in phrase},
                        local=counted(V,phrase[-3:],ATOM,bij),
                        line=V.search(phrase,ATOM,bij))
            results['readings'][f'{name}_{kind}']=row
    save('K_summary',results);print(json.dumps(results,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
