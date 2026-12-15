"""Overlap of two left-closed and right-open ink boxes."""
def iou(a,b):
    x,y,u,v=a
    j,k,p,q=b
    area=max(0,min(u,p)-max(x,j))*max(0,min(v,q)-max(y,k))
    return area/((u-x)*(v-y)+(p-j)*(q-k)-area) if area else 0.

def match(box,truth):
    best=0.
    arg=None
    for z in truth:
        s=iou(box,z[0])
        if s>best:
            best=s
            arg=z
        elif s==best:
            arg=None
    return (arg if best>=.55 else None),best
