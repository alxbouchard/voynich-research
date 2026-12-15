"""Conservative expansion of attested abbreviation signs; no language model."""
from collections import Counter,defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import unicodedata as ud

SPECIAL={'&','⁊','\uf1ac'}
FOLD=str.maketrans({'v':'u','j':'i','ſ':'s','æ':'ae','œ':'oe'})


def normalized(text):
    return ud.normalize('NFD',text.lower().translate(FOLD))


def tokens(text,target=False):
    text=normalized(text);out=[];buf=[]
    for c in text:
        cat=ud.category(c)
        if cat[0] in 'LM' or c in SPECIAL:
            if not(target and cat[0]=='M'):buf.append(c)
        elif buf:out.append(''.join(buf));buf=[]
    if buf:out.append(''.join(buf))
    return out


def units(word):
    out=[]
    for c in word:
        if ud.category(c)[0]=='M' and out:out[-1]+=c
        else:out.append(c)
    return out


def regular(unit):return len(unit)==1 and 'a'<=unit<='z'
def marked(word):return any(not regular(u) for u in units(word))


def visible(unit):
    out=''
    for c in unit:
        name=ud.name(c,'')
        if regular(c):out+=c
        elif name.startswith('COMBINING LATIN SMALL LETTER '):
            v=name.removeprefix('COMBINING LATIN SMALL LETTER ').lower().translate(FOLD)
            if len(v)==1 and regular(v):out+=v
        elif name.startswith('LATIN SMALL LETTER ') and ' WITH ' in name:
            v=name.split('LATIN SMALL LETTER ',1)[1].split(' WITH ',1)[0].lower().translate(FOLD)
            if len(v)==1 and regular(v):out+=v
    return out


def subsequence(s,t):
    it=iter(t)
    return all(any(c==x for x in it) for c in s)


def anchored_pairs(source,target):
    """Only equal blocks and short replacements bounded by exact token anchors.

    This is an inferred word alignment, not an independently annotated alignment.
    """
    a=tokens(source);b=tokens(target,True);out=[];ops=SequenceMatcher(None,a,b,autojunk=False).get_opcodes()
    for n,(tag,i,j,k,l) in enumerate(ops):
        if tag=='equal':
            out.extend((x,y,a[x],b[y],'equal') for x,y in zip(range(i,j),range(k,l)))
        elif tag=='replace' and j-i==l-k and 1<=j-i<=3 and n>0 and n+1<len(ops):
            if ops[n-1][0]=='equal' and ops[n+1][0]=='equal':
                out.extend((x,y,a[x],b[y],'anchored') for x,y in zip(range(i,j),range(k,l)))
    return a,b,out


def assignments(source,target,cap=128):
    """All segmentations with fixed ordinary letters and <=8 outputs per sign."""
    uu=units(source)
    if not target or not all('a'<=c<='z' for c in target):return []
    @lru_cache(None)
    def visit(i,j):
        if i==len(uu):return [()] if j==len(target) else []
        u=uu[i];out=[]
        if regular(u):
            if target[j:j+1]==u:return [((u,u),)+rest for rest in visit(i+1,j+1)]
            return []
        for end in range(j,min(len(target),j+8)+1):
            if not subsequence(visible(u),target[j:end]):continue
            for rest in visit(i+1,end):
                out.append(((u,target[j:end]),)+rest)
                if len(out)>cap:raise OverflowError
        return out
    try:return visit(0,0)
    except OverflowError:return None


def fit(rows):
    assert all(r['split']=='train' for r in rows)
    support=defaultdict(lambda:defaultdict(set));counts=defaultdict(Counter)
    dictionary=defaultdict(lambda:defaultdict(set));evidence=[];alignment=[]
    for r in rows:
        aa,bb,pairs=anchored_pairs(r['source'],r['target'])
        alignment.append({'id':r['id'],'source_tokens':len(aa),'target_tokens':len(bb),'aligned_tokens':len(pairs)})
        for i,j,a,b,kind in pairs:
            if not marked(a) or not all('a'<=c<='z' for c in b):continue
            paths=assignments(a,b)
            if paths:dictionary[a][b].add(r['group'])
            if paths is None or len(paths)!=1:continue
            changes=[(u,v) for u,v in paths[0] if not regular(u)]
            if not changes:continue
            for u,v in changes:support[u][v].add(r['group']);counts[u][v]+=1
            evidence.append({'id':r['id'],'group':r['group'],'source_index':i,'target_index':j,
                             'source':a,'target':b,'rules':changes,'alignment':kind})
    rule={u:{v:{'groups':sorted(gs),'count':counts[u][v]} for v,gs in sorted(values.items())} for u,values in sorted(support.items())}
    words={a:{b:sorted(gs) for b,gs in sorted(values.items())} for a,values in sorted(dictionary.items())}
    return {'rules':rule,'words':words,'fit_records':len(rows),'fit_groups':len({r['group'] for r in rows})},evidence,alignment


def expand(word,model,cap=4096):
    if not marked(word):return {'status':'unchanged','candidates':[word],'accepted':word,'reason':'ordinary_letters'}
    partial={''};missing=[]
    for u in units(word):
        if regular(u):vv=[u]
        elif u in model['rules']:
            vv=[v for v,info in model['rules'][u].items() if len(info['groups'])>=2]
            if not vv:missing.append(u);break
        else:missing.append(u);break
        partial={pre+v for pre in partial for v in vv}
        if len(partial)>cap:return {'status':'overflow','candidates':[],'accepted':None,'reason':'too_many_alternatives'}
    # Retain whole-word evidence even if the compositional explanation is incomplete.
    attested={v:groups for v,groups in model['words'].get(word,{}).items() if len(groups)>=2}
    if missing:
        return {'status':'unmapped','candidates':sorted(attested),'accepted':None,'reason':'unmapped_sign','missing':missing}
    partial.update(attested);partial.discard('')
    candidates=sorted(partial)
    accepted=candidates[0] if len(candidates)==1 else None
    return {'status':'expanded' if accepted else 'abstain','candidates':candidates,'accepted':accepted,
            'reason':'unique_supported_expansion' if accepted else 'ambiguous_or_weak_support'}
