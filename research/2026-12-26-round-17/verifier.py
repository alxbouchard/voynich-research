"""Verify R17 ledgers and choices offline. Uses only the Python standard library."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
import csv
import itertools
import json
import math
import re
import sys
from controle import controle, compare

ROOT=Path(__file__).resolve().parent


def need(ok,label):
    if not ok:
        raise ValueError(label)


def rows(name):
    with (ROOT/(name+'.csv')).open('r',encoding='utf-8',newline='') as f:
        data=list(csv.DictReader(f))
    need(data and all(None not in r and None not in r.values() for r in data),name)
    return data


def sources(d):
    for r in d:
        s=urlsplit(r['url'])
        need(s.scheme=='https' and s.hostname and not s.username and not s.password,'source')
        need(re.fullmatch('[0-9a-f]{64}',r['sha256']),'digest')


def zodiac():
    baseline=controle()
    ix=rows('images')
    by=defaultdict(list)
    items={}
    for r in ix:
        by[r['series']].append(r)
        img=(r['width'],r['height'],r['sha256'],r['url'])
        need(img==items.setdefault(r['item'],img),'inconsistent image')
        need(0<=int(r['left'])<int(r['right'])<=int(r['width']) and
             0<=int(r['top'])<int(r['bottom'])<=int(r['height']),'crop bounds')
    need((len(ix),len(items),len(by),len({r['book'] for r in ix}))==(223,207,19,16),'ledger counts')
    details=rows('relectures')
    need(len(details)==12 and [r['sign'] for r in details[:4]]==['Li','Sc','Sg','Cp']
         and all(r['series']=='h298' for r in details[:4])
         and [(r['series'],r['sign']) for r in details[4:]]==
         [(s,g) for g in ('Vi','Li','Sc','Sg') for s in ('ah','y')],'caption details')
    for r in details:
        ref=[s for s in by[r['series']] if s['sign']==r['sign'] and s['item']==r['item']]
        need(len(ref)==1 and r['folio']==ref[0]['folio'],'re-reading reference')
        need(0<=int(r['left'])<int(r['right'])<=int(ref[0]['width']) and
             0<=int(r['top'])<int(r['bottom'])<=int(ref[0]['height']),'re-reading bounds')
    orders={r['series']:r for r in rows('cycles')}
    need(set(orders)==set(by),'series')
    for k,rr in by.items():
        need([int(r['position']) for r in rr]==list(range(1,len(rr)+1)),'positions')
        need([r['sign'] for r in rr]==orders[k]['order'].split(),k)
    target=orders['y']['order'].split()
    collapsed=[a for a,_ in itertools.groupby(target)]
    need(not any(r['order'].split()==target for k,r in orders.items() if k!='y'),'exact order')
    same=[k for k,r in orders.items() if k!='y' and
          ' '.join(collapsed) in r['order']]
    need(sorted(same)==['b28c','b7269','graz','l463c','stl'],'no-rotation subsequences')
    missing=[(r['series'],r['folio']) for r in ix if r['sign']=='?']
    need(missing==[('seck','2r'),('seck','3r')],'two missing images')
    restored=orders['seck']['order'].replace('?','Pi',1).replace('?','Ta',1)
    need(' '.join(collapsed) in restored,'text only')
    chart=rows('lecture')
    need([r['sign'] for r in chart]==collapsed[:-1],'traits')
    need(''.join(r['reference'] for r in chart)==baseline,'baseline')
    scores={}
    for k,r in orders.items():
        if k=='y' or r['archer']!='crossbow':
            continue
        code=''.join(x[k] for x in chart)
        scores[k]=compare(code,baseline)
    need(scores==dict(h298=(5,2,2),h291=(3,6,0),b7269=(4,4,1),csl=(4,5,0)),scores)
    print('zodiac comparisons (same, different, unknown)',scores)
    print('ordered subseries after merging repeated signs, no rotation',same)
    sources(ix)
    for name,n in [('catalogues',68),('livres_sante',18),('details',8),('autres',184),('penn419',197)]:
        data=rows(name)
        need(len(data)==n,name)
        sources(data)


def degrees():
    def inside(r,s):
        need(0<=int(r['left'])<int(r['right'])<=int(s['width']) and
             0<=int(r['top'])<int(r['bottom'])<=int(s['height']),'region bounds')
    src={r['item']:r for r in rows('sources_degres')}
    need(len(src)==33,'degree sources')
    sources(list(src.values()))
    ledger=rows('degres')
    need(len(ledger)==90,'degree rows')
    keyed={}
    for b,sign,start in [('h832','Ar',79),('h833','Ar',105),('h833','Ta',113)]:
        data=[r for r in ledger if r['book']==b and r['sign']==sign]
        need([int(r['degree']) for r in data]==list(range(1,31)),'degrees')
        for i,r in enumerate(data):
            name=b+'_'+str(start+(i+2)//4)
            need(r['item']==name and src[name]['label']==r['folio'],'degree page')
            inside(r,src[name])
            keyed[b,sign,i+1]=r['folio']
    controls=rows('temoin_degres')
    need([int(x['degree']) for x in controls]==[21,22,23,25,26,27],'degree choices')
    for r in controls:
        i=int(r['degree'])
        need(r['source832']==keyed['h832','Ar',i] and r['witness833']==keyed['h833','Ar',i]
             and r['matched']=='1','positive controls')
    trips=0
    for pp in (controls[:3],controls[3:]):
        options=[set(map(int,r['taurus833'].split())) for r in pp]
        for i,d in itertools.product(range(1,31),[-1,1]):
            trips+=int(all(1+(i-1+n*d)%30 in opt for n,opt in enumerate(options)))
    need(trips==0,'negative control')
    panels={r['item']:r for r in rows('images') if r['series']=='y' and r['sign']=='Ar'}
    loc=rows('belier')
    need(len(loc)==30 and len(panels)==2,'Aries')
    for item,s in panels.items():
        for k,n in [('inner',5),('outer',10)]:
            rr=[r for r in loc if r['item']==item and r['group']==k]
            need([int(r['spot']) for r in rr]==list(range(1,n+1)),'inspection order')
            for t in rr:
                inside(t,s)
                need(int(t['left'])<int(t['x'])<int(t['right']) and
                     int(t['top'])<int(t['y'])<int(t['bottom']),'inspection centre')
    print('degree readings',len(controls),'matches,',trips,'control triplets,',len(loc),'Yale crops')


def eligible(v,n):
    return int(all(1<=int(i)<=int(n)//10 for i in v))


def botanical():
    totals=[]
    for name in ('plantes','extension'):
        counts=Counter()
        for r in rows(name+'/controles'):
            passed=eligible(r['ranks'].split(),r['n']) and r['selected']==r['expected']
            need(int(r['qualified'])==int(passed) and int(r['shifted_pass'])==
                 eligible(r['shift_ranks'].split(),r['n']),'calibration')
            counts[r['direction']]+=int(passed)
            counts['shift']+=int(r['shifted_pass'])
        need(counts['fi-ox']==14 and counts['ox-fi']==(13 if name=='plantes' else 14)
             and counts['shift']==0,'controls')
        first=rows(name+'/choix')
        after=rows(name+'/verification')
        need(len(first)==len(after)==210,'size')
        bins=defaultdict(list)
        unique={}
        for a,b in zip(first,after):
            need(all(b[k]==v for k,v in a.items()),'choices changed')
            need(int(b['visible'])==eligible([b['rank1'],b['rank3']],b['n']),'eligibility')
            for t in ['2','4']:
                need(int(b['pass'+t])==eligible([b['rank'+t]],b['n']),'back')
            ok=eligible([b['rank'+str(i)] for i in range(1,5)],b['n'])
            need(ok==int(b['four']),'four')
            bins[b['gallery'],b['order']].append(b)
            key=b['gallery'],b['rectos']
            val={k:v for k,v in b.items() if k!='order'}
            need(unique.setdefault(key,val)==val,'overlap')
        need(len(unique)==192 and len(bins)==6,'distinct cases')
        totals.extend(unique.values())
        allhits=rows(name+'/a_examiner')
        for x in allhits:
            need(eligible(x['ranks'].split(),x['n']),'secondary hit')
            one=unique[x['gallery'],x['rectos']]
            need(int(x['first_choice'])==int(one['proposed']==x['candidates']),'post-selection')
        for x in rows(name+'/bilan'):
            group=bins[x['gallery'],x['order']]
            need(len(group)==int(x['cases']) and
                 int(x['visible_pass'])==sum(int(v['visible']) for v in group)
                 and int(x['primary'])==sum(int(v['four']) for v in group),'rows')
            need(int(x['all_hits'])==sum(r['gallery']==x['gallery'] and r['order']==x['order']
                                        for r in allhits),'all hits')
            for suffix in ('primary','all'):
                need(int(x['permutations'])==248832 and
                     math.isclose(int(x['ge_'+suffix])/248832,float(x['tail_'+suffix]),abs_tol=5.1e-9),'tail')
            need(x['gate']=='0','gate')
    fronts=[r for r in totals if int(r['visible'])]
    backs=Counter(int(r['pass2'])+int(r['pass4']) for r in fronts)
    need(len(totals)==384 and len(fronts)==165 and backs=={0:134,1:30,2:1},'totals')
    need(sum(int(r['windows']) for r in totals)==35520,'windows')
    alert=[r for r in fronts if r['four']=='1'][0]
    need(alert['rectos']=='6r 7r' and alert['gallery']=='it149' and
         alert['proposed']=='it149_17 it149_18 it149_19 it149_20','alert')
    print('unique proposals',len(totals),'eligible',len(fronts),'qualifying backs',dict(backs))
    print('one alert',alert['rectos'],alert['proposed'])



def chain_size(accepted):
    # Peel minimal points of the strict 3D order.
    pts={tuple(int(r[k]) for k in 'ijk') for r in accepted}
    need(len(pts)==len(accepted),'repeated triple')
    depth=0
    while pts:
        frontier={p for p in pts if not any(q[0]<p[0] and q[1]<p[1] and q[2]<p[2] for q in pts)}
        need(frontier,'invalid order')
        pts-=frontier
        depth+=1
    return depth


def check_gaps():
    outcomes=json.loads((ROOT/'lacunes/results.json').read_text())
    need([v['query'] for v in outcomes]==['nap','l46'],'unexpected target')
    need({f.name for f in (ROOT/'lacunes').iterdir()}==
         {'results.json','nap_m652.csv','l46_fi.csv'},'unexpected gapped comparisons')
    names={'l46_32':'73','l46_73':'68','l46_79':'78','l46_84':'5',
           'l46_86':'12','l46_95':'92'}
    for v,expected in zip(outcomes,[(405,115,61,57,4,0,28),(104,44,39,2,0,0,8)]):
        q=v['query']
        data=rows('lacunes/'+q+'_'+v['refs'][0])
        need([int(x['i']) for x in data]==list(range(len(data))),'query order')
        if q=='l46':
            need({x['subject']:x['expected'] for x in data if x['expected']}==names,'Penn controls')
        accepted=[]
        for r in data:
            same=bool(r['left_id'] and r['left_id']==r['right_id'])
            mutual=r['mutual1']==r['mutual2']=='1'
            need(int(r['equal'])==int(same) and int(r['both'])==int(same and mutual),'consensus')
            if same and mutual:
                accepted.append(r)
        for k in ('subject','left','right','left_id'):
            need(len({r[k] for r in accepted})==len(accepted),'repeated reciprocal label')
        known=[r for r in accepted if r['expected']]
        right=[r for r in known if r['left_id']==r['expected']]
        actual=(len(data),sum(int(r['equal']) for r in data),len(accepted),len(right),
                len(known)-len(right),sum(int(r['shifted']) for r in data),chain_size(accepted))
        keys='images agreements reciprocal correct_on_known wrong_on_known shift length'.split()
        need(actual==expected==tuple(v[k] for k in keys),'gapped control totals')
        ids={r['subject']:r for r in accepted}
        example=[ids[n] for n in v['example']]
        need(len(example)==v['length'] and all(int(a[k])<int(b[k]) for k in 'ijk'
             for a,b in zip(example,example[1:])),'chain order')
        if q=='nap':
            need(sum(x in right for x in example)==27 and v['at_least']==0
                 and v['shuffles']==9999 and v['p']==.0001 and v['control'],'Naples calibration')
        else:
            need([x['expected'] for x in right]==['12','92'] and not v['control'],'Penn stop')
        print('gapped controls',q,actual,'pass',v['control'])


def digests():
    path=ROOT/'SHA256SUMS'
    names=set()
    for line in path.read_text().splitlines():
        h,rel=line.split('  ')
        need(not Path(rel).is_absolute() and '..' not in Path(rel).parts and rel not in names,rel)
        names.add(rel)
        f=ROOT/rel
        need(not f.is_symlink() and sha256(f.read_bytes()).hexdigest()==h,rel)
    need(names=={p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*')if p.is_file()
                 and '__pycache__'not in p.parts and p!=path and p.name!='.DS_Store'},'unlisted file')
    print('files verified',len(names))


if __name__=='__main__':
    zodiac()
    degrees()
    botanical()
    check_gaps()
    if '--tables-only' not in sys.argv:
        digests()
