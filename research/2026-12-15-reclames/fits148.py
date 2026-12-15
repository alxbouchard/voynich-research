"""Descriptive registration of two already seen image pairs. Read superposition.md."""
from margins148 import *
from PIL import ImageFilter
import numpy as np
from itertools import product

def high(im):
    smooth=im.filter(ImageFilter.GaussianBlur(1.0))
    raw=np.asarray(smooth,np.float64)
    bg=np.asarray(im.filter(ImageFilter.GaussianBlur(10)),np.float64)
    return np.maximum(0.,bg-raw)

def corr(a,b):
    a=a-a.mean(axis=-1,keepdims=True)
    b=b-b.mean(axis=-1,keepdims=True)
    return (a*b).sum(axis=-1)/np.maximum(1.e-7,np.sqrt((a*a).sum(axis=-1)*(b*b).sum(axis=-1)))

def resample(z,x,y):
    i,j=np.floor(x).astype(int),np.floor(y).astype(int)
    assert i.min()>=0 and j.min()>=0 and i.max()+1<z.shape[1] and j.max()+1<z.shape[0]
    f,g=x-i,y-j
    return (1-g)*((1-f)*z[j,i]+f*z[j,i+1])+g*((1-f)*z[j+1,i]+f*z[j+1,i+1])

def warp(x,y,c,p):
    dx,dy,k,t=p
    x0,y0=c
    u,v=x-x0,y-y0
    return x0+dx+u*(1+k)-v*t,y0+dy+v*(1+k)+u*t

def getgrid(rect,step=1):
    x,y,r,b=rect
    j,i=np.mgrid[y:b:step,x:r:step]
    return i.ravel(),j.ravel()

def refine(A,B,rect,center,start):
    # Translation first, then increasingly fine grids, using left patch alone.
    best=np.array([*start,0,0],np.float64)
    for stride,total,step,st in [(3,22,2,0),(2,3,1,.035),(2,2,.5,.014),(2,2,.25,.005),(1,1,.15,.002)]:
        x,y=getgrid(rect,stride)
        a=A[y,x]
        N=total if st else total//step
        offsets=range(-N,N+1)
        lk=[0] if not st else [-2,-1,0,1,2] if total==3 else [-1,0,1]
        grid=np.array(list(product(offsets,offsets,lk,lk)))*[step,step,st,st]+best
        scores=[]
        for i in range(0,len(grid),32):
            u,v=warp(x,y,center,grid[i:i+32].T[:,:,None])
            scores.extend(corr(a,resample(B,u,v)))
        best=grid[np.argmax(scores)]
    return best

def run():
    rows=[]
    for name,j,k,left,right,start in (
        ('number','d06','d05',(124,95,180,148),(180,94,246,180),(7,6)),
        ('words','d36','d40',(259,109,435,180),(443,105,578,171),(-16,30))):
        a,b=[Image.open(P/(i+'.png')).convert('L') for i in (j,k)]
        A,B=high(a),high(b)
        center=((left[0]+left[2])/2,(left[1]+left[3])/2)
        p=refine(A,B,left,center,start)
        row=dict(source=j,target=k,fit_box=str(left),check_box=str(right))
        row.update({q:round(float(v),6) for q,v in zip(['dx','dy','scale_increment','sine_term'],p)})
        for patch,area in [('left',left),('right',right)]:
            x,y=getgrid(area)
            u,v=warp(x,y,center,p)
            shifts=[('base',0,0),('xminus',-40,0),('xplus',40,0),('yminus',0,-40),('yplus',0,40)]
            if name=='words':shifts.append(('line_above',0,-66))
            for label,i,h in shifts:
                row[patch+'_'+label]=round(float(corr(A[y,x],resample(B,u+i,v+h))),5)
            row.setdefault(patch+'_line_above','')
            # Red/green overlay on disk for direct inspection, not re-distributed.
            aa=A[y,x].reshape(area[3]-area[1],-1)
            bb=resample(B,u,v).reshape(aa.shape)
            check=np.stack([aa,bb,aa*0],axis=-1)
            Image.fromarray(np.clip(check*4,0,255).astype('uint8')).resize((aa.shape[1]*3,aa.shape[0]*3)).save(P/(name+'_'+patch+'.png'))
        rows.append(row)
    save('registration',rows)
if __name__=='__main__':run()
