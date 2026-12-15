"""Same overlap graph as the published examples. Artificial local insertions."""
from control121 import *


def plant():
    rows=[]
    skipped=[]
    for source,words in readings():
        seq=[h.normal(w,22) for w in words]
        for i in range(len(seq)//144):
            b={'book':source,'block':i+1}
            rng=random.Random(f'{SEED}/plant/{source}/{i+1}')
            block=seq[i*144:(i+1)*144]
            ranks=[]
            for size in SIZES:
                pool=[j for j,w in enumerate(block[:72]) if len(w)==size and j not in ranks]
                if not pool:
                    break
                ranks.append(rng.choice(pool))
            if len(ranks)<5:
                skipped.append(b)
                continue
            for j,w in zip(ranks,HINTS):
                block[j]=w
            key=dict(zip(h.ALPHA,rng.sample('ABCDEFGHIJKLMNOPQRSTUV',22)))
            enc=[''.join(key[c] for c in rng.sample(w,len(w))) for w in block]
            fake=list(HINTS)
            fake[1]=fake[1].replace('י','ב')
            present=bag(fake[1]) in set(map(bag,block[:72]))
            row=run(b,(block,ranks,HINTS,key,enc,1,tuple(fake)))
            row['decoy_present']=int(present)
            rows.append(row)
    h.write(OUT/'planted.csv',rows)
    h.dump(OUT/'plant_skipped.json',skipped)
    totals=[]
    for source in sorted({r['book'] for r in rows}):
        sel=[x for x in rows if x['book']==source]
        absent=[x for x in sel if not x['decoy_present']]
        summary={'book':source,'blocks':len(sel),'all5':sum(x['forced_pos']==5 for x in sel),
                 'any_site':sum(x['forced_pos']>0 for x in sel),
                 'any_prediction':sum(x['new_bags']>0 for x in sel),
                 'both':sum(x['both'] for x in sel),
                 'forced':sum(x['forced_pos'] for x in sel),'predictions':sum(x['new_bags'] for x in sel),
                 'absent':len(absent),'decoy_accepted':sum(x['decoy_placements']>0 for x in absent),
                 'decoy_wrong':sum(x['decoy_wrong_sites']>0 for x in absent)}
        print(summary)
        totals.append(summary)
    h.write(OUT/'plant_summary.csv',totals)


if __name__=='__main__':
    plant()
