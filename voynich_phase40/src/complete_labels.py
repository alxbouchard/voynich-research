"""Post-result scope supplement: include every Ls locus leader, preserving frozen results."""
from collections import Counter
from data import ROOT, frozen, loci, read, save
from equations import decode
from verify import projection


def run():
    frozen()
    anchors = read(ROOT / 'ANCHORS.json')['anchors']
    records, counts = [], []
    for fit in read(ROOT / 'results/fits.json'):
        if fit['fit']['status'] != 'unique_on_covered_letters':
            continue
        for source in ['ZL', 'IT']:
            rows = projection(source, fit['variant']['id'], fit['fit']['models'][0], anchors, all_star_labels=True)
            selected = [r for r in loci(source) if r['locus'].split('.')[0] in {'f68r1', 'f68r2', 'f68r3'} and r['kind'][1:] == 'Ls']
            assert [(r['locus'], r['raw'], r['kind']) for r in selected] == [(r['locus'], r['raw'], r['kind']) for r in rows]
            for row in rows:
                if row['decoded'] is not None:
                    assert decode(row['raw'].replace('.', ' '), fit['fit']['models'][0]) == row['decoded']
            added = [r for r in rows if r['kind'] != '@Ls']
            counts.append({'source': source, 'variant': fit['variant']['id'], 'all_Ls_loci': len(rows),
                           'counts': dict(sorted(Counter(r['status'] for r in rows).items())),
                           'complete_outside_anchors': sum(r['status'] == 'complete_literal' and not r['anchor_locus'] for r in rows),
                           'added_loci': [r['locus'] for r in added],
                           'added_complete': [{'locus': r['locus'], 'raw': r['raw'], 'literal': r['decoded']['text']} for r in added if r['status'] == 'complete_literal']})
            records.extend(rows)
    out = {'boundary': 'NOT_TRANSLATION', 'post_result_supplement': True,
           'reason': 'Frozen protocol selected literal @Ls only. Other leaders +Ls,=Ls,*Ls also denote star-label loci. This supplement completes spatial coverage, not model tuning; original58-row-per-source outputs remain unchanged.',
           'counts': counts, 'records': records}
    save(ROOT / 'results/all_star_labels.json', out)
    print(counts)


if __name__ == '__main__':
    run()
