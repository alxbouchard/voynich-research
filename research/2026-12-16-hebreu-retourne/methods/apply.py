"""One prespecified application of the frozen line recognizer. OCR strings are NOT readings."""
from validate import *
import terminal as t
import csv,gzip
from collections import Counter,defaultdict
def patchboxes(gray,boxes):
    h,w=gray.shape
    x0,y0=max(0,min(a for a,b,c,d in boxes)-4),max(0,min(b for a,b,c,d in boxes)-4)
    x1,y1=min(w,max(c for a,b,c,d in boxes)+5),min(h,max(d for a,b,c,d in boxes)+5)
    p=gray[y0:y1,x0:x1]
    mask=np.zeros_like(p)
    for a,b,c,d in boxes:
        assert 0<=a<c<w and 0<=b<d<h,(a,b,c,d,w,h)
        mask[max(0,b-y0-3):d-y0+4,max(0,a-x0-3):c-x0+4]=255
    return fit(normink(p,mask))
def main():
    seedall()
    gate=json.loads((t.out/'V_checks.json').read_text())
    cfg=json.loads((t.out/'V_frozen.json').read_text())
    assert gate['internal_transfer'] and gate['threshold']==cfg['threshold']
    assert cfg['checkpoint_sha']==sha((work/'reader.pt').read_bytes())
    m=load();cut=cfg['threshold']
    src=Path(os.environ['N1_YALE'])
    reg=t.repo/'research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz'
    p,r=json.load(gzip.open(reg,'rt'))
    pages={x['oid']:x for x in csv.DictReader((t.repo/'sources/yale.csv').read_text().splitlines())}
    def oid(im):return p[im]['url'].split('/iiif/2/')[1].split('/')[0]
    a,b,c=t.confirmed()
    target='f88r.11'
    shared={k:v for k,v in a.items() if k in b and 'shy' in v['words'] and 'shy' in b[k]['words']}
    assert len(shared)==65 and len(c)==858
    tasks=defaultdict(list);ret={};acount=Counter()
    for loc,x in [*c.items(),(target,a[target])]:
        ids=[loc+'.w'+str(i) for i in range(1,len(x['words'])+1)]
        if not all(k in r and r[k].get('ink') and len(r[k]['ink'])==4 for k in ids):ret[loc]='missing_box';continue
        if [r[k]['eva'] for k in ids]!=x['words']:ret[loc]='reading';continue
        if len(set(r[k]['image'] for k in ids))!=1:ret[loc]='pages';continue
        boxes=[r[k]['ink'] for k in ids]
        centres=[u+s for u,v,s,q in boxes]
        if any(v<=u for u,v in zip(centres,centres[1:])):ret[loc]='order';continue
        tasks[oid(r[ids[0]]['image'])].append((x['line'],'anchor_line' if loc==target else 'prose',loc,loc,ids))
    for k,v in r.items():
        loc=k.split('.w')[0]
        if loc not in shared or v['eva']!='shy' or not v.get('ink'):continue
        acount[loc]+=1
        tasks[oid(v['image'])].append((a[loc]['line'],'shy',k,loc,[k]))
    usage=Counter();meta=[];items=[];seen=set()
    for id in sorted(tasks,key=lambda o:int(pages[o]['order'])):
        file=src/(id+'.jpg')
        if not file.exists():file=src/Path(pages[id]['member']).name
        data=file.read_bytes()
        assert sha(data)==pages[id]['sha256']
        im=image(data)
        for _,kind,key,loc,ids in sorted(tasks[id]):
            leaf=a[loc]['folio']
            assert all(p[r[k]['image']]['sha256']==pages[id]['sha256'] for k in ids)
            boxes=[r[k]['ink'] for k in ids]
            if kind=='prose' and usage[leaf]>=12:ret[loc]='cap';continue
            pix=patchboxes(im,boxes)
            if pix is None:ret[key]='preprocessing';continue
            if kind=='prose':usage[leaf]+=1
            ret[key]='included'
            seen.add(id)
            items.append(('MS408',id,key,'',pix))
            meta.append(dict(kind=kind,id=key,folio=leaf,oid=id,width=pix.shape[1],words=len(ids),
                trust='|'.join(r[k]['trust'] for k in ids),ink=json.dumps(boxes,separators=(',',':'))))
    assert any(e['kind']=='anchor_line' for e in meta)
    assert any(e['id']==target+'.w6' for e in meta)
    print('widths and masks prepared',len(meta),len(seen),flush=True)
    scores=scan(m,items)
    for x,(first,second,c0,c180) in zip(meta,scores):
        word=x['kind']=='shy'
        rated=not word and x['width']>=125
        x.update(unverified_output0=first,unverified_output180=second,
            confidence0=c0 if not word else '',confidence180=c180 if not word else '',
            eligible_line=int(rated),accept0=int(c0>=cut) if rated else '',accept180=int(c180>=cut) if rated else '',
            anchor0=int(first=='הבט') if word else '',anchor180=int(second=='הבט') if word else '')
    table('V_target',meta)
    table('V_inclusion',[dict(locus=k,decision=ret[k]) for k in c])
    table('V_anchor_coverage',[dict(locus=k,zl=a[k]['words'].count('shy'),it=b[k]['words'].count('shy'),boxes=acount[k]) for k in shared])
    line=next(x for x in meta if x['kind']=='anchor_line')
    anchor=next(x for x in meta if x['id']==target+'.w6')
    words=[x for x in meta if x['kind']=='shy']
    lines=[x for x in meta if x['kind']=='prose' and x['eligible_line']]
    stats=dict(folios=len(set(x['folio'] for x in lines)),eligible=len(lines),
         pass0=sum(x['accept0'] for x in lines),pass180=sum(x['accept180'] for x in lines),
         max0=max(x['confidence0'] for x in lines),max180=max(x['confidence180'] for x in lines),
         median0=float(np.median([x['confidence0'] for x in lines])),median180=float(np.median([x['confidence180'] for x in lines])))
    coverage=dict(zl=sum(v['words'].count('shy') for v in shared.values()),loci=len(shared),
                  localized=len(words),localized_loci=len(set(x['id'].split('.w')[0] for x in words)),
                  folios=len(set(x['folio'] for x in words)),exact0=sum(x['anchor0'] for x in words),exact180=sum(x['anchor180'] for x in words))
    result=dict(register_sha=sha(reg.read_bytes()),n_images=len(seen),threshold=cut,anchor_line=line,anchor=anchor,
         line_sample=stats,selection=Counter(ret[k] for k in c),word_sample=coverage,
         can_test_general_hebrew=False,unknown_script_ocr_is_forced=True)
    save('V_decision',result);print(json.dumps(result,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
