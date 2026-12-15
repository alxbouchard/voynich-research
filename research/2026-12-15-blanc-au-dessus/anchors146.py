"""Post-prompt visual aid for sloping lines. Only left anchors, no right endpoints."""
from panels146 import *
def frames(dest):
    regions=read('checkpoints')
    idx={v['loc']:v for v in read('lines')}
    want={loc for r in regions for loc in [r['loc'],idx[r['loc']]['above']]}
    anchors={}
    with zipfile.ZipFile(io.BytesIO(checked(YALE/'allen-glyph-map.zip',MAPSHA))) as z:
        for r in tab(z,'words'):
            if r['locus'] in want and r['word']=='1':
                x,y,X,Y=box(r)
                anchors[r['locus']]=(x-12,(y+Y)//2)
    vals=assemble()[3]
    for r in regions:
        n=r['tag']
        loc=r['loc']
        uid=r['word_id']
        sign=vals[uid][0]
        x=round(float(r['x']))
        y=(int(sign['y0'])+int(sign['y1']))//2
        with Image.open(YALE/(r['oid']+'.jpg')) as img:
            a=img.crop((0,y-237,img.width,y+154)).convert('RGB')
        g=ImageDraw.Draw(a)
        for name,col in [(idx[loc]['above'],'green'),(loc,'blue')]:
            u,v=anchors[name]
            v=v-y+237
            g.polygon([(u-23,v-10),(u-23,v+10),(u,v)],fill=col)
        g.line((x,0,x,24),fill='blue',width=5)
        g.line((x,a.height-26,x,a.height),fill='blue',width=5)
        g.ellipse((x-12,225,x+12,249),outline='blue',width=2)
        a.thumbnail((1500,344))
        a.save(dest/('align'+n[1:]+'.jpg'),quality=94)
if __name__=='__main__':frames(Path(sys.argv[1]))
