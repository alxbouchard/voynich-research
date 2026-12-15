"""Offline audit of pinned CMM source. Outputs are NOT_TRANSLATION."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import statistics
import tempfile

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / 'sources/upstream'


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n')


def load_core(temp):
    raw = (UP / 'voynich_pipeline.py').read_bytes()
    invalid = [(i, x) for i, x in enumerate(raw) if x > 127]
    assert invalid == [(15090, 146)]
    assert raw.splitlines()[417].lstrip().startswith(b'# Silence Transformers')
    # Source contains one cp1252 apostrophe in a comment, preventing normal UTF-8 import.
    adapted = raw.replace(b'\x92', b"'")
    code = compile(adapted, str(UP / 'voynich_pipeline.py'), 'exec')
    ns = {'__name__': 'cmm_audit_core', '__file__': str(UP / 'voynich_pipeline.py')}
    old = Path.cwd()
    os.environ['MPLBACKEND'] = 'Agg'
    os.environ['MPLCONFIGDIR'] = str(Path(temp) / 'mpl')
    try:
        os.chdir(temp)
        exec(code, ns)
    finally:
        os.chdir(old)
    return ns, {
        'original_sha256': hashlib.sha256(raw).hexdigest(),
        'in_memory_sha256': hashlib.sha256(adapted).hexdigest(),
        'replaced_byte_offset_zero_based': 15090,
        'change': '0x92 to 0x27 in comment only; upstream bytes preserved',
        'full_cli_executed': False, 'bert_invoked': False,
    }


def decode(ns, text, fid):
    cleaned = ns['sanitize_eva_field'](text)
    ctx = ns['context_for_folio'](fid)
    clauses = ns['decode_eva_to_latin_clauses'](cleaned, ctx)
    tokens = [t for c in clauses for t in c]
    metrics = ns['compute_metrics'](tokens, clauses)
    english = ns['select_concise'](clauses, k=12, diversity=0.7)
    predicted = round(1 - len(clauses) / len(tokens), 4) if tokens else 0.0
    return {'folio_context_input': fid, 'context': ctx, 'input': text,
            'sanitized_input': cleaned, 'clauses': clauses,
            'english_generated_not_translation': english,
            'latin_token_count': len(tokens), 'metrics': metrics,
            'predicted_lexicon_alignment': predicted,
            'identity_holds': predicted == metrics['lexicon_alignment']}


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def summary(rows):
    def stats(key):
        vals = [r['metrics'][key] for r in rows]
        return {'min': min(vals), 'max': max(vals), 'mean': statistics.mean(vals),
                'median': statistics.median(vals)}
    return {'runs': len(rows),
            'nonempty': sum(bool(r['clauses']) for r in rows),
            'sanitized_input_unchanged': sum(r['input'] == r['sanitized_input'] for r in rows),
            'identity_pass': sum(r['identity_holds'] for r in rows),
            'lexicon_alignment': stats('lexicon_alignment'), 'z_score': stats('z_score'),
            'lexicon_ge_0_91': sum(r['metrics']['lexicon_alignment'] >= .91 for r in rows),
            'z_ge_18_4': sum(r['metrics']['z_score'] >= 18.4 for r in rows),
            'z_gt_30': sum(r['metrics']['z_score'] > 30 for r in rows)}


def main(out):
    spec = json.loads((ROOT / 'PROTOCOL.json').read_text())
    frozen = json.loads((ROOT / 'FREEZE.json').read_text())
    for name, digest in frozen['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    with tempfile.TemporaryDirectory(prefix='voynich-cmm-') as temp:
        ns, adaptation = load_core(temp)
        save(out / 'EXECUTION.json', adaptation)
        contexts = spec['controls']['contexts']
        closure = []
        for fid in contexts:
            ctx = ns['context_for_folio'](fid)
            values = list(ns['make_char_map'](ctx).values()) + list(ns['make_unit_map'](ctx).values())
            vocab = set(' '.join(values).split())
            closure.append({'context': ctx, 'vocabulary': sorted(vocab),
                            'outside_MED_LEX': sorted(vocab - ns['MED_LEX'])})
        save(out / 'VOCABULARY.json', {'contexts': closure, 'MED_LEX': sorted(ns['MED_LEX'])})
        assert all(not c['outside_MED_LEX'] for c in closure)
        unit_keys = sorted(k for k in ns['BASE_UNITS'] if ns['EVA_WORD'].fullmatch(k))
        runs = []
        for family in ['uniform_eva', 'unit_draws']:
            for sample in range(spec['controls']['samples_per_family']):
                rnd = random.Random(spec['controls']['seed_base'] + sample)
                if family == 'uniform_eva':
                    alpha = spec['controls'][family]['alphabet']
                    lo, hi = spec['controls'][family]['word_lengths']
                    words = [''.join(rnd.choice(alpha) for _ in range(rnd.randint(lo, hi)))
                             for _ in range(spec['controls']['words_per_sample'])]
                else:
                    words = [rnd.choice(unit_keys) for _ in range(spec['controls']['words_per_sample'])]
                for fid in contexts:
                    row = decode(ns, ' '.join(words), fid)
                    row.update(family=family, sample=sample, seed=spec['controls']['seed_base']+sample)
                    runs.append(row)
        for fid in contexts:
            row = decode(ns, spec['controls']['periodic_adversarial']['cycle'] * 100, fid)
            row.update(family='periodic_adversarial', sample=0, seed=None)
            runs.append(row)
        save(out / 'CONTROLS.json', {'unit_inventory': unit_keys, 'runs': runs})

        metrics = {r['folio']: r for r in read_csv(UP / 'output/metrics.csv')}
        decoded = {r['folio']: r for r in read_csv(UP / 'output/decoded_folios.csv')}
        inputs = {r['folio']: r for r in read_csv(UP / 'input/voynich_full_transcription.csv')}
        assert set(metrics) == set(decoded) == set(inputs)
        archive = []
        for fid, row in decoded.items():
            toks = row['latin'].split()
            c = int(metrics[fid]['clauses_kept'])
            expected = round(1 - c / len(toks), 4) if toks else 0.0
            direct = round(sum(t in ns['MED_LEX'] for t in toks) / (len(toks) or 1), 4)
            observed = float(metrics[fid]['lexicon_alignment'])
            archive.append({'folio': fid, 'N': len(toks), 'C': c, 'published_lex': observed,
                            'formula_lex': expected, 'direct_lex': direct,
                            'identity_holds': observed == expected == direct,
                            'outside_lex': sorted(set(toks) - ns['MED_LEX'])})
        replays = []
        for fid in spec['archived_results']['core_replay_folios']:
            r = decode(ns, inputs[fid]['text'], fid)
            lat = ' '.join(t for c in r['clauses'] for t in c)
            eng = ' '.join(r['english_generated_not_translation'])
            differences = {k: {'recomputed': v, 'published': metrics[fid][k]}
                           for k, v in r['metrics'].items() if float(metrics[fid][k]) != v}
            r['archived_latin_identical'] = lat == decoded[fid]['latin']
            r['archived_english_identical'] = eng == decoded[fid]['english']
            r['archived_metric_differences'] = differences
            replays.append(r)
        save(out / 'PUBLISHED_AUDIT.json', {'rows': archive, 'core_replays': replays})

        renamed = []
        labels = sorted(ns['MED_LEX'])
        rename = dict(zip(labels, labels[1:] + labels[:1]))
        for family in ['uniform_eva', 'unit_draws']:
            r = next(x for x in runs if x['family'] == family)
            toks = [t for c in r['clauses'] for t in c]
            changed = [rename.get(t, t) for t in toks]
            m = ns['compute_metrics'](changed, r['clauses'])
            renamed.append({'family': family, 'sample': r['sample'], 'context': r['context'],
                            'metrics_before': r['metrics'], 'metrics_after': m,
                            'all_metrics_identical': m == r['metrics'],
                            'token_labels_changed': sum(a != b for a, b in zip(toks, changed))})
        text = 'a' * 100
        clauses = ns['decode_eva_to_latin_clauses'](text, 'botanical')
        raw_tokens = ns['tokenize_word'](text, ns['make_unit_map']('botanical'), ns['make_char_map']('botanical'))
        random.seed(48000)
        zero = ns['sensitivity_test'](text, '1v', drop_ratio=0.0)
        diag = {'semantic_label_permutation': rename, 'permutation_results': renamed,
                'sensitivity_identity_mapping': {'input': text, 'drop_ratio': 0,
                    'number_units_selected': 1, 'permutation_of_single_value_is_identity': True,
                    'processed_clauses': clauses, 'raw_token_count': len(raw_tokens),
                    'processed_entropy': ns['entropy'](Counter(t for c in clauses for t in c)),
                    'raw_entropy': ns['entropy'](Counter(raw_tokens)), 'reported_drop_pct': zero}}
        save(out / 'DIAGNOSTICS.json', diag)
        overview = {'status': 'NOT_TRANSLATION', 'upstream_commit': spec['upstream_commit'],
                    'distinct_control_inputs': len(set(r['input'] for r in runs)),
                    'controls': {f: summary([r for r in runs if r['family'] == f])
                                 for f in ['uniform_eva', 'unit_draws', 'periodic_adversarial']},
                    'published_rows': len(archive),
                    'published_identity_pass': sum(r['identity_holds'] for r in archive),
                    'replayed_folios': [{k: r[k] for k in ['folio_context_input','archived_latin_identical',
                         'archived_english_identical','archived_metric_differences']} for r in replays],
                    'meaning_recovered': False, 'translation_validated': False}
        save(out / 'SUMMARY.json', overview)
        print(json.dumps(overview, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=ROOT / 'results')
    main(ap.parse_args().out)
