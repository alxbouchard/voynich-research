#!/usr/bin/env python3
"""Prepare a fixed Gothic/Old Icelandic lexical calibration, without training.

The optimizer inputs contain Gothic native signs and the known IPA lexicon.
Actual cognate annotations and original word boundaries are saved separately.
This is a new IE-CoR calibration, not a reproduction of Luo's TACL dataset.
"""
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import sys
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / 'sources'
DATA = ROOT / 'data'
SPLIT_PREFIX = 'phase51-test-v1|'
TEST_SIZE = 31
ORDER_SEEDS = {'train': 51101, 'test': 51102}
PIN = 'dd1ebc997bc38c824fb18a1ef234bbf2c229420b'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def read_csv(name):
    with (SOURCES / 'iecor/cldf' / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def authenticate_sources():
    receipts = json.loads((SOURCES / 'RECEIPTS.json').read_text())
    require(receipts['commit'] == PIN, 'source commit')
    for item in receipts['files']:
        data = (SOURCES / item['path']).read_bytes()
        git_blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        require(git_blob == item['git_blob_sha'], 'git blob: ' + item['path'])
        require(len(data) == item['expected_bytes'], 'source size: ' + item['path'])
        require(sha(data) == item['sha256'], 'source sha256: ' + item['path'])
    return receipts


def authenticate_runtime():
    manifest = json.loads((ROOT / 'source_manifest.json').read_text())
    compatibility = json.loads((ROOT / 'COMPATIBILITY.json').read_text())
    patches = {r['path']: r for r in compatibility}
    require(len(manifest) == 103 and len(patches) == 4, 'phase50 runtime scope')
    for item in manifest:
        name = item['dest'] + '/' + item['path']
        raw = (ROOT / 'upstream' / name).read_bytes()
        git_blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(git_blob == item['sha'], 'runtime upstream: ' + name)
        expected = raw
        if name in patches:
            old = patches[name]['old'].encode()
            new = patches[name]['new'].encode()
            require(raw.count(old) == 1, 'single compatibility edit: ' + name)
            expected = raw.replace(old, new)
        require((ROOT / 'runtime' / name).read_bytes() == expected, 'runtime bytes: ' + name)
    return {
        'source_manifest_sha256': sha((ROOT / 'source_manifest.json').read_bytes()),
        'compatibility_sha256': sha((ROOT / 'COMPATIBILITY.json').read_bytes()),
        'ipa_sequence_sha256': sha((ROOT / 'runtime/xib/xib/aligned_corpus/ipa_sequence.py').read_bytes()),
        'source_blobs': len(manifest),
        'compatibility_edits': len(patches)
    }


def main():
    receipts = authenticate_sources()
    runtime = authenticate_runtime()
    sys.path[:0] = [str(ROOT / 'runtime/xib'), str(ROOT / 'runtime/dev_misc')]
    from xib.aligned_corpus.ipa_sequence import IpaSequence
    import torch

    forms = read_csv('forms.csv')
    gothic = {r['ID']: r for r in forms if r['Language_ID'] == '303'}
    norse = {r['ID']: r for r in forms if r['Language_ID'] == '302'}
    require(len(gothic) == 123 and len(norse) == 170, 'fixed language selection')
    require(len({r['native_script'] for r in gothic.values()}) == 123, 'unique Gothic surface forms')
    require(all(r['native_script'] and not any(c.isspace() for c in r['native_script']) for r in gothic.values()), 'native Gothic strings')

    known = {}
    groups = defaultdict(list)
    sequences = {}
    for form_id, row in sorted(norse.items()):
        segments = row['Phonemic_Segments'].split()
        require(segments, 'known source phonemic segments: ' + form_id)
        supplied = ''.join(segments)
        require(not any(c in supplied for c in ';{},|\t\n'), 'TSV-safe source IPA: ' + form_id)
        try:
            seq = IpaSequence('non', supplied)
            features = seq.feature_matrix
        except Exception as exc:
            raise RuntimeError(f'No substitution allowed: IPA parsing failed for {form_id}: {supplied!r}') from exc
        normalized = str(seq)
        units = [str(unit) for unit in seq.units]
        require(normalized and len(seq) > 0, 'nonempty parsed IPA: ' + form_id)
        require(bool(torch.isfinite(features).all()), 'finite IPA features: ' + form_id)
        # Keep the original parser output. This equality is a guard, not a
        # replacement operation: ipapy 0.0.9 aliases non-syllabic u to w, and
        # the author segmenter removes the long mark by default. Both are
        # recorded explicitly; any additional transformation stops preparation.
        expected_native_output = supplied.replace('ː', '').replace('u̯', 'w')
        require(normalized == expected_native_output, 'unexpected parser normalization: ' + form_id)
        known[form_id] = {
            'source_phonemic': row['Phonemic'],
            'source_phonemic_segments': segments,
            'supplied_ipa': supplied,
            'normalized_ipa': normalized,
            'units': units,
            'unit_length': len(seq),
            'removed_length_marks': supplied.count('ː'),
            'native_u_nonsyllabic_to_w_aliases': supplied.count('u̯'),
            'source_stress_marks': row['Phonemic'].count('ˈ') + row['Phonemic'].count('ˌ')
        }
        groups[normalized].append(form_id)
        sequences.setdefault(normalized, seq)
    # Equality and hashing used by the original vocabulary must agree with the
    # explicit normalized-string grouping, otherwise stop before writing data.
    require(len(set(sequences.values())) == len(groups), 'IpaSequence deduplication agreement')
    vocabulary = sorted(groups)
    placeholder_target = vocabulary[0]

    all_cognates = read_csv('cognates.csv')
    selected_ids = set(gothic) | set(norse)
    judgments = [r for r in all_cognates if r['Form_ID'] in selected_ids]
    require(all(r['Doubt'] == 'false' and r['Cognate_Detection_Method'] == 'expert' for r in judgments), 'expert, non-doubtful source judgements')
    classes = defaultdict(list)
    for r in judgments:
        classes[r['Cognateset_ID']].append(r['Form_ID'])
    class_table = {r['ID']: r for r in read_csv('cognatesets.csv')}
    loan_ids = {r['Cognateset_ID'] for r in read_csv('loans.csv')}
    require(not (set(classes) & loan_ids), 'no selected source loan classes')
    truth_forms = {}
    for form_id, row in sorted(gothic.items()):
        links = []
        for class_id, members in sorted(classes.items()):
            if form_id not in members:
                continue
            for target_id in sorted(set(members) & set(norse)):
                links.append({
                    'cognateset_id': class_id,
                    'target_form_id': target_id,
                    'target_normalized_ipa': known[target_id]['normalized_ipa']
                })
                require(class_table[class_id]['Source'], 'bibliography for shared cognate class')
        truth_forms[form_id] = {
            'native_script': row['native_script'],
            'length': len(row['native_script']),
            'acceptable_targets': sorted({x['target_normalized_ipa'] for x in links}),
            'cognates': links
        }
    require(sum(len(r['cognates']) for r in truth_forms.values()) == 82, 'fixed 82 source cognate pairs')

    digest_for = {form_id: sha((SPLIT_PREFIX + form_id).encode()) for form_id in gothic}
    ranked_ids = sorted(gothic, key=lambda x: (digest_for[x], x))
    test_ids = set(ranked_ids[:TEST_SIZE])
    split_ids = {'train': sorted(set(gothic) - test_ids), 'test': sorted(test_ids)}
    require(len(split_ids['train']) == 92 and len(split_ids['test']) == 31, '92/31 partition')
    outputs = {}
    truth_partitions = {}
    counts = {}
    alphabets = {}
    for partition, ids in split_ids.items():
        ordered = list(ids)
        random.Random(ORDER_SEEDS[partition]).shuffle(ordered)
        gold_sequences = []
        engine_rows = []
        for sentence_idx, start in enumerate(range(0, len(ordered), 2)):
            pair = ordered[start:start + 2]
            source = ''.join(truth_forms[f]['native_script'] for f in pair)
            word_truth = []
            offset = 0
            for form_id in pair:
                entry = truth_forms[form_id]
                word_truth.append({
                    'form_id': form_id, 'start': offset,
                    'end': offset + entry['length'] - 1,
                    'source': entry['native_script'], 'length': entry['length'],
                    'acceptable_targets': entry['acceptable_targets']
                })
                offset += entry['length']
            require(offset == len(source), 'complete sequence coverage')
            gold_sequences.append({
                'sequence_id': f'{partition}_{sentence_idx:03d}',
                'sentence_idx': sentence_idx, 'source': source, 'forms': word_truth
            })
            # Only one source Word object exists per artificial sequence. The
            # dummy known word is identical for every row and every partition.
            dummy_known = f'non;{placeholder_target};{{{placeholder_target}}}'
            engine_rows.append([
                sentence_idx, 0, f'unk;{source};{{{"a" * len(source)}}}', '',
                dummy_known, dummy_known
            ])
        buffer = io.StringIO(newline='')
        writer = csv.writer(buffer, delimiter='\t', lineterminator='\n')
        writer.writerow(['sentence_idx', 'word_idx', 'lost_token', 'lost_lemma', 'known_tokens', 'known_lemmas'])
        writer.writerows(engine_rows)
        outputs[f'{partition}.tsv'] = buffer.getvalue()
        truth_partitions[partition] = {'form_ids': ordered, 'sequences': gold_sequences}
        alphabet = sorted(set(''.join(r['source'] for r in gold_sequences)))
        alphabets[partition] = alphabet
        counts[partition] = {
            'forms': len(ids), 'sequences': len(gold_sequences),
            'characters': sum(len(r['source']) for r in gold_sequences),
            'alphabet_size': len(alphabet),
            'forms_with_cognate_targets': sum(bool(truth_forms[f]['acceptable_targets']) for f in ids),
            'forms_without_cognate_targets': sum(not truth_forms[f]['acceptable_targets'] for f in ids)
        }
    require(counts['train']['characters'] + counts['test']['characters'] == 673, 'all native characters retained')
    require(not (set(split_ids['train']) & set(split_ids['test'])), 'partition disjointness')
    outputs['vocab.words'] = ''.join(f'non;{s};{{{s}}}\n' for s in vocabulary)
    min_word_length = 1
    max_word_length = max(max(r['length'] for r in truth_forms.values()), max(len(s) for s in sequences.values()))
    max_segment_length = max(len(s['source']) for p in truth_partitions.values() for s in p['sequences'])
    collisions = [
        {'normalized_ipa': value, 'form_ids': ids,
         'supplied_ipa_values': sorted({known[f]['supplied_ipa'] for f in ids}),
         'source_phonemic_values': sorted({known[f]['source_phonemic'] for f in ids}),
         'introduced_by_parser': len({known[f]['supplied_ipa'] for f in ids}) > 1}
        for value, ids in sorted(groups.items()) if len(ids) > 1
    ]
    gold = {
        'status': 'EVALUATION_ONLY_NOT_OPTIMIZER_INPUT',
        'source_commit': PIN,
        'positions': 'zero-based inclusive start/end measured in native Unicode code points',
        'classes': 'exact Cognateset_ID only; no superclasses, concepts or resemblance added',
        'forms': truth_forms,
        'known_forms': known,
        'known_lexicon_collisions': collisions,
        'partitions': truth_partitions
    }
    outputs['GOLD.json'] = dump(gold)
    hashes = {name: {'sha256': sha(value.encode()), 'bytes': len(value.encode())} for name, value in sorted(outputs.items())}
    info = {
        'status': 'PREPARED_NO_TRAINING',
        'source_commit': PIN,
        'source_receipts_sha256': sha((SOURCES / 'RECEIPTS.json').read_bytes()),
        'source_files': [{'path': r['path'], 'sha256': r['sha256'], 'git_blob_sha': r['git_blob_sha']} for r in receipts['files']],
        'normalizer_runtime': runtime,
        'split': {'method': 'sort ascending SHA256(prefix+FormID), first31 test, rest92 train',
                  'prefix': SPLIT_PREFIX, 'test_size': TEST_SIZE,
                  'ranked_form_ids': ranked_ids, 'hash_by_form_id': digest_for,
                  'order_before_shuffle': 'ascending FormID within each partition',
                  'shuffle': 'Python random.Random(seed).shuffle, independently per partition',
                  'shuffle_seeds': ORDER_SEEDS,
                  'group_size': 2, 'last_unpaired_form': 'one sequence of length one form'},
        'counts': counts,
        'alphabets': alphabets,
        'test_characters_unseen_in_train': sorted(set(alphabets['test']) - set(alphabets['train'])),
        'native_source_form_collisions': [],
        'known_language': 'Old Icelandic (Language_ID302, ISO non)',
        'lost_language': 'Gothic (Language_ID303, ISO got)',
        'known_vocabulary_source_rows': len(norse),
        'known_vocabulary_unique_entries': len(vocabulary),
        'known_vocabulary_raw_phonemic_unique': len({r['Phonemic'] for r in norse.values()}),
        'known_vocabulary_supplied_ipa_unique': len({r['supplied_ipa'] for r in known.values()}),
        'known_vocabulary_units': sorted({str(unit) for s in sequences.values() for unit in s.units}),
        'known_vocabulary_length_range': [min(len(s) for s in sequences.values()), max(len(s) for s in sequences.values())],
        'normalization': {
            'input': 'concatenate the source Phonemic_Segments tokens, without adding sounds',
            'parse': "IpaSequence('non', supplied_ipa), author default use_length=False",
            'source_stress': 'Phonemic_Segments already omits stress recorded in Phonemic; source strings retained in GOLD',
            'long_marks_removed': sum(r['removed_length_marks'] for r in known.values()),
            'known_rows_with_removed_long_marks': sum(r['removed_length_marks'] > 0 for r in known.values()),
            'native_aliases': [{'source': 'u̯', 'canonical': 'w',
                                'occurrences': sum(r['native_u_nonsyllabic_to_w_aliases'] for r in known.values()),
                                'affected_form_ids': [f for f, r in known.items() if r['native_u_nonsyllabic_to_w_aliases']],
                                'evidence': 'ipapy 0.0.9 data/ipa.dat:377 lists 0077 0075_032F as canonical/alternative spellings'}],
            'unexpected_normalization_allowed': False,
            'collision_groups': collisions,
            'collisions_introduced_by_parser': sum(r['introduced_by_parser'] for r in collisions)
        },
        'engine_input_contract': {
            'train': 'train.tsv', 'reserved': 'test.tsv', 'known_lexicon': 'vocab.words',
            'one_source_word_object_per_sequence': True,
            'internal_true_word_boundaries_supplied': False,
            'source_ipa_placeholder': 'a repeated once per native code point',
            'known_annotation_placeholder': placeholder_target,
            'known_annotation_policy': 'same first normalized known-lexicon string for every row; not a cognate label',
            'source_form_ids_supplied': False, 'concept_ids_supplied': False,
            'gothic_phonetic_values_supplied': False, 'cognate_ids_supplied': False,
            'native_evaluator_gold_is_dummy': True
        },
        'required_length_bounds': {'min_word_length': min_word_length, 'max_word_length': max_word_length,
                                   'min_segment_length': 1, 'max_segment_length': max_segment_length},
        'excluded_source_forms': [], 'excluded_known_forms': [],
        'files': hashes,
        'limitations': ['Lexical sources; concatenations are constructed, not historical sentences.',
                       'Known vocabulary is supplied from the same source concept list, including targets occurring only in reserve.',
                       'Source phonemic length contrasts are discarded by the fixed original parser; all resulting collisions are recorded.',
                       'Gold is separate from optimizer arguments but not physically inaccessible in the filesystem.',
                       'This preparation performs no training and establishes no decipherment.']
    }
    outputs['INPUTS.json'] = dump(info)
    # Fail all validation before publishing any prepared input. Replace each
    # complete file atomically; no partial CSV can be consumed by the runner.
    DATA.mkdir(exist_ok=True)
    for name, content in outputs.items():
        temp = DATA / (name + '.tmp')
        temp.write_text(content, encoding='utf-8')
        temp.replace(DATA / name)
    print(dump({'status': info['status'], 'counts': counts,
                'vocabulary_entries': len(vocabulary), 'length_bounds': info['required_length_bounds'],
                'parser_collisions': info['normalization']['collisions_introduced_by_parser'],
                'test_unseen_characters': info['test_characters_unseen_in_train']}))


if __name__ == '__main__':
    main()
