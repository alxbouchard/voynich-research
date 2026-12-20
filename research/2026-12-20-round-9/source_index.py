"""Index a fixed list of public texts. Only paragraph boundaries and lengths, no scores."""
import csv, hashlib, json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = '8c06ec1c46751dc184b640b8a8ed5842c873ae3b621d575f8e76837f12f33eb6'


def read_paragraphs(raw):
    txt = raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    cuts = re.split(r'(?im)^\*\*\* (?:START|END) OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n?', txt)
    if len(cuts)!=3:
        raise ValueError('No unambiguous body')
    out, seen = [], set()
    for p in re.split(r'\n[ \t]*\n+', cuts[1]):
        p=p.strip()
        if not p or not p.rstrip(' ”"\'’])_*').endswith(('.', '!', '?')):
            continue
        if re.search(r'(?i)\b(?:gutenberg|transcriber|illustration|chapter|footnote|contents|index|copyright|ebook|www)\b', p):
            continue
        text=unicodedata.normalize('NFKD',p.casefold()).encode('ascii','ignore').decode()
        words=tuple(re.findall('[a-z]+',text))
        if not 24<=len(words)<=240 or sum(map(len,words))*100<len(text)*57:
            continue
        if words not in seen:
            seen.add(words)
            out.append(words)
    return out


def roster(root):
    plan=json.loads((HERE/'candidate.json').read_text())
    cat=(root/'pg_catalog.csv').read_bytes()
    if hashlib.sha256(cat).hexdigest()!=PIN:
        raise ValueError('This catalog is dynamic. Use the frozen sources.csv for ordinary reproduction.')
    info={row['Text#']:row for row in csv.DictReader(cat.decode('utf-8-sig').splitlines(keepends=True))}
    rows=[]
    seen=set()
    shingles={}
    for partition, groups in plan.items():
        for group, ids in groups.items():
            for num in ids:
                sid=str(num)
                doc=info[sid]
                raw=(root/(sid+'.txt')).read_bytes()
                pars=read_paragraphs(raw)
                keys={hashlib.sha256(' '.join(p).encode()).digest() for p in pars}
                decision='eligible' if len(pars)>=175 else 'short'
                shared,who=max(((len(keys&v),k) for k,v in shingles.items()),default=(0,''))
                if shared and decision=='eligible':
                    decision='overlap'
                if decision=='eligible':
                    shingles[sid]=keys
                assert doc['Language']=='en' and doc['Type']=='Text' and sid not in seen
                seen.add(sid)
                rows.append(dict(source_id=sid,partition=partition,group=group,
                    title=' '.join(doc['Title'].splitlines())[:115],
                    authors=' '.join(doc['Authors'].splitlines())[:100],
                    url='https://www.gutenberg.org/ebooks/'+sid,
                    mirror='https://gutenberg.pglaf.org/cache/epub/'+sid+'/pg'+sid+'.txt',
                    sha256=hashlib.sha256(raw).hexdigest(),nbytes=len(raw),paragraphs=len(pars),
                    shared_exact=shared,with_id=who if shared else '',decision=decision))
    return rows


if __name__=='__main__':
    rows=roster(Path(sys.argv[1]))
    w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
