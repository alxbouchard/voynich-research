"""Report candidate windows, visible placement checks and post-test diagnostics."""
from match151 import *

def report():
    data=read(R/'full_scores.csv')
    summary=read(R/'retrieval.csv')
    loc=[]
    negative=[]
    for t,r in zip(groups('dev')+groups('held'),summary,strict=True):
        assert t['id']==r['id']
        source=t['source']
        dest=t['target']
        rect=tuple(int(t[k]) for k in ['x','y','w','h'])
        x,y,w,h=rect
        # Valid positions of the MATCHED CROP center (actual discrete code uses stride 2).
        mid=(int(INDEX[source if source.endswith('v') else dest]['width'])+60-x-w/2,
             y+h/2+(-22 if source.endswith('v') else 22))
        opposite=source[:-1]+('r' if source.endswith('v') else 'v')
        row=next((j for j in data if j['id']==r['id'] and j['candidate']==opposite),None)
        p=photo(dest)
        q=photo(source)
        shape=stencil(region(q,rect)).shape
        x0=max(0,int(mid[0])-shape[1]-180)
        x1=min(p.width,int(mid[0])+shape[1]+180)
        y0=max(0,int(mid[1])-shape[0]-154)
        y1=min(p.height,int(mid[1])+shape[0]+154)
        first_x=x0+shape[1]
        last_x=first_x+2*((x1-x0+1)//2-shape[1])
        if dest.endswith('r'):first_x=max(first_x,math.ceil(95+w/2))
        else:last_x=min(last_x,math.floor(p.width-95-w/2))
        first_y=y0+shape[0]
        last_y=first_y+2*((y1-y0+1)//2-shape[0])
        a,b=int(r['x']),int(r['y'])
        assert first_x<=a<=last_x and first_y<=b<=last_y
        for c in t['centres'].split('|'):
            if not c:continue
            u,v=map(int,c.split())
            assert first_x<=u<=last_x and first_y<=v<=last_y
        loc.append(dict(id=t['id'],source=source,target=dest,template=url(source,rect),
                    searched=url(dest,(x0,y0,x1-x0,y1-y0)),selected=url(dest,(a-w//2,b-h//2,w,h)),
                    min_x=first_x,max_x=last_x,min_y=first_y,max_y=last_y,marked=t['centres']))
        negative.append(dict(id=r['id'],reversed=opposite,
                         score_reversed=row['score'] if row else '',score_target=r['score'],
                         score_other=r['other_score'],other_face=r['nearest']))
    write('positions',loc)
    write('competing',negative)

if __name__=='__main__':
    report()
