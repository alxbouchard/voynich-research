"""Check proposed units against both texts without fetching or scoring their initials."""
import re,sys,csv,hashlib,json
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1])
here=Path(__file__).resolve().parent
inputs={'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
        'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'}
def check(expr):
    if not expr: raise ValueError('Review inventory and source files')
def read(name):
    raw=(root/'voynich_20261028/data'/name).read_bytes()
    check(hashlib.sha256(raw).hexdigest()==inputs[name])
    rows={}
    for line in raw.decode('ascii').splitlines():
        if not line.startswith('<f'): continue
        lead,_,body=line.partition('>')
        if ',' not in lead and '.' not in lead:
            attrs=dict(re.findall(r'\$([A-Z])=(.)',body))
            continue
        for key,value in re.findall(r'<@([A-Z])=(.)>',body):
            attrs[key]=value
        if lead[-4:] not in (',+P0',',@P0',',*P0'): continue
        if any(t in body for t in ['<%>','<->','<~>']):continue
        body=re.sub(r'<[^>]+>','',body.strip())
        bits=re.split('([.,])',body)
        fields=bits[::2]
        # Replace every readable even field before checking or comparing any pair.
        entries=[(v if j%2==0 else '*') if re.fullmatch('[a-z]+',v) else None
                 for j,v in enumerate(fields)]
        loc=lead[1:].split(',')[0]
        check(loc not in rows)
        rows[loc]=(entries,bits[1::2],attrs.copy())
    return rows
data=[read(name) for name in inputs]
def table(name):
    written=list(csv.DictReader((here/'output'/('odd_'+name+'.csv')).open(encoding='ascii')))
    lines=set()
    for rec in written:
        n,m=int(rec['site_fields']),int(rec['control_fields'])
        j=int(rec['control_anchor_group'])
        check(rec['anchor_group']=='1' and j%2==1 and j>=3)
        check(n==m if name=='L' else n-2==m-j-1)
        for tag,num,idx,sh in [('site',n,1,'site_sheet'),('control',m,j,'control_sheet')]:
            key=rec[tag]
            check(key not in lines)
            lines.add(key)
            check(data[0][key][1]==data[1][key][1])
            for src in data:
                words,gaps,meta=src[key]
                check(num==len(words) and words[idx-1]==rec['first'] and words[idx]=='*')
                check(gaps[idx-1:idx+1]==['.','.'])
                check(meta['Q']==rec['quire'] and meta['Q']+meta['B']==rec[sh])
                check(meta['H']==rec['hand'] and meta['I']==rec['section'] and meta['L']==rec['currier'])
                if idx!=1:
                    check(words[idx-2]=='*' and gaps[idx-3:idx-1]==['.','.'])
    return written,lines
main,l=table('L')
right,r=table('right')
check((len(l),len(r),len(l&r),len(l|r))==(222,140,60,302))
check((len({x['first'] for x in main}),len({x['first'] for x in main+right}))==(49,58))
check(Counter(x['quire'] for x in main)==Counter({'M':56,'T':39,'C':6,'S':3,'N':3,'A':1,'O':1,'Q':1,'G':1}))
check(Counter(x['currier'] for x in main)==Counter(B=100,A=11))
print('OK ASCII only. 111 pairs, 70 diagnostic pairs, 60 shared lines. Targets masked.')
