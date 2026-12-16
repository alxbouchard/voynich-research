"""S162. Standard-library audit. No imports from the research engines. No network."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import csv,json,hashlib,math,os,sys,re,gzip,statistics,html,unicodedata
if not __debug__:raise RuntimeError('Do not use -O')
root=Path(__file__).resolve().parent.parent
repo=Path(os.environ.get('N1_REPO',root.parents[1]))
R=root/'results';sources=root/'inputs'
def sha(b):return hashlib.sha256(b).hexdigest()
def data(k):return json.loads((R/(k+'.json')).read_text(encoding='utf8'))
def rows(k):
    with (R/(k+'.csv')).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def integrity():
    with (root/'RESULTATS.csv').open(encoding='utf8',newline='') as f:manifest=list(csv.DictReader(f))
    named=set()
    for row in manifest:
        name=row['name']
        assert name not in named and Path(name).name==name
        b=(R/name).read_bytes()
        assert row['sha256']==sha(b) and int(row['bytes'])==len(b),name
        named.add(name)
    assert named=={p.name for p in R.iterdir() if p.is_file() and not p.name.startswith('.')}
    print('Integrity',len(named),'outputs')
def raw_ivtff():
    full={}
    for ed,name,h in [('IT','IT2a','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
                   ('ZL','ZL3b','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc')]:
        raw=(repo/'voynich_20261028/data'/(name+'-n.txt')).read_bytes()
        assert sha(raw)==h
        part={}
        for number,s in enumerate(raw.decode('ascii').splitlines(),1):
            if not s.startswith('<f'):continue
            tag,_,body=s[1:].partition('>')
            loc,_,kind=tag.partition(',')
            if len(kind)!=3 or kind[1:]!='P0' or kind[0]=='!':continue
            if re.match('^f8[01][rv]',loc):continue
            assert loc not in part
            part[loc]=(number,body.strip())
        full[ed]=part
    assert full['ZL']['f88r.11']==(5706,'yokeody.cheom.qoor.cheeb.ykeor.shy.sam<$>')
    assert full['IT']['f88r.11']==(3701,'yokeody.cheom.qoor.chees.ykeor.shy.sam<$>')
    for e in full.values():assert '.otchy.shy.shy.dchy.' in e['f27v.2'][1]
    return full
def clean(s):
    s=s.replace('<%>','').replace('<$>','').strip()
    fields=s.split('.')
    if all(w.isalpha() and w.islower() and w.isascii() for w in fields):return fields
def bounds(s):
    # A different parser. Count every comma in the denominator but never let its
    # treatment generate an additional known first or last letter.
    known=[];count=0;word=[];tag=False;chars=[]
    for ch in s:
        if ch=='<':tag=True;continue
        if tag:
            if ch=='>':
                if ''.join(chars) in ('~','-'):word.append('.')
                chars=[];tag=False
            else:chars.append(ch)
        elif ch!='!':word.append(ch)
    assert not tag
    for item in ''.join(word).strip().split('.'):
        pieces=item.split(',')
        count+=len(pieces)
        if all(p and all('a'<=q<='z' for q in p) for p in pieces):known.append((pieces[0][0],pieces[-1][-1]))
    return count, ''.join(u for u,v in known),''.join(v for u,v in known)
def test_edges():
    # Enumerate all 256 maps on a four-symbol toy alphabet, including collisions.
    elements=[0]*11+[1]*6+[2]*5+[3]
    for key in product(range(4),repeat=4):
        clear=[key[c] for c in elements]
        for k in range(1,5):
            assert sum(sorted(Counter(elements).values())[-k:])<=sum(sorted(Counter(clear).values())[-k:])
    iv=raw_ivtff()
    ok={}
    for loc in iv['ZL'].keys()&iv['IT'].keys():
        z=clean(iv['ZL'][loc][1]);t=clean(iv['IT'][loc][1])
        if z and t==z and 'shy' not in z:ok[loc]=t
    assert len(ok)==858
    q={r['loc']:r for r in rows('T_lines')};assert set(q)==set(ok)
    for loc,ws in ok.items():
        d=q[loc];v=[s for s in ws if 2<len(s)<9]
        assert (int(d['zl']),int(d['it']))==(iv['ZL'][loc][0],iv['IT'][loc][0])
        assert (len(v),sum(s[-1]=='y' for s in v))==(int(d['eligible']),int(d['y']))
    assert (sum(int(x['y']) for x in q.values()),sum(int(x['eligible']) for x in q.values()))==(2627,5830)
    wide={e:{k:bounds(raw) for k,(_,raw) in v.items()} for e,v in iv.items()}
    wide['strict']={k:wide['ZL'][k] for k in ok}
    proofs=rows('E_rows')
    assert len({(z['edition'],z['locus']) for z in proofs})==len(proofs)==sum(map(len,wide.values()))
    for z in proofs:assert wide[z['edition']][z['locus']]==(int(z['n']),z['first'],z['last'])
    for v in rows('E_total'):
        rows1=wide[v['edition']]
        n=sum(t[0] for t in rows1.values())
        marks=Counter(''.join(t[1 if v['edge']=='first' else 2] for t in rows1.values()))
        assert n==int(v['n']) and len(rows1)==int(v['lines']) and sum(marks.values())==int(v['known'])
        floor=added=0
        for k,p in enumerate((35,55,70,82),1):
            count=sum(z for _,z in marks.most_common(k))
            assert count==int(v['top'+str(k)])
            assert sum(marks[s] for s in v['classes'][:k])==count
            floor=max(floor,count-math.floor(p*n/100))
            added=max(added,math.ceil(count*100/p)-n)
        assert floor==int(v['exceptions']) and added==int(v['add_words'])
        assert (floor>0)==(v['edge']=='last')
    print('IVTFF independently recounted',len(q),'common lines and',len(proofs)-len(q),'edition rows')
def check_reports():
    assert data('T_gate')['controls_pass'] and data('E_gate')['pass_test'] and data('K_gate')['passed']
    k=rows('K_controls');assert len(k)==441
    assert sum(d['state']=='multiple' for d in k)==439
    assert all(x['gold']==x['reject_conflict']=='1' and int(x['found'])>=1 for x in k)
    t=rows('T_blocks')
    for i,target in enumerate((236,235,230)):
        sample=[x for x in t if int(x['copies'])==(0,1,3)[i]]
        assert len(sample)==237 and sum(float(x['true'])<=.05 for x in sample)==target
        assert all(float(x['wrong'])>.05 for x in sample)
    e=rows('E_blocks')
    assert len(e)==661 and max(int(x['top1']) for x in e)==501
    assert all(x['compatible']==x['split_pass']==x['shuffled_pass']==x['substituted_flag']=='1' for x in e)
    assert sum(int(v['n']) for v in rows('E_books') if int(v['n'])>=2000)==1344640
    assert all(int(r[f'top{k}'])*100<=p*int(r['n']) for r in e for k,p in enumerate((35,55,70,82),1))
    l=rows('L_windows');keep=[x for x in l if x['status']=='kept']
    assert len(keep)==13
    votes=Counter()
    for r in keep:
        one=int(r['x1b'])-int(r['x1a']);two=int(r['x2b'])-int(r['x2a'])
        v=0 if 100*min(one,two)>85*max(one,two) else (1 if two>one else -1)
        assert int(r['vote'])==v
        if r['pilot']=='0':votes[r['folio']]+=v
    assert Counter((w>0)-(w<0) for w in votes.values())=={1:5,-1:1,0:3}
    assert not data('L_result')['direction_if_supported']
    a=rows('V_test');b=rows('V_latin')
    assert (len(a),sum(int(z['ed0']) for z in a),sum(int(z['ref_length']) for z in a))==(1531,1440,55686)
    he=[t for t in a if int(t['width'])>=125];lat=[t for t in b if int(t['width'])>=125]
    cut=data('V_frozen')['threshold']
    assert len(he)==1519 and len(lat)==1146
    assert all(float(z['c0'])>float(z['c180']) for z in he)
    assert sum(float(z['c0'])>=cut for z in he)==1337
    assert max(float(z['c180']) for z in he)<cut
    assert max(max(float(z['c0']),float(z['c180'])) for z in lat)<cut
    m=rows('V_target');words=[z for z in m if z['kind']=='shy']
    lines=[z for z in m if z['kind']=='prose' and int(z['width'])>=125]
    assert (len(lines),len(set(x['folio'] for x in lines)))==(466,79)
    assert (len(words),len(set(x['folio'] for x in words)))==(63,43)
    assert all(z['unverified_output'+i]!='הבט' for i in ('0','180') for z in words)
    assert max(float(z['confidence'+i]) for i in ('0','180') for z in m if z['eligible_line']=='1')<cut
    assert data('V_checks')['internal_transfer'] and not data('V_checks')['independent_anchor_read']
    print('Tables consistent. This does not refit the OCR model or validate a translation.')

def reference_words(manifest):
    # Iterative traversal and character-by-character tokenisation, separate
    # from the regex matcher used by the scoring scripts.
    for m in json.loads((sources/manifest).read_bytes()):
        raw=(sources/(m['id']+'.json')).read_bytes()
        assert sha(raw)==m['sha256']
        d=json.loads(raw);assert d['actualLanguage']=='he' and d['title']==m['title']
        body=d['text']
        if isinstance(body,dict):body=body.get('',body)
        stack=[body];words=[]
        while stack:
            obj=stack.pop()
            if isinstance(obj,(dict,list)):
                stack.extend(reversed(list(obj.values()) if isinstance(obj,dict) else obj))
            elif isinstance(obj,str):
                untagged=html.unescape(re.sub('<[^>]+>',' ',obj))
                line=''.join(c for c in unicodedata.normalize('NFKD',untagged)
                             if unicodedata.category(c) not in ('Mc','Me','Mn'))+' '
                w=''
                for i,ch in enumerate(line):
                    if 'א'<=ch<='ת':w+=ch
                    elif w and ch in "'\"׳״" and 'א'<=line[i+1]<='ת' and 'א'<=line[i-1]<='ת':continue
                    elif w:words.append(w);w=''
            else:assert not obj
        yield m['id'],words

def external():
    folded=str.maketrans('ךםןףץ','כמנפצ')
    t={r['id']:r for r in rows('T_controls')}
    path=Path(os.environ.get('N1_S127',root/'work/s127'))/'reference.words'
    raw=path.read_bytes()
    assert sha(raw)=='7842958058002eedd5fa44bf8f7cc4fd5857258eaba16efed6b0f1dbdb16e4c0'
    old=[w for w in raw.decode('utf8').splitlines() if w]
    assert (len(old),old.count('הבט'))==(1294081,13)
    lex={w.translate(folded) for w in old}
    assert len(lex)==102806
    total=hits=n=k=0
    for key,ww in reference_words('sefaria.json'):
        q=t.pop(key)
        assert len(ww)==int(q['total'])
        total+=len(ww);hits+=ww.count('הבט')
        lex.update(w.translate(folded) for w in ww)
        elig=[w for w in ww if 3<=len(w)<=8]
        count=sum(w.endswith('ט') for w in elig)
        assert (len(elig),count)==(int(q['eligible']),int(q['final']))
        if len(elig)>=2000:n+=len(elig);k+=count
    assert not t and (n,k,total,hits,len(lex))==(240667,1305,289117,0,115612)
    assert not any(len(w)==7 and w[0]==w[-1]=='ט' and w[1]==w[4] for w in lex)
    left=[w for w in lex if len(w)==5 and w[0]=='ט']
    right=[w for w in lex if len(w)==3 and w[0]=='ה']
    assert len(left)*len(right)==36660
    # ykeor and sam use eight distinct ciphertext characters, none is h.
    assert sum(len(set(a+b+'ב'))==9 for a in left for b in right)==7037
    books={r['source']:r for r in rows('E_books')}
    chunks={(r['source'],int(r['offset'])):r for r in rows('E_blocks')}
    def check(ww,r):
        assert int(r['n'])==len(ww)
        f=sorted(Counter(w[-1].translate(folded) for w in ww).values(),reverse=True)
        for i in (1,2,3,4):assert sum(f[:i])==int(r['top'+str(i)])
    for key,ww in reference_words('additional.json'):
        book=books.pop(key)
        assert len(ww)==int(book['original'])
        ww=ww[:100000];check(ww,book)
        for i in range(len(ww)//2000):
            check(ww[2000*i:2000*(i+1)],chunks.pop((key,2000*i)))
    assert not books and not chunks
    print('External recount OK. 41 exports, 661 blocks, 115612 forms and 7037 local assignments.')

if __name__=='__main__':
    if sys.argv[1:] not in ([],['--sources']):raise SystemExit('Usage: verify.py [--sources]')
    integrity()
    test_edges()
    check_reports()
    if '--sources' in sys.argv:external()
