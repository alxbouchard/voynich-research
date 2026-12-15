"""Data access only. No semantic normalization or language scoring."""
from pathlib import Path
import hashlib
import itertools
import json
import re

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen():
    for name, digest in read(ROOT / 'FREEZE.json')['files'].items():
        assert sha(ROOT / name) == digest, name


def loci(source):
    records = []
    for number, line in enumerate((ROOT / 'sources' / (source + '.txt')).read_text().splitlines(), 1):
        match = re.fullmatch(r'<([^,>]+),([^>]+)>\s+(.+)', line)
        if match:
            locus, kind, raw = match.groups()
            records.append({'source': source, 'source_line': number,
                            'locus': locus, 'kind': kind, 'raw': raw, 'line': line})
    return records


def variants():
    anchors = read(ROOT / 'ANCHORS.json')['anchors']
    for indices in itertools.product(*(range(len(a['forms'])) for a in anchors)):
        key = ''.join(a['id'] + str(i) for a, i in zip(anchors[:3], indices[:3]))
        yield {'id': key, 'forms': [a['forms'][i]['text'] for a, i in zip(anchors, indices)]}


def pairs(variant, assignment=None):
    anchors = read(ROOT / 'ANCHORS.json')['anchors']
    assignment = range(len(anchors)) if assignment is None else assignment
    return [{'id': a['id'], 'plain': anchors[j]['proposed'], 'cipher': form}
            for a, j, form in zip(anchors, assignment, variant['forms'])]


def labels(source):
    pages = {'f68r1', 'f68r2', 'f68r3'}
    return [r for r in loci(source) if r['locus'].split('.')[0] in pages and r['kind'] == '@Ls']
