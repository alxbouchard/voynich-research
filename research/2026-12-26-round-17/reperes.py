"""List the 1,983 botanical inputs as plain CSV or verify a local collection.

No downloading, no third-party packages. Run with -B to avoid bytecode files.
The adjacent study 90 supplies the original catalogues. The eight additional
high-resolution enlargements are outside the ranking experiment.
"""
import argparse
from collections import Counter
import csv
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from extraire import inventory, addition, require
from purdue import purdue


def manifest():
    seen = set()
    counts = Counter()
    for row in inventory() + addition() + purdue():
        group = 'ORIG' if row['book'] in {'ox', 'fi', 'nap', 'm652', 'jac', 'yale'} else 'NEW'
        item = row['item']
        url = urlsplit(row['url'])
        if (not re.fullmatch(r'[a-z0-9]+[-_][0-9]+', item) or item in seen
                or not re.fullmatch('[0-9a-f]{64}', row['sha256'])
                or url.scheme != 'https' or not url.hostname or url.username or url.password):
            raise ValueError('invalid catalogue data')
        seen.add(item)
        counts[group] += 1
        yield group, row['book'], item + '.jpg', row['sha256'], row['url']
    if counts != {'ORIG': 1602, 'NEW': 381}:
        raise ValueError('input totals')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', type=Path, nargs=2, metavar=('ORIG', 'NEW'),
                        help='check expected files in the two local directories instead of listing URLs')
    args = parser.parse_args()
    rows = list(manifest())
    if not args.verify:
        out = csv.writer(sys.stdout, lineterminator='\n')
        out.writerow(('directory', 'book', 'filename', 'sha256', 'url'))
        out.writerows(rows)
        return
    roots = dict(zip(('ORIG', 'NEW'), args.verify))
    failures = 0
    for group, _, name, digest, _ in rows:
        try:
            require(roots[group] / name, digest)
        except (OSError, ValueError):
            print(f'{group}/{name} unavailable or different', file=sys.stderr)
            failures += 1
    print(f'{len(rows) - failures}/{len(rows)} verified')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
