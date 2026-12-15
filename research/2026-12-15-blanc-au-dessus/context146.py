"""Full-margin companion prompts. No endpoint or answer is drawn."""
from panels146 import *
def full(dest):
    rows=read('checkpoints')
    for j in range(0,32,8):
        cards=[]
        for r in rows[j:j+8]:
            x,y,w,h=map(int,r['rect'].split(','))
            with Image.open(YALE/(r['oid']+'.jpg')) as orig:
                clip=orig.crop((0,y-24,orig.width,y+h+24)).convert('RGB')
                px=round((x+float(r['cx']))/2)
                py=round((24+float(r['cy']))/2)
                clip=clip.resize((clip.width//2,clip.height//2),Image.Resampling.LANCZOS)
            slot=Image.new('RGB',(clip.width+24,clip.height+24),'white')
            slot.paste(clip,(12,12))
            g=ImageDraw.Draw(slot)
            g.text((0,0),r['tag'],fill='black',font=ImageFont.load_default(size=15))
            g.polygon([(px+6,1),(px+18,1),(px+12,11)],fill='blue')
            g.polygon([(px+6,clip.height+22),(px+18,clip.height+22),(px+12,clip.height+12)],fill='blue')
            g.line([(px+12,12+py+10),(px+12,12+py+17)],fill='blue',width=2)
            cards.append(slot)
        canvas=Image.new('RGB',(max(p.width for p in cards),sum(p.height for p in cards)),'white')
        y=0
        for p in cards:
            canvas.paste(p,(0,y))
            y+=p.height
        canvas.save(dest/f'wide{j//8+1}.png')
if __name__=='__main__':full(Path(sys.argv[1]))
