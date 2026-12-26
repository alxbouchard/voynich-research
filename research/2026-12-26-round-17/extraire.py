"""Read the pinned archival weights and locally supplied scans. No network or pickle."""
from pathlib import Path
import argparse
import csv
import hashlib
import importlib.util
import re

HOME = Path(__file__).resolve().parent
STUDY = HOME.parent / '2026-12-14-manuscrits-apparentes'
MODULE = '68854c1e5dc9a09758a49258da10fd789341bbe0b737b2ba33f52cc2e1a2a16a'
MARGINS = {'ox': (.043,.045,.960,.953), 'yale': (.060,.048,.950,.950),
           'fi': (.055,.045,.955,.955), 'l419': (.055,.045,.955,.955)}


def csvrows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def inventory():
    rows = []
    for table, keep in [('external', 'ox'), ('supplement', 'fi'), ('yale', 'yale')]:
        catalog = STUDY / 'catalogues'
        receipt = {r['item']: r['sha256'] for r in csvrows(catalog / ('hash-' + table + '.csv'))}
        for r in csvrows(catalog / (table+'.csv')):
            if r['book'] != keep:
                continue
            if keep == 'yale' and r['status'] not in ('held','search'):
                continue
            if keep != 'yale' and r['status'] != 'available':
                continue
            if keep == 'fi' and not 10 <= int(r['order']) <= 105:
                continue
            rows.append(dict(r, sha256=receipt[r['item']]))
    for r in csvrows(HOME / 'penn419.csv'):
        rows.append(dict(r,book='l419',order=r['index0'],status='available',label=r['leaf']))
    if len(rows) != 561 or len({r['item'] for r in rows}) != len(rows):
        raise ValueError("inventory size")
    return rows


def addition():
    items=csvrows(HOME / 'autres.csv')
    if len({r['item'] for r in items})!=184 or len(items)!=184:
        raise ValueError("extension size")
    return items


def require(p, digest):
    if p.is_symlink() or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'input missing or different: {p.name}')


def run():
    import numpy as np
    import torch
    from PIL import Image
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('weights','study_images','penn_images','cache'):
        parser.add_argument(key,type=Path)
    parser.add_argument('stage',choices=['witnesses','search','held','extra'])
    args = parser.parse_args()
    torch.set_num_threads(2)
    src = STUDY / 'vision90.py'
    require(src,MODULE)
    spec = importlib.util.spec_from_file_location('vision90_checked',src)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model = module.Small(args.weights)
    args.cache.mkdir(exist_ok=True,parents=True)
    inputs = [r for r in inventory() if r['status'] == ('available' if args.stage == 'witnesses' else args.stage)]
    if args.stage=='extra':
        inputs = addition()
    for i in range(0,len(inputs),8):
        batch = inputs[i:i+8]
        images = []
        for r in batch:
            k = r['book']
            if not re.fullmatch(r'(?:(?:fi|ox|yale)-\d+|(?:l419|l46|pa1078|it149)_\d+)',r['item']):
                raise ValueError('identifier')
            p = (args.penn_images if k not in ('yale','fi','ox') else args.study_images) / (r['item']+'.jpg')
            require(p,r['sha256'])
            with Image.open(p) as im:
                im.draft('RGB',(420,420))
                im = im.convert('RGB')
            w,h = im.size
            images.append(im.crop([round(a*b) for a,b in zip(MARGINS.get(k,MARGINS['fi']),(w,h,w,h))]))
        features = model.descriptor(images)[:,0]
        if features.shape != (len(batch),384) or not np.isfinite(features).all():
            raise ValueError('features')
        for r,z in zip(batch,features):
            with (args.cache / (r['item']+'.npy')).open('xb') as out:
                np.save(out,z,allow_pickle=False)
    print(args.stage,len(inputs),'checksums and visual features')

if __name__=='__main__':
    run()
