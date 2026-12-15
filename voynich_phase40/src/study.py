"""Exact consistency, permutations, seed dependence, conditional literal projections."""
import itertools
import re
from collections import Counter
from data import ROOT, frozen, labels, pairs, read, save, variants
from equations import decode, solve


def project(variant, model):
    anchor_loci = {a['locus'] for a in read(ROOT / 'ANCHORS.json')['anchors']}
    rows = []
    for source in ['ZL', 'IT']:
        for record in labels(source):
            row = {**record, 'variant_fit': variant['id'], 'anchor_locus': record['locus'] in anchor_loci,
                   'boundary': 'conditional_transliteration_not_translation'}
            if not re.fullmatch('[a-z]+(?:\.[a-z]+)*', record['raw']):
                row.update({'status': 'unsupported_markup', 'decoded': None})
            else:
                out = decode(record['raw'].replace('.', ' '), model)
                row.update({'status': 'complete_literal' if not out['errors'] else 'unknown_code', 'decoded': out})
            rows.append(row)
    return rows


def run():
    frozen()
    output = ROOT / 'results'
    assert not output.exists(), 'Use replay.py; existing results must be preserved'
    output.mkdir()
    anchors = read(ROOT / 'ANCHORS.json')['anchors']
    single = []
    for anchor in anchors:
        for form in anchor['forms']:
            pair = {'plain': anchor['proposed'], 'cipher': form['text']}
            single.append({'anchor': anchor['id'], 'pair': pair, 'fit': solve([pair])})
    fits, rivals, omitted, projections = [], [], [], []
    for variant in variants():
        pp = pairs(variant)
        out = solve(pp)
        fits.append({'variant': variant, 'pairs': pp, 'fit': out})
        for permutation in itertools.permutations(range(5)):
            rp = pairs(variant, permutation)
            ro = out if permutation == tuple(range(5)) else solve(rp)
            rivals.append({'variant': variant['id'], 'assignment': list(permutation), 'pairs': rp,
                           'published_assignment': permutation == tuple(range(5)), 'fit': ro})
        for index in range(5):
            training = [p for i, p in enumerate(pp) if i != index]
            held = pp[index]
            fit = solve(training)
            unseen = sorted(set(held['plain']) - set(''.join(p['plain'] for p in training)))
            prediction = None
            if fit['status'] == 'unique_on_covered_letters':
                prediction = decode(held['cipher'], fit['models'][0])
            omitted.append({'variant': variant['id'], 'omitted_anchor': anchors[index]['id'],
                            'training': training, 'held': held, 'fit': fit,
                            'letters_missing_from_training': unseen, 'prediction': prediction,
                            'matches_claim_without_completion': prediction is not None and not prediction['errors'] and prediction['text'] == held['plain']})
        if out['status'] == 'unique_on_covered_letters':
            projections.extend(project(variant, out['models'][0]))
    summary = {
        'boundary': 'NOT_TRANSLATION', 'variant_count': len(fits),
        'published_fit_statuses': dict(sorted(Counter(r['fit']['status'] for r in fits).items())),
        'compatible_published_variants': [r['variant']['id'] for r in fits if r['fit']['models']],
        'assignment_count': len(rivals),
        'assignments_by_variant': {v['id']: dict(sorted(Counter(r['fit']['status'] for r in rivals if r['variant'] == v['id']).items())) for v in variants()},
        'omissions_count': len(omitted),
        'omissions_by_variant': {v['id']: {'fit_statuses': dict(sorted(Counter(r['fit']['status'] for r in omitted if r['variant'] == v['id']).items())),
                                        'exact_claim_predictions': sum(r['matches_claim_without_completion'] for r in omitted if r['variant'] == v['id'])} for v in variants()},
        'projection_counts': [{'variant': v, 'source': s, 'counts': dict(sorted(Counter(r['status'] for r in projections if r['variant_fit'] == v and r['source'] == s).items())),
                               'complete_outside_anchors': sum(r['status'] == 'complete_literal' and not r['anchor_locus'] for r in projections if r['variant_fit'] == v and r['source'] == s)}
                              for v in sorted({r['variant_fit'] for r in projections}) for s in ['ZL', 'IT']],
        'selected_historical_transcription': None, 'historical_validation': False,
        'new_plaintext_verified': False, 'language_identified': None,
        'reason': 'Proposed seeds are conjectures and share their derivation. Mechanical consistency and conditional glyph projection do not establish their meanings or a continuous plaintext.'
    }
    for name, value in [('single_pairs', single), ('fits', fits), ('assignments', rivals),
                        ('omissions', omitted), ('projections', projections), ('SUMMARY', summary)]:
        save(output / (name + '.json'), value)
    print(summary)


if __name__ == '__main__':
    run()
