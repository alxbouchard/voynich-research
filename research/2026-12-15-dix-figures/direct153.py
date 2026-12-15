"""Exact literal matches, correspondences by occurrence, and an attested genre control."""
from data153 import *

def same(x,y,equal):
    if equal:return x==y
    return len(set(x))==len(set(y))==len(set(zip(x,y)))

def links(a,b,order,equal):
    # Only six items on the source side. Examine every partial injection.
    for size in range(min(len(a),len(b)),-1,-1):
        n=0
        first=None
        for left in itertools.combinations(range(len(a)),size):
            u=''.join(a[i] for i in left)
            fun=itertools.permutations if order=='free' else itertools.combinations
            for right in fun(range(len(b)),size):
                if order=='up':right=right[::-1]
                v=''.join(b[i] for i in right)
                if same(u,v,equal):
                    n+=1
                    if first is None:first=(left,right,u,v)
        if first is not None:
            left,right,u,v=first
            return dict(capacity=size,optimal_alignments=n,chosen_left=u,chosen_right=v,
                left_indices=' '.join(str(i+1) for i in left),right_indices=' '.join(str(i+1) for i in right))

def marks():
    a='ABBCDA'
    assert links(a,'AXBBYCZDA','down',True)['capacity']==6
    assert links(a,'AXBBYCZDA'[::-1],'up',True)['capacity']==6
    assert links(a,'pqrrstuvp','down',False)['capacity']==6
    assert links(a,'pqrrstuvp','free',True)['capacity']==0
    assert links(a,'ABCDEFGHI','free',False)['capacity']==4
    answer=[]
    for e in PINS:
        _,_,u,v=raw(e)
        x,y=(''.join(r['reading'] for r in side) for side in (u,v))
        for way,exact in itertools.product(['down','up','free'],[True,False]):
            case=links(x,y,way,exact)
            answer.append(dict(edition=e,left=x,right=y,order=way,unchanged=int(exact),**case))
            if way=='free':
                if exact:assert case['capacity']==sum((Counter(x)&Counter(y)).values())
                else:
                    counts=lambda s:sorted(Counter(s).values(),reverse=True)
                    assert case['capacity']==sum(min(i,j) for i,j in zip(counts(x),counts(y)))
    write('margin',answer)

def offsets(x,body):
    opts=text_options(body)
    return [i+1 for i in range(len(opts)-len(x)+1)
            if all(c in opts[i+j] for j,c in enumerate(x))]

def score(a):
    # a[rank] is a bit set of possible target blocks.
    allowed={0:[]}
    for i,mask in enumerate(a):
        new=dict(allowed)
        for done,used in allowed.items():
            for j in range(len(a)):
                if mask&(1<<j) and not done&(1<<j):
                    new.setdefault(done|1<<j,used+[(i+1,j+1)])
        allowed=new
    best=max(allowed.values(),key=len)
    return dict(descending=sum(bool(m&(1<<i)) for i,m in enumerate(a)),
                ascending=sum(bool(m&(1<<(len(a)-i-1))) for i,m in enumerate(a)),
                one_to_one=len(best),somewhere=sum(bool(m) for m in a),
                example=' '.join(f'{i}-{j}' for i,j in best))

def copies():
    assert offsets('aay','a[o:a]?')==[1] and offsets('zzz','ab?')==[]
    assert offsets('toto','tototo')==[1,3]
    assert score([1,1,4])['one_to_one']==2 and score([3,1,4])['one_to_one']==3
    assert score([4,2,1])['ascending']==3 and score([1,2,4])['descending']==3
    assert set(words([{'reading':'a,b,c.de'}]))=={'a','ab','abc','b','bc','c','de'}
    details=[]
    report=[]
    for e in PINS:
        pairs=labels(e)
        packs=isolate(e)
        whole=[r for r in raw(e)[1] if r['role']=='P0']
        paragraph=sum(packs,[])
        assert len(paragraph)==29 and len(whole)==47
        targets=packs+[paragraph,whole]
        wordsets=[set(words(rows)) for rows in targets]
        flat=[glue(rows) for rows in targets]
        for mode in ['words','stream']:
            possible=[0]*10
            counters=[set(),set()]
            for i,pair in enumerate(pairs):
                for k,a in enumerate(pair):
                    locations=[]
                    for j in range(12):
                        if mode=='words':
                            yes=a in wordsets[j]
                            if j>=10:
                                spots=[r['n'] for r in targets[j] if a in set(words([r]))]
                                assert bool(spots)==yes
                        else:
                            spots=offsets(a,flat[j])
                            yes=bool(spots)
                            if j<10:assert yes==any(a in t for t in expand(flat[j]))
                        if j<10:
                            if yes:
                                possible[i]|=1<<j
                                locations.append(j+1)
                        else:
                            if yes:counters[j-10].add(i)
                            if j==10:par=' '.join(map(str,spots))
                            else:full=' '.join(map(str,spots))
                    details.append(dict(edition=e,mode=mode,rank=i+1,locus=18+2*i+k,
                      label=a,block=' '.join(map(str,locations)),paragraph=par,full_page=full))
            report.append(dict(edition=e,mode=mode,**score(possible),paragraph=len(counters[0]),page=len(counters[1])))
    write('copies',details)
    write('literal',report)
    print('literal',report)

def history():
    s=checked(HERE.parent/'2026-11-18-opcheor-paralleles/latin/corpus.json',
       'c251598bbab3f9f93de40a72d4e039c17f52ce079dd95e86c7322f9a2283893b')
    src=json.loads(s)
    assert len(src)==77
    cases=[]
    def fold(s):return ''.join(v for v in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(v))
    for i,(title,body) in enumerate(src.items(),1):
        t=re.findall('[a-z]{3,}',fold(title))
        assert t
        w=list(map(fold,body[:30]))
        a=next((j for j,y in enumerate(w,1) if y in t),0)
        p=min((q for y in t if (q:=''.join(w).find(y)+1)),default=0)
        assert not a or p
        cases.append(dict(rank=i,title=title,length=len(w),first_whole_word=a,first_offset=p))
    write('macer',cases)
    print('Macer affected',Counter((bool(x['first_whole_word']),bool(x['first_offset'])) for x in cases))

if __name__=='__main__':
    history()
    marks()
    copies()
