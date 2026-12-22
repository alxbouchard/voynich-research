"""Historical documentary cases. Headings are evidence, never predictor inputs."""
from bisect import bisect_right
from sample import (Counter, HERE, Entry, re, words, text, short, table, title,
                    filtered, ACTION, HIDE, adjacent)

FOLLOW = re.compile(r'(?:an ?oth\w*|an ?od\w*|a ?noth\w*)[ .,:-].{0,29}\b(?:same|s[ay]me)\b',re.I)
HEAD = re.compile(r'^(?:ff?or |For |[Tt]o [Mm]ak|A |An |Against |[Aa]gainst|'
                  r'[0-9]+ (?:[Ff]or |[Tt]o )).{3,63}$')
BODY = re.compile(r'^(?:[Tt]ake|Tak |Putt? |Bo[iy]le? |Mix |Set |Lett? |Lay |'
                  r'F[iy]rst |[Gg]ather|[Dd]r[yi]nk|[Mm]ake)')
INLINE = re.compile(r'\b(?:Take|Rx|Boyl|Drink|Putt?|Keep|Lay|Plantane)\b')
BIG = re.compile(r'^(?:ffor |For |To |A |An ).{3,47}[.:]\s+(?:Take|Rx|Putt?|Lay|Drink|Bo[iy]l)\b')
NONBODY = re.compile(r'^(?:page |folio |leaf |[0-9./ ()-]+$|.*\|\|.*$)',re.I)
SKIP_C = {86,92,113,121,124,183,191,192,209,210,211,212,213,225}
RESTART = re.compile(r'\b(?:tak\w*|seth\w*|stamp\w*|staump\w*|bo[iy]l\w*|bete|'
                     r'tempere|bray|anoynt\w*|wasch\w*|smyt\w*|kit|put|grynd\w*|'
                     r'gader\w*|cast|mynce|seþ\w*|bind|bren\w*|rubbe|ete|ȝeue|rost)\b',re.I)


def make(src, loc, seq, caption, raw, key=None):
    raw = ' '.join(raw.split())
    tokens, steps, offsets = [], [], {}
    for m in re.finditer(r'[^\W\d_]+', raw):
        word = m[0].casefold()
        if HIDE.fullmatch(word):
            continue
        if ACTION.fullmatch(word) and tokens:
            steps.append(len(tokens))
            offsets[len(tokens)] = m.start()
        tokens.append(word)
    return Entry(src,loc,seq,title(caption) if key is None else key,caption,raw,tokens,steps,offsets)


def folger(src, ps):
    curated = [r for r in table(HERE/'data/english_boundaries.csv') if r['source']==src]
    controls = [r for r in table(HERE/'data/english_foils.csv') if r['source']==src]
    hits = [i for i,s in enumerate(ps,1) if FOLLOW.match(s)]
    assert hits == [int(r['cue']) for r in curated],src
    counts = Counter(dict(docx_paragraphs=len(ps),explicit_hits=len(hits)))
    if not hits:
        return [],[],counts
    entries, events, spans = {}, [], {}
    def capture(start, body, end):
        assert 1<=start<=body<=end<=len(ps)
        if start in entries:
            assert spans[start]==(start,end), (src,start,end,spans[start])
            return entries[start]
        lines = ps[body-1:end]
        parts = ps[start-1:body-1]
        if src=='F20' and (body==start or body==12455):
            marker = INLINE.search(lines[0])
            if not marker:
                raise ValueError((body,lines[0][:8]))
            parts.append(lines[0][:marker.start()])
            lines[0]=lines[0][marker.start():]
        heading = ' '.join(p for p in parts if not NONBODY.match(p))
        raw = ' '.join(p for p in lines if not NONBODY.match(p))
        e=make(src, 'p'+str(start), start, heading, raw)
        entries[start],spans[start]=e,(start,end)
        return e
    for r in curated:
        if r['reason']!='paired':
            counts['manual_exclusions']+=1
            continue
        x,y,z,u,v,k=(int(r[f]) for f in ('head1','body1','last1','cue','body2','last2'))
        assert x<y+1<=z+1<=u<=v<=k
        a,b=capture(x,y,z),capture(u,v,k)
        events.append((a,b,'A'))
    for r in controls:
        x,y,u,v,k=(int(r[f]) for f in ('head1','body1','head2','body2','end_exclusive'))
        assert x<=y<u<=v<k
        a,b=capture(x,y,u-1),capture(u,v,k-1)
        events.append((a,b,'N'))
    limits=sorted(spans.values())
    for x,y in zip(limits,limits[1:]):
        assert x[1]<y[0], (src,x,y)
    # Opening profile candidates. No use of any part of a comparison passage.
    if src == 'F20':
        marks=[i for i,p in enumerate(ps,1) if i>1 and not ps[i-2] and BIG.match(p)]
    elif src == 'F02':
        marks=[40,53,62,72,91,99,107,113,116,128,136,141,147,154]
    else:
        marks=[i for i,p in enumerate(ps[:-1],1) if HEAD.match(p) and BODY.match(ps[i])]
    for j,s in enumerate(marks):
        end=min(s+8,marks[j+1]-1 if j+1<len(marks) else len(ps))
        if any(lo<=end and s<=hi for lo,hi in limits):
            continue
        body=s if src=='F20' else {116:119,147:150}.get(s,s+1) if src=='F02' else s+1
        if body<=end:
            capture(s,body,end)
    entries=[entries[k] for k in sorted(entries)]
    for i,e in enumerate(entries):
        e.seq=i
    return entries,sorted(events,key=lambda t:t[0].seq),counts


def c2994(src, doc):
    p=doc.find('.//{*}msItem[@n="24.2"]/{*}note/{*}p')
    indices=[3,5,7,9,11,14,18,20,22,24,26,28,30,34,36]
    entries=[]
    for j,k in enumerate(indices):
        page='205v' if j<6 else '206r' if j<13 else '206v'
        heading=p[k-1].tail.strip()
        raw=p[k].tail
        if k==11:
            raw+=text(p[12])+(p[12].tail or '')
        e=make(src,page+'-'+str(j+1),j,heading,raw,'gout' if j<13 else 'bone')
        entries.append(e)
    events=[(a,b,'A' if a.key==b.key else 'N') for a,b in zip(entries,entries[1:])]
    return entries, events, Counter(dict(explicit_hits=sum('another' in e.caption.lower() for e in entries)))


def c9308(src,doc):
    body=doc.find('.//{*}body')
    pages, names, other, calendar=[], [], [], []
    for node in body[0]:
        if short(node)=='pb':
            pg=node.get('n')
        elif short(node)=='ab':
            if re.fullmatch('[0-9]+[rv]',pg) and int(pg[:-1])<=89 and pg!='89v':
                names.append(pg)
                pages.append(' '.join(' '.join(node.itertext()).split())+' ')
            elif pg[0].isdigit():
                other.append(text(node))
            else:
                calendar.append(text(node))
    s=''.join(pages)
    # Keep a mapping back to folios when removing line-end hyphens.
    drops={j for m in re.finditer(r'(?<=\w)- (?=\w)',s) for j in range(m.start(),m.end())}
    srcpage=[pg for pg,page in zip(names,pages) for _ in page]
    refs=[pg for i,pg in enumerate(srcpage) if i not in drops]
    s=''.join(z for i,z in enumerate(s) if i not in drops)
    start=s.index('For heued')
    s,refs=s[start:],refs[start:]
    split=list(re.finditer(r'\b(?:For|To|Also|A)\s',s))
    assert len(split)==242
    counts=Counter(dict(boundary_cues=len(split),
                        explicit_hits=len(re.findall(r'\bAlso\b',s)),
                        possible_other=len(re.findall(r'\b(?:an ?o[þt]h?er|a noþer)\b',s,re.I)),
                        list_words=len(words(' '.join(calendar))),
                        later_words=len(words(' '.join(other)))))
    located=[]
    for i,m in enumerate(split):
        segment=s[m.start():split[i+1].start() if i+1<len(split) else len(s)]
        if i in SKIP_C:
            why='charm'
        elif i>=235 and i<=238:
            why='use_list'
        elif i in (118,122,123):
            why='conditional_or_subject_uncertain'
        elif i in (40,98,141,201,230,234,239):
            why='ambiguous_extent_or_heading'
        else:
            why=''
        cue=segment.startswith('Also ') or i in (149,241)
        if not why:
            if cue and i not in (79,90,149,241):
                pos=5
            elif i==106:
                pos=segment.index('Mak ')
            else:
                found=RESTART.search(segment)
                pos=found.start() if found else -1
            if pos<1 or pos>150:
                why='heading_unclear'
        if why:
            counts[why]+=1
            located.append(None)
            continue
        label=segment[:pos].strip()
        raw=segment[pos:]
        e=make(src,refs[m.start()]+'-'+str(i),i,label,raw)
        located.append((e,cue))
    entries=[k[0] for k in located if k]
    events=[]
    for x,y in zip(located,located[1:]):
        if not x or not y:
            continue
        a,prev=x
        b,cue=y
        if cue:
            events.append((a,b,'A'))
        elif not prev:
            events.append((a,b,adjacent(a,b) if a.key!=b.key else None))
    return entries,events,counts


def cambridge(src,doc):
    co=Counter()
    co['body_words']=len(' '.join(doc.find('.//{*}body').itertext()).split())
    for it in doc.findall('.//{*}msItem'):
        a=' '.join(text(y) for y in it if short(y) in ('note','p'))
        if re.search(r'full transcription|transcribed in full|transcription in full|fully transcribed',a,re.I):
            co['full_notes']+=1
            if re.search(r'medic|recip|cure|remed|prescri',text(it.find('{*}title')),re.I):
                co['health_notes']+=1
    if src=='MS-ADD-02994':
        es,ev,extra=c2994(src,doc)
    elif src=='MS-ADD-09308':
        es,ev,extra=c9308(src,doc)
    else:
        return [],[],co
    co.update(extra)
    return es,ev,co
