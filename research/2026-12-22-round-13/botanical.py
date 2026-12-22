"""Two independent routes from local botanical bundles: HTML prose or pixels.

No network access. No code, styles or external references from HTML are executed.
The actual prediction algorithm is in reader.py and receives no article text.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile

from validate import save,js,check,read_scores
HERE=Path(__file__).resolve().parent
ORIGINS=json.loads((HERE/'controls/archives.json').read_text())
CURTIS=(17198,17531,17672,17979,19123,21843,23579,24670,38382)
IDS=(45676,)+CURTIS+(59035,47339,76618)
BLUE={'blue','blues','bluish'}
def sha(x):return hashlib.sha256(x).hexdigest()
def tokenize(x):
    return re.findall(r"[^\W\d_]+",unicodedata.normalize("NFC",x).casefold())
def namekey(x):
    return ' '.join(tokenize(x.replace('æ','ae').replace('œ','oe').replace('Æ','Ae')))
def node_text(elt,reed=False):
    e=deepcopy(elt)
    for el in e.xpath('.//*[contains(@class,"pagenum") or contains(@class,"fnanchor") or self::sup]'):
        el.drop_tree()
    if reed:
        for el in e.xpath('.//span[@class="sc"]|.//i|.//a'):
            el.drop_tree()
    text=' '.join(e.text_content().split())
    text=re.sub(r'^\s*\([ABC]\)\s*','',text)
    text=re.sub(r'\[\s*(?:Pg\.?\s*)?\d+\s*\]', ' ', text)
    return text

def prose_after(node,book):
    paras=[]
    for e in node.itersiblings():
        if e.tag in ('hr','h2','footer'):
            break
        if e.tag=='div' and e.get('class') in ('imgr','pb') and book=='Reed':
            break
        if e.tag=='div' and e.get('class')=='figcenter' and book=='Curtis':
            break
        if e.tag=='p' and ((book=='Reed' and e.get('class')=='genus') or
                           (book!='Reed' and not e.get('class'))):
            paras.append(node_text(e,book=='Reed'))
    return ' '.join(paras)

def combine(book,n,vol,plate,position,img,body,reason=''):
    return dict(book=book,pg=n,volume=vol,plate=plate,position=position,
                key=book+'-'+str(plate),image=img,body=body,reason=reason)

def entries(n,root):
    if n in CURTIS:
        vol=CURTIS.index(n)+1
        figs=root.xpath('//div[@class="figcenter"][.//img]')
        check(len(figs)==36,'Curtis count')
        for j,fig in enumerate(figs,1):
            plate=36*(vol-1)+j
            links=fig.xpath('.//a[starts-with(@href,"images/")]/@href')
            check(len(links)==1,'Curtis image')
            # One single entry on Strelitzia has two plates with no new heading.
            reason='shared_entry_119_120' if plate in (119,120) else ''
            yield combine('Curtis',n,vol,plate,plate,links[0],prose_after(fig,'Curtis'),reason)
    elif n==45676:
        figs=root.xpath('//div[@class="imgr"]')
        check(len(figs)==192,'Reed count')
        for i,fig in enumerate(figs,17):
            links=fig.xpath('img/@src')
            check(links==[f'images/p{i:03}.jpg'],'Reed plate mismatch')
            yield combine('Reed',n,1,i,i-16,links[0],prose_after(fig,'Reed'))
    elif n==59035:
        heads=defaultdict(list)
        for h in root.xpath('//body/h2[@id]'):
            keys=h.xpath('.//i')
            if len(keys)==1:
                heads[namekey(keys[0].text_content())].append(h)
        data=[]
        for fig in root.xpath('//div[@class="figcenter"][img]'):
            img=fig.xpath('img/@src')[0]
            m=re.fullmatch(r'images/i_(\d+)([ab]?)\.jpg',img)
            if not m:continue
            plate=int(m[1]); capt=fig.xpath('p[@class="caption"]')
            key=''
            if len(capt)==1 and len(capt[0].xpath('b'))==1 and not fig.xpath('.//span[@class="tcell"]'):
                br=capt[0].xpath('br')
                if len(br)>=1:
                    key=namekey(br[0].tail or '')
            data.append((plate,m[2],img,key))
        counts=Counter(key for _,_,_,key in data)
        for plate,suffix,img,key in data:
            match=key and len(heads[key])==1 and counts[key]==1
            yield combine('Step',n,1,str(plate)+suffix,plate,img,
                          prose_after(heads[key][0],'Step') if match else '',
                          '' if match else 'no_unique_single_species_link')
    elif n in (47339,76618):
        # Eligibility-only census. No page of prose arbitrarily assigned to a subfigure.
        figs=root.xpath('//div[@class="img"]/img' if n==47339 else '//div[@class="figcenter"]/img')
        for j,e in enumerate(figs):
            img=e.get('src')
            if n==47339 and img=='images/cover.jpg':continue
            name='Clements' if n==47339 else 'Brown'
            yield combine(name,n,1,j,j+1,img,'','collective_plate' if n==47339 else 'colour_inventory')
    else:raise ValueError(n)

def archives(folder):
    from lxml import html
    for n in IDS:
        p=folder/(str(n)+'.zip')
        label=ORIGINS[str(n)]
        check(p.is_file() and p.stat().st_size==label['bytes'] and sha(p.read_bytes())==label['sha256'],
              f'pin mismatch for {n}')
        with ZipFile(p) as z:
            check(len(z.infolist())==label['entries'] and
                  all(not x.is_dir() and x.file_size<20000000 for x in z.infolist()),'archive bounds')
            raw=z.read(f'pg{n}-images.html')
            check(sha(raw)==label['html_sha256'],'html')
            root=html.fromstring(raw.decode('utf8'),parser=html.HTMLParser(no_network=True))
            for e in entries(n,root):
                check(re.fullmatch(r'images/[a-zA-Z0-9_.-]+',e['image']),'unsafe image name')
                yield z,e

def pixel(raw):
    import numpy as np
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as f:
        w,h=f.size;check(w*h<=20000000,'image bounds')
        mode=f.mode
        im=f.convert('RGB')
    rgb=np.asarray(im,dtype=np.uint8)
    chromatic=int(((rgb.max(axis=2)-rgb.min(axis=2))>=25).sum())
    area=(int(w*.08),int(h*.05),int(w*.92),int(h*.95))
    hsv=np.asarray(im.crop(area).convert('HSV'),dtype=np.float32)
    hue=hsv[:,:,0]*360/255
    sat=hsv[:,:,1]/255
    val=hsv[:,:,2]/255
    mask=val>.35
    count=int(mask.sum())
    check(count>0,'blank image')
    blue=int((mask&(hue>185)&(hue<265)&(sat>.22)&(val>.25)).sum())
    red=int((mask&((hue<16)|(hue>340))&(sat>.50)&(val>.30)).sum())
    return dict(sha256=sha(raw),width=w,height=h,mode=mode,colour_pixels=chromatic,
                colour_ok=int(chromatic*1000>=w*h),crop=' '.join(map(str,area)),
                counted=count,blue_pixels=blue,red_pixels=red,blue=int(blue*10000>=3*count),
                red=int(red*1000>=count))

def keyword_context(tokens,k=10):
    return ' | '.join(' '.join(tokens[max(0,i-k):i+k+1])
                      for i,x in enumerate(tokens) if x in BLUE)

def collect(src,out,route,private):
    out.mkdir(exist_ok=True,parents=True)
    data=[];local={};short=[]
    for z,e in archives(src):
        body=e.pop('body')
        if route=='images':
            # The pixel classifier only consumes the local image bytes.
            data.append(dict(key=e['key'],**pixel(z.read(e['image']))))
        else:
            tokens=tokenize(body)
            count=sum(w in BLUE for w in tokens)
            record=dict(**e,words=len(tokens),token_sha256=sha(' '.join(tokens).encode('utf8')),
                        literal_blue=count)
            data.append(record)
            local[e['key']]=tokens
            if count:short.append([e['key'],keyword_context(tokens,13)])
    check(len({r['key'] for r in data})==len(data),'duplicate key')
    if route=='prose':
        check(private is not None and not private.resolve().is_relative_to(HERE),'private cache outside study')
        private.mkdir(exist_ok=True,parents=True)
        js(private/'words.json',local)
        (private/'mentions.txt').write_text(''.join(k+'\t'+c+'\n' for k,c in short),encoding='utf8')
    save(out/(route+'.csv'),data)
    print(route,len(data),'rows')
    if route=='prose':
        print('literal mentions by series',Counter(r['book'] for r in data if r['literal_blue']))
        print('exclusions before measurement',Counter(r['reason'] for r in data))
        print('short prose',Counter(r['book'] for r in data if not r['reason'] and r['words']<32))
    else:
        print('colour eligible',Counter(r['key'].split('-')[0] for r in data if r['colour_ok']))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('route',choices=['prose','images'])
    p.add_argument('--src',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--private',type=Path)
    a=p.parse_args()
    collect(a.src,a.out,a.route,a.private)
