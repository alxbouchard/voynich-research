"""Reconstruct evidence from locally obtained paper transcriptions and apply a frozen reader."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import re
from inventory import (HERE, MONTH, MONTHS, OLD, clean, gather, month, readcsv, require, sha, writecsv)
from measure import ALL, assess, one
from stimuli import card, learner, scene, shuffle, swap_options, swap_subjects, word

WORD = re.compile(r"[^\W_]+(?:[’'][^\W_]+)*")
FIELD = re.compile(r'^Flowering (?:period|[Ss]eason)[ ,.:\-]+('+'|'.join(MONTHS)+r')\b')
EXPLICIT = re.compile(r"(?i:\b(?:bloom|blossom|flower)(?:ing|s|ed)?\b[ :–.,\-]{0,5}(?:(?:time|period|season|begins?|appear(?:s)?)\b[\s:.,\-]{0,6})?(?:(?:in|during|from|about|early in|late in)\s+)?)("+'|'.join(MONTHS)+r')\b')


def marked(text, intervals, options, old=False):
    require(options[0]<options[1], 'date set')
    entities=[(lo,hi,kind) for kind,spans in enumerate(intervals) for lo,hi in spans]
    for h in (OLD if old else MONTH).finditer(text):
        if month(h[0]) in options:
            entities.append((h.start(),h.end(),2+options.index(month(h[0]))))
    tokens=[]
    last=0
    for a,b,mark in sorted(entities):
        require(last<=a<b<=len(text),'bad or overlapping spans')
        require(text[a:b].strip() and not text[a:b].isspace(),'empty entity')
        tokens.extend(word(w) for w in WORD.findall(text[last:a]))
        tokens.append(mark)
        last=b
    tokens.extend(word(w) for w in WORD.findall(text[last:]))
    require(set(range(4))<=set(tokens),'absent option')
    return tuple(tokens)


def intervals(source):
    raw = [tuple(map(int,w.split('-'))) for w in source.split('|')]
    # A name embedded in the longer alias for the very same subject is one mention (case 192).
    return tuple((a,b) for a,b in raw if not any(
        (c,d)!=(a,b) and c<=a and b<=d for c,d in raw))


def months(row):
    first,second=(int(row[k]) for k in ('month0','month1'))
    require(first!=second,'month equality')
    return tuple(sorted((first,second))),int(second<first)


def natural(anchors, candidates):
    for row in anchors:
        rec=candidates[int(row['case'])-1]
        s=rec['text']
        which=[intervals(row['s0']),intervals(row['s1'])]
        opts,y=months(row)
        yield ('natural',row['book'],row['case'],row['tag'],row['line'],marked(s,which,opts),y)


def joined(joins,files,screened):
    used=defaultdict(set)
    labels=defaultdict(set)
    for row in joins:
        opts,y=months(row)
        kind,book,idx=row['kind'],row['book'],row['pair']
        lines=files[book]
        parts=[]
        spans=[]
        require(int(row['last0'])<int(row['line1']),'source order')
        for k in ('0','1'):
            a,z,u,v,m=(int(row[key+k]) for key in ('line','last','start','end','month'))
            for i in range(a,z+1):
                require(i not in used[book] and (book,i) not in screened,'reused text')
                used[book].add(i)
            body=clean(' '.join(lines[a-1:z]))
            require(0<=u<v<=len(body),'span')
            if kind=='field':
                match=FIELD.match(lines[z-1])
                require(match and month(match[1])==m,'wrong field ' + idx)
            else:
                hits=EXPLICIT.findall(body)
                require(len(hits)==1 and month(hits[0])==m,'wrong prose date ' + idx)
            label=body[u:v].casefold()
            require(label not in labels[book],'repeated source name')
            labels[book].add(label)
            p=len(parts[0])+1 if parts else 0
            spans.append(((u+p,v+p),))
            parts.append(body)
        ref=row['line0']+'+'+row['line1']
        yield kind,book,idx,'paired',ref,marked(' '.join(parts),spans,opts),y


def cross(times,files):
    n='69425'
    lines=files[n]
    for row in readcsv(HERE/'controls/cross.csv'):
        a,b,t=map(int,(row['s0'],row['s1'],row['line']))
        require(0<a<b<t and all('_' in lines[j-1] for j in [a,b]),'header positions')
        record=next(r for r in times if r['line']==str(t))
        opts,y=months(row)
        s=clean(' '.join(lines[t-1:int(record['end'])]))
        require(sha(s.encode())==record['sha256'],'time text')
        # Supply the two indicated headings in their true order with no ordinal or names in the model.
        yield ('cross',n,str(t),row['scope'],str(t),marked('A B '+s,(((0,1),),((2,3),)),opts,True),y)


def control_input(folder):
    candidates,files,times=gather(folder)
    screened={(r['book'],r['line']) for r in candidates}
    rows=list(natural(readcsv(HERE/'controls/anchors.csv'),candidates))
    rows.extend(joined(readcsv(HERE/'controls/joins.csv'),files,screened))
    rows.extend(cross(times,files))
    require(Counter(r[0] for r in rows)==dict(natural=35,field=80,joined=27,cross=15),'printed dimensions')
    return rows


def encoded(y):
    return 'NA' if y<0 else str(y)


def grade(rows,reader):
    options,order,rng=Random(14210000),Random(14210001),Random(14210002)
    scored=[]
    for tier,book,key,tag,line,x,y in rows:
        subj=order.getrandbits(1)
        opt=options.getrandbits(1)
        if subj:
            x=swap_subjects(x)
        if opt:
            x=swap_options(x)
        target=y^subj^opt
        mode,answers=one(reader,x,shuffle(x,rng))
        for variant in (swap_options(x),swap_subjects(x)):
            require(reader.predict(variant)[0]==(-1 if answers[0]<0 else 1-answers[0]),'choice leak')
        scored.append(dict(tier=tier,book=book,case=key,line=line,tag=tag,
                           tokens=len(x),anchors=sum(w<4 for w in x),mode=mode,
                           truth=target,subject_flip=subj,option_flip=opt,
                           **{k:encoded(a) for k,a in zip(ALL,answers)}))
    return scored


def summarize(scored):
    blocks=defaultdict(list)
    for r in scored:
        for b in ('all',r['book']):
            blocks[(r['tier'],b)].append(r)
    output=[]
    for (tier,b),group in sorted(blocks.items(),key=lambda rec:(rec[0][0],rec[0][1]!='all',rec[0][1])):
        scores={k:sum(r[k]==str(r['truth']) for r in group) for k in ALL}
        gains=sum(r['full']==str(r['truth'])!=r['rank'] for r in group)
        losses=sum(r['rank']==str(r['truth'])!=r['full'] for r in group)
        require(gains-losses==scores['full']-scores['rank'],'paired accounting')
        n=len(group)
        output.append(dict(tier=tier,book=b,cases=n,**scores,
                           **{'na_'+k:sum(r[k]=='NA' for r in group) for k in ALL},
                           cue=sum(r['mode']=='cue' for r in group),fallback=sum(r['mode']=='rank' for r in group),
                           won_vs_rank=gains,lost_vs_rank=losses,
                           max_over_shortcuts=n-max([n*.5]+[scores[k] for k in ALL[1:]])))
    return output


def formalized(rows,reader):
    # Pedagogical control. This removes all original prose. The identities recode to the same four
    # slots, so the resulting scores cannot be credited to the original source.
    out=[]
    for k,(tier,book,key,tag,line,x,y) in enumerate(rows):
        for family in ('reference','unfamiliar'):
            rg=Random(14220000+2*k+(family=='unfamiliar'))
            frame=scene(2,family,rg)
            xx=card(family,frame,y,0)
            v=rg.getrandbits(1)
            mode,answers,stable,change,joint=assess(reader,xx,y,v,shuffle(xx[v],rg))
            out.append(dict(tier=tier,book=book,case=key,family=family,correct=int(answers[0]==y),
                            stable=int(stable),flip=int(change),all_four=int(joint)))
    return out


def run(folder,out):
    records=control_input(folder)
    reader=learner()
    scored=grade(records,reader)
    summary=summarize(scored)
    writecsv(out/'printed.csv',scored)
    writecsv(out/'printed_summary.csv',summary)
    writecsv(out/'standardized.csv',formalized(records,reader))
    for row in summary:
        if row['book']=='all':
            print({k:row[k] for k in ('tier','cases','full','rank','cue','won_vs_rank','lost_vs_rank')})
    return summary


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    run(args.source,args.output)
