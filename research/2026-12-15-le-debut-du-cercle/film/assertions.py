"""Map the statements shown in the animation to their data and check the scans."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import random
import sys

STUDY = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(STUDY))
from direction159 import PRE_SEED, no_message

if not __debug__:
    raise RuntimeError('Enable assertions for the film checks.')
scans = Path(sys.argv[1])
output = STUDY / 'resultats'


def data(stem):
    return json.loads((output/(stem+'.json')).read_text())


def rows(stem):
    with (output/(stem+'.csv')).open(encoding='utf-8') as fp:
        return list(csv.DictReader(fp))


manifest = {r['id']:r['sha256'] for r in rows('scans')}
for oid in ['1006194','1006201']:
    assert sha256((scans/(oid+'.jpg')).read_bytes()).hexdigest()==manifest[oid]
r = data('ring159')
assert r['all_correct']==31 and r['all_reverse']==2 and r['panels']==19
for tag, value in [('ZL_joined',32),('ZL_split',38),('IT_joined',36),('IT_split',36)]:
    result = r['variants'][tag]
    assert len(result['sheets'])==4 and result['wins']==value and result['n']==41
    assert data('control159')[tag]['no_message']['linked']==dict(correct=1000,n=1000,tied=0)
    tied = data('proofs')[tag]['examples']['f70v1.12']
    assert tied['dx']==tied['dy']==['3/4','5/7','6/7','6/7']
assert no_message(random.Random(PRE_SEED))[:3]==['oeey','qshl','oeel']
source = rows('examples159')[0]
assert source['locus']=='f67r1.5' and source['variant']=='ZL_joined'
groups = source['source'].split()
assert len(groups)==37 and groups[1:4]==['shdy','chokeody','ykeedal']
assert [groups[i-1] for i in (3,10,23)]==['chokeody','choteedy','choteoky']
bound = rows('bounds159')[0]
assert bound['locus']=='f67r1.5' and bound['variant']=='ZL_joined'
assert int(bound['circular_min'])==14376960
print('Two frames, ring results, control, exact distances and bound verified.')
