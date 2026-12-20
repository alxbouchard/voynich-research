"""Descriptive comparison requested by the observed calibration failure.

Post-opening, no change to any prediction, gate, sample or interpretation of the manuscript.
"""
import csv
import sys
from pathlib import Path
from collections import Counter

HERE=Path(__file__).resolve().parent


def compare(root):
    values={}
    with (root/'per_reading.csv').open() as f:
        for row in csv.DictReader(f):
            if row['layout']=='full' and row['method']=='choice' and row['family'] in ('source','formula'):
                k=(row['source_id'],row['family'],row['version'])
                assert k not in values
                values[k]=row
    assert len(values)==320
    results=[]
    for sid in sorted({k[0] for k in values},key=int):
        line=dict(source_id=sid)
        for kind in ['source','formula']:
            both=[values[sid,kind,v] for v in ('clean','stress')]
            line[kind+'_joint']=int(all(int(e['alert']) for e in both))
            line[kind+'_clean']=both[0]['score']
            line[kind+'_stress']=both[1]['score']
        results.append(line)
    with (root/'paired.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
    print('Joint alerts (source, formula)',dict(Counter((r['source_joint'],r['formula_joint']) for r in results)))


if __name__=='__main__':
    compare(Path(sys.argv[1]))
