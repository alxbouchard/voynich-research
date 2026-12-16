"""N1 / T. A necessary end-position bound for a literal proposed key.
For each source only aggregate counts are released. No handwritten ground truth used for fitting a Voynich key.
"""
from pathlib import Path
from collections import Counter,defaultdict
import re,sys,csv,os,json,hashlib,unicodedata,html,random,statistics,zipfile,xml.etree.ElementTree as ET
BASE=Path(__file__).resolve().parents[1]
repo=Path(os.environ.get('N1_REPO',BASE.parents[1]))
old=Path(os.environ.get('N1_S127',BASE/'work/s127'))
inp=BASE/'inputs';work=BASE/'work';out=BASE/'results'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,data):
    (out/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def table(name,rows):
    with (out/(name+'.csv')).open("w",newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def flat(a):
    if isinstance(a,str):yield a
    elif isinstance(a,(list,dict)):
        for v in (a.values() if isinstance(a,dict) else a):yield from flat(v)
    else:assert not a,a
def heb(s):
    s=html.unescape(re.sub('<[^>]+>',' ',s))
    s=''.join(c for c in unicodedata.normalize('NFKD',s) if unicodedata.category(c)[0]!='M')
    s=re.sub(r"""(?<=[א-ת])["'׳״](?=[א-ת])""",'',s)
    return re.findall('[א-ת]+',s)
def works():
    b=(inp/'sefaria.json').read_bytes()
    assert sha(b)=='2a705bbe49104708bd402c0757b8fcbaa8c61aa0ea201d00fabea31812eb757f'
    for meta in json.loads(b):
        f=inp/(meta['id']+'.json')
        assert sha(f.read_bytes())==meta['sha256']
        d=json.loads(f.read_bytes());assert d['title']==meta['title'] and d['actualLanguage']=='he'
        body=d['text']
        if type(body)==dict and '' in body:body=body['']
        yield meta['id'],[w for s in flat(body) for w in heb(s)]
def read_eva(name):
    src=repo/'voynich_20261028/data'/name
    record=next(t for t in csv.DictReader((repo/'sources/ivtff.csv').read_text().splitlines()) if t['name']==name)
    assert sha(src.read_bytes())==record['sha256']
    byline={}
    for n,line in enumerate(src.read_text().splitlines(),1):
        m=re.fullmatch(r'<((f([0-9]+)[rv][0-9]*)\.([^,>]+)),([^!])P0>\s*(.+)',line)
        if not m:continue
        loc,face,folio,tag,_,raw=m.groups()
        if int(folio) in (80,81):continue
        basic=raw.replace('<%>','').replace('<$>','').strip()
        clean=re.fullmatch(r'[a-z]+(?:\.[a-z]+)*',basic)
        new=re.sub(r'<![^>]*>|<[%$]>|!', '',raw)
        new=re.sub(r'<[-~]>', '.',new).strip().replace(',','')
        w=[s for s in new.split('.') if re.fullmatch('[a-z]+',s)]
        assert loc not in byline
        byline[loc]=dict(line=n,face=face,folio=int(folio),words=w,clean=bool(clean),original=raw)
    return byline
def confirmed():
    a,b=(read_eva(x) for x in ('ZL3b-n.txt','IT2a-n.txt'))
    c={k:r for k,r in a.items() if k in b and r['clean'] and b[k]['clean'] and r['words']==b[k]['words'] and 'shy' not in r['words']}
    return a,b,c
def eligible(words):return [w for w in words if 3<=len(w)<=8]
def rate(items,target,position=-1):
    return sum(w[position]==target for w in items)/len(items) if len(items) else None
def summary(items,target):
    s=eligible(items)
    return dict(total=len(items),eligible=len(s),final=sum(w.endswith(target) for w in s),fraction=rate(s,target),initial=sum(w.startswith(target) for w in s),at_start=rate(s,target,0),types=len(set(s)),type_ends=rate(set(s),target),whole_anchor=items.count('shy' if target=='y' else 'הבט'))
def distribution(s,target):
    return [dict(length=i,n=len(arr),final=sum(w[-1]==target for w in arr),rate=rate(arr,target)) for i in range(3,9) if (arr:=[w for w in s if len(w)==i])]
HEBREW='אבגדהוזחטיכלמנסעפצקרשת';FINAL='ךםןףץ'
def fold(w):return w.translate(str.maketrans(FINAL,'כמנפצ'))
def authentic():
    p=Path(os.environ.get('N1_OSHB',inp/'oshb.zip'))
    assert sha(p.read_bytes())=='607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a'
    with zipfile.ZipFile(p) as z:
        x=next(v for v in z.namelist() if v.endswith('/wlc/Gen.xml'))
        v=next(r for r in ET.fromstring(z.read(x)).iterfind('.//{*}verse') if r.get('osisID')=='Gen.15.5')
        seq=[re.sub('[^א-ת]','',''.join(t.itertext())) for t in v.findall('{*}w')]
        j=seq.index('הבט')
        assert seq[j-1:j+2]==['ויאמר','הבט','נא']
        return seq[j-1:j+2]
def control():
    rng=random.Random(2026121605)
    train=json.loads((work/'train.json').read_text())
    devwords=[w for ms,p,l,s,width in train for w in s.split()]
    tfreq=Counter(w[-1] for w in eligible(devwords) if w[-1]!='ט')
    wrong=tfreq.most_common(1)[0][0]
    rows=[];blocks=[];new=list(works())
    for book,ww in new:
        x=eligible(ww)
        rows.append(dict(id=book,**summary(ww,'ט')))
        if len(x)<2000:continue
        for n in range(0,len(x)-999,1000):
            part=x[n:n+1000]
            perm=rng.sample(list('abcdefghijklmnopqrstuvwxyz_'),27)
            key=dict(zip(HEBREW+FINAL,perm))
            assert len(key)==27
            encoded=[''.join(key[c] for c in w) for w in part]
            ci=''.join(key[c] for c in 'הבט')
            p=0
            for rep in (0,1,3):
                msg=list(encoded)
                for i in range(1000,0,-100):msg[i:i]=[ci]*rep
                true=rate(msg,ci[-1]);wrongrate=rate(msg,key[wrong])
                assert true==(sum(w.endswith('ט') for w in part)+10*rep)/(1000+10*rep)
                assert wrongrate==sum(w.endswith(wrong) for w in part)/(1000+rep*10)
                blocks.append(dict(book=book,offset=n,copies=rep,n=len(msg),true=true,wrong=wrongrate,keep_right=int(true<=.05),keep_wrong=int(wrongrate<=.05)))
    got=[x for x in rows if x['eligible']>=2000]
    trial={}
    for i in (0,1,3):
        case=[x for x in blocks if x['copies']==i];N=len(case)
        trial[i]=dict(n=N,true_retained=sum(r['keep_right'] for r in case),wrong_retained=sum(r['keep_wrong'] for r in case),min_wrong=min(r['wrong'] for r in case),max_true=max(r['true'] for r in case))
    ok=len(got)>=7 and max(x['fraction'] for x in got)<=.05 and all(trial[t]['true_retained']/trial[t]['n']>=.9 and trial[t]['wrong_retained']/trial[t]['n']<=.05 for t in (0,1))
    extra=[dict(id='Or10037_training',**summary(devwords,'ט'))]
    for row in csv.DictReader((repo/'research/2026-12-15-ordre-des-mots/resultats/sample.csv').read_text().splitlines()):
        if int(row['used']):
            q=(old/(row['work']+'.words')).read_text().splitlines()
            assert len(q)==17496 and sha(' '.join(q).encode())==row['sha_words']
            extra.append(dict(id=row['work'],**summary(q,'ט')))
    checks={'genesis':authentic(),'controls_pass':ok,'wrong_final':wrong,'trials':trial,'eligible_works':len(got),'aggregate_eligible':sum(x['eligible'] for x in got),'aggregate_tet':sum(x['final'] for x in got),'max_by_work':max(x['fraction'] for x in got),'min_by_work':min(x['fraction'] for x in got)}
    table('T_controls',rows);table('T_blocks',blocks);table('T_historical',extra);save('T_gate',checks)
    print(checks)
    return ok
def evaluate():
    assert json.loads((out/'T_gate.json').read_text())['controls_pass']
    a,b,c=confirmed()
    summarydata={};leafs=defaultdict(list);support=[]
    for title,data in [('strict',c),('ZL',a),('IT',b)]:
        words=[w for r in data.values() for w in r['words']]
        summarydata[title]={'lines':len(data),'by_length':distribution(words,'y'),**summary(words,'y')}
    for loc,r in c.items():
        q=eligible(r['words']);leafs[r['folio']]+=q
        support.append(dict(loc=loc,zl=r['line'],it=b[loc]['line'],eligible=len(q),y=sum(w[-1]=='y' for w in q)))
    lf=[dict(folio=i,**summary(ww,'y')) for i,ww in sorted(leafs.items()) if ww]
    table('T_lines',support);table('T_folios',lf)
    outcomes=[]
    for entry in summarydata.values():
        outcomes.append(entry['fraction']>.05 and all(f['rate']>.05 for f in entry['by_length'] if f['n']>=100))
    save('T_data',dict(samples=summarydata,above_all_observed_minima=all(outcomes),n_folios=len(lf),n_folios_eligible30=sum(e['eligible']>=30 for e in lf),above_eligible30=sum(e['eligible']>=30 and e['fraction']>.05 for e in lf)))
    for k,v in summarydata.items():print(k,v['lines'],v['eligible'],v['final'],v['fraction'],[round(x['rate'],4) for x in v['by_length']])
if __name__=='__main__':
    if sys.argv[1]=='control':control()
    elif sys.argv[1]=='evaluate':evaluate()
    else:raise ValueError('use control or evaluate')
