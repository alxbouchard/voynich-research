"""Replay frozen computations and separately archived image crops offline."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    files=list(json.loads((ROOT/'FREEZE.json').read_text())['files'])
    files+=['FREEZE.json','src/verify.py','evidence/CROP_GEOMETRY.json']
    files+=[r['card'] for r in json.loads((ROOT/'evidence/CROP_GEOMETRY.json').read_text())['crops']]
    with tempfile.TemporaryDirectory(prefix='voynich46-replay-') as tmp:
        dest=Path(tmp)
        for name in files:
            out=dest/name;out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,out)
        for script in ['analyse.py','verify.py']:
            subprocess.run([sys.executable,str(dest/'src'/script)],check=True,capture_output=True)
        names=['PARSED.json','SCORES.json','TARGETS.json','SUMMARY.json','verification.json']
        checks={n:(dest/'results'/n).read_bytes()==(ROOT/'results'/n).read_bytes() for n in names}
        assert all(checks.values()),checks
    result={'passed':True,'fresh_directory':True,'byte_identical_outputs':checks,
            'scope':'Fixed numerical computations and image integrity; no botanical or semantic validation'}
    (ROOT/'results/replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
