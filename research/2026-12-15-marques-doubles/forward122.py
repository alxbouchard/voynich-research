"""Reconstruct the eight numbers, without fitting an optimizer."""
from common122 import *


def measure(rows):
    words0=[w for row in rows for w in row if w]
    source=' '.join(words0)
    def H(items):
        n=items.total()
        return math.log2(n)-math.fsum(v*math.log2(v) for v in items.values())/n
    h=H(Counter(zip(source,source[1:])))-H(Counter(source))
    cnt=Counter(words0)
    def one(x,y):
        if len(x)==len(y):
            return sum(c!=d for c,d in zip(x,y))==1
        if len(x)>len(y):
            x,y=y,x
        return len(y)==len(x)+1 and any(y[:j]+y[j+1:]==x for j in range(len(y)))
    nearby=sum(one(x,y) for x,y in zip(words0,words0[1:]))
    sibling=middle=hits=0
    for w in cnt:
        loc=[j for j in range(len(w)) if w[:j]+w[j+1:] in cnt]
        sibling+=bool(loc)
        hits+=len(loc)
        middle+=sum(len(w)-1<=4*j<=3*(len(w)-1) for j in loc)
    first,last,mids=Counter(),Counter(),Counter()
    for row in rows:
        keep=[x for x in row if x]
        if len(keep)>=3:
            first.update(keep[0])
            last.update(keep[-1])
            mids.update(''.join(keep[1:-1]))
    def tv(a,b):
        n,m=a.total(),b.total()
        return 50*math.fsum(abs(a[x]/n-b[x]/m) for x in (set(a)|set(b)))
    return dict(h2=h,mean_len=(len(source)+1)/len(words0)-1,
                top10=sum(sorted(cnt.values())[-10:])/len(words0),
                near=100*nearby/(len(words0)-1),sib=100*sibling/len(cnt),
                mid=100*middle/hits,lf=tv(first,mids),ll=tv(last,mids))


def knapp_zl():
    pages={}
    raw=iv.read_pin(iv.IVT/'ZL3b-n.txt').decode('utf8',errors='replace')
    for line in raw.splitlines():
        m=re.match(r'<(f\w+)\.\d+,.P[^>]*>\s*(.*)',line)
        if not m:
            continue
        z=re.sub(r'<[^>]*>','',m[2])
        z=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',z)
        z=re.sub(r'\{[^}]*\}','',z)
        row=[re.sub('[^a-z]','',x) for x in re.split('[.,]',z)]
        short=[x for x in row if x]
        if short:
            pages.setdefault(m[1],[]).append(short)
    return pages


def run(diagnostic=False):
    obj=tables()
    pages=list(knapp_zl().values())
    compare=[]
    for i,target in enumerate([] if diagnostic else ['targetA','targetB']):
        rows=[row for p in pages[i::2] for row in p]
        test=measure(rows)
        for name,v in test.items():
            compare.append(dict(text='ZL',case=target,metric=name,published=obj[target][name],
                            computed=round(v,12),same=int(abs(v-obj[target][name])<1e-9)))
    exact=[]
    for r in obj['results']:
        tag=BOOKS[r['text']]
        if diagnostic and tag=='ces1613':
            continue
        ws=words(tag,'1CH' if diagnostic else None)[:8000]
        offset=len(words(tag))-len(words(tag,'1CH')) if diagnostic else 0
        assert ws==words(tag)[offset:offset+8000]
        rows=apply_rules(ws,r['genome'],0)
        metrics=measure(rows)
        steps={'h2':.3,'mean_len':.8,'top10':.07,'near':.6,'sib':15,'mid':12,'lf':3,'ll':3}
        for label,vs in [('fit','targetA'),('holdout','targetB')]:
            v=math.sqrt(math.fsum(((metrics[k]-obj[vs][k])/steps[k])**2 for k in metrics))
            compare.append(dict(text=tag,case=str(r['seed']),metric=label,published=r[label],
                                computed=round(v,12),same=int(round(v,2)==r[label])))
        for k,v in metrics.items():
            compare.append(dict(text=tag,case=str(r['seed']),metric=k,published=r['stats'][k],
                                computed=round(v,12),same=int(round(v,2)==r['stats'][k])))
        act=r['genome']['acts']
        split={x for x in act if act[x]=='split'}
        merged={r['genome']['merge'][x] for x in act if act[x]=='merge'}
        vars0={r['genome']['split'][x] for x in split}
        exact.append(dict(text=tag,first=offset,seed=r['seed'],bases=len(split),markers=len(vars0),
                          optional=len(split&merged),start=r['genome']['start'] or '',
                          end=r['genome']['end'],unseen=''.join(sorted(set(''.join(ws))-set(act))),
                          empty=sum(not w for row in rows for w in row),lines=len(rows),
                          exact=sum(x['same'] for x in compare[-10:])))
    write('chronicles.csv' if diagnostic else 'published.csv',compare)
    write('alternate.csv' if diagnostic else 'tables.csv',exact)
    for tag in ['ZL']+list(BOOKS.values()):
        rows=[c['same'] for c in compare if c['text']==tag]
        print(tag,sum(rows),len(rows))


if __name__=='__main__':
    run()
    run(True)
