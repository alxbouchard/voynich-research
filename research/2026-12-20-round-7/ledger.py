"""Join the project catalogue and verified issue summaries to editorial topics."""
import hashlib,json,re,csv,argparse
from collections import Counter,defaultdict
from urllib.parse import quote
from pathlib import Path
if not __debug__:raise ValueError('Please run with assertions enabled.')
BASE='https://github.com/alxbouchard/voynich-research/'
COMMIT='816e49d80f5451d258511b551060feb070ea9d41'
EXT='https://github.com/danielgaskell/voynich/blob/d076a7d081f35098fa405928239595afd2e75927/'
PAPER='https://ceur-ws.org/Vol-3313/paper4.pdf'
CROP='https://collections.library.yale.edu/iiif/2/1006262/0,181,2641,360/full/0/default.jpg'
FOLIO='https://collections.library.yale.edu/iiif/2/1006262/full/full/0/default.jpg'
WARN={
 'P51':'Deux essais terminés sur cinq. Voir aussi P51-extension.',
 'P25':'Échantillon insuffisant pour conclure à une absence de lien. Voir P26.',
 'P39':'Le taux de 74,29 % ne porte que sur les cas couverts.',
 'S21':'Proposition de méthode.',
 'S76':'La rectification de S104 sur les lignes et le paratexte prime pour la copie intégrale.',
 'S79':'Le rapport inclut un bilan daté du 29 décembre. Pour v4, consulter les réglages et les empreintes des livres simulés.',
 'S80':'Rapport daté du 21 décembre 2026, après le relevé.',
 'S81':'Rapport daté du 26 décembre 2026, après le relevé.',
 'S82':'Rapport daté du 30 décembre 2026, après le relevé.',
 'S83':'Rapport daté du 2 janvier 2027, après le relevé.',
 'S84':'Renvoi à un répertoire daté du 26 décembre 2026.',
 'S132':'Renvoi à un répertoire daté du 21 décembre 2026.',
 'S133':'Les 50 injections détectées et les deux simulations complètes reconnues font intervenir des témoins différents.',
 'S146':'Même série de base que dans la fiche 19. Les 949 observations sont reprises dans les 1 156.',
 'S161':'Contrôle insuffisant pour interpréter la plume sur les pages de Yale.',
 '7859324607':'Reprend les données de S146. Voir aussi la correction du 20 décembre.',
 '7861246462':'À lire avec la vérification des tables reçues et la correction de la fiche 19.',
 '7862998252':'Les données de S146 sont incluses dans le jeu étendu.',
 '7869559909':'Le contrôle en groupe A limite toute extrapolation du contraste observé en B.',
 '7869617096':'Le test v4 de ce commentaire précède les analyses du Round 7. Les pages et les simulations sont les mêmes.',
 '7857380139':'Le test du Round 7 change les positions et les appariements. Les chiffres ne sont donc pas interchangeables.',
 '7869645306':'La position dans la ligne et la distance estimée au bord sont confondues sur une grande partie des exemples.'
}
SUP={
'P51-extension':'Les deux essais lancés ont atteint 3 000 étapes. Trois autres restent en attente. Le critère d’ensemble demeure indéterminé.',
'Prague-Rome':'Dans sa lettre du 27 avril 1639, Baresch annonce quelques lignes jointes. La piste documentaire ne livre ici ni échantillon identifié ni indication sur la commande d’origine.',
'S161-pilot':'Protocole proposé pour l’encre sèche. Aucune observation de participant dans cette version.',
'S161-model':'Dans la simulation simplifiée, de l’encre supplémentaire peut rester dans le bec. Une recharge peut donc échapper à la mesure du trait suivant.',
'S161-model-followup':'Dans le modèle, la redistribution de l’encre pendant une pause peut accroître le dépôt sans nouveau trempage. Cette possibilité reste à vérifier sur des plumes réelles.'}
def js(p):return json.loads(p.read_bytes())
def clean(t):
    v=re.sub(r'\[([^\]]+)\]\([^\)]*\)',r'\1',t).replace(chr(96),'').replace('*','')
    return ' '.join(v.split())
def save(p,rows):
    with p.open('w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:("'"+str(v) if str(v).lstrip().startswith(('=','+','-','@'))else v) for k,v in r.items()})
def ledger(d,out,root=None):
    cat=js(d/'research.json')
    assert hashlib.sha256((d/'research.json').read_bytes()).hexdigest()=='41646a2c342a9917ac32d9194ee6e371b0926f8cb47911871c31c222d420f8ed'
    replies=js(d/'entries.json')
    z=js(d/'receipt.json')
    mapping=js(d/'topics.json')
    themes=js(d/'themes.json')
    hypotheses=js(d/'hypotheses.json')
    keys={x['id']:x for x in themes}
    assert set(mapping.values())==set(keys)
    assert len(cat)==217 and len(replies)==46 and len(mapping)==263
    assert len(z['issues'])==10
    checks={k['id']:k for q in z['issues']for k in q['comments']}
    assert len(checks)==63
    listed=defaultdict(list)
    for r in cat:listed[r['report']].append(r['id'])
    assert len(listed)==215
    assert [v for v in listed.values() if len(v)>1]==[['S158','S159','S160']]
    def row(n,code,typ,title,observation,limit,reason,href,h):
        family=mapping[n]
        return dict(key=n,code=code,type=typ,title=clean(title),topic=family,theme=keys[family]['title'],observation=clean(observation),limit=clean(limit),caution=clean(reason),url=href,sha256=h)
    allrows=[]
    for r in cat:
        n=r['id']
        typ='Phase'if re.fullmatch('P[0-9]+',n)else 'Étude' if re.fullmatch('S[0-9]+',n)else 'Complément'
        desc=SUP[n] if n in SUP else r['observation']
        warn=WARN.get(n,'')
        if len(listed[r['report']])>1:warn='Un rapport commun à S158, S159 et S160. Les 41 anneaux proviennent de quatre supports.'
        url=BASE+'blob/'+COMMIT+'/'+quote(r['report'],safe='/')
        if root:
            path=(root/r['report']).resolve()
            assert path.is_relative_to(root.resolve()) and hashlib.sha256(path.read_bytes()).hexdigest()==r['report_sha256']
        allrows.append(row(n,n,typ,r.get('title')or r.get('question'),desc,r.get('limit',''),warn,url,r['report_sha256']))
    count=Counter()
    for r in replies:
        n=r['id']
        q=r['issue']
        assert r['body_sha256']==checks[n]['body_sha256']and r['url']==checks[n]['url']
        assert r['url']==f'{BASE}issues/{q}#issuecomment-{n}'
        count[q]+=1
        code=f'#{q}·{count[q]}'
        allrows.append(row(str(n),code,'GitHub',r['title'],r['decision'],'',WARN.get(str(n),''),r['url'],r['body_sha256']))
    assert len(set(r['key']for r in allrows))==263
    assert set(mapping)==set(r['key']for r in allrows)
    assert all(set(t['keys'])<=set(mapping)for t in themes+hypotheses)
    assert all(set(t['topics'])<=set(keys)for t in hypotheses)
    assert Counter(r['type']for r in allrows)=={'Phase':51,'Étude':161,'Complément':5,'GitHub':46}
    out.mkdir(exist_ok=True,parents=True)
    save(out/'index.csv',allrows)
    save(out/'reports.csv',[dict(path=f,records=' '.join(ls),sha256=next(r['report_sha256']for r in cat if r['report']==f),url=BASE+'blob/'+COMMIT+'/'+quote(f,safe='/'))for f,ls in listed.items()])
    save(out/'themes.csv',[dict(theme=t['title'],entries=sum(u['topic']==t['id']for u in allrows),finding=t['summary'],what_changes_if_removed=t['ablation'],references=' '.join(t['keys']))for t in themes])
    save(out/'hypotheses.csv',[dict(hypothesis=t['title'],verdict=t['verdict'],fits=t['pro'],limits=t['con'],reopen=t['test'],references=' '.join(t['keys']))for t in hypotheses])
    (out/'index.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(len(allrows),'rows.',len(listed),'unique reports.',len(replies),'comment receipts.',Counter(z['topic']for z in allrows))
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--check-root',type=Path)
    cfg=cli.parse_args()
    ledger(cfg.inputs,cfg.output,cfg.check_root)
