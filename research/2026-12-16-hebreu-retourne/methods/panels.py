"""Emit a local inspection strip per retained geometric gap. Unaltered ratio, no annotations."""
from terminal import *
import subprocess
def crops():
  root=Path(os.environ['N1_YALE'])
  ps={r['oid']:r for r in csv.DictReader((repo/'sources/yale.csv').read_text().splitlines())}
  manifest=[]
  for r in csv.DictReader((out/'L_windows.csv').read_text().splitlines()):
    if r['status']!='kept':continue
    n=r['above'];ident=r['oid'];q=ps[ident]
    f=root/(ident+'.jpg')
    if not f.exists():f=root/Path(q['member']).name
    assert sha(f.read_bytes())==q['sha256']
    X=max(0,min(int(r['x1a']),int(r['x2a']))-170)
    Y=max(0,int(float(r['y1'])-1.6*float(r['pitch'])))
    W=min(int(q['width']),max(int(r['x1b']),int(r['x2b']))+230)-X
    H=min(int(q['height']),int(float(r['y2'])+1.6*float(r['pitch'])))-Y
    link=q['jpeg'].replace('/full/full/',f'/{X},{Y},{W},{H}/full/')
    fname=work/('L-'+n+'.png')
    if not fname.exists():
        subprocess.run(['ffmpeg','-v','error','-n','-i',str(f),'-vf',f'crop={W}:{H}:{X}:{Y}:exact=1,scale=655:-1','-frames:v','1',str(fname)],check=True)
    manifest.append(dict(above=n,below=r['below'],oid=ident,x=X,y=Y,w=W,h=H,url=link))
  table('L_crops',manifest)
if __name__=='__main__':crops()
