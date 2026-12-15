"""Partial line-initial normalization from exact repeated tails; no language model."""
from collections import defaultdict, Counter


def observations(lines):
    return [{'id': f'{i}:{j}', 'word': list(w), 'initial': j == 0, 'last': j == len(line)-1}
            for i, line in enumerate(lines) for j, w in enumerate(line)]


def anchors(rows, minimum):
    groups = defaultdict(lambda: [Counter(), Counter()])
    for r in rows:
        word = r['word']
        if not 3 <= len(word) <= 12 or (not r['initial'] and r['last']):
            continue
        groups[tuple(word[1:])][0 if r['initial'] else 1][word[0]] += 1
    out = []
    for tail, (left, right) in sorted(groups.items()):
        if len(left) == len(right) == 1 and sum(left.values()) >= minimum and sum(right.values()) >= minimum:
            out.append({'tail': list(tail), 'source': next(iter(left)), 'target': next(iter(right)),
                        'n_initial': sum(left.values()), 'n_interior': sum(right.values())})
    return out


def fit(rows):
    aa = anchors(rows, 2)
    targets, count = defaultdict(set), Counter()
    for a in aa:
        targets[a['source']].add(a['target'])
        count[a['source']] += 1
    proposed = {s: next(iter(ts)) for s, ts in targets.items() if len(ts) == 1 and count[s] >= 3}
    multiplicity = Counter(proposed.values())
    mapping = {s: t for s, t in sorted(proposed.items()) if multiplicity[t] == 1}
    return {'anchors': aa, 'candidate_map': mapping,
            'ambiguous_sources': {s: sorted(ts) for s, ts in sorted(targets.items()) if len(ts) > 1},
            'insufficient_sources': sorted(s for s, ts in targets.items() if len(ts) == 1 and count[s] < 3),
            'noninjective_sources': sorted(s for s, t in proposed.items() if multiplicity[t] > 1)}


def witness(model, rows):
    aa = anchors(rows, 1)
    mapping = model['candidate_map']
    contradictions = [a for a in aa if a['source'] in mapping and mapping[a['source']] != a['target']]
    support = Counter(a['source'] for a in aa if mapping.get(a['source']) == a['target'])
    validated = {s: t for s, t in mapping.items() if support[s] >= 2}
    initial = [r for r in rows if r['initial']]
    covered = sum(r['word'][0] in validated for r in initial)
    enough = len(validated) >= 3 and bool(initial) and 4 * covered >= len(initial)
    allowed = not contradictions and enough
    return {'witness_anchors': aa, 'contradictions': contradictions, 'supported_map': validated,
            'authorized_map': validated if allowed else {}, 'authorized': allowed,
            'initial_tokens': len(initial), 'covered_initial_tokens': covered,
            'reason': 'contradiction' if contradictions else 'insufficient_support_or_coverage' if not enough else 'supported_partial_normalization'}


def predict(authorization, rows):
    mapping = authorization['authorized_map']
    return [{'id': r['id'], 'input': r['word'],
             'normalized': [mapping[r['word'][0]], *r['word'][1:]] if r['word'][0] in mapping else None}
            for r in rows if r['initial']]
