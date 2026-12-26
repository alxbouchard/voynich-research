"""Check the inventories and optionally export crops from a local, pinned copy.
No downloads. Usage examples in METHODS_EN.md. Optional Pillow >= 10 for rendering.
"""
from collections import Counter
import argparse
from hashlib import sha256
from pathlib import Path

from controle import read_csv, check
from relecture import inspect


def paired():
    positions = [r for r in inspect()[0] if r['sign'] in ('Sc','Sg')]
    b = read_csv('f73_old.csv')
    check([q['ref'] for q in b] == [q['ref'] for q in positions], 'matching f73')
    ordered = sorted(b,key=lambda x:sha256(('old18/'+x['ref']).encode()).digest())
    check([int(r['old_card']) for r in ordered] == list(range(1,61)), 'old order')
    same = []
    for r,old in zip(positions,b):
        check(r['folio']==old['folio'] and int(old['local_matches'])>=3 and
              all(37 <= int(old[k]) <= 1280-37 for k in ('x','y')), old['ref'])
        check(old['grade'] in list('WPCUN'), 'old rating')
        if r['zone'] == 'central':
            continue
        # Keep a commitment only if it occurs on both sets of images.
        a = r['grade'] if r['ref']!='12o11' else 'U'
        common = a if a==old['grade'] else 'U'
        same.append(dict(ref=r['ref'],sign=r['sign'],current=a,
                         other=old['grade'],common=common))
    return same


def boundaries(pairs):
    result = {}
    for s in ('Sc','Sg'):
        c = Counter(r['common'] for r in pairs if r['sign']==s)
        result[s] = (c['W'], 30-c['N']-c['P'])
    return result


def confirm(path,digest):
    check(path.is_file() and sha256(path.read_bytes()).hexdigest()==digest,
          'Check local file: '+path.name)


def sources():
    seen = set()
    for rows in ('scans.csv','sources.csv','archives.csv'):
        for r in read_csv(rows):
            name = r.get('file') or r['item']+'.jpg'
            check(name == Path(name).name and name not in ('.','..',''), name)
            item = (name,r['sha256'])
            if item not in seen:
                seen.add(item)
                yield item


def export(folder,out,old=False):
    from PIL import Image
    out.mkdir(exist_ok=False)
    if old:
        tiles = read_csv('archives.csv')
        cards = read_csv('f73_old.csv')
        for folio in ('f73r','f73v'):
            sheet = Image.new('RGB',(1280,1280),'#96906f')
            for tile in tiles:
                if tile['folio'] != folio:
                    continue
                y,x = int(tile['y']),int(tile['x'])
                f = 'd%d-3-%d-%d.webp' % (5 if folio=='f73r' else 6,y,x)
                check(f==tile['file'] and 0<=x<5 and 0<=y<5, 'tile')
                path = folder / f
                confirm(path,tile['sha256'])
                with Image.open(path) as img:
                    check(img.format=='WEBP' and max(img.size)<=256,'tile size')
                    sheet.paste(img,(x*256,y*256))
            for q in cards:
                if q['folio']==folio:
                    x,y = int(q['x']),int(q['y'])
                    cut = sheet.crop((x-37,y-37,x+37,y+37))
                    cut.save(out / ('%03d.png'%int(q['old_card'])))
    else:
        cards,tubs = inspect()
        by_file = {q['item']:q for q in read_csv('scans.csv')}
        for name, r in by_file.items():
            check(Path(name).name==name,'scan')
            path = folder / (name+'.jpg')
            confirm(path,r['sha256'])
            with Image.open(path) as img:
                check(img.size==(int(r['width']),int(r['height'])),'size')
                for i,q in enumerate(cards+tubs):
                    if q['scan']!=name:
                        continue
                    bounds = tuple(int(q[k]) for k in ('left','top','right','bottom'))
                    f = '%03d.png'%int(q['number']) if 'number' in q else (
                        'vessel-%03d.png'%(i+1-len(cards)))
                    img.crop(bounds).save(out / f)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--current',nargs=2,type=Path,metavar=('LOCAL','NEW_FOLDER'))
    p.add_argument('--other',nargs=2,type=Path,metavar=('TILES','NEW_FOLDER'))
    p.add_argument('--check',nargs='+',type=Path,metavar='FOLDER')
    args = p.parse_args()
    print('Concordant marks on f73',boundaries(paired()))
    if args.check:
        n = 0
        for f,d in sources():
            found = [src/f for src in args.check if (src/f).is_file()]
            check(len(found)==1,'Expected one local copy: '+f)
            confirm(found[0],d)
            n += 1
        print('Verified files',n)
    if args.current:
        export(*args.current)
    if args.other:
        export(*args.other,old=True)
