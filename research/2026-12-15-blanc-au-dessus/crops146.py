"""Inspection windows for the tall cases and four complete lines."""
from panels146 import *

def overview(dest):
    samples=read('observations')
    bad=[d for d in samples if int(d['height'])>109]
    pages={r['page']:r for r in read('pages')}
    lineidx={r['loc']:r for r in read('lines')}
    _,_,_,letters,_,_=assemble()
    data=[]
    plate=Image.new('RGB',(4*355,4*331),'#f8f5ed')
    for j,r in enumerate(bad):
        uid=r['word_id']
        glyph=letters[uid][0]
        page=pages[r['page']]
        x,y,X,Y=(int(glyph[m]) for m in ['x0','y0','x1','y1'])
        mid=(x+X)//2
        a,b=mid-160,(y+Y)//2-146
        rect=f'{a},{b},320,292'
        url=page['url'].replace('/full/full/','/'+rect+'/full/')
        data.append(dict(word_id=uid,rect=rect,y0=y,y1=Y,x0=x,x1=X,url=url))
        with Image.open(YALE/(page['oid']+'.jpg')) as img:cut=img.crop((a,b,a+320,b+292)).convert('RGB')
        g=ImageDraw.Draw(cut)
        g.rectangle((x-a-2,y-b-2,X-a+1,Y-b+1),outline='#0069ee',width=1)
        u,v=(j%4)*355+14,(j//4)*331
        plate.paste(cut,(u,v+29))
        ImageDraw.Draw(plate).text((u,v+5),f"{uid}   {r['glyph']}  {Y-y} px",fill='black',font=ImageFont.load_default(size=17))
    plate.save(dest/'extremes.jpg',quality=96)
    for loc in ['f104r.36','f107r.4','f111r.48','f103r.16']:
        r=lineidx[loc]
        page=pages[r['page']]
        with Image.open(YALE/(page['oid']+'.jpg')) as img:
            y=int(float(r['this_y']))-206
            h=360
            img=img.crop((0,y,img.width,y+h))
            rect=f'0,{y},{img.width},{h}'
            url=page['url'].replace('/full/full/','/'+rect+'/full/')
            data.append(dict(word_id=loc,rect=rect,y0='',y1='',x0='',x1='',url=url))
            img.thumbnail((1960,320))
            img.save(dest/(loc+'.jpg'),quality=95)
    save('inspection',data)

if __name__=='__main__':overview(Path(sys.argv[1]))
