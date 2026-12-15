"""Independent numerical audit of fixed-key manuscript transfer.

No imports from the evaluators and no Java execution. Source transcription,
folio selection and Markov generation are covered by a separate source audit.
The score below uses a streaming valid-window scan rather than the evaluator's
grouped window counter. A question mark resets the window completely.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / name).read_text())


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a, b, label):
    require(math.isclose(a, b, rel_tol=1e-11, abs_tol=1e-5), (label, a, b))


def measure(decoded, fivegram_counts, alphabet_size):
    """Mean CTTS log-count score divided by scaled monogram concentration."""
    counts = Counter()
    suffix = ''
    contributions = []
    run_lengths = []
    run_length = 0
    for letter in decoded:
        if letter == '?':
            suffix = ''
            run_lengths.append(run_length)
            run_length = 0
            continue
        counts[letter] += 1
        run_length += 1
        suffix = (suffix + letter)[-5:]
        if len(suffix) == 5:
            contributions.append(math.log1p(fivegram_counts.get(suffix, 0)))
    run_lengths.append(run_length)
    windows = len(contributions)
    # Second, independent check that no 5-window crossed a question mark.
    require(windows == sum(max(0, n - 4) for n in run_lengths), 'window partition identity')
    known = sum(counts.values())
    score = 0.0
    if known and windows:
        concentration = alphabet_size * sum(n * n for n in counts.values()) / (known * known)
        score = (1e7 * math.fsum(contributions) / windows) / concentration
    return {'score': score, 'coverage': known / len(decoded) if decoded else 0.0,
            'valid_windows': windows, 'units': len(decoded), 'unknown_units': len(decoded) - known}


def toys():
    reference = Counter({'abcde': 2, 'fghij': 3})
    a = measure('abcde?fghij', reference, 10)
    require(a['valid_windows'] == 2 and a['unknown_units'] == 1
            and a['coverage'] == 10 / 11, 'internal unknown')
    close(a['score'], 1e7 * (math.log(3) + math.log(4)) / 2, 'toy known score')
    b = measure('?abcde??fghij?', reference, 10)
    require(b['valid_windows'] == 2 and b['coverage'] == 10 / 14, 'edge and adjacent unknowns')
    close(a['score'], b['score'], 'unknowns affect coverage, not intact windows')
    require(measure('abcd?efghi', reference, 10)['valid_windows'] == 1, 'partial runs')
    require(measure('a?b?c?d?e', reference, 5)['score'] == 0, 'all windows broken')
    require(measure('?????', reference, 5)['coverage'] == 0, 'all unknown')
    require(measure('zzzzz', reference, 5)['score'] == 0, 'unseen gram')
    close(measure('aaaaa', {'aaaaa': 1}, 1)['score'], 1e7 * math.log(2), 'monogram denominator')
    return 7


def main():
    require((ROOT / 'results/MANUSCRIPT_SUMMARY.json').exists(), 'Wait for completed manuscript evaluation')
    frozen_counts = {}
    for manifest in ('FREEZE.json', 'MANUSCRIPT_FREEZE.json'):
        entries = read(manifest)['files']
        for name, expected in entries.items():
            require(sha(ROOT / name) == expected, manifest + ': ' + name)
        frozen_counts[manifest] = len(entries)
    require(frozen_counts == {'FREEZE.json': 52, 'MANUSCRIPT_FREEZE.json': 34}, 'freeze file counts')
    original_freeze = read('MANUSCRIPT_FREEZE_v1.json')['files']
    current_freeze = read('MANUSCRIPT_FREEZE.json')['files']
    changed = sorted(k for k in original_freeze if original_freeze[k] != current_freeze.get(k))
    added = sorted(set(current_freeze) - set(original_freeze))
    require(changed == ['src/manuscript_run.py']
            and added == ['MANUSCRIPT_FREEZE_v1.json', 'STARTUP_CORRECTION.md'],
            'startup correction manifest scope')
    spec = read('MANUSCRIPT_PROTOCOL.json')
    cases = read('data/MANUSCRIPT_CASES.json')
    selected = {r['sample']: r for r in read('data/MANUSCRIPT_SELECTION.json')['samples']}
    outputs = read('results/MANUSCRIPT_OUTPUTS.json')
    summary = read('results/MANUSCRIPT_SUMMARY.json')
    rows = {r['id']: r for r in outputs['rows']}
    sealed = {r['id']: r for r in read('results/manuscript_solver/RUN.json')['outputs']}
    require(len(cases) == len(rows) == len(sealed) == 16, 'sixteen complete solver cases')
    require(set(rows) == set(sealed) == {c['id'] for c in cases}, 'complete case identities')
    require(outputs['status'] == summary['status'] == 'NOT_TRANSLATION'
            and summary['translation_validated'] is False, 'output interpretation labels')

    references, dimensions, floors, calibration_scores, caps = {}, {}, {}, {}, {}
    control_cases = read('data/CASES.json')
    for language in ('latin', 'italian'):
        reference = (ROOT / 'data' / (language + '_reference.txt')).read_text()
        references[language] = Counter(reference[i:i + 5] for i in range(len(reference) - 4))
        dimensions[language] = len(set(reference))
        counts = Counter(reference)
        ranking = sorted(counts, key=lambda c: (c not in 'aeiouv', -counts[c], c))
        caps[language] = dict(zip(ranking, [3] * 10 + [2] * 8 + [1] * 8))
        scores = {}
        for case in control_cases:
            if case['language'] != language:
                continue
            truth = read('data/controls/' + case['id'] + '/truth.json')
            scores[case['id']] = measure(truth['transfer'], references[language], dimensions[language])['score']
        require(len(scores) == 4, 'four true calibration transfer scores per language')
        floors[language] = min(scores.values())
        close(floors[language], spec['exploratory_score_floor'][language], 'frozen calibration floor')
        calibration_scores[language] = scores

    audit_rows = []
    indexed = {}
    max_java_error = 0.0
    for case in cases:
        name, language = case['id'], case['language']
        path = ROOT / 'results/manuscript_solver' / (name + '.json')
        require(sha(path) == sealed[name]['sha256'], 'sealed output: ' + name)
        result = json.loads(path.read_text())
        published = rows[name]
        sample = selected[case['sample']]
        key = result['key']
        require(result['language'] == language.upper() and result['seed'] == case['solver_seed']
                and result['restarts'] == 6 and result['rounds'] == 250 and case['max_homophones'] == 3,
                'fixed solver budget and language: ' + name)
        require(published['key'] == key and published['score_calls'] == result['score_calls'], 'recorded key and calls')
        for field in ('sample', 'family', 'language'):
            require(published[field] == case[field], 'output metadata: ' + field)
        require(all(value in caps[language] or value == '?' for value in key.values()), 'output alphabet')
        assigned_counts = Counter(key.values())
        require(all(n <= caps[language][c] for c, n in assigned_counts.items() if c != '?'), 'homophone capacities')
        rendered = {sample['symbol_to_unit'][symbol]: letter for symbol, letter in key.items()}
        require(rendered == published['unit_key_NOT_VALIDATED'], 'mapping to actual transcription units')
        inputs = ROOT / case['input_directory']
        fitting_symbols = (inputs / 'fit.txt').read_text().split()
        require(set(key) == set(fitting_symbols) and len(set(key)) == case['fit_types'], 'fit-only key domain')
        audited = {'id': name, 'sample': case['sample'], 'family': case['family'], 'language': language,
                   'key_types': len(key), 'score_calls_from_sealed_output': result['score_calls']}
        for part in ('fit', 'transfer', 'transfer_IT'):
            input_file = inputs / (part + '.txt')
            if not input_file.exists():
                require(part not in published, 'no fabricated transfer counterpart')
                continue
            symbols = input_file.read_text().split()
            decoded = ''.join(key[s] if s in key else '?' for s in symbols)
            actual = measure(decoded, references[language], dimensions[language])
            expected = published[part]
            require(expected['decoded_NOT_TRANSLATION'] == decoded, 'same key on ' + name + '/' + part)
            for field in ('coverage', 'valid_windows', 'units'):
                require(actual[field] == expected[field], name + '/' + part + '/' + field)
            close(actual['score'], expected['score'], name + '/' + part + '/score')
            if part in ('fit', 'transfer'):
                require(len(symbols) == case[part + '_length'], 'input lengths')
            if part == 'fit':
                require(decoded == result['fit_decoded'], 'fit mapping output')
                close(actual['score'], result['score'], 'Java best score')
                max_java_error = max(max_java_error, abs(actual['score'] - result['score']))
            if part == 'transfer':
                unseen = sorted(set(symbols) - set(key))
                unseen_units = sorted(sample['symbol_to_unit'][s] for s in unseen)
                require(unseen_units == sorted(case['transfer_unseen']), 'unseen transfer units')
            audited[part] = actual
        if case['family'] == 'manuscript':
            for part in ('fit', 'transfer', 'transfer_IT'):
                require(audited[part]['units'] == sample[part + '_units'], 'selection unit count')
        indexed[(case['sample'], case['family'], language)] = audited
        audit_rows.append(audited)

    comparisons = []
    published_comparisons = {(r['sample'], r['language']): r for r in summary['comparisons']}
    for sample in selected:
        for language in ('latin', 'italian'):
            actual = indexed[(sample, 'manuscript', language)]
            generated = indexed[(sample, 'markov2', language)]
            require(actual['fit']['units'] == generated['fit']['units']
                    and actual['transfer']['units'] == generated['transfer']['units'], 'matched comparison lengths')
            coverage_ok = actual['transfer']['coverage'] >= .95
            floor_ok = actual['transfer']['score'] >= floors[language]
            generated_ok = actual['transfer']['score'] > generated['transfer']['score']
            passed = coverage_ok and floor_ok and generated_ok
            pub = published_comparisons[(sample, language)]
            close(pub['manuscript_transfer_score'], actual['transfer']['score'], 'comparison manuscript score')
            close(pub['generated_transfer_score'], generated['transfer']['score'], 'comparison generated score')
            close(pub['calibration_floor'], floors[language], 'comparison floor')
            close(pub['IT_score'], actual['transfer_IT']['score'], 'comparison IT score')
            require(pub['transfer_coverage'] == actual['transfer']['coverage']
                    and pub['IT_coverage'] == actual['transfer_IT']['coverage']
                    and pub['passes_exploratory_screen'] == passed, 'comparison decisions')
            comparisons.append({'sample': sample, 'language': language, 'coverage_pass': coverage_ok,
                                'calibration_floor_pass': floor_ok, 'generated_comparison_pass': generated_ok,
                                'passes_exploratory_screen': passed,
                                'manuscript_transfer_score': actual['transfer']['score'],
                                'generated_transfer_score': generated['transfer']['score'],
                                'calibration_floor': floors[language]})
    require(len(comparisons) == len(published_comparisons) == 8 and summary['fits'] == 16,
            'eight comparisons for sixteen searches')
    require(summary['screen_pass_count'] == sum(r['passes_exploratory_screen'] for r in comparisons),
            'summary screen pass count')
    report = {
        'status': 'PASS', 'method': 'Independent streaming 5-gram scoring; fixed-key decoding and comparisons',
        'java_executed': False, 'evaluators_imported': False, 'frozen_hash_counts': frozen_counts,
        'startup_correction_scope': {'changed': changed, 'added': added},
        'toy_tests_passed': toys(), 'sealed_solver_outputs': len(sealed),
        'decoded_parts_verified': sum(sum(part in r for part in ('fit', 'transfer', 'transfer_IT')) for r in audit_rows),
        'maximum_absolute_fit_score_difference_from_java': max_java_error,
        'calibration_transfer_scores': calibration_scores, 'floors': floors,
        'rows': audit_rows, 'comparisons': comparisons,
        'screen_pass_count': sum(r['passes_exploratory_screen'] for r in comparisons),
        'translation_validated': False,
        'verified_result_hashes': {name: sha(ROOT / 'results' / name)
                                   for name in ('MANUSCRIPT_OUTPUTS.json', 'MANUSCRIPT_SUMMARY.json')},
        'limits': [
            'No semantic truth exists for the manuscript: scores are compatibility measures, not accuracy.',
            'Source parsing, folio selection and Markov generation are delegated to a separate audit.',
            'Four generated streams are each reused for two language comparisons; there is no global p-value.',
            'A failed screen does not prove no message or exclude other cipher, script or language families.',
            'Solver search traces and score-call counts are not independently rerun by this numerical verifier.',
            'IT is sensitivity of the same loci to transcription, not an independent manuscript sample.',
            'Calibration floors derive from only four transfer controls per known language.'
        ]}
    (ROOT / 'results/MANUSCRIPT_VERIFICATION.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'sealed_solver_outputs', 'decoded_parts_verified',
                                            'screen_pass_count', 'translation_validated')}))


if __name__ == '__main__':
    main()
