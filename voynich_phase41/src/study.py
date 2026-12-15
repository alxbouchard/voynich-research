"""Descriptive collation of a repeated sign list; no plaintext or language model."""
from pathlib import Path
import gzip
import hashlib
import itertools
import json
import re

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(Path(path).read_text())


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen():
    for name, digest in read(ROOT / 'FREEZE.json')['files'].items():
        assert sha(ROOT / name) == digest, name


def token(raw):
    if raw in ['?', '*']:
        values = None
    elif raw.startswith('[') and raw.endswith(']'):
        values = raw[1:-1].split(':')
    else:
        values = [raw]
    return {'raw': raw, 'values': values}


def compatible(a, b):
    return a['values'] is None or b['values'] is None or bool(set(a['values']) & set(b['values']))


def edit(a, b):
    costs = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    ways = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        costs[i][0], ways[i][0] = i, 1
    for j in range(len(b) + 1):
        costs[0][j], ways[0][j] = j, 1
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            candidates = [(costs[i - 1][j] + 1, ways[i - 1][j]),
                          (costs[i][j - 1] + 1, ways[i][j - 1]),
                          (costs[i - 1][j - 1] + (not compatible(a[i - 1], b[j - 1])), ways[i - 1][j - 1])]
            best = min(c for c, _ in candidates)
            costs[i][j], ways[i][j] = best, sum(w for c, w in candidates if c == best)
    return {'minimum_edits': costs[-1][-1], 'optimal_alignment_paths': ways[-1][-1]}


def modern(source, line):
    payload = re.sub(r'<![^>]*>', '', line.split('>', 1)[1].strip())
    delimiter = '<->' if source == 'IT' else '.'
    units = [token(s) for s in payload.split(delimiter) if s]
    starts = [i for i, t in enumerate(units) if
              (t['raw'] == 'o' and i + 1 < len(units) and units[i + 1]['raw'] == ('e' if source == 'GC' else 'l'))
              or (source == 'GC' and t['raw'] == 'oe')]
    assert len(starts) == 4 and starts[0] == 0, (source, starts)
    return [units[a:b] for a, b in zip(starts, starts[1:] + [len(units)])]


def extract():
    rows = []
    for source in ['ZL', 'IT']:
        lines = (ROOT / 'sources' / (source + '.txt')).read_text().splitlines()
        hits = [(i + 1, line) for i, line in enumerate(lines) if line.startswith('<f57v.3,')]
        assert len(hits) == 1
        number, line = hits[0]
        rows.append({'source': source, 'file': 'sources/' + source + '.txt', 'source_line': number,
                     'raw': line, 'cycles': modern(source, line)})
    record = read(ROOT / 'sources/GC_WEB_EXCERPT.json')
    rows.append({'source': 'GC', 'file': 'sources/GC_WEB_EXCERPT.json',
                 'web_display_line_index': record['displayed_line_index'], 'raw': record['line'],
                 'cycles': modern('GC', record['line'])})
    lines = gzip.decompress((ROOT / 'sources/text16e6.evt.gz').read_bytes()).decode('latin1').splitlines()
    for source in ['H', 'V', 'U']:
        hits = [(i + 1, line) for i, line in enumerate(lines) if line.startswith('<f57v.R2.1;' + source + '>')]
        assert len(hits) == 1
        number, line = hits[0]
        body = line.split('>', 1)[1].strip()
        cycles = [[token(part.replace('!', '')) for part in block.split('-') if part.replace('!', '')]
                  for block in body.split('{|}')]
        assert len(cycles) == 4
        rows.append({'source': 'LSI_' + source, 'file': 'sources/text16e6.evt.gz', 'expanded_source_line': number,
                     'raw': line, 'cycles': cycles})
    return rows


def duplicates(cycle):
    known = {}
    for i, t in enumerate(cycle, 1):
        if t['values'] is not None and len(t['values']) == 1:
            known.setdefault(t['values'][0], []).append(i)
    return {k: v for k, v in sorted(known.items()) if len(v) > 1}


def alias_graph(cycles):
    admitted = [c for c in cycles if len(c) == 17]
    graph = {'P' + str(i): set() for i in range(1, 18)}
    for cycle in admitted:
        for i, t in enumerate(cycle, 1):
            if t['values'] is None or len(t['values']) != 1:
                continue
            a, b = 'P' + str(i), 'S' + t['values'][0]
            graph.setdefault(a, set()).add(b)
            graph.setdefault(b, set()).add(a)
    components, visited = [], set()
    for start in sorted(graph):
        if start in visited:
            continue
        stack, nodes = [start], set()
        while stack:
            node = stack.pop()
            if node in nodes:
                continue
            nodes.add(node)
            stack.extend(graph[node] - nodes)
        visited |= nodes
        positions = sorted(int(n[1:]) for n in nodes if n.startswith('P'))
        signs = sorted(n[1:] for n in nodes if n.startswith('S'))
        components.append({'positions': positions, 'signs': signs})
    components.sort(key=lambda c: c['positions'])
    return {'premise': 'Corresponding positions represent the same item; NOT established globally.',
            'admitted_cycle_numbers': [i + 1 for i, c in enumerate(cycles) if len(c) == 17],
            'components': components, 'position_class_count': len(components),
            'cross_position_merges': [c for c in components if len(c['positions']) > 1],
            'multiple_form_components': [c for c in components if len(c['signs']) > 1]}


def checks():
    assert token('?')['values'] is None
    assert token('*{&169}')['values'] == ['*{&169}']
    assert token('@169;v')['values'] == ['@169;v']
    assert token('[d:j]')['values'] == ['d', 'j']
    assert edit([token('a')], [token('b')]) == {'minimum_edits': 1, 'optimal_alignment_paths': 1}
    assert edit([token('a')], [token('a'), token('a')]) == {'minimum_edits': 1, 'optimal_alignment_paths': 2}
    assert edit([token('?')], [token('b')]) == {'minimum_edits': 0, 'optimal_alignment_paths': 1}
    assert edit([token('[d:j]')], [token('d')])['minimum_edits'] == 0
    assert duplicates([token('?'), token('?')]) == {}
    return True


def run():
    frozen()
    assert checks()
    assert not (ROOT / 'results').exists(), 'Use replay.py to preserve existing results'
    rows = extract()
    reports = []
    for row in rows:
        cycles = row['cycles']
        reports.append({'source': row['source'], 'cycle_lengths': [len(c) for c in cycles],
                        'total_entries': sum(map(len, cycles)),
                        'cycles': [{'cycle': i + 1, 'entries': len(c),
                                    'unknown_entries': sum(t['values'] is None for t in c),
                                    'alternative_entries': sum(t['values'] is not None and len(t['values']) > 1 for t in c),
                                    'definite_duplicate_positions': duplicates(c),
                                    'injective_list_once_rejected_on_observed_units': bool(duplicates(c))}
                                   for i, c in enumerate(cycles)],
                        'pairwise_alignment': [{'cycles': [i + 1, j + 1], **edit(cycles[i], cycles[j])}
                                               for i, j in itertools.combinations(range(4), 2)],
                        'conditional_alias_graph': alias_graph(cycles)})
    index = {r['source']: r['cycles'] for r in rows}
    sensitivity = [
        {'source': 'ZL', 'case': 'split the compound @169;v',
         'counts': [sum(2 if t['raw'] == '@169;v' else 1 for t in c) for c in index['ZL']],
         'status': 'encoding alternative only; no linguistic unit adjudication'},
        {'source': 'GC', 'case': 'split final-cycle initial oe into o,e',
         'counts': [len(c) + sum(t['raw'] == 'oe' for t in c) for c in index['GC']],
         'status': 'encoding alternative only; no word boundary adjudication'},
        {'source': 'IT', 'case': 'bundle final r,n into one unresolved entry',
         'counts': [len(c) - (i == 3) for i, c in enumerate(index['IT'])],
         'status': 'encoding alternative only; no glyph adjudication'},
    ]
    assert [t['raw'] for t in index['IT'][3][-2:]] == ['r', 'n']
    save(ROOT / 'results/COLLATION.json', rows)
    save(ROOT / 'results/ANALYSIS.json', reports)
    save(ROOT / 'results/COUNT_SENSITIVITY.json', sensitivity)
    summary = {'boundary': 'NOT_TRANSLATION', 'sources': len(rows), 'cycles': sum(len(r['cycles']) for r in rows),
               'pairwise_alignments': sum(len(r['pairwise_alignment']) for r in reports),
               'lengths': {r['source']: r['cycle_lengths'] for r in reports},
               'conditional_position_classes': {r['source']: r['conditional_alias_graph']['position_class_count'] for r in reports},
               'cycles_with_definite_duplicates': sum(c['injective_list_once_rejected_on_observed_units'] for r in reports for c in r['cycles']),
               'global_aliases_applied': False, 'historical_alphabet_identified': False,
               'phonetic_values_identified': False, 'decipherment_goal_achieved': False}
    save(ROOT / 'results/SUMMARY.json', summary)
    print(summary)


if __name__ == '__main__':
    run()
