"""Independent finite composition enumerator; no import from equations.py or study.py."""
from collections import Counter
from functools import lru_cache
import itertools
import json
import re
from PIL import Image
from data import ROOT, frozen, read, save, sha


def signature(rule):
    return json.dumps(rule, sort_keys=True)


def legal(mapping):
    codes = list(mapping.values())
    return all(a != b and not a.startswith(b) and not b.startswith(a)
               for a, b in itertools.combinations(codes, 2))


@lru_cache(None)
def local_maps(plain, cipher):
    found = {}
    for lengths in itertools.product(range(1, 4), repeat=len(plain)):
        if sum(lengths) != len(cipher):
            continue
        mapping, pos = {}, 0
        valid = True
        for letter, length in zip(plain, lengths):
            code = cipher[pos:pos + length]
            pos += length
            if letter in mapping and mapping[letter] != code:
                valid = False
                break
            mapping[letter] = code
        if valid and legal(mapping):
            found[json.dumps(mapping, sort_keys=True)] = mapping
    return tuple(found.values())


@lru_cache(None)
def exhaustive(pairs):
    found = {}
    for direction in [1, -1]:
        oriented = [(p, c[::direction]) for p, c in pairs]
        for size in range(3):
            suffix = oriented[0][1][-size:] if size else ''
            if any(not c.endswith(suffix) or not len(p) <= len(c) - size <= 3 * len(p) for p, c in oriented):
                continue
            candidates = [{}]
            for plain, cipher in oriented:
                body = cipher[:-size] if size else cipher
                new = {}
                for old in candidates:
                    for local in local_maps(plain, body):
                        if any(letter in old and old[letter] != code for letter, code in local.items()):
                            continue
                        merged = dict(old, **local)
                        if legal(merged):
                            new[json.dumps(merged, sort_keys=True)] = merged
                candidates = list(new.values())
                if not candidates:
                    break
            for mapping in candidates:
                rule = {'direction': direction, 'suffix': suffix, 'code': dict(sorted(mapping.items()))}
                found[signature(rule)] = rule
    return tuple(found[k] for k in sorted(found))


def classify(models):
    return 'inconsistent' if not models else 'unique_on_covered_letters' if len(models) == 1 else 'ambiguous'


def independent_decode(text, rule):
    outputs, errors, all_groups = [], [], []
    for wi, raw in enumerate(text.split()):
        word = raw[::rule['direction']]
        suffix = rule['suffix']
        if suffix:
            if not word.endswith(suffix):
                outputs.append('?')
                errors.append([wi, 'suffix'])
                all_groups.append([])
                continue
            word = word[:-len(suffix)]
        letters, groups, pos = [], [], 0
        while pos < len(word):
            choices = [(letter, code) for letter, code in rule['code'].items() if word[pos:].startswith(code)]
            if not choices:
                letters.append('?')
                errors.append([wi, 'unknown_code', pos])
                break
            assert len(choices) == 1
            letter, code = choices[0]
            letters.append(letter)
            groups.append(code)
            pos += len(code)
        outputs.append(''.join(letters))
        all_groups.append(groups)
    return {'text': ' '.join(outputs), 'errors': errors, 'groups': all_groups}


def source_rows(source, all_star_labels=False):
    records = []
    for number, line in enumerate((ROOT / 'sources' / (source + '.txt')).read_text().splitlines(), 1):
        match = re.fullmatch(r'<(f68r[123]\.\d+),([^>]+)>\s+(.+)', line)
        if not match:
            continue
        locus, kind, raw = match.groups()
        if (all_star_labels and kind[1:] == 'Ls') or kind == '@Ls':
            records.append({'source': source, 'source_line': number, 'locus': locus,
                            'kind': kind, 'raw': raw, 'line': line})
    return records


def projection(source, variant, rule, anchors, all_star_labels=False):
    result = []
    for row in source_rows(source, all_star_labels):
        row = dict(row, variant_fit=variant, anchor_locus=row['locus'] in {a['locus'] for a in anchors},
                   boundary='conditional_transliteration_not_translation')
        tokens = row['raw'].split('.')
        if not all(token and all('a' <= c <= 'z' for c in token) for token in tokens):
            row.update({'status': 'unsupported_markup', 'decoded': None})
        else:
            out = independent_decode(' '.join(tokens), rule)
            row.update({'status': 'unknown_code' if out['errors'] else 'complete_literal', 'decoded': out})
        result.append(row)
    return result


def verify():
    frozen()
    anchors = read(ROOT / 'ANCHORS.json')['anchors']
    for source in read(ROOT / 'SOURCES.json')['records']:
        path = ROOT / source['file']
        assert sha(path) == source['sha256'] and path.stat().st_size == source['bytes']
    for anchor in anchors:
        seen = set()
        for witness in anchor['witnesses']:
            name = witness['source'] if witness['source'].endswith('.txt') else witness['source'] + '.txt'
            line = (ROOT / 'sources' / name).read_text().splitlines()[witness['source_line'] - 1]
            assert line == witness['line']
            value = line.split('>', 1)[1].strip()
            if ';' in line.split('>')[0]:
                value = value.split('=')[0]
                if anchor['id'] == 'B':
                    value = value.rsplit('{star}', 1)[1]
                value = ''.join(c for c in value if c != '!')
            elif anchor['id'] == 'B':
                value = value.rsplit('<->', 1)[1]
            assert value == witness['normalized']
            seen.add(value)
        assert seen == {f['text'] for f in anchor['forms']}
        for form in anchor['forms']:
            assert form['witness_indices'] == [i for i, w in enumerate(anchor['witnesses']) if w['normalized'] == form['text']]
        crop = anchor['image']
        original = Image.open(ROOT / crop['source'])
        assert list(original.size) == crop['size']
        expected = original.crop(crop['bbox_xyxy']).rotate(crop['display_rotation_degrees'])
        actual = Image.open(ROOT / crop['crop'])
        assert expected.size == actual.size and expected.tobytes() == actual.tobytes()
    defs = []
    for forms in itertools.product(*(a['forms'] for a in anchors)):
        indices = [next(i for i, f in enumerate(a['forms']) if f == form) for a, form in zip(anchors, forms)]
        vid = ''.join(a['id'] + str(i) for a, i in zip(anchors[:3], indices[:3]))
        defs.append((vid, [f['text'] for f in forms]))
    checked = []

    def check_result(actual, pairs):
        possibilities = exhaustive(tuple((p['plain'], p['cipher']) for p in pairs))
        status = classify(possibilities)
        assert actual['status'] == status, (pairs, actual, possibilities)
        assert actual['covered_letters'] == sorted(set(''.join(p['plain'] for p in pairs)))
        assert actual['complete_search'] == (len(possibilities) < 2)
        assert len(actual['models']) == min(2, len(possibilities))
        assert len({signature(m) for m in actual['models']}) == len(actual['models'])
        assert all(signature(m) in {signature(p) for p in possibilities} for m in actual['models'])
        checked.append({'status': status, 'all_models_count': len(possibilities)})
        return possibilities

    fit_rows = read(ROOT / 'results/fits.json')
    assignment_rows = read(ROOT / 'results/assignments.json')
    omission_rows = read(ROOT / 'results/omissions.json')
    assert len(fit_rows) == 8 and len(assignment_rows) == 960 and len(omission_rows) == 40
    expected_projections, all_fits, all_assignments, all_omissions = [], {}, {}, {}
    for vi, (vid, forms) in enumerate(defs):
        pp = [{'id': a['id'], 'plain': a['proposed'], 'cipher': c} for a, c in zip(anchors, forms)]
        row = fit_rows[vi]
        assert row['variant'] == {'id': vid, 'forms': forms} and row['pairs'] == pp
        models = check_result(row['fit'], pp)
        all_fits[vid] = classify(models)
        if len(models) == 1:
            for source in ['ZL', 'IT']:
                expected_projections.extend(projection(source, vid, models[0], anchors))
        statuses = []
        for pi, perm in enumerate(itertools.permutations(range(5))):
            row = assignment_rows[vi * 120 + pi]
            pairs = [{'id': a['id'], 'plain': anchors[j]['proposed'], 'cipher': form} for a, j, form in zip(anchors, perm, forms)]
            assert row['variant'] == vid and row['assignment'] == list(perm) and row['pairs'] == pairs
            assert row['published_assignment'] == (perm == tuple(range(5)))
            statuses.append(classify(check_result(row['fit'], pairs)))
        all_assignments[vid] = dict(sorted(Counter(statuses).items()))
        statuses, matches = [], 0
        for i in range(5):
            row = omission_rows[vi * 5 + i]
            training = pp[:i] + pp[i + 1:]
            assert row['variant'] == vid and row['omitted_anchor'] == anchors[i]['id']
            assert row['training'] == training and row['held'] == pp[i]
            models = check_result(row['fit'], training)
            statuses.append(classify(models))
            unseen = sorted(set(pp[i]['plain']) - {c for p in training for c in p['plain']})
            assert row['letters_missing_from_training'] == unseen
            out = independent_decode(pp[i]['cipher'], models[0]) if len(models) == 1 else None
            assert row['prediction'] == out
            match = out is not None and not out['errors'] and out['text'] == pp[i]['plain']
            assert row['matches_claim_without_completion'] == match
            matches += match
        all_omissions[vid] = {'fit_statuses': dict(sorted(Counter(statuses).items())), 'exact_claim_predictions': matches}
    singles = read(ROOT / 'results/single_pairs.json')
    expected_singles = [(a['id'], {'plain': a['proposed'], 'cipher': f['text']}) for a in anchors for f in a['forms']]
    assert len(singles) == len(expected_singles)
    for row, (letter, pair) in zip(singles, expected_singles):
        assert row['anchor'] == letter and row['pair'] == pair
        check_result(row['fit'], [pair])
    assert read(ROOT / 'results/projections.json') == expected_projections
    summary = read(ROOT / 'results/SUMMARY.json')
    assert summary['variant_count'] == 8 and summary['assignment_count'] == 960 and summary['omissions_count'] == 40
    assert summary['published_fit_statuses'] == dict(sorted(Counter(all_fits.values()).items()))
    assert summary['compatible_published_variants'] == [v for v, s in all_fits.items() if s != 'inconsistent']
    assert summary['assignments_by_variant'] == all_assignments and summary['omissions_by_variant'] == all_omissions
    projection_counts = []
    for vid in sorted({r['variant_fit'] for r in expected_projections}):
        for source in ['ZL', 'IT']:
            rows = [r for r in expected_projections if r['variant_fit'] == vid and r['source'] == source]
            projection_counts.append({'variant': vid, 'source': source,
                                      'counts': dict(sorted(Counter(r['status'] for r in rows).items())),
                                      'complete_outside_anchors': sum(r['status'] == 'complete_literal' and not r['anchor_locus'] for r in rows)})
    assert summary['projection_counts'] == projection_counts
    assert summary['historical_validation'] is False and summary['new_plaintext_verified'] is False
    assert summary['selected_historical_transcription'] is None and summary['language_identified'] is None
    from checks import run
    assert run() == read(ROOT / 'development/checks.json')
    result = {'passed': True, 'frozen_files': len(read(ROOT / 'FREEZE.json')['files']),
              'source_and_native_crop_checks': 5, 'finite_equation_cases': len(checked),
              'exhaustive_statuses': dict(sorted(Counter(c['status'] for c in checked).items())),
              'largest_complete_model_set': max(c['all_models_count'] for c in checked),
              'projection_rows_checked': len(expected_projections), 'all_summary_counts_checked': True,
              'independence': 'different enumerator and decoder; same operator, not external replication'}
    save(ROOT / 'results/verification.json', result)
    print(result)


if __name__ == '__main__':
    verify()
