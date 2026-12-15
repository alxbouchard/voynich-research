"""Check study manifests and input hashes, offline and without rewriting files."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'research'
DIRS = {'156': '2026-12-15-formes-et-legendes', '157': '2026-12-15-deux-couronnes'}
SIZES = {'156': 9, '157': 6}
INPUTS = {
    '156': {
        'voynich_20261028/data/ZL3b-n.txt': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
        'voynich_20261028/data/IT2a-n.txt': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    },
    '157': {
        'research/2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv':
            '82c716f14e8c7d5775c5d941239eb7e6c8000c84925b8af647595f606efcaba9',
        'research/2026-12-14-degres-et-astres/resultats/01-tables/blocks.csv':
            '5ce6968bbd889cea0ad643dc95cdf202a5d16e80c4b7d8ebb1a2e37cb37525e9',
    },
}


def records(study):
    folder = BASE / DIRS[study] / 'resultats'
    for item in sorted(folder.rglob('*')):
        if item.is_file():
            data = item.read_bytes()
            yield dict(study=study, path=item.relative_to(BASE).as_posix(),
                       bytes=str(len(data)), sha256=sha256(data).hexdigest())


def verify(study):
    errors = []
    for name, digest in INPUTS[study].items():
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            errors.append(name)
    with (BASE / DIRS[study] / 'RESULTATS.csv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f))
    current = list(records(study))
    if len(listed) != SIZES[study] or len(current) != SIZES[study]:
        errors.append('unexpected file count')
    if listed != current:
        by_path = Counter(tuple(sorted(r.items())) for r in listed)
        actual = Counter(tuple(sorted(r.items())) for r in current)
        diff = list(by_path - actual) + list(actual - by_path)
        errors.extend(sorted({dict(row)['path'] for row in diff}) or ['manifest order'])
    if errors:
        raise SystemExit('Study ' + study + ' mismatch in ' + ', '.join(errors))
    print(f'{study} OK, {len(INPUTS[study])} inputs, {len(current)} outputs. Integrity only.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('study', nargs='?', choices=list(DIRS))
    choice = cli.parse_args().study
    try:
        for item in ([choice] if choice else DIRS):
            verify(item)
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        sys.exit(str(exc))
