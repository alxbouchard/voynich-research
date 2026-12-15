"""End-pairing test on frozen alternatives and manuscript controls."""
from edges130 import alpha,data,put,ATA,HERE,OUT
import hashlib,re,itertools,subprocess,sys
from collections import Counter,defaultdict
from functools import lru_cache

# f33v, Türeskosum transcription rows, PDF pp. 16-26. The option with the numeral
# 2 on the first line is covered for final two sounds by çeki.
READINGS=[
    'çn çeki','çak çek','laksu leksü ileksü','saın sein','çcilüsü çclüsü',
    'çsu çşü','iygörer iygorar','ölerü','sapsu','olafu olapu olepü','orak örek']
HARMONY=str.maketrans({'e':'a','ə':'a','æ':'a','ı':'i'})

def norm(w):
    # Collapse vowel pairs, retaining the distinction between consonants ş and s,
    # ç and c for rhyme. alpha alone would conflate these.
    s=alpha(w.lower().replace('ş','ϡ').replace('ç','ϟ'))
    return s.replace('ϡ','ş').replace('ϟ','ç').translate(HARMONY)

def ozcan():
    f=ATA/'ozcan.pdf'
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='5c4d6af56c804edd0b8926be08897b552cb63e6308aacbe14e09543a12a63304'
    txt=subprocess.check_output(['pdftotext','-layout',str(f),'-'])
    assert hashlib.sha256(txt).hexdigest()=='a36efceb9e5179bacf6c87def96099503a7d9a9b18b17f9bbcf65a8be1886540'
    seq=[]
    for page in txt.decode().split('\f')[10:22]:
        for m in re.finditer(r'(?m)^ *(\d\d\d) +(.+)\n(.*)',page):
            if int(m[1])>126:
                continue
            assert int(m[1])==len(seq)//2+1
            for line in (m[2],m[3]):
                last=norm(line.split()[-1])
                assert len(last)>0
                seq.append((last,))
    assert len(seq)==252
    return seq

@lru_cache(None)
def pairings(left):
    if not left:
        return ((),)
    i=left[0]
    return tuple(((i,j),)+p for j in left[1:] for p in pairings(tuple(z for z in left[1:] if z!=j)))

def matching(n):
    a=tuple(range(n))
    if n==10:
        return pairings(a)
    assert n==11
    return tuple(p for j in a for p in pairings(tuple(i for i in a if i!=j)))

ALL={n:matching(n) for n in (10,11)}
assert [len(x) for x in ALL.values()]==[945,10395]

def evaluate(seq,k):
    # Never match a missing ending or insufficient letters.
    tags=[{v[-k:] for v in vals if v and len(v)>=k} for vals in seq]
    yes={(i,j):int(bool(x&y)) for i,x in enumerate(tags) for j,y in enumerate(tags) if i<j}
    def score(pairs):
        return sum(yes[z] for z in pairs)
    n=len(seq)
    obs=[score([(j,j+1) for j in range(offset,n-1,2)]) for offset in range(n-9)]
    cutoff=max(obs)
    m=ALL[n]
    better=sum(score(p)>=cutoff for p in m)
    prob=min(1.,len(obs)*better/len(m))
    return dict(k=k,first=obs[0],shift=obs[1] if len(obs)>1 else '',
                atleast=better,total=len(m),p_adj=round(prob,8),detected=int(prob<=.05))

def complete(rows,h):
    faces=defaultdict(dict)
    for q in rows:
        if not h and not q['herb']:
            continue
        if not q['pos'].isdigit():
            continue
        last=q['words'][-1]
        if last:
            # For the historical data, retain the pre-folded word from iter_lines
            # supplied by main. EVA has no phonetic conversion at this step.
            faces[q['face']][int(q['pos'])]=norm(last) if h else last
    for face,items in faces.items():
        previous=-1
        for i in sorted(items):
            if i>previous and all(k in items for k in range(i,i+10)):
                yield face+'.'+str(i),[(items[i+j],) for j in range(10)]
                previous=i+9

def main():
    blocks=[]
    def append(wit,key,t):
        for k in (1,2):
            blocks.append(dict(witness=wit,loc=key,**evaluate(t,k)))
    a=ozcan()
    for j in range(0,250,10):
        append('poem','couplet-'+str(j//2+1),a[j:j+10])
    append('f33v','published',[tuple(map(norm,q.split())) for q in READINGS])
    samples=data()
    for name,rows in samples.items():
        h=name in ('medical','history')
        if h:
            from lines130 import iter_lines
            forms={r.author+':'+r.face+':'+str(r.line):r.words for r in iter_lines(ATA) if r.witness==name}
            rows=[dict(row,words=forms[row['key']]) for row in rows]
        for label,t in complete(rows,h):
            append(name,label,t)
    put('pairs.csv',blocks)
    s=[]
    for k in (1,2):
        for v in ['poem','medical','history','f33v','IT','ZL','both']:
            b=[r for r in blocks if r['k']==k and r['witness']==v]
            s.append(dict(witness=v,k=k,units=len(b),matched_pairs=sum(r['first'] for r in b),
                    possible=len(b)*5,detected=sum(r['detected'] for r in b)))
    put('rhyme.csv',s)
    print([r for r in blocks if r['witness']=='f33v'])
if __name__=='__main__':
    main()
