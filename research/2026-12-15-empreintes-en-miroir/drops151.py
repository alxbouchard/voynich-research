"""A two-parameter prediction from the remote brown marks."""
from common151 import read,D,write,np,fmt,url,photo
def main():
    drops=read(D/'drops.csv')
    x,y,a,b=np.array([[int(r[k]) for k in ['x40v','y40v','x41r','y41r']] for r in drops]).T
    train=np.array([r['fit']=='1' for r in drops])
    sx,dy=np.median((x+a)[train]),np.median((b-y)[train])
    rows=[]
    for i,item in enumerate(drops):
        u,v=sx-x[i],y[i]+dy
        diff=np.hypot(a[i]-u,b[i]-v)
        rows.append(dict(**item,predicted_x=fmt(u),predicted_y=fmt(v),distance_px=fmt(diff)))
    write('projection',rows)
    for p in ['f40v','f41r']:
        photo(p)
    write('details',[dict(page=p,detail=n,link=url(p,rect)) for p,n,rect in [
                 ('f40v','lower',(400,1980,330,690)), ('f41r','lower',(2260,1950,390,740)),
                 ('f40v','upper',(2180,650,300,300)),('f41r','upper',(460,640,340,340))]])
    print('x sum and y difference',sx,dy,'distances',*[r['distance_px'] for r in rows])

if __name__=='__main__':
    main()
