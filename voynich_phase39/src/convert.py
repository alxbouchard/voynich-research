"""Optional Parquet-to-JSON source conversion. Requires polars, no network."""
from pathlib import Path
import hashlib,json,re
import polars as pl
ROOT=Path(__file__).resolve().parents[1]


def group(s):
    if s.startswith('alto/'):return 'alto_unspecified_volume'
    if s.startswith('paramhtrs-alignement/data/'):return s.split('/')[2]
    return re.sub(r'-[0-9a-f]{8}$','',s)


def main():
    rows=pl.read_parquet(ROOT/'sources/test-00000-of-00001.parquet').to_dicts()
    for i,r in enumerate(rows):
        r['id']=f'pen-{i:04d}';r['group']=group(r['manuscript'])
        r['origin']='GT' if '/' in r['manuscript'] else 'ATR'
        n=int(hashlib.sha256(('phase39:'+r['group']).encode()).hexdigest()[:8],16)%5
        r['split']='test' if r['origin']=='GT' or n==0 else 'train'
    expected={'sources/records.json':rows,'SPLIT.json':[{k:r[k] for k in ['id','manuscript','group','origin','lang','split']} for r in rows]}
    for name,data in expected.items():
        text=json.dumps(data,ensure_ascii=False,indent=2)+'\n';p=ROOT/name
        if p.exists():assert p.read_text()==text,name
        else:p.write_text(text)
    print({'source_rows_verified':len(rows),'polars':pl.__version__})


if __name__=='__main__':main()
