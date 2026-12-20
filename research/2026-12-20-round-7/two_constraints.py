"""One fixed, descriptive reconstruction of B prose. See PROTOCOL.md.

Line parsing, model v4 and line exclusions are taken from our reviewed
issue 21 verification. Local analysis.py had SHA256
06864efceb9e4f911eb0c2e48d907514936c4ae4c42616fb413f72c1562be75a.
No source is loaded at runtime. No other models are fitted here.
"""
import sys,re,csv,json,hashlib,math,argparse
from pathlib import Path
from collections import Counter,defaultdict
from dataclasses import dataclass
import numpy as np
if not __debug__:raise ValueError('Please run with assertions enabled')
PINS={"ZL3b-n.txt":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc","IT2a-n.txt":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5","REGLAGES4.json":"d9666f09586a3e652ca7fa4f2975fcc71e52dee68778889ed2002568fbf73937"}
PINS['common-loci.csv']='2963425e690144b47e7c3c2b775ceb6d0d27c76c5e224b1363da3701ec5146b4'
PINS['per-seed.csv']='42f31cf246dedcf94712753b783ec0dc0bf70d7e11f5ce9265147da16e1b80a3'
def hash256(b): return hashlib.sha256(b).hexdigest()
def read(path,h):
    p=Path(path)
    if p.is_symlink() or not p.is_file(): raise ValueError(p)
    b=p.read_bytes()
    if hash256(b)!=h: raise ValueError(('hash mismatch',p))
    return b
def report(path,rows):
    assert rows
    with (RESULTS/path).open('w',encoding='utf8',newline='') as w:
        d=csv.DictWriter(w,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        d.writeheader()
        for row in rows:
            d.writerow({k:('%.10g'%v if isinstance(v,(float,np.floating)) else v) for k,v in row.items()})
@dataclass(frozen=True)
class Line:
    panel:str
    num:int
    loc:str
    lang:str
    hand:str
    start:bool
    end:bool
    segments:tuple
    src:str
    order:int
    @property
    def id(self):return self.panel+'.'+str(self.num)
    @property
    def n(self):return sum(len(s) for s in self.segments)
    @property
    def left(self):return self.segments[0][0] if self.segments[0] else None
    @property
    def right(self):return self.segments[-1][-1] if self.segments[-1] else None
    @property
    def strata(self):return ('all','L'+self.lang,'H'+self.hand)
    @property
    def origin(self):return re.match('f[0-9]+',self.panel)[0]
STRATA=('all','LA','LB','H1','H2','H3','H4','H5','H?','L?')
START=re.compile(r'^<(f\d+[rv]\d*)>\s*<!([^>]*)>')
ITEM=re.compile(r'^<(f\d+[rv]\d*)\.(\d+)([a-z]?),([^\s>;]+)(?:;([^>]+))?>\s*(.*)$')
OPT=re.compile(r'\[([^:\]]*):[^\]]*\]')
def first(s):
    return OPT.sub(r'\1',s).replace('{','').replace('}','')
def field(s,src,strict):
    if strict and any(x in s for x in '[,]'):return None
    s=first(s)
    rx=r'(?:[A-Z][0-9a-z])+' if src=='RF' else r'[a-z]+'
    return s if re.fullmatch(rx,s) else None
def parse(lines,src,ref=None,strict=False):
    marks={}
    clauses={}
    idx=0
    tally=Counter()
    for s in lines:
        h=START.match(s)
        if h:
            marks[h[1]]=dict(re.findall(r'\$([A-Z])=([^ >]+)',h[2]))
        it=ITEM.match(s)
        if not it or (src=='LSI' and it[5]!='H'):continue
        idx+=1
        p,num,extra,loc,_,raw=it.groups()
        if not loc.endswith('P0'):continue
        tally['P0']+=1
        if loc[0] not in '+@*':
            tally['same_or_other']+=1
            continue
        name=p+'.'+num
        if extra:
            tally['noninteger']+=1
            continue
        a=re.sub(r'<![^>]*>','',raw).strip().replace('!','')
        start='<%>' in a
        end='<$>' in a
        q=marks.get(p,{})
        lang=q.get('L','?')
        hand=q.get('H','?')
        if hand not in list('12345'):hand='?'
        if lang not in ['A','B']:lang='?'
        if src in ('RF','LSI'):
            r=ref.get(name)
            if not r or loc[0]!=r.loc:
                tally['unmatched']+=1
                continue
            start=r.start
            if src=='RF':end=r.end
            lang,hand=r.lang,r.hand
        a=re.sub(r'<(?:%|\$|@[^>]*)>','',a)
        seg=[]
        for g in re.split(r'<[-~]>',a):
            # Any empty edge is preserved as a lost slot, never bridged.
            parts=[field(w,src,strict) for w in re.split(r'[.\s]' if strict else r'[.,\s]',g)]
            seg.append(tuple(parts))
        z=Line(p,int(num),loc[0],lang,hand,start,end,tuple(seg),src,idx)
        assert name==z.id and name not in clauses
        clauses[name]=z
        tally['included']+=1
        tally['segments']+=len(seg)
        tally['fields']+=z.n
        tally['unreadable']+=sum(w is None for s1 in seg for w in s1)
        tally['unknown_hand']+=int(z.hand=='?')
    return clauses,tally
def next_line(z,book):
    v=book.get(z.panel+'.'+str(z.num+1))
    if v and v.order==z.order+1 and v.loc=='+':return v
def boundary(z,book):
    if z.end:return 'closure'
    v=next_line(z,book)
    if v and not v.start:return 'wrap'
    return 'other'
import random
SEG=re.compile('cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]')
REPLACE=list(zip(['y','in','r','l',''],['am','m','m','m','g']))
SPLITS='aiin ain ar or al ol am dy s y'.split()
def historic_lines(root):
    acc={}
    for s in root:
        header=re.match(r'^<(f\w+)>\s+<!(.+)>',s)
        if header:
            name=header[1];keep='$L=B' in header[2]
            if keep:acc[name]=[]
            continue
        row=re.match(r'<(f\w+\.\d+\w*),.P.>\s*(.*)',s)
        if not row or not keep:continue
        is_head='<%>' in row[2]
        x=re.sub(r'<[^>]*>',' ',re.sub(r'<![^>]*>','',row[2]))
        x=re.sub(r'\[([^:\]]*):[^]]*\]',r'\1',x)
        x=re.sub(r'@\d+;?','?',x.translate(str.maketrans('','','{}')))
        fields=[re.sub('[!%]','',w) for w in re.split(r'[.,\s]+',x.strip()) if w]
        seq=[w if re.fullmatch('[a-z]+',w) else None for w in fields if w]
        if seq:acc[name].append((row[1],is_head,seq))
    return acc
def distribution(d):return tuple(d),tuple(d.values())
def features(pages,cfg):
    shapes={};lex=Counter();begin=[Counter() for _ in range(3)]
    for label,records in pages.items():
        usable=[]
        for name,para,words in records:
            n=0
            for i,w in enumerate(words):
                if not w:continue
                n+=1;lex[w]+=1
                if i==len(words)-1:continue
                role=(1+int(para))if i==0 else 0
                begin[role][SEG.match(w)[0]]+=1
            if n:usable.append((name,para,n))
        if len(usable)>1:shapes[label]=usable
    rates=lambda d:{x:k/d.total()for x,k in d.items()}
    base=rates(begin[0]);initial={}
    for label,row in enumerate(begin[1:]):
        extra={x:k-base.get(x,0)for x,k in rates(row).items() if k-base.get(x,0)>.01}
        initial[bool(label)]=distribution(extra)
    stock=dict(lex.most_common(cfg['reserve']))
    by=defaultdict(dict)
    counts=defaultdict(Counter)
    for w,ct in stock.items():
        by[SEG.match(w)[0]][w]=ct
        tokens=['^','^',*SEG.findall(w),'$']
        for x,y,z in zip(tokens,tokens[1:],tokens[2:]):counts[x,y][z]+=1
    return (shapes,initial,distribution(stock),{k:distribution(v)for k,v in by.items()},{k:distribution(v)for k,v in counts.items()})
def simulate(model,R,seed):
    shape,marks,store,letter,chain=model
    rng=random.Random(seed)
    choose=rng.choice;u=rng.random
    def sample(pool):return rng.choices(*pool)[0]
    def mutate(original):
        signs=SEG.findall(original)
        for _ in range(8):
            piece=signs[:rng.randrange(len(signs))]
            a,b=(['^','^']+piece)[-2:]
            while len(piece)<10 and (a,b) in chain:
                z=sample(chain[a,b])
                if z=='$':break
                piece.append(z);a,b=b,z
            result=''.join(piece)
            if result and result!=original:return result
        return original
    def onset(w,paragraph):
        if paragraph:
            if marks[True][0] and u()<R['marque_paragraphe']:return sample(marks[True])+w
        elif marks[False][0] and u()<R['marque_debut']:
            first=sample(marks[False])
            if u()<.5:
                local=[x for x in memory if x.startswith(first)]
                if local and u()<.5:return choose(local)
                if first in letter:return sample(letter[first])
                return first+w
            if not w.startswith(first):return first+w
        return w
    def ending(w):
        for a,b in rng.sample(REPLACE,len(REPLACE)):
            if len(w)>len(a) and w.endswith(a):return w[:len(w)-len(a)]+b
        return w
    def modify_start(w,tail):
        if tail=='y' and w.startswith('o'):return 'q'+w
        if tail in 'rlns' and w.startswith('qo'):return w[1:]
        if tail in 'rl' and w[0]=='d' and len(w)>2:return w[1:]
        return w
    book=[]
    for rows in shape.values():
        memory=[];prior=[];index=None
        for name,paragraph,total in rows:
            seq=[]
            while len(seq)<total:
                i=len(seq);p=u()
                _unused_nucleus=u()
                force=False
                if index is not None and index+2<len(memory) and u()<R['suite']:
                    index+=1;w=memory[index]
                elif prior and p<R['haut']:
                    shift=i+choose((-1,0,0,1))
                    w=prior[-1][max(0,min(len(prior[-1])-1,shift))]
                elif seq and p<R['haut']+R['gauche']:
                    distance=choose((1,1,2,3)) if i>=3 else 1
                    w=seq[-distance];force=True
                elif memory and p<R['haut']+R['gauche']+R['page']:
                    index=rng.randrange(len(memory));w=memory[index]
                else:w=sample(store)
                _unused_novelty=u()
                if force or u()>R['tel_quel']:
                    w=mutate(w)
                    if u()<R['deux_retouches']:w=mutate(w)
                if i and u()<R['accord']:w=modify_start(w,seq[-1][-1])
                if not i and total>=2:w=onset(w,paragraph)
                if i and i==total-1 and u()<R['marque_fin']:w=ending(w)
                if i<total-1 and len(w)>=4 and u()<R['coupure']:
                    for form in rng.sample(SPLITS,len(SPLITS)):
                        if len(w)>=2+len(form) and w.endswith(form):
                            a=w[:-len(form)]
                            seq.append(a);memory.append(a);w=form;break
                seq.append(w);memory.append(w)
            prior.append(seq)
        book.append(prior)
    return book
def digest(book):
    return hashlib.sha256(json.dumps(book).encode()).hexdigest()

def layout(books,m):
    labels={nm:(i,j) for i,group in enumerate(m[0].values()) for j,(nm,_,_) in enumerate(group)}
    keep={}
    both=books['ZL'].keys()&books['IT'].keys()&labels.keys()
    for k in sorted(both):
        z,i=books['ZL'][k],books['IT'][k]
        if z.lang!='B' or i.lang!='B' or z.n<2 or i.n<2:continue
        if any(len(w.segments)>1 or any(x is None for x in w.segments[0]) for w in [z,i]): continue
        if (z.loc,z.start,z.end)!=(i.loc,i.start,i.end):continue
        if boundary(z,books['ZL'])!=boundary(i,books['IT']):continue
        keep[k]=labels[k]
    final=[]
    for k in keep:
        z=books['ZL'][k]
        role=boundary(z,books['ZL'])
        if role=='closure':
            final.append(k)
        if role!='wrap':continue
        v=next_line(z,books['ZL'])
        if v.id not in keep:continue
        if keep[v.id]!=(keep[k][0],keep[k][1]+1):continue
        final.append(k)
    return keep,final

def load_source(d):
    b={f:read(d/f,h)for f,h in PINS.items()}
    lines={e:b[v].decode('latin1').splitlines() for e,v in [('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')]}
    cfg=json.loads(b['REGLAGES4.json'])
    model=features(historic_lines(lines['ZL']),cfg)
    corp={e:parse(L,e)[0]for e,L in lines.items()}
    labels,ids=layout(corp,model)
    loci=list(csv.DictReader(b['common-loci.csv'].decode().splitlines()))
    assert set(labels)=={r['id']for r in loci} and set(ids)=={r['id']for r in loci if r['used']=='1'}
    for r in loci:
        n=r['id']
        for e in lines:
            z=corp[e][n]
            assert z.n==int(r[e+'_n']) and r['panel']==z.panel and r['role']==boundary(z,corp[e])
    archived=list(csv.DictReader(b['per-seed.csv'].decode().splitlines()))
    assert [int(r['seed'])for r in archived[2:]]==[42,*range(210001,210100)]
    sheets={}
    for L in lines.values():
        for raw in L:
            h=START.match(raw)
            if not h or h[1] not in {z.split('.')[0] for z in ids}:continue
            meta=dict(re.findall(r'\$([A-Z])=([^ >]+)',h[2]))
            key=meta['Q']+meta['B']
            assert re.fullmatch('[A-Z][0-9]+',key) and sheets.setdefault(h[1],key)==key
    roles={n:boundary(corp['ZL'][n],corp['ZL'])for n in ids}
    assert Counter(roles.values())=={'wrap':1438,'closure':399}
    return cfg,model,labels,corp,ids,archived,sheets,roles

PRE=re.compile(r'(qo|o)?([ktl][a-z]+)')
def cells_for(book,roles,sheets):
    # a=first arm size, u=its successes, b=second arm size, v=its successes
    groups={c:defaultdict(lambda:[0,0,0,0]) for c in ['I','E']}
    for n,w in book.items():
        p=n.split('.')[0]
        assert len(w)>=2 and all(w)
        e=groups['E'][sheets[p],p,'']
        j=0 if roles[n]=='wrap'else 2
        e[j]+=1
        e[j+1]+=int(w[-1].endswith(('m','g')))
        for l,r in zip(w,w[1:-1]):
            if l[-1] not in 'nl':continue
            m=PRE.fullmatch(r)
            if not m:continue
            v=groups['I'][sheets[p],p,m[2]]
            j=0 if l[-1]=='n'else 2
            v[j]+=1
            v[j+1]+=int(m[1] is not None)
    return groups

def summarize(g):
    tot=[sum(v[i] for v in g.values())for i in range(4)]
    m=[(k,v)for k,v in g.items() if v[0]>0 and v[2]>0]
    used=[sum(v[i]for _,v in m)for i in range(4)]
    wt=math.fsum(a*b/(a+b)for _,(a,u,b,v) in m)
    num=math.fsum((u*b-v*a)/(a+b)for _,(a,u,b,v) in m)
    sheets=sorted({k[0]for k,_ in m})
    raw=tot[1]/tot[0]-tot[3]/tot[2] if tot[0] and tot[2] else None
    rate1=math.fsum((u*b)/(a+b)for _,(a,u,b,v)in m)/wt if wt>0 else None
    rate2=math.fsum((v*a)/(a+b)for _,(a,u,b,v)in m)/wt if wt>0 else None
    if wt>0:assert abs(rate1-rate2-num/wt)<1e-10
    return dict(a_all=tot[0],u_all=tot[1],b_all=tot[2],v_all=tot[3],raw=raw,
                a=used[0],u=used[1],b=used[2],v=used[3],strata=len(m),sheets=len(sheets),
                panels=len(set(k[1]for k,_ in m)),weight=wt,adj1=rate1,adj2=rate2,
                gap=num/wt if wt else None,adequate=bool(used[0]>=100 and used[2]>=100 and len(sheets)>=5))
def control(g,e,c):
    matched=[v for k,v in sorted(g.items()) if v[0] and v[2]]
    a,u,b,v=np.array(matched).T
    W=a*b/(a+b)
    rng=np.random.default_rng(37000+10*int(e=='IT')+int(c=='I'))
    res={}
    for typ,p,q in [('null',.5,.5),('positive',.65,.35)]:
        A=rng.binomial(a,p,size=(500,len(a)))
        B=rng.binomial(b,q,size=(500,len(b)))
        gaps=((A/a-B/b)*W).sum(axis=1)/W.sum()
        res[typ]=int((gaps>.10).sum())
    return dict(edition=e,contrast=c,**res,trials_each=500,passed=bool(res['positive']>=450 and res['null']<=25))
def unit():
    # Two unequal strata with equal overlap, plus a stratum with no second arm
    g={('T1','a','ka'):[1,1,2,1],('T2','b','ta'):[2,1,1,1],('T3','c','la'):[20,20,0,0]}
    z=summarize(g)
    assert z['gap']==0 and z['a']==z['b']==3 and z['raw']>0 and not z['adequate']
    g={('T1','a','ka'):[4,3,4,1],('T2','b','ta'):[2,1,2,1]}
    assert abs(summarize(g)['gap']-1/3)<1e-12
    g=cells_for({'a.1':['in','qokai','am'],'a.2':['il','kai','g'],'a.3':['in','okai']},{'a.1':'wrap','a.2':'closure','a.3':'wrap'},{'a':'T1'})
    assert list(g['I'].values())==[[1,1,1,0]] and list(g['E'].values())==[[2,1,1,1]]
    assert summarize(g['I'])['gap']==1 and summarize(g['E'])['gap']==-.5
def masks(sheets):
    sh=set(sheets.values())
    out={'full':sh,'odd':{s for s in sh if int(s[1:])%2},'even':{s for s in sh if not int(s[1:])%2}}
    assert (out['even']|out['odd'])==sh and not (out['even'] & out['odd'])
    for k in sorted(sh):out['drop_sheet_'+k]=sh-{k}
    for j in sorted(set(s[0]for s in sh)):out['drop_quire_'+j]={s for s in sh if s[0]!=j}
    return out
def calc(d,out):
    global RESULTS
    RESULTS=out
    RESULTS.mkdir(exist_ok=True,parents=True)
    unit()
    cfg,model,labels,corp,ids,archive,sheets,roles=load_source(d)
    assert len(ids)==1837
    views=masks(sheets)
    records=[];sensitivity=[];controls=[];detail=[]
    anonymous=[]
    for prior in archive:
        e=prior['source']
        seed=prior['seed']
        if e!='v4':
            book={k:corp[e][k].segments[0]for k in ids}
        else:
            generated=simulate(model,cfg,int(seed))
            assert digest(generated)==prior['sha256'],seed
            book={k:generated[labels[k][0]][labels[k][1]]for k in ids}
            assert all(len(book[k])==corp['ZL'][k].n for k in ids)
        g=cells_for(book,roles,sheets)
        edge=summarize(g['E'])
        assert all(edge[arm+'_all']==int(prior[x])for arm,x in [('a','wrap_n'),('u','wrap_both'),('b','closure_n'),('v','closure_both')])
        assert abs(edge['raw']-float(prior['diff']))<1e-8
        for c,G in g.items():
            if e!='v4':
                controls.append(control(G,e,c))
                detail.extend([dict(source=e,contrast=c,sheet=s,panel=p,core=w,a=a,u=u,b=b,v=v,matched=int(a>0 and b>0))for (s,p,w),(a,u,b,v) in sorted(G.items())])
            if e=='v4':
                anonymous.extend((str(seed),c,s,p,a,u,b,v)for (s,p,_),(a,u,b,v) in sorted(G.items()))
            records.append(dict(source=e,seed=seed,sha256=prior['sha256'],contrast=c,**summarize(G)))
            for name,keep in views.items():
                if e=='v4'and name not in {'odd','even','drop_quire_T'}:continue
                h={k:v for k,v in G.items() if k[0] in keep}
                sensitivity.append(dict(source=e,seed=seed,contrast=c,sample=name,**summarize(h)))
    import gzip,io
    stream=io.StringIO(newline='')
    wr=csv.writer(stream,lineterminator='\n')
    wr.writerow(['seed','contrast','sheet','panel','a','u','b','v'])
    wr.writerows(anonymous)
    (out/'model_cells.csv.gz').write_bytes(gzip.compress(stream.getvalue().encode('ascii'),mtime=0))
    report('controls.csv',controls)
    report('effects.csv',records)
    report('cells.csv',detail)
    report('sensitivity.csv',sensitivity)
    judgments={}
    for c in ('I','E'):
        ctrl=all(v['passed'] for v in controls if v['contrast']==c)
        r=[v for v in records if v['contrast']==c]
        obs,sims=r[:2],r[2:]
        assert [a['source']for a in obs]==['ZL','IT'] and len(sims)==100
        diff=[v['gap']for v in sims if v['adequate']]
        ss=[v for v in sensitivity if v['source']!='v4' and v['contrast']==c]
        split=[v for v in ss if v['sample']in ('odd','even')]
        deletion=[v for v in ss if 'drop_' in v['sample']]
        checks=dict(detector_control=ctrl,observed_adequate=all(k['adequate']for k in obs),
          all_books_adequate=len(diff)==100,observed_over_ten=all(k['gap'] is not None and k['gap']>.10 for k in obs),
          above_full_range=bool(diff) and all(k['gap']>max(diff)for k in obs),
          deletions_positive=all(k['gap'] is not None and k['gap']>0 for k in deletion),
          disjoint_positive_and_adequate=all(k['adequate'] and k['gap']>0 for k in split))
        j=dict(checks=checks,all_pass=all(checks.values()),ZL=obs[0]['gap'],IT=obs[1]['gap'],supported=len(diff),max_supported=max(diff,default=None),min_supported=min(diff,default=None),reference_42=sims[0]['gap'],additional_supported=sum(v['adequate'] for v in sims[1:]),min_delete=min((v['gap']for v in deletion if v['gap'] is not None),default=None))
        print(c,j,flush=True)
        judgments[c]=j
    (out/'decisions.json').write_text(json.dumps(judgments,indent=2)+'\n',encoding='utf-8')
    print('controls',controls)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    calc(a.inputs,a.output)
