"""Post-audit correction using isolated c and four out-of-page checks."""
from source124 import *


def convert(w):
    return ''.join(ABC.get(x,'C' if x=='c' else '*') for x in PAT.findall(w))


@cache
def edition():
    data=iv.read_pin(iv.IVT/iv.FNS['IT']).decode('latin1')
    sections={}
    pages=defaultdict(list)
    for l in data.splitlines():
        hdr=iv.PAGE.match(l)
        if hdr:
            sections[hdr[1]]=dict(iv.META.findall(hdr[2]))['I']
        m=iv.LINE.match(l)
        if m:
            pg,pos,_,kind,raw=m.groups()
            raw=re.sub(r'<->|<~>','.',raw)
            raw=re.sub(r'<[^>]*>','',raw).strip()
            ws=raw.split('.')
            assert all(re.fullmatch('[a-z?]+',s) for s in ws)
            pages[pg].extend((pg+'.'+pos+':'+str(i),convert(w)) for i,w in enumerate(ws,1))
        elif l.startswith('<'):
            assert hdr
    return pages,sections


def corpus(pages=PAGES):
    index=edition()[0]
    return [w for p in pages for _,w in index[p]]


def entropy(ws):
    return sum(x*math.log2(len(ws)/x) for x in Counter(ws).values())/len(ws)


def main():
    pages,sects=edition()
    b=corpus()
    allwords=corpus(list(pages))
    fig=figure()
    assert b==[convert(w) for w in it_words('EVA')]
    printed='VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89'.split()
    f1r=corpus(['f1r'])
    info=dict(B=profile(b),all=profile(allwords),pages=len(pages),H=round(entropy(b),10),
              corrected_f81v=alignment(fig,corpus(['f81v'])),
              corrected_f1r=alignment(printed,f1r[:len(printed)]),head=f1r[:len(printed)],
              prefix_72=profile(f1r[:72]),published_difference=95465-len(' '.join(b)))
    comp=[]
    for p,ls in pages.items():
        if not (p=='f1r' or sects[p]=='H'):
            continue
        if len(ls)<72:
            comp.append(dict(page=p,section=sects[p],available=len(ls),end='',n='',sha256=''))
            continue
        ws=[w for _,w in ls[:72]]
        comp.append(dict(page=p,section=sects[p],available=len(ls),end=ls[71][0],
                         n=len(''.join(ws)),sha256=fp(ws)))
    h.write(OUT/'starts.csv',comp)
    info['matches_241']=[r['page'] for r in comp if r['n']==241]
    h.dump(OUT/'corrected.json',info)
    h.write(OUT/'corrected_pages.csv',[dict(page=p,section=sects[p],
                selected=int(p in PAGES),**profile(corpus([p]))) for p in pages])
    print('all',len(pages),len(allwords),len(set(allwords)))
    print('B',info['B'],info['H'])
    print('figure',info['corrected_f81v'],'f1r',info['head'],info['prefix_72']['letters'])
    print('starts',info['matches_241'],comp[:3])


if __name__=='__main__':
    main()
