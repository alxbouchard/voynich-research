"""Map review-panel boxes back to the original JPEG for direct inspection."""
from margins148 import *

def details():
    rows=[]
    src={r['tag']:r for r in read(OUT/'yale.csv')}
    for n,r in enumerate(read(HERE/'windows.csv'),1):
        tag=r['tag']
        v=src[tag]
        x,y,x1,y1=map(int,(r[t] for t in ('x0','y0','x1','y1')))
        w,h=map(int,[v['review_width'],v['review_height']])
        assert 0<=x<x1<=w and 0<=y<y1<=h,tag
        with picture(dict(oid=v['oid'],page=v['page'],width=v['width'],height=v['height'],sha256=v['sha256'])) as im:
            a=im.height*3//4
            L,R=math.floor(x*im.width/w),math.ceil(x1*im.width/w)
            T,D=a+math.floor(y*(im.height-a)/h),a+math.ceil(y1*(im.height-a)/h)
            rect=f'{L},{T},{R-L},{D-T}'
            name=f'd{n:02d}'
            im.crop((L,T,R,D)).save(P/(name+'.png'))
            url=v['source'].replace('/full/full/','/'+rect+'/full/')
            rows.append(dict(id=name,tag=tag,page=v['page'],rect=rect,url=url))
    save('details',rows)
    vv=read(HERE/'versos.csv')
    assert [v['tag'] for v in vv]==list(src)
    required=[v['tag'] for v in vv if int(v['mark']) or v['category']=='à vérifier']
    assert set(required)<=set(v['tag'] for v in rows)
    print(len(rows),len(set(v['tag'] for v in rows)),len(set(v['page'].split('v')[0].split('+')[-1] for v in src.values() if 'v' in v['page'])))
if __name__=='__main__':details()
