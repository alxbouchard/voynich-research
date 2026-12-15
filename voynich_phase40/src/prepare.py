"""Recover observed anchors, citations and inspectable native-image crops before scoring."""
import re
from PIL import Image
from data import ROOT, loci, read, save, sha

DEFINITIONS = [
    ('A', 'f68r2.19', 'f68r2.S.11', 'polar', ['cholar', 'chodar'], '1006196', [2690, 1790, 3050, 2010], 0),
    ('B', 'f68v2.17', 'f68v2.S.1', 'expe', ['ypchy', 'yypchy'], '1006197', [3870, 1090, 4240, 1400], 180),
    ('C', 'f68r3.11', 'f68r3.X.1', 'toare', ['doaro', 'doary'], '1006196', [5150, 1110, 5600, 1490], 0),
    ('D', 'f68r1.15', 'f68r1.S.24', 'ocete', ['otydy'], '1006196', [700, 1320, 990, 1510], 0),
    ('E', 'f68r1.26', 'f68r1.S.22', 'ocor', ['otor'], '1006196', [300, 1780, 600, 1985], 0),
]


def prepare():
    assert not (ROOT / 'FREEZE.json').exists(), 'Frozen preparation must not be overwritten'
    modern = {s: {r['locus']: r for r in loci(s)} for s in ['ZL', 'IT']}
    anchors = []
    for letter, locus, old_locus, plain, forms, oid, bbox, rotation in DEFINITIONS:
        witnesses = []
        for source in ['ZL', 'IT']:
            row = dict(modern[source][locus])
            value = row['raw'].split('<->')[-1] if letter == 'B' else row['raw']
            assert re.fullmatch('[a-z]+', value), value
            row.update({'normalized': value, 'extraction': 'word after <->' if letter == 'B' else 'whole locus'})
            witnesses.append(row)
        filename = 'f0' + old_locus.split('.')[0][1:] + '_tr.txt'
        for number, line in enumerate((ROOT / 'sources' / filename).read_text().splitlines(), 1):
            match = re.fullmatch(r'<' + re.escape(old_locus) + r';([^>]+)>\s+(.+)', line)
            if not match:
                continue
            value = match.group(2).split('=')[0]
            if letter == 'B':
                value = value.split('{star}')[-1]
            value = value.replace('!', '')
            assert re.fullmatch('[a-z]+', value), value
            witnesses.append({'source': filename, 'transcriber_code': match.group(1),
                              'source_line': number, 'line': line, 'normalized': value,
                              'extraction': 'after {star}, before =; remove ! alignment padding' if letter == 'B' else 'before =; remove ! alignment padding'})
        assert set(forms) == {w['normalized'] for w in witnesses}, (letter, witnesses)
        crop_path = 'evidence/' + letter + '.png'
        im = Image.open(ROOT / 'sources' / (oid + '.jpg'))
        im.crop(bbox).rotate(rotation).save(ROOT / crop_path)
        anchors.append({'id': letter, 'locus': locus, 'historical_locus': old_locus,
                        'proposed': plain, 'claim_status': 'author conjecture, not trusted plaintext',
                        'paper_figure': 'Figure1' + letter + ', PDF page4',
                        'forms': [{'text': form, 'witness_indices': [i for i, w in enumerate(witnesses) if w['normalized'] == form]} for form in forms],
                        'witnesses': witnesses,
                        'image': {'oid': oid, 'source': 'sources/' + oid + '.jpg', 'size': list(im.size),
                                  'bbox_xyxy': bbox, 'display_rotation_degrees': rotation,
                                  'crop': crop_path, 'crop_sha256': sha(ROOT / crop_path),
                                  'assessment': 'spatially matched to published figure; no new glyph adjudication'}})
    save(ROOT / 'ANCHORS.json', {'boundary': 'NOT_TRANSLATION', 'anchors': anchors})
    records = []
    for path in sorted((ROOT / 'sources').iterdir()):
        if path.name in ['ZL.txt', 'IT.txt']:
            original = ROOT.parent / 'voynich_phase31' / 'sources' / path.name
            assert sha(original) == sha(path)
            url = None
            origin = 'byte-identical phase31/source inventory and raw transcript'
        elif path.name.endswith('_tr.txt'):
            url = 'https://www.voynich.nu/q09/' + path.name
            origin = 'historical interlinear served by voynich.nu; downloaded2026-11-17'
        elif path.suffix == '.jpg':
            url = 'https://collections.library.yale.edu/iiif/2/' + path.stem + '/full/full/0/default.jpg'
            origin = 'Yale Beinecke MS408; native image downloaded2026-11-17'
        else:
            url = 'https://pure.mpg.de/rest/items/item_3644902_2/component/file_3644903/content'
            origin = 'Caspari and Faccini, A Key to the Voynich Manuscript; phase38 pinned source'
        records.append({'file': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size,
                        'sha256': sha(path), 'url': url, 'origin': origin})
    save(ROOT / 'SOURCES.json', {'records': records,
         'paper_doi': '10.31235/osf.io/8b4we_v1', 'paper_license': 'CC BY-NC4.0',
         'visual_limits': 'Same AI operator knows proposed readings. Crops locate hypotheses, not independent palaeographic confirmation.',
         'normalization_reference': 'https://www.ic.unicamp.br/en/~stolfi/EXPORT/voynich/98-12-28-interln16e6/',
         'normalization_limits': 'The ! marker in interlinears is alignment padding. No unknown glyph * was removed. Eight variants are mixed local sensitivity scenarios, not independent manuscripts.',
         'modern_transcript_versions': {'ZL': '3b,13/05/2025', 'IT': '2a,02/02/2023,modified25/06/2025'},
         'reused_solver': [{'file': 'src/' + name, 'origin': 'voynich_phase30/src/' + name,
                           'sha256': sha(ROOT / 'src' / name),
                           'unchanged': sha(ROOT / 'src' / name) == sha(ROOT.parent / 'voynich_phase30' / 'src' / name)}
                          for name in ['equations.py', 'common.py']]})


if __name__ == '__main__':
    prepare()
