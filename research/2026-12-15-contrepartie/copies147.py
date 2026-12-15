"""Descriptive dossiers for the rare form only, without any line ends."""
from sites147 import *
from collections import defaultdict
from PIL import Image, ImageDraw
def inventory():
    _,words,boxes=geometry()
    assert set(words)==set(t['word_id'] for t in read('sites'))
    pages={r['page']:r for r in previous('pages')}
    lines={source:{r.loc:r.words for r in corpus.read_ivt(source+'-char')[0]}
           for source in ('ZL','IT')}
    byword=defaultdict(list)
    for uid,w in words.items():byword[w].append(uid)
    def candidate(w):
        return len(re.findall('[ktpf]',w))==1 and re.search('[kt]ech',w)
    rare=[(u,w) for u,w in words.items() if candidate(w)]
    examples={}
    pairs=[]
    for uid,w in rare:
        alt=w.replace('kech','pch').replace('tech','fch')
        found=sorted(byword[alt],key=lambda v:sha('ex147'+v))
        pairs.append(dict(uid=uid,ZL=w,counterform=alt,all_identifiers=' '.join(found),
                          example=found[0] if found else ''))
        if found:examples[found[0]]=alt
    save('matches',pairs)
    patches=[]
    for j,(uid,w) in enumerate(rare+list(examples.items()),1):
        tag=f'r{j:02d}'
        loc=uid.rsplit('.w',1)[0]
        rec=boxes[uid]
        page=pages[rec['page']]
        x,y,X,Y=box(rec)
        a=max(x-106,0)
        b=max(y-38,0)
        c=min(X+106,int(page['width']))
        d=min(Y+38,int(page['height']))
        crop=f'{a},{b},{c-a},{d-b}'
        def string(edition):return '.'.join(val or '?' for val in lines[edition].get(loc,()))
        it=lines['IT'].get(loc,())
        patches.append(dict(tag=tag,uid=uid,kind='rare' if j<=len(rare) else 'comparison',
                            ZL=w,any_IT=int(w in it),at_rank=int(w in it and
                            int(uid.rsplit('.w',1)[1]) in [k for k,v in enumerate(it,1) if v==w]),
                            line_ZL=string('ZL'),line_IT=string('IT'),oid=page['oid'],trust=rec['trust'],
                            crop=crop,left=x-a,right=X-a,url=page['url'].replace('/full/full/','/'+crop+'/full/')))
    save('photographs',patches)
def inspect_rare(dest):
    dest.mkdir(exist_ok=True,parents=True)
    pages={r['oid']:r for r in previous('pages')}
    for r in read('photographs'):
        a,b,w,h=map(int,r['crop'].split(','))
        with Image.open(io.BytesIO(checked(YALE/(r['oid']+'.jpg'),pages[r['oid']]['sha256']))) as im:
            s=im.crop((a,b,a+w,b+h)).convert('RGB')
        z=ImageDraw.Draw(s)
        for x in (int(r['left']),int(r['right'])):
            for y in (0,h-12):z.line((x,y,x,y+11),fill='#005bb4',width=2)
        s.resize((2*w,2*h),Image.Resampling.LANCZOS).save(dest/(r['tag']+'.png'))
if __name__=='__main__':
    inventory()
    inspect_rare(Path(sys.argv[1]))
