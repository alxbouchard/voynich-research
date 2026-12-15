"""Reconstruct the candidate Currier corpus from a separate edition and audit the printed page."""
from pathlib import Path
import os,sys,csv,json,subprocess,re,itertools,math,random
from collections import Counter,defaultdict
from functools import cache
from hashlib import sha256
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultats'
UDHR=Path(os.environ['UDHR'])
sys.path.insert(0,str(ROOT.parent/'2026-12-12-initiales-masquees/src'))
sys.path.insert(0,str(ROOT.parent/'2026-12-14-cle-hebraique'))
import corpus as iv
import hebrew118 as h
if not __debug__:
    raise RuntimeError('Run with assertions enabled')
PAGES=[f'f{f}{s}' for f in [*range(75,85),*range(103,109),*range(111,117)] for s in 'rv' if (f,s)!=(116,'v')]
ABC={'cfh':'Y','cth':'Q','cph':'W','ckh':'X','sh':'Z','ch':'S',
     'iiin':'3','iiir':'0','iiil':'1','iiim':'5',
     'iin':'M','iir':'U','iil':'H','iim':'L',
     'in':'N','ir':'T','il':'G','im':'K',
     'k':'F','f':'V','q':'4','o':'O','d':'8','y':'9','s':'2','l':'E',
     't':'P','p':'B','a':'A','e':'C','i':'I','n':'D','m':'J','g':'6','j':'7','r':'R'}
PAT=re.compile('|'.join(sorted(ABC,key=lambda x:-len(x)))+'|.')
PRINT_ORDER='4BZOVPEFSXQYWC28ARUTIJ3*GHK69MDLN5'


def cur(w):
    return ''.join(ABC.get(x,'*') for x in PAT.findall(w))


def digest_bytes(p):
    return sha256(p.read_bytes()).hexdigest()


def fp(ws):
    return sha256(' '.join(ws).encode('utf8')).hexdigest()


def profile(ws):
    s=''.join(ws)
    return dict(words=len(ws),types=len(set(ws)),letters=len(s),with_spaces=len(s)+len(ws)-1,
                symbols=len(set(s)),alphabet=''.join(sorted(set(s))),unclear=s.count('*'),
                unclear_types=len(set(w for w in ws if '*' in w)),sha256=fp(ws))


@cache
def input_it():
    result=defaultdict(list)
    for row in iv.read_pin(iv.IVT/iv.FNS['IT']).decode('latin1').splitlines():
        m=iv.LINE.match(row)
        if not m or m[1] not in PAGES:
            continue
        name,pos,_,kind,raw=m.groups()
        raw=re.sub(r'<->|<~>','.',raw)
        raw=re.sub(r'<[^>]*>','',raw).strip()
        assert re.fullmatch(r'[a-z?.]+',raw),raw
        ws=raw.split('.')
        assert all(ws)
        result[name].append((pos,kind,tuple(ws)))
    assert list(result)==PAGES
    return result


@cache
def public():
    out=defaultdict(list)
    for row in h.source('voynich.now').read_text('latin1').splitlines():
        m=re.match(r'^<([^.>]+)\.([0-9]+[a-z]?)>\s*(.*)',row)
        if m and m[1] in PAGES:
            # Conservative. Drop entire fields with residual markup, unclear letters or commas.
            body=m[3].split('#')[0].split('-')[0]
            out[m[1]].extend(w for w in body.split('.') if re.fullmatch('[A-Z0-9]+',w))
    return out


def it_words(t='cur',pages=None):
    trans={'cur':cur,'EVA':lambda w:w,'group':lambda w:iv.to_units(w,'IT') or '*'}[t]
    return [trans(w) for p in (pages or PAGES) for _,_,ws in input_it()[p] for w in ws]


def figure():
    p=UDHR/'reddy.pdf'
    assert digest_bytes(p)=='842e285c544bffefc1eefa58704cbde6a5e93f0706542dc6a67d374f2c7da599'
    tx=subprocess.check_output(['pdftotext','-layout','-f','2','-l','2',str(p),'-']).decode()
    # Extract only the printed transcription. Do not redistribute the article.
    lines=tx.splitlines()
    i=next(i for i,l in enumerate(lines) if 'BAR ZC9 FCC89' in l)
    j=next(i for i,l in enumerate(lines) if 'OPON OEFOE' in l)
    pos=lines[i].index('BAR ZC9')
    cols=[l[pos:].strip() for l in lines[i:j+1]]
    assert all(re.fullmatch('[A-Z0-9 *]*',l) for l in cols)
    return ' '.join(cols).split()


def alignment(x,y):
    # Minimum edit path at token level. Prefer diagonal, then deletions.
    a=[[0]*(len(y)+1) for _ in range(len(x)+1)]
    for i in range(len(x)+1):
        for j in range(len(y)+1):
            a[i][j]=(max(i,j) if not i*j else min(a[i-1][j-1]+(x[i-1]!=y[j-1]),a[i-1][j]+1,a[i][j-1]+1))
    i,j=len(x),len(y)
    counts=Counter()
    while i or j:
        if i and j and a[i][j]==a[i-1][j-1]+(x[i-1]!=y[j-1]):
            counts['equal' if x[i-1]==y[j-1] else 'replacement']+=1
            i-=1
            j-=1
        elif i and a[i][j]==a[i-1][j]+1:
            counts['extra_in_figure']+=1
            i-=1
        else:
            counts['absent_from_figure']+=1
            j-=1
    return dict(figure_words=len(x),compared_words=len(y),distance=a[-1][-1],**counts)


def main():
    print('page coverage',len(PAGES),len(public()))
    a=it_words()
    fig=figure()
    here=it_words('cur',['f81v'])
    print(profile(a))
    stats={'IT_Currier':profile(a),'IT_EVA':profile(it_words('EVA')),
           'public_strict':profile([w for p in PAGES for w in public().get(p,[])]),
           'printed_f81v':profile(fig),'converted_f81v':profile(here),
           'align_currier':alignment(fig,here),'align_public_strict':alignment(fig,public()['f81v']),
           'unseen_in_print_order':sorted(set(''.join(a))-set(PRINT_ORDER)),
           'absent_from_conversion':sorted(set(PRINT_ORDER)-set(''.join(a))),
           'public_missing':[p for p in PAGES if p not in public()]}
    print(stats['align_currier'],stats['align_public_strict'])
    if len(fig)==len(here):
        stats['mismatch_indices']=[j for j,(u,v) in enumerate(zip(fig,here),1) if u!=v]
        print([(j,u,v) for j,(u,v) in enumerate(zip(fig,here),1) if u!=v][:12])
    h.dump(OUT/'reconstruction.json',stats)
    h.write(OUT/'coverage.csv',[dict(page=p,rows=len(input_it()[p]),
       prose=sum(len(ws) for i,k,ws in input_it()[p] if k=='P0'),public_clear=len(public().get(p,[])),
       **profile(it_words('cur',[p]))) for p in PAGES])
    inv=defaultdict(set)
    for w in it_words('EVA'):
        inv[cur(w)].add(w)
    h.write(OUT/'collisions.csv',[dict(code=w,forms=' '.join(sorted(v))) for w,v in sorted(inv.items()) if len(v)>1])


if __name__=='__main__':
    main()
