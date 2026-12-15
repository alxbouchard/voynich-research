#!/usr/bin/env python3
"""Independent exact-span cognate evaluation; standard library only.

No model, training, phonetic alignment, or upstream metric is imported. Inputs
are GOLD.json plus the 20 frozen prediction JSON files (5 seeds, 2 stages,
2 partitions). End offsets are inclusive Python Unicode character offsets.
"""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
SEEDS = tuple(range(51001, 51006))
STAGES = ('initial', 'final')
PARTITIONS = ('train', 'test')
PERMUTATIONS = 9999
PERMUTATION_SEED = 51999
BLOCKS = ((3, 4), (5, 6), (7, 9))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def integer(value):
    return type(value) is int


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def validate_gold(gold):
    """Validate positions and partition structure independently of generation."""
    require(set(gold['partitions']) == set(PARTITIONS), 'exactly train and test gold partitions')
    vocabulary = {row['normalized_ipa'] for row in gold['known_forms'].values()}
    require(len(gold['known_forms']) == 170 and len(vocabulary) == 166, 'frozen raw and normalized target vocabulary sizes')
    partitions = {}
    seen_forms, seen_sequences = set(), set()
    for partition in PARTITIONS:
        data = gold['partitions'][partition]
        sequences, forms = {}, {}
        for sequence in data['sequences']:
            sid, source = sequence['sequence_id'], sequence['source']
            require(isinstance(sid, str) and isinstance(source, str) and source, 'sequence identity and source')
            require(sid not in seen_sequences, 'unique sequence identity')
            seen_sequences.add(sid)
            sequences[sid] = sequence
            previous_end = -1
            for form in sequence['forms']:
                fid = form['form_id']
                start, end = form['start'], form['end']
                require(fid not in seen_forms, 'form occurs in only one partition/sequence')
                seen_forms.add(fid)
                require(integer(start) and integer(end) and start == previous_end + 1
                        and start <= end < len(source), 'gold forms exactly tile their sequence')
                require(source[start:end + 1] == form['source'], 'gold form source offsets')
                require(form['length'] == end - start + 1 == len(form['source']), 'gold native length')
                targets = form['acceptable_targets']
                require(isinstance(targets, list) and len(targets) == len(set(targets))
                        and all(isinstance(s, str) and s for s in targets), 'unique nonempty target IPA strings')
                require(set(targets) <= vocabulary, 'all gold targets belong to the fixed vocabulary')
                flat = gold['forms'][fid]
                require(flat['native_script'] == form['source'] and flat['length'] == form['length']
                        and set(flat['acceptable_targets']) == set(targets), 'flat and sequence gold agree')
                forms[fid] = dict(form, sequence_id=sid)
                previous_end = end
            require(previous_end + 1 == len(source), 'gold has no unassigned source characters')
        require(set(data['form_ids']) == set(forms) and len(data['form_ids']) == len(forms), 'partition form manifest')
        partitions[partition] = {'sequences': sequences, 'forms': forms, 'vocabulary': vocabulary}
    require(seen_forms == set(gold['forms']), 'all flat gold forms assigned exactly once')
    require(len(partitions['train']['forms']) == 92 and len(partitions['test']['forms']) == 31,
            'frozen 92/31 split')
    require(len(partitions['train']['sequences']) == 46 and len(partitions['test']['sequences']) == 16,
            'frozen concatenation counts')
    training_surfaces = {f['source'] for f in partitions['train']['forms'].values()}
    test_surfaces = {f['source'] for f in partitions['test']['forms'].values()}
    require(not training_surfaces & test_surfaces, 'no exact source form overlaps train/test')
    ordered_ids = sorted(seen_forms, key=lambda fid: (hashlib.sha256(('phase51-test-v1|' + fid).encode()).hexdigest(), fid))
    require(set(ordered_ids[:31]) == set(partitions['test']['forms']), 'reconstructed source-only hash split')
    return partitions


def evaluate_trial(prediction, partition_gold):
    """Count full-span+IPA matches; prefixes and crossing spans never match."""
    expected_sequences = partition_gold['sequences']
    require(isinstance(prediction['sequences'], list), 'prediction sequence list')
    keyed = {s['sequence_id']: s for s in prediction['sequences']}
    require(len(keyed) == len(prediction['sequences']) and set(keyed) == set(expected_sequences),
            'every gold sequence predicted exactly once')
    per_form, per_sequence = {}, []
    diagnostics = Counter()
    total_predictions = 0
    for sid in sorted(expected_sequences):
        gold_sequence = expected_sequences[sid]
        output_sequence = keyed[sid]
        source = output_sequence['source']
        require(source == gold_sequence['source'], 'prediction source matches frozen gold')
        predictions = output_sequence['predictions']
        require(isinstance(predictions, list), 'prediction spans list')
        predictions = sorted(predictions, key=lambda p: (p['start'], p['end'], p['ipa']))
        previous_end = -1
        full_spans = {}
        matched_count = 0
        span_to_form = {(f['start'], f['end']): f for f in gold_sequence['forms']}
        for pred in predictions:
            start, end, ipa = pred['start'], pred['end'], pred['ipa']
            require(integer(start) and integer(end) and 0 <= start <= end < len(source), 'valid inclusive prediction offsets')
            require(start > previous_end, 'predicted segmentation has no duplicates or overlapping spans')
            previous_end = end
            require(isinstance(ipa, str) and ipa, 'predicted IPA is a nonempty string')
            if 'vocabulary' in partition_gold:
                require(ipa in partition_gold['vocabulary'], 'prediction belongs to the frozen normalized vocabulary')
            score = pred['raw_avg_char_log_prob']
            require(type(score) in (int, float) and math.isfinite(score), 'finite recorded prediction score')
            if (start, end) in span_to_form:
                form = span_to_form[(start, end)]
                full_spans[form['form_id']] = ipa
                if ipa in form['acceptable_targets']:
                    diagnostics['full_span_correct_target'] += 1
                    matched_count += 1
                elif form['acceptable_targets']:
                    diagnostics['full_span_other_target'] += 1
                else:
                    diagnostics['full_span_no_annotated_cognate'] += 1
            elif any(f['start'] <= start <= end <= f['end'] for f in gold_sequence['forms']):
                diagnostics['proper_subspan'] += 1
            else:
                diagnostics['crosses_true_word_boundary'] += 1
        for form in gold_sequence['forms']:
            fid = form['form_id']
            candidate = full_spans.get(fid)
            per_form[fid] = {
                'sequence_id': sid, 'start': form['start'], 'end': form['end'],
                'native_length': form['length'], 'acceptable_targets': form['acceptable_targets'],
                'full_span_predicted_ipa': candidate,
                'strict_match': candidate is not None and candidate in form['acceptable_targets'],
            }
        total_predictions += len(predictions)
        per_sequence.append({'sequence_id': sid, 'source': source, 'predictions': predictions,
                             'strict_matches': matched_count})
    total_gold = sum(bool(f['acceptable_targets']) for f in partition_gold['forms'].values())
    matches = sum(row['strict_match'] for row in per_form.values())
    require(matches == diagnostics['full_span_correct_target'], 'independent matching totals agree')
    require(sum(diagnostics.values()) == total_predictions, 'every prediction classified once')
    return {
        'forms': len(per_form), 'annotated_cognate_forms': total_gold,
        'predictions': total_predictions, 'strict_matches': matches,
        'strict_recall': rate(matches, total_gold),
        'annotated_strict_precision': rate(matches, total_predictions),
        'strict_f1': rate(2 * matches, total_gold + total_predictions),
        'diagnostics': dict(sorted(diagnostics.items())),
        'per_form': dict(sorted(per_form.items())), 'sequences': per_sequence,
    }


def permutation_totals(predicted_initial, predicted_final, target_sets, assignment):
    """Integer hit sums over seeds, using the SAME label assignment everywhere."""
    initial = final = 0
    for before, after in zip(predicted_initial, predicted_final):
        for i, origin in enumerate(assignment):
            targets = target_sets[origin]
            initial += before[i] is not None and before[i] in targets
            final += after[i] is not None and after[i] in targets
    return final, final - initial


def permutation_control(trials, test_gold):
    form_ids = sorted(test_gold['forms'])
    forms = [test_gold['forms'][fid] for fid in form_ids]
    targets = [frozenset(f['acceptable_targets']) for f in forms]
    groups = [[i for i, form in enumerate(forms) if low <= form['length'] <= high]
              for low, high in BLOCKS]
    require(sorted(itertools.chain.from_iterable(groups)) == list(range(len(forms))), 'length blocks cover every test form once')
    before = [[trials[(seed, 'initial', 'test')]['per_form'][fid]['full_span_predicted_ipa'] for fid in form_ids]
              for seed in SEEDS]
    after = [[trials[(seed, 'final', 'test')]['per_form'][fid]['full_span_predicted_ipa'] for fid in form_ids]
             for seed in SEEDS]
    denominator = len(SEEDS) * sum(bool(t) for t in targets)
    require(denominator > 0, 'at least one evaluable held-out cognate')
    observed_final, observed_gain = permutation_totals(before, after, targets, list(range(len(forms))))
    rng = random.Random(PERMUTATION_SEED)
    null_statistics = []
    assignment_digest = hashlib.sha256()
    for _ in range(PERMUTATIONS):
        assignment = list(range(len(forms)))
        for group in groups:
            shuffled = list(group)
            rng.shuffle(shuffled)
            for destination, origin in zip(group, shuffled):
                assignment[destination] = origin
        assignment_digest.update(bytes(assignment))
        null_statistics.append(list(permutation_totals(before, after, targets, assignment)))
    tail_final = sum(f >= observed_final for f, g in null_statistics)
    tail_gain = sum(g >= observed_gain for f, g in null_statistics)
    p_final = (tail_final + 1) / (PERMUTATIONS + 1)
    p_gain = (tail_gain + 1) / (PERMUTATIONS + 1)
    return {
        'method': 'Conditional annotation permutation after all predictions are frozen; no model retraining.',
        'permutations': PERMUTATIONS, 'seed': PERMUTATION_SEED,
        'generator': 'Python random.Random; independently shuffle each fixed length block in order.',
        'form_id_order': form_ids,
        'blocks': [{'min_length': low, 'max_length': high, 'form_ids': [form_ids[i] for i in group],
                    'nonempty_gold_sets': sum(bool(targets[i]) for i in group)}
                   for (low, high), group in zip(BLOCKS, groups)],
        'same_permutation_all_seeds_and_stages': True, 'empty_target_sets_permuted': True,
        'statistic_denominator': denominator,
        'observed_final_hits_sum': observed_final, 'observed_gain_hits_sum': observed_gain,
        'observed_mean_final_recall': observed_final / denominator,
        'observed_mean_recall_gain': observed_gain / denominator,
        'tail_final_ge': tail_final, 'tail_gain_ge': tail_gain,
        'p_final': p_final, 'p_gain': p_gain,
        'tail_rule': '(1 + count(null_statistic >= observed_statistic)) / (9999 + 1)',
        'assignment_sha256': assignment_digest.hexdigest(),
        'null_statistic_columns': ['final_hits_sum', 'final_minus_initial_hits_sum'],
        'null_statistics': null_statistics,
        'scope': 'Random-association reference conditional on fixed source-length blocks; not a universal semantic false-positive rate.',
    }


def self_test():
    """Small hand-checkable cases, including exact enumeration of a null."""
    sequence = {'sequence_id': 'toy', 'source': 'abcd', 'forms': [
        {'form_id': 'a', 'start': 0, 'end': 1, 'source': 'ab', 'length': 2, 'acceptable_targets': ['x']},
        {'form_id': 'b', 'start': 2, 'end': 3, 'source': 'cd', 'length': 2, 'acceptable_targets': []},
    ]}
    gold = {'sequences': {'toy': sequence}, 'forms': {f['form_id']: f for f in sequence['forms']}}
    def trial(spans):
        return evaluate_trial({'sequences': [{'sequence_id': 'toy', 'source': 'abcd', 'predictions':
            [{'start': start, 'end': end, 'ipa': ipa, 'raw_avg_char_log_prob': -1.0} for start, end, ipa in spans]}]}, gold)
    exact = trial([(0, 1, 'x'), (2, 3, 'x')])
    require(exact['strict_matches'] == 1 and exact['strict_recall'] == 1.0
            and exact['annotated_strict_precision'] == 0.5, 'toy exact span, target and unlabeled denominator')
    require(trial([(0, 0, 'x')])['strict_matches'] == 0, 'correct-target prefix does not count')
    require(trial([(0, 2, 'x')])['diagnostics'] == {'crosses_true_word_boundary': 1}, 'cross-boundary span does not count')
    require(trial([(0, 1, 'y')])['strict_matches'] == 0, 'wrong target does not count')
    require(trial([])['annotated_strict_precision'] is None, 'empty prediction precision is undefined')
    try:
        trial([(0, 1, 'x'), (1, 3, 'x')])
    except AssertionError:
        pass
    else:
        raise AssertionError('overlapping spans must be rejected')
    initial = [[None, None, None]]
    final = [['x', 'y', None]]
    targets = [frozenset(['x']), frozenset(['y']), frozenset()]
    exhaustive = [permutation_totals(initial, final, targets, perm) for perm in itertools.permutations(range(3))]
    require(Counter(f for f, g in exhaustive) == {0: 3, 1: 2, 2: 1}
            and all(f == g for f, g in exhaustive), 'six enumerated annotation permutations')
    require(permutation_totals(final, final, targets, [0, 1, 2]) == (2, 0), 'same assignment gives zero unchanged-model gain')
    duplicated = [frozenset(['x']), frozenset(['x']), frozenset()]
    require(sorted((duplicated[i] for i in [2, 0, 1]), key=lambda t: sorted(t))
            == sorted(duplicated, key=lambda t: sorted(t)), 'target multiplicities preserved')
    return {'status': 'PASS', 'checks': ['full_span_and_target', 'prefix_rejected', 'cross_boundary_rejected',
        'wrong_target_rejected', 'all_predictions_precision_denominator', 'empty_precision', 'overlap_rejected',
        'exhaustive_six_permutation_distribution', 'paired_stage_permutation', 'label_multiplicity']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gold', type=Path, default=ROOT / 'data/GOLD.json')
    parser.add_argument('--prediction-files', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'results/EVALUATION.json')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    toy_tests = self_test()
    if args.self_test and not args.prediction_files:
        print(json.dumps(toy_tests, ensure_ascii=False))
        return
    require(args.prediction_files is not None, 'provide exactly 20 --prediction-files')
    gold = read_json(args.gold)
    partitions = validate_gold(gold)
    trials, receipts = {}, {}
    for path in args.prediction_files:
        prediction = read_json(path)
        key = (prediction['seed'], prediction['stage'], prediction['partition'])
        require(integer(key[0]) and key[0] in SEEDS and key[1] in STAGES and key[2] in PARTITIONS, 'expected trial identity')
        require(key not in trials, 'no duplicate trial files')
        trials[key] = evaluate_trial(prediction, partitions[key[2]])
        receipts[key] = {'file': str(path), 'sha256': sha256(path)}
    expected = set(itertools.product(SEEDS, STAGES, PARTITIONS))
    require(set(trials) == expected, 'all five seeds, two stages and two partitions must be present')
    permutation = permutation_control(trials, partitions['test'])
    seed_gains = [{'seed': seed,
        'initial_strict_matches': trials[(seed, 'initial', 'test')]['strict_matches'],
        'final_strict_matches': trials[(seed, 'final', 'test')]['strict_matches'],
        'gain_strict_matches': trials[(seed, 'final', 'test')]['strict_matches'] - trials[(seed, 'initial', 'test')]['strict_matches'],
    } for seed in SEEDS]
    improvement_count = sum(row['gain_strict_matches'] > 0 for row in seed_gains)
    conditions = {'at_least_four_of_five_strict_improvements': improvement_count >= 4,
                  'mean_recall_gain_positive': permutation['observed_gain_hits_sum'] > 0,
                  'p_final_at_most_001': permutation['p_final'] <= 0.01,
                  'p_gain_at_most_001': permutation['p_gain'] <= 0.01}
    means = []
    for partition, stage in itertools.product(PARTITIONS, STAGES):
        selected = [trials[(seed, stage, partition)] for seed in SEEDS]
        means.append({'partition': partition, 'stage': stage,
            'mean_strict_recall': sum(t['strict_recall'] for t in selected) / len(selected),
            'mean_annotated_strict_precision': (sum(t['annotated_strict_precision'] for t in selected) / len(selected)
                if all(t['annotated_strict_precision'] is not None for t in selected) else None),
            'sum_strict_matches': sum(t['strict_matches'] for t in selected),
            'sum_predictions': sum(t['predictions'] for t in selected),
            'pooled_annotated_strict_precision': rate(sum(t['strict_matches'] for t in selected), sum(t['predictions'] for t in selected)),
        })
    report = {
        'status': 'COMPLETED_INDEPENDENT_LEXICAL_EVALUATION',
        'gate_passed': all(conditions.values()), 'gate_conditions': conditions,
        'gate_scope': 'Evidence of partial cognate retrieval on held-out Gothic forms only.',
        'translation_validated': False, 'complete_phonetic_key_validated': False,
        'gold_sha256': sha256(args.gold), 'evaluator_sha256': sha256(Path(__file__)),
        'raw_target_entries': len(gold['known_forms']),
        'normalized_ipa_candidates': len(partitions['test']['vocabulary']),
        'known_lexicon_collision_groups': gold['known_lexicon_collisions'],
        'self_tests': toy_tests, 'seed_gains': seed_gains, 'strictly_improved_seed_count': improvement_count,
        'mean_scores': means,
        'trials': [dict(seed=seed, stage=stage, partition=partition, input=receipts[(seed, stage, partition)],
                       **trials[(seed, stage, partition)]) for seed, stage, partition in sorted(trials)],
        'permutation_control': permutation,
        'definitions': {
            'match': 'Prediction has identical inclusive start and end to the full gold form, and its IPA belongs to the acceptable cognate target set.',
            'recall_denominator': 'Number of source forms with at least one annotated acceptable cognate target in the partition.',
            'precision_denominator': 'All predicted spans, including partial spans, crossing spans and spans on forms without annotated cognates.',
            'unannotated_forms': 'No annotated target does not prove absence of any historical linguistic relationship.',
            'ipa_collisions': 'Targets are normalized IPA equivalence classes; homophonous lexical identities cannot be distinguished.',
        },
        'limitations': [
            'This is an adaptation to IE-CoR, not replication of published TACL corpus accuracy or A@10.',
            'Five seeds share the same small reserve; they are not five independent linguistic test sets.',
            'Source word-boundary truth is used only here; the supplied concatenation boundaries still constrain the model task.',
            'Frozen run provenance and identical initial/final evaluation hyperparameters require a separate execution audit.',
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'gate_passed': report['gate_passed'],
                      'strictly_improved_seed_count': improvement_count,
                      'p_final': permutation['p_final'], 'p_gain': permutation['p_gain']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
