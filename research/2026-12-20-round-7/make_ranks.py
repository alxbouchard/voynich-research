"""Create a rank-only derivative from the verified control table. No original texts."""
from pathlib import Path
import csv,hashlib,json,collections
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import rd,table,required
D=Path('data')
p=D/'metrics_paperv1.csv'
required(p)
m=[r for r in rd(p) if not r['text'].startswith('Voynichese')]
ranks={k:{v:i for i,v in enumerate(sorted(set(float(r[k])for r in m)),1)} for k in m[0]if k!='text'}
table(D/'control_order.csv',[dict(text=r['text'],**{k:ids[float(r[k])] for k,ids in ranks.items()}) for r in m])
print('ordinal table',len(m),len(ranks))
