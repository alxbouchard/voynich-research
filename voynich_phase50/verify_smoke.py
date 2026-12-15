"""Independent verification of three locally generated 5-step smoke runs.

The only pickle loads are the six checkpoints explicitly generated in these
three runs. No external pretrained checkpoint or upstream model is executed.
The authenticated runtime directory can be reconstructed with build_runtime.py
before running this verifier in an extracted archive.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
VARIANTS = ('base', 'rotated_labels', 'changed_unused_ipa')


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def saved_word(value):
    language, form, ipa = value.split(';')
    require(ipa.startswith('{') and ipa.endswith('}'), 'saved-word IPA syntax')
    return language, form, ipa[1:-1]


def read_tsv(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def json_value(value):
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [json_value(v) for v in value]
    if isinstance(value, set):
        return sorted(json_value(v) for v in value)
    if isinstance(value, dict):
        return {str(k): json_value(v) for k, v in value.items()}
    require(value is None or isinstance(value, (str, int, float, bool)), 'simple resolved setting')
    return value


def parsed_segments(value):
    out = []
    for component in value.split('&') if value else []:
        match = re.fullmatch(r'(\d+)~(\d+)@([^;]+);([^;]+)', component)
        require(match is not None, 'simple smoke prediction syntax')
        start, end, surface, targets = match.groups()
        start, end = int(start), int(end)
        require(len(surface) == end - start + 1, 'span surface length')
        out.append({'start': start, 'end': end, 'surface': surface,
                    'targets': frozenset(targets.split(','))})
    return out


def main():
    # Authenticate upstream and every runtime source before importing config
    # classes needed to unpickle these locally produced checkpoint dictionaries.
    manifest = read_json(ROOT / 'source_manifest.json')
    compatibility = read_json(ROOT / 'COMPATIBILITY.json')
    patch_map = {p['path']: p for p in compatibility}
    require(len(manifest) == 103 and len(patch_map) == 4, 'expected source/port scope')
    for entry in manifest:
        name = entry['dest'] + '/' + entry['path']
        raw = (ROOT / 'upstream' / name).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(blob == entry['sha'] and len(raw) == entry['size'], 'upstream blob ' + name)
        expected = raw
        if name in patch_map:
            patch = patch_map[name]
            require(sha(raw) == patch['before_sha256'], 'pre-port bytes')
            old, new = patch['old'].encode(), patch['new'].encode()
            require(raw.count(old) == 1, 'one scoped replacement')
            expected = raw.replace(old, new)
            require(sha(expected) == patch['after_sha256'], 'post-port bytes')
        require((ROOT / 'runtime' / name).read_bytes() == expected, 'runtime source ' + name)

    protocol = read_json(ROOT / 'SMOKE_PROTOCOL.json')
    require(protocol['training_steps'] == 5 and protocol['seed'] == 50001
            and protocol['natural_language'] is False and protocol['voynich_input'] is False,
            'bounded technical-only protocol')
    for name, expected in protocol['files'].items():
        require(sha((ROOT / 'smoke_data' / name).read_bytes()) == expected, 'frozen smoke data ' + name)
    data = {name: read_tsv(ROOT / 'smoke_data' / (name + '.tsv')) for name in VARIANTS}
    vocabulary_path = ROOT / 'smoke_data/vocab.words'
    vocabulary = [saved_word(s) for s in vocabulary_path.read_text().splitlines()]
    words = [row[1] for row in vocabulary]
    require(len(words) == len(set(words)) == 16, 'sixteen fixed synthetic lexical forms')
    require(all(language == 'kno' and word == ipa for language, word, ipa in vocabulary),
            'fixed known-side IPA vocabulary')
    base = data['base']
    require(len(base) == 32 and all(len(rows) == len(base) for rows in data.values()), '32 annotation rows')
    changed_labels = changed_ipa = 0
    truth_by_variant = {}
    for variant in VARIANTS:
        sentences = {}
        for reference, row in zip(base, data[variant]):
            require(row['sentence_idx'] == reference['sentence_idx'] and row['word_idx'] == reference['word_idx'],
                    'stable sentence and word order')
            original = saved_word(reference['lost_token'])
            lost = saved_word(row['lost_token'])
            require(lost[:2] == original[:2] and lost[0] == 'unk', 'same unknown surface text')
            require(row['lost_lemma'] == reference['lost_lemma'] == '', 'no source lemma information')
            target = saved_word(row['known_tokens'])
            require(row['known_tokens'] == row['known_lemmas'], 'same token/lemma annotation')
            if variant == 'rotated_labels':
                expected = words[(words.index(saved_word(reference['known_tokens'])[1]) + 5) % len(words)]
                require(target[1] == target[2] == expected and row['lost_token'] == reference['lost_token'],
                        'only labels rotated by five')
                changed_labels += row['known_tokens'] != reference['known_tokens']
            else:
                require(row['known_tokens'] == reference['known_tokens'], 'same semantic annotations')
            expected_ipa = ('i' if variant == 'changed_unused_ipa' else 'a') * len(lost[1])
            require(lost[2] == expected_ipa, 'controlled unused source IPA')
            if variant == 'changed_unused_ipa':
                changed_ipa += lost[2] != original[2]
            sentences.setdefault(int(row['sentence_idx']), []).append((int(row['word_idx']), lost[1], target[2]))
        truth = {}
        for sentence_index, components in sorted(sentences.items()):
            components.sort()
            surface = ' '.join(c[1] for c in components)
            require(surface not in truth, 'unique smoke sentence surface')
            offset, gold = 0, []
            for _, lost, target in components:
                gold.append({'start': offset, 'end': offset + len(lost) - 1,
                             'surface': lost, 'targets': frozenset([target])})
                offset += len(lost)
            truth[surface] = gold
        require(len(truth) == 16, 'sixteen two-word sentences')
        truth_by_variant[variant] = truth
    require(changed_labels == changed_ipa == 32, 'all 32 rows genuinely changed in each intervention')
    require(set(truth_by_variant['base']) == set(truth_by_variant['rotated_labels'])
            == set(truth_by_variant['changed_unused_ipa']), 'all surface sentences identical')

    sys.path[:0] = [str(ROOT / 'runtime/dev_misc'), str(ROOT / 'runtime/xib')]
    import torch
    import pandas
    from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

    def tensor_bytes(tensor):
        return tensor.detach().rename(None).cpu().contiguous().numpy().tobytes()

    def compare_tensors(a, b, label):
        require(set(a) == set(b), label + ': tensor names')
        for key in sorted(a):
            require(torch.is_tensor(a[key]) and torch.is_tensor(b[key]), 'tensor-only model state')
            require(a[key].shape == b[key].shape and a[key].dtype == b[key].dtype
                    and tensor_bytes(a[key]) == tensor_bytes(b[key]), label + ': ' + key)

    def compare_optimizer(a, b):
        if torch.is_tensor(a):
            require(torch.is_tensor(b) and a.shape == b.shape and a.dtype == b.dtype
                    and tensor_bytes(a) == tensor_bytes(b), 'optimizer tensor equality')
        elif isinstance(a, dict):
            require(set(a) == set(b), 'optimizer dictionary keys')
            for key in a:
                compare_optimizer(a[key], b[key])
        elif isinstance(a, (tuple, list)):
            require(type(a) is type(b) and len(a) == len(b), 'optimizer sequence shape')
            for x, y in zip(a, b):
                compare_optimizer(x, y)
        else:
            require(a == b, 'optimizer values')

    def require_finite_state(value):
        if torch.is_tensor(value):
            require(torch.isfinite(value.rename(None)).all().item(), 'finite optimizer tensor')
        elif isinstance(value, dict):
            for child in value.values():
                require_finite_state(child)
        elif isinstance(value, (tuple, list)):
            for child in value:
                require_finite_state(child)
        elif isinstance(value, float):
            require(math.isfinite(value), 'finite optimizer scalar')

    checkpoints, configurations, events, predictions = {}, {}, {}, {}
    summaries, checkpoint_hashes = [], {}
    required = {'input_format': 'text', 'use_oracle': False, 'use_full_oracle': False,
                'use_vc_oracle': False, 'span_candidates': 'all', 'saved_model_path': None,
                'use_new_model': True, 'use_stem': False, 'segmented': False, 'freq_hack': False,
                'downsample': False, 'random_seed': 50001, 'num_steps': 5, 'num_rounds': 1,
                'lost_lang': 'unk', 'known_lang': 'kno', 'evaluate_only': False}
    for variant in VARIANTS:
        directory = ROOT / 'smoke_runs' / (variant + '_1')
        run = read_json(directory / 'RUN.json')
        require(run['returncode'] == 0 and run['variant'] == variant and run['attempt'] == 1, 'completed run')
        require(run['protocol_sha256'] == sha((ROOT / 'SMOKE_PROTOCOL.json').read_bytes())
                and run['compatibility_sha256'] == sha((ROOT / 'COMPATIBILITY.json').read_bytes()), 'run input manifests')
        require(not any('TRUTH_NOT_TRAINING_INPUT' in arg for arg in run['command']), 'truth key not a process argument')
        states = {}
        checkpoint_hashes[variant] = {}
        for name in ('saved.init', 'saved.0_5.latest'):
            path = directory / 'native' / name
            # Explicit allowlist: only the six fresh local checkpoints authorized.
            require(path.resolve().parent == (directory / 'native').resolve(), 'checkpoint location')
            states[name] = torch.load(path, map_location='cpu', weights_only=False)
            checkpoint_hashes[variant][name] = sha(path.read_bytes())
            require(set(states[name]) == {'model', 'g', 'optimizer'}, 'checkpoint payload')
            for key, tensor in states[name]['model'].items():
                require(torch.is_tensor(tensor) and torch.isfinite(tensor.rename(None)).all().item(),
                        'finite model state ' + key)
            require_finite_state(states[name]['optimizer'])
        checkpoints[variant] = states
        config_initial = {k: json_value(vars(v)['_value']) for k, v in states['saved.init']['g'].items()}
        config_final = {k: json_value(vars(v)['_value']) for k, v in states['saved.0_5.latest']['g'].items()}
        require(config_initial == config_final, 'configuration remains fixed during five steps')
        for key, expected in required.items():
            require(config_final[key] == expected, 'resolved runtime flag: ' + key)
        # The checkpoints preserve original absolute paths. Authenticate their
        # agreement with the actual recorded command and the archived layout,
        # without requiring an extracted archive to retain its original path.
        for flag in ('data_path', 'vocab_path', 'log_dir'):
            index = run['command'].index('--' + flag)
            require(config_final[flag] == run['command'][index + 1], 'resolved recorded path: ' + flag)
        stored_data = Path(config_final['data_path'])
        stored_vocab = Path(config_final['vocab_path'])
        require(stored_data.name == variant + '.tsv' and stored_data.parent.name == 'smoke_data'
                and stored_vocab == stored_data.parent / 'vocab.words', 'resolved dataset and common vocabulary')
        require(Path(config_final['log_dir']) == stored_data.parent.parent / 'smoke_runs' / (variant + '_1') / 'native',
                'resolved native output path')
        configurations[variant] = config_final

        ea = EventAccumulator(str(directory / 'native'), size_guidance={'scalars': 0})
        ea.Reload()
        scalar_values = {tag: [(e.step, e.value) for e in ea.Scalars(tag)] for tag in ea.Tags()['scalars']}
        require(all(math.isfinite(value) for series in scalar_values.values() for step, value in series),
                'all recorded scalar losses and metrics finite')
        require([step for step, _ in scalar_values['check_total_loss']] == [5], 'five-step loss record')
        require(scalar_values['check_grad_norm'][0][1] > 0, 'nonzero recorded gradient norm')
        events[variant] = scalar_values

        parsed = read_tsv(directory / 'native/predictions/aligned.0_5.tsv')
        keyed = {row['segmented_content']: row for row in parsed}
        require(len(keyed) == len(parsed) == 16 and set(keyed) == set(truth_by_variant[variant]),
                'all evaluated sentences present exactly once')
        total_gold = total_pred = total_matches = 0
        for surface, row in keyed.items():
            gold = truth_by_variant[variant][surface]
            require(parsed_segments(row['gold']) == gold, 'evaluator gold agrees with intervened TSV')
            predicted = parsed_segments(row['predicted'])
            joined = surface.replace(' ', '')
            for segment in predicted:
                require(joined[segment['start']:segment['end'] + 1] == segment['surface'], 'prediction offsets')
            # Native no-stem criterion: target match plus same start and prefix
            # end. This deliberately does NOT claim exact word recovery.
            matches = sum(p['start'] == g['start'] and p['end'] <= g['end']
                          and bool(p['targets'] & g['targets']) for p in predicted for g in gold)
            for field, expected in [('num_gold', len(gold)), ('num_pred', len(predicted)),
                                    ('num_exact_content_match', matches), ('num_positive_gold', len(gold)),
                                    ('num_positive_pred', len(predicted)), ('num_positive_exact_content_match', matches)]:
                require(int(row[field]) == expected, 'independently counted prefix/content match: ' + field)
            total_gold += len(gold)
            total_pred += len(predicted)
            total_matches += matches
        precision, recall = total_matches / total_pred, total_matches / total_gold
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        for key, expected in [('prf_exact_content_matches', total_matches),
                              ('prf_exact_content_total_correct', total_gold),
                              ('prf_exact_content_total_pred', total_pred),
                              ('prf_exact_content_precision', precision), ('prf_exact_content_recall', recall),
                              ('prf_exact_content_f1', f1)]:
            require(len(scalar_values[key]) == 1 and scalar_values[key][0][0] == 5
                    and math.isclose(scalar_values[key][0][1], expected, rel_tol=1e-6, abs_tol=1e-7),
                    'native event metric independent check: ' + key)
        predictions[variant] = keyed
        summaries.append({'variant': variant, 'tensor_count': len(states['saved.init']['model']),
                          'sentence_count': len(parsed), 'annotated_word_occurrences': total_gold,
                          'predicted_spans': total_pred, 'prefix_and_target_matches': total_matches,
                          'native_prf_exact_content_f1_independent': f1,
                          'recorded_five_step_mean_loss': scalar_values['check_total_loss'][0][1],
                          'recorded_mean_gradient_norm': scalar_values['check_grad_norm'][0][1],
                          'finite_scalar_event_count': sum(map(len, scalar_values.values()))})

    for variant in VARIANTS[1:]:
        for stage in ('saved.init', 'saved.0_5.latest'):
            compare_tensors(checkpoints['base'][stage]['model'], checkpoints[variant][stage]['model'], variant + '/' + stage)
            compare_optimizer(checkpoints['base'][stage]['optimizer'], checkpoints[variant][stage]['optimizer'])
        a, b = configurations['base'], configurations[variant]
        require(set(a) == set(b), 'same resolved configuration keys')
        differences = sorted(k for k in a if a[k] != b[k])
        require(differences == ['data_path', 'log_dir'], 'only input/output paths differ')
        a_events = {k: v for k, v in events['base'].items() if not k.startswith('prf_')}
        b_events = {k: v for k, v in events[variant].items() if not k.startswith('prf_')}
        require(a_events == b_events, 'identical recorded optimization scalars')
        for surface in predictions['base']:
            for field in ('segmented_content', 'predicted', 'top_matched'):
                require(predictions['base'][surface][field] == predictions[variant][surface][field],
                        'identical predicted spans and scores')

    initial = checkpoints['base']['saved.init']['model']
    final = checkpoints['base']['saved.0_5.latest']['model']
    changes = []
    for key in sorted(initial):
        a, b = initial[key].rename(None), final[key].rename(None)
        if tensor_bytes(a) != tensor_bytes(b):
            difference = b.double() - a.double()
            changes.append({'name': key, 'shape': list(a.shape), 'dtype': str(a.dtype),
                            'changed_values': int(torch.count_nonzero(difference).item()),
                            'max_absolute_change': difference.abs().max().item(),
                            'l2_change': torch.linalg.vector_norm(difference).item(),
                            'initial_bytes_sha256': sha(tensor_bytes(a)), 'final_bytes_sha256': sha(tensor_bytes(b))})
    require(any(r['name'] == 'unit_aligner.weight' for r in changes), 'unknown alignment updated nontrivially')
    require(any(r['name'].startswith('base_embeddings.embed_layer.') for r in changes), 'phonological embeddings updated')
    require(summaries[0]['native_prf_exact_content_f1_independent']
            != summaries[1]['native_prf_exact_content_f1_independent'], 'annotation intervention changes assessment')
    require(summaries[0]['native_prf_exact_content_f1_independent']
            == summaries[2]['native_prf_exact_content_f1_independent'], 'unused IPA intervention preserves assessment')

    report = {
        'status': 'PASS_TECHNICAL_ANNOTATION_INVARIANCE', 'translation_validated': False, 'key_recovery_validated': False,
        'environment': {'python': sys.version.split()[0], 'torch': torch.__version__, 'pandas': pandas.__version__},
        'upstream_and_runtime_files_verified': len(manifest), 'documented_compatibility_edits_verified': len(patch_map),
        'local_checkpoints_loaded': 6, 'external_checkpoints_loaded': 0,
        'all_initial_model_tensors_bitwise_equal': True, 'all_final_model_tensors_bitwise_equal': True,
        'all_optimizer_states_equal': True, 'all_non_prf_scalar_series_equal': True,
        'prediction_spans_and_scores_equal': True,
        'changed_annotation_rows': changed_labels, 'changed_unused_ipa_rows': changed_ipa,
        'fixed_vocabulary_sha256': sha(vocabulary_path.read_bytes()),
        'same_source_sentences': 16, 'same_source_characters': sum(len(s.replace(' ', '')) for s in truth_by_variant['base']),
        'changed_model_tensor_count': len(changes), 'changed_model_value_count': sum(r['changed_values'] for r in changes),
        'changed_model_tensors': changes,
        'resolved_required_flags': required, 'resolved_configurations': configurations,
        'runs': summaries, 'checkpoint_sha256': checkpoint_hashes,
        'scope': 'Five-step synthetic software test, not linguistic calibration or Gothic/Old Norse replication.',
        'limits': [
            'The result covers this source version and configuration, two annotation interventions, one seed and five gradient steps; it is not a universal proof of absence of leakage.',
            'All recorded scalar values and all checkpoint tensors are finite; individual step losses were not separately recorded.',
            'Native prf_exact_content accepts a correct target with a prefix span; it is not exact whole-word decipherment accuracy.',
            'No annotation-invariant learning result establishes a language, semantic reading or Voynich translation.',
            'Pandas runtime is reported from the installed package; list-based column selection was verified bytewise without assuming Pandas 2.'
        ]}
    (ROOT / 'SMOKE_VERIFICATION.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ['status', 'all_initial_model_tensors_bitwise_equal',
                                            'all_final_model_tensors_bitwise_equal', 'changed_model_tensor_count',
                                            'changed_annotation_rows', 'changed_unused_ipa_rows']}))


if __name__ == '__main__':
    main()
