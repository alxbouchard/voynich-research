"""Test the conditional probability bound, combinatorics and the four masking conditions."""
from compare128 import *
from graphs128 import *
from books127 import read_file,spell,getbook,ALPHA,FIT,N
from fractions import Fraction as F


def table(n,a,k):
    return {j:F(math.comb(a,j)*math.comb(n-a,k-j),math.comb(n,k))
            for j in range(max(0,k+a-n),min(k,a)+1)}


def checktails():
    tiny=[(n,a,k) for n in range(1,8) for a in range(n+1) for k in range(n+1)]
    tests=0
    margins=0
    for r,p in itertools.combinations_with_replacement(tiny,2):
        z=defaultdict(F)
        for x,p1 in table(*r).items():
            for y,p2 in table(*p).items():
                z[x+y]+=p1*p2
        n,a,k=map(sum,zip(r,p,strict=True))
        mu=sum(F(g*u,t) for t,g,u in [r,p])
        assert sum(z.values())==1 and sum(v*q for v,q in z.items())==mu
        margins+=1
        for j in z:
            v=score(n,a,k,j,float(mu))
            tail=sum(q for h,q in z.items() if (h-j)*(j-mu)>=0)
            assert math.exp(-v)+1e-11>=float(tail)
            tests+=1
    return margins,tests


def graph_tests():
    rng=random.Random(1280909)
    count=0
    for n in range(1,10):
        es=list(itertools.combinations(range(n),2))
        for ix in (range(1<<len(es)) if n<6 else [rng.getrandbits(len(es)) for _ in range(60)]):
            g=[0]*n
            for k,(i,j) in enumerate(es):
                if (ix>>k)&1:
                    g[i]|=1<<j
                    g[j]|=1<<i
            w=[rng.randint(1,400) for _ in g]
            possible=[m for m in range(1<<n) if all((1<<j)&g[i] for i,j in itertools.combinations(bits(m),2))]
            assert max(sum(w[j] for j in bits(m)) for m in possible)==maximum_clique(g,w)[0]
            q,s=maximum_clique(g,[1]*n)
            assert max(int.bit_count(m) for m in possible)==q
            def covers(free,k=0):
                if not free:
                    yield k
                else:
                    a=free[0]
                    for m in range(1<<(len(free)-1)):
                        cluster=[a]+[free[1+j] for j in bits(m)]
                        if not any(g[i]&(1<<j) for i,j in itertools.combinations(cluster,2)):
                            yield from covers([i for i in free if i not in cluster],k+1)
            assert len(color(g,s))==min(covers(list(range(n))))
            def all_pairs(free):
                if not free:
                    yield 0
                    return
                a=free[0]
                yield from all_pairs(free[1:])
                for j,b in enumerate(free[1:],1):
                    if g[a]&(1<<b):
                        for size in all_pairs(free[1:j]+free[j+1:]):
                            yield size+1
            assert len(matching(g)[0])==max(all_pairs(list(range(n))))
            count+=1
    return count


def inspections():
    rng=random.Random(835517)
    done=0
    for _ in range(30):
        pages=[[''.join(rng.choices('ABCDE',k=rng.randint(1,10))) for j in range(23)] for i in range(3)]
        mass,rows=analyse(pages,'toy',True)
        for r in rows:
            a,b=r['a'],r['b']
            for scope in ('bag','position'):
                t=r[scope+'_test']
                n,x=0,0
                expected=F(0)
                for page in pages:
                    local=Counter()
                    assigned=Counter()
                    for w in page:
                        collapsed='^'+w.replace(a,'*').replace(b,'*')+'$'
                        for j,c in enumerate(w,1):
                            if c!=a and c!=b:
                                continue
                            local[c]+=1
                            values={'len='+str(len(w)),'left='+collapsed[j-1],'right='+collapsed[j+1]}
                            values|={'len<='+str(l) for l in range(len(w),9)}
                            values|={'other='+q for q in w if q not in (a,b)}
                            if collapsed.count('*')>1:
                                values.add('multiple')
                            if j==1:
                                values.add('start')
                            if j==len(w):
                                values.add('end')
                            if t in values:
                                assigned[c]+=1
                    if local.total():
                        expected+=F(local[a]*assigned.total(),local.total())
                    x+=assigned[a]
                    n+=assigned.total()
                assert x==r[scope+'_a'] and n-x==r[scope+'_b']
                assert abs(r[scope+'_mean_a']-float(expected))<1e-7
                done+=1
    return done


def datasets():
    for key,ws in prev.latin().items():
        if key!='Coquina':
            yield key,'la',ws[:N]
    for key in ('guide_ar','kuz_ar'):
        if key=='guide_ar':
            source=UDHR/'guide_ar.json'
            assert rk.digest_bytes(source)==prev.INPUTS[key]
            ws=[w for t in prev.flat(h.load(source)['text']) for w in prev.bare(t)]
        else:
            ws=getbook(key)
        yield key,'jrb',spell(ws[:N],22)
    for row in h.read(ROOT.parent/'2026-12-15-ordre-des-mots/editions.csv'):
        key=row['work']
        if key in ['abud','aked','ran','menora','ralbag','ramban','semag']:
            w=read_file(row)
            yield key,'he',w[N:N*2]
            if key=='aked':
                yield 'aked3','he',w[2*N:3*N]


def encode(name,lang,ws,sizes,mode):
    assert len(ws)==N==sum(sizes)
    rng=random.Random(seed('128pairs',name,mode))
    alphabet='abcdefghilmnopqrstuxyz' if lang=='la' else ALPHA
    two=rng.sample(list(alphabet),12)
    pool=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ12345678')
    rng.shuffle(pool)
    keys={a:pool.pop() for a in alphabet}
    for a in two:
        keys[a]+=pool.pop()
    assert not pool
    count=Counter(''.join(ws))
    z=max(two,key=lambda k:count[k])
    lengths=sorted(len(w) for w in ws for c in w if c==z)
    tip=lengths[len(lengths)//2]
    text=[]
    index=0
    for n in sizes:
        p={a:(.5 if mode=='equal' else .9 if mode=='skew'
                else rng.choice([.05,.25,.5,.75,.95])) for a in two}
        pg=[]
        for w in ws[index:index+n]:
            u=''
            for a in w:
                if len(keys[a])==1:
                    u+=keys[a]
                elif mode=='imposed' and a==z:
                    u+=keys[a][int(len(w)>tip)]
                else:
                    u+=keys[a][int(rng.random()>=p[a])]
            pg.append(''.join(sorted(u)) if mode=='sorted' else u)
        text.append(pg)
        index+=n
    return text,{''.join(sorted(keys[a])) for a in two},''.join(sorted(keys[z])),tip


def experiments():
    sizes=[int(r['n'])-int(r['uncertain']) for r in h.read(prev.OUT/'by_page.csv')]
    rows=[]
    for name,lang,ws in datasets():
        for mode in ('equal','skew','sorted','imposed'):
            pages,same,target,tip=encode(name,lang,ws,sizes,mode)
            mass,tests=analyse(pages,name)
            allowed={'equal':'fair_ordered','skew':'ordered','sorted':'bags','imposed':'bags'}[mode]
            real={r['a']+r['b']:r for r in tests if r['a']+r['b'] in same}
            assert target in real
            values=dict(source=name,language=lang,rule=mode,sha_source=fp(ws),sha_cipher=fp([w for u in pages for w in u]),
                 tested=allowed,represented=len(real),truth=' '.join(sorted(same)),target=target,cutoff=tip,
                 ordinary_errors=sum(r[allowed] for q,r in real.items() if mode!='imposed' or q!=target),
                 special=int(real[target]['bags']),labels=real[target]['bag_test'],weight=real[target]['bag_L'],
                 ordered_split=sum(t['ordered'] for t in real.values()),
                 **bounds(mass,tests,'bags',False))
            rows.append(values)
        print('done',name,[(r['rule'],r['ordinary_errors'],r['special'],r['distinct']) for r in rows[-4:]],flush=True)
    h.write(OUT/'controls.csv',rows)
    assert len(rows)==48
    legal=[r for r in rows if r['rule']!='imposed']
    target=[r for r in legal if r['language']!='jrb']
    n=sum(not r['ordinary_errors'] for r in legal)
    power=sum(r['distinct']>=18 for r in target)
    found=sum(r['special'] for r in rows if r['rule']=='imposed')
    assert len(legal)==36 and len(target)==30
    return dict(legal_clean=n,total_legal=36,at_least_18=power,eligible=30,detected=found,imposed=12,
                passed=bool(n==36 and power>=27 and found>=11))


if __name__=='__main__':
    margins,tails=checktails()
    print('small',margins,tails,flush=True)
    graphs=graph_tests()
    direct=inspections()
    print('graphs',graphs,direct,flush=True)
    info=experiments()
    info.update(margins=margins,one_sided=tails,graphs=graphs,criteria=direct,budget=BUDGET,level=LEVEL)
    h.dump(OUT/'validation.json',info)
    print(info)
