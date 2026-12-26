"""Inventory of available images with illustrated passages and a common paragraph opening."""
from inputs import *
import io,zipfile
from geometry import folder

def additional():
    pages,z=read_ed('ZL3b'); _,it=read_ed('IT2a'); images,w=reg()
    already={r['item'] for r in rows(OUT/'images.csv')}
    needed=set()
    for k,l in z.items():
        page=l['page']
        if not(l['open'] and it.get(k,{}).get('open') and pages[page]['I'] in ('H','B','P','T')):continue
        for j,token in enumerate(l['words'],1):
            q=k+'.w'+str(j)
            if j>1 and q in w and w[q]['eva']==token and len(re.findall('[kfpt]',token))==1:
                needed.add(w[q]['image'])
    ls=[]
    for image in sorted(needed-already):
        r=images[image]
        ls.append(dict(source='Yale',item=image,folio=r.get('label',image),sha256=r['sha256'],width=r['width'],height=r['height'],url=r['url']))
    return ls
if __name__=='__main__': table(OUT/'additional.csv',additional())
