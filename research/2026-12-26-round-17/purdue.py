"""Extract all available Purdue cutouts, as in S90. No network access."""
import argparse
import importlib.util
from pathlib import Path
import re
from extraire import STUDY, MODULE, csvrows, require


def purdue():
    base=STUDY / 'catalogues'
    hashes={r['item']:r['sha256'] for r in csvrows(base/'hash-external.csv')}
    rows=[]
    for book,n in [('nap',405),('m652',450),('jac',383)]:
        a=[r for r in csvrows(base/'external.csv') if r['book']==book and r['status']=='available']
        if len(a)!=n or len({r['match'] for r in a})!=n or not all(r['match'].isdigit() for r in a):
            raise ValueError('Purdue concordance')
        if sorted(a,key=lambda r:int(r['order']))!=a:
            raise ValueError('not in catalogue order')
        rows.extend(dict(r,sha256=hashes[r['item']]) for r in a)
    return rows


def run():
    import numpy as np
    from PIL import Image
    import torch
    p=argparse.ArgumentParser(description=__doc__)
    for field in ('weights','sources','cache'):
        p.add_argument(field,type=Path)
    a=p.parse_args()
    torch.set_num_threads(2)
    src=STUDY/'vision90.py'
    require(src,MODULE)
    spec=importlib.util.spec_from_file_location('vision90_checked',src)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model=module.Small(a.weights)
    a.cache.mkdir(exist_ok=True,parents=True)
    data=purdue()
    for start in range(0,len(data),8):
        images=[]
        batch=data[start:start+8]
        for r in batch:
            if not re.fullmatch(r'(nap|jac|m652)-[0-9]{4}',r['item']):
                raise ValueError('item')
            f=a.sources/(r['item']+'.jpg')
            require(f,r['sha256'])
            with Image.open(f) as im:
                im.draft('RGB',(420,420))
                images.append(im.convert('RGB'))
        z=model.descriptor(images)[:,0]
        if z.shape!=(len(batch),384) or not np.isfinite(z).all():
            raise ValueError('descriptors')
        for r,t in zip(batch,z):
            with (a.cache/(r['item']+'.npy')).open('xb') as fp:
                np.save(fp,t,allow_pickle=False)
    print(len(data),'verified Purdue inputs')

if __name__=='__main__':
    run()
