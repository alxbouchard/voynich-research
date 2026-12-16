"""E. Necessary endpoint concentration for every deterministic assignment, any multiplicity."""
from terminal import *
import math,itertools
BOUNDS=(35,55,70,82)
def cumul(c):
    vals=sorted(c.values(),reverse=True)+[0]*4
    return tuple(itertools.accumulate(vals[:4]))
def metrics(c,n):
    assert n>=sum(c.values())>0
    top=cumul(c)
    overs=[v-(n*t)//100 for v,t in zip(top,BOUNDS)]
    added=[(v*100+t-1)//t-n for v,t in zip(top,BOUNDS)]
    return dict(n=n,known=sum(c.values()),**{f'top{j+1}':x for j,x in enumerate(top)},
             **{f'share{j+1}':x/n for j,x in enumerate(top)},exceptions=max([0]+overs),
             add_words=max([0]+added),compatible=int(max(overs)<=0))
def natural(ww):return metrics(Counter(fold(w[-1]) for w in ww),len(ww))
def corpus():
    b=(inp/'additional.json').read_bytes()
    assert sha(b)=='bd3c1cf9c49f549be2819619ce28244cad679217ffde52ea4dc281c7dce8615b'
    for m in json.loads(b):
        blob=(inp/(m['id']+'.json')).read_bytes()
        assert sha(blob)==m['sha256']
        d=json.loads(blob)
        assert d['actualLanguage']=='he' and d['title']==m['title'] and d['versionTitle']==m['version']
        body=d['text']
        if isinstance(body,dict) and '' in body:body=body['']
        words=[w for s in flat(body) for w in heb(s)]
        yield m['id'],len(words),words[:100000]
def witness(rng,ww):
    perm=rng.sample(range(len(HEBREW)*3),len(HEBREW)*3)
    key={c:perm[3*i:3*i+3] for i,c in enumerate(HEBREW)}
    inv={t:c for c,vals in key.items() for t in vals}
    def split(c):
        s=rng.randrange(10)
        return key[c][0 if s<7 else 1 if s<9 else 2]
    message=[fold(w) for w in ww]
    encrypted=[]
    for w in message:
        chars=[split(c) for c in w]
        enc=rng.sample(chars[:-1],len(chars)-1)+chars[-1:]
        assert inv[enc[-1]]==w[-1] and Counter(inv[c] for c in enc)==Counter(w)
        encrypted.append(enc)
    reverse=[e[::-1] for e in encrypted]
    final=[e[-1] for e in encrypted]
    assert final==[e[0] for e in reverse]
    cf=Counter(final);cp=Counter(w[-1] for w in message)
    assert all(u<=v for u,v in zip(cumul(cf),cumul(cp)))
    n=len(ww)
    control=metrics(cf,n)
    style=metrics(Counter(-1 if j%2==0 else x for j,x in enumerate(final)),n)
    random_end=rng.sample(final,len(final))
    changes=sum(inv[t]!=w[-1] for t,w in zip(random_end,message))
    assert changes>0 and metrics(Counter(random_end),n)==control
    return dict(split_pass=control['compatible'],substituted_flag=1-style['compatible'],wrong_words=changes,
                shuffled_pass=control['compatible'],**metrics(cp,n))
def control():
    rng=random.Random(16208161)
    blocks=[];books=[]
    for name,total,words in corpus():
        books.append(dict(source=name,original=total,eligible=int(len(words)>=2000),**natural(words)))
        for start in range(0,len(words)-1999,2000):
            blocks.append(dict(source=name,offset=start,**witness(rng,words[start:start+2000])))
    table('E_books',books);table('E_blocks',blocks)
    big=[r for r in books if r['eligible']]
    ok=sum(r['compatible'] for r in blocks);N=len(blocks)
    a=sum(x['split_pass'] for x in blocks);b=sum(x['substituted_flag'] for x in blocks)
    extra=[dict(id=id,**natural(ws)) for id,ws in works()]
    extra.append(dict(id='Or10037',**natural([w for v in ['train','dev','test'] for *_,s,width in json.loads((work/(v+'.json')).read_text()) for w in s.split()])))
    for row in csv.DictReader((repo/'research/2026-12-15-ordre-des-mots/resultats/sample.csv').read_text().splitlines()):
        if int(row['used']):
            q=(old/(row['work']+'.words')).read_text().splitlines()
            assert len(q)==17496 and sha(' '.join(q).encode())==row['sha_words']
            extra.append(dict(id=row['work'],**natural(q)))
    table('E_other',extra)
    stats=dict(eligible=len(big),words=sum(t['n'] for t in big),blocks=N,block_fits=ok,split_fits=a,half_end_flagged=b,
               failed_titles=[t['source'] for t in big if not t['compatible']],
               max_shares=[max(r['share'+str(k)] for r in big) for k in range(1,5)],
               failed_blocks=Counter(t['source'] for t in blocks if not t['compatible']),
               pass_test=bool(len(big)>=15 and all(t['compatible'] for t in big) and 100*ok>=95*N and b==N))
    save('E_gate',stats);print(json.dumps(stats,indent=2))
def edges(row):
    raw=re.sub(r'<![^>]*>|<[%$]>|<@H=.>|!', '', row['original'])
    raw=re.sub('<[-~]>', '.',raw).strip()
    assert not re.search(r'(^|[.]),|,($|[.])|,,|[.]{2}|^[.]|[.]$|<',raw)
    fields=raw.split('.')
    return len(fields)+raw.count(','),[x.replace(',','') for x in fields if re.fullmatch('[a-z]+',x.replace(',',''))]
def evaluate():
    assert json.loads((out/'E_gate.json').read_text())['pass_test']
    a,b,c=confirmed()
    source=(repo/'voynich_20261028/data/ZL3b-n.txt').read_text()
    meta={k:dict(re.findall(r'\$(.)=(.)',z)) for k,z in re.findall(r'^<(f\w+)>\s+<!(.*?)>',source,flags=re.M)}
    audit=[];rows=[];strata=[]
    for name,lines in [('strict',c),('ZL',a),('IT',b)]:
        totals=defaultdict(list)
        for loc,row in lines.items():
            n,items=edges(row);m=meta[row['face']]
            if name=='strict':assert items==row['words'] and len(items)==n
            entry=dict(edition=name,locus=loc,face=row['face'],folio=row['folio'],section=m['I'],hand=m.get('H','?'),n=n,
                  first=''.join(w[0] for w in items),last=''.join(w[-1] for w in items))
            audit.append(entry)
            for field in ('section','hand'):
                totals[(field,entry[field])].append(entry)
            totals[('scope','all')].append(entry)
        for (unit,label),entries in sorted(totals.items()):
            for pos in ['last','first']:
                f=Counter(''.join(row[pos] for row in entries))
                x=dict(edition=name,field=unit,scope=label,edge=pos,lines=len(entries),classes=''.join(k for k,v in f.most_common(4)),
                       **metrics(f,sum(r['n'] for r in entries)))
                (rows if unit=='scope' else strata).append(x)
    table('E_rows',audit);table('E_bygroup',strata);table('E_total',rows)
    agreed={pos:all(not v['compatible'] for v in rows if v['edge']==pos) for pos in ('last','first')}
    save('E_decision',dict(reject=agreed,limits=BOUNDS,unit='percent',samples=rows))
    print(agreed)
    for v in rows:print(v['edition'],v['edge'],v['lines'],v['n'],v['known'],v['classes'],[v['top'+str(k)] for k in range(1,5)],
        [round(100*v['share'+str(k)],2) for k in range(1,5)],v['exceptions'],v['add_words'])
if __name__=='__main__':
    if sys.argv[1]=='control':control()
    elif sys.argv[1]=='evaluate':evaluate()
    else:raise ValueError('control or evaluate')
