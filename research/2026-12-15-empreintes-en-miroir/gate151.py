"""One full catalogue application with fixed transform and cut-off."""
from match151 import *
def run():
    queries=groups('dev')+groups('held')
    records,surfaces=test(queries,'full')
    assert set(surfaces)==set(FRONTS+BACKS)
    check(surfaces)
    totals=stats(queries,records,52)
    assert len(totals)==5
    write('retrieval',totals)
    for r in totals:
        print(r)
    flag=bool(all(r['accept'] for r in totals[:3]) and any(r['accept'] for r in totals[3:]) and
         not any(r['bad_accept'] for r in totals[2:]))
    write('gate',[dict(development=sum(x['accept'] for x in totals[:2]),
        held=sum(x['accept'] for x in totals[2:]),false_when_removed=sum(x['bad_accept'] for x in totals[2:]),
        eligible_for_next_stage=int(flag))])
    print('eligible for next stage',flag)
if __name__=='__main__':
    run()
