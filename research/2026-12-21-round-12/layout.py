"""R12 layout and matching. There is no response column in this module."""
from pathlib import Path
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
import csv
from hashlib import sha256
import json

HERE = Path(__file__).resolve().parent
ED = ('ZL', 'IT')
QQ = ('M', 'T')
LISTS = ('L', 'right')
FROZEN = {
    'plan/MANIFEST.sha256': 'f27919f287da683d034003b71da0d53775bdcc864a86219bd19abcf976c2f635',
    'reader/corpus.py': '353046973e8fe95c222bd40c01222da965f68ae86aa9827cdc35d567d2ae254c'
}


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def check_plan():
    for path, h in FROZEN.items():
        require(digest(HERE / path) == h, path)
    for line in (HERE / 'plan/MANIFEST.sha256').read_text('ascii').splitlines():
        h, rel = line.split('  ')
        require(digest(HERE / 'plan' / rel) == h, rel)


def read_csv(path):
    with Path(path).open(encoding='ascii', newline='') as f:
        return list(csv.DictReader(f))


def save_csv(path, rows, names=None):
    rows = iter(rows)
    first = next(rows)
    with Path(path).open('x', encoding='ascii', newline='') as f:
        w = csv.DictWriter(f, names or list(first), lineterminator='\n')
        w.writeheader()
        w.writerow(first)
        w.writerows(rows)


def read_json(path):
    return json.loads(Path(path).read_text('ascii'))


def save_json(path, obj):
    with Path(path).open('x', encoding='ascii', newline='\n') as f:
        json.dump(obj, f, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)
        f.write('\n')


@dataclass(frozen=True, slots=True)
class Slot:
    loc: str
    j: int        # left group X, zero based. Y is j+1.
    n: int        # fields on the entire line
    sheet: str
    hand: str
    section: str
    currier: str
    x: int        # agreement class, arbitrary ID

    @property
    def q(self):
        return self.sheet[0]

    @property
    def page(self):
        return self.loc.split('.')[0]

    @property
    def rem(self):
        return self.n - self.j - 2


def pair(slots, right=False):
    pool = defaultdict(list)
    for i, a in enumerate(slots):
        if a.j:
            pool[(a.q, a.hand, a.section, a.currier, a.x, a.rem if right else a.n)].append(i)
    edges = []
    for i, a in enumerate(slots):
        if a.j:
            continue
        options = pool.get((a.q, a.hand, a.section, a.currier, a.x, a.rem if right else a.n), ())
        options = [k for k in options if slots[k].loc != a.loc]
        for k in options:
            b = slots[k]
            edges.append((len(options), a.page != b.page, a.sheet != b.sheet,
                          a.loc, b.loc, b.j, i, k))
    used = set()
    pairs = []
    for *_, i, k in sorted(edges):
        a, b = slots[i], slots[k]
        if a.loc in used or b.loc in used:
            continue
        used.update((a.loc, b.loc))
        pairs.append((i, k))
    return pairs


def heldout(slots, lists):
    items = {i for pairs in lists.values() for p in pairs for i in p}
    return ({slots[i].loc for i in items}, {slots[i].x for i in items})


def training(slots, lists):
    lines, forms = heldout(slots, lists)
    return {q: [i for i, a in enumerate(slots)
                if a.q == q and a.loc not in lines and a.x not in forms] for q in QQ}


def roster(slots):
    lists = {tag: pair(slots, tag == 'right') for tag in LISTS}
    return lists, training(slots, lists)


def check_layout(slots, lists, train):
    check_plan()
    require(len(slots) == 3634 and len({s.loc for s in slots}) == 1271, 'slots')
    require(len({(s.loc, s.j) for s in slots}) == len(slots), 'duplicate slots')
    require(all(a.rem > 0 and a.j >= 0 and a.j % 2 == 0 for a in slots), 'positions')
    for tag, pp in lists.items():
        prior = read_csv(HERE / 'plan/output' / ('odd_' + tag + '.csv'))
        require(len(prior) == len(pp), 'pair count mismatch')
        for row, (i, k) in zip(prior, pp):
            a, b = slots[i], slots[k]
            for side, s, rank, width, sheet in (
                    ('site', a, 'anchor_group', 'site_fields', 'site_sheet'),
                    ('control', b, 'control_anchor_group', 'control_fields', 'control_sheet')):
                require((row[side], int(row[rank]), int(row[width]), row[sheet], row['quire'],
                         row['hand'], row['section'], row['currier']) ==
                        (s.loc, s.j+1, s.n, s.sheet, s.q, s.hand, s.section, s.currier),
                        'pair mismatch')
            require(a.x == b.x and a.j == 0 and b.j >= 2, 'anchor mismatch')
    lines, forms = heldout(slots, lists)
    require((len(lines), len(forms)) == (302, 58), 'holdout mismatch')
    for q, counts in (('M', (98, 161, 121)), ('T', (186, 391, 236))):
        aa = [slots[i] for i in train[q]]
        require((sum(a.j == 0 for a in aa), sum(a.j != 0 for a in aa),
                 len({a.loc for a in aa})) == counts, 'training mismatch')
        require(not any(a.loc in lines or a.x in forms for a in aa), 'leakage')


def from_csv(path=HERE / 'shape/slots.csv'):
    slots = [Slot(**{k: int(v) if k in ('j','n','x') else v for k,v in row.items()})
             for row in read_csv(path)]
    lists, train = roster(slots)
    check_layout(slots, lists, train)
    return slots, lists, train
