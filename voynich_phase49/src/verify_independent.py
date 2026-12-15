"""Independent Phase49 audit; does not import evaluator or execute Java.

Reconstructs references from raw resources, target slices from inherited words,
capacity vectors, seeded cipher generation, decipherments and the 5-gram score.
The sparse grouped-score formula differs from CTTS's dense sequential scorer.
Only this script and results/INDEPENDENT_VERIFICATION.json are audit outputs.
"""
from collections import Counter
from pathlib import Path
import csv
import gzip
import hashlib
import itertools
import json
import math
import random

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / name).read_text())


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def approximate(a, b, label):
    require(math.isclose(a, b, rel_tol=1e-11, abs_tol=1e-5), (label, a, b))


def substitute(text, language):
    substitutions = dict(u='v', w='v', j='i', y='i', z='s')
    if language == 'latin':
        substitutions['k'] = 'c'
    return ''.join(substitutions.get(c, c) for c in text)


def squeeze(text):
    return ''.join(c for c, _ in itertools.groupby(text))


def reference_from_source(language):
    """Port normalization independently, including the source's line joining.

    Java removes tabs/newlines by splitting, without inserting a separator.
    Its padded read buffer adds trailing nonletters, equivalent to one space.
    Duplicate removal happens before space removal, so doubles across words
    survive. This is deliberately not generic Unicode transliteration.
    """
    raw = (ROOT / 'sources/upstream/src/main/resources' / (language + '.txt')).read_bytes()
    require(len(raw) < 10_000_000, 'reference must fit original read buffer')
    alphabet = 'abcdefghijklmnopqrstuvwxyzàáãåάąäâªªçčðďλěêèéęëįîìíïłňńñöøòóôőõθº°ǫφþřŕš§ťüúűùûů×ýżžź'
    values = 'abcdefghijklmnopqrstuvwxyzaaaaaaaaaaccdddeeeeeeiiiiilnnnooooooooooopprrsstuuuuuuxyzzz'
    require(len(alphabet) == len(values), 'raw language table dimensions')
    translit = {c: values[alphabet.index(c)] for c in alphabet}
    # Tabs/newlines vanish; all other nonletters delimit words.
    text = raw.decode('utf-8').replace('\t', '').replace('\n', '').lower()
    mapped = ''.join(translit.get(c, 'ss' if c == 'ß' else ' ') for c in text)
    normalized = squeeze(substitute(mapped, language)).replace(' ', '')
    require(normalized == (ROOT / 'data' / (language + '_reference.txt')).read_text(),
            language + ': raw reference normalization')
    return normalized


def capacities(reference, maximum):
    counts = Counter(reference)
    # Stable alphabetical tie break reproduces the sorting of the public solver.
    ranked = sorted(counts, key=lambda c: (c not in 'aeiouv', -counts[c], c))
    sizes = [1] * 26 if maximum == 1 else [3] * 10 + [2] * 8 + [1] * 8
    return dict(zip(ranked, sizes))


def character_score(text, reference_counts, dimension):
    """Independent grouped formula: 10^7 mean(log(1+n5)) / (d sum f1^2)."""
    valid = Counter(c for c in text if c != '?')
    grams = Counter(text[i:i + 5] for i in range(max(0, len(text) - 4))
                    if '?' not in text[i:i + 5])
    total = sum(valid.values())
    windows = sum(grams.values())
    if not total or not windows:
        return 0.0
    numerator = math.fsum(multiplicity * math.log1p(reference_counts[gram])
                          for gram, multiplicity in grams.items())
    sum_squares = sum(n * n for n in valid.values())
    return 10_000_000.0 * numerator * total * total / (windows * dimension * sum_squares)


def metrics(actual, expected):
    require(len(actual) == len(expected), 'equal character lengths')
    errors = [i for i, pair in enumerate(zip(actual, expected)) if pair[0] != pair[1]]
    return {'characters': len(expected), 'correct': len(expected) - len(errors),
            'accuracy': (len(expected) - len(errors)) / len(expected),
            'error_positions': errors}


def main():
    require((ROOT / 'results/EVALUATION.json').exists(), 'Wait for evaluation before audit')
    frozen = read('FREEZE.json')
    for name, expected in frozen['files'].items():
        require(digest((ROOT / name).read_bytes()) == expected, 'frozen hash: ' + name)
    require(len(frozen['files']) == 52, '52 frozen files')
    upstream = read('sources/UPSTREAM.json')
    for entry in upstream['files']:
        blob = (ROOT / 'sources/upstream' / entry['path']).read_bytes()
        git = hashlib.sha1(b'blob ' + str(len(blob)).encode() + b'\0' + blob).hexdigest()
        require(len(blob) == entry['size'] and git == entry['sha'], 'Git blob: ' + entry['path'])

    spec = read('PROTOCOL.json')
    require(spec['core']['ngrams'] == 5 and spec['core']['restarts'] == 6
            and spec['core']['rounds_per_restart'] == 250, 'frozen search budget')
    cases = read('data/CASES.json')
    published = {r['id']: r for r in read('results/EVALUATION.json')['rows']}
    runs = {r['id']: r for r in read('results/solver/RUN.json')['outputs']}
    require(len(cases) == len(published) == len(runs) == 8, 'eight complete cases')
    require(read('results/solver/RUN.json')['truth_supplied'] is False, 'declared input isolation')
    # Static inspection only: neither wrapper nor subprocess command reads truth.
    harness = (ROOT / 'src/AuditHarness.java').read_text()
    require('truth.json' not in harness and 'Arrays.fill(forced,-1)' in harness
            and 'parameters.ignoreCurrentKey=true' in harness, 'wrapper isolation and unlocked key')
    runner = (ROOT / 'src/run.py').read_text()
    require("/'fit.txt'" in runner and 'truth.json' not in runner and 'transfer.txt' not in runner,
            'runner supplies fitting ciphertext only')

    provenance = read('sources/TARGET_PROVENANCE.json')
    inherited = provenance['inherited_source_record']
    inherited_blob = gzip.decompress((ROOT.parent / inherited['stored_path']).read_bytes())
    require(digest(inherited_blob) == inherited['sha256'], 'inherited phase10 raw source')
    original = {row['case']: row for row in json.loads(inherited_blob)}
    references, targets, reference_stats, language_audit = {}, {}, {}, {}
    for language in ('latin', 'italian'):
        provenance_row = provenance['targets'][language]
        words = [w for line in original[provenance_row['phase10_case']]['lines']
                 for w in line['words'] if w]
        word_file = (ROOT / 'sources' / (language + '_target_words.txt')).read_bytes()
        require(word_file == (' '.join(words) + '\n').encode(), 'inherited words: ' + language)
        require(digest(word_file) == provenance_row['source_words_sha256'], 'target provenance hash')
        target = ''.join(squeeze(substitute(word, language)) for word in words)
        require(len(words) == provenance_row['words'] and len(target) == provenance_row['normalized_characters'],
                'target counts: ' + language)
        reference = reference_from_source(language)
        counts = Counter(reference)
        with (ROOT / 'data' / (language + '_reference.tsv')).open() as handle:
            rows = list(csv.DictReader(handle, delimiter='\t'))
        require([r['letter'] for r in rows] == sorted(counts), 'reference alphabet order')
        cap1, cap3 = capacities(reference, 1), capacities(reference, 3)
        for row in rows:
            c = row['letter']
            require(int(row['count']) == counts[c] and int(row['capacity1']) == cap1[c]
                    and int(row['capacity3']) == cap3[c], 'reference metadata: ' + c)
        require(set(cap3.values()) == {1, 2, 3}, 'nonuniform capacities')
        references[language], targets[language] = reference, target
        reference_stats[language] = Counter(reference[i:i + 5] for i in range(len(reference) - 4))
        language_audit[language] = {
            'reference_characters': len(reference), 'reference_types': len(counts),
            'target_words': len(words), 'target_characters': len(target),
            'capacity1': dict(sorted(cap1.items())), 'capacity3': dict(sorted(cap3.items())),
            'capacity3_total_symbols': sum(cap3.values())}

    # Hand-computable tests for unseen grams, short input, unknown breaks and IC.
    approximate(character_score('aaaaa', Counter({'aaaaa': 1}), 1), 1e7 * math.log(2), 'toy repeated')
    approximate(character_score('abcde', Counter({'abcde': 2}), 5), 1e7 * math.log(3), 'toy balanced')
    require(character_score('abc?de', Counter({'abcde': 2}), 5) == 0, 'unknown breaks grams')
    require(character_score('abcd', Counter(), 5) == 0, 'short input')
    require(character_score('abcde', Counter(), 5) == 0, 'unseen gram has zero score')

    computed = []
    for li, language in enumerate(('latin', 'italian')):
        target, reference = targets[language], references[language]
        alphabet = sorted(set(reference))
        ref80 = {reference[i:i + 80] for i in range(len(reference) - 79)}
        occupied = set()
        for ci, (maximum, length) in enumerate(((1, 1000), (1, 3000), (3, 1000), (3, 3000))):
            name = f'{language}_h{maximum}_n{length}'
            case = next(c for c in cases if c['id'] == name)
            truth = read('data/controls/' + name + '/truth.json')
            output_path = 'results/solver/' + name + '.json'
            result = read(output_path)
            require(digest((ROOT / output_path).read_bytes()) == runs[name]['output_sha256']
                    and runs[name]['exit_code'] == 0, 'sealed solver output: ' + name)
            fit_start = ci * (len(target) // 4) + 100
            transfer_start = fit_start + length + 250
            slices = {'fit': target[fit_start:fit_start + length],
                      'transfer': target[transfer_start:transfer_start + 1000]}
            require(truth['fit_start'] == fit_start and truth['transfer_start'] == transfer_start,
                    'quarter selection: ' + name)
            require(transfer_start + 1000 <= (ci + 1) * (len(target) // 4), 'quarter boundary')
            used = set(range(fit_start, fit_start + length)) | set(range(transfer_start, transfer_start + 1000))
            require(not occupied.intersection(used), 'disjoint target passages')
            occupied.update(used)
            caps = capacities(reference, maximum)
            require(truth['capacity_per_letter'] == caps, 'true-key capacities')
            seed = 49000 + li * 100 + ci
            require(seed == truth['seed'] == case['generation_seed'], 'generation seed')
            rng = random.Random(seed)
            shuffled = [f'c{i:03d}' for i in range(sum(caps.values()))]
            rng.shuffle(shuffled)
            expanded_alphabet = [c for c in alphabet for _ in range(caps[c])]
            expected_key = dict(zip(shuffled, expanded_alphabet))
            require(expected_key == truth['key'], 'seeded hidden key: ' + name)
            groups = {c: [symbol for symbol in shuffled if expected_key[symbol] == c] for c in alphabet}
            ciphertexts, decoded, details = {}, {}, {}
            for split in ('fit', 'transfer'):
                plaintext = slices[split]
                require(plaintext == truth[split], 'source plaintext: ' + name + '/' + split)
                expected_tokens = [groups[c][rng.randrange(len(groups[c]))] for c in plaintext]
                actual_tokens = (ROOT / 'data/controls' / name / (split + '.txt')).read_text().split()
                require(actual_tokens == expected_tokens, 'seeded cipher: ' + name + '/' + split)
                overlap = sum(plaintext[i:i + 80] in ref80 for i in range(len(plaintext) - 79))
                require(overlap == 0 == case['reference_overlap_80grams'][split], '80gram overlap')
                ciphertexts[split] = actual_tokens
                decoded[split] = ''.join(result['key'].get(c, '?') for c in actual_tokens)
                details[split] = metrics(decoded[split], plaintext)
            observed = set(ciphertexts['fit'])
            unseen = sorted(set(ciphertexts['transfer']) - observed)
            require(set(result['key']) == observed and case['fit_types'] == len(observed)
                    and unseen == case['test_unseen_types'], 'observed mapping domain')
            require(result['language'] == language.upper() and result['seed'] == 59000 + li * 100 + ci
                    and result['seed'] == case['solver_seed'] and result['restarts'] == 6
                    and result['rounds'] == 250, 'solver parameters')
            require(result['fit_decoded'] == decoded['fit'], 'decoded fit matches mapping')
            assigned = Counter(result['key'].values())
            require(all(c in caps and count <= caps[c] for c, count in assigned.items()), 'candidate respects capacities')
            wrong_keys = {c: {'expected': expected_key[c], 'actual': result['key'][c]}
                          for c in sorted(observed) if result['key'][c] != expected_key[c]}
            candidate_score = character_score(decoded['fit'], reference_stats[language], len(alphabet))
            true_score = character_score(slices['fit'], reference_stats[language], len(alphabet))
            approximate(candidate_score, result['score'], name + ': Java score')
            pub = published[name]
            for split in ('fit', 'transfer'):
                for field in ('characters', 'correct', 'accuracy'):
                    require(details[split][field] == pub[split][field], name + ': accuracy ' + split)
                # All current cases are exact; independently checked full strings above.
                require(not details[split]['error_positions'] and pub[split]['errors'] == [], 'all errors checked')
            require(pub['decoded_transfer'] == decoded['transfer'], 'published transfer string')
            require(pub['key_types_observed'] == len(observed)
                    and pub['key_types_correct'] == len(observed) - len(wrong_keys)
                    and not wrong_keys and pub['key_errors'] == {}, 'published mapping accuracy')
            approximate(candidate_score, pub['candidate_score_python'], 'published candidate score')
            approximate(true_score, pub['true_key_score_python'], 'published truth score')
            require(pub['candidate_score_java'] == result['score'] and pub['score_calls'] == result['score_calls'],
                    'published runtime fields')
            passed = all(details[split]['accuracy'] >= .95 for split in ('fit', 'transfer'))
            require(pub['passed'] == passed and pub['true_key_scores_higher'] is False
                    and math.isclose(candidate_score, true_score), 'published score and gate decisions')
            computed.append({'id': name, 'fit': details['fit'], 'transfer': details['transfer'],
                             'observed_key_types': len(observed), 'correct_key_types': len(observed) - len(wrong_keys),
                             'unobserved_key_types': len(expected_key) - len(observed),
                             'transfer_unseen_types': unseen, 'candidate_score': candidate_score,
                             'true_key_score': true_score, 'java_score_difference': candidate_score - result['score'],
                             'score_calls': result['score_calls'], 'passed': passed})

    summary = {'cases': len(computed), 'passed': sum(r['passed'] for r in computed),
               'gate_passed': all(r['passed'] for r in computed),
               'fit_characters': sum(r['fit']['characters'] for r in computed),
               'fit_errors': sum(len(r['fit']['error_positions']) for r in computed),
               'transfer_characters': sum(r['transfer']['characters'] for r in computed),
               'transfer_errors': sum(len(r['transfer']['error_positions']) for r in computed),
               'observed_key_types_across_cases': sum(r['observed_key_types'] for r in computed),
               'correct_key_types_across_cases': sum(r['correct_key_types'] for r in computed)}
    published_summary = read('results/SUMMARY.json')
    for field in ('cases', 'passed', 'gate_passed', 'fit_characters', 'transfer_characters'):
        require(published_summary[field] == summary[field], 'summary field: ' + field)
    require(published_summary['fit_correct'] == summary['fit_characters'] - summary['fit_errors']
            and published_summary['transfer_correct'] == summary['transfer_characters'] - summary['transfer_errors'],
            'summary correct character totals')
    require(published_summary['status'] == 'NOT_TRANSLATION'
            and published_summary['manuscript_run'] is False
            and published_summary['translation_validated'] is False, 'summary scope flags')
    summary_rows = {r['id']: r for r in published_summary['rows']}
    require(set(summary_rows) == set(published), 'summary case set')
    for row in computed:
        published_row = summary_rows[row['id']]
        for field, value in [('passed', row['passed']), ('key_types_observed', row['observed_key_types']),
                             ('key_types_correct', row['correct_key_types']),
                             ('fit_accuracy', row['fit']['accuracy']), ('transfer_accuracy', row['transfer']['accuracy']),
                             ('true_key_scores_higher', False)]:
            require(published_row[field] == value, 'summary row: ' + row['id'] + '/' + field)
        approximate(published_row['candidate_score_python'], row['candidate_score'], 'summary candidate score')
        approximate(published_row['true_key_score_python'], row['true_key_score'], 'summary true score')

    verification = {
        'status': 'PASS', 'method': 'Independent Python reconstruction; no evaluator import or Java execution',
        'frozen_files_checked': len(frozen['files']), 'upstream_git_blobs_checked': len(upstream['files']),
        'generation_cases_reconstructed': len(computed), 'solver_outputs_hash_checked': len(runs),
        'reference_normalization_and_capacities': language_audit, 'score_toy_tests': 5,
        'evaluation_sha256': digest((ROOT / 'results/EVALUATION.json').read_bytes()),
        'summary_sha256': digest((ROOT / 'results/SUMMARY.json').read_bytes()),
        'rows': computed,
        'summary': summary,
        'limits': [
            'Mapping precision concerns observed symbol types, not unobserved secret symbols.',
            'Normalization removes information; accuracy is on normalized letters, not original orthography or spaces.',
            'Language and reference-derived homophone capacities are supplied; this is an informed cipher family.',
            'Static argument inspection supports input isolation; this verifier does not rerun or trace the optimizer.',
            'Phase10 provenance is checked against the archived source, not re-downloaded historical editions.',
            'Two languages and two target works do not validate unknown languages, arbitrary encodings or Voynich.',
            'Java score-call totals are read back from sealed outputs, not independently recounted by execution.'
        ]}
    output = ROOT / 'results/INDEPENDENT_VERIFICATION.json'
    output.write_text(json.dumps(verification, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(verification['summary'], sort_keys=True))


if __name__ == '__main__':
    main()
