"""Build a response-free selection frame for controls."""
from pathlib import Path
from dataclasses import asdict
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as l


def build(root, out):
    l.check_plan()
    from reader import corpus
    from plan import inventaire as inv
    # Use the byte-identical, archived reader alongside the plan.
    inv.load = lambda _root: corpus
    r, edges = inv.basic(root, mask=True)
    good = sorted((a for a in set(r['IT']).intersection(r['ZL'])
                   if a.j % 2 == 0 and a.role in ('L', 'M')
                   and edges['ZL'][a.loc] == edges['IT'][a.loc]),
                  key=lambda a:a.idx())
    l.require(all(set(edges['IT'][a.loc]) == {'.'} for a in good), 'unexpected field delimiters')
    ids = {}
    slots = [l.Slot(a.loc, a.j, len(edges['ZL'][a.loc])+1, a.sheet, a.hand,
                    a.section, a.currier, ids.setdefault(a.first, len(ids))) for a in good]
    lists, train = l.roster(slots)
    l.check_layout(slots, lists, train)
    for tag in l.LISTS:
        previous = l.read_csv(l.HERE / 'plan/output' / ('odd_' + tag + '.csv'))
        native = inv.allocate(good, 'L', edges['ZL'], match_right=(tag == 'right'))
        l.require(len(native)==len(previous)==len(lists[tag]), 'selection sizes')
        for (a, b), row, (i, k) in zip(native, previous, lists[tag]):
            l.require((good[i], good[k]) == (a,b) and a.first == b.first == row['first'],
                      'two selectors disagree')
    out.mkdir(exist_ok=False)
    l.save_csv(out / 'slots.csv', [asdict(a) for a in slots])
    l.require(l.from_csv(out / 'slots.csv') == (slots, lists, train), 'round trip')
    lines, forms = l.heldout(slots, lists)
    stats = dict(slots=len(slots), lines=len({a.loc for a in slots}), forms=len(ids),
                 reserved_lines=len(lines), reserved_forms=len(forms),
                 train={q:dict(L=sum(slots[i].j == 0 for i in tt),
                               I=sum(slots[i].j != 0 for i in tt),
                               lines=len({slots[i].loc for i in tt}),
                               sheets=len({slots[i].sheet for i in tt}),
                               forms=len({slots[i].x for i in tt})) for q,tt in train.items()},
                 by_list={tag:dict(l.Counter(slots[i].q for i,k in pp)) for tag,pp in lists.items()})
    l.save_json(out/'support.json',stats)
    print('OK masked layout',len(slots),'positions,',len(lines),'lines excluded from fitting')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('python3 -I -B prepare.py REPOSITORY NEW_FOLDER')
    build(Path(sys.argv[1]),Path(sys.argv[2]))
