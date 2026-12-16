"""Held-out orientation controls. This script never opens a Voynich image."""
from reader import *
from terminal import table,save,summary
import subprocess
def align(a,b):
    d=[list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        r=[i]
        for j,y in enumerate(b,1):
            r.append(min(d[-1][j]+1,r[-1]+1,d[-1][j-1]+int(x!=y)))
        d.append(r)
    i=len(a);j=len(b);pairs=[]
    while i+j:
        if i and j and d[i][j]==d[i-1][j-1]+(a[i-1]!=b[j-1]):
            pairs.append((a[i-1],b[j-1]));i-=1;j-=1
        elif i and d[i][j]==d[i-1][j]+1:pairs.append((a[i-1],''));i-=1
        else:pairs.append(('',b[j-1]));j-=1
    assert ed(a,b)==d[-1][-1]==sum(x!=y for x,y in pairs)
    return pairs
def peaks(logs):
    z=logs.argmax(1);idx=np.nonzero(np.r_[True,z[1:]!=z[:-1],True])[0]
    return [(alphabet[z[a]],float(np.exp(logs[a:b,z[a]].max()))) for a,b in zip(idx,idx[1:]) if z[a]>1]
def conf(logs):
    ps=peaks(logs)
    return sum(q for _,q in ps)/len(ps) if len(ps)>=6 else 0.0
def scan(m,items):
    a=predict(m,items)
    b=predict(m,[(*item[:-1],item[-1][::-1,::-1]) for item in items])
    return [(decode(z),decode(t),conf(z),conf(t)) for z,t in zip(a,b)]
def fullorient(m,items):
    return [(*ii[:4],ii[4].shape[1],*out) for ii,out in zip(items,scan(m,items))]
def metrics(tab,cut):
    n=len(tab)
    return dict(n=n,above=sum(i[-2]>=cut for i in tab),opposite_above=sum(i[-1]>=cut for i in tab),
          either=sum(max(i[-2:])>=cut for i in tab),ties=sum(i[-2]==i[-1] for i in tab),preferred=sum(i[-2]>i[-1] for i in tab),
          median=float(np.median([i[-2] for i in tab])),opposite_median=float(np.median([i[-1] for i in tab])))
def tsv(scope,tab):
    data=[]
    for ms,pg,ln,s,w,a,b,x,y in tab:
        data.append(dict(book=ms,pg=pg,id=ln,width=w,ref_length=len(s),ed0=ed(s,a) if s else '',ed180=ed(s,b) if s else '',
             c0=x,c180=y,exact0=int(a==s) if s else '',exact180=int(b==s) if s else '',
             anchor_ref=s.split().count('הבט'),anchor0=a.split().count('הבט'),anchor180=b.split().count('הבט')))
    table('V_'+scope,data)
def eval_ocr(tab):
    mat=collections.Counter(); total=0;errors=[0,0];exacts=[0,0];occ=[]
    for ms,pg,ln,s,w,a,b,x,y in tab:
        mat.update(align(s,a));total+=len(s)
        for j,r in enumerate((a,b)):
            errors[j]+=ed(s,r);exacts[j]+=int(s==r)
        if 'הבט' in s.split():
            occ.append(dict(page=pg,id=ln,found='הבט' in a.split()))
    by={}
    for c in 'הבט':
        ok=mat[c,c]
        tr=sum(v for (a,b),v in mat.items() if a==c)
        pr=sum(v for (a,b),v in mat.items() if b==c)
        by[c]=dict(reference=tr,recognized=pr,correct=ok,recall=ok/tr if tr else 0,precision=ok/pr if pr else 0)
    return dict(n=len(tab),symbols=total,errors=errors,cer=[i/total for i in errors],exact_lines=exacts,letters=by,natural_anchor=occ)
def exterior(m):
    assert sha((inputs/'genesis.pdf').read_bytes())=='095f9eaf77f2dc71f3ff771033e6355e02b972af08501f850ad1a66043ddc005'
    args=['pdftoppm','-f','14','-l','14','-singlefile','-r','410','-x','274','-y','1095','-W','840','-H','498','-png',str(inputs/'genesis.pdf'),str(work/'len-target')]
    subprocess.run(args,check=True)
    im=image((work/'len-target.png').read_bytes())
    items=[]
    for tag,x,s in [('word',im[182:281,151:333],'הבט'),('row',im[177:283,54:798],'החוצה ויאמר הבט נא'),('three',im[177:283,54:554],'ויאמר הבט נא')]:
        a=fit(normink(x))
        assert a is not None,(tag,x.shape)
        items.append(('Leningrad','14',tag,s,a))
    return [dict(tag=i[2],truth=i[3],greedy_0=p[0],greedy_180=p[1],score_0=p[2],score_180=p[3]) for i,p in zip(items,scan(m,items))]
def run():
    seedall()
    ck=torch.load(work/'reader.pt',map_location='cpu',weights_only=True)
    m=load();print('model',ck['epoch'],ck['cer'],flush=True)
    lines=fullorient(m,list(read('dev')))
    assert abs(eval_ocr(lines)['cer'][0]-ck['cer'])<1e-7
    dev=[r for r in lines if r[4]>=125]
    cut=float(np.quantile([r[-2] for r in dev],.10))
    print('development',cut,len(dev),flush=True)
    save("V_frozen",dict(epoch=ck['epoch'],cer=ck['cer'],checkpoint_sha=sha((work/'reader.pt').read_bytes()),threshold=cut,n=len(dev)))
    tsv('dev',lines)
    # Last 20 pages are opened here, after the model and confidence cut.
    prepare('test')
    hetab=fullorient(m,list(read('test')))
    latab=fullorient(m,list(read('latin')))
    tsv('test',hetab);tsv('latin',latab)
    he=[r for r in hetab if r[4]>=125];la=[r for r in latab if r[4]>=125]
    heb=metrics(he,cut);latin=metrics(la,cut);ocr=eval_ocr(hetab)
    by={book:metrics([i for i in la if i[0]==book],cut) for book in rLatin}
    perpage={pg:metrics([i for i in he if i[1]==pg],cut) for pg in sorted(set(i[1] for i in he))}
    assert len(perpage)==20 and all(v['n']>0 for v in by.values())
    gates=dict(letter_error=ocr['cer'][0]<=.1,orientation=heb['preferred']/heb['n']>=.9,hebrew_acceptance=heb['above']/heb['n']>=.8,
      hebrew_wrong=heb['opposite_above']/heb['n']<=.1,latin_wrong=latin['either']/latin['n']<=.1,
      anchor_letters=all(min(t['precision'],t['recall'])>=.8 and t['reference']>=50 for t in ocr['letters'].values()))
    ext=exterior(m)
    result=dict(internal_transfer=all(gates.values()),gates=gates,threshold=cut,
        dev=metrics(dev,cut),test=heb,hebrew_script=ocr,latin=latin,by_manuscript=by,by_hebrew_page=perpage,
        other_script=ext,independent_anchor_read=ext[0]['truth']==ext[0]['greedy_0'])
    save('V_checks',result)
    print(ocr,heb,latin,gates,ext,flush=True)
    allwords=[w for s in (r[3] for split in ('train','dev','test') for r in read(split)) for w in s.split()]
    save('T_manuscript',summary(allwords,'ט'))
if __name__=='__main__':run()
