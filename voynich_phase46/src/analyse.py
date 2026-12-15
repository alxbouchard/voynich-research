"""Fixed transfer of graphical label scores; no plaintext interpretation."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
import json
import re

ROOT=Path(__file__).resolve().parents[1]

def load(name): return json.loads((ROOT/name).read_text())
def dump(name,value):
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results'/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def parse(source,mode,groups):
    wanted={p for g in groups.values() for p in g['pages']}
    pages={p:{'tokens':[],'excluded':[]} for p in sorted(wanted)}
    meta={};labels={}
    for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
        h=re.match(r'^<(f[^.>]+)>\s+<!\s*(.*?)>',line)
        if h:
            meta[h[1]]=dict(re.findall(r'\$(\w)=(\S+)',h[2]));continue
        m=re.match(r'^<(f[^.>]+)\.(\d+),([^>]+)>\s*(.*)$',line)
        if not m:continue
        page,num,kind,raw=m.groups();locus=page+'.'+num
        clean=re.sub(r'<[^>]*>','',raw.replace('<->','.')).strip()
        if kind[0]!='!' and kind[1:2]=='L':labels[locus]=clean
        if page not in wanted or kind[0]=='!' or kind[1:2]!='P':continue
        clean=clean.replace(',','.' if mode=='split' else '')
        for index,word in enumerate(clean.split('.')):
            record={'locus':locus,'index':index,'word':word}
            pages[page]['tokens' if re.fullmatch('[a-z]+',word) else 'excluded'].append(record)
    for target,g in groups.items():
        assert all(meta[target][k]==v for k,v in g['metadata'].items())
        assert set(g['pages'])=={p for p,d in meta.items() if all(d.get(k)==v for k,v in g['metadata'].items())}
    assert all(p['tokens'] for p in pages.values())
    return pages,labels

def choose(n,k):return comb(n,k) if n>=k>=0 else 0

def edit(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]

def rare_min(ds,k):
    n=len(ds);remaining=n;expected=Fraction(0)
    for d,count in sorted(Counter(ds).items()):
        expected+=d*Fraction(choose(remaining,k)-choose(remaining-count,k),choose(n,k))
        remaining-=count
    return expected

def rank(values,observed,higher):
    better=sum(v<observed if higher else v>observed for v in values)
    return Fraction(2*better+sum(v==observed for v in values),2*len(values))

def aggregate(rows,strict):
    bytarget=defaultdict(list)
    for r in rows:
        if r['group_size']>1 and (not strict or r['strict_agreement']):bytarget[r['target']].append(r)
    targets=[]
    for target,rr in sorted(bytarget.items()):
        targets.append({'target':target,'fragments':[r['fragment'] for r in rr],
                        'exact_rank':str(sum(Fraction(r['exact_rank']) for r in rr)/len(rr)),
                        'approximate_rank':str(sum(Fraction(r['approximate_rank']) for r in rr)/len(rr))})
    means={key:str(sum(Fraction(t[key]) for t in targets)/len(targets)) for key in ['exact_rank','approximate_rank']}
    return {'targets':targets,'n_targets':len(targets),'mean':means,
            'approximate_target_directions':{direction:sum(test(Fraction(t['approximate_rank'])) for t in targets)
                for direction,test in [('above',lambda x:x>Fraction(1,2)),('equal',lambda x:x==Fraction(1,2)),('below',lambda x:x<Fraction(1,2))]}}

def main():
    pairs=load('PAIRS.json')['pairs'];groups=load('GROUPS.json');protocol=load('PROTOCOL.json')
    scores=[];targets=[];parsed={};summaries=[]
    for config in protocol['configurations']:
        source,mode=config.split('/');pages,labels=parse(source,mode,groups);parsed[config]=pages
        config_targets=[]
        for pair in pairs:
            label=pair['labels'][source];assert labels[pair['locus']]==label
            group=groups[pair['target']]['pages'];k=min(len(pages[p]['tokens']) for p in group)
            table=[]
            for page in group:
                data=pages[page];tt=data['tokens'];n=len(tt)
                ds=[Fraction(edit(label,r['word']),max(len(label),len(r['word']))) for r in tt]
                hits=[r for r in tt if r['word']==label]
                exact=1-Fraction(choose(n-len(hits),k),choose(n,k));expected=rare_min(ds,k);minimum=min(ds)
                table.append({'configuration':config,'fragment':pair['fragment'],'label':label,'target':pair['target'],
                              'page':page,'N':n,'K':k,'excluded_count':len(data['excluded']),
                              'exact_count':len(hits),'exact_hits':hits,'rarefied_presence':str(exact),
                              'expected_minimum':str(expected),'minimum_distance':str(minimum),
                              'nearest':[r for r,d in zip(tt,ds) if d==minimum]})
            scores.extend(table);obs=next(s for s in table if s['page']==pair['target'])
            er=rank([Fraction(s['rarefied_presence']) for s in table],Fraction(obs['rarefied_presence']),True)
            ar=rank([Fraction(s['expected_minimum']) for s in table],Fraction(obs['expected_minimum']),False)
            r={'configuration':config,'fragment':pair['fragment'],'label':label,'target':pair['target'],
               'strict_agreement':pair['strict_agreement'],'group_size':len(group),'K':k,'N':obs['N'],
               'exact_count':obs['exact_count'],'exact_hits':obs['exact_hits'],
               'minimum_distance':obs['minimum_distance'],'nearest':obs['nearest'],
               'exact_rank':str(er),'approximate_rank':str(ar)}
            targets.append(r);config_targets.append(r)
        summaries.append({'configuration':config,'unique_pages':len(pages),
                          'retained_tokens':sum(len(p['tokens']) for p in pages.values()),
                          'excluded_tokens':sum(len(p['excluded']) for p in pages.values()),
                          'exact_target_fragments':[r['fragment'] for r in config_targets if r['exact_count']],
                          'all_labels':aggregate(config_targets,False),
                          'strict_agreement':aggregate(config_targets,True)})
    summary={'phase':46,'boundary':'NOT_TRANSLATION','configurations':summaries,
             'approximate_direction_maintained':all(Fraction(s['all_labels']['mean']['approximate_rank'])>Fraction(1,2) for s in summaries),
             'direction_is_significance_test':False,'new_plaintext_verified':False,'decipherment_goal_achieved':False}
    for name,value in [('PARSED.json',parsed),('SCORES.json',scores),('TARGETS.json',targets),('SUMMARY.json',summary)]:dump(name,value)
    print(json.dumps({'score_rows':len(scores),'targets':len(targets),'direction_maintained':summary['approximate_direction_maintained'],
                      'configurations':[{'configuration':s['configuration'],'exact_target_fragments':s['exact_target_fragments'],
                         'mean_approximate_rank':s['all_labels']['mean']['approximate_rank'],
                         'strict_mean_approximate_rank':s['strict_agreement']['mean']['approximate_rank']} for s in summaries]}))

if __name__=='__main__':main()
