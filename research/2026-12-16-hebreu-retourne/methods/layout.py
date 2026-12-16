"""Order across column boundaries. All widths are in the native image coordinate frame."""
from terminal import *
import gzip
from statistics import median
PILOT={2,3,27,88}
def vote(upper,lower):
    assert min(upper,lower)>0
    # Avoid rounding exact 15% differences into ties.
    delta=lower-upper
    return (1 if delta>0 else -1) if 100*abs(delta)>=15*max(upper,lower) else 0
def tally(vs):
    v=Counter(vs);n=sum(v.values())
    return dict(n=n,down=v[1],up=v[-1],abstain=v[0],down_rate=v[1]/n if n else None)
def baseline(line):
    xy=[(int(x),int(y)) for x,y in re.findall(r'(\d+),(\d+)',line.find('{*}Baseline').get('points'))]
    X,Y=zip(*xy)
    raw=(line.findtext('{*}TextEquiv/{*}Unicode') or '').strip()
    return (median(Y),max(X)-min(X),bool(raw.startswith('פרק ') and len(raw)<=26),line.get('id'))
def he_control():
    f=inp/'vienna.zip'
    assert sha(f.read_bytes())=='b626fd573ca456bb94b0f951563b249e7a84b6f352610c3fcb690281f9545f9f'
    rows=[];stats={}
    with zipfile.ZipFile(f) as z:
        for name in sorted(i for i in z.namelist() if '/page/' in i and i.endswith('.xml')):
            page=int(Path(name).name[:4])
            split='training' if page<440 else 'evaluation'
            for reg in ET.fromstring(z.read(name)).findall('.//{*}TextRegion'):
                if 'Column_' not in reg.get('custom',''):continue
                ls=sorted(baseline(l) for l in reg.findall('{*}TextLine'))
                def score(group,j,k):
                    a,b=ls[j],ls[k];u,d=a[1],b[1]
                    side=vote(u,d)
                    assert vote(d,u)==-side
                    rows.append(dict(split=split,page=page,column=reg.get('id'),pair=group,
                          upper=a[3],lower=b[3],u=u,d=d,delta=(d-u)/max(u,d),vote=side))
                for i,l in enumerate(ls):
                    if 0<i<len(ls)-1 and l[2]:
                        score('heading',i-1,i+1)
                        if i>=2:score('before',i-2,i-1)
                        if i+2<len(ls):score('after',i+1,i+2)
                    if i and not l[2] and not ls[i-1][2]:score('ordinary',i-1,i)
    for subset in ['training','evaluation']:
        stats[subset]={key:tally(x['vote'] for x in rows if x['split']==subset and x['pair']==key)
                       for key in ['heading','ordinary','before','after']}
    e=stats['evaluation'];h=e['heading'];n=h['up']+h['down']
    stats['pass_control']=bool(h['n']>=10 and n>=8 and h['down']/n>=.75 and h['down_rate']-e['ordinary']['down_rate']>=.25)
    table('L_hebrew',[v for v in rows if v['pair']!='ordinary'])
    save('L_gate',stats);print(json.dumps(stats,indent=1))
def sign(n):return (n>0)-(n<0)
def span(loc,raw,boxes):
    s=re.sub(r'<![^>]*>|<@H=.>|<[%$]>|!', '', raw).strip()
    if re.search('<[~-]>',s):return None,'interrupted'
    s=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',s.replace(',',''))
    items=s.split('.')
    if len(boxes)<2 or len(items)<2:return None,'few'
    if min(boxes)!=1 or max(boxes)!=len(items):return None,'end_missing'
    if any(not re.fullmatch('[a-z]+',items[i-1]) or items[i-1]!=boxes[i]['eva'] for i in (1,len(items))):
        return None,'end_unclear'
    ink=[boxes[k]['ink'] for k in sorted(boxes)]
    x=[a+c for a,b,c,d in ink]
    if any(y<=z for z,y in zip(x,x[1:])):return None,'order'
    if min(t[0] for t in ink)!=ink[0][0] or max(t[2] for t in ink)!=ink[-1][2]:return None,'not_outer'
    return (ink[0][0],ink[-1][2]),'ok'
def direction_leaves(records):
    score=Counter()
    for x in records:score[x['folio']]+=x['vote']
    t=tally(map(sign,score.values()));nn=t['up']+t['down']
    t['decided']=nn
    t['direction']=sign(t['down']-t['up'])
    t['agreement']=max(t['down'],t['up'])/nn if nn else None
    return t
def apply_ms():
    assert json.loads((out/'L_gate.json').read_text())['pass_control']
    data=read_eva('ZL3b-n.txt')
    source=(repo/'voynich_20261028/data/ZL3b-n.txt').read_text()
    md={k:dict(re.findall(r'\$(.)=(.)',z)) for k,z in re.findall(r'^<(f\w+)>\s+<!(.*?)>',source,flags=re.M)}
    reg=repo/'research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz'
    p,r=json.load(gzip.open(reg,'rt'))
    box=defaultdict(dict)
    for k,v in r.items():
        if v.get('ink'):
            loc,ordinal=k.rsplit('.w',1)
            box[loc][int(ordinal)]=v
    faces=defaultdict(list)
    for loc,info in data.items():
        if md[info['face']]['I'] in ('P','B','H'):faces[info['face']].append(loc)
    face_log=[];pairs=[];steps=Counter();coord=[]
    for face,locs in faces.items():
        leaf=data[locs[0]]['folio']
        row=dict(folio=leaf,page=face,section=md[face]['I'],hand=md[face].get('H','?'),pilot=int(leaf in PILOT))
        FR=dict(**row,rows=len(locs),image='',pitch='',missing=sum(not bool(box[k]) for k in locs),status='few')
        face_log.append(FR)
        ids={v['image'] for l in locs for v in box[l].values()}
        if len(ids)!=1:FR['status']='no_single_image';continue
        im=next(iter(ids));oid=p[im]['url'].split('/iiif/2/')[1].split('/')[0]
        FR['image']=oid
        y=[median((q['ink'][1]+q['ink'][3])/2 for q in box[k].values()) if box[k] else None for k in locs]
        valid=[f for f in y if f is not None]
        if any(b<=a for a,b in zip(valid,valid[1:])):
            FR['status']='inverted_boxes';continue
        window=[b-a for a,b in zip(y,y[1:]) if None not in (a,b) and 32<=b-a<=115]
        if len(window)<3:continue
        pitch=median(window)
        FR.update(pitch=pitch,status='inspected')
        for j in range(1,len(locs)-2):
            start,end=locs[j:j+2];v0,v1,v2,v3=y[j-1:j+3]
            rec=dict(**row,oid=oid,above=start,below=end,pitch=pitch,y1=v1,y2=v2,gap_ratio='',status='missing',
                     x1a='',x1b='',x2a='',x2b='',delta='',right_change='',vote='')
            pairs.append(rec)
            if None in (v0,v1,v2,v3):continue
            rec['gap_ratio']=(v2-v1)/pitch
            if rec['gap_ratio']<1.8:rec['status']='small_gap';continue
            if not all(.55<=k/pitch<=1.55 for k in (v1-v0,v3-v2)):rec['status']='side_gap';continue
            ab,ex=span(start,data[start]['original'],box[start])
            cd,ey=span(end,data[end]['original'],box[end])
            if ex!='ok' or ey!='ok':
                rec['status']=','.join(sorted({ex,ey}-{'ok'}));continue
            a,b=ab;c,d=cd
            rec.update(x1a=a,x1b=b,x2a=c,x2b=d)
            if abs(a-c)>150:rec['status']='different_start';continue
            u=b-a;l=d-c
            side=vote(u,l)
            assert side==-vote(l,u)
            rec.update(status='kept',vote=side,delta=(l-u)/max(u,l),right_change=d-b)
    table('L_faces',face_log);table('L_windows',pairs)
    clean=[r for r in pairs if r['status']=='kept']
    pilot=[r for r in clean if r['pilot']]
    main=[r for r in clean if not r['pilot']]
    by={k:{s:direction_leaves(v for v in main if v[k]==s) for s in sorted(set(v[k] for v in main))} for k in ('section','hand')}
    result=direction_leaves(main)
    passing=result['decided']>=12 and result['agreement']>=.8 and all(v['direction']==result['direction'] for z in by.values() for v in z.values() if v['decided']>=5)
    inform=[r for r in main if r['vote']]
    stats=dict(face_log=Counter(q['status'] for q in face_log),pairs=Counter(q['status'] for q in pairs),
       main_gaps=tally(y['vote'] for y in main),primary_folios=result,pilot_gaps=tally(y['vote'] for y in pilot),
       strata=by,agreement_right_edge=sum(sign(v['right_change'])==v['vote'] for v in inform),
       direction_if_supported=result['direction'] if passing else 0)
    save('L_result',stats);print(json.dumps(stats,indent=1))
if __name__=='__main__':
    if sys.argv[1]=='control':he_control()
    elif sys.argv[1]=='evaluate':apply_ms()
    else:raise ValueError('control or evaluate')
