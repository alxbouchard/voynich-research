"""Recheck the four already known comparisons of Round 16 C. Standard library."""
import csv
from pathlib import Path

def compare(first, second):
    if len(first) != 9 or len(second) != 9:
        raise ValueError("nine observations required")
    known = [(a,b) for a,b in zip(first,second) if '?' not in (a,b)]
    good = sum(a == b for a,b in known)
    return good, len(known)-good, 9-len(known)

def controle():
    with Path(__file__).with_name("temoins_R16.csv").open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    if [r['sign'] for r in rows] != 'Pisces Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio'.split():
        raise ValueError('wrong order')
    codes = {k: ''.join(r[k] for r in rows) for k in ['Y','MC','VC','MP','VP']}
    if codes['Y'] != 'HLYY2YNNY':
        raise ValueError('reference')
    for a,b in [('MC','VC'),('MP','VP'),('MC','MP'),('VC','VP')]:
        yes, no, missing = compare(codes[a],codes[b])
        print(a,b,yes,no,missing)
        if not (yes>=7 if a[1]==b[1] else no>=3):
            raise ValueError('STOP')
    return codes['Y']

if __name__ == '__main__':
    controle()
