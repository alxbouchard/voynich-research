"""Offline reproduction of fixed grammar classifications and certificates."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    files=list(json.loads((ROOT/'FREEZE.json').read_text())['files'])+['FREEZE.json','src/verify.py']
    with tempfile.TemporaryDirectory(prefix='voynich47-replay-') as tmp:
        dest=Path(tmp)
        for name in files:
            out=dest/name;out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,out)
        for script in ['analyse.py','verify.py']:
            subprocess.run([sys.executable,str(dest/'src'/script)],check=True,capture_output=True)
        names=[source+'_'+kind+'.json' for source in ['ZL','IT'] for kind in ['LINES','EXCLUDED','WORDS','CERTIFICATES']]
        names+=['CONTROLS.json','SUMMARY.json','verification.json']
        checks={n:(dest/'results'/n).read_bytes()==(ROOT/'results'/n).read_bytes() for n in names}
        assert all(checks.values()),checks
    result={'passed':True,'fresh_directory':True,'byte_identical_outputs':checks,
            'scope':'Fixed repertoire structural condition; no unknown-key recovery, language identification or translation'}
    (ROOT/'results/replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
