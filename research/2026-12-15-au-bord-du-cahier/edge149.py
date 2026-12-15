"""Secondary edge intersection. See APRES.md before interpretation."""
from statistics import median, quantiles
from itertools import product
from join149 import read, save, math, os, Path, HERE, OUT, pts, slope
from PIL import Image

def edge(boards,r,side,back=0):
    x,y=pts(r,side)[0]
    m=slope(r,side)
    u,v=x-back*m,y-back
    a,b,k,lo,hi=(9,26,2,8,18) if r['version']=='Y' else (14,39,3,12,27)
    im=Image.open(boards/(r['crop']+'_patch.png')).convert('L')
    columns=[]
    for sign in (-1,1):
        places=[]
        strength=[]
        for i in range(a,b+1):
            at=round(u)+sign*i
            def drop(j):
                return im.getpixel((at,j-k))-im.getpixel((at,j+k))
            j=max(range(v-lo,v+hi+1),key=drop)
            places.append(j)
            strength.append(drop(j))
        q1,_,q3=quantiles(places,method='inclusive')
        columns.append((median(places),median(strength),q3-q1))
    left,right=columns
    tilt=(right[0]-left[0])/(a+b)
    y0=(right[0]+left[0])*.5+(u-round(u))*tilt
    forward=(y0-v)/(1-tilt*m)
    px,py=u+m*forward,v+forward
    data=dict(view=r['crop'],side=side,back=back,left=left[0],right=right[0],
              left_iqr=left[2],right_iqr=right[2],left_drop=left[1],right_drop=right[1],
              extension=round(forward,4),x_intersection=round(px,4),y_intersection=round(py,4),
              delta_x=round(px-x,4),delta_y=round(py-y,4),distance_tip=round(math.hypot(px-x,py-y),4),
              flag=int(forward<0 or min(left[1],right[1])<10))
    return (px,py),data

def run():
    boards=Path(os.environ['BOARDS'])
    rows={(r['version'],r['kind'],int(r['quire'])):r for r in read(HERE/'points.csv')}
    columns=[]
    pairs=[]
    uncertainty=[]
    for version,(back,limit) in [('Y',(6,2)),('D',(9,3))]:
        for n in (3,1):
            ra,rb=rows[version,'top',n],rows[version,'under',n]
            errors=[]
            for side in ('l','r'):
                if n==3:
                    _,control=edge(boards,ra,side,back)
                    columns.append(control)
                (px,py),ob=edge(boards,ra,side)
                columns.append(ob)
                u,v=pts(rb,side)[0]
                errors.append((u-px,v-py))
            (dx,dy),(du,dv)=errors
            pairs.append(dict(version=version,quire=n,error_x=round(du-dx,4),error_y=round(dv-dy,4),
                              distance=round(math.hypot(du-dx,dv-dy),4)))
        for r in read(OUT/'pairs.csv'):
            if r['version']!=version:
                continue
            zz=[math.hypot(int(r['error_x'])+i,int(r['error_y'])+j) for i,j in product(range(-limit,limit+1),repeat=2)]
            uncertainty.append(dict(version=version,top_n=r['top_n'],under_n=r['bottom_n'],limit=limit,
                                    d_min=round(min(zz),4),d_original=r['distance'],d_max=round(max(zz),4)))
    save('edge',columns)
    save('projected',pairs)
    save('sensitivity',uncertainty)

if __name__=='__main__':
    run()
