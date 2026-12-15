"""Known texts, concealed tables. All original passages stay external."""
from solve121 import *

h.PINS['deot.json']='ffe9e667e3c8f6cd1d4fe99d65b3a04cb7179ebd742de08b3c6b550d14ee5cec'


def readings():
    doc=h.load(h.source('deot.json'))
    assert doc['versionTitle']=='Torat Emet 363' and len(doc['text'])==7
    words=[]
    for i,chapter in enumerate(doc['text'],1):
        for j,section in enumerate(chapter,1):
            text=re.sub('</?small>','',section)
            assert '<' not in text
            bare=re.sub('[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]','',text)
            words.extend(re.findall('[א-ת]+',bare))
    yield 'Deot',words
    yield 'Gen',[w for ws in h.wlc('Gen')['Gen'].values() for w in ws][:14400]


def cases():
    for source,words in readings():
        seq=[h.normal(w,22) for w in words]
        n=len(seq)//144
        assert n>=40
        for i in range(n):
            block=seq[i*144:(i+1)*144]
            rng=random.Random(f'{SEED}-{source}-{i+1}')
            freq=Counter(map(bag,block[:72]))
            ranks=[]
            base={'book':source,'block':i+1}
            for length in SIZES:
                eligible=[j for j,w in enumerate(block[:72]) if len(w)==len(set(w))==length
                          and j not in ranks and freq[bag(w)]==1]
                if not eligible:
                    break
                ranks.append(rng.choice(eligible))
            if len(ranks)<5:
                yield base,None
                continue
            hints=tuple(block[j] for j in ranks)
            key=dict(zip(h.ALPHA,rng.sample('ABCDEFGHIJKLMNOPQRSTUV',22)))
            enc=[''.join(key[c] for c in rng.sample(w,len(w))) for w in block]
            index=rng.randrange(5)
            donor=[w for j,w in enumerate(seq[:144*n])
                   if j//144!=i and len(w)==len(set(w))==SIZES[index] and bag(w) not in freq]
            assert donor
            fake=list(hints)
            fake[index]=rng.choice(donor)
            yield base,(block,ranks,hints,key,enc,index,tuple(fake))


def run(base,trial):
    block,ranks,hints,key,enc,index,fake=trial
    signs=''.join(hints)
    real=(tuple(bag(enc[i]) for i in ranks),tuple(sorted((key[c],c) for c in set(signs))))
    sol=matches(enc[:72],hints)
    assert real in sol
    stats1,pos,keys=stats(enc[:72],hints,sol)
    for j in range(len(ranks)):
        assert ranks[j]+1 in pos[j]
    assert all(key[c]==s for s,c in set.intersection(*(set(k) for k in keys)))
    predictions=list(predict(enc[72:],hints,keys))
    assert all(bag(block[71+j])==guess for j,guess in predictions)
    denied=matches(enc[:72],fake)
    stats2,pos2,keys2=stats(enc[:72],fake,denied)
    decoys=list(predict(enc[72:],fake,keys2))
    wrong=sum(bag(block[71+j])!=guess for j,guess in decoys)
    wrong_site=sum(len(loc)==1 and bag(block[loc[0]-1])!=bag(w) for loc,w in zip(pos2,fake))
    return {**base,'valid':1,'letters':len(set(signs)),'placements':stats1['placements'],
            'keys':stats1['keys'],'forced_pos':stats1['forced_positions'],
            'forced_letters':stats1['forced_values'],'new_bags':len(predictions),
            'both':int(stats1['forced_positions']>0 and len(predictions)>0),
            'replaced_index':index+1,'decoy_placements':stats2['placements'],
            'decoy_forced':stats2['forced_positions'],'decoy_wrong_sites':wrong_site,
            'decoy_predictions':len(decoys),'decoy_wrong_bags':wrong,
            'positions':' '.join(str(j+1) for j in ranks),
            'predicted_ranks':' '.join(str(j+72) for j,w in predictions)}


def main():
    data=[]
    skipped=[]
    for b,t in cases():
        if t is None:
            skipped.append(b)
            continue
        data.append(run(b,t))
        if b['block']%10==0:
            print(b['book'],b['block'],max(x['keys'] for x in data),flush=True)
    h.write(OUT/'controls.csv',data)
    h.dump(OUT/'skipped.json',skipped)
    totals=[]
    for name in sorted({x['book'] for x in data}):
        sel=[x for x in data if x['book']==name]
        count=lambda k:sum(bool(x[k]) for x in sel)
        summary=dict(book=name,blocks=len(sel),all5=sum(x['forced_pos']==5 for x in sel),
                     any_site=count('forced_pos'),any_prediction=count('new_bags'),both=count('both'),
                     decoy_accepted=count('decoy_placements'),decoy_wrong=count('decoy_wrong_sites'),
                     useful=int(2*count('both')>=len(sel)),filters=int(20*count('decoy_placements')<=len(sel)))
        for f in ['forced_pos','forced_letters','new_bags','decoy_forced','decoy_wrong_sites',
                  'decoy_predictions','decoy_wrong_bags']:
            summary['total_'+f]=sum(x[f] for x in sel)
        totals.append(summary)
        print(summary)
    h.write(OUT/'summary.csv',totals)


if __name__=='__main__':
    main()
