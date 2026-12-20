"""Blind R9 control generator. Read only the pinned English books and layout.
No manuscript transcription, word list, network service or external package.
"""
import csv
import hashlib
import io
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ("source", "exchange", "blocks", "pool", "formula", "planted")
VERSIONS = ("clean", "stress")
DEV_SEED = hashlib.sha256(b"R9-control-development-v1").hexdigest()
PINS = {
    'sources.csv': 'e2f798a549f4302d6d6921ae3f2c2b01f6c95d082bcab01a5c4adaea73c9c09d',
    'layout.json': 'a1c0865bf2fb4cfdca9a2619c5a0d5a80edd40e947ee5db3e2559b5fb9ad6247',
    'planning/paires.csv': 'bac016a9cef13e85c6532379738dc36c1ee5fc76e656798707e8934688f9e1d0',
}


def required(condition, label):
    if not condition:
        raise ValueError(label)


def checked(path, digest):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing regular file")
    data = path.read_bytes()
    required(hashlib.sha256(data).hexdigest() == digest, 'Input version')
    return data


def json_line(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                       allow_nan=False)+'\n').encode('ascii')


def rng(seed, *parts):
    return random.Random(int.from_bytes(hashlib.sha256(json_line([seed, *parts])).digest(), 'big'))


# Kept byte-identical to source_index.read_paragraphs for isolated execution.
def read_paragraphs(raw):
    txt = raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    cuts = re.split(r'(?im)^\*\*\* (?:START|END) OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n?', txt)
    if len(cuts)!=3:
        raise ValueError('No unambiguous body')
    out, seen = [], set()
    for p in re.split(r'\n[ \t]*\n+', cuts[1]):
        p=p.strip()
        if not p or not p.rstrip(' ”"\'’])_*').endswith(('.', '!', '?')):
            continue
        if re.search(r'(?i)\b(?:gutenberg|transcriber|illustration|chapter|footnote|contents|index|copyright|ebook|www)\b', p):
            continue
        text=unicodedata.normalize('NFKD',p.casefold()).encode('ascii','ignore').decode()
        words=tuple(re.findall('[a-z]+',text))
        if not 24<=len(words)<=240 or sum(map(len,words))*100<len(text)*57:
            continue
        if words not in seen:
            seen.add(words)
            out.append(words)
    return out


def inputs(partition):
    pins = {name: checked(HERE/name, code).decode('utf8') for name, code in PINS.items()}
    layout = json.loads(pins['layout.json'])
    panels = defaultdict(list)
    for row in csv.DictReader(io.StringIO(pins['planning/paires.csv'])):
        panels[row['bifeuillet']].append(row['panneau'])
    for sheet, items in layout.items():
        required(len(panels[sheet]) == sum(n == 2 for n, l in items), 'Panel alignment')
    docs = [r for r in csv.DictReader(io.StringIO(pins['sources.csv']))
            if r['partition']==partition and r['decision']=='eligible']
    required(len(docs)=={'development':8, 'validation':80}[partition], 'Roster')
    return docs, layout, panels


def select(pars, layout, rand):
    # Long slots first. Choose uniformly from the nearest 1.5 times as many
    # eligible candidates. Then put selected paragraphs in source order per length.
    bins = defaultdict(list)
    for sheet, groups in layout.items():
        for k, (n, length) in enumerate(groups):
            for i in range(n):
                bins[length].append((sheet, k, i))
    remaining = set(range(len(pars)))
    picked = {}
    for length, slots in sorted(bins.items(), reverse=True):
        pool = sorted((j for j in remaining if len(pars[j]) >= 5*length),
                      key=lambda j: (abs(len(pars[j])-11*length), j))
        need = len(slots)
        required(len(pool)>=need, "Paragraphs too short")
        chosen = sorted(rand.sample(pool[:(3*need+1)//2], need))
        for pos, j in zip(slots, chosen):
            picked[pos] = (j, length, pars[j])
            remaining.remove(j)
    required(len(picked)==175 and len({v[0] for v in picked.values()})==175, "Unique source slots")
    return dict(sorted(picked.items()))


def endpoints(words, length):
    # Equal line lengths up to one word. Distribute the remainder earliest.
    last = len(words)-len(words)//length
    required(length >= 3 and len(words)//length >= 5 and last >= 10, 'Reflow')
    return (tuple(words[1:4]), tuple(words[last+1:last+4]))


def interior_reversed(words, length):
    left = (len(words)+length-1)//length
    right = len(words)-len(words)//length
    return words[:left] + words[left:right][::-1] + words[right:]


def paired_positions(layout):
    return [(s, j) for s, arr in layout.items() for j, (n, _) in enumerate(arr) if n == 2]


def block_model(base, panels, r):
    by_sheet = defaultdict(list)
    by_panel = defaultdict(list)
    for pos in base:
        s,j,i = pos
        by_sheet[s].append(pos)
        if j < len(panels[s]):
            by_panel[panels[s][j]].append(pos)
    out = {}
    for pos in base:
        s,j,i = pos
        local = by_panel[panels[s][j]] if j < len(panels[s]) else by_sheet[s]
        result = []
        for side in (0,1):
            pool = local if r.randrange(4) else by_sheet[s]
            triple = base[r.choice(pool)][side]
            if r.randrange(2):
                other = base[r.choice(pool)][side]
                k = r.choice((1,2))
                triple = triple[:k]+other[k:]
            result.append(triple)
        out[pos] = tuple(result)
    return out


def conditions(chosen, layout, panels, seed, sid):
    base = {p: endpoints(w, length) for p, (j,length,w) in chosen.items()}
    altered = {p: endpoints(interior_reversed(w,length),length)
               for p, (j,length,w) in chosen.items()}
    required(altered==base, 'Interior leakage')
    yield 'source', base
    r = rng(seed,sid,'exchange')
    exchanged = base.copy()
    for s,j in paired_positions(layout):
        if r.getrandbits(1):
            x,y = (s,j,0), (s,j,1)
            exchanged[x], exchanged[y] = (base[x][0],base[y][1]), (base[y][0],base[x][1])
    yield 'exchange', exchanged
    block = block_model(base,panels,rng(seed,sid,'blocks'))
    yield 'blocks', block
    r = rng(seed,sid,'pool')
    pool = {}
    for p, (_,length,w) in chosen.items():
        bag = list(w)
        r.shuffle(bag)
        pool[p] = endpoints(bag,length)
    yield 'pool', pool
    r = rng(seed,sid,'formula')
    formula = block.copy()
    left = [u for u,n in Counter(t for x,y in base.values() for t in x).most_common(8)]
    right = [u for u,n in Counter(t for x,y in base.values() for t in y).most_common()
             if u not in left][:8]
    required(len(left)==len(right)==8, 'Formula inventory')
    r.shuffle(right)
    for p,(a,b) in block.items():
        if r.getrandbits(1):
            v = r.randrange(8)
            formula[p] = ((a[0],left[v],a[2]), (b[0],right[v],b[2]))
    yield 'formula', formula
    r = rng(seed,sid,'planted')
    # A separate high-signal engineering positive, containing no plaintext.
    planted = {}
    for s, entries in layout.items():
        for j,(n,_) in enumerate(entries):
            for i,v in enumerate(r.sample(range(8),n)):
                planted[s,j,i] = tuple(tuple(f'{side}{v}:{k}' for k in range(3))
                                        for side in ('A','B'))
    yield 'planted', planted


def variant(data, seed, sid, version):
    if version == 'clean':
        return data
    # Same occurrence noise schedule for the families of one source.
    r = rng(seed,sid,'stress')
    return {p:tuple(tuple(w+'~' if r.randrange(10)==0 else w for w in win)
                    for win in wins) for p,wins in data.items()}


def masked_folds(data, layout, seed, sid, arm, version, omit=False):
    # Resalt labels for every held-out sheet, with no full-data key in the score input.
    chosen = [s for s,n in sorted(layout.items()) if any(a==2 for a,b in n)
              and not (omit and s.startswith('T'))]
    rng(seed,sid,'fold order',omit).shuffle(chosen)
    folds, keys, sheets = [], [], []
    for held in chosen:
        fit = [val for p,val in data.items() if p[0]!=held and not (omit and p[0].startswith('T'))]
        valid = [j for j,(n,l) in enumerate(layout[held]) if n==2]
        r = rng(seed,sid,held,'coins')
        r.shuffle(valid)
        trial = []
        for j in valid:
            first,second = (data[held,j,i] for i in range(2))
            a,b = r.getrandbits(1),r.getrandbits(1)
            x0,x1,y0,y1 = first[0],second[0],first[1],second[1]
            trial.append(((x1,x0) if a else (x0,x1))+((y1,y0) if b else (y0,y1)))
            keys.append(a^b)
            sheets.append(held)
        ren = rng(seed,sid,arm,version,held,'alphabet',omit)
        ren.shuffle(fit)
        alphabet = sorted({t for item in fit+trial for w in item for t in w})
        ren.shuffle(alphabet)
        cod = {word:j for j,word in enumerate(alphabet)}
        def mask(rows):
            return [[[cod[token] for token in win] for win in row] for row in rows]
        folds.append(dict(train=mask(fit), queries=mask(trial)))
    required(len(keys)==(8 if omit else 42), 'Trial count')
    return folds, dict(bits=keys,sheets=sheets)


def records(root, seed, partition):
    docs,layout,panels = inputs(partition)
    for doc in docs:
        sid = doc['source_id']
        parsed = read_paragraphs(checked(root/(sid+'.txt'),doc['sha256']))
        required(len(parsed)==int(doc['paragraphs']), 'Paragraph screening')
        chosen = select(parsed,layout,rng(seed,sid,'slots'))
        for arm, material in conditions(chosen,layout,panels,seed,sid):
            for version in VERSIONS:
                data = variant(material,seed,sid,version)
                full,ans = masked_folds(data,layout,seed,sid,arm,version)
                reduced,small = masked_folds(data,layout,seed,sid,arm,version,True)
                key = dict(source_id=sid,family=arm,version=version,without=small,**ans)
                yield dict(truth=key,book=dict(full=full,without=reduced))


if __name__=='__main__':
    req = json.loads(sys.stdin.buffer.readline())
    required(set(req)=={'source','seed'} and re.fullmatch('[0-9a-f]{64}',req['seed']), 'Request')
    for record in records(Path(req['source']),req['seed'],'validation'):
        sys.stdout.buffer.write(json_line(record))
