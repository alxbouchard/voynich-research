"""Export or replay the sparse evidence used by the reader. Contains no source prose.

Positions are zero-based in the marked sequence before the two option swaps.
Only marker locations and three classes of non-zero cue votes survive. This
projection is sufficient for the frozen reader and its controls by construction.
"""
from argparse import ArgumentParser
from pathlib import Path
from inventory import HERE, readcsv, require, writecsv
from stimuli import word, learner
from printed import control_input, grade, summarize, formalized

RESULTS = HERE/'results'
ROLE = ('s0','s1','m_earlier','m_later','vote_plus','vote_minus','vote_plus4')
REP = (0,1,2,3,word('former'),word('latter'),word('first'))
BLANK = 4


def sparse(items):
    rd = learner()
    require(all(x == 0 for x in rd.tokens.values()) and all(x == 0 for x in rd.pairs.values()),
            'nonzero lexical shortcut')
    require(BLANK not in rd.cue and set(rd.cue.values()) == {16,-16,64},'cue projection')
    slots = {i:ROLE[i] for i in range(4)}
    slots.update({w:{16:'vote_plus',-16:'vote_minus',64:'vote_plus4'}[v]
                  for w,v in rd.cue.items()})
    out = []
    for tier,book,idx,tag,line,x,y in items:
        row = dict(tier=tier,book=book,case=idx,tokens=len(x))
        seq = {name:[] for name in ROLE}
        for j,w in enumerate(x):
            if w in slots:
                seq[slots[w]].append(str(j))
        row.update({name:'|'.join(pos) for name,pos in seq.items()})
        out.append(row)
    return out


def expand():
    ref = {}
    for a in readcsv(HERE/'controls/anchors.csv'):
        ref['natural',a['book'],a['case']] = (a,a['tag'],a['line'])
    for a in readcsv(HERE/'controls/joins.csv'):
        ref[a['kind'],a['book'],a['pair']] = (a,'paired',a['line0']+'+'+a['line1'])
    for a in readcsv(HERE/'controls/cross.csv'):
        ref['cross','69425',a['line']] = (a,a['scope'],a['line'])
    rows = []
    for r in readcsv(RESULTS/'positions.csv'):
        key = (r['tier'],r['book'],r['case'])
        rec,tag,line = ref.pop(key)
        n = int(r['tokens'])
        require(4 <= n <= 100000,'invalid length')
        x = [BLANK]*n
        for name,w in zip(ROLE,REP):
            if r[name]:
                for i in map(int,r[name].split('|')):
                    require(0 <= i < n and x[i] == BLANK,'overlapping positions')
                    x[i] = w
        require(all(i in x for i in range(4)),'missing marker')
        rows.append((*key,tag,line,tuple(x),int(int(rec['month0'])>int(rec['month1']))))
    require(not ref and len(rows)==157,'unrepresented item')
    return rows


def replay(folder,source=None):
    if source is not None:
        writecsv(folder/'positions.csv',sparse(control_input(source)))
        require((folder/'positions.csv').read_bytes()==(RESULTS/'positions.csv').read_bytes(),
                'positions disagree with books')
    reduced = expand()
    rd = learner()
    answers = grade(reduced,rd)
    for name, rows in [('printed.csv',answers), ('printed_summary.csv',summarize(answers)),
                       ('standardized.csv',formalized(reduced,rd))]:
        writecsv(folder/('projected_'+name),rows)
        require((folder/('projected_'+name)).read_bytes()==(RESULTS/name).read_bytes(),
                'position replay '+name)
    print(len(reduced),'printed choices and all control predictions reproduced from sparse positions')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('csv',type=Path)
    args=p.parse_args()
    require(not args.csv.exists() and not args.csv.is_symlink(),'use a fresh destination')
    writecsv(args.csv,sparse(control_input(args.source)))
