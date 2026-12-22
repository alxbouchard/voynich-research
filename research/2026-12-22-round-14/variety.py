"""Post-score diversity audit. Count recurring primary inputs without changing a prediction."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import pack
import argparse
from inventory import writecsv
from stimuli import FAMILIES, NBOOK, book, training


def digest(x):
    return sha256(pack('>'+str(len(x))+'Q', *x)).digest()


def count():
    training_ids = {digest(x) for x,y in training()}
    prior = set()
    summaries = []
    for stage in ('development','reserve'):
        bank = set()
        for family in FAMILIES:
            primary = Counter()
            seen = set()
            by_answer = [set(),set()]
            for j in range(NBOOK[stage]):
                for xx,y,v,mixed in book(stage,family,j):
                    values = [digest(x) for x in xx]
                    seen.update(values)
                    primary[values[v]] += 1
                    by_answer[y].add(values[v])
            summaries.append(dict(stage=stage,family=family,cases=sum(primary.values()),
                    distinct_primary=len(primary),largest_primary_frequency=max(primary.values()),
                    primary_with_both_answers=len(by_answer[0] & by_answer[1]),
                    distinct_any_version=len(seen),shared_with_training=len(seen & training_ids),
                    shared_with_development=len(seen & prior) if stage=='reserve' else '',
                    shared_with_earlier_families_in_bank=len(seen & bank)))
            bank.update(seen)
        if stage=='development':
            prior=bank
    return summaries


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('file',type=Path)
    target=ap.parse_args().file
    if target.exists() or target.is_symlink():
        raise FileExistsError('Use a fresh output path')
    writecsv(target,count())
