"""A word-level population independent of any particular tall-letter choice."""
import sys,io,zipfile,csv,hashlib,re
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
PREV=HERE.parent/'2026-12-15-blanc-au-dessus'
for path,digest in [('sites146.py','db96da0e318b1b73eca499e067c555b2e060bca5ce229c2b23f1dd479e23ee91'),
                    ('calibrate146.py','5249158407fea72d01c08f87582df7080da5b9e5d3e61865534679f3e4ef8cf3'),
                    ('resultats/lines.csv','f11162d0071bae35bc9c4fa394d5a06c898e43d420e81a5c6166bd5be1747aca'),
                    ('resultats/pages.csv','68b23a2daaef9059fae17c3ac4979a587ce3d9b73aa971057bca7671ca5187e1')]:
    if hashlib.sha256((PREV/path).read_bytes()).hexdigest()!=digest:raise ValueError(path)
sys.path.insert(0,str(PREV))
from sites146 import checked,read as previous,YALE,MAPSHA,tab,corpus,word,box,side,sha
from calibrate146 import Design,toy

def save(name,rows):
    OUT.mkdir(exist_ok=True)
    rows=list(rows)
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        t=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        t.writeheader()
        t.writerows(rows)
def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))

def geometry():
    index={a.loc:a for a in corpus.read_ivt('ZL-char')[0]}
    lines=previous('lines')
    needed={m[loc] for m in lines for loc in ['loc','above']}
    with zipfile.ZipFile(io.BytesIO(checked(YALE/'allen-glyph-map.zip',MAPSHA))) as z:
        boxes={b['word_id']:b for b in tab(z,'words') if b['locus'] in needed}
    candidates=[]
    words={}
    def reason(t,i,w,record):
        if w is None:return 'unreadable'
        if record is None or word(record)!=w:return 'word_unmatched'
        x,y,X,Y=box(record)
        if x>=X or y>=Y:return 'empty'
        if x<int(t['start'])+80:return 'left'
        return 'ok'
    for t in lines:
        loc=t['loc']
        for i,w in enumerate(index[loc].words[1:],2):
            uid=loc+'.w'+str(i)
            record=boxes.get(uid)
            status=reason(t,i,w,record)
            r=dict(loc=loc,word_id=uid,sheet=t['sheet'],page=t['page'],status=status,x='',trust='')
            if status=='ok':
                r.update(x=box(record)[0],trust=record['trust'])
                words[uid]=w
            candidates.append(r)
    return candidates,words,boxes

def prompts(good,boxes):
    lines={r['loc']:r for r in previous('lines')}
    pages={r['page']:r for r in previous('pages')}
    used=set()
    order=sorted(good,key=lambda a:sha("147"+a['word_id']))
    choices=[]
    for j in range(24):
        a=next(t for t in order if t['loc'] not in used and side(t['x'],int(lines[t['loc']]['end']))==(-1,1)[j%2])
        used.add(a['loc'])
        choices.append(a)
    rows=[]
    for n,item in enumerate(sorted(choices,key=lambda a:sha("image147"+a['word_id'])),1):
        row=lines[item['loc']]
        page=pages[item['page']]
        a,y,_,Y=box(boxes[item['word_id']])
        cy=(y+Y)//2
        start=max(0,cy-255)
        h=min(int(page['height']),cy+125)-start
        rect=f"0,{start},{page['width']},{h}"
        params={}
        for top,loc in [('up',row['above']),('lo',row['loc'])]:
            xx,b,_,d=box(boxes[loc+'.w1'])
            params[top+'_x']=xx
            params[top+'_y']=(b+d)//2
        rows.append(dict(tag=f'g{n:02d}',word_id=item['word_id'],x=a,y=cy,**params,
                  oid=page['oid'],rect=rect,url=page['url'].replace('/full/full/','/'+rect+'/full/')))
    return rows
def inspect(dest):
    from PIL import Image,ImageDraw
    pages={r['oid']:r for r in previous('pages')}
    dest.mkdir(parents=True,exist_ok=True)
    for r in read('checkpoints'):
        path=YALE/(r['oid']+'.jpg')
        ix,start,width,h=map(int,r['rect'].split(','))
        with Image.open(io.BytesIO(checked(path,pages[r['oid']]['sha256']))) as pic:
            cut=pic.crop((ix,start,width,start+h)).convert('RGB')
        g=ImageDraw.Draw(cut)
        for prefix,col in [('up','#007933'),('lo','#0733bf')]:
            x=int(r[prefix+'_x'])-9
            y=int(r[prefix+'_y'])-start
            g.polygon([(x-25,y-11),(x-25,y+11),(x,y)],fill=col)
        x=int(r['x'])
        y=int(r['y'])-start
        for u,v in [(0,25),(h-25,h)]:g.line((x,u,x,v),width=5,fill='#0644d7')
        g.line((x-6,y-15,x-6,y+15),width=3,fill='#0644d7')
        g.line((x-6,y,x+2,y),width=3,fill='#0644d7')
        cut.thumbnail((1360,290))
        cut.save(dest/(r['tag']+'.jpg'),quality=94)
def prepare():
    rows,_,boxes=geometry()
    save('flow',rows)
    print(Counter(t['status'] for t in rows))
    kept=[r for r in rows if r['status']=='ok']
    print('N lines',len(set(t['loc'] for t in kept)),'provenance',Counter(t['trust'] for t in kept))
    save('sites',kept)
    save('checkpoints',prompts(kept,boxes))
if __name__=='__main__':
    prepare()
    inspect(Path(sys.argv[1]))
