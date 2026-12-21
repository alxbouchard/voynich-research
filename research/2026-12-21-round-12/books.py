"""Generate paired controls without access to any manuscript target letters."""
from random import Random
from collections import Counter
from bisect import bisect_right

import layout as l
import compare as c

ARMS = ('strong','middle','weak','loss_positive','neutral','first_only','local',
        'formulas','hand','end','gradient','swap','loss_null','loss_end')
NEGATIVE = ARMS[4:]
COUNT = dict(work=250, fresh=1000)
START = dict(work=120000000, fresh=220000000)
ALPHA = 'abcdefghijkl'
LEVEL = dict(strong=.875, middle=.70, weak=.60, loss_positive=.875, swap=.875)
CUTS = (30,52,69,82,92)


def seed(split,arm,num):
    l.require(0 <= num < COUNT[split], 'outside split')
    return START[split] + ARMS.index(arm)*10000 + num


def choose(rng,table,prob=.5):
    return table[(0 if rng.random()<prob else 6) + bisect_right(CUTS,rng.randrange(100))]


def distinct(seq):
    return tuple(dict.fromkeys(seq))


class Frame:
    """Binding to the masked, response-free frame only."""
    def __init__(self, slots, lists, train):
        self.slots=slots
        self.lists=lists
        self.spec=c.design(slots,lists,train)
        self.queries=distinct(a.q for a in slots)
        self.sheets=distinct(a.sheet for a in slots)
        self.hands=distinct(a.hand for a in slots)
        self.forms=distinct(a.x for a in slots)
        self.lengths={a.loc:a.n for a in slots}
        self.sheet_x=distinct((a.sheet,a.x) for a in slots)

    def make(self,arm,key):
        """Draw all latent letters once. Keep readings and repeated sites linked."""
        rng=Random(key)
        letters=tuple(rng.sample(ALPHA,12))
        quire={q:choose(rng,letters) for q in self.queries}
        sheet={s:choose(rng,letters) for s in self.sheets}
        line={k:choose(rng,letters) for k in self.lengths}
        anchor={x:choose(rng,letters) for x in self.forms}
        hand={h:choose(rng,letters) for h in self.hands}
        if arm=='local':
            partitions={q:tuple(rng.sample(ALPHA,12)) for q in self.queries}
        if arm=='formulas':
            forms={(sh,role):[choose(rng,letters) for _ in range(3)]
                   for sh in self.sheets for role in (False,True)}
            repeat={k:rng.randrange(3) for k in self.sheet_x}
        # Position effects are defined at Y. X composition is fixed by the layout.
        latent=[]
        for a in self.slots:
            u=rng.random()
            if u<.02:
                y=quire[a.q]
            elif u<.05:
                y=sheet[a.sheet]
            elif u<.08:
                y=line[a.loc]
            elif u<.10:
                y=anchor[a.x]
            elif arm in LEVEL:
                prob=LEVEL[arm]
                y=choose(rng,letters,prob if a.j==0 else 1-prob)
            elif arm=='neutral':
                y=choose(rng,letters)
            elif arm in ('first_only','loss_null'):
                y=anchor[a.x] if rng.random()<.8 else choose(rng,letters)
            elif arm=='local':
                y=choose(rng,partitions[a.q],.875 if a.j==0 else .125)
            elif arm=='formulas':
                pick=repeat[a.sheet,a.x]
                y= forms[a.sheet,a.j==0][pick] if rng.random()<.8 else choose(rng,letters)
            elif arm=='hand':
                t=rng.random()
                y=hand[a.hand] if t<.5 else (sheet[a.sheet] if t<.75 else choose(rng,letters))
            elif arm in ('end','loss_end'):
                y=choose(rng,letters,.875 if a.rem>=5 else .125)
            elif arm=='gradient':
                y=choose(rng,letters,.1+.8*min(1,max(0,(a.rem-1)/7)))
            else:
                raise ValueError(arm)
            latent.append(y)
        readings={ed:[choose(rng,letters) if rng.random()<p else y for y in latent]
                  for ed,p in [('ZL',.025),('IT',.05)]}
        if arm.startswith('loss_'):
            merge={letters[5]:letters[0],letters[11]:letters[6]}
            readings['IT']=[merge.get(y,y) for y in readings['IT']]
            masks=losses(rng,self.lengths)
            selected=reselect(self.slots,masks)
            slots=[self.slots[i] for i in selected]
            readings={ed:[s[i] for i in selected] for ed,s in readings.items()}
            lists,train=l.roster(slots)
            spec=c.design(slots,lists,train)
        else:
            slots,lists,spec=self.slots,self.lists,self.spec
        coins=Random(key+800000000)
        swapped={s for s in self.sheets if coins.getrandbits(1)} if arm=='swap' else set()
        flips=c.presentation(lists,key+400000000)
        return slots,lists,spec,readings,flips,swapped


def losses(rng,lengths):
    """One comma at most per line. Index d is the separator after field d."""
    masks={}
    for ed,p,error in (('ZL',.035,.02),('IT',.055,.04)):
        marks={}
        for k,n in lengths.items():
            d=rng.randrange(n-1) if rng.random()<p else -1
            lost=frozenset(i for i in range(1,n,2) if rng.random()<error)
            marks[k]=(d,lost)
        masks[ed]=marks
    return masks


def reselect(slots,masks):
    sel=[]
    for i,a in enumerate(slots):
        j=a.j
        d,lossZ=masks['ZL'][a.loc]
        h,lossI=masks['IT'][a.loc]
        if d!=h:
            continue
        if d in (j,j+1) or (j and d in (j-2,j-1)):
            continue
        if j+1 in lossZ or j+1 in lossI or (j and (j-1 in lossZ or j-1 in lossI)):
            continue
        sel.append(i)
    return sel


def book(frame,split,arm,trial,include_details=False):
    key=seed(split,arm,trial)
    slots,lists,spec,readings,flips,swapped=frame.make(arm,key)
    models=c.train_both(spec,readings)
    out=c.evaluate(slots,spec,models,readings,flips,swapped,detail=include_details)
    return slots,lists,spec,out


def trial_row(frame,split,arm,trial):
    slots,lists,spec,out=book(frame,split,arm,trial)
    # All eight cells saved. A gate can always be recomputed from this register.
    row=dict(split=split,arm=arm,trial=trial,seed=seed(split,arm,trial),sites=len(slots),
             train_M=len(spec[1]['M'][1]),train_T=len(spec[1]['T'][1]),
             nL=len(lists['L']),nR=len(lists['right']),support=int(out is not None))
    for ed in l.ED:
        for tag in l.LISTS:
            stem=ed+tag[0].upper()
            for q in c.ORDER:
                key=stem+q
                row[key+'_n']=len(spec[2][tag,q])
                for name in ('w','loss','ties','same','min_eval','min_refit'):
                    row[key+'_'+name]=out[0][ed,tag,q][name] if out else ''
            for name in ('ext','total'):
                row[stem+'_'+name]=out[1][ed,tag][name] if out else ''
    return row
