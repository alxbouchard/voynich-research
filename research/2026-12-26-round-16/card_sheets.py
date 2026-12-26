"""Only the five known PNGs from a pinned archive. No remote extraction."""
import io, zipfile, sys, hashlib, random, math, json
from pathlib import Path
from PIL import Image, ImageDraw
HASH="15f77a08517681534d43fc9f27c4815a780a45cbc282ec7b33d3dcf47610b881"

def shuffle():
    ids=list(range(1,52))
    random.Random(16122666).shuffle(ids)
    return ids

def generate():
    rng=random.Random(162660)
    frames=[];ref=[]
    for j in range(8):
        x,y=rng.randint(12,58),rng.randint(45,168)
        a,b=rng.randint(81,127),rng.randint(45,154)
        m,n=rng.randint(141,184),rng.randint(30,142)
        im=Image.new('RGB',(200,200),'#eadbbf')
        d=ImageDraw.Draw(im)
        d.ellipse((x-6,y-6,x+6,y+6),fill='#331811')
        if j!=6:
            d.line((x,y,a,b),fill='#45281a',width=2)
            d.ellipse((a-4,b-4,a+4,b+4),fill='#532c21')
            if j in (0,3,5):
                for u,v in [(.07,.38),(.59,.90)]:
                    d.line((a+u*(m-a),b+u*(n-b),a+v*(m-a),b+v*(n-b)),fill='#533f29')
            elif j!=7:d.line((a,b,m,n),fill='#573422')
        if j!=7:
            for i in range(8):
                t=math.pi*i/4
                d.line((m,n,m+10*math.cos(t),n+10*math.sin(t)),fill='#733c28',width=1)
        ref.append([[x,y],[a,b] if j!=6 else None,[m,n] if j!=7 else None,j in (0,3,5)])
        frames.append(im)
    return frames,ref

def page(cards,start):
    out=Image.new('RGB',(1080,360*math.ceil(len(cards)/3)),'#fffaf2')
    d=ImageDraw.Draw(out)
    for j,im in enumerate(cards):
        a,b=360*(j%3)+30,360*(j//3)+30
        out.paste(im.resize((300,300),Image.Resampling.BILINEAR),(a,b))
        d.text((a-26,b-26),'Q'+str(start+j),fill='#892918')
        for k in range(0,201,10):
            v=round(1.5*k)
            long=k%20==0
            for axis in [0,1]:
                for base,sign in [(0,-1),(300,1)]:
                    offset=base+sign*(5 if long else 2)
                    c,d0,e,f=(v,base,v,offset) if axis else (base,v,offset,v)
                    d.line((a+c,b+d0,a+e,b+f),fill='#516068')
                    if long and base==0:
                        u,vv=(a+v-6,b-17) if axis else (a-24,b+v-5)
                        d.text((u,vv),str(k),fill='#254258')
    return out

def fromkit(source):
    data=Path(source).read_bytes()
    if hashlib.sha256(data).hexdigest()!=HASH:raise ValueError('kit hash')
    frames=[]
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if len(z.infolist())!=7:raise ValueError('inventory')
        for k in range(1,6):
            q='blind%d.png'%k
            if z.getinfo(q).file_size>1024**2:raise ValueError(q)
            im=Image.open(io.BytesIO(z.read(q)))
            assert im.size==(840,648) and im.format=='PNG'
            im=im.convert('RGB')
            for i in range(3 if k==5 else 12):
                x,y=(i%4)*210,(i//4)*216+16
                frames.append(im.crop((x,y,x+200,y+200)))
    return [frames[k-1] for k in shuffle()]

def controls():
    a=generate()[1]
    estimates=json.loads((Path(__file__).parent/'card_control.json').read_text())
    good=badgap=fake=0
    for true,test in zip(a,estimates,strict=True):
        ok=True
        for x,y in zip(true[:3],test[:3]):
            if x is None:fake+=int(y is not None)
            if (x is None)!=(y is None) or (x and y and math.dist(x,y)>5):ok=False
        if true[3] and not test[3]:badgap+=1
        good+=int(ok)
    return dict(good=good,badgap=badgap,invented=fake,gate=good>=7 and badgap==0 and fake==0)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='check':print(controls())
    if mode=='demo':page(generate()[0],1).save(sys.argv[2])
    if mode=='cards':
        assert controls()['gate']
        frames=fromkit(sys.argv[2])
        for j in range(0,51,9):page(frames[j:j+9],j+1).save(Path(sys.argv[3])/('Q%d.png'%(j+1)))
