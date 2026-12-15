"""Vertical and horizontal resampling of source patches, plus locations for checking."""
from ink146 import *
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def take():
    evidence=assess(read('synthetic_bridges'),True)
    assert all(r['ok'] for r in evidence)
    selected=[{k:a[k] for k in ['loc','x','page','word_id']} for a in read('observations') if a['glyph'] in 'kt']
    bodies=loadsmall(selected)
    out=[]
    for v in read('pages'):
        gray=cv2.imdecode(np.frombuffer(checked(YALE/(v['oid']+'.jpg'),v['sha256']),dtype='uint8'),
                          cv2.IMREAD_GRAYSCALE | cv2.IMREAD_IGNORE_ORIENTATION)
        assert gray.shape==(int(v['height']),int(v['width']))
        for r in selected:
            if v['page']!=r['page']:continue
            q=origin(r,bodies)
            row=dict(word_id=r['word_id'],cx='',base='',slope='',body='',norm='',px='',left='',right='',stretch='',width='')
            out.append(row)
            if q is None:continue
            x,b,s,h=q
            row.update(cx=x,base=f'{b:.5f}',slope=f'{s:.7f}',body=h)
            est=bridge(patch(gray,q))
            if not est:continue
            row.update(norm=f'{est[0]:.7f}',px=f'{est[0]*h/24:.7f}',left=f'{est[1]:.5f}',right=f'{est[2]:.5f}',
                       stretch=ratio(est,bridge(patch(gray,q,vert=1.2))),width=ratio(est,bridge(patch(gray,q,horiz=1.2))))
    assert len(out)==len(selected)==750
    save('crossbar',out)
    evidence+=assess(out)
    save('crossbar_checks',evidence)
    print(evidence[-2:],sum(bool(t['px']) for t in out),'usable')

def montage(dest):
    rows=read('crossbar')
    picks=sorted([r for r in rows if r['px']],key=lambda r:sha('viewbar'+r['word_id']))[:40]
    sheet=Image.new('RGB',(5*213,8*167),'#faf6ee')
    g=ImageDraw.Draw(sheet)
    v={r['page']:r for r in read('pages')}
    proofs=[]
    for j,t in enumerate(picks):
        page=v[t['word_id'].split('.')[0]]
        x,b,s,h,px,l,r=(float(t[k]) for k in ['cx','base','slope','body','px','left','right'])
        u,m=int(x)-99,int(b)-118
        with Image.open(YALE/(page['oid']+'.jpg')) as img:
            a=img.crop((u,m,u+198,m+137)).convert('RGB')
        p=ImageDraw.Draw(a)
        for off in [l-4,r+4]:
            dx=off*h/24
            xx,yy=x+dx-u,b+s*dx-px-m
            p.line((xx,yy,xx+(-10 if off<l else 10),yy),fill='#126dde',width=2)
        p.line((77,int(b)-m,122,int(b)-m),fill='#179863',width=1)
        o=213*(j%5)+4
        z=167*(j//5)
        g.text((o,z+1),f"{j+1}  {t['word_id']}",fill='black',font=ImageFont.load_default(size=15))
        sheet.paste(a,(o,z+22))
        rect=f'{u},{m},198,137'
        proofs.append(dict(id=j+1,word_id=t['word_id'],rect=rect,url=page['url'].replace('/full/full/','/'+rect+'/full/')))
    sheet.save(dest/'crossbar.jpg',quality=95)
    save('ink_examples',proofs)
if __name__=='__main__':
    take()
    if len(sys.argv)==2:montage(Path(sys.argv[1]))
