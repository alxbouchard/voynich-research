"""Round 19. Verify the inventory and replay the stop decision offline."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from hashlib import sha256
import re

from controles import check, check_lot, synthetic
from effectifs import TARGETS, decision, lot, spans
from pieces import HERE, audit_index, csvfile, latin

GROUPS = {'bains': ('MOVR', TARGETS), 'reserve': ('W', TARGETS),
          'technique_amont': ('H', 'RA'), 'technique_reserve': ('T', 'RA')}


def checksums():
    manifest = HERE / 'SHA256SUMS'
    seen = set()
    for line in manifest.read_text(encoding='utf-8').splitlines():
        entry = re.fullmatch(r'([a-f0-9]{64})  ([a-zA-Z0-9_-]+\.(?:md|py|csv|json))', line)
        check(entry is not None, 'malformed digest')
        value, name = entry.groups()
        check(name not in seen and sha256((HERE / name).read_bytes()).hexdigest() == value,
              'checksum ' + name)
        seen.add(name)
    check({p.name for p in HERE.iterdir() if p.suffix in ('.csv', '.md', '.py', '.json')} == seen,
          'study file list')
    print(f"{len(seen)} study files checked")


def recount(folder=None, tei=None):
    views, images, inventory = audit_index(folder)
    readings = csvfile('lectures', 'unite')
    lots = defaultdict(list)
    lengths = {}
    for key, r in readings.items():
        img = images[r['image']]
        scene = img['vue']
        v = views[scene]
        group = v['lot']
        check(scene[0] in GROUPS[group][0] and re.fullmatch(scene+r'-[1-9]\d*', key), key)
        state, tags = r['etat'], r['cibles']
        check(state in ('net', 'court', 'doute', 'double', 'rejet') and r['motif'], key)
        check(set(tags) <= set(TARGETS+'U') and len(set(tags)) == len(tags), key)
        check((state == 'rejet') == (tags == ''), key)
        if state in ('net', 'court', 'double'):
            check(len(tags) == 1 and tags in TARGETS, key)
            lengths[key] = spans(r, img)
        else:
            check(not any(r[t] for t in ('x1', 'y1', 'x2', 'y2')), key)
        check(v['famille_provisoire'] or state == 'rejet', key)
        lots[group].append(dict(r, family=v['famille_provisoire']))
    out = {}
    for group, (_, classes) in GROUPS.items():
        rows = lots[group]
        out[group] = lot(rows, classes)
        check_lot(rows, classes, out[group])
    main_test = decision(out['bains'], out['reserve'])
    secondary = decision(out['technique_amont'], out['technique_reserve'])
    check(main_test['arret'] and secondary['arret'], "review changed data before any new study")
    return dict(inventaire=inventory, lectures=len(readings), distances=lengths, lots=out,
                principal=main_test, machines=secondary, yale_evalue=False,
                score_historique=None, comparaison_latine=latin(views, images, tei),
                controles_artificiels=synthetic())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--images', type=Path, help='optional local JPEG directory (e.g. V17z.jpg)')
    ap.add_argument('--tei', type=Path, help='optional local CESURA TEI export')
    ap.add_argument('--write', action='store_true', help='write a NEW resultats.json if absent')
    args = ap.parse_args()
    if not args.write:
        checksums()
    result = recount(args.images, args.tei)
    data = (json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)+'\n').encode()
    path = HERE / 'resultats.json'
    if args.write:
        with path.open('xb') as f:
            f.write(data)
    else:
        check(path.read_bytes() == data, 'different resultats.json')
    print(result['inventaire']['vues'], 'views,', result['lectures'], 'reading records')
    for group, (_, keys) in GROUPS.items():
        r = result['lots'][group]
        print(group, keys, [r['strict']['marges'][c] for c in keys],
              'relaxed joint minimum and forced scenes', r['large']['couverture'])
    for key in ('principal', 'machines'):
        print(key, result[key])
    print('Synthetic detections (four with/without, two with/without)',
          [q['detected'] for q in result['controles_artificiels']])
    print("Recount complete. Both historical comparisons stopped. No MS 408 score.")


if __name__ == '__main__':
    main()
