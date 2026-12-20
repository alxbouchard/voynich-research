"""Local, read-only input checks, positioning and donors. No image classification here.
Ryan Allen, Voynich glyph map, 22 Nov 2026 (CC BY 4.0). See ORIGINS.md.
"""
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path
import cv2
import numpy as np

cv2.setNumThreads(1)
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GAPS = ROOT / 'research/2026-12-12-unites-de-lecture/images/coupures/all.csv'
ZL = ROOT / 'voynich_20261028/data/ZL3b-n.txt'
SPLIT = dict(zip(('dev','check','test'), (
    'Q2 C2 D1 B3 G4 B4'.split(), 'F2 A3 O1 E3 D4 C3'.split(),
    'G1 E4 A1 H1 A2 A4 C1 B1 G2 D3 Q1 G3 F1 E2 B2 F4 E1'.split())))
ARCHIVE_SHA = 'd0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
TALL = set('ktpf')
LOW = set('oeachin')
RADIUS = 158

def digest(data):
    return hashlib.sha256(data).hexdigest()

def checkfile(path, sha):
    raw = Path(path).read_bytes()
    if digest(raw) != sha:
        raise ValueError('Version mismatch: '+Path(path).name)
    return raw

def csvrows(path,sha):
    return list(csv.DictReader(io.StringIO(checkfile(path,sha).decode())))

def tab(z, member):
    return csv.DictReader(io.StringIO(z.read('glyph-map/'+member+'.tsv').decode()),delimiter='\t')

def box(r):
    return tuple(int(r[k]) for k in ('x0','y0','x1','y1'))

def base_estimate(word, nearby, own):
    """Upper edge of a low-letter envelope is b-h. Fit y against x after local filtering."""
    x = int(word['ink_x0'])
    ll = [v for v in nearby if abs(v[0]-x) <= 510]
    if len(ll)<3:
        return None
    ll = sorted(ll, key=lambda v: abs(v[0]-x))[:16]
    def fit(pts):
        slopes = [(a[1]-b[1])/(a[0]-b[0]) for i,a in enumerate(pts) for b in pts[:i]
                  if abs(a[0]-b[0])>72]
        slope = np.clip(np.median(slopes),-.15,.15) if slopes else 0.
        return float(slope),float(np.median([v-(u-x)*slope for u,v,h in pts]))
    slope,b = fit(ll)
    good = [a for a in ll if abs(a[1]-b-slope*(a[0]-x))<=13]
    if len(good)<3:
        return None
    slope,b = fit(good)
    h = float(np.median([a[2] for a in good]))
    if not 14<=h<=39 or min(abs(a[0]-x) for a in good)>155:
        return None
    anchor = [(v-(u-x)*slope) for u,v,_ in own if abs(u-x)<=140 and abs(v-b-slope*(u-x))<=13]
    if anchor:
        b = float(np.median(anchor+[b]))
    if abs(b-(int(word['ink_y1'])-1))>42:
        return None
    err = np.median([abs(v-(u-x)*slope-b) for u,v,_ in good])
    if err>8:
        return None
    return int(x),int(round(b)),round(h,1),round(slope,4),round(float(err),1)

def good_donor(x,y,h,first,coords):
    l,t,r,b=box(first)
    a=coords
    if not (abs(l-x)<=4 and 24<=r-l<=106 and 40<=b-t<=130 and y-t<=143 and
            1.78*h<=y-t<=4.6*h and abs(y-b+1)<=max(12,.6*h) and
            len(a)>=340 and len(a)==int(first['pixels'])):
        return False
    # Connected component guard: an artificially shortened contact is not a useful donor.
    buf=np.zeros((b-t,r-l),np.uint8)
    buf[a[:,1]-t,a[:,0]-l]=1
    n,_,stats,_=cv2.connectedComponentsWithStats(cv2.dilate(buf, np.ones((5,5),np.uint8)))
    return n>=2 and stats[1:,4].max()>=.82*stats[1:,4].sum()

class Corpus:
    def __init__(self,mapfile,scans,part):
        self.part=part
        self.scans=Path(scans)
        records=csvrows(HERE/'reperes.csv','76668f290d556a23c09123eeb44c922d0d3bf8d027a3042c536e9f689e8eb59a')
        sheets=sorted({r['bifeuillet'] for r in records},
            key=lambda s:digest(('ms408/r10/split/'+s).encode()))
        assert sheets==sum(SPLIT.values(),[])
        gaps={g['key']:g for g in csvrows(GAPS,'478e7f805d4d1f244a536b3029b431a95df0d16558fa11f5380130036789b44b')}
        self.groups=defaultdict(list)
        for r in records:
            if r['bifeuillet'] in SPLIT[part]:
                row=gaps[r['repere']]
                r.update(wid=r['ligne']+'.w'+str(int(row['cut'])+1),
                         hand=row['hand'],currier=row['currier'],right=row['right'],
                         prior=row['both'],oid=r['yale'].split('/')[5])
                self.groups[r['panneau']].append(r)
        self.sums={r['oid']:r['sha256'] for r in csvrows(ROOT/'sources/yale.csv',
            'ab66a3bbe434782bd5034797c0231a6b0bfc4dc184ee16cf8e2c8af55563791f')}
        self.z=zipfile.ZipFile(io.BytesIO(checkfile(mapfile,ARCHIVE_SHA)))
        self.img={r['image']:r for r in tab(self.z,'pages')}
        self.words={w['word_id']:w for w in tab(self.z,'words') if w['page'] in self.groups}
        self.letters=defaultdict(list)
        self.low=defaultdict(list)
        self.low_by_id=defaultdict(list)
        for r in tab(self.z,'letters'):
            wid=r['word_id']
            if wid not in self.words:
                continue
            self.letters[wid].append(r)
            x,y,X,Y=box(r)
            if r['eva'] in LOW and 11<=Y-y<=42 and 5<=X-x<=64:
                item=((X-1+x)/2,Y-1,Y-y)
                self.low[self.words[wid]['locus']].append(item)
                self.low_by_id[wid].append(item)
        self.normal=set()
        self.intact=set()
        for line in checkfile(ZL,'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc').decode().splitlines():
            m=re.match(r'^<(f\w+\.\d+),[+*@]P0>\s*(.*)',line)
            if not m or '<%>' in m[2]:
                continue
            self.normal.add(m[1])
            if '<->' not in m[2] and '<~>' not in m[2]:
                self.intact.add(m[1])

class Page:
    def __init__(self,corpus,panel):
        self.panel=panel
        self.c=corpus
        self.rows=corpus.groups[panel]
        self.oid=self.rows[0]['oid']
        self.sheet=self.rows[0]['bifeuillet']
        self.targets={r['wid']:r for r in self.rows}
        raw=checkfile(corpus.scans/(self.oid+'.jpg'),corpus.sums[self.oid])
        self.image=cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_COLOR)
        mask=corpus.z.read('glyph-map/masks/'+panel+'.npz')
        with np.load(io.BytesIO(mask),allow_pickle=False) as m:
            names=m['images'].tolist()
            keys=m['words'].tolist()
            self.co=np.column_stack((m['x'],m['y']))
            self.letters=m['letter']
            ids=m['word']
            img=m['image']
        self.bi={}
        for i,key in enumerate(keys):
            w=corpus.words[key]
            if corpus.img[w['image']]['sha256']!=corpus.sums[self.oid]:
                continue
            indices=np.flatnonzero((ids==i)&(img==names.index(w['image'])))
            if len(indices):
                self.bi[key]=indices
        self.base={}
        self.donors=[]
        self.ordinary=[]
        for key in self.bi:
            w=corpus.words[key]
            par=base_estimate(w,corpus.low[w['locus']],corpus.low_by_id[key])
            if not par or not corpus.letters[key]:
                continue
            x,y,h,sl,e=par
            if not (RADIUS<=x<self.image.shape[1]-RADIUS and RADIUS<=y<self.image.shape[0]-RADIUS):
                continue
            r=corpus.letters[key][0]
            if abs(int(r['x0'])-x)>10 or abs(int(r['y1'])-y)>43:
                continue
            self.base[key]=par
            if w['locus'] not in corpus.normal or int(w['word'])<2 or key in self.targets:
                continue
            if r['eva'] in TALL and good_donor(x,y,h,r,self.ink(key,True)):
                self.donors.append(key)
            if w['locus'] in corpus.intact and r['eva'] not in TALL:
                self.ordinary.append(key)

    def ink(self,wid,first=False):
        ids=self.bi[wid]
        return self.co[ids[self.letters[ids]==0]] if first else self.co[ids[self.letters[ids]>=0]]

    def crop(self,wid):
        x,y,*_=self.base[wid]
        return self.image[y-RADIUS:y+RADIUS+1,x-RADIUS:x+RADIUS+1].copy()

    def reason(self,wid):
        r=self.targets[wid]
        if wid not in self.bi:
            return 'no_map'
        w=self.c.words[wid]
        if w['reading'].replace(' ','')!=r['right']:
            return 'different_reading'
        if abs(int(w['ink_x0'])-int(r['debut_droit_x']))>40:
            return 'x_mismatch'
        if wid not in self.base:
            return 'no_baseline'
        if abs(int(r['centre_moyen_y'])-self.base[wid][1])>96:
            return 'y_mismatch'
        if not self.choices(wid):
            return 'no_donor'
        return ''

    def choices(self,wid):
        x,y,h,*_=self.base[wid]
        eligible=[]
        for d in self.donors:
            u,v,H,*_=self.base[d]
            if d!=wid and .74<=H/h<=1.35 and v-int(self.ink(d,True)[:,1].min())>=1.78*h:
                eligible.append((abs(H-h),abs(v-y),abs(u-x),d))
        return [item[-1] for item in sorted(eligible)[:3]]
