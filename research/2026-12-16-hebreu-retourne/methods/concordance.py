"""Read-only concordance of two EVA sequences in the pinned public repository.
Usage: python3 -B concordance.py PATH_TO_REPO [html|tsv|json] > output
No online access or dependencies. Uses the Allen register shipped in the repo.
"""
from pathlib import Path
from collections import defaultdict, Counter
from urllib.parse import urlparse
from html import escape as esc
import re, csv, gzip, json, hashlib, argparse, sys, io
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('root',type=Path)
ap.add_argument('format',nargs='?',choices=['json','html','tsv'],default='json')
arg=ap.parse_args()
if not __debug__:raise RuntimeError("Use Python without -O")
root=arg.root.resolve()
rev="816e49d80f5451d258511b551060feb070ea9d41"
gh='https://github.com/alxbouchard/voynich-research/blob/'+rev+'/'
names={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}
base="voynich_20261028/data/"
edition={i["name"]:i for i in csv.DictReader((root/'sources/ivtff.csv').read_text().splitlines())}
target=('okol','shy')
places={}
match={t:dict() for t in target}
for ed,name in names.items():
    buf=(root/base/name).read_bytes()
    assert buf.isascii() and hashlib.sha256(buf).hexdigest()==edition[name]['sha256']
    locations={}
    counts={t:{} for t in target}
    for num,line in enumerate(buf.decode('ascii').splitlines(),1):
        m=re.match(r'^<((f(\d+)[rv]\d*)\.([^,>]+)),([^!])([A-Za-z0-9]{2})>\s*(.*)',line)
        if not m:continue
        loc,face,folio,tag,symbol,kind,raw=m.groups()
        if kind!='P0' and not kind.startswith('L'):continue
        if int(folio) in (80,81):continue
        assert loc not in locations,(ed,loc)
        s=re.sub(r'<![^>]*>|<[%$]>|!', '',raw)
        s=re.sub(r'<[-~]>', '.',s).strip().replace(',','')
        words=Counter(word for word in s.split(".") if re.fullmatch("[a-z]+",word))
        locations[loc]={"kind":kind,"num":num,"raw":raw,"full":line,"url":gh+base+name+'#L'+str(num),"words":words}
        if kind=='P0':
            for t in target:
                if words[t]:counts[t][loc]=words[t]
    places[ed]=locations
    for t in target:match[t][ed]=counts[t]

yale={r['oid']:r for r in csv.DictReader((root/'sources/yale.csv').read_text().splitlines())}
idx='research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/'
pages,register=json.load(gzip.open(root/idx/'register.json.gz','rt',encoding='utf8'))
scans=defaultdict(set)
boxes=defaultdict(list)
for word,r in register.items():
    loc=word.rsplit('.w',1)[0]
    pg=pages[r['image']]
    oid=pg['url'].split('/iiif/2/')[1].split('/')[0]
    assert pg['url']==yale[oid]['jpeg'] and pg['sha256']==yale[oid]['sha256']
    scans[loc].add(oid)
    if r['eva'] in target and r.get('ink'): boxes[loc,r['eva']].append((word,r['ink'],r['trust']))
other={'f22v.6':'1006117','f82v.44':'1006223','f82v.45':'1006223','f88r.15':'1037112','f89r2.10':'1006233','f101v.10':'1006250'}
for k,v in other.items():
    assert not scans[k] or scans[k]=={v}
    scans[k].add(v)
assert len(scans['f22v.6'])==1 and yale[other['f22v.6']]['label']=='22v'
for k in ('f88r.11.w6','f2v.5.w2','f6v.12.w2','f8r.3.w2','f27v.2.w4','f27v.2.w5'):
    assert register[k]['eva']=='shy'
assert register['f72r1.9.w1']['eva']=='otaiin'
assert all(places[e]['f88r.11']['raw'].endswith('.ykeor.shy.sam<$>') and '.otchy.shy.shy.dchy.' in places[e]['f27v.2']['raw'] for e in names)
assert all(places[e]['f88r.15']['raw']=='okol' for e in names)
assert all(places[e]['f72r1.9']['raw'].endswith('otaiin.otain') for e in names)
assert sum(r['words']['okol'] for l,r in places['ZL'].items() if r['kind']=='P0')==53
counts={}
for t in target:
    z,h=match[t]['ZL'],match[t]['IT']
    both=z.keys()&h.keys()
    counts[t]={"ZL_lines":len(z),"IT_lines":len(h),"ZL_hits":sum(z.values()),"IT_hits":sum(h.values()),"both_lines":len(both),"only_ZL":len(z.keys()-h.keys()),"only_IT":len(h.keys()-z.keys()),"multiplicity_differs_on_shared_lines":sorted(l for l in both if z[l]!=h[l]),"multiple_in_both":sorted(l for l in both if min(z[l],h[l])>1)}
    print_tuple=(len(z),len(h),sum(z.values()),sum(h.values()),len(both))
    assert print_tuple=={'okol':(52,66,53,67,51),'shy':(67,88,70,93,65)}[t]
    if t=='okol':
        assert all(z[l]==h[l] for l in both)
        assert sum(z[l] for l in both)==52
    else:assert [k for k in z if '.shy.shy.' in places['ZL'][k]['raw'] and k in h and '.shy.shy.' in places['IT'][k]['raw']]==['f27v.2']
def ordered(keys):
    return sorted(keys,key=lambda l:places['ZL'][l]['num'])
groups=[
    ('repere','Points de repère','Les quatre étiquettes isolées « okol », une étiquette plus longue, une lecture voisine et le cas d’une légende retournée. Le zéro indique que la cible exacte est absente de cette inscription.', [('okol',l) for l in ('f73v.1','f82v.44','f88r.15','f101v.10','f89r2.10','f82v.45')]+[('otaiin','f72r1.9')])]
for t in target:
    z,h=match[t]['ZL'],match[t]['IT']
    b=ordered(z.keys()&h.keys())
    o=ordered(z.keys()^h.keys())
    groups.append((t+'-deux',t+' · '+str(len(b))+' lignes communes','Un même repère contient la forme isolée dans les deux fichiers. Leur segmentation peut différer ailleurs sur la ligne.' if t=='okol' else 'La répétition consécutive se trouve en f27v.2. Les deux éditions comptent différemment sur f27r.3 et f29v.1. La présence sur une ligne ne garantit pas une correspondance signe à signe.',[(t,l) for l in b]))
    groups.append((t+'-une',t+' · '+str(len(o))+' désaccords','Un seul fichier donne ici le groupe isolé suivant la règle de comptage. L’autre peut le rattacher à un groupe plus long ou lire un autre tracé.',[(t,l) for l in o]))
rows=[]
for g,heading,caption,cases in groups:
    for token,locus in cases:
        assert len(scans[locus])==1,(locus,scans[locus])
        oid=next(iter(scans[locus]))
        yr=yale[oid]
        r={'section':g,'target':token,'locus':locus,'oid':oid,'yale':yr['jpeg'],'yale_sha256':yr['sha256'],'mapping':'folio or documented label' if locus in other else 'Allen register (locus)'}
        for e in names:
            f=places[e][locus]
            r.update({e+'_'+key:v for key,v in (('locus_type',f['kind']),('hits',f['words'][token]),('line',f['num']),('raw',f['raw']),('url',f['url']))})
            assert f['num']>0 and f['words'][token]==len(re.findall(r'(?:^|[.>])'+token+r'(?=[.<]|$)',f['raw'])),(e,locus,f)
        suggestions=sorted(boxes[locus,token])
        crops=[]
        if r['ZL_hits']:
            for wid,xy,trust in suggestions:
                x0,y0,x1,y1=xy
                x,y=max(0,x0-96),max(0,y0-54)
                w,h=min(int(yr['width']),x1+96)-x,min(int(yr['height']),y1+54)-y
                assert min(w,h)>0
                url=yr['jpeg'].replace('/full/full/',f'/{x},{y},{w},{h}/full/')
                crops.append((wid,trust,url))
        r['suggested_zl_crops']=json.dumps(crops,separators=(',',':'))
        rows.append(r)
assert len(rows)==164 and len({(r['locus'],r['target']) for r in rows})==164
assert len(set(r['locus'] for r in rows if r['section']!='repere'))==156
if arg.format=='json':
    print(json.dumps({'revision':rev,'counts':counts,'loci':rows},indent=2,ensure_ascii=False))
    sys.exit(0)
if arg.format=='tsv':
    w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    sys.exit(0)


# Self-contained page. Only explicit user clicks leave the document.
def a(url,label):
    assert urlparse(url).scheme=='https' and urlparse(url).hostname in ('github.com','collections.library.yale.edu','ryanallen.com','www.voynich.nu')
    return '<a target="_blank" rel="noopener noreferrer" href="'+esc(url,quote=True)+'">'+esc(label)+'</a>'
def marked(raw,word):
    pos=0;parts=[]
    for f in re.finditer(r'(?:^|(?<=[.>]))'+re.escape(word)+r'(?=[.<]|$)',raw):
        parts.extend((esc(raw[pos:f.start()]),'<mark>',esc(f[0]),'</mark>'))
        pos=f.end()
    parts.append(esc(raw[pos:]))
    return ''.join(parts)
print("""<!doctype html>
<html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Voynich • Deux groupes sous la loupe</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:108px}body{margin:0;background:#faf8f1;color:#122e2e;font:17px/1.54 -apple-system,BlinkMacSystemFont,Arial,sans-serif}
header{background:#0d3332;color:#fcf9e9;padding:44px 0 32px}header a{color:#b6e8cf}header p{max-width:45em;color:#e2ece6}h1,h2{font:normal 2.1em/1.09 Georgia,serif;letter-spacing:-.014em}h1{font-size:clamp(35px,5.8vw,62px);margin:.35em 0 .4em}h2{margin:1.1em 0 .23em}
main,.wrap,footer,nav{width:min(970px,92%);margin:auto}article{padding:17px 0 20px;border-top:1px solid #bdccc3;break-inside:avoid}h3{margin:0 0 9px;font-size:1.08em}
a{color:#006152;text-decoration-thickness:1px;text-underline-offset:.19em}small,.tag,aside{font-size:.81em}.tag{font-weight:650;letter-spacing:.09em;text-transform:uppercase;color:#b3e8d0}
h3 span{font-size:.81em;font-weight:500;margin-left:.6em;color:#83502e}code{font: .95em/1.65 'SFMono-Regular',Consolas,monospace;overflow-wrap:anywhere}mark{background:#ffd38e;border-radius:3px;padding:1px 0}
.row{display:grid;grid-template-columns:120px 1fr;align-items:baseline;gap:4px}.row a{font-size:.88em}
nav{display:flex;gap:6px 18px;flex-wrap:wrap;padding:18px 0 10px;font-size:.93em}nav a{white-space:nowrap}nav a:hover,article a:hover{color:#8a4316}
.bar{position:sticky;top:0;background:#faf8f1;z-index:1;border-bottom:2px solid #1a5750}
form{display:flex;align-items:center;gap:12px;padding:12px 0;flex-wrap:wrap}input,button{font:inherit;padding:8px 12px;border-radius:4px;border:1px solid #56897a;background:white;color:#163d39}
input{width:min(51vw,344px);min-width:130px}button{cursor:pointer;background:#125c4d;color:white}output{font-size:.92em}p{margin:.45em 0 1em}section>p{color:#395651;max-width:44em}article:target{background:#fff0d7}aside{margin-top:10px;color:#425b59;display:flex;flex-wrap:wrap;gap:5px 16px}
footer{padding:22px 0 52px;border-top:2px solid #235247}footer p{max-width:49em}summary{cursor:pointer;font-weight:650}details{padding:15px 0}details p{margin-top:9px}a:focus,button:focus,input:focus{outline:3px solid #e69945;outline-offset:3px}
@media(max-width:580px){body{font-size:16px}header{padding:24px 0 16px}h2{font-size:1.65em}.row{display:block;margin-top:9px}.row a{display:block}form{gap:5px 9px}output{flex:1 0 100%}input{flex:1}h3 span{margin-left:.4em}}
@media print{.bar,nav{display:none}header{background:none;color:black}header p,.tag{color:black}section{break-before:page}a{color:inherit}}
</style>
<header id="haut"><div class="wrap"><span class="tag">Beinecke MS 408 &ensp; / &ensp; Concordance &ensp; · &ensp; 16 décembre 2026</span>
<h1>Où retrouve-t-on <i>okol</i> et <i>shy</i> ?</h1>
<p>Sur le feuillet 88 recto, la flèche du lecteur vise <b>shy</b> dans la ligne 11. L’étiquette <b>okol</b> est plus bas, au repère 15. Compare les transcriptions et ouvre les images de Yale pour voir les tracés.</p>
<a href="#shy-f88r.11">La ligne du film</a> &ensp; <a href="#okol-f88r.15">L’étiquette</a> &ensp; <a href="#shy-f27v.2">Deux shy de suite</a>
</div></header><nav aria-label="Groupes">""")
for g,heading,caption,cases in groups:print('<a href="#'+g+'">'+esc(heading)+'</a>')
print("""</nav>
<div class="bar"><form class="wrap" role="search" id="filter" hidden><input id="q" type="search" placeholder="f88r, shy, ykeor…" aria-label="Chercher un folio ou un groupe" autocomplete="off">
<button type="reset">Tout voir</button><output id="counter" aria-live="polite">164 fiches</output></form></div>
<main><details><summary>Ce que comptent les fiches</summary>
<p>Les deux éditions signalent <b>okol</b> sur 51 lignes communes, avec deux occurrences sur f89v1.19, soit 52 groupes. Elles signalent <b>shy</b> sur 65 lignes communes, avec 68 groupes dans ZL et 70 dans IT. Les 16 et 25 lignes en désaccord sont conservées. Une ligne peut figurer pour deux cibles.</p>
<p>Les 164 fiches regroupent 7 repères et 157 couples ligne-cible sur 156 lignes de prose distinctes. La recherche porte sur les lignes P0, hors feuillets 80 et 81, et sur sept légendes choisies. Elle joint les séparations incertaines marquées par une virgule. Le test conservateur de l’étude 162 traite les virgules autrement. Chaque ligne brute montre ses propres marques d’incertitude.</p>
<p>Les lettres EVA servent à transcrire des formes. Les lettres latines ne leur donnent ni son ni sens. Les rectangles proposés suivent le registre de Ryan Allen, établi à partir de ZL. Ils peuvent englober un tracé voisin ou manquer. Les propositions manuelles ajoutées après l’essai ne comptent pas dans le test d’images. Les liens ouvrent les originaux en ligne.</p></details><p id="none" hidden>Aucune fiche ne contient cette suite. Essaie un repère plus court, comme f88.</p>""")
extras={'f39v.2':'380,380,909,172','f43r.3':'650,488,541,156','f43r.8':'512,796,1063,180','f76r.32':'1390,1514,542,164','f101r.4':'4780,1936,705,193','f88r.11':'1260,1133,550,210','f27v.2':'1188,556,647,121'}
for g,heading,caption,cases in groups:
    print('<section id="'+g+'"><h2>'+esc(heading)+'</h2><p>'+esc(caption)+'</p>')
    for r in rows:
        if r['section']!=g:continue
        ident=r['target']+'-'+r['locus']
        parts=[r['locus'],r['target'],r['oid'],r['IT_raw'],r['ZL_raw']]
        print('<article id="'+esc(ident)+'" data-search="'+esc(' '.join(parts),quote=True)+'">')
        print('<h3><a href="#'+esc(ident)+'">'+esc(r['locus'])+'</a><span>'+esc(r['target'])+' &nbsp; · &nbsp; '+esc(r['ZL_locus_type'])+' / '+esc(r['IT_locus_type'])+'</span></h3>')
        for ed in names:
            s=r[ed+'_raw'];v=marked(s,r['target'])
            assert v.count('<mark>')==r[ed+'_hits']
            print('<div class="row">'+a(r[ed+'_url'],ed+' · L'+str(r[ed+'_line']))+'<code>'+v+'</code></div>')
        print('<aside>'+a(r['yale'],'Yale · '+r['oid']))
        rect=extras.get(r['locus']) if r['target']=='shy' else ''
        if rect:
            u=r['yale'].replace('/full/full/','/'+rect+'/full/')
            print(a(u,'Détail manuel')+a(u.replace('/0/default.jpg','/180/default.jpg'),'Détail à 180°'))
        for wid,trust,link in json.loads(r['suggested_zl_crops']):
            print(a(link,'Zone '+wid.split('.')[-1]+' · '+('automatique' if trust=='auto-placed' else trust)))
        print('</aside></article>')
    print('</section>')
print('<footer><a href="#haut">Retour au début</a><p>Enquête sur le manuscrit Voynich. Éditions ZL3b de Zandbergen et Landini et IT2a de Takeshi Takahashi, transcriptions en EVA. Images de la Beinecke Library, Yale University. '+a('https://ryanallen.com/voynich/glyph-map.html','Registre de Ryan Allen')+' (CC BY 4.0), rectangles agrandis pour inclure le contexte. '+a(gh+'sources/ivtff.csv','Éditions et empreintes')+' · '+a(gh+'sources/yale.csv','Images et empreintes')+'. Révision 816e49d.</p></footer>')
print("""<script>
const form=document.getElementById('filter'),q=document.getElementById('q'),sections=[...document.querySelectorAll('section')];
function update(){
 let n=0;const query=q.value.trim().toLowerCase();
 for(const s of sections){
  let shown=0;
  for(const item of s.querySelectorAll('article')){
   item.hidden=!item.dataset.search.toLowerCase().includes(query);if(!item.hidden)shown++;
  }
  s.hidden=!shown;n+=shown;
 }
 document.getElementById('none').hidden=n!==0;
 document.getElementById('counter').textContent=n+' fiche'+(n===1?'':'s')+' sur 164';
}
function showAll(){q.value='';update()}
function go(){if(location.hash){const el=document.getElementById(location.hash.slice(1));if(el){if(el.hidden)showAll();el.scrollIntoView()}}}
form.hidden=false;form.addEventListener('submit',e=>{e.preventDefault();const first=document.querySelector('article:not([hidden])');if(first)first.scrollIntoView()});
q.addEventListener('input',()=>{update();window.scrollTo(0,form.parentElement.offsetTop)});
form.addEventListener('reset',()=>{showAll();window.scrollTo(0,form.parentElement.offsetTop)});
window.addEventListener('hashchange',go);
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{if(document.getElementById(a.hash.slice(1))?.hidden)showAll()}));
update();go();
</script></html>""")
