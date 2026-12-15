"""A fixed bottom quarter and a native image lookup. No annotation from neighbors."""
from images148 import *

def cases():
    assert digest(SRC.read_bytes())=='eeb16b8bf0b1edeab018469abb98310292208702e0a2a5e12e985facf0cf39f5'
    return [v for v in read(SRC) if 'v' in v['page'] or v['page'] in ['f67r','f103r']]

def picture(v):
    name=v['oid']+'.jpg'
    path=Y/name if (Y/name).is_file() else B/name
    b=path.read_bytes()
    assert digest(b)==v['sha256'],v['page']
    panel=Image.open(io.BytesIO(b))
    assert (panel.width,panel.height)==(int(v['width']),int(v['height']))
    return panel

def score():
    answers=read(HERE/'answers.csv')
    deck=read(OUT/'openings.csv')
    assert len(answers)==2 and len(deck)==16
    marks=[]
    for r in answers:
        page=int(r['scan'])
        i,=[int(v['scan']) for v in deck if v['probe']==r['scan'] and v['tag']==r['choice']]
        assert [int(v['scan']) for v in deck if v['probe']==r['scan']]==choices(page)
        marks.append(dict(verso=page,choice=r['choice'],selected=i,successor=page+1,correct=int(i==page+1)))
    save('transfer',marks)
    assert sum(v['correct'] for v in marks)>=1
def panels():
    score()
    rows=[]
    for j,r in enumerate(cases(),1):
        with picture(r) as im:
            w,h=im.size
            a=(h*3)//4
            rect=f'0,{a},{w},{h-a}'
            url=r['url'].replace('/full/full/','/'+rect+'/full/')
            band=im.crop((0,a,w,h)).convert('RGB')
            band.thumbnail((2440,345),Image.Resampling.LANCZOS)
            tag=f'y{j:03d}'
            band.save(P/(tag+'.png'))
            rows.append(dict(tag=tag,page=r['page'],oid=r['oid'],width=w,height=h,
                             rect=rect,url=url,source=r['url'],sha256=r['sha256'],
                             review_width=band.width,review_height=band.height))
    assert len(rows)==len({r['oid'] for r in rows})==111
    assert len({r['page'].split('v')[0].split('+')[-1] for r in rows if 'v' in r['page']})==102
    save('yale',rows)

if __name__=='__main__':panels()
