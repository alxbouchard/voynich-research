"""Reproduce pilot data. Runtime and memory usage are not compared."""
from pathlib import Path
import sys,json,os,shutil,tempfile,subprocess
from predict131 import ROOT,OUT,r,SHA

def call(args,wd=ROOT):
    subprocess.run([sys.executable,'-B',*args],cwd=wd,check=True,stdout=subprocess.DEVNULL)

def main():
    assert r.digest(r.__file__)==SHA
    pilot=ROOT/'pilote'
    source=Path(os.environ['YALE'])/'1006149.jpg'
    assert r.digest(source)==json.loads((pilot/'environment.json').read_text())['JPEG']
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        for name in ['probe.py','probe2.py','blind1.py']:
            shutil.copyfile(pilot/name,work/name)
        call(['blind1.py'],work)
        first=next(work.glob('first_*'))
        for f in ('groups','pairs','families','rows'):
            assert r.digest(pilot/(f+'.json'))==r.digest(first/(f+'.json')),f
        chosen=work/'new'
        call(['recurrence.py',source,chosen])
        call(['permutation.py',chosen,work/'null.json','--rep','49999'])
        call(['sensitivity.py',source,chosen,work/'levels.json'])
        call(['scanning.py',source,chosen,work/'peaks.json'])
        record={}
        for f in ('first','extension','null','levels','peaks'):
            parent=chosen if f in ('first','extension') else work
            v=json.loads((parent/(f+'.json')).read_text())
            if f=='null':
                v.pop('runtime')
            if f=='levels':
                for z in v['results']:
                    z.pop('duration')
                    z.pop('maxrss')
            if f=='peaks':
                v['local_peaks']=v['local_peaks'][:15]
            record[f]=v
        OUT.mkdir(exist_ok=True)
        (OUT/'pilot.json').write_text(json.dumps(record,indent=1,sort_keys=True)+'\n')
if __name__=='__main__':
    main()
