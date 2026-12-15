"""One frozen audit pass; score rival keys without choosing a translation."""
from collections import Counter,defaultdict
import csv
from common import ROOT,read,save,freeze,lexica,corpora,permutations
from model import readings,Lexicon,MODES


def main():
    freeze();assert not (ROOT/'results/SUMMARY.json').exists()
    key=read(ROOT/'KEY.json');words_by_language,lengths=lexica()
    save(ROOT/'data/LEXICA.json',{'length_counts_each':lengths,'words':words_by_language})
    corpus,records=corpora();save(ROOT/'data/CORPUS_COUNTS.json',{c:dict(sorted(v.items())) for c,v in corpus.items()})
    all_words=sorted(set().union(*corpus.values()))
    base={w:readings(w,key) for w in all_words};save(ROOT/'data/READINGS.json',base)
    keys=permutations(key);save(ROOT/'data/KEYS.json',keys)
    index={lang:Lexicon(words) for lang,words in words_by_language.items()}
    membership={w:[(c,cc[w]) for c,cc in corpus.items() if cc[w]] for w in all_words}
    coverage={c:{'tokens':sum(cc.values()),'types':len(cc),
                  'parsed_tokens':sum(n for w,n in cc.items() if base[w]['status']=='parsed'),
                  'parsed_types':sum(base[w]['status']=='parsed' for w in cc),
                  'ambiguous_literal_tokens':sum(n for w,n in cc.items() if len(base[w]['outputs'])>1),
                  'overflow_tokens':sum(n for w,n in cc.items() if base[w]['status']=='overflow')}
              for c,cc in corpus.items()}
    summary_rows=[];actual={}
    for ki,proposal in enumerate(keys):
        table=str.maketrans(proposal['map']);stats=defaultdict(Counter)
        for lex in index.values():lex.cache.clear()
        for word in all_words:
            if base[word]['status']!='parsed':continue
            strings=[s.translate(table) for s in base[word]['outputs']]
            if ki==0:actual[word]={'readings':strings,'candidates':{}}
            for lang,lex in index.items():
                hits=lex.candidates(strings)
                if ki==0:actual[word]['candidates'][lang]={mode:{'count':len(h),'examples':sorted(h)[:20],'examples_truncated':len(h)>20} for mode,h in hits.items()}
                for mode,h in hits.items():
                    for c,n in membership[word]:
                        st=stats[c,lang,mode]
                        if h:st['matched_tokens']+=n;st['matched_types']+=1
                        if len(h)==1:st['singleton_tokens']+=n;st['singleton_types']+=1
                        if len(h)>1:st['ambiguous_tokens']+=n;st['ambiguous_types']+=1
        for c in corpus:
            for lang in index:
                for mode in MODES:
                    counts={k:stats[c,lang,mode][k] for k in ['matched_tokens','matched_types','singleton_tokens','singleton_types','ambiguous_tokens','ambiguous_types']}
                    summary_rows.append({'key':proposal['id'],'family':proposal['family'],'corpus':c,'language':lang,'mode':mode,**counts,
                                         'tokens':coverage[c]['tokens'],'types':coverage[c]['types'],
                                         'token_rate':counts['matched_tokens']/coverage[c]['tokens']})
        if ki%10==0:print({'keys_finished':ki+1,'total_keys':len(keys)},flush=True)
    save(ROOT/'results/PROPOSED_WORDS.json',actual)
    save(ROOT/'results/SCORES.json',summary_rows)
    ranks=[]
    for r in summary_rows:
        if r['key']!='proposed':continue
        for family in ['unrestricted','vowel_class']:
            rivals=[s for s in summary_rows if s['family']==family and all(s[k]==r[k] for k in ['corpus','language','mode'])]
            ranks.append({**r,'rival_family':family,'rivals':len(rivals),
                          'rivals_equal_or_better':sum(s['matched_tokens']>=r['matched_tokens'] for s in rivals),
                          'rival_min':min(s['token_rate'] for s in rivals),'rival_max':max(s['token_rate'] for s in rivals),
                          'rival_mean':sum(s['token_rate'] for s in rivals)/len(rivals)})
    # A word with a single candidate in a small vocabulary is still unvalidated.
    sample=[]
    for r in records['ZL']:
        if r['page']=='f1r':sample.append({**r,'audit':actual.get(r['surface'],{'status':base[r['surface']]['status']})})
    save(ROOT/'results/F1R_UNVALIDATED.json',sample)
    groups=[]
    for c,rr in records.items():
        for groupfield in ['role','currier']:
            values=sorted(set(str(r['role']) if groupfield=='role' else r['meta']['L'] for r in rr))
            for value in values:
                subset=[r for r in rr if (str(r['role']) if groupfield=='role' else r['meta']['L'])==value]
                for lang in index:
                    for mode in MODES:
                        counts=[actual.get(r['surface'],{}).get('candidates',{}).get(lang,{}).get(mode,{}).get('count',0) for r in subset]
                        groups.append({'corpus':c,'groupfield':groupfield,'value':value,'language':lang,'mode':mode,'tokens':len(subset),
                                       'matched':sum(n>0 for n in counts),'singleton':sum(n==1 for n in counts),'ambiguous':sum(n>1 for n in counts)})
    save(ROOT/'results/GROUPS.json',groups)
    summary={'boundary':'NOT_TRANSLATION','coverage':coverage,'lexicon_types_each':len(words_by_language['italian']),
             'keys':len(keys),'score_rows':len(summary_rows),'proposed_rankings':ranks,
             'translation_validated':False,'goal_achieved':False,
             'scope':'Partial operationalization of Table1; lexical compatibility and ambiguity only. Supplement unavailable; no unique phonetic or semantic reading asserted.'}
    save(ROOT/'results/SUMMARY.json',summary)
    with (ROOT/'RESULTATS.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(summary_rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(summary_rows)
    print({'finished':True,'score_rows':len(summary_rows),'coverage':coverage},flush=True)


if __name__=='__main__':main()
