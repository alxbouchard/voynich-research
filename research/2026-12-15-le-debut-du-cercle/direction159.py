"""Orientation of whole groups. This module never reads circular test loci."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import math
import random
from string import ascii_lowercase
from corpus import DRAW, SPLIT, corpus, extremities

EPS = 1e-9
PRE_SEED = 1590101
SIM_SEED = 1592601


def sign(x):
    return int(x > EPS) - int(x < -EPS)


def paired(sequence):
    # No inferred edges across hidden groups. The closing edge is included once.
    return zip(sequence, sequence[1:] + sequence[:1])


class Reader:
    def __init__(self, training):
        self.counts = counts = Counter()
        for line in training:
            for x, y in zip(line, line[1:]):
                if x is not None and y is not None:
                    counts[x[-1], y[0]] += 1
        keys = [(i, j) for i in ascii_lowercase for j in ascii_lowercase]
        total = sum(counts.values()) + len(keys) / 2
        exits = {i: sum(counts[i, j] + .5 for j in ascii_lowercase) for i in ascii_lowercase}
        entries = {j: sum(counts[i, j] + .5 for i in ascii_lowercase) for j in ascii_lowercase}
        self.table = {(i, j): math.log2((counts[i, j] + .5) * total / (exits[i] * entries[j]))
                      for i, j in keys}

    def weight(self, x, y):
        if x is None or y is None:
            return 0.
        return self.table[x[-1], y[0]] - self.table[y[-1], x[0]]

    def score(self, groups):
        return math.fsum(self.weight(x, y) for x, y in paired(groups))

    def details(self, groups):
        w = [self.weight(x, y) for x, y in paired(groups)]
        full = math.fsum(w)
        no_q = math.fsum(v for (x, y), v in zip(paired(groups), w)
                         if x and y and 'q' not in (x[0], y[0]))
        return dict(valid_edges=sum(bool(x and y) for x, y in paired(groups)),
                    score_bits=round(full, 8), verdict=sign(full),
                    no_q_bits=round(no_q, 8), no_q_verdict=sign(no_q),
                    open_bits=round(full - w[-1], 8), open_verdict=sign(full - w[-1]),
                    min_bits=round(full-max(w), 8), max_bits=round(full-min(w), 8),
                    worst_for_winner=sign(full-max(w) if full >= 0 else full-min(w)))


@dataclass
class Block:
    kind: str
    sheet: str
    page: str
    idx: int
    groups: list


def slices(tab, kind, full_blocks):
    """Drawings consume no word slot. They block an edge even at a new origin."""
    out = []
    for (sheet, page), values in tab.items():
        starts = [i for i, word in enumerate(values) if word != DRAW]
        n = len(starts)
        if n < 18:
            continue
        if full_blocks:
            pieces = [values[starts[i]:starts[i+30] if i+30<n else len(values)]
                      for i in range(0, n-29, 30)]
        else:
            pieces = [values]
        for idx, part in enumerate(pieces, 1):
            out.append(Block(kind, sheet, page, idx, list(map(extremities, part))))
    return out


def prepare(edition, split):
    old = json.loads(SPLIT.read_text(encoding='utf-8'))
    learn, check = [set(old[part]) for part in ('fit', 'test')]
    assert not learn.intersection(check)
    hold = set('HIJKLN')
    train, ordinary, local, train_sheets = [], defaultdict(list), defaultdict(list), set()
    for line in corpus(edition, 'prose').values():
        sheet = line.sheet
        fs = line.fields(split)
        if line.hand == '4' and sheet[0] in 'IJ' and line.kind in ('P0', 'P1', 'Pb'):
            local[sheet, line.page].extend(fs)
        if sheet[0] in hold or line.kind != 'P0':
            continue
        if sheet in learn:
            train.append([extremities(f) for f in fs])
            train_sheets.add(sheet)
        elif sheet in check:
            ordinary[sheet, line.page].extend(fs)
        else:
            raise AssertionError(sheet)
    std = slices(ordinary, 'other', True)
    near = slices(local, 'hand4', False)
    assert not train_sheets.intersection(x.sheet for x in std+near)
    reader = Reader(train)
    info = dict(training_lines=len(train), training_edges=sum(reader.counts.values()),
                fit=sorted(train_sheets), test=sorted({x.sheet for x in std}),
                local=sorted({x.sheet for x in near}))
    return reader, std, near, info


def conceal(words, rng):
    rotation = rng.randrange(len(words))
    sequence = words[rotation:] + words[:rotation]
    direction = rng.choice([-1, 1])
    seen = sequence[::direction]
    return seen, direction, rotation


def no_message(rng):
    """Invent redundant nonsense words, deliberately link y to q, l to o."""
    endings = rng.choices('yl', k=30)
    return [('q' if endings[i-1] == 'y' else 'o') + rng.choice(['ax', 'ee', 'zz', 'sh']) + y
            for i, y in enumerate(endings)]


def controls(edition, split):
    reader, std, near, dataset = prepare(edition, split)
    rng = random.Random(PRE_SEED)
    blocks, summary = [], {'inputs': dataset}
    local_totals = defaultdict(list)
    for kind, seqs in [('other', std), ('hand4', near)]:
        for b in seqs:
            seq, target, rotation = conceal(b.groups, rng)
            predicted = reader.score(seq)
            real = reader.score(b.groups)
            assert math.isclose(predicted * target, real, abs_tol=1e-10)
            assert math.isclose(reader.score(seq[::-1]), -predicted, abs_tol=1e-10)
            if kind == 'hand4':
                local_totals[b.sheet].append(real)
            blocks.append(dict(edition=edition, commas='split' if split else 'joined',
                               control=kind, sheet=b.sheet, panel=b.page,
                               part=b.idx, slots=len(b.groups), used=sum(x is not None for x in seq),
                               rotation=rotation, target=target,
                               score_shown=round(predicted, 8), answer=sign(predicted),
                               correct=int(sign(predicted)==target)))
        count = [r for r in blocks if r['control']==kind]
        summary[kind] = dict(total=len(count), correct=sum(r['correct'] for r in count),
                             tied=sum(r['answer']==0 for r in count))
    summary['local_by_sheet'] = {k: round(math.fsum(v), 8) for k, v in local_totals.items()}

    # Shuffles of whole groups keep the per-block inventory and all internal spellings.
    rng = random.Random(PRE_SEED)
    total = hit2 = 0
    runs = []
    for trial in range(199):
        success = tie = 0
        for block in std:
            shuffled = block.groups.copy()
            rng.shuffle(shuffled)
            seq, target, _ = conceal(shuffled, rng)
            result = sign(reader.score(seq))
            success += int(result == target)
            tie += int(result == 0)
        runs.append(dict(edition=edition, commas='split' if split else 'joined',
                         trial=trial+1, hits=success, ties=tie, n=len(std)))
        total += len(std)
        hit2 += 2 * success + tie
    summary['shuffled'] = dict(n=total, half_hits=hit2, rate=round(hit2/(2*total), 8))

    rng = random.Random(PRE_SEED)
    synthetic, mixed = Counter(), Counter()
    for _ in range(1000):
        sequence = list(map(extremities, no_message(rng)))
        synthetic[sign(reader.score(sequence))] += 1
        rng.shuffle(sequence)
        mixed[sign(reader.score(sequence))] += 1
    summary['no_message'] = {k: dict(n=sum(d.values()), correct=d[1], tied=d[0])
                             for k,d in [('linked', synthetic), ('permuted', mixed)]}
    summary['gate'] = dict(
        ordinary=len(std)>=100 and 3*summary['other']['correct']>=2*len(std),
        same_hand=len(near)>=6 and 3*summary['hand4']['correct']>=2*len(near),
        local_both=set(local_totals)=={'I1','J1'} and all(sum(v)>EPS for v in local_totals.values()),
        shuffled=0.45 <= hit2/(2*total) <= 0.55)
    summary['pass_control'] = all(summary['gate'].values())
    return summary, blocks, runs
