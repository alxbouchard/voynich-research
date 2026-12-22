"""Labeled, ordinary sentence exercises. No external corpus or target manuscript."""
from collections import Counter
from functools import lru_cache
from random import Random
from reader import fit
from zlib import crc32

FAMILIES=('direct','reference','distant','mechanical','template','picture','copy','twin','unfamiliar')
NEGATIVE=frozenset(('template','picture','copy','twin'))
NEED_G=frozenset(('reference','distant'))
POSITIVE=frozenset(FAMILIES[:4])
CASES=40
NBOOK={'development':200,'reserve':1000}
START={'development':14100000,'reserve':14900000}
STAGE={'development':1,'reserve':2}
CUES=(('former','latter'),('first','second'),('first','last'),('first','other'),('first','rest'))
MARKS=('markrho','marktau')
OTHER=(('upper','lower'),('uppermost','lowermost'))
SCAFFOLDS=(
    ('a list of specimens', 'months in the record','shown here', 'given above',
     'in our nursery', 'according to notes','the catalogue reports', 'in this index'),
    ('labels in the garden', 'seasons in the field','mentioned here', 'from the table',
     'beside the path', 'near a pond','old gardeners note', 'in the ledger'),
    ('entries in the margin', 'dates from the survey','displayed above', 'on this page',
     'by an old wall', 'beneath tall trees','several witnesses report', 'on the tablet')
)
PADS=(
    ('with care','in shade','near the farm','in the soil','with water'),
    ('near the hill','past the red gate','in the lane','when sheltered','behind a stone cottage'),
    ('across the valley','along this fence','by the little brook','when protected','on the eastern slope')
)


@lru_cache(None)
def word(s):
    # Stable small lexical identifiers for common words. Never used to hide or protect data.
    return crc32(s.casefold().encode('utf-8'))+4


@lru_cache(256)
def words(s):
    return tuple(word(w) for w in s.split())


def is_same_inventory(x,y):
    return (Counter(x)==Counter(y) and Counter(zip(x,x[1:]))==Counter(zip(y,y[1:])))


def swap_options(x):
    return tuple(w^1 if w==2 or w==3 else w for w in x)


def swap_subjects(x):
    return tuple(w^1 if w==0 or w==1 else w for w in x)


def shuffle(x,rng):
    free=[w for w in x if w>=4]
    rng.shuffle(free)
    return tuple(free.pop() if w>=4 else w for w in x)


def seed(split, family, index):
    if split not in NBOOK or not 0<=index<NBOOK[split]:
        raise ValueError('split or book')
    # For the negative twin, use exactly the positive reference writer's material.
    k=FAMILIES.index('reference' if family=='twin' else family)
    return START[split]+10000*k+index


def paired(prose, plant, bit, v):
    # In the second rendering, lead with the other month and then the plant.
    p = plant ^ v
    q = (p ^ bit) + 2
    if v:
        return prose[0]+(q,)+prose[1]+(p,)+prose[2]+(q^1,)+prose[3]+(p^1,)
    return prose[0]+(p,)+prose[1]+(q,)+prose[2]+(p^1,)+prose[3]+(q^1,)


def list_card(prose, plant, date, bit, v, anchors):
    # This equation is the author's choice of reference. The reader never receives bit.
    a = (plant,plant^1)
    b = (date+2,(date^1)+2)
    order = b+a if v else a+b
    sense = bit ^ plant ^ date
    c,d = anchors
    if sense:
        c,d=d,c
    return (prose[0]+(order[0],)+prose[1]+(order[1],)+prose[2]+(c,)+prose[3]+
            (order[2],)+prose[4]+(d,)+prose[5]+(order[3],)+prose[6])


def style(stage, v, family, rng):
    title,months,here,there,garden,lane,note,tablet=SCAFFOLDS[stage]
    a,b=(rng.choice(PADS[stage]) for _ in range(2))
    if family in ('direct','template'):
        styles=(
            (['look at','blooms in','then at','flowers in'],
             ['in','we saw flowers on','and in','on']),
            ([garden,'is in flower '+a+' during','and '+lane,'is in flower '+b+' during'],
             [note+' in','brings the flowers of','whereas in','we find flowers on']),
            (['we record','in full bloom '+a+' throughout','the blossoms of','are visible '+b+' in'],
             ['we saw in',a+' the flowers of','then during',b+' the flowers of']))
        return tuple(words(w) for w in styles[stage][v])
    if family=='mechanical':
        return tuple(words(s) for s in [(tablet,'next','entry','slot at','entry','slot at','end'),
                                         ('read '+tablet,'beside','row','assign from','row','assign from','stop'),
                                         (tablet+' start','below','field','value from','field','value from','over')][stage])
    distant=family in ('distant','copy','unfamiliar')
    if distant:
        # New combinations of modifiers, one per syntactic slot. Each role is independent.
        def long():
            if stage==1:
                blocks=(('in quiet weather','on a cloudy day','on a hillside'),
                        ('beneath the chestnuts','behind the cottages','in the morning'),
                        ('as the old guide relates','according to our garden register','even in a cold year'))
            else:
                blocks=(('against the long brick wall','near the spring','below the rockery'),
                        ('where the soil is dry','where water rarely reaches','where the light is poor'),
                        ('as observed by our visitors','as the notes from the gardener show','as recorded at this place'))
            return ' '.join(rng.choice(slot) for slot in blocks)
        a,b=long(),long()
    if stage==0:
        parts=('consider','then','during the','month we saw','during the','month we saw','in bloom') if v else (
              'consider','then','the','plant flowers in','the','plant flowers in','in the nursery')
    elif stage==1:
        parts=(months,'and',there+' during the','of these months '+a+' we find blooming',
               'and during the','of these months '+b+' we find blooming',here) if v else (
               title,'and',here+' the','of these plants flowers '+a+' in','and the',
               'of these plants blooms '+b+' in',there)
    else:
        parts=('the recorded months are','followed by','in the','period we noted '+a+' the blossoms of',
               'while in the','period we noted '+b+' the blossoms of',there) if v else (
               'take the two varieties','together with','as for the','one its flowering '+a+' begins in',
               'as for the','one its flowering '+b+' begins in','according to our records')
    return tuple(words(s) for s in parts)


def training():
    # Matched opposites give exactly zero weight to the decorative carriers.
    rg=Random(14010000)
    examples=[]
    for v in (0,1):
        for a in (0,1):
            for b in (0,1):
                for pair in CUES+(MARKS,):
                    prose=style(0,v,'mechanical' if pair==MARKS else 'reference',rg)
                    for bit in (0,1):
                        examples.append((list_card(prose,a,b,bit,v,tuple(map(word,pair))),bit))
                prose=style(0,v,'direct',rg)
                for bit in (0,1):
                    examples.append((paired(prose,a,bit,v),bit))
    return examples


def learner():
    return fit(training())


def scene(stage, family, rng):
    actual='reference' if family=='twin' else family
    # Subject, date order, picture, independent writer choice, copied orientation.
    a,b,picture,choice,stock=(rng.getrandbits(1) for _ in range(5))
    difficult=rng.randrange(5)==0
    surface=[]
    for v in (0,1):
        style_terms=style(stage,v,actual,rng)
        # The copy arm chooses cached fragments. They carry an answer for someone else.
        if actual=='copy':
            style_terms=library(stage,v)[rng.randrange(16)][stock]
        if actual=='mechanical':
            marks=MARKS
        elif actual=='unfamiliar' or (actual=='distant' and v and difficult):
            marks=OTHER[stage-1]
        else:
            marks=rng.choice(CUES[:3])
        surface.append((style_terms,tuple(map(word,marks))))
    return (a,b,picture,choice,stock,tuple(surface))


@lru_cache(8)
def library(stage,v):
    rng=Random(14011000+stage*10+v)
    return tuple(tuple(style(stage,v,'copy',rng) for _ in range(2)) for _ in range(16))


def writer(family, frame, allowed):
    # A negative may receive an independent nuisance fact, never the hidden target.
    a,b,picture,choice,stock,surface=frame
    if family in NEGATIVE and family!='twin':
        if allowed is not None:
            raise ValueError('leaked fact')
        bit={'picture':picture,'template':choice,'copy':stock}[family]
    else:
        if allowed not in (0,1):
            raise ValueError('missing writer fact')
        bit=allowed
    if family in ('direct','template'):
        return tuple(paired(x,a,bit,v) for v,(x,_) in enumerate(surface))
    return tuple(list_card(x,a,b,bit,v,cue) for v,(x,cue) in enumerate(surface))


def card(family, frame, target, nuisance):
    if family=='twin':
        first=writer('reference',frame,nuisance)
        changed=writer('reference',frame,nuisance)
    elif family in NEGATIVE:
        first=writer(family,frame,None)
        changed=writer(family,frame,None)
    else:
        first=writer(family,frame,target)
        changed=writer(family,frame,1-target)
    return first+changed


def streams(split, family, index):
    start=seed(split,family,index)
    # Each book has mutually distinct scene, reference, option, twin, variant and shuffle seeds.
    return tuple(Random(start*16+j) for j in range(6))


def book(split,family,index):
    st=STAGE[split]
    rg,registry,options,unrelated,primary,scramble=streams(split,family,index)
    for i in range(CASES):
        frame=scene(st,family,rg)
        original=registry.getrandbits(1)
        other=unrelated.getrandbits(1)
        truth=other if family=='twin' else original
        opt=options.getrandbits(1)
        v=primary.getrandbits(1)
        xx=card(family,frame,truth,original)
        if opt:
            xx=tuple(map(swap_options,xx))
        yield xx,truth^opt,v,shuffle(xx[v],scramble)
