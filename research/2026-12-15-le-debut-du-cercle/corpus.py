"""Minimal IVTFF reader for the pinned, unwrapped ZL3b/IT2a files."""
from pathlib import Path
import csv
import hashlib
import json
import re
from dataclasses import dataclass

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULT = HERE / 'resultats'
INVENTORY = HERE.parent / '2026-12-15-encre-seule/inventory.csv'
SPLIT = HERE.parent / '2026-12-12-initiales-masquees/resultats/01-inventaire/split.json'
DATA = ROOT / 'voynich_20261028/data'
EDITIONS = {'ZL': DATA / 'ZL3b-n.txt', 'IT': DATA / 'IT2a-n.txt'}
DIGESTS = {
    EDITIONS['ZL']: 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    EDITIONS['IT']: '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    INVENTORY: 'eeb16b8bf0b1edeab018469abb98310292208702e0a2a5e12e985facf0cf39f5',
    SPLIT: '95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12',
}
GALLOWS = frozenset('ptkf')
DRAW = '|'
CLEAN = re.compile('[a-z]+')
META = re.compile(r'^<(f\w+)>')
LOCUS = re.compile(r'^<((f\w+)\.\d+),.(\w\w)>\s*(.*)$')


def check_inputs():
    for path, digest in DIGESTS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Expected a different file: ' + str(path))


def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))


def save_csv(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open('w', encoding='utf-8', newline='') as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def save_json(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2,
                               ensure_ascii=False, allow_nan=False) + '\n', encoding='utf8')


@dataclass(frozen=True)
class Line:
    name: str
    page: str
    sheet: str
    hand: str
    kind: str
    text: str
    initial: bool
    line_num: int

    def fields(self, split=False):
        return fields(self.text, split)


def fields(text, split=False):
    text = re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>', '', text)
    text = text.replace('{', '').replace('}', '')
    text = re.sub(r'<[-~]>', '.|.', text)
    text = text.replace(',', '.' if split else '')
    if re.search(r'[<>\s/]|\[[^]]*[.][^]]*\]', text):
        raise ValueError('Unexpected markup: ' + text)
    return tuple(x for x in text.split('.') if x)


def corpus(edition, mode):
    """'prose' skips all C readings. 'ring' skips non-circular lines."""
    assert mode in {'prose', 'ring'}
    lines = {}
    with EDITIONS[edition].open(encoding='utf-8-sig') as fp:
        for num, raw in enumerate(fp, 1):
            raw = raw.strip()
            if not raw or raw.startswith('#'):
                continue
            match = META.match(raw)
            if match:
                page = match[1]
                info = dict(re.findall(r'\$(.)=(\S)', raw))
                sheet = info['Q'] + info['B']
                hand = info.get('H', '@')
                continue
            loc = LOCUS.match(raw)
            if not loc or loc[2] != page or raw.endswith('/'):
                raise ValueError('Unexpected line at %d' % num)
            if not loc[3].startswith({'prose': 'P', 'ring': 'C'}[mode]):
                continue
            if loc[1] in lines:
                raise ValueError('Duplicate locus ' + loc[1])
            lines[loc[1]] = Line(loc[1], page, sheet, hand,
                                 loc[3], loc[4], '<%>' in loc[4], num)
    return lines


def initial_bounds(text):
    """Certainty and possibility for the first simple, non-pedestalled EVA letter."""
    if not text or text[:1] == DRAW:
        return 0, 1
    if text.startswith('['):
        group, suffix = text[1:].split(']', 1)
        values = [initial_bounds(v + suffix) for v in group.split(':')]
        return min(v[0] for v in values), max(v[1] for v in values)
    if not re.match('[a-z]', text):
        return 0, 1
    flag = int(text[0] in GALLOWS)
    return flag, flag


def extremities(raw):
    """A single missing/uncertain group blocks both incident edges."""
    return raw[0] + raw[-1] if CLEAN.fullmatch(raw) else None
