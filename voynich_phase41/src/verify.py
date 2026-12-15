"""Independent suffix recursion, pairwise duplicate audit and union-find collation."""
from collections import defaultdict
from functools import lru_cache
import gzip
import itertools
import math
from PIL import Image
from study import ROOT, frozen, read, save, sha


def distance(a, b):
    @lru_cache(None)
    def recurse(i, j):
        if i == len(a):
            return len(b) - j, 1
        if j == len(b):
            return len(a) - i, 1
        av, bv = a[i]['values'], b[j]['values']
        equal_possible = av is None or bv is None or any(x == y for x in av for y in bv)
        c0, w0 = recurse(i + 1, j + 1)
        c1, w1 = recurse(i + 1, j)
        c2, w2 = recurse(i, j + 1)
        paths = [(c0 + (0 if equal_possible else 1), w0), (c1 + 1, w1), (c2 + 1, w2)]
        best = min(c for c, w in paths)
        return best, sum(w for c, w in paths if c == best)
    cost, count = recurse(0, 0)
    return {'minimum_edits': cost, 'optimal_alignment_paths': count}


def duplicate_pairs(cycle):
    result = defaultdict(set)
    for i, j in itertools.combinations(range(len(cycle)), 2):
        a, b = cycle[i]['values'], cycle[j]['values']
        if a is not None and b is not None and len(a) == len(b) == 1 and a[0] == b[0]:
            result[a[0]].update([i + 1, j + 1])
    return {k: sorted(v) for k, v in sorted(result.items())}


def union_components(cycles):
    parent = list(range(17))
    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i
    signs = defaultdict(set)
    for cycle in cycles:
        if len(cycle) != 17:
            continue
        for i, t in enumerate(cycle):
            if t['values'] is not None and len(t['values']) == 1:
                signs[t['values'][0]].add(i)
    for indices in signs.values():
        first = min(indices)
        for other in indices:
            parent[find(other)] = find(first)
    clusters = defaultdict(list)
    for i in range(17):
        clusters[find(i)].append(i + 1)
    return sorted([{'positions': ps, 'signs': sorted(s for s, ids in signs.items() if any(p - 1 in ids for p in ps))}
                   for ps in clusters.values()], key=lambda c: c['positions'])


def verify():
    frozen()
    for entry in read(ROOT / 'SOURCES.json')['records']:
        assert sha(ROOT / entry['file']) == entry['sha256']
    rows = read(ROOT / 'results/COLLATION.json')
    reports = read(ROOT / 'results/ANALYSIS.json')
    assert [r['source'] for r in rows] == ['ZL', 'IT', 'GC', 'LSI_H', 'LSI_V', 'LSI_U']
    assert len(rows) == len(reports) == 6
    duplicate_total, alignments, entry_total = 0, 0, 0
    for row, report in zip(rows, reports):
        assert row['source'] == report['source']
        if row['source'] == 'GC':
            source_line = read(ROOT / row['file'])['line']
        elif row['source'].startswith('LSI_'):
            lines = gzip.decompress((ROOT / row['file']).read_bytes()).decode('latin1').splitlines()
            source_line = lines[row['expanded_source_line'] - 1]
        else:
            source_line = (ROOT / row['file']).read_text().splitlines()[row['source_line'] - 1]
        assert row['raw'] == source_line
        payload = source_line[source_line.index('>') + 1:].strip()
        cycles = row['cycles']
        assert len(cycles) == 4
        flat = [t for c in cycles for t in c]
        entry_total += len(flat)
        for t in flat:
            raw, values = t['raw'], t['values']
            if raw in ['?', '*']:
                assert values is None
            elif raw[0] == '[':
                assert raw[-1] == ']' and values == raw[1:-1].split(':')
            else:
                assert values == [raw]
        if row['source'].startswith('LSI_'):
            blocks = payload.split('{|}')
            for block, cycle in zip(blocks, cycles):
                assert '-'.join(t['raw'] for t in cycle) == block.replace('!', '').strip('-')
        else:
            if payload.startswith('<!10:30>'):
                payload = payload[len('<!10:30>'):]
            sep = '<->' if row['source'] == 'IT' else '.'
            assert sep.join(t['raw'] for t in flat) == payload.rstrip(sep)
            for cycle in cycles:
                first = [t['raw'] for t in cycle[:2]]
                assert first == (['o', 'e'] if row['source'] == 'GC' else ['o', 'l']) or (row['source'] == 'GC' and first[0] == 'oe')
        assert report['cycle_lengths'] == [len(c) for c in cycles]
        assert report['total_entries'] == len(flat)
        for i, (cycle, report_cycle) in enumerate(zip(cycles, report['cycles'])):
            dup = duplicate_pairs(cycle)
            assert report_cycle['cycle'] == i + 1
            assert report_cycle['entries'] == len(cycle)
            assert report_cycle['unknown_entries'] == sum(t['values'] is None for t in cycle)
            assert report_cycle['alternative_entries'] == sum(t['values'] is not None and len(t['values']) > 1 for t in cycle)
            assert report_cycle['definite_duplicate_positions'] == dup
            assert report_cycle['injective_list_once_rejected_on_observed_units'] == bool(dup)
            duplicate_total += bool(dup)
        for pair, entry in zip(itertools.combinations(range(4), 2), report['pairwise_alignment']):
            i, j = pair
            assert entry['cycles'] == [i + 1, j + 1]
            actual = distance(cycles[i], cycles[j])
            assert {k: entry[k] for k in actual} == actual
            alignments += 1
        components = union_components(cycles)
        graph = report['conditional_alias_graph']
        assert graph['components'] == components
        assert graph['position_class_count'] == len(components)
        assert graph['admitted_cycle_numbers'] == [i + 1 for i, c in enumerate(cycles) if len(c) == 17]
        assert graph['cross_position_merges'] == [c for c in components if len(c['positions']) > 1]
        assert graph['multiple_form_components'] == [c for c in components if len(c['signs']) > 1]
    summary = read(ROOT / 'results/SUMMARY.json')
    assert summary['sources'] == len(rows) and summary['cycles'] == 24
    assert summary['pairwise_alignments'] == alignments
    assert summary['lengths'] == {r['source']: [len(c) for c in r['cycles']] for r in rows}
    assert summary['conditional_position_classes'] == {r['source']: len(union_components(r['cycles'])) for r in rows}
    assert summary['cycles_with_definite_duplicates'] == duplicate_total
    assert not summary['global_aliases_applied'] and not summary['phonetic_values_identified'] and not summary['decipherment_goal_achieved']
    sensitivity = read(ROOT / 'results/COUNT_SENSITIVITY.json')
    assert [(r['source'], r['counts']) for r in sensitivity] == [('ZL', [18] * 4), ('GC', [17] * 4), ('IT', [17] * 4)]
    # Validate the polar display at all pixels using scalar trigonometry.
    original = Image.open(ROOT / 'sources/1006187.jpg').load()
    strip = Image.open(ROOT / 'evidence/ring.png')
    assert strip.size == (6100, 240)
    observed = strip.load()
    for x in range(6100):
        angle = math.radians(-144 + 360 * x / 6100)
        cosine, sine = math.cos(angle), math.sin(angle)
        for y in range(240):
            radius = 1060 - y
            point = (round(1740 + radius * cosine), round(1460 + radius * sine))
            assert observed[x, y] == original[point], (x, y)
    for i in range(4):
        quarter = Image.open(ROOT / ('evidence/quarter' + str(i + 1) + '.png'))
        expected = strip.crop((i * 1525, 0, (i + 1) * 1525, 240))
        assert quarter.tobytes() == expected.tobytes()
    result = {'passed': True, 'frozen_files': len(read(ROOT / 'FREEZE.json')['files']),
              'source_entries_reconstructed': entry_total, 'cycles_checked': 24,
              'alignment_costs_and_path_counts_checked': alignments, 'conditional_graphs_checked': 6,
              'polar_pixels_checked': 6100 * 240, 'native_quarters_checked': 4,
              'independence': 'Distinct recursion, union-find and scalar image mapping; same operator, not independent palaeography.'}
    save(ROOT / 'results/verification.json', result)
    print(result)


if __name__ == '__main__':
    verify()
