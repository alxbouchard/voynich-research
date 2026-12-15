"""Unlabelled-by-outcome visual prompts. Derivative images stay outside the project."""
from sites146 import *
from PIL import Image,ImageDraw,ImageFont
def panels(dest):
    dest.mkdir(exist_ok=True)
    pages=read('pages')
    for v in pages:checked(YALE/(v['oid']+'.jpg'),v['sha256'])
    rows=read('checkpoints')
    for j in range(0,len(rows),4):
        group=rows[j:j+4]
        clips=[]
        for r in group:
            x,y,w,h=map(int,r['rect'].split(','))
            with Image.open(YALE/(r['oid']+'.jpg')) as orig:
                img=orig.crop((x,y,x+w,y+h)).convert('RGB')
            clips.append(img)
        panel=Image.new('RGB',(738,sum(p.height+39 for p in clips)),'white')
        g=ImageDraw.Draw(panel)
        yy=0
        for r,img in zip(group,clips):
            u=14+int(float(r['cx']))
            v=yy+18+int(float(r['cy']))
            col=(0,91,208)
            panel.paste(img,(14,yy+18))
            g.text((7,yy+2),r['tag'],fill='black',font=ImageFont.load_default(size=16))
            g.polygon([(u-6,yy+4),(u+6,yy+4),(u,yy+16)],fill=col)
            g.polygon([(u-6,yy+img.height+32),(u+6,yy+img.height+32),(u,yy+img.height+19)],fill=col)
            g.polygon([(1,v-6),(13,v),(1,v+6)],fill=col)
            g.polygon([(737,v-6),(725,v),(737,v+6)],fill=col)
            g.line([(u-8,v+23),(u+8,v+23)],fill=col,width=2)
            yy+=img.height+39
        panel.save(dest/f'panel{j//4+1}.png')
if __name__=='__main__':panels(Path(sys.argv[1]))
