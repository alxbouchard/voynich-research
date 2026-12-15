"""Relative first-unit normalization; no clear text, lexicon or file access."""
from collections import Counter, defaultdict


def observations(lines):
    return [{'id': f'{i}:{j}', 'word': list(w), 'initial': j == 0,
             'last': j == len(line) - 1}
            for i, line in enumerate(lines) for j, w in enumerate(line)]


def anchors(rows, minimum):
    groups = defaultdict(lambda: [Counter(), Counter()])
    for row in rows:
        word = row['word']
        if not 3 <= len(word) <= 12 or (not row['initial'] and row['last']):
            continue
        groups[tuple(word[1:])][0 if row['initial'] else 1][word[0]] += 1
    return [{'tail': list(tail), 'source': next(iter(left)),
             'target': next(iter(right)), 'n_initial': sum(left.values()),
             'n_interior': sum(right.values())}
            for tail, (left, right) in sorted(groups.items())
            if len(left) == len(right) == 1
            and min(sum(left.values()), sum(right.values())) >= minimum]


def split_sources(rows):
    """Repeated two-to-one tail evidence conflicts with a single injective map.

    This is a calibrated diagnostic, not a proof that the words are identical.
    Both competing initial forms and the interior form must repeat >=2 times.
    Three distinct tails must independently expose the same source pair.
    """
    groups = defaultdict(lambda: [Counter(), Counter()])
    for r in rows:
        w = r['word']
        if 3 <= len(w) <= 12 and (r['initial'] or not r['last']):
            groups[tuple(w[1:])][0 if r['initial'] else 1][w[0]] += 1
    evidence = defaultdict(list)
    for tail, (left, right) in sorted(groups.items()):
        if len(right) != 1 or sum(right.values()) < 2:
            continue
        ss = sorted(s for s, n in left.items() if n >= 2)
        for i, s in enumerate(ss):
            for t in ss[i+1:]:
                evidence[s, t].append({'tail': list(tail),
                                        'interior': next(iter(right))})
    return [{'sources': list(pair), 'tails': tails}
            for pair, tails in sorted(evidence.items()) if len(tails) >= 3]


def consensus(aa, minimum_support):
    votes = defaultdict(Counter)
    for a in aa:
        votes[a['source']][a['target']] += 1
    candidates = {}
    for s, counts in sorted(votes.items()):
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        t, n = ranked[0]
        # At least 80% of distinct tails. Counts of repeated tokens are not votes.
        if n >= minimum_support and 5 * n >= 4 * sum(counts.values()):
            candidates[s] = t
    multiplicity = Counter(candidates.values())
    mapping = {s: t for s, t in candidates.items() if multiplicity[t] == 1}
    return mapping, {s: dict(sorted(v.items())) for s, v in sorted(votes.items())}


def fit(rows):
    aa = anchors(rows, 2)
    mapping, votes = consensus(aa, 3)
    return {'anchors': aa, 'votes': votes, 'candidate_map': mapping,
            'split_source_evidence': split_sources(rows)}


def witness(model, rows):
    aa = anchors(rows, 1)
    separate, votes = consensus(aa, 3)
    mapping = model['candidate_map']
    conflicts = {s: {'fit': t, 'witness': separate[s]}
                 for s, t in mapping.items() if s in separate and separate[s] != t}
    validated = {s: t for s, t in mapping.items() if separate.get(s) == t}
    initial = [r for r in rows if r['initial']]
    covered = sum(r['word'][0] in validated for r in initial)
    enough = len(validated) >= 3 and bool(initial) and 4 * covered >= len(initial)
    splits = split_sources(rows)
    split_rejection = bool(model['split_source_evidence'] or splits)
    allowed = not conflicts and enough and not split_rejection
    return {'witness_anchors': aa, 'votes': votes, 'independent_map': separate,
            'conflicts': conflicts, 'supported_map': validated,
            'split_source_evidence': splits,
            'authorized_map': validated if allowed else {}, 'authorized': allowed,
            'initial_tokens': len(initial), 'covered_initial_tokens': covered,
            'reason': 'repeated_split_sources' if split_rejection else
                      'independent_conflict' if conflicts else
                      'insufficient_support_or_coverage' if not enough else
                      'supported_partial_normalization'}


def predict(authorization, rows):
    mapping = authorization['authorized_map']
    return [{'id': r['id'], 'input': r['word'],
             'normalized': [mapping[r['word'][0]], *r['word'][1:]]
             if r['word'][0] in mapping else None}
            for r in rows if r['initial']]
