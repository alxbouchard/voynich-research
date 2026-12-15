"""Post hoc cross-checks on examples, table 3 and page adjacency outside the fitted illustration."""
from recover124 import *
from fractions import Fraction


def adjacent(pages,index=None):
    vec={p:Counter(corpus([p]) if index is None else index[p]) for p in pages}
    norm={p:sum(n*n for n in v.values()) for p,v in vec.items()}
    hits=ties=zeroties=0
    out=[]
    for i,p in enumerate(pages):
        sim=[]
        for j,q in enumerate(pages):
            if p!=q:
                a,b=vec[p],vec[q]
                x=sum(n*b[k] for k,n in a.items())
                sim.append((Fraction(x*x,norm[p]*norm[q]),j))
        top=max(sim)[0]
        best=[j for w,j in sim if w==top]
        ties+=int(len(best)>1)
        zeroties+=int(top==0)
        hits+=int(abs(i-best[0])==1)
        out.append(dict(page=p,best=pages[best[0]],score=round(math.sqrt(top),8),ties=len(best),
                        adjacent=int(abs(i-best[0])==1)))
    return dict(hits=hits,n=len(pages),pct=round(hits*100/len(pages),6),ties=ties,no_overlap=zeroties),out


def main():
    p=UDHR/'reddy.pdf'
    assert digest_bytes(p)=='842e285c544bffefc1eefa58704cbde6a5e93f0706542dc6a67d374f2c7da599'
    tx=subprocess.check_output(['pdftotext','-raw','-f','5','-l','5',str(p),'-']).decode()
    line=tx.split('section contains the line\n')[1].split('.')[0].split()
    assert len(line)==6
    it=[w for pos,w in edition()[0]['f75r'] if pos.startswith('f75r.38:')]
    now=next(r for r in h.source('voynich.now').read_text('latin1').splitlines() if r.startswith('<f75r.38>')).split()[1].rstrip('-').split('.')
    rows=tx.split('Affixes Stems\n')[1].split('5 Syntax')[0].strip().splitlines()
    assert len(rows)==11
    a=[x for r in rows[:3] for x in r.split()[1:]]
    b=(' '.join(rows[3:8])).split()[1:]
    c=[x for r in rows[8:] for x in r.replace('+ C89','+C89').split()[1:]]
    assert (len(a),len(b),len(c))==(24,28,18)
    forms=([k+x for x in a for k in ('OE','OP','')]+['OE'+x for x in b]+
           [x+k for x in c for k in ('89','9','C89')])
    panels={'all':list(edition()[0]),'B':PAGES,'f81v':['f81v']}
    details={'table3':{'generated':len(forms),'unique':len(set(forms))},
             'example':{'IT':alignment(line,it),'voynich.now':alignment(line,now)}}
    for name,pgs in panels.items():
        vocab=set(corpus(pgs))
        details['table3'][name]=sum(w in vocab for w in forms)
        if len(pgs)>1:
            stats,out=adjacent(pgs)
            h.write(OUT/f'closest_{name}.csv',out)
            details['table7_'+name]=stats
    details['sign_U']=dict(count=''.join(corpus()).count('U'),
                            word=dict(edition()[0]['f114r'])['f114r.26:2'])
    details['breaks']={}
    for line in iv.read_pin(iv.IVT/iv.FNS['IT']).decode('latin1').splitlines():
        m=iv.LINE.match(line)
        if m and m[1] in PAGES:
            label=('M' if m[1] in PAGES[:20] else 'T')+'_'+m[4]
            n=line.count('<->')
            if n:
                details['breaks'][label]=details['breaks'].get(label,0)+n
    print(details)
    h.dump(OUT/'additional_checks.json',details)


if __name__=='__main__':
    main()
