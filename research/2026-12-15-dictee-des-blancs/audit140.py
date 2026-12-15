"""Independent reverse pass through every price certificate, also checking the branching proofs."""
from pages140 import *
import argparse
from itertools import chain


def reverse(group,tax,yes=(),no=(),branch=False):
    supply=Counter()
    if branch:
        slots=Counter((x[i:],y[:j]) for row in group for x,y in zip(row,row[1:])
                      for i in range(1,len(x)) for j in range(1,len(y)))
    mincost=len(yes)*UNIT
    for row,record in zip(group,tax,strict=True):
        bank={}
        for t,i,j,value in record:
            assert all(type(x) is int for x in (t,i,j,value))
            assert 0<=t<len(row)-1 and 0<i<len(row[t]) and 0<j<len(row[t+1])
            assert 0<value<=UNIT and (t,i,j) not in bank
            key=(row[t][i:],row[t+1][:j])
            if branch:assert slots[key]>1 and ' '.join(key) not in set(yes)|set(no)
            supply[key]+=value
            bank[t,i,j]=value
        cost=[0]*(len(row[-1])-1)
        for t in range(len(row)-2,-1,-1):
            x,y=row[t:t+2]
            left=[]
            for i in range(1,len(x)):
                moves=[]
                for j,d in enumerate(cost,1):
                    price=bank.get((t,i,j),0)
                    if branch:
                        pair=(x[i:],y[:j])
                        s=' '.join(pair)
                        if s in no:continue
                        if s in yes:price=0
                        elif slots[pair]==1:price=UNIT
                    moves.append(d+price)
                left.append(min(moves,default=10000*UNIT))
            cost=left
        mincost+=min(cost)
    assert max(supply.values(),default=0)<=UNIT
    return mincost


def assemble(rows,choices):
    bag=Counter()
    for row,cuts in zip(rows,choices,strict=True):
        start=''
        built=''
        for i,(w,k) in enumerate(zip(row,cuts,strict=True)):
            assert type(k)==int and 0<k<len(w)
            if i:
                key=start+' '+w[:k]
                bag[key]+=1
                built+=key
            else:built=w[:k]
            start=w[k:]
        built+=start
        assert built==' '.join(row)
    return bag


def tree(group,node,name,report,yes=(),no=()):
    if 'tax' in node:
        z=reverse(group,node['tax'],yes,no,True)
        report.append(dict(name=name,included=' / '.join(yes),excluded=' / '.join(no),
                           priced_with_included=z,lower=-(-z//UNIT)))
        return -(-z//UNIT)
    entry=node['pivot']
    assert entry not in yes+no
    return min(tree(group,node['inside'],name,report,yes+(entry,),no),
               tree(group,node['outside'],name,report,yes,no+(entry,)))


def verify(tag,group,obj):
    value=reverse(group,obj['prices'])
    bag=assemble(group,obj['cuts'])
    c,active=bounds(group,obj)
    assert value==c['priced'] and set(bag)==active and sum(bag.values())==c['spaces']
    return c


def knowns():
    m=restore('preuves/miniatures')
    for i,data in small_cases():verify(str(i),data,m[i])
    trial=restore('preuves/dictees')
    for b in range(12):
        for arm in tables(b):
            training,permutation,_,_=known(b,arm)
            for suffix,r in [('',training),('-negative',permutation)]:
                tag=f'{b}-{arm}{suffix}'
                verify(tag,r,trial[tag])
    a,b,c=verify_controls()
    for fname,values in [('miniatures',a),('dictees',b)]:
        assert read(OUT/(fname+'.csv'))==[{k:str(v) for k,v in r.items()} for r in values]
    assert json.loads((OUT/'portes.json').read_bytes())==c and c['allow_rejection'] and c['allow_recovery']
    print('320 tiny cases, 24 intact and 24 shuffled confirmed')


def handcheck(bank):
    entries=[]
    for line,ta,tb in [('f107r.36',4740,7347),('f114v.1',5261,8206),('f114v.2',5262,8207)]:
        [row]=[r for r in bank if not r['recurrent'] and r['loc']==line]
        for filename,n in [('IT2a-n.txt',ta),('ZL3b-n.txt',tb)]:
            raw=(ROOT/'voynich_20261028'/'data'/filename).read_text().splitlines()[n-1]
            assert raw.startswith('<'+line+',')
            assert raw.split('>',1)[1].strip().removeprefix('<%>').replace('.',' ')==row['text']
        words=row['text'].split()
        for pos,(x,y) in enumerate(zip(words,words[1:]),1):
            entries.append(dict(line=line,IT=ta,ZL=tb,rank=pos,left=x,right=y,edge=x[-1]+'|'+y[0]))
    assert len({e['edge'] for e in entries[:11]})==11 and len({e['edge'] for e in entries[11:]})==14
    return entries


def breakdown(name,records,cuts):
    pairs=[]
    for r,cs in zip(records,cuts,strict=True):
        row=r['text'].split()
        for j in range(1,len(row)):
            text=row[j-1][cs[j-1]:]+' '+row[j][:cs[j]]
            pairs.append(dict(name=name,line=r['loc'],rank=r['start']+j-1,
                              left=row[j-1],right=row[j],left_cut=cs[j-1],right_cut=cs[j],template=text))
    return pairs


def check(export=False,local=False):
    knowns()
    bank=dissect(rows())
    store=restore('preuves/faces')
    reports=[]
    leaves=[]
    detail=[]
    checks=0
    for tag,records in scopes(bank):
        a=texts(records)
        if tag not in store:
            if local:continue
            verify(tag,a,restore('preuves/'+tag))
            checks+=1
            continue
        obj=store[tag]
        c=verify(tag,a,obj)
        lo=c['lower']
        cuts=obj['cuts']
        if not c['exact']:
            if tag in ('full-f114v','full-f80r'):
                alt=restore('optima/'+tag)
                assert len(assemble(a,alt))<c['upper']
            supplemental=restore('arbres/'+tag)
            if 'proof' in supplemental:
                lo=tree(a,supplemental['proof'],tag,leaves)
            cuts=supplemental['cuts']
        hi=len(assemble(a,cuts))
        assert c['lower']<=lo<=hi<=c['upper'] and (lo>TEN or hi<=TEN)
        if tag.endswith('-f114v'):
            detail.extend(breakdown(tag,records,cuts))
        reports.append(dict(name=tag,g=records[0]['g'],mask=records[0]['recurrent'],spaces=c['spaces'],
                            boundary=independent_edges(a),initial_lo=c['lower'],initial_hi=c['upper'],
                            lower=lo,upper=hi,exact=int(lo==hi),over=max(0,lo-TEN),reject=int(lo>TEN)))
    def output(name,data):
        if export:write(OUT/(name+'.csv'),data)
        assert read(OUT/(name+'.csv'))==[{k:str(v) for k,v in r.items()} for r in data]
    output('faces_controlees',reports)
    output('cas',leaves)
    output('f114v',detail)
    output('a_la_main',handcheck(bank))
    assert len(reports)==332
    print(len(reports),'face fits,',checks,'pools,',len(leaves),'terminal scenarios')
    for mask in (0,1):
        for typ in ('A','B','AB'):
            sub=[r for r in reports if r['mask']==mask and r['g'] in typ]
            print(mask,typ,len(sub),*(sum(r[k] for r in sub) for k in
                                       ('spaces','lower','upper','exact','over','reject')),
                  'edge test',sum(r['boundary']>10 for r in sub))
    for r in reports:
        if not r['exact'] or r['name'].endswith('f114v'):print(r['name'],r['lower'],r['upper'])
    if not local:
        assert checks==10
        verify_cases()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--faces-only',action='store_true')
    a=p.parse_args()
    check(a.write,a.faces_only)
