"""Test global keys, homophones, and exact profile-preserving false witnesses."""
from bound126 import *
import itertools


def hidden(words,n,rng,homophones):
    alphabet=h.ALPHA+(h.FINAL if n==27 else '')
    assert set(''.join(words))<=set(alphabet) and len(alphabet)==n
    letters=list(alphabet)
    rng.shuffle(letters)
    if homophones:
        letters+=rng.sample(letters,35-n)
    signs=list(SIGNS)
    rng.shuffle(signs)
    key=dict(zip(signs,letters))
    buckets=defaultdict(list)
    for s,a in key.items():
        buckets[a].append(s)
    out=[]
    for w in words:
        enc=[rng.choice(buckets[a]) for a in w]
        rng.shuffle(enc)
        out.append(''.join(enc))
    assert all(sorted(key[c] for c in y)==sorted(x) for x,y in zip(words,out,strict=True))
    return out,key


def frequencies(ws):
    out=defaultdict(Counter)
    for w in ws:
        out[len(w)].update(w)
    return out


def concentrated(ws):
    # First pass through all doubles. An eligible donor can be used only once.
    t=highest(Counter(''.join(ws)))[0]
    donors=defaultdict(dict)
    out=list(ws)
    for i,w in enumerate(ws):
        if w.count(t)==1:
            donors[len(w)][i]=w
    changed=0
    for i,w in enumerate(ws):
        if t in w:
            continue
        d=donors[len(w)]
        if len(d)<2:
            continue
        for a,r in Counter(w).items():
            if r!=2:
                continue
            candidates=list(itertools.islice((j for j,y in d.items() if a not in y),2))
            if len(candidates)<2:
                continue
            out[i]=w.replace(a,t)
            for j in candidates:
                out[j]=d.pop(j).replace(t,a)
            changed+=1
            break
    assert all(wordpattern(w)==wordpattern(v) for w,v in zip(ws,out,strict=True))
    assert frequencies(ws)==frequencies(out)
    assert counts(out)[t]==counts(ws)[t]+changed
    return out,changed


def synthetic(k,n,i,ws,rng,p):
    enc,key=hidden(ws,n,rng,False)
    hc,hk=hidden(ws,n,rng,True)
    syn,count=concentrated(enc)
    q=assess(k,n,i,enc)
    a=assess(k,n,i,hc)
    b=assess(k,n,i,syn)
    same=['count','gap','gap_by_length']
    # A tie at the global maximum can pick a different named sign. Check the
    # length gap with the mapped sign to avoid conflating that with reordering.
    assert all(q[x]==p[x] for x in same[:2])
    assert byletter(ws,key[q['sign']])[1]['gap_by_length']==q['gap_by_length']
    assert a['count']<=p['count']
    for tab,decoder in [(enc,key),(hc,hk)]:
        letters=counts(ws)
        for s,value in counts(tab).items():
            assert value<=letters[decoder[s]]
        before=bylength(ws)[1]
        for s,vals in bylength(tab)[1].items():
            assert all(v<=before[decoder[s]][l] for l,v in vals.items())
    return dict(work=k,unit=n,block=i,source_count=p['count'],bijective_count=q['count'],
         homo_count=a['count'],manipulated_count=b['count'],pair_swaps=count,
         wrong_global=0,wrong_by_length=0,plain_gap=p['gap'],cipher_gap=q['gap'],
         homo_gap=a['gap'],artificial_gap=b['gap'],plain_cond=p['gap_by_length'],cipher_cond=q['gap_by_length'],
         homo_cond=a['gap_by_length'],artificial_cond=b['gap_by_length'],
         sha_cipher=q['sha256'],sha_homo=a['sha256'],sha_changed=b['sha256'])


def main():
    rng=random.Random(MASK_SEED)
    readings=[]
    controls=[]
    import_books=dict(public_inputs())
    import_books['kuz_ar']=getbook('kuz_ar')
    for k,ws in import_books.items():
        for n in SIZES:
            for i,part in parts(spell(ws,n)):
                r=assess(k,n,i,part)
                readings.append(r)
                if i>0 and not k.endswith('_ar'):
                    controls.append(synthetic(k,n,i,part,rng,r))
    for k,ws in latin().items():
        for i,part in parts(ws):
            readings.append(assess(k,'latin',i,part))
    h.write(OUT/'transfer.csv',readings)
    h.write(OUT/'masked.csv',controls)
    stats=[]
    for n in SIZES:
        complete=[r for r in readings if r['unit']==n and r['block']==0 and not r['work'].endswith('_ar')]
        assert len(complete)==8
        mask=[r for r in controls if r['unit']==n]
        for short,long in [('gap','gap'),('cond','gap_by_length')]:
            def passed(k):return sum(r[k+'_'+short]==0 for r in mask)
            a=sum(r[long]==0 for r in complete)
            b=passed('plain')
            c=len(mask)-passed('artificial')
            stats.append(dict(rule=short,size=n,books_ok=a,books_total=len(complete),blocks_ok=b,total=len(mask),
                        cipher_ok=passed('cipher'),homo_ok=passed('homo'),detected=c,
                        condition_met=int(a==8 and 100*b>=95*len(mask) and 100*c>=90*len(mask))))
    h.write(OUT/'gates.csv',stats)
    print(stats)


if __name__=='__main__':
    main()
