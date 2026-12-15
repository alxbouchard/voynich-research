"""Open the sealed rectangles. Evaluation stage only. Uses no pixels."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,json,gzip,sys,re,math
from inventory131 import HERE,REF
from boxes131 import match
sys.path.insert(0,str(HERE.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv
OUT=HERE/'resultats'
PRED='67ae5b590d8aa8702b9b82f8dc5c96bb4d07476458e317dcb4baed8690bab06a'

def edition(tr):
    words={}
    pages={}
    for lineno,line in enumerate(iv.read_pin(iv.IVT/iv.FNS[tr]).decode('latin1').splitlines(),1):
        p=iv.PAGE.match(line)
        if p:
            pages[p[1]]=dict(iv.META.findall(p[2]))
        m=iv.LINE.match(line)
        if m and m[4]=='P0':
            f,b=iv.split_fields(m[5],tr+'-char')
            for j,x in enumerate(f,1):
                words[f'{m[1]}.{m[2]}.w{j}']=(x or '?',lineno,len(f))
    return words,pages

def readref():
    it,_=edition('IT')
    zl,meta=edition('ZL')
    images,reg=json.load(gzip.open(REF/'register.json.gz'))
    truth=defaultdict(list)
    for k,q in reg.items():
        a,i,nn=it.get(k,('',0,0))
        b,j,mm=zl.get(k,('',0,0))
        t=q['eva']
        exact=t if a==b==t and len(t)>=3 and t.isascii() and t.isalpha() else ''
        truth[q['image']].append((q['ink'],k,exact,t,a,b,i,j,nn,mm,q['trust']))
    return truth,meta

def folio(loc):
    return re.match('f[0-9]+',loc)[0]

def describe(block,ref):
    tok,iou=match(block['box'],ref)
    loc,valid,t,a,b,i,j,u,v,trust=tok[1:] if tok else ('',)*10
    return dict(id=block['id'],row=block['line'],box=' '.join(map(str,block['box'])),iou=round(iou,5),
                loc=loc,strict=valid,map=t,it=a,zl=b,it_line=i,zl_line=j,it_fields=u,zl_fields=v,trust=trust)

def outcome(pair):
    if not pair:
        return 'abstain'
    a,b=pair
    if not a['loc'] or not b['loc']:
        return 'unmapped'
    if a['loc']==b['loc'] or a['loc'].rsplit('.',1)[0]!=b['loc'].rsplit('.',1)[0]:
        return 'location'
    if not a['strict'] or not b['strict']:
        return 'uncertain_or_short'
    return 'exact' if a['strict']==b['strict'] else 'different'

def exchange(rows,level):
    groups=Counter()
    for v in rows:
        groups[v[level]]+=int(v['pair']=='exact')-int(v['geometry']=='exact')
    pmf={0:1}
    for v in groups.values():
        nxt=Counter()
        for n,k in pmf.items():
            nxt[n+v]+=k
            nxt[n-v]+=k
        pmf=nxt
    effect=sum(groups.values())
    tail=sum(n for s,n in pmf.items() if s>=effect)
    total=2**len(groups)
    assert sum(pmf.values())==total
    return dict(unit=level,n=len(groups),informative=sum(bool(v) for v in groups.values()),
                advantage=effect,tail=tail,permutations=total,p=tail/total)

def main():
    path=OUT/'predictions.jsonl'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==PRED
    info={j['oid']:j for j in csv.DictReader((HERE/'inventory.csv').open())}
    ref,meta=readref()
    sheets=defaultdict(set)
    for k,z in meta.items():
        if k=='fRos':
            continue
        sheets[folio(k)].add(z['Q']+z['B'])
    groups=[]
    cases=[]
    methods=['pair','geometry','local']
    for line in path.read_text().splitlines():
        pred=json.loads(line)
        oid=pred['oid']
        page=info[oid]['page']
        truth=ref[page]
        f=folio(page)
        assert len(sheets[f])==1
        sheet=next(iter(sheets[f]))
        available=Counter((k.rsplit('.',1)[0],t) for _,k,t,*rest in truth if t)
        matches=sum(math.comb(n,2) for n in available.values())
        a=dict(oid=oid,page=page,subset=info[oid]['subset'],folio=f,sheet=sheet,
               reference_pairs=matches,ranked=pred['ranked'],score=pred['score'],similarity=pred['similarity'])
        for method in methods+['extension']:
            pairs=[describe(u,truth) for u in (pred[method] or [])]
            for x in pairs:
                groups.append(dict(oid=oid,page=page,method=method,**x))
            if method=='extension':
                a['extra']=len(pairs)
                a['extra_match']=sum(a['pair']=='exact' and x['strict']==a['word'] for x in pairs)
                continue
            a[method]=outcome(pairs)
            if method=='pair':
                a['positions']=' '.join(v['loc'] or '-' for v in pairs)
                a['readings']=' '.join(v['map'] or '-' for v in pairs)
                a['word']=pairs[0]['strict'] if a['pair']=='exact' else ''
                a['equal_field_counts']=int(a['pair']=='exact' and all(v['it_fields']==v['zl_fields'] for v in pairs))
            assert a[method]!='exact' or matches
        cases.append(a)
    iv.write_csv(OUT/'alignment.csv',groups)
    iv.write_csv(OUT/'cases.csv',cases)
    test=[r for r in cases if r['subset']=='transfer']
    assert len(test)==179==len({r['oid'] for r in test})
    control=list(csv.DictReader((OUT/'calibration.csv').open()))
    pos=[q for q in control if q['condition']=='new_trace']
    count=[sum(r[k]=='exact' for r in pos) for k in ('prediction','geometry')]
    base={k:Counter(r[k] for r in test) for k in methods}
    tests=[exchange(test,n) for n in ('folio','sheet')]
    result=dict(to_score=len(test),reference_possible=sum(r['reference_pairs']>0 for r in test),
                outcomes=base,distinct=Counter(r['word'] for r in test if r['word']),
                positive_hits=count,screen=count[0]>=14 and count[0]-count[1]>=8,
                tests=tests,
                extra=sum(r['extra'] for r in test),extra_confirmed=sum(r['extra_match'] for r in test),
                equal_field_counts=sum(r['equal_field_counts'] for r in test))
    result['pass']=result['screen'] and tests[0]['advantage']>=10 and tests[0]['p']<=.01
    iv.dump(OUT/'transfer.json',result)
    print(result)
    print('Pilot:',next(r for r in cases if r['subset']=='pilot'))
if __name__=='__main__':
    main()
