'use strict';
const D=__DATA__;
const q=id=>document.getElementById(id);
const E=(type,str,cl)=>{let e=document.createElement(type);if(str!==undefined)e.textContent=str;if(cl)e.className=cl;return e};
const put=(t,str)=>q(t).textContent=str;
const n=(z,t=1)=>Number(z).toLocaleString('fr-FR',{minimumFractionDigits:t,maximumFractionDigits:t});
const pts=z=>(z>0?'+':'')+n(100*z);
const percent=z=>n(100*z)+' %';
const book=new Map(D.entries.map(r=>[r.key,r]));
const itemLink=(r,txt)=>{
let a=E('a',txt||r.code),url=new URL(r.url);
if(url.protocol!=='https:'||url.host!=='github.com'||!url.pathname.startsWith('/alxbouchard/voynich-research/'))throw Error('Source non reconnue');
a.href=url.href;a.target='_blank';a.rel='noopener noreferrer';a.title=r.title;return a};
const links=(where,keys)=>{let v=E('div',undefined,'links');keys.forEach(k=>v.append(itemLink(book.get(k))));where.append(v)};
const selected=key=>q(key).querySelector('button[aria-pressed="true"]').dataset.val;
const note=(where,title,txt)=>{where.append(E('strong',title),E('p',txt))};
function chart(){
 const E0=selected('measure')==='E',main=selected('sample')==='full';
 const x=D.panels[selected('measure')+'/'+selected('sample')];
 const supported=x.books.filter(b=>b[1]),mx=supported.length?Math.max(...supported.map(s=>s[0])):null;
 const [zl,it]=x.true;
 put('plot-title',E0?'Fin de ligne et fin de paragraphe':'Présence de o ou qo selon le voisin');
 put('statement',E0?'Fréquence d’un m ou g final quand le paragraphe continue, moins sa fréquence au dernier mot du paragraphe, à panneau identique.':'Fréquence de o ou qo après n, moins sa fréquence après l. Même panneau, même suite commençant par k, t ou l. On écarte le dernier mot de la ligne.');
 const top=q('numbers');top.replaceChildren();
 [[zl.gap,'ZL',n(zl.sheets,0)+' bifeuillets'],[it.gap,'IT',n(it.sheets,0)+' bifeuillets'],[mx,'Maximum v4',supported.length+' / 100 admissibles']].forEach(([gap,l,t])=>{let v=E('div');v.append(E('span',l),E('b',gap===null?'—':pts(gap)),E('small',t));top.append(v)});
 let g=q('track');g.replaceChildren();
 const domain=E0?[-10,25,5]:[-20,50,10];
 let [lo,hi,step]=domain;
 let values=[zl.gap,it.gap,...supported.map(a=>a[0])].map(s=>100*s);
 lo=Math.min(lo,Math.floor(Math.min(...values)/step)*step);hi=Math.max(hi,Math.ceil(Math.max(...values)/step)*step);
 const pos=a=>(100*(a-lo)/(hi-lo))+'%';
 for(let a=lo;a<=hi;a+=step){let t=E('div',undefined,'axis'+(a===0?' ax0':''));t.style.left=pos(a);t.append(E('b',String(a)));g.append(t)}
 for(let [l,y] of [['ZL',15],['IT',48],['v4',90]]){let el=E('span',l,'lab');el.style.top=y+'px';g.append(el)}
 function mark(i,j,flag,t){let el=E('span',undefined,'mark '+flag);el.title=t;el.style.left=pos(100*i);el.style.top=j+'px';g.append(el)}
 supported.forEach(([a,ok,seed],i)=>mark(a,90+((17*i)%11-5)*3,seed===42?'reference':'','Livre '+seed+' • '+pts(a)));
 mark(zl.gap,15,'actual','ZL • '+pts(zl.gap));mark(it.gap,48,'actual','IT • '+pts(it.gap));
 g.setAttribute('aria-label','Points de pourcentage, ZL '+pts(zl.gap)+', IT '+pts(it.gap)+', '+supported.length+' imitations admissibles.');
 put('legend','Écarts ajustés, en points de pourcentage. '+(supported.length?'Chaque point v4 correspond à une simulation admissible. La hauteur sépare les points.':'Aucune simulation ne présente assez de cas. La rangée v4 reste vide.'));
 put('compare',E0?'Les taux ajustés en ZL sont de '+percent(zl.adj1)+' en cas de continuation et '+percent(zl.adj2)+' en fin de paragraphe. En IT, les deux taux sont de '+percent(it.adj1)+' et '+percent(it.adj2)+'.':'Les taux ajustés en ZL sont de '+percent(zl.adj1)+' après n et '+percent(zl.adj2)+' après l. En IT, les deux taux sont de '+percent(it.adj1)+' et '+percent(it.adj2)+'.');
 const support=q('support');support.replaceChildren();support.className='cut'+(!main||!E0?' warn':'');
 const pairOk=zl.adequate&&it.adequate;
 if(!main)note(support,'Sous-ensemble descriptif',(!pairOk?'Au moins une transcription tombe sous le seuil d’effectif. ':'')+(supported.length<100?'Le modèle ne peut pas être jugé sur ce lot. ':'')+'Cette coupe sert à vérifier la stabilité du sens de l’écart. Elle ne modifie pas le verdict fixé sur la série complète.');
 else if(E0)note(support,'Le procédé v4 manque ce contraste','Dans les deux transcriptions, le contraste dépasse les 100 imitations et demeure positif en retirant chaque cahier à tour de rôle. L’ordre est inversé sur deux des 19 bifeuillets. Les résultats ne s’étendent pas à tous les types de pseudo-texte.');
 else note(support,'Corrélation retenue, jugement sur v4 suspendu','Même sens sur 13 bifeuillets sur 13. Seulement 46 imitations remplissent les conditions. Les autres ne comptent ni comme des échecs ni comme des réussites. Le lot pair manque aussi de cas réels.');
 const m=q('math');m.replaceChildren();let t=E('table'),head=E('tr');
 for(let z of ['Série',E0?'Continue':'Après n',E0?'Terminé':'Après l','Groupes'])head.append(E('th',z));t.append(head);
 x.true.forEach(s=>{let tr=E('tr');[s.source,n(s.a,0),n(s.b,0),n(s.strata,0)].forEach(a=>tr.append(E('td',a)));t.append(tr)});m.append(t,E('p','Effectifs appariés. Un groupe correspond à '+(E0?'un panneau comprenant les deux situations.':'une même suite sur un panneau comprenant les deux situations.'),'small'));
 let ln=q('lineLinks');ln.replaceChildren();links(ln,E0?['7869559909','7869617096','7869645306','S79']:['7857380139','P9','S155']);
}
for(const id of ['sample','measure']){
 q(id).addEventListener('click',event=>{const el=event.target.closest('button');if(!el)return; q(id).querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(el===b)));chart()});
}
chart();
D.hypotheses.forEach((s,i)=>{
 const d=E('details');let h=E('summary',s.title+' ');h.append(E('span',s.verdict,'badge'));d.append(h);
 if(i===0)d.open=true;
 const div=E('div',undefined,'columns');
 for(let [l,t] of [['Ce qui reste possible',s.pro],['Ce qui limite la piste',s.con]]){let a=E('div');a.append(E('span',l,'tag'),E('p',t));div.append(a)}
 d.append(div);let b=E('div',undefined,'cut');note(b,'Ce qui me ferait réviser le verdict',s.test);d.append(b);links(d,s.keys);q('hyp').append(d)
});
for(let e of D.themes){q('theme').add(new Option(e.title,e.id));q('evidence').add(new Option(e.title,e.id))}
function omit(){
 let s=D.themes.find(t=>t.id===q('evidence').value);let a=q('removal');
 a.replaceChildren(E('p',s.summary));note(a,'Si on retire cette famille',s.ablation);links(a,s.keys);
 let b=E('button','Voir les entrées de cette famille');b.style.marginTop='1rem';
 b.addEventListener('click',()=>{clear();q('theme').value=s.id;resetList();q('registre').scrollIntoView()});a.append(b);
}
q('evidence').value='liaisons';omit();q('evidence').addEventListener('change',omit);
const norm=s=>s.toLocaleLowerCase('fr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/œ/g,'oe').replace(/’/g,"'");
let page=0;
D.entries.forEach(e=>e.search=norm([e.code,e.title,e.theme,e.observation,e.limit,e.caution,e.key].join(' ')));
function render(){
 const p=q('cards');p.replaceChildren();
 const txt=norm(q('q').value.trim()),codes=/^(p\d+|s\d+|#\d+(·\d+)?)$/i.test(txt);
 const match=v=>codes?(txt.startsWith('#')&&!txt.includes('·')?v.code.split('·')[0]===txt:norm(v.code)===txt):txt.split(/\s+/).every(x=>v.search.includes(x));
 const filtered=D.entries.filter(r=>(!q('kind').value||r.type===q('kind').value)&&(!q('theme').value||r.topic===q('theme').value)&&match(r));
 const size=12,tot=Math.ceil(filtered.length/size);page=Math.min(page,Math.max(0,tot-1));
 put('counts',filtered.length+' entrée'+(filtered.length===1?'':'s')+' sur 263');
 const frag=document.createDocumentFragment();
 filtered.slice(size*page,size*(page+1)).forEach(r=>{
   let a=E('article',undefined,'item');a.append(E('div',r.code+'   /   '+r.theme,'serial'),E('h3',r.title),E('p',r.observation));
   if(r.limit)a.append(E('p',r.limit,'small'));if(r.caution)a.append(E('p',r.caution,'note'));
   a.append(itemLink(r,r.type==='GitHub'?'Ouvrir le commentaire GitHub ↗':'Ouvrir la source à la révision étudiée ↗'));
   frag.append(a);
 });
 p.append(frag);if(!filtered.length)p.append(E('p','Aucune correspondance. Essaie un autre mot ou réinitialise les filtres.'));
 for(let k of ['ptop','pbot']){
  let spot=q(k);spot.replaceChildren();if(tot<2)continue;
  let prev=E('button','Précédent'),next=E('button','Suivant');prev.disabled=page===0;next.disabled=page===tot-1;
  function turn(incr){page+=incr;render();q('list').scrollIntoView()}
  prev.onclick=()=>turn(-1);next.onclick=()=>turn(1);spot.append(prev,E('span',(page+1)+' / '+tot,'small'),next)
 }
}
const clear=()=>{q('q').value='';q('theme').value='';q('kind').value=''};
function resetList(){page=0;render()}
q('q').addEventListener('input',resetList);q('theme').addEventListener('change',resetList);q('kind').addEventListener('change',resetList);
q('reset').addEventListener('click',()=>{clear();resetList()});resetList();